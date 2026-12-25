#!/usr/bin/env python3
"""extract_skeleton.py — 分层摘要蒸馏第一层：提取项目骨架（不含实现代码）。

遍历源码文件，提取类名、方法签名、Import 列表、文件间引用关系，
输出结构化 JSON 作为 LLM 的"全局上下文"，供其决策注释优先级。

用法:
    python extract_skeleton.py --root <项目根目录> --task-id <task-id> [--path <目标子目录>]
    python extract_skeleton.py --root <项目根> --task-id <t> --include backend,server
    python extract_skeleton.py --root <项目根> --task-id <t> --exclude frontend,admin-ui
    # --task-id 必填：产物落盘到 skill 目录下 .work/<task-id>/skeleton.json（任务级隔离，
    # 并行会话互不覆盖，不污染客户项目）；--out - 输出到 stdout；--out <路径> 自定义
    # --include/--exclude：范围过滤（前后端分离项目只取后端时用）。语义与
    # verify_checklist.py 的同名参数**完全一致**，且会记入 skeleton.json 的 scope 字段，
    # 供清单验收自动继承——否则清单按后端写、基准按全仓算，C2 会把后端清单判成漏文件。
    # 安全约束：--path 必须在 --root 内；--out 不能指向客户项目目录内
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# 常量配置
# ---------------------------------------------------------------------------

# skill 工作目录：中间产物（skeleton.json / batch.txt / chunks.json）自动落盘到
# .work/<task-id>/ 子目录（任务级隔离），不污染客户项目。收尾只删自己的 task 目录。
SKILL_ROOT = Path(__file__).resolve().parent.parent
WORK_ROOT = SKILL_ROOT / ".work"

# 陈旧清扫阈值：活跃任务不可能活 14 天，超龄的 task-* 目录 / 旧版散文件视为残留，
# extract_skeleton.py 每次任务启动时顺手删除（不误删并行会话正在写的目录）。
STALE_TASK_DAYS = 14

# ---------------------------------------------------------------------------
# 并发隔离：task-id 校验 / 原子写 / 陈旧清扫
# ---------------------------------------------------------------------------

# task-id 要拼进路径，白名单字符防路径逃逸（拒绝 . / \ / .. / 空格等）
_TASK_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


def resolve_task_dir(task_id: str | None) -> Path:
    """校验 --task-id 并解析任务工作目录 `.work/<task-id>/`。

    task-id 必填：多个并行会话（哪怕是分析不同项目的）共享同一 skill 目录，
    固定文件名会互相覆盖——task-id 是隔离边界。生成规则见 SKILL.md Step 1。
    """
    if not task_id:
        print(
            "[ERROR] 缺少必填参数 --task-id。每次任务开始时生成唯一 task-id"
            "（格式 task-<YYYYMMDDTHHMM>-<4位随机>），产物隔离在 .work/<task-id>/ 下，"
            "详见 SKILL.md Step 1。",
            file=sys.stderr,
        )
        sys.exit(2)
    if not _TASK_ID_RE.match(task_id):
        print(
            f"[ERROR] 非法 --task-id: {task_id!r}。只允许字母/数字/下划线/连字符，"
            "以字母或数字开头，长度 ≤ 64（它要拼进路径，防止路径逃逸）。",
            file=sys.stderr,
        )
        sys.exit(2)
    return WORK_ROOT / task_id


def _is_within_root(path: Path, root: Path) -> bool:
    """路径是否落在 root 内（已 resolve 的绝对路径比较）。"""
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def atomic_write_text(path: Path, text: str) -> None:
    """原子写盘：同目录临时文件 + os.replace，防止并行会话读到半截文件。

    临时文件与目标同目录（同卷），os.replace 在 Windows 上对文件也是原子替换；
    失败时清理临时文件不留 .tmp 残骸；目标被杀软/读者短暂锁定时小重试。
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        last_err: OSError | None = None
        for _ in range(3):
            try:
                os.replace(tmp_path, path)
                return
            except PermissionError as exc:
                last_err = exc
                time.sleep(0.3)
        raise last_err  # type: ignore[misc]
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def sweep_stale_tasks(work_root: Path, days: int = STALE_TASK_DAYS) -> list[str]:
    """启动清场：删除 .work/ 下 mtime 超过 days 天的 task-* 目录与旧版散文件。

    活跃任务不可能活 14 天，按 mtime 清扫天然不会误删并行会话正在写的目录；
    同时回收 v4.0 旧版直接堆在 .work/ 根下的散文件（skeleton.json 等）。
    """
    removed: list[str] = []
    if not work_root.is_dir():
        return removed
    cutoff = time.time() - days * 86400
    legacy = {"skeleton.json", "batch.txt", "chunks.json"}
    try:
        entries = list(work_root.iterdir())
    except OSError:
        return removed
    for entry in entries:
        try:
            if entry.stat().st_mtime > cutoff:
                continue
        except OSError:
            continue
        if entry.is_dir() and entry.name.startswith("task-"):
            shutil.rmtree(entry, ignore_errors=True)
            removed.append(entry.name + "/")
        elif entry.is_file() and entry.name in legacy:
            try:
                entry.unlink()
                removed.append(entry.name)
            except OSError:
                pass
    return removed

