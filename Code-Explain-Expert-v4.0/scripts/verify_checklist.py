#!/usr/bin/env python3
"""verify_checklist.py — STUDY_CHECKLIST.md 机器验收：全量覆盖 + 数字自洽 + 格式合规。

为什么需要这个脚本
------------------
逐文件精读清单的核心承诺是"全量不遗漏"，而支撑这个承诺的数字（步标题文件数、
时间估算总表、附录 B 核对表、头部总数）分布在 4 个板块。任何一次增删文件都要
同步 4 处——人工维护必然漂移（黄金样例本身就漂了，见 study-checklist-guide.md §13）。
本脚本把这些数字一次性对账，让"全量覆盖"从自觉变成可验证。

检查项（C = FAIL 级，W = WARN 级）
----------------------------------
C1  条目行格式 `- [ ] <层标记> <链接路径> — <一句说明>`
C2  全量覆盖：skeleton.files[]（或 --project-root 扫描结果）每个文件都在清单里
C3  重复条目：同一路径出现两次（会让勾选计数与附录 B 对不上）
C4  步标题 `（N 文件` 与该步实际源文件条目数一致
C5  时间估算表逐行对账（文件数 + 分层 ⭐⭐/⭐/·/○ 五列）
C6  合计行 == 各行之和 == 全量条目数；附录 B 行数、头部总数与之相等
C7  耗时合计 ≈ 各行之和（容差 0.1 小时）
C8  附录 B：编号 1..N 连续、行数 == 全量条目数、与主体条目一一对应、无重复
C9  每一步（含第 0 步）都有 `**自检题**` 块
C10 附录 C 含三条精读路径（速览 / 主线 / 全量）
C11 清单条目不得越出声明的范围（--include/--exclude）
C12 第 0 步含自足版全局认知四节（项目一句话/核心概念表/主链路/项目字典表）
C13 头部 blockquote 含三行声明（覆盖范围/分工定位/说明来源）
C14 附录 A『配置与数据文件』章节存在
W1  清单里有、骨架/源码扫描里没有的条目（如 .lua 不在骨架扩展名表）
W2  路径在项目根下不存在（死链）
W3  无 ⭐⭐ 条目 / 无第 0 步（分级或结构异常）
W4  路径大小写与磁盘不一致（FAIL 级；需 --project-root）

口径
----
"源文件条目" = 扩展名属于 SOURCE_EXT 的条目（.java/.py/.ts/.go/.../.lua）。
.xml/.yaml/.sql/.md 条目（第 0 步的文档链接、附录 A 的配置与 SQL）不计入任何
文件数与分层统计——这是黄金样例的既有口径，也是时间表能自洽的前提。

用法
----
    python verify_checklist.py --checklist <项目根>/STUDY_CHECKLIST.md \
        --skeleton .work/<task-id>/skeleton.json --project-root <项目根>

    # 无骨架时（独立复核）：靠 --project-root 扫源码做覆盖判定
    python verify_checklist.py --checklist <项目根>/STUDY_CHECKLIST.md --project-root <项目根>

退出码
------
0  通过（可能有 WARN）
1  存在 FAIL
2  参数错误 / 文件不存在 / 解析失败
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 常量：源文件扩展名
#
# 必须与 extract_skeleton.py 的 SOURCE_EXT 保持**完全一致**——否则同一份清单
# 用 --skeleton 与用 --project-root 会得出不同结论（CI 的 .sh/.ps1 钩子脚本会被
# 源码扫描算进去、被骨架排除），验收结论就不可信了。改这里必须同步改 extract_skeleton.py。
# ---------------------------------------------------------------------------

SOURCE_EXT = {
    ".java", ".kt", ".py", ".pyw", ".js", ".jsx", ".ts", ".tsx",
    ".go", ".rs", ".c", ".h", ".cpp", ".hpp", ".cc", ".cxx",
    ".cs", ".php", ".rb", ".swift", ".lua",
}

# 扫描源码时跳过的目录（与 extract_skeleton.py 的 SKIP_DIRS 保持一致，含 CI/VCS 元数据目录）
SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "venv", ".venv", "env",
    "dist", "build", "target", "out", "bin", "obj",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".idea", ".vscode",
    "coverage", ".next", ".nuxt", "vendor", ".gradle", "bower_components",
    ".terraform", "Pods", ".dart_tool", ".work",
    # CI / 仓库元数据：里面的脚本是流水线钩子，不是项目业务源码（骨架同样不收）
    ".github", ".gitlab", ".circleci", ".husky",
}

# 测试文件特征（扫描时跳过；清单里仍可显式列 T 条目）
TEST_PATTERNS = (    r"(^|[/\\])(test|tests|__tests__|spec|specs)([/\\]|$)",
    r"(^|[/\\])test_[^/\\]+\.(py|js|ts)$",
    r"(^|[/\\])[^/\\]*(_test|\.test|\.spec|Test)\.(java|py|js|ts|go)$",
    r"(^|[/\\])[^/\\]*Test(s)?\.(java|kt)$",
)

# 四层分级 + 测试层标记（顺序敏感：⭐⭐ 必须在 ⭐ 之前匹配）
TIER_MARKERS = ("⭐⭐", "⭐", "·", "○", "T")
TIER_COLUMNS = ("⭐⭐", "⭐", "·", "○")  # 时间表只统计这四层（T 单列在附录口径）

# 条目行：- [ ] ⭐⭐ [path](path) — 说明
ITEM_RE = re.compile(
    r"^\s*[-*]\s*\[(?P<checked>[ xX])\]\s*(?P<marker>⭐⭐|⭐|·|○|T)\s+(?P<body>.+?)\s*$"
)
# 条目内的 em dash 分隔符（前后各一空格；取自黄金样例的写法）
EM_DASH = " — "
# Markdown 链接：[label](path)
MD_LINK_RE = re.compile(r"\[(?P<label>[^\]]+)\]\((?P<path>[^)]+)\)")
# 纯文本路径（无链接，不允许用于源文件条目，但解析出来给 FAIL 用）
BARE_PATH_RE = re.compile(r"^(?P<path>[^\s　]+?\.\w+)")

STEP_HEAD_RE = re.compile(r"^##\s*第\s*(?P<n>\d+)\s*步\s*[：:]\s*(?P<title>.+?)\s*$")
APPENDIX_HEAD_RE = re.compile(r"^##\s*附录\s*(?P<letter>[A-Z])\s*[：:]?\s*(?P<title>.*?)\s*$")
SECTION_HEAD_RE = re.compile(r"^##\s+")
STEP_FILE_COUNT_RE = re.compile(r"[（(]\s*(?P<n>\d+)\s*源?文件")
STEP_HOURS_RE = re.compile(r"(?P<h>\d+(?:\.\d+)?)\s*小时")
HEADER_TOTAL_RE = re.compile(r"全部\s*\**\s*(?P<n>\d+)\s*\**\s*个源文件")
HOURS_RE = re.compile(r"(?P<h>\d+(?:\.\d+)?)\s*小时")
APPENDIX_ROW_RE = re.compile(r"^\|\s*(?P<idx>\d+)\s*\|\s*(?P<file>[^|]+?)\s*\|\s*(?P<step>\d+)\s*\|")
TABLE_ROW_RE = re.compile(r"^\|")

HOURS_IN_COLUMN = re.compile(r"(?P<h>\d+(?:\.\d+)?)\s*小时")

PASS, FAIL, WARN = "PASS", "FAIL", "WARN"


# ---------------------------------------------------------------------------
# 数据结构
# ---------------------------------------------------------------------------


class Item:
    """一条清单条目。"""

    __slots__ = ("line_no", "marker", "path", "desc", "checked", "step", "kind", "linked")

    def __init__(self, line_no: int, marker: str, path: str, desc: str,
                 checked: bool, step: str | None, kind: str, linked: bool = True) -> None:
        self.line_no = line_no
        self.marker = marker
        self.path = path
        self.desc = desc
        self.checked = checked
        self.step = step          # "第 3 步" / "附录 A" / None
        self.kind = kind          # "source" / "doc"
        self.linked = linked      # 是否写成可点击的 [label](path)

    @property
    def is_source(self) -> bool:
        return self.kind == "source"


class Step:
    """一个 `## 第 N 步` 章节。"""

    __slots__ = ("n", "title", "line_no", "declared_files", "declared_hours",
                 "items", "has_selfcheck", "body")

    def __init__(self, n: int, title: str, line_no: int) -> None:
        self.n = n
        self.title = title
        self.line_no = line_no
        m = STEP_FILE_COUNT_RE.search(title)
        self.declared_files: int | None = int(m.group("n")) if m else None
        mh = STEP_HOURS_RE.search(title)
        self.declared_hours: float | None = float(mh.group("h")) if mh else None
        self.items: list[Item] = []
        self.has_selfcheck = False
        self.body: list[str] = []

    @property
    def source_items(self) -> list[Item]:
        return [i for i in self.items if i.is_source]

    def tier_counts(self) -> dict[str, int]:
        counts = {t: 0 for t in TIER_COLUMNS}
        for i in self.source_items:
            if i.marker in counts:
                counts[i.marker] += 1
        return counts


class Report:
    """收集 PASS/FAIL/WARN，最后统一打印。"""

    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str, list[str]]] = []

    def add(self, level: str, code: str, title: str, details: list[str] | None = None) -> None:
        self.rows.append((level, code, title, details or []))

    @property
    def fails(self) -> list[tuple[str, str, str, list[str]]]:
        return [r for r in self.rows if r[0] == FAIL]

    @property
    def warns(self) -> list[tuple[str, str, str, list[str]]]:
        return [r for r in self.rows if r[0] == WARN]

    def print(self) -> None:
        icon = {PASS: "[PASS]", FAIL: "[FAIL]", WARN: "[WARN]"}
        for level, code, title, details in self.rows:
            print(f"{icon[level]} {code} {title}")
            for d in details:
                print(f"        {d}")


# ---------------------------------------------------------------------------
# 解析
# ---------------------------------------------------------------------------


def is_source_path(path: str) -> bool:
    """扩展名是否属于源码（.xml/.yaml/.sql/.md 不算）。"""
    return Path(path).suffix.lower() in SOURCE_EXT


def is_test_path(rel: str) -> bool:
    return any(re.search(p, rel) for p in TEST_PATTERNS)


# ---------------------------------------------------------------------------
# 范围过滤（前后端分离项目：清单只覆盖后端）
#
# 语义与 extract_skeleton.py 的 in_scope() 保持一致——两处必须同步修改，
# 否则骨架基准与清单验收会用不同口径，C2 必然误报。
#   include: 空=不限；否则路径的任一目录段或文件名需匹配（段内支持 * 通配）
#   exclude: 任一段命中即排除（优先于 include）
# 匹配对象是相对项目根的 POSIX 路径。
# ---------------------------------------------------------------------------


def _scope_segments(patterns: str | None) -> list[str]:
    if not patterns:
        return []
    return [s.strip().strip("/") for s in patterns.replace(";", ",").split(",") if s.strip()]


def _segment_hit(rel_parts: list[str], pattern: str) -> bool:
    """路径任一目录段或文件名命中 pattern。"""
    if "/" in pattern:
        joined = "/".join(rel_parts)
        return joined == pattern or joined.startswith(pattern + "/")
    return any(fnmatch.fnmatchcase(part, pattern) for part in rel_parts)


def in_scope(rel: str, include: str | None, exclude: str | None) -> bool:
    """判断相对路径是否在本次清单的覆盖范围内。"""
    parts = rel.replace("\\", "/").split("/")
    for pat in _scope_segments(exclude):
        if _segment_hit(parts, pat):
            return False
    inc = _scope_segments(include)
    if inc and not any(_segment_hit(parts, pat) for pat in inc):
        return False
    return True


def normalize_path(raw: str) -> str:
    """规范化清单里的路径：去反斜杠、去 ./ 前缀、去 URL 编码空格。"""
    p = raw.strip().replace("\\", "/").replace("%20", " ")
    while p.startswith("./"):
        p = p[2:]
    return p


def parse_checklist(text: str) -> tuple[list[Step], list[Item], dict]:
    """解析清单：返回 (steps, 全部条目, 元信息)。

    元信息含 head_total（头部"全部 N 个源文件"）、appendix_b_rows（附录 B 行）、
    has_appendix_c / appendix_c_paths（三条路径）、time_table（时间估算表）。
    """
    lines = text.split("\n")
    steps: list[Step] = []
    all_items: list[Item] = []
    meta: dict = {
        "head_total": None,
        "appendix_b_rows": [],
        "appendix_c_paths": [],
        "has_appendix_c": False,
        "has_appendix_a": False,
        "time_table": None,
        "step0_present": False,
    }

    cur_step: Step | None = None
    cur_section: str | None = None   # "step" / "appendix" / "other"
    cur_appendix: str | None = None
    in_appendix_b = False
    in_time_table = False
    time_header: list[str] | None = None
    time_rows: list[dict] = []

    m0 = HEADER_TOTAL_RE.search(text)
    if m0:
        meta["head_total"] = int(m0.group("n"))

    for idx, raw in enumerate(lines, start=1):
        line = raw.rstrip()

        # --- 章节切换 ---
        sm = STEP_HEAD_RE.match(line)
        if sm:
            cur_step = Step(int(sm.group("n")), sm.group("title"), idx)
            steps.append(cur_step)
            cur_section, cur_appendix = "step", None
            in_appendix_b = in_time_table = False
            if cur_step.n == 0:
                meta["step0_present"] = True
            continue
        am = APPENDIX_HEAD_RE.match(line)
        if am:
            cur_step = None
            cur_section, cur_appendix = "appendix", am.group("letter")
            in_appendix_b = am.group("letter") == "B"
            if am.group("letter") == "A":
                meta["has_appendix_a"] = True
            if am.group("letter") == "C":
                meta["has_appendix_c"] = True
            in_time_table = False
            continue
        if SECTION_HEAD_RE.match(line):
            # 其他二级标题（一、使用说明 等）：退出步/附录上下文，但仍可能是时间表所在处
            cur_step = None
            cur_section, cur_appendix = "other", None
            in_appendix_b = False
            # 时间表在"一、使用说明"里，不因标题切换而关闭（表本身有表头判定）
            continue

        if cur_step is not None:
            cur_step.body.append(line)

        # --- 自检题块 ---
        if cur_step is not None and re.match(r"^\*\*自检题\*\*", line.strip()):
            cur_step.has_selfcheck = True

        # --- 时间估算表 ---
        if TABLE_ROW_RE.match(line.strip()) and cur_section in ("other", None):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and cells[0].replace("*", "").strip() == "步骤":
                in_time_table, time_header = True, cells
                continue
            if in_time_table and time_header:
                first = cells[0].replace("*", "").strip() if cells else ""
                if first.startswith("第") and "步" in first or first == "合计":
                    time_rows.append({"cells": cells, "line_no": idx, "first": first})
                continue

        # --- 附录 B 核对表 ---
        if in_appendix_b:
            rm = APPENDIX_ROW_RE.match(line.strip())
            if rm:
                meta["appendix_b_rows"].append({
                    "idx": int(rm.group("idx")),
                    "file": rm.group("file").strip(),
                    "step": int(rm.group("step")),
                    "line_no": idx,
                })
            continue

        # --- 附录 C 三条路径 ---
        if cur_appendix == "C":
            for kw in ("速览", "主线", "全量"):
                if kw in line:
                    meta["appendix_c_paths"].append((kw, idx))

        # --- 条目 ---
        im = ITEM_RE.match(line)
        if not im:
            continue
        body = im.group("body").strip()
        if EM_DASH in body:
            left, desc = body.split(EM_DASH, 1)
        else:
            left, desc = body, ""
        left, desc = left.strip(), desc.strip()
        lm = MD_LINK_RE.search(left)
        if lm:
            path = normalize_path(lm.group("path"))
            # label 之后可能跟章节说明（如「第 1 章『…』」），属文档条目的定位语
            tail = left[lm.end():].strip()
            if not desc and tail:
                desc = tail
            elif tail:
                desc = f"{tail} — {desc}"
            linked = True
        else:
            bm = BARE_PATH_RE.match(left)
            if bm:
                path = normalize_path(bm.group("path"))
                rest = left[bm.end():].strip()
                if rest:
                    desc = f"{rest} — {desc}" if desc else rest
            else:
                path = left
            linked = False

        if cur_step is not None:
            step_label: str | None = f"第 {cur_step.n} 步"
        elif cur_section == "appendix" and cur_appendix:
            step_label = f"附录 {cur_appendix}"
        else:
            step_label = None

        item = Item(idx, im.group("marker"), path, desc,
                    im.group("checked").lower() == "x", step_label,
                    "source" if is_source_path(path) else "doc", linked)
        all_items.append(item)
        if cur_step is not None:
            cur_step.items.append(item)

    if time_header:
        meta["time_table"] = {"header": time_header, "rows": time_rows}
    return steps, all_items, meta


def load_skeleton_files(path: Path) -> tuple[set[str], dict]:
    """读 skeleton.json 的 files[]，返回 (路径集合, 元信息)。

    元信息含 scope（骨架生成时的 include/exclude 范围），清单验收自动继承，
    保证"按后端生成的骨架"与"只写后端的清单"用同一口径判定覆盖。
    """
    sk = json.loads(path.read_text(encoding="utf-8"))
    files = {(f.get("path") or "").replace("\\", "/") for f in sk.get("files", []) if f.get("path")}
    return files, {
        "total_files": sk.get("total_files"),
        "project_root": sk.get("project_root"),
        "skipped_test_files": sk.get("skipped_test_files"),
        "scope": sk.get("scope") or {},
    }


def scan_project_sources(root: Path, include: str | None = None,
                         exclude: str | None = None) -> set[str]:
    """扫描项目源码（跳过构建产物与测试目录），作为无骨架时的覆盖基准。

    include/exclude 为范围过滤（前后端分离项目只算后端），语义与骨架一致。
    """
    out: set[str] = set()
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if any(part in SKIP_DIRS for part in rel.split("/")):
            continue
        if p.suffix.lower() not in SOURCE_EXT:
            continue
        if is_test_path(rel):
            continue
        if not in_scope(rel, include, exclude):
            continue
        out.add(rel)
    return out


def parse_hours(cell: str) -> float | None:
    c = cell.replace("*", "").strip()
    if not c or c in ("—", "-", "–"):
        return 0.0
    m = HOURS_IN_COLUMN.search(c)
    return float(m.group("h")) if m else None


def parse_int(cell: str) -> int | None:
    c = re.sub(r"[*,\s]", "", cell)
    if not c or c in ("—", "-", "–"):
        return 0
    return int(c) if c.isdigit() else None


# ---------------------------------------------------------------------------
# 检查
# ---------------------------------------------------------------------------


def check_format(items: list[Item], report: Report) -> None:
    """C1：条目行格式。"""
    bad: list[str] = []
    for it in items:
        reasons = []
        if not it.desc:
            reasons.append("缺少『— 一句说明』")
        if not re.search(r"\.\w+$", it.path):
            reasons.append(f"路径不像文件: {it.path[:50]}")
        if it.path.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", it.path):
            reasons.append(f"绝对路径: {it.path[:50]}")
        if ".." in Path(it.path).parts:
            reasons.append(f"含路径穿越: {it.path[:50]}")
        if it.is_source and not it.linked:
            reasons.append("源文件条目必须写成可点击链接 `[path](path)`")
        if reasons:
            bad.append(f"L{it.line_no} {'；'.join(reasons)}")
    if bad:
        report.add(FAIL, "C1", f"条目行格式不合规 {len(bad)} 处", bad[:15])
    else:
        report.add(PASS, "C1", f"条目行格式合规（{len(items)} 条）")


def check_coverage(items: list[Item], required: set[str], source_name: str,
                   report: Report, project_root: Path | None = None) -> None:
    """C2：全量覆盖。

    当"缺文件"与"多条目"同时出现且成对（文件名仅大小写不同）时，真正的问题是清单
    路径写错了，不是骨架漏收——必须在提示里点破，否则用户会去"补文件"而不是"改路径"。
    """
    listed = {i.path for i in items if i.is_source}
    missing = sorted(required - listed)
    extra = sorted(listed - required)
    if missing:
        details = missing[:20]
        # 大小写成对的诊断：missing 与 extra 里存在"仅大小写不同"的配对
        pair_hint: list[str] = []
        extra_lower = {e.lower(): e for e in extra}
        for m in missing:
            hit = extra_lower.get(m.lower())
            if hit:
                pair_hint.append(f"  {hit} ↔ {m}（仅大小写不同，疑似清单路径写错）")
        if pair_hint:
            details = pair_hint[:10] + ["其余缺失："] + missing[:10]
        report.add(FAIL, "C2",
                   f"全量覆盖缺 {len(missing)} 个文件（基准：{source_name} 的 {len(required)} 个）",
                   details)
    else:
        extra_note = ""
        if extra:
            extra_note = f"；清单另有 {len(extra)} 个不在基准中的条目（见 W1）"
        report.add(PASS, "C2",
                   f"全量覆盖达标（基准 {len(required)} 个文件全部在清单中{extra_note}）")


def check_scope(items: list[Item], include: str | None, exclude: str | None,
                report: Report) -> None:
    """C11：清单条目不得越出声明范围（如"只要后端"却写了前端文件）。

    这是范围承诺的守卫：用户明确"清单只覆盖后端"时，前端条目混进来不是小事——
    它会带偏精读顺序（读者被前端组件绊住），也让后续"全量覆盖"的语义含混。
    """
    if not include and not exclude:
        report.add(PASS, "C11", "未声明范围过滤（全仓覆盖）")
        return
    out = [f"L{i.line_no} {i.path}" for i in items
           if i.is_source and not in_scope(i.path, include, exclude)]
    scope_desc = f"include={include or '-'} exclude={exclude or '-'}"
    if out:
        report.add(FAIL, "C11",
                   f"清单有 {len(out)} 个条目越出声明范围（{scope_desc}）", out[:20])
    else:
        report.add(PASS, "C11", f"清单条目全部在声明范围内（{scope_desc}）")


def check_duplicates(items: list[Item], report: Report) -> None:
    """C3：重复条目。"""
    seen: dict[str, list[int]] = {}
    for it in items:
        if it.is_source:
            seen.setdefault(it.path, []).append(it.line_no)
    dup = {p: ln for p, ln in seen.items() if len(ln) > 1}
    if dup:
        details = [f"{p} 出现在 L{', L'.join(map(str, ln))}" for p, ln in list(dup.items())[:15]]
        report.add(FAIL, "C3", f"重复条目 {len(dup)} 个（同一文件列了多次）", details)
    else:
        report.add(PASS, "C3", "无重复条目")


def check_step_titles(steps: list[Step], report: Report) -> None:
    """C4：步标题声明的文件数 == 实际源文件条目数。"""
    bad: list[str] = []
    for st in steps:
        actual = len(st.source_items)
        if st.declared_files is None:
            if st.n == 0:
                if actual != 0:
                    bad.append(f"L{st.line_no} 第 0 步应为 0 文件，实际 {actual} 个源文件条目")
                continue
            bad.append(f"L{st.line_no} 第 {st.n} 步标题缺少『（N 文件』声明")
            continue
        if st.declared_files != actual:
            bad.append(f"L{st.line_no} 第 {st.n} 步标题写 {st.declared_files} 文件，"
                       f"实际 {actual} 个源文件条目")
    if bad:
        report.add(FAIL, "C4", f"步标题文件数与实际不符 {len(bad)} 处", bad)
    else:
        report.add(PASS, "C4", f"步标题文件数全部自洽（{len(steps)} 步）")


def check_time_table(steps: list[Step], meta: dict, total_source: int,
                     report: Report) -> None:
    """C5/C6/C7：时间估算表逐行对账 + 合计 + 耗时。"""
    tt = meta.get("time_table")
    if not tt:
        report.add(FAIL, "C5", "未找到时间估算总表（需含表头『步骤 | 模块 | 文件数 | ⭐⭐ | ⭐ | · | ○ | 估算耗时』）")
        report.add(FAIL, "C6", "无时间估算总表，无法对账合计")
        report.add(FAIL, "C7", "无时间估算总表，无法对账耗时")
        return

    by_n = {st.n: st for st in steps}
    row_fail: list[str] = []
    sum_files = 0
    sum_tiers = {t: 0 for t in TIER_COLUMNS}
    sum_hours = 0.0
    seen_steps: list[int] = []
    total_row: dict | None = None
    hours_missing: list[str] = []

    if not tt["rows"]:
        # 只有表头没有数据行（或整表被删剩表头）：必须报 FAIL，不能因为"没有行可对账"而静默 PASS
        report.add(FAIL, "C5", "时间估算总表没有数据行（只有表头）")

    for row in tt["rows"]:
        cells = row["cells"]
        first = row["first"]
        if first == "合计":
            total_row = row
            continue
        m = re.search(r"第\s*(\d+)\s*步", first)
        if not m:
            row_fail.append(f"L{row['line_no']} 首列无法识别步号: {first}")
            continue
        n = int(m.group(1))
        seen_steps.append(n)
        st = by_n.get(n)
        if st is None:
            row_fail.append(f"L{row['line_no']} 时间表有第 {n} 步，但清单里没有『## 第 {n} 步』章节")
            continue
        if len(cells) < 8:
            row_fail.append(f"L{row['line_no']} 第 {n} 步行列数不足（{len(cells)} < 8）")
            continue
        declared = parse_int(cells[2])
        actual = len(st.source_items)
        if declared is None:
            row_fail.append(f"L{row['line_no']} 第 {n} 步文件数列无法解析: {cells[2]}")
        elif declared != actual:
            row_fail.append(f"L{row['line_no']} 第 {n} 步文件数写 {declared}，实际 {actual}")
        else:
            sum_files += declared

        tier_actual = st.tier_counts()
        for col, tier in enumerate(TIER_COLUMNS, start=3):
            dv = parse_int(cells[col])
            av = tier_actual[tier]
            if dv is None:
                row_fail.append(f"L{row['line_no']} 第 {n} 步 {tier} 列无法解析: {cells[col]}")
                continue
            if dv != av:
                row_fail.append(f"L{row['line_no']} 第 {n} 步 {tier} 列写 {dv}，实际 {av}")
            sum_tiers[tier] += dv

        hv = parse_hours(cells[7])
        if hv is None:
            hours_missing.append(f"L{row['line_no']} 第 {n} 步耗时可解析")
        else:
            sum_hours += hv

    if row_fail:
        report.add(FAIL, "C5", f"时间估算表逐行对账不符 {len(row_fail)} 处", row_fail[:20])
    else:
        report.add(PASS, "C5", f"时间估算表逐行对账通过（{len(seen_steps)} 行）")

    # 缺行：清单有该步但时间表没列
    missing_rows = sorted(set(by_n) - set(seen_steps))
    if missing_rows:
        row_fail2 = [f"第 {n} 步在清单里但时间估算表没有对应行" for n in missing_rows]
        report.add(FAIL, "C5", "时间估算表漏行", row_fail2)

    # C6：合计
    c6: list[str] = []
    if total_row is None:
        c6.append("缺少『合计』行")
    else:
        cells = total_row["cells"]
        t_files = parse_int(cells[2]) if len(cells) > 2 else None
        actual_total = total_source
        if t_files != actual_total:
            c6.append(f"合计文件数写 {t_files}，清单实际源文件条目 {actual_total}")
        if t_files is not None and sum_files and t_files != sum_files:
            c6.append(f"合计文件数 {t_files} ≠ 各行之和 {sum_files}")
        if len(cells) >= 7:
            for col, tier in enumerate(TIER_COLUMNS, start=3):
                tv = parse_int(cells[col])
                if tv is not None and tv != sum_tiers[tier]:
                    c6.append(f"合计 {tier} 列写 {tv}，各行之和 {sum_tiers[tier]}")
                av = sum(1 for i in _all_source_items if i.marker == tier)
                if tv is not None and tv != av:
                    c6.append(f"合计 {tier} 列写 {tv}，清单实际 {av}")
    if meta.get("head_total") is not None:
        if meta["head_total"] != total_source:
            c6.append(f"头部声明『全部 {meta['head_total']} 个源文件』与清单实际 {total_source} 不符")
    b_rows = meta.get("appendix_b_rows") or []
    if b_rows and len(b_rows) != total_source:
        c6.append(f"附录 B 有 {len(b_rows)} 行，清单源文件条目 {total_source}")
    if c6:
        report.add(FAIL, "C6", f"合计/总数不自洽 {len(c6)} 处", c6[:20])
    else:
        report.add(PASS, "C6", f"合计与总数自洽（源文件 {total_source} 个）")

    # C7：耗时
    c7: list[str] = []
    if total_row is None:
        c7.append("缺少『合计』行，无法对账耗时合计")
    elif len(total_row["cells"]) >= 8:
        th = parse_hours(total_row["cells"][7])
        if th is None:
            c7.append("合计耗时无法解析")
        elif abs(th - sum_hours) > 0.1:
            c7.append(f"合计耗时写 {th}h，各行之和 {sum_hours}h（容差 0.1h）")
    else:
        c7.append("合计行列数不足，无法解析耗时")
    if hours_missing:
        c7.append(f"{len(hours_missing)} 行耗时无法解析")
    if c7:
        report.add(FAIL, "C7", f"耗时对账不符 {len(c7)} 处", c7)
    else:
        report.add(PASS, "C7", f"耗时合计与各行之和一致（{sum_hours}h）")


_all_source_items: list[Item] = []


def check_appendix_b(items: list[Item], meta: dict, report: Report) -> None:
    """C8：附录 B 编号连续、行数一致、与主体一一对应、无重复。"""
    rows = meta.get("appendix_b_rows") or []
    if not rows:
        report.add(FAIL, "C8", "未找到附录 B 全量文件核对表（需 `| # | 文件 | 步 |` 表格）")
        return
    problems: list[str] = []
    idxs = [r["idx"] for r in rows]
    if idxs != list(range(1, len(idxs) + 1)):
        bad_at = next((i for i, (a, b) in enumerate(zip(idxs, range(1, len(idxs) + 1))) if a != b), 0)
        problems.append(f"编号不连续：第 {bad_at + 1} 行应为 {bad_at + 1}，实际 {idxs[bad_at] if bad_at < len(idxs) else '缺'}")

    source_items = [i for i in items if i.is_source]
    if len(rows) != len(source_items):
        problems.append(f"行数 {len(rows)} ≠ 清单源文件条目 {len(source_items)}")

    # 与主体条目一一对应：附录 B 用短路径，按"路径后缀匹配"对齐
    main_paths = [i.path for i in source_items]
    used: set[int] = set()
    unmatched: list[str] = []
    for r in rows:
        f = normalize_path(r["file"])
        hit = None
        for j, p in enumerate(main_paths):
            if j in used:
                continue
            if p == f or p.endswith("/" + f) or Path(p).name == f or p.endswith("/" + f.split("/")[-1]):
                hit = j
                break
        if hit is None:
            unmatched.append(f"L{r['line_no']} {f} 在主体条目中找不到对应项")
        else:
            used.add(hit)
    if unmatched:
        problems.append(f"{len(unmatched)} 行在主体中无对应项")
    dup_rows = len(rows) - len({normalize_path(r["file"]) for r in rows})
    if dup_rows:
        problems.append(f"重复行 {dup_rows} 行")

    if problems:
        report.add(FAIL, "C8", f"附录 B 核对表有问题 {len(problems)} 类", problems + unmatched[:10])
    else:
        report.add(PASS, "C8", f"附录 B 核对表自洽（{len(rows)} 行，编号 1..{len(rows)} 连续）")


def check_selfcheck(steps: list[Step], report: Report) -> None:
    """C9：每一步都有自检题块。"""
    missing = [f"L{st.line_no} 第 {st.n} 步缺 `**自检题**` 块（{len(st.source_items)} 个文件读完无处验收）"
               for st in steps if not st.has_selfcheck]
    if missing:
        report.add(FAIL, "C9", f"缺自检题 {len(missing)} 步", missing)
    else:
        report.add(PASS, "C9", f"每步都有自检题（{len(steps)} 步）")


def check_appendix_c(meta: dict, report: Report) -> None:
    """C10：附录 C 三条路径齐备。"""
    if not meta.get("has_appendix_c"):
        report.add(FAIL, "C10", "缺少附录 C『三条精读路径』章节")
        return
    found = {kw for kw, _ in meta.get("appendix_c_paths") or []}
    missing = [kw for kw in ("速览", "主线", "全量") if kw not in found]
    if missing:
        report.add(FAIL, "C10", f"附录 C 缺路径: {'、'.join(missing)}")
    else:
        report.add(PASS, "C10", "附录 C 三条精读路径齐备（速览/主线/全量）")


def check_step0_sections(steps: list[Step], report: Report) -> None:
    """C12：第 0 步必须包含自足版全局认知四节（项目一句话/核心概念表/主链路/项目字典表）。"""
    step0 = next((st for st in steps if st.n == 0), None)
    if step0 is None:
        report.add(FAIL, "C12", "缺少第 0 步，无法检查自足版全局认知四节")
        return
    body_lines: list[str] = []
    for ln in step0.body:
        if ln.strip().startswith("**自检题**"):
            break
        body_lines.append(ln)
    # 只认标题型行（### / **...**），避免把正文或文档链接里的关键词当成四节
    body = "\n".join(
        ln.strip() for ln in body_lines
        if ln.strip().startswith("#") or ln.strip().startswith("**")
    )
    markers = {
        "项目一句话": ("项目一句话", "项目是什么", "一句话"),
        "核心概念表": ("核心概念表", "核心概念"),
        "主链路速览": ("主链路",),
        "项目字典表": ("项目字典表", "项目字典", "字典表"),
    }
    missing = [name for name, keys in markers.items() if not any(k in body for k in keys)]
    if missing:
        report.add(FAIL, "C12",
                   f"第 0 步自足版全局认知缺 {len(missing)} 节: {'、'.join(missing)}")
    else:
        report.add(PASS, "C12", "第 0 步四节齐备（项目一句话/核心概念表/主链路/项目字典表）")


def check_header_declarations(text: str, report: Report) -> None:
    """C13：头部 blockquote 必须含覆盖范围（全部 N 个源文件）/ 分工定位 / 说明来源。"""
    header_text = text.split("\n## ", 1)[0]
    blockquote_lines = [ln.strip() for ln in header_text.split("\n") if ln.strip().startswith(">")]
    has_total = any(HEADER_TOTAL_RE.search(ln) for ln in blockquote_lines)
    has_role = any("分工定位" in ln for ln in blockquote_lines)
    has_source = any("说明来源" in ln for ln in blockquote_lines)
    missing = []
    if not has_total:
        missing.append("覆盖范围（全部 N 个源文件）")
    if not has_role:
        missing.append("分工定位")
    if not has_source:
        missing.append("说明来源")
    if missing:
        report.add(FAIL, "C13", f"头部三行声明缺失: {'、'.join(missing)}")
    else:
        report.add(PASS, "C13", "头部三行声明齐备（覆盖范围/分工定位/说明来源）")


def check_appendix_a(meta: dict, report: Report) -> None:
    """C14：附录 A『配置与数据文件』章节必须存在。"""
    if meta.get("has_appendix_a"):
        report.add(PASS, "C14", "附录 A 配置与数据文件章节存在")
    else:
        report.add(FAIL, "C14", "缺少附录 A『配置与数据文件』章节")


def check_warnings(items: list[Item], required: set[str], project_root: Path | None,
                   steps: list[Step], report: Report) -> None:
    """W1/W2/W3：覆盖外条目、死链、结构异常。

    W2 还会检测**大小写不敏感命中但大小写不同**的情况：Windows/macOS 默认文件系统
    大小写不敏感，`unLock.lua` 能打开 `unlock.lua`，但 Linux（部署环境）会直接
    ClassPathResource 找不到。这类"本地能跑、上线炸"的路径错误必须在清单阶段抓出来。
    """
    listed = {i.path for i in items if i.is_source}
    outside = sorted(listed - required)
    if outside:
        report.add(WARN, "W1", f"清单有 {len(outside)} 个条目不在覆盖基准中（骨架不支持的扩展名或被跳过）",
                   outside[:15])

    if project_root is not None and project_root.is_dir():
        dead: list[str] = []
        case_mismatch: list[str] = []
        # 建立"小写路径 -> 真实路径"映射，用于大小写诊断（仅在有可疑路径时才建，避免无谓 IO）
        for it in items:
            if not it.is_source:
                continue
            target = project_root / it.path
            if target.is_file():
                # 大小写精确校验：逐段比较真实目录项名
                real = _resolve_real_case(project_root, it.path)
                if real is not None and real != it.path:
                    case_mismatch.append(
                        f"L{it.line_no} 清单写 {it.path}，磁盘实际是 {real}"
                        "（Windows 能打开、Linux 会找不到）")
                continue
            dead.append(f"L{it.line_no} {it.path}")
        if dead:
            report.add(WARN, "W2", f"{len(dead)} 个条目路径在项目根下不存在（死链）", dead[:15])
        if case_mismatch:
            # FAIL 而非 WARN：Windows/macOS 能打开，Linux 部署必炸（ClassPathResource 找不到），
            # 这类"本地能跑、上线失败"的路径错误必须在清单阶段拦住
            report.add(FAIL, "W4",
                       f"{len(case_mismatch)} 个条目路径大小写与磁盘不一致（Linux 上会找不到）",
                       case_mismatch[:15])

    struct: list[str] = []
    if not any(i.marker == "⭐⭐" for i in items if i.is_source):
        struct.append("没有任何 ⭐⭐ 条目——分级形同虚设")
    if not any(st.n == 0 for st in steps):
        struct.append("缺少第 0 步全局认知章节")
    if struct:
        report.add(WARN, "W3", "结构异常", struct)


def _resolve_real_case(root: Path, rel: str) -> str | None:
    """逐段解析真实文件名大小写，返回磁盘上的真实相对路径；任一段不存在返回 None。

    Windows/macOS 文件系统大小写不敏感，`(root / "unLock.lua").is_file()` 会返回 True
    即使磁盘上是 `unlock.lua`——所以只能逐段比对目录项真实名称。
    """
    cur = root
    real_parts: list[str] = []
    for part in rel.replace("\\", "/").split("/"):
        if part in ("", "."):
            continue
        try:
            entries = {e.name for e in cur.iterdir()}
        except OSError:
            return None
        if part in entries:
            real_parts.append(part)
            cur = cur / part
            continue
        # 精确名不存在，试大小写不敏感匹配
        lowered = {e.lower(): e for e in entries}
        actual = lowered.get(part.lower())
        if actual is None:
            return None
        real_parts.append(actual)
        cur = cur / actual
    return "/".join(real_parts) if real_parts else None


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(
        description="STUDY_CHECKLIST.md 机器验收：全量覆盖 + 数字自洽 + 格式合规",
    )
    parser.add_argument("--checklist", required=True, help="STUDY_CHECKLIST.md 路径")
    parser.add_argument("--skeleton", default=None,
                        help="skeleton.json 路径（提供则用它做全量覆盖基准）")
    parser.add_argument("--project-root", default=None,
                        help="项目根目录（校验路径存在性；无骨架时用它扫源码做覆盖基准）")
    parser.add_argument("--task-id", default=None,
                        help="任务隔离 ID（可选，与 extract_skeleton.py 一致时可省略 --skeleton）")
    parser.add_argument("--include", default=None,
                        help="只覆盖匹配的目录段/文件名，逗号分隔（如 backend,server）；"
                             "不传时自动继承 --skeleton 里记录的 scope")
    parser.add_argument("--exclude", default=None,
                        help="排除匹配的目录段/文件名，逗号分隔（如 frontend,web,admin）；"
                             "不传时自动继承 --skeleton 里记录的 scope")
    args = parser.parse_args()

    cl_path = Path(args.checklist).resolve()
    if not cl_path.is_file():
        print(f"[ERROR] 清单不存在: {cl_path}", file=sys.stderr)
        return 2
    try:
        text = cl_path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"[ERROR] 读取失败: {exc}", file=sys.stderr)
        return 2

    project_root = Path(args.project_root).resolve() if args.project_root else None
    if project_root is not None and not project_root.is_dir():
        print(f"[ERROR] 项目根不存在: {project_root}", file=sys.stderr)
        return 2

    sk_path: Path | None = None
    if args.skeleton:
        sk_path = Path(args.skeleton).resolve()
    elif args.task_id:
        sk_path = Path(__file__).resolve().parent.parent / ".work" / args.task_id / "skeleton.json"
    if sk_path is not None and not sk_path.is_file():
        print(f"[ERROR] 骨架不存在: {sk_path}", file=sys.stderr)
        return 2

    steps, items, meta = parse_checklist(text)
    if not items:
        print("[ERROR] 未解析到任何清单条目（格式应为 `- [ ] ⭐ 路径 — 说明`）", file=sys.stderr)
        return 2

    global _all_source_items
    _all_source_items = [i for i in items if i.is_source]
    total_source = len(_all_source_items)

    skeleton_meta: dict = {}
    # 范围优先级：显式 CLI 参数 > 骨架里记录的 scope > 不过滤
    include, exclude = args.include, args.exclude
    if sk_path is not None:
        try:
            required, skeleton_meta = load_skeleton_files(sk_path)
        except (OSError, ValueError) as exc:
            print(f"[ERROR] 骨架解析失败: {exc}", file=sys.stderr)
            return 2
        source_name = f"skeleton.json"
        recorded_scope = skeleton_meta.get("scope") or {}
        if include is None and recorded_scope.get("include"):
            include = ",".join(recorded_scope["include"])
        if exclude is None and recorded_scope.get("exclude"):
            exclude = ",".join(recorded_scope["exclude"])
        if project_root and skeleton_meta.get("project_root"):
            recorded = Path(str(skeleton_meta["project_root"])).resolve().as_posix()
            if recorded != project_root.as_posix():
                print(f"[WARN] 骨架记录的项目是 {recorded}，本次 --project-root 是 "
                      f"{project_root.as_posix()}（确认是否拿错骨架）", file=sys.stderr)
    elif project_root is not None:
        required = scan_project_sources(project_root, include, exclude)
        source_name = f"项目源码扫描（{project_root.as_posix()}）"
    else:
        print("[ERROR] 需提供 --skeleton 或 --project-root 之一作为覆盖基准", file=sys.stderr)
        return 2

    report = Report()
    print("=== STUDY_CHECKLIST 自检 ===")
    print(f"清单      : {cl_path}")
    if sk_path is not None:
        print(f"骨架      : {sk_path}")
    if project_root is not None:
        print(f"项目根    : {project_root.as_posix()}")
    if include or exclude:
        print(f"范围过滤  : include={include or '-'} | exclude={exclude or '-'}"
              f"（自动继承骨架 scope 时无来源标注）")
    print(f"清单条目  : {len(items)} 条（源文件 {total_source}，文档/配置 {len(items) - total_source}）")
    print(f"覆盖基准  : {len(required)} 个文件（{source_name}）")
    print(f"章节      : {len(steps)} 步 | 附录 B {len(meta.get('appendix_b_rows') or [])} 行")
    print()

    check_format(items, report)
    check_coverage(items, required, source_name, report, project_root)
    check_duplicates(items, report)
    check_step_titles(steps, report)
    check_time_table(steps, meta, total_source, report)
    check_appendix_b(items, meta, report)
    check_selfcheck(steps, report)
    check_appendix_c(meta, report)
    check_scope(items, include, exclude, report)
    check_step0_sections(steps, report)
    check_header_declarations(text, report)
    check_appendix_a(meta, report)
    check_warnings(items, required, project_root, steps, report)

    report.print()
    n_pass = sum(1 for r in report.rows if r[0] == PASS)
    n_fail = len(report.fails)
    n_warn = len(report.warns)
    print(f"\n=== 结果: {n_pass} PASS, {n_fail} FAIL, {n_warn} WARN ===")
    if n_fail:
        print("提示：FAIL 项需修正后复检；WARN 项需在交付报告中逐条说明理由。")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
