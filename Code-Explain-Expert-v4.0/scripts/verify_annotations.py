#!/usr/bin/env python3
"""verify_annotations.py — 注释自检脚本：验证"只加注释，未改逻辑" + 密度门槛（v4.1）。

算法
----
A. 逻辑零改动比对（v4.1 起）
对原文件与注释后文件分别剥离【注释】、保留【字符串字面量】（保留换行），
再各自提取【纯代码行序列】（去首尾空白、丢弃空行）。用 difflib 比对两个序列：

- 序列一致 → 只加了注释（PASS）
- 序列不一致 → 改动了逻辑行（FAIL，逐行报告差异）

为什么保留字符串：字符串字面量里的 `//` `#` `/*` 不是注释，必须跳过；同时字符串
内容属于代码行为的一部分（SQL、URL、报错文案、常量），比对时保留字符串，因此
同长度字符串内容改动也会被检出。Python 的 docstring（模块/类/函数首条字符串表达式）
视为注释，比对时忽略其文案变化；其他语言的 docstring/Javadoc 是注释，按注释剥离。

B. 密度验收（v4.1 新增，逐行/逻辑单元全覆盖三门槛）
在注释后的目标文件上独立统计（不需要原文件），判据见 comment-style-guide.md §1/§3.1：

1. 函数级注释覆盖率 = 100%（启发式识别函数头；注释块在函数头上方，或 Python docstring 在函数体内首行）
2. 关键逻辑行覆盖率 ≥ 90%（启发式：if/循环/switch/case/try/catch/throw、方法调用、赋值/字段声明；
   豁免：日志行、import/package、纯转发赋值（this.x = x）、纯 return、链式调用中间行（以 . 开头）、
   跨行调用参数片段（括号深度 > 0 且无 `{`）、简单 break/continue）
3. 注释行 / 代码行 比 ≥ 0.8（注释行只数"纯注释行"；行尾注释计入覆盖、不计入比值，宁严勿松；
   纯标点行 `}` `});` 不计入代码行；docstring/字符串不算注释行）

启发式统计**宁严勿松**：误差方向是"多报未覆盖"而不是"漏报"——误报的 FAIL 由 LLM 对照
comment-style-guide.md §3.1 豁免清单复核豁免（在进度报告中说明理由），漏报才是事故。

用法
----
1) 单文件比对 + 密度（手工指定原版与注释后版）：
    python verify_annotations.py --original <原文件> --annotated <注释后文件>

2) git 批量比对 + 密度（自动用 git show HEAD:<file> 取原版，比对工作区当前版）：
    python verify_annotations.py --git-root <项目根>
   只调用 git 只读命令（show / diff --name-only），不修改 git 状态，符合 v4.0 红线。

3) 仅密度（只统计一个已注释文件的三门槛，不需要原版）：
    python verify_annotations.py --density <文件>

可选覆盖默认门槛：--min-ratio 0.8 --min-logic-cov 0.9 --min-func-cov 1.0；--skip-density 跳过密度验收。

退出码
------
- 0：全部通过（逻辑零改动且密度达标）
- 1：存在逻辑改动，或有文件密度不达标
- 2：参数错误 / 文件不存在 / git 不可用

跨语言支持
----------
Java / Kotlin / Python / JS / TS / Go / C / C++ / C# / PHP / Ruby / Swift 等。
从扩展名推断语言；可用 --lang 覆盖。函数头识别对 Java/Kotlin/Python/JS/TS/Go 精度较高，
C/C++ 等用宽匹配（详见 limitations.md §10.2）。
"""

from __future__ import annotations

import argparse
import ast
import difflib
import re
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 语言 -> 扩展名映射（与 extract_skeleton.py 的 SOURCE_EXT 对齐）
# ---------------------------------------------------------------------------

EXT_TO_LANG = {
    ".java": "java", ".kt": "kotlin",
    ".py": "python", ".pyw": "python",
    ".js": "javascript", ".jsx": "javascript",
    ".ts": "typescript", ".tsx": "typescript",
    ".go": "go", ".rs": "rust",
    ".c": "c", ".h": "c", ".cpp": "cpp", ".hpp": "cpp", ".cc": "cpp", ".cxx": "cpp",
    ".cs": "csharp", ".php": "php", ".rb": "ruby", ".swift": "swift",
    ".lua": "lua",
}