# 源码扩展名 -> 语言
SOURCE_EXT = {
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

# 跳过目录（任意层级命中即跳过）
SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "venv", ".venv", "env",
    "dist", "build", "target", "out", "bin", "obj",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".idea", ".vscode",
    "coverage", ".next", ".nuxt", "vendor", ".gradle", "bower_components",
    ".terraform", "Pods", ".dart_tool",
    # CI / 仓库元数据 / skill 工作目录：不是项目业务源码（与 verify_checklist.py 对齐）
    ".github", ".gitlab", ".circleci", ".husky", ".work",
}

# 跳过文件（构建产物 / 生成文件）
SKIP_FILES_PREFIX = ("min.", ".min.")
SKIP_FILES_SUFFIX = {".map", ".d.ts", ".pyc", ".pyo", ".class", ".jar", ".so", ".dll", ".dylib", ".exe"}

# 明确跳过的非源码扩展名（配置文件 / 文档 / 静态资源 / 数据）
NON_SOURCE_EXT = {
    # 配置文件
    ".json", ".yaml", ".yml", ".toml", ".xml", ".ini", ".cfg", ".conf", ".properties",
    ".env", ".gradle", ".pro", ".mk", ".lock",
    # 文档
    ".md", ".markdown", ".rst", ".txt", ".adoc",
    # 静态资源 / 样式 / 模板
    ".css", ".scss", ".sass", ".less", ".html", ".htm", ".vue", ".svg", ".png", ".jpg",
    ".jpeg", ".gif", ".ico", ".woff", ".woff2", ".ttf", ".eot", ".webp",
    # 数据 / 其他
    ".csv", ".tsv", ".sql", ".db", ".sqlite", ".log", ".pdf", ".zip", ".tar", ".gz",
}

# 测试文件特征
TEST_PATTERNS = (
    r"(^|[/\\])(test|tests|__tests__|spec|specs)([/\\]|$)",
    r"(^|[/\\])test_[^/\\]+\.(py|js|ts)$",
    r"(^|[/\\])[^/\\]*(_test|\.test|\.spec|Test)\.(java|py|js|ts|go)$",
    r"(^|[/\\])[^/\\]*Test(s)?\.(java|kt)$",
)

# 构建标志文件 -> 主导语言（用于语言识别）
BUILD_MARKERS = {
    "pom.xml": "java", "build.gradle": "java", "build.gradle.kts": "kotlin",
    "settings.gradle": "java", "settings.gradle.kts": "kotlin",
    "package.json": "javascript", "tsconfig.json": "typescript",
    "go.mod": "go", "Cargo.toml": "rust",
    "setup.py": "python", "pyproject.toml": "python", "requirements.txt": "python",
    "Pipfile": "python",
}

# 控制流关键字：方法名正则需排除，避免把 if/for 等误识别为方法
CONTROL_KEYWORDS = (
    "if|for|while|switch|catch|return|new|case|else|do|try|finally|synchronized|"
    "with|match|from|import|in|assert|throw|yield|await|delete|typeof|instanceof|extends"
)
_KEYWORD_GUARD = rf"(?!{CONTROL_KEYWORDS}\b)"

# ---------------------------------------------------------------------------
# 文本清洗：去注释与字符串字面量，保留换行（行号可用）
# ---------------------------------------------------------------------------


def _strip_Explains(source: str, ext: str) -> str:
    """剥离注释与字符串字面量，保留换行（行号可用）。

    注意：本函数仅用于非 Python 语言的"近似行号定位"。Python 用 ast 解析，
    无需依赖此函数的字符串/文档串处理精度。对 Java/JS/TS 的多行字符串不做
    完美处理（这些语言罕见多行字符串），但对单行字符串与转义符正确。
    """
    lines = source.split("\n")
    out: list[str] = []
    in_block = False
    for line in lines:
        i = 0
        cleaned = ""
        in_str: str | None = None
        while i < len(line):
            ch = line[i]
            nxt = line[i + 1] if i + 1 < len(line) else ""
            if in_block:
                if ch == "*" and nxt == "/":
                    in_block = False
                    i += 2
                    continue
                i += 1
                continue
            if in_str is not None:
                # 转义：反斜杠后跟任意字符，整体跳过，原位补空格保持列对齐
                if ch == "\\":
                    cleaned += "  "
                    i += 2
                    continue
                if ch == in_str:
                    in_str = None
                    cleaned += " "
                    i += 1
                    continue
                cleaned += " "
                i += 1
                continue
            if ext in HASH_COMMENT_LANGS and ch == "#":
                break
            if ext == "lua" and ch == "-" and nxt == "-":
                # Lua 行注释 `--`；块注释 `--[[ ... ]]`（Redis 脚本里常见，按行注释近似处理即可，
                # 骨架提取只用它做行号定位，不需要完美覆盖多行块注释）
                break
            if ext in C_STYLE_COMMENT_LANGS and ch == "/" and nxt == "/":
                break
            if ext in C_STYLE_COMMENT_LANGS and ch == "/" and nxt == "*":
                in_block = True
                i += 2
                continue
            if ch in ("'", '"', "`"):
                in_str = ch
                cleaned += " "
                i += 1
                continue
            cleaned += ch
            i += 1
        out.append(cleaned)
    return "\n".join(out)


# ---------------------------------------------------------------------------
# 解析正则
# ---------------------------------------------------------------------------

# Java/Kotlin/C#/C/C++ 类声明
_CLASS_RE = re.compile(
    r"(?:(?:@\w+(?:\([^)\n]*\))?)\s*)*"
    r"\b(?P<kw>class|interface|enum|record|struct|trait)\s+"
    r"(?P<name>[A-Za-z_$]\w*)\s*"
    r"(?:<[^>]*>)?\s*"
    r"(?P<extends>extends\s+[A-Za-z_$][\w.$]*)?\s*"
    r"(?P<implements>implements\s+[A-Za-z_$][\w.$]*(?:\s*,\s*[A-Za-z_$][\w.$]*)*)?",
    re.MULTILINE,
)

# 方法声明：modifiers [retType] name(params) { | ; | => | 换行
_METHOD_RE = re.compile(
    r"(?P<annot>(?:@\w+(?:\([^)\n]*\))?\s*)*)"
    r"(?P<mods>(?:(?:public|private|protected|static|final|abstract|synchronized|default|async|"
    r"override|open|internal|extern|pub\s+fn|export\s+default|export\s+|virtual|sealed|inline)\s+)*)"
    r"(?:(?P<ret>[A-Za-z_$][\w.$<>?\[\],\s]*?)\s+)?"
    rf"(?<![\w.$])(?P<name>{_KEYWORD_GUARD}[A-Za-z_$]\w*)"
    r"\s*\((?P<params>[^;{}]*?)\)\s*(?=\s*(?:\{|;|=>|\n))",
)

_CLASS_RE_PY = re.compile(
    r"^class\s+(?P<name>[A-Za-z_]\w*)\s*(?:\((?P<bases>[^)]*)\))?\s*:",
    re.MULTILINE,
)

_METHOD_RE_PY = re.compile(
    r"^[ \t]*(?P<deco>(?:@[\w.]+(?:\s*\([^)]*\))?\s*)*)"
    r"(?P<mods>async\s+)?def\s+(?P<name>[A-Za-z_]\w*)\s*\((?P<params>[^)]*)\)"
    r"(?:\s*->\s*(?P<ret>[^:]+))?\s*:",
    re.MULTILINE,
)

_FUNC_RE_TS = re.compile(
    r"(?P<mods>(?:export\s+)?(?:default\s+)?(?:async\s+)?)?"
    r"\bfunction\s+(?P<name>[A-Za-z_$]\w*)\s*\((?P<params>[^)]*)\)\s*"
    r"(?::\s*(?P<ret>[\w.<>\[\],\s]+))?\s*\{",
)

_FUNC_RE_GO = re.compile(
    r"^func\s+(?:\((?P<recv>[^)]*)\)\s*)?(?P<name>[A-Za-z_]\w*)\s*\((?P<params>[^)]*)\)"
    r"(?:\s*(?P<ret>[^{]+))?\s*\{",
    re.MULTILINE,
)

# Lua：function name(args) / local function name(args) / function M.name(args)
# / M.name = function(args)。Redis 脚本与业务脚本都遵守这套形态。
_FUNC_RE_LUA = re.compile(
    r"^[ \t]*(?:local[ \t]+)?function[ \t]+(?P<name>[A-Za-z_][\w.:]*)[ \t]*\((?P<params>[^)]*)\)",
    re.MULTILINE,
)
_ASSIGN_FUNC_RE_LUA = re.compile(
    r"^[ \t]*(?:local[ \t]+)?(?P<name>[A-Za-z_][\w.:]*)[ \t]*=[ \t]*function[ \t]*"
    r"\((?P<params>[^)]*)\)",
    re.MULTILINE,
)

_IMPORT_RE_JAVA = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+(?:\.[*])?)\s*;", re.MULTILINE)
_PACKAGE_RE = re.compile(r"^\s*package\s+([\w.]+)\s*;", re.MULTILINE)