# C 系/类 C 语言的 // 与 /* */ 注释；Python/Lua/Ruby 的 // 是整除运算符，不能当注释。
C_STYLE_COMMENT_LANGS = {
    "java", "kotlin", "javascript", "typescript", "go", "rust",
    "c", "cpp", "csharp", "php", "swift",
}
HASH_COMMENT_LANGS = {"python", "ruby", "php"}

# ---------------------------------------------------------------------------
# 密度门槛常量（v4.1 三门槛，可用 CLI 覆盖）
# ---------------------------------------------------------------------------

MIN_COMMENT_RATIO = 0.8     # 纯注释行 / 代码行 下限
MIN_LOGIC_COVERAGE = 0.9    # 关键逻辑行覆盖率下限
MIN_FUNC_COVERAGE = 1.0     # 函数级注释覆盖率下限

# 纯标点行（剥离注释后只剩括号/分号/逗号等，不算代码行）
PURE_PUNCT = re.compile(r"^[\s{}()\[\];,:]*$")

# 日志/打印调用前缀（豁免，不要求注释）
LOG_CALL = re.compile(
    r"^(?:log|logger|console|System\.out|System\.err|print|println|printf|"
    r"trace|debug|info|warn|error)\b"
)

# import / package / include 等（豁免，但仍计入代码行）
IMPORT_LINE = re.compile(
    r"^(?:import|package|using\s|use\s|require(?:\.relative)?[\s(]|#include|extern\s+crate)"
)

# 纯转发赋值：this.x = x; / x = x（构造器与 setter 转发，豁免）
FORWARD_ASSIGN = re.compile(r"^(?:this\.)?(\w+)\s*=\s*(?:this\.)?\1\s*;\s*$")

# 纯 return（无调用、无计算）：return this.name; / return 1; / return order
BARE_RETURN = re.compile(r"^return\b[^()]*;?\s*$")

# 赋值符号（排除 == / != / <= / >= / => / ->）
PLAIN_ASSIGN = re.compile(r"[+\-*/%&|^]=|<<=|>>=|[^=!<>+\-*/%&|^]=[^=]")

# 控制流关键字（分支/循环/异常，必注）
CONTROL_KEYWORDS = re.compile(
    r"(?:^\}?\s*(?:else\s+if|if|for|while|switch|catch|elif|except|try|case|default|match)\b)"
    r"|\bthrow\b|\braise\b"
)

# 方法调用形态
CALL_RE = re.compile(r"\w+\s*\(")

# 自增/自减（count++ / i--，关键赋值的变体；字符串已剥离，不会误伤）
INCREMENT = re.compile(r"\+\+|--")

# 字段声明（Java/C# 系可见性修饰词开头，字段必注——DTO 字段用短注）
FIELD_DECL = re.compile(
    r"^(?:private|protected|public|internal)\s+(?:static\s+)?(?:final\s+)?(?:readonly\s+)?"
    r"[\w<>\[\],.\s]+?\s+\w+\s*[;=]"
)