_IMPORT_RE_PY = re.compile(r"^\s*(?:from\s+([\w.]+)\s+import\s+.*|import\s+([\w.]+))", re.MULTILINE)
_IMPORT_RE_TS = re.compile(r"^\s*import\s+(?:type\s+)?(?:\{[\s\S]*?\}\s*|\*+\s+as\s+\w+\s*|\w+\s*,\s*)?from\s+['\"]([^'\"]+)['\"]", re.MULTILINE)
_REQUIRE_RE_TS = re.compile(r"require\s*\(\s*['\"]([^'\"]+)['\"]\s*\)")
_IMPORT_RE_GO = re.compile(r'^\s*"([^"]+)"', re.MULTILINE)


def _line_of(source: str, pos: int) -> int:
    return source[:pos].count("\n") + 1


def _class_annotations(lines_before: list[str]) -> list[str]:
    return [ln.strip().split("(")[0] for ln in lines_before if ln.strip().startswith("@")][:5]


def _method_annotations(raw: str) -> list[str]:
    return [a.strip().split("(")[0] for a in raw.split() if a.startswith("@")][:5]


# ---------------------------------------------------------------------------
# 语言解析器
# ---------------------------------------------------------------------------


def _parse_java_like(source: str, lines: list[str]) -> tuple[list[dict], list[str], str, list[str]]:
    """Java / Kotlin / C# / C / C++：类 + 方法 + imports + package。"""
    classes: list[dict] = []
    imports: list[str] = []
    package = ""
    for m in _IMPORT_RE_JAVA.finditer(source):
        imports.append(m.group(1))
    pm = _PACKAGE_RE.search(source)
    if pm:
        package = pm.group(1)

    for cm in _CLASS_RE.finditer(source):
        name, kw = cm.group("name"), cm.group("kw")
        cls_line = _line_of(source, cm.start())
        body_start = source.find("{", cm.end())
        if body_start == -1:
            methods: list[dict] = []
        else:
            depth, body_end = 0, len(source)
            for i in range(body_start, len(source)):
                if source[i] == "{":
                    depth += 1
                elif source[i] == "}":
                    depth -= 1
                    if depth == 0:
                        body_end = i
                        break
            body = source[body_start:body_end]
            methods = []
            for mm in _METHOD_RE.finditer(body):
                methods.append({
                    "name": mm.group("name"),
                    "signature": mm.group(0).replace("\n", " ").strip()[:200],
                    "annotations": _method_annotations(mm.group("annot")),
                    "line": _line_of(source, body_start + mm.start()),
                })
        classes.append({
            "name": name,
            "type": kw,
            "annotations": _class_annotations(lines[max(0, cls_line - 7): cls_line - 1]),
            "extends": (cm.group("extends") or "").replace("extends", "").strip(),
            "implements": [s.strip() for s in (cm.group("implements") or "").replace("implements", "").split(",") if s.strip()],
            "methods": methods,
            "line": cls_line,
        })
    # 类体引用类型：imports 的短名 + 类声明里的 extends/implements/字段类型难以精确提取，交由第二遍扫描补全
    referenced = [imp.split(".")[-1].replace("*", "") for imp in imports]
    return classes, imports, package, referenced


def _parse_python(raw: str) -> tuple[list[dict], list[str], str, list[dict]]:
    """Python 用 ast 解析，精度远胜正则。

    返回 (classes, imports, package, top_level_functions)。
    package 字段对 Python 无意义，固定返回 ""。
    referenced_types 由 extract_file 第二遍扫描统一补全，此处不返回。
    """
    classes: list[dict] = []
    imports: list[str] = []
    try:
        tree = ast.parse(raw)
    except SyntaxError:
        return [], [], "", []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for n in node.names:
                imports.append(n.name)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.names and node.names[0].name == "*":
                imports.append(base + ".*" if base else "*")
            else:
                imports.append(base)

    def _deco(d) -> str:
        try:
            return ast.unparse(d)
        except Exception:
            return ""

    def _sig(fn) -> str:
        args = [a.arg for a in fn.args.args]
        return f"{fn.name}({', '.join(args)})"

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            methods: list[dict] = []
            for b in node.body:
                if isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    methods.append({
                        "name": b.name,
                        "signature": _sig(b),
                        "annotations": [_deco(d) for d in b.decorator_list][:5],
                        "line": b.lineno,
                    })
            classes.append({
                "name": node.name,
                "type": "class",
                "bases": [_deco(b) for b in node.bases],
                "annotations": [_deco(d) for d in node.decorator_list][:5],
                "methods": methods,
                "line": node.lineno,
                "end_line": getattr(node, "end_lineno", node.lineno),
            })

    top_funcs: list[dict] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            top_funcs.append({
                "name": node.name,
                "signature": _sig(node),
                "line": node.lineno,
            })

    return classes, imports, "", top_funcs


def _parse_ts_like(source: str) -> tuple[list[dict], list[str], list[str], list[dict]]:
    classes: list[dict] = []
    imports: list[str] = []
    for m in _IMPORT_RE_TS.finditer(source):
        imports.append(m.group(1))
    for m in _REQUIRE_RE_TS.finditer(source):
        imports.append(m.group(1))

    for cm in _CLASS_RE.finditer(source):
        name, kw = cm.group("name"), cm.group("kw")
        if kw == "trait":
            continue
        cls_line = _line_of(source, cm.start())
        body_start = source.find("{", cm.end())
        if body_start == -1:
            methods: list[dict] = []
        else:
            depth, body_end = 0, len(source)
            for i in range(body_start, len(source)):
                if source[i] == "{":
                    depth += 1
                elif source[i] == "}":
                    depth -= 1
                    if depth == 0:
                        body_end = i
                        break
            body = source[body_start:body_end]
            methods = []
            for mm in _METHOD_RE.finditer(body):
                methods.append({
                    "name": mm.group("name"),
                    "signature": mm.group(0).replace("\n", " ").strip()[:200],
                    "annotations": _method_annotations(mm.group("annot")),
                    "line": _line_of(source, body_start + mm.start()),
                })
        classes.append({
            "name": name, "type": kw, "annotations": [],
            "extends": (cm.group("extends") or "").replace("extends", "").strip(),
            "implements": [s.strip() for s in (cm.group("implements") or "").replace("implements", "").split(",") if s.strip()],
            "methods": methods, "line": cls_line,
        })

    funcs: list[dict] = []
    for fm in _FUNC_RE_TS.finditer(source):
        funcs.append({"name": fm.group("name"), "signature": fm.group(0).replace("\n", " ").strip()[:200], "line": _line_of(source, fm.start())})
    referenced = [imp.split("/")[-1].replace("'", "") for imp in imports]
    return classes, imports, referenced, funcs


def _parse_go(source: str) -> tuple[list[dict], list[str], list[str], list[dict]]:
    classes: list[dict] = []
    imports: list[str] = []
    for m in _IMPORT_RE_GO.finditer(source):
        imports.append(m.group(1))
    funcs: list[dict] = []
    for fm in _FUNC_RE_GO.finditer(source):
        recv = (fm.group("recv") or "").strip()
        name = fm.group("name")
        target = classes if recv else funcs
        target.append({
            "name": name,
            "signature": fm.group(0).replace("\n", " ").strip()[:200],
            "receiver": recv,
            "line": _line_of(source, fm.start()),
        })
    referenced = [imp.split("/")[-1] for imp in imports]
    return classes, imports, referenced, funcs


def _parse_lua(source: str) -> tuple[list[dict], list[str], list[str], list[dict]]:
    """Lua（含 Redis 脚本）：只提函数，Lua 无类与 import 概念。

    Redis 脚本（.lua）在本类技能里的重要性不亚于 Java 业务类——它常是并发正确性的
    唯一裁判（库存扣减/一人一单/锁释放）。骨架若不识别它，"全量覆盖"的基准就会漏掉
    这些文件，清单的覆盖承诺随之失真（见 limitations.md §4.1）。
    """
    funcs: list[dict] = []
    seen: set[str] = set()
    for fm in _FUNC_RE_LUA.finditer(source):
        name = fm.group("name")
        funcs.append({
            "name": name,
            "signature": f"{name}({fm.group('params').strip()})"[:200],
            "line": _line_of(source, fm.start()),
        })
        seen.add(name)
    for fm in _ASSIGN_FUNC_RE_LUA.finditer(source):
        name = fm.group("name")
        if name in seen:
            continue
        funcs.append({
            "name": name,
            "signature": f"{name}({fm.group('params').strip()})"[:200],
            "line": _line_of(source, fm.start()),
        })
        seen.add(name)
    funcs.sort(key=lambda f: f["line"])
    return [], [], [], funcs


def _count_Explain_ratio(source: str, ext: str) -> float:
    total = max(1, source.count("\n"))
    if ext == "python":
        Explain_lines = sum(1 for ln in source.split("\n") if ln.strip().startswith("#"))
    elif ext == "lua":
        Explain_lines = sum(1 for ln in source.split("\n") if ln.strip().startswith("--"))
    else:
        Explain_lines = sum(1 for ln in source.split("\n") if ln.strip().startswith(("//", "/*", "*")))
    return round(min(1.0, Explain_lines / total), 3)


# ---------------------------------------------------------------------------
# 遍历与组装
# ---------------------------------------------------------------------------


def is_test_file(rel: str) -> bool:
    return any(re.search(p, rel) for p in TEST_PATTERNS)


def detect_language(root: Path) -> str:
    for marker, lang in BUILD_MARKERS.items():
        if (root / marker).exists():
            return lang
    return "unknown"


def walk_sources(root: Path, target: Path | None = None) -> list[Path]:
    base = target if target else root
    files: list[Path] = []
    for p in base.rglob("*"):
        if not p.is_file():
            continue
        try:
            rel_parts = p.relative_to(root).parts
        except ValueError:
            continue
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if p.name.startswith(SKIP_FILES_PREFIX) or p.suffix.lower() in SKIP_FILES_SUFFIX:
            continue
        ext = p.suffix.lower()
        if ext not in SOURCE_EXT:
            continue
        files.append(p)
    return files