# 函数头识别（启发式，按语言；详见 limitations.md §10.2）
FUNC_PATTERNS: dict[str, list[re.Pattern]] = {
    "python": [
        re.compile(r"^\s*(?:async\s+)?def\s+\w+\s*\("),
    ],
    "java": [
        # 带可见性/修饰词的方法（含泛型返回类型、跨行签名首行）
        re.compile(r"^\s*(?:(?:public|private|protected|static|final|abstract|synchronized|default|native)\s+)+"
                   r"[\w<>\[\],.\s?]+?\w+\s*\("),
        # 构造器：可见性 + 大写开头类名 + (
        re.compile(r"^\s*(?:public|private|protected)\s+[A-Z]\w*\s*\("),
    ],
    "kotlin": [
        re.compile(r"^\s*(?:(?:private|public|internal|protected|open|override|suspend|inline|companion|static)\s+)*"
                   r"fun\s+\w+\s*\("),
    ],
    "javascript": [
        re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*[\w$]+\s*\("),
        re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+[\w$]+\s*=\s*(?:async\s*)?(?:function\b|\()"),
        re.compile(r"^\s*(?!(?:if|for|while|switch|catch|return|else|do)\b)"
                   r"(?:public|private|protected|static|async|\s)*[\w$]+\s*\([^)]*\)\s*\{"),
    ],
    "typescript": [
        re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*[\w$]+\s*\("),
        re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+[\w$]+\s*=\s*(?:async\s*)?(?:function\b|\()"),
        re.compile(r"^\s*(?!(?:if|for|while|switch|catch|return|else|do)\b)"
                   r"(?:public|private|protected|static|async|override|\s)*[\w$]+\s*\([^)]*\)\s*[^;]*\{"),
    ],
    "go": [
        re.compile(r"^func\s+(?:\([^)]*\)\s*)?\w+\s*\("),
    ],
    "rust": [
        re.compile(r"^\s*(?:pub\s+)?(?:async\s+)?(?:const\s+)?fn\s+\w+\s*\("),
    ],
    "swift": [
        re.compile(r"^\s*(?:@\w+\s+)*(?:public|private|internal|fileprivate|open|static|class|override|\s)*func\s+\w+\s*\("),
    ],
    "lua": [
        re.compile(r"^\s*(?:local\s+)?function\s+[\w.:]+\s*\("),
        re.compile(r"^\s*(?:local\s+)?[\w.:]+\s*=\s*function\s*\("),
    ],
    "ruby": [
        re.compile(r"^\s*def\s+\w+"),
    ],
    "php": [
        re.compile(r"^\s*(?:(?:public|private|protected|static|final|abstract)\s+)*function\s+\w+\s*\("),
    ],
    "csharp": [
        re.compile(r"^\s*(?:(?:public|private|protected|internal|static|final|async|override|virtual|sealed)\s+)+"
                   r"[\w<>\[\],.\s?]+?\w+\s*\("),
    ],
    "c": [
        re.compile(r"^\s*\w[\w\s\*]*\s\*?\w+\s*\("),
    ],
    "cpp": [
        re.compile(r"^\s*\w[\w\s\*<>:]*::\w+\s*\("),
        re.compile(r"^\s*\w[\w\s\*<>,]*\s\*?\w+\s*\([^;]*\)?\s*(?:const\s*)?\{?\s*$"),
    ],
}
FUNC_PATTERNS["cpp"].extend(FUNC_PATTERNS["c"])


# ---------------------------------------------------------------------------
# 注释与字符串剥离（与 extract_skeleton.py._strip_Explains 算法保持一致）
# ---------------------------------------------------------------------------


def strip_comments(source: str, lang: str, keep_comments: bool = False,
                   keep_strings: bool = False) -> str:
    """剥离注释与字符串字面量，保留换行与列对齐。

    全局状态机（状态跨行保持），正确处理：
    - `#` 行注释（Python/Ruby/PHP）
    - `//` 行注释（仅 C 系/类 C 语言：Java/Kotlin/JS/TS/Go/Rust/C/C++/C#/PHP/Swift）
    - `/* ... */` 块注释（仅上述 C 系语言）
    - 单/双/反引号字符串 `'...'` `"..."` `` `...` ``（含跨行模板串）
    - Python 三引号字符串 `\"\"\"...\"\"\"` `'''...'''`（跨行 docstring）

    默认将字符串/注释内容替换为等长空格，换行符保留，使输出与原文行号一一对应；
    keep_strings=True 时保留字符串字面量内容（注释仍按 keep_comments 决定）。

    keep_comments=True 时保留注释（用于密度统计的"保留注释"对照版）；
    keep_strings=True 时保留字符串字面量内容（用于逻辑比对，检测字符串改动）。
    注意：Python/Lua/Ruby 的 `//` 是运算符（整除），不是注释。
    """
    out: list[str] = []
    i = 0
    n = len(source)
    in_block = False
    in_str: str | None = None  # None | "'" | '"' | "`" | '"""' | "'''"
    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        # 块注释状态：内容替换成空格，换行保留
        if in_block:
            if ch == "*" and nxt == "/":
                in_block = False
                out.append("*/" if keep_comments else "  ")
                i += 2
                continue
            if keep_comments:
                out.append(ch)
            else:
                out.append("\n" if ch == "\n" else " ")
            i += 1
            continue
        # 字符串状态
        if in_str is not None:
            # 三引号字符串的结束判定
            if in_str in ('"""', "'''"):
                if source[i:i + 3] == in_str:
                    out.append(in_str if keep_strings else "   ")
                    i += 3
                    in_str = None
                    continue
                out.append(ch if keep_strings else ("\n" if ch == "\n" else " "))
                i += 1
                continue
            # 普通字符串：转义符整体跳过
            if ch == "\\":
                out.append(source[i:i + 2] if keep_strings else "  ")
                i += 2
                continue
            if ch == in_str:
                in_str = None
                out.append(ch if keep_strings else " ")
                i += 1
                continue
            out.append(ch if keep_strings else ("\n" if ch == "\n" else " "))
            i += 1
            continue
        # 非字符串非注释状态
        if lang in HASH_COMMENT_LANGS and ch == "#":
            while i < n and source[i] != "\n":
                if keep_comments:
                    out.append(source[i])
                i += 1
            continue
        if lang == "lua" and ch == "-" and nxt == "-":
            # Lua 行注释 `--`；块注释 `--[[ ... ]]` / `--[=[ ... ]=]` 按到行尾处理
            # （Redis 脚本里的块注释极少跨行声明业务语义，不影响密度判定的准确方向）
            if keep_comments:
                out.append("--")
            i += 2
            while i < n and source[i] != "\n":
                if keep_comments:
                    out.append(source[i])
                i += 1
            continue
        if lang in C_STYLE_COMMENT_LANGS and ch == "/" and nxt == "/":
            if keep_comments:
                out.append("//")
            i += 2
            while i < n and source[i] != "\n":
                if keep_comments:
                    out.append(source[i])
                i += 1
            continue
        if lang in C_STYLE_COMMENT_LANGS and ch == "/" and nxt == "*":
            in_block = True
            out.append("/*" if keep_comments else "  ")
            i += 2
            continue
        # Python 三引号字符串（须在单引号判定之前）
        if lang == "python" and source[i:i + 3] in ('"""', "'''"):
            in_str = source[i:i + 3]
            out.append(in_str if keep_strings else "   ")
            i += 3
            continue
        # 单引号/双引号/反引号字符串
        if ch in ("'", '"', "`"):
            in_str = ch
            out.append(ch if keep_strings else " ")
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def strip_python_docstrings(source: str) -> str:
    """把 Python docstring 替换成空白（保留换行），供逻辑比对忽略 docstring 文案。

    只识别模块/类/函数体首条字符串表达式（Python 语言定义的 docstring）；其他位置的
    字符串（包括 SQL、URL、常量、报错文案）保留，由 compare() 做内容比对。
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return source
    spans: list[tuple[int, int, int, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = getattr(node, "body", None)
            if not body:
                continue
            first = body[0]
            if (isinstance(first, ast.Expr)
                    and isinstance(getattr(first, "value", None), ast.Constant)
                    and isinstance(first.value.value, str)
                    and getattr(first, "end_lineno", None) is not None
                    and getattr(first, "end_col_offset", None) is not None):
                spans.append((first.lineno, first.col_offset,
                              first.end_lineno, first.end_col_offset))
    if not spans:
        return source
    lines = source.splitlines(keepends=True)
    line_starts = [0]
    for ln in lines:
        line_starts.append(line_starts[-1] + len(ln))

    def _char_col(line_no: int, byte_col: int) -> int:
        # ast 的 col_offset 是 UTF-8 字节偏移；转成字符偏移，兼容中文行
        raw = lines[line_no - 1].encode("utf-8")
        return len(raw[:byte_col].decode("utf-8", errors="ignore"))

    chars = list(source)
    for sl, sc, el, ec in spans:
        start = line_starts[sl - 1] + _char_col(sl, sc)
        end = line_starts[el - 1] + _char_col(el, ec)
        for k in range(start, min(end, len(chars))):
            if chars[k] not in ("\n", "\r"):
                chars[k] = " "
    return "".join(chars)


def code_lines_only(stripped: str) -> list[str]:
    """从剥离注释后的文本里提取【纯代码行序列】。

    - 去掉每行首尾空白
    - 丢弃空白行（剥离注释后变空的行不算逻辑行）
    返回非空代码行列表，用于 difflib 比对。
    """
    return [ln.strip() for ln in stripped.split("\n") if ln.strip()]


# ---------------------------------------------------------------------------
# 密度统计（v4.1 逐行/逻辑单元全覆盖）
# ---------------------------------------------------------------------------


def _paren_depths(a_lines: list[str]) -> list[int]:
    """每行起笔时的括号深度（基于剥离注释+字符串后的行，括号计数可信）。

    深度 > 0 的行是跨行调用/签名的参数片段，不算关键逻辑行（豁免）——
    除非该行含有 `{`（lambda/代码块开新作用域，仍算）。
    """
    depths: list[int] = []
    d = 0
    for ln in a_lines:
        depths.append(d)
        d += ln.count("(") - ln.count(")")
    return depths


def is_critical(s: str, lang: str) -> bool:
    """判断剥离注释后的一行代码是否为"关键逻辑行"（必注）。

    豁免（返回 False）：import/package、日志行、纯转发赋值、纯 return、
    简单 break/continue、以 `.` 开头的链式调用中间行、注解行。
    """
    if not s:
        return False
    if s.startswith("@") or s.startswith("."):
        return False
    if IMPORT_LINE.match(s):
        return False
    if LOG_CALL.match(s):
        return False
    if FORWARD_ASSIGN.match(s):
        return False
    if re.match(r"^(?:break|continue)\b", s):
        return False
    if BARE_RETURN.match(s) and not CALL_RE.search(s):
        return False
    if CALL_RE.search(s):
        return True
    if INCREMENT.search(s):
        return True
    if CONTROL_KEYWORDS.search(s):
        return True
    if FIELD_DECL.match(s):
        return True
    if PLAIN_ASSIGN.search(s):
        return True
    return False


def _is_critical_line(i: int, a_lines: list[str], depths: list[int], lang: str,
                      func_lines: set[int]) -> bool:
    """带上下文的关键行判定：排除函数头行与跨行调用参数片段。"""
    s = a_lines[i].strip()
    if not s or i in func_lines:
        return False
    if depths[i] > 0 and "{" not in s:
        return False
    return is_critical(s, lang)


def covered_at(i: int, has_code: list[bool], has_comment: list[bool],
               a_lines: list[str]) -> bool:
    """第 i 行（关键逻辑行）是否被注释覆盖。

    覆盖判定：
    1. 本行有行尾注释；或
    2. 向上方连续回溯"非代码行"（空行/纯注释行/纯标点行/注解行），途中见到任何注释行。
    碰到代码行即停——关键行的注释必须贴着它，隔着代码不算。
    """
    if has_code[i] and has_comment[i]:
        return True
    j = i - 1
    while j >= 0:
        s = a_lines[j].strip()
        if s == "" or PURE_PUNCT.fullmatch(s) or s.startswith("@"):
            if has_comment[j]:
                return True
            j -= 1
            continue
        break
    return False


def find_functions(a_lines: list[str], depths: list[int], lang: str) -> list[tuple[int, str]]:
    """启发式识别函数头行（返回 (行号, 展示名)）。

    排除：注解行、链式中间行、跨行签名/调用的参数片段（深度 > 0）。
    """
    pats = FUNC_PATTERNS.get(lang, [])
    out: list[tuple[int, str]] = []
    for i, ln in enumerate(a_lines):
        if depths[i] > 0:
            continue
        s = ln.strip()
        if not s or s.startswith("@") or s.startswith("."):
            continue
        for p in pats:
            if p.match(s):
                out.append((i, s[:60]))
                break
    return out


def func_covered(i: int, has_comment: list[bool], a_lines: list[str],
                 raw_lines: list[str], lang: str) -> bool:
    """函数头是否被注释覆盖：上方注释块（跳过注解/空行/标点）或 Python docstring 在体内首行。"""
    j = i - 1
    while j >= 0:
        s = a_lines[j].strip()
        if s == "" or PURE_PUNCT.fullmatch(s) or s.startswith("@"):
            if has_comment[j]:
                return True
            j -= 1
            continue
        break
    if lang == "python":
        k = i + 1
        while k < len(raw_lines) and not raw_lines[k].strip():
            k += 1
        if k < len(raw_lines):
            st = raw_lines[k].lstrip()
            if st.startswith('"""') or st.startswith("'''"):
                return True
    return False


def density_stats(source: str, lang: str) -> dict:
    """对一个（注释后）文件做密度统计，返回三门槛所需的全部数字。"""
    raw_lines = source.split("\n")
    a_lines = strip_comments(source, lang).split("\n")                    # 注释+字符串都剥
    b_lines = strip_comments(source, lang, keep_comments=True).split("\n")  # 只剥字符串，保留注释
    n = min(len(raw_lines), len(a_lines), len(b_lines))

    # 该行是否有注释：保留注释版 != 剥离版（字符串在两版中同样被剥，不会误伤
    # 字符串里的 // 与 #，如 "https://..."）
    has_comment = [b_lines[i] != a_lines[i] for i in range(n)]
    has_code = []
    for i in range(n):
        s = a_lines[i].strip()
        has_code.append(bool(s) and not PURE_PUNCT.fullmatch(s))

    depths = _paren_depths(a_lines)
    funcs = find_functions(a_lines, depths, lang)
    func_lines = {i for i, _ in funcs}

    code_cnt = sum(has_code)
    # 纯注释行（不含行尾注释）才计入比值分子——行尾注释计入覆盖、不计入比值，宁严勿松
    comment_cnt = sum(1 for i in range(n) if has_comment[i] and not has_code[i])

    critical = [i for i in range(n) if has_code[i] and _is_critical_line(
        i, a_lines, depths, lang, func_lines)]
    uncovered = [i for i in critical if not covered_at(i, has_code, has_comment, a_lines)]
    unc_funcs = [(i, nm) for (i, nm) in funcs
                 if not func_covered(i, has_comment, a_lines, raw_lines, lang)]

    return {
        "code": code_cnt,
        "comment": comment_cnt,
        "ratio": (comment_cnt / code_cnt) if code_cnt else 1.0,
        "funcs_total": len(funcs),
        "funcs_covered": len(funcs) - len(unc_funcs),
        "func_cov": ((len(funcs) - len(unc_funcs)) / len(funcs)) if funcs else 1.0,
        "critical_total": len(critical),
        "critical_covered": len(critical) - len(uncovered),
        "logic_cov": ((len(critical) - len(uncovered)) / len(critical)) if critical else 1.0,
        "uncovered_lines": [i + 1 for i in uncovered],        # 1-based 行号
        "uncovered_funcs": [(i + 1, nm) for i, nm in unc_funcs],
    }


def density_verdict(stats: dict, min_ratio: float = MIN_COMMENT_RATIO,
                    min_logic: float = MIN_LOGIC_COVERAGE,
                    min_func: float = MIN_FUNC_COVERAGE) -> tuple[bool, list[str]]:
    """按三门槛判定单文件密度是否达标（单文件卡，不做项目平均）。"""
    problems: list[str] = []
    if stats["ratio"] < min_ratio:
        problems.append(
            f"注释/代码比 {stats['ratio']:.2f} < {min_ratio}（纯注释行 {stats['comment']} / 代码行 {stats['code']}）")
    if stats["func_cov"] < min_func:
        missing = ", ".join(f"L{ln} {nm}" for ln, nm in stats["uncovered_funcs"])
        problems.append(f"函数级注释覆盖率 {stats['func_cov']:.0%} < {min_func:.0%}，未覆盖: {missing}")
    if stats["logic_cov"] < min_logic:
        lines = ", ".join(f"L{x}" for x in stats["uncovered_lines"][:20])
        more = f" …等 {len(stats['uncovered_lines'])} 行" if len(stats["uncovered_lines"]) > 20 else ""
        problems.append(
            f"关键逻辑行覆盖率 {stats['logic_cov']:.0%} < {min_logic:.0%}"
            f"（{stats['critical_covered']}/{stats['critical_total']}），未覆盖: {lines}{more}")
    return (not problems), problems


def print_density(rel: str, stats: dict, min_ratio: float, min_logic: float,
                  min_func: float) -> bool:
    """打印单文件密度报告，返回是否 PASS。"""
    passed, problems = density_verdict(stats, min_ratio, min_logic, min_func)
    tag = "PASS" if passed else "FAIL"
    print(f"[密度:{tag}] {rel} — 代码行={stats['code']} 纯注释行={stats['comment']}"
          f" 比={stats['ratio']:.2f} | 函数={stats['funcs_covered']}/{stats['funcs_total']}"
          f" | 关键逻辑行={stats['critical_covered']}/{stats['critical_total']}"
          f"（{stats['logic_cov']:.0%}）")
    for p in problems:
        print(f"        ✗ {p}")
    if not passed:
        print("        补注后复检；若未覆盖行实际属于豁免清单（comment-style-guide.md §3.1），"
              "复核后可豁免放行并在进度报告中说明理由")
    return passed


# ---------------------------------------------------------------------------
# 比对与报告
# ---------------------------------------------------------------------------


def compare(original: str, annotated: str, lang: str) -> tuple[bool, list[str]]:
    """比对原文件与注释后文件的纯代码行序列。

    返回 (passed, report_lines)。
    - passed=True：只加了注释，逻辑零改动（字符串字面量内容也在比对范围内；Python docstring 除外）
    - passed=False：存在逻辑改动，report_lines 含 difflib 差异
    """
    if lang == "python":
        original = strip_python_docstrings(original)
        annotated = strip_python_docstrings(annotated)
    orig_code = code_lines_only(strip_comments(original, lang, keep_strings=True))
    anno_code = code_lines_only(strip_comments(annotated, lang, keep_strings=True))

    if orig_code == anno_code:
        return True, []

    # difflib.unified_diff 给出可读差异
    diff = list(difflib.unified_diff(
        orig_code, anno_code,
        fromfile="original (logic only)",
        tofile="annotated (logic only)",
        lineterm="",
        n=2,
    ))
    return False, diff


def detect_lang(path: Path) -> str | None:
    ext = path.suffix.lower()
    return EXT_TO_LANG.get(ext)


def verify_file_pair(original_path: Path, annotated_path: Path, lang: str | None = None) -> tuple[bool, list[str]]:
    """验证一对文件。返回 (passed, report_lines)。"""
    if not original_path.is_file():
        return False, [f"[ERROR] 原文件不存在: {original_path}"]
    if not annotated_path.is_file():
        return False, [f"[ERROR] 注释后文件不存在: {annotated_path}"]

    if lang is None:
        lang = detect_lang(annotated_path) or detect_lang(original_path)
    if lang is None:
        return False, [f"[ERROR] 无法识别语言（扩展名不在支持列表）: {annotated_path.name}"]

    try:
        original = original_path.read_text(encoding="utf-8", errors="replace")
        annotated = annotated_path.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return False, [f"[ERROR] 读取失败: {e}"]

    return compare(original, annotated, lang)


# ---------------------------------------------------------------------------
# git 批量模式
# ---------------------------------------------------------------------------


def _git(git_root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(git_root), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def verify_git(git_root: Path, min_ratio: float = MIN_COMMENT_RATIO,
               min_logic: float = MIN_LOGIC_COVERAGE,
               min_func: float = MIN_FUNC_COVERAGE,
               skip_density: bool = False) -> int:
    """git 批量模式：比对 HEAD 与工作区，找出被改动的源码文件，逐个验证。

    只调用 git 只读命令（diff --name-only / show），不修改 git 状态。
    每个文件在逻辑比对之外同时做密度验收（对工作区版本，单文件判定）。
    """
    # 确认是 git 仓库
    try:
        r = _git(git_root, "rev-parse", "--is-inside-work-tree")
    except FileNotFoundError:
        print("[ERROR] git 不可用（未安装或不在 PATH）", file=sys.stderr)
        return 2
    if r.returncode != 0 or r.stdout.strip() != "true":
        print(f"[SKIP] 非 git 仓库或 git 不可用: {git_root}", file=sys.stderr)
        return 0

    # 拿到工作区相对 HEAD 改动的文件（含未暂存与已暂存，不含未跟踪的新文件——
    # 未跟踪新文件没有"原版"可比对，跳过）
    r = _git(git_root, "diff", "--name-only", "HEAD")
    if r.returncode != 0:
        print(f"[ERROR] git diff 失败: {r.stderr}", file=sys.stderr)
        return 2
    changed = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
    if not changed:
        print("[OK] 无相对 HEAD 的改动，无可比对文件")
        return 0

    # 只验证源码扩展名
    source_files = [
        Path(rel) for rel in changed
        if Path(rel).suffix.lower() in EXT_TO_LANG
    ]
    skipped = len(changed) - len(source_files)
    if not source_files:
        print(f"[OK] 改动的 {len(changed)} 个文件均非源码（跳过 {skipped} 个非源码文件）")
        return 0

    print(f"=== 注释自检（git 模式，逻辑比对 + 密度验收）===")
    print(f"项目根: {git_root}")
    print(f"改动源码文件: {len(source_files)} 个（跳过 {skipped} 个非源码）\n")

    fail_count = 0
    density_fail = 0
    for rel in source_files:
        abs_path = git_root / rel
        lang = detect_lang(abs_path)
        if lang is None:
            continue
        # 取 HEAD 版作为原文件
        r = _git(git_root, "show", f"HEAD:{rel.replace('\\', '/')}")
        if r.returncode != 0:
            print(f"  [SKIP] {rel} — HEAD 无此文件（新增文件，无原版可比对）")
            continue
        original = r.stdout
        try:
            annotated = abs_path.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"  [ERROR] {rel} — 读取失败: {e}")
            fail_count += 1
            continue

        passed, diff = compare(original, annotated, lang)
        if passed:
            print(f"  [PASS] {rel} — 只加了注释，逻辑零改动")
        else:
            fail_count += 1
            print(f"  [FAIL] {rel} — 检测到逻辑改动：")
            for ln in diff:
                print(f"        {ln}")
            print()

        if not skip_density:
            try:
                stats = density_stats(annotated, lang)
            except Exception as e:  # 密度统计自身异常不吞掉逻辑比对结果
                print(f"  [ERROR] {rel} — 密度统计异常: {e}")
                density_fail += 1
                continue
            if not print_density(rel, stats, min_ratio, min_logic, min_func):
                density_fail += 1

    extra = f"，密度不达标 {density_fail} 个" if not skip_density else ""
    print(f"\n=== 结果: {len(source_files) - fail_count} PASS（逻辑）, {fail_count} FAIL{extra} ===")
    return 1 if (fail_count or density_fail) else 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(
        description="注释自检：验证注释写入后是否改动了业务逻辑行 + 密度三门槛验收"
                    "（函数级 100% / 关键逻辑行 ≥90% / 注释-代码比 ≥0.8，单文件判定）"
    )
    parser.add_argument("--original", default=None, help="原文件路径（单文件模式）")
    parser.add_argument("--annotated", default=None, help="注释后文件路径（单文件模式）")
    parser.add_argument("--lang", default=None, help="强制指定语言（默认按扩展名推断）")
    parser.add_argument("--git-root", default=None, help="git 项目根（git 批量模式）")
    parser.add_argument("--density", default=None, help="仅密度模式：只统计该（注释后）文件的三门槛")
    parser.add_argument("--min-ratio", type=float, default=MIN_COMMENT_RATIO,
                        help=f"注释/代码比下限（默认 {MIN_COMMENT_RATIO}）")
    parser.add_argument("--min-logic-cov", type=float, default=MIN_LOGIC_COVERAGE,
                        help=f"关键逻辑行覆盖率下限（默认 {MIN_LOGIC_COVERAGE}）")
    parser.add_argument("--min-func-cov", type=float, default=MIN_FUNC_COVERAGE,
                        help=f"函数级注释覆盖率下限（默认 {MIN_FUNC_COVERAGE}）")
    parser.add_argument("--skip-density", action="store_true", help="跳过密度验收（只做逻辑比对）")
    args = parser.parse_args()

    # 仅密度模式：不需要原版，直接统计目标文件
    if args.density:
        p = Path(args.density).resolve()
        if not p.is_file():
            print(f"[ERROR] 文件不存在: {p}", file=sys.stderr)
            return 2
        lang = args.lang or detect_lang(p)
        if lang is None:
            print(f"[ERROR] 无法识别语言（扩展名不在支持列表）: {p.name}", file=sys.stderr)
            return 2
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"[ERROR] 读取失败: {e}", file=sys.stderr)
            return 2
        stats = density_stats(text, lang)
        ok = print_density(str(p), stats, args.min_ratio, args.min_logic_cov, args.min_func_cov)
        return 0 if ok else 1

    if args.git_root:
        root = Path(args.git_root).resolve()
        if not root.is_dir():
            print(f"[ERROR] 目录不存在: {root}", file=sys.stderr)
            return 2
        return verify_git(root, args.min_ratio, args.min_logic_cov, args.min_func_cov,
                          args.skip_density)

    if not args.original or not args.annotated:
        parser.error("单文件模式需要 --original 与 --annotated；或用 --git-root 进入批量模式；"
                     "或用 --density 只做密度验收")

    original_path = Path(args.original).resolve()
    annotated_path = Path(args.annotated).resolve()
    passed, report = verify_file_pair(original_path, annotated_path, args.lang)

    if passed:
        print(f"[PASS] 只加了注释，逻辑零改动")
        print(f"  原文件: {original_path}")
        print(f"  注释后: {annotated_path}")
    else:
        print(f"[FAIL] 检测到逻辑改动：")
        for ln in report:
            print(f"  {ln}")

    density_ok = True
    if not args.skip_density and passed:
        lang = args.lang or detect_lang(annotated_path)
        if lang is not None:
            try:
                text = annotated_path.read_text(encoding="utf-8", errors="replace")
                stats = density_stats(text, lang)
                density_ok = print_density(annotated_path.name, stats,
                                           args.min_ratio, args.min_logic_cov, args.min_func_cov)
            except OSError as e:
                print(f"[ERROR] 密度统计读取失败: {e}")
                density_ok = False

    return 0 if (passed and density_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