# ---------------------------------------------------------------------------
# 范围过滤（前后端分离项目：清单只覆盖后端）
#
# 语义与 verify_checklist.py 的 in_scope() 保持一致——两处必须同步修改，
# 否则骨架基准与清单验收会用不同口径，C2 必然误报。
#   include: 空=不限；否则路径的任一目录段或文件名需匹配（段内支持 * 通配）
#   exclude: 任一段命中即排除（优先于 include）
# 匹配对象是相对项目根的 POSIX 路径，不是绝对路径。
# ---------------------------------------------------------------------------


def _scope_segments(patterns: str | None) -> list[str]:
    if not patterns:
        return []
    return [s.strip().strip("/") for s in patterns.replace(";", ",").split(",") if s.strip()]


def _segment_hit(rel_parts: list[str], pattern: str) -> bool:
    """路径任一目录段或文件名命中 pattern。"""
    if "/" in pattern:
        # 带斜杠的模式按路径前缀匹配（如 "src/main/java/com/foo"）
        joined = "/".join(rel_parts)
        return joined == pattern or joined.startswith(pattern + "/")
    return any(fnmatch.fnmatchcase(part, pattern) for part in rel_parts)


def in_scope(rel: str, include: str | None, exclude: str | None) -> bool:
    """判断相对路径是否在本次清单/骨架的覆盖范围内。"""
    parts = rel.replace("\\", "/").split("/")
    ex = _scope_segments(exclude)
    for pat in ex:
        if _segment_hit(parts, pat):
            return False
    inc = _scope_segments(include)
    if inc and not any(_segment_hit(parts, pat) for pat in inc):
        return False
    return True


def extract_file(p: Path, root: Path, project_type_names: set[str] | None = None) -> dict | None:
    ext = p.suffix.lower()
    lang = SOURCE_EXT[ext]
    try:
        raw = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    if not raw.strip():
        return None
    lines = raw.split("\n")
    clean = _strip_Explains(raw, lang)
    rel = p.relative_to(root).as_posix()

    if lang in ("java", "kotlin", "csharp", "php", "c", "cpp"):
        classes, imports, package, referenced = _parse_java_like(clean, lines)
        funcs: list[dict] = []
    elif lang == "python":
        # Python 用 ast 解析（直接传 raw，不依赖 _strip_Explains 的字符串精度）
        classes, imports, package, funcs = _parse_python(raw)
        referenced = []  # 第二遍扫描会基于项目类型名集合补全
    elif lang in ("typescript", "javascript"):
        classes, imports, referenced, funcs = _parse_ts_like(clean)
        package = ""
    elif lang == "go":
        classes, imports, referenced, funcs = _parse_go(clean)
        package = ""
    elif lang == "lua":
        classes, imports, referenced, funcs = _parse_lua(clean)
        package = ""
    else:
        classes, imports, package, referenced = [], [], "", []
        funcs = []

    # 第二遍：项目内类型名出现在本文件文本中 → 追加为引用（覆盖 import 短名噪声）
    if project_type_names:
        local = {c["name"] for c in classes}
        in_text = {t for t in project_type_names if t not in local and re.search(rf"\b{re.escape(t)}\b", clean)}
        referenced = sorted((in_text | set(referenced)) - {""})[:80]
    else:
        referenced = list(dict.fromkeys(r for r in referenced if r))[:80]

    return {
        "path": rel,
        "language": lang,
        "package": package,
        "imports": imports[:100],
        "classes": classes,
        "top_level_functions": funcs[:50],
        "referenced_types": referenced,
        "line_count": len(lines),
        "size_bytes": p.stat().st_size,
        "existing_Explain_ratio": _count_Explain_ratio(raw, lang),
    }


def build_dependency_links(files: list[dict]) -> list[dict]:
    type_to_file: dict[str, str] = {}
    for f in files:
        for cls in f["classes"]:
            type_to_file.setdefault(cls["name"], f["path"])
    links: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for f in files:
        for ref in f["referenced_types"]:
            target = type_to_file.get(ref)
            if target and target != f["path"]:
                key = (f["path"], target)
                if key not in seen:
                    seen.add(key)
                    links.append({"from": f["path"], "to": target, "kind": "type_reference"})
    return links


def compute_quick_start(files: list[dict], links: list[dict]) -> list[dict]:
    """基于依赖图自动推荐"快速上手 3 文件"。

    启发式：让读者从入口→中间→核心理解主流程，低依赖到高依赖排序。
    - 入口：出度最高（依赖别人多 = 上层 Controller/路由）
    - 核心：入度最高（被依赖最多 = 底层 Service/Domain）
    - 中间：入口的直接依赖里入度最高的（连接入口与核心的中间层）

    文件数 ≤3 时全部返回。结果不足 3 个时按入度补齐。
    返回的每一项含 path/role/in_degree/out_degree/reason，供 STUDY_CHECKLIST.md 第 0 步主链路速览与路线骨架索引直接引用。
    """
    if not files:
        return []
    if len(files) <= 3:
        in_deg = {f["path"]: 0 for f in files}
        out_deg = {f["path"]: 0 for f in files}
        for l in links:
            out_deg[l["from"]] = out_deg.get(l["from"], 0) + 1
            in_deg[l["to"]] = in_deg.get(l["to"], 0) + 1
        return [{
            "path": f["path"],
            "role": "全部",
            "in_degree": in_deg[f["path"]],
            "out_degree": out_deg[f["path"]],
            "reason": "文件数 ≤3，全部纳入快速上手",
        } for f in files]

    # 计算入度（被依赖）/出度（依赖别人）
    in_deg: dict[str, int] = {f["path"]: 0 for f in files}
    out_deg: dict[str, int] = {f["path"]: 0 for f in files}
    for l in links:
        out_deg[l["from"]] = out_deg.get(l["from"], 0) + 1
        in_deg[l["to"]] = in_deg.get(l["to"], 0) + 1

    path_to_file = {f["path"]: f for f in files}

    # 入口：优先入度=0 且出度>0 的文件（顶层不被依赖 = 请求起点/主入口）；
    # 在候选里优先选名字含 Controller/Router/Main 等入口特征的（避免把 Impl 等实现类误判为入口——
    # Spring 等框架里 Controller 依赖接口而非 Impl，静态分析建不出 Controller→Impl 边，Impl 入度=0 是假象）；
    # 多个时取出度最高的；无入度=0 文件时退化为入度最低
    entry_hints = ("controller", "router", "resource", "handler", "main", "app",
                   "index", "startup", "entry", "endpoint", "api")
    zero_in = [f for f in files if in_deg[f["path"]] == 0 and out_deg[f["path"]] > 0]
    hinted = [f for f in zero_in if any(h in f["path"].lower() for h in entry_hints)]
    entry_pool = hinted if hinted else zero_in
    if entry_pool:
        entry = max(entry_pool, key=lambda f: out_deg[f["path"]])
    else:
        entry = min(files, key=lambda f: (in_deg[f["path"]], -out_deg[f["path"]]))
    # 核心：入度最高，入度相同取出度低的（越底层越被依赖）
    core = max(files, key=lambda f: (in_deg[f["path"]], -out_deg[f["path"]]))

    # 中间：入口的直接依赖里，入度最高的（连接入口与核心）
    entry_deps = [l["to"] for l in links if l["from"] == entry["path"]]
    middle = None
    if entry_deps:
        middle_path = max(entry_deps, key=lambda p: in_deg.get(p, 0))
        middle = path_to_file.get(middle_path)

    def _item(f: dict, role: str) -> dict:
        p = f["path"]
        reasons = {
            "入口": f"入度 {in_deg[p]} 出度 {out_deg[p]}（顶层不被依赖，请求起点，读者最先接触）",
            "中间": f"入口直接依赖里入度最高（入度 {in_deg[p]}），连接入口与核心",
            "核心": f"入度 {in_deg[p]}（被依赖最多，核心业务/领域模型）",
            "补充": f"入度 {in_deg[p]}，作为快速上手补充",
        }
        return {
            "path": p, "role": role,
            "in_degree": in_deg[p], "out_degree": out_deg[p],
            "reason": reasons[role],
        }

    result: list[dict] = []
    seen: set[str] = set()
    for f, role in [(entry, "入口"), (middle, "中间"), (core, "核心")]:
        if f and f["path"] not in seen:
            result.append(_item(f, role))
            seen.add(f["path"])

    # 不足 3 个时按入度补齐
    if len(result) < 3:
        remaining = sorted(
            [f for f in files if f["path"] not in seen],
            key=lambda f: in_deg[f["path"]], reverse=True,
        )
        for f in remaining[:3 - len(result)]:
            result.append(_item(f, "补充"))
            seen.add(f["path"])

    return result[:3]


def main() -> int:
    parser = argparse.ArgumentParser(description="提取项目骨架 JSON（类/方法/import/依赖关系，不含实现代码）")
    parser.add_argument("--root", required=True, help="项目根目录")
    parser.add_argument("--path", default=None, help="只扫描目标子目录（定向攻坚模式）")
    parser.add_argument("--out", default=None, help="输出路径（默认自动落盘到 skill .work/<task-id>/skeleton.json；- = stdout；<路径> = 自定义）")
    parser.add_argument("--task-id", default=None, help="任务隔离 ID（必填，格式 task-<YYYYMMDDTHHMM>-<4位随机>），产物落盘 .work/<task-id>/，并行会话互不覆盖")
    parser.add_argument("--include-tests", action="store_true", help="包含测试文件（默认跳过）")
    parser.add_argument("--include", default=None,
                        help="只覆盖匹配的目录段/文件名，逗号分隔（如 backend,server）；空=不限")
    parser.add_argument("--exclude", default=None,
                        help="排除匹配的目录段/文件名，逗号分隔（如 frontend,web,admin）；优先于 --include")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"[ERROR] 根目录不存在: {root}", file=sys.stderr)
        return 1
    if args.out and args.out != "-":
        out_path = Path(args.out).resolve()
        if _is_within_root(out_path, root):
            print("[ERROR] --out 不能指向客户项目目录内；中间产物请用默认 "
                  ".work/<task-id>/skeleton.json 或 stdout", file=sys.stderr)
            return 2
    target = Path(args.path).resolve() if args.path else None
    if target and not target.is_dir():
        print(f"[ERROR] 目标目录不存在: {target}", file=sys.stderr)
        return 1
    if target and not _is_within_root(target, root):
        print(f"[ERROR] --path 必须在 --root 目录内: {target}", file=sys.stderr)
        return 2

    task_dir = resolve_task_dir(args.task_id)
    swept = sweep_stale_tasks(WORK_ROOT)
    if swept:
        print(f"[INFO] 陈旧清扫: 已删除超过 {STALE_TASK_DAYS} 天的残留产物: {', '.join(swept)}")
    # 交叉污染保险丝（写入侧）：task 目录里已有别的项目的 skeleton 时拒绝，
    # 防止手滑复用其他会话的 task-id 把别人的骨架覆盖掉
    sk_path = task_dir / "skeleton.json"
    if sk_path.is_file():
        try:
            recorded = json.loads(sk_path.read_text(encoding="utf-8")).get("project_root")
        except (OSError, ValueError):
            recorded = None
            print(f"[WARN] {sk_path} 无法解析（疑似旧版残留），将原子覆盖重写", file=sys.stderr)
        if recorded and Path(str(recorded)).resolve().as_posix() != root.as_posix():
            print(
                f"[ERROR] task-id 疑似跨项目复用：{sk_path} 记录的项目是 {recorded}，"
                f"本次 --root 是 {root.as_posix()}。并行会话各自持有 task-id，"
                "请生成新的 task-id 再开始本任务。",
                file=sys.stderr,
            )
            return 1

    language = detect_language(root)
    files = walk_sources(root, target)
    file_list: list[Path] = []
    skipped_tests = 0
    skipped_scope = 0
    for p in files:
        rel = p.relative_to(root).as_posix()
        if not args.include_tests and is_test_file(rel):
            skipped_tests += 1
            continue
        if not in_scope(rel, args.include, args.exclude):
            skipped_scope += 1
            continue
        file_list.append(p)

    # 第一遍：收集全部项目类型名
    project_type_names: set[str] = set()
    for p in file_list:
        info = extract_file(p, root, project_type_names=None)
        if info:
            project_type_names.update(c["name"] for c in info["classes"])
            project_type_names.update(fn["name"] for fn in info["top_level_functions"])

    # 第二遍：带类型名集合提取引用关系
    scanned: list[dict] = []
    for p in file_list:
        info = extract_file(p, root, project_type_names=project_type_names)
        if info:
            scanned.append(info)

    scanned.sort(key=lambda f: f["path"])
    links = build_dependency_links(scanned)

    modules: dict[str, list[str]] = {}
    for f in scanned:
        parts = f["path"].split("/")
        mod = parts[0] if len(parts) > 1 else "(root)"
        modules.setdefault(mod, []).append(f["path"])

    skeleton = {
        "project_root": root.as_posix(),
        "language_hint": language,
        "scan_scope": target.as_posix() if target else root.as_posix(),
        # 范围过滤记录：verify_checklist.py 读取此字段自动继承同一范围，
        # 避免"清单按后端写、基准算全仓"导致 C2 误报漏文件
        "scope": {"include": _scope_segments(args.include),
                  "exclude": _scope_segments(args.exclude)},
        "total_files": len(scanned),
        "skipped_test_files": skipped_tests,
        "skipped_out_of_scope": skipped_scope,
        "modules": {m: sorted(fl) for m, fl in sorted(modules.items())},
        "files": scanned,
        "dependency_links": links,
        "quick_start_files": compute_quick_start(scanned, links),
    }

    skeleton_json = json.dumps(skeleton, ensure_ascii=False, indent=2)
    scope_note = ""
    if args.include or args.exclude:
        scope_note = f" | 范围: include={args.include or '-'} exclude={args.exclude or '-'}（排除 {skipped_scope} 个）"
    summary = (f"语言: {language} | 文件数: {len(scanned)} | 跳过测试: {skipped_tests} | "
               f"依赖边: {len(links)}{scope_note}")
    if args.out == "-":
        print(skeleton_json)
        print(f"[OK] 骨架已输出到 stdout | {summary}", file=sys.stderr)
    else:
        out_path = Path(args.out) if args.out else task_dir / "skeleton.json"
        atomic_write_text(out_path, skeleton_json)
        print(f"[OK] 骨架已写入 {out_path} | {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
