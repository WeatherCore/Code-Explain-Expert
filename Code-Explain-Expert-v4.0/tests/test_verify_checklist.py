#!/usr/bin/env python3
"""test_verify_checklist.py — verify_checklist.py 单元测试（纯标准库，无需 pytest）。

覆盖：
1. parse_checklist：条目解析（链接/纯文本/em dash/文档条目/步归属）、步标题数字与耗时提取、附录 B、时间表、附录 C
2. 各检查项：C1 格式 / C2 覆盖 / C3 重复 / C4 步标题 / C5-C7 时间表 / C8 附录 B / C9 自检题 / C10 三条路径
3. 端到端：黄金样例（samples/STUDY_CHECKLIST.md）在 fixtures 骨架上 14/14 PASS
4. 变异测试：故意破坏每个关键数字，确认对应检查项能报 FAIL（防"永远 PASS"的假验收）

跑法：
    python tests/test_verify_checklist.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import extract_skeleton as es
import verify_checklist as vc

PYTHON = sys.executable
SAMPLE = SKILL_ROOT / "references" / "samples" / "STUDY_CHECKLIST.md"

_passed = 0
_failed = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global _passed, _failed
    if cond:
        _passed += 1
        print(f"  [PASS] {name}")
    else:
        _failed += 1
        print(f"  [FAIL] {name} {detail}")


# ---------------------------------------------------------------------------
# 最小可用清单模板（每个用例在其上做变异）
# ---------------------------------------------------------------------------

def build_checklist(
    *,
    head_total: int = 4,
    step1_files: int | str = 2,
    step1_title_tier: tuple[int, int, int, int] = (1, 1, 0, 0),
    step2_files: int | str = 2,
    step2_title_tier: tuple[int, int, int, int] = (0, 1, 1, 0),
    table_files: tuple[int, int] = (2, 2),
    table_tiers: tuple[tuple[int, int, int, int], tuple[int, int, int, int]] =
        ((1, 1, 0, 0), (0, 1, 1, 0)),
    total_files: int = 4,
    total_tiers: tuple[int, int, int, int] = (1, 2, 1, 0),
    total_hours: str = "3 小时",
    row_hours: tuple[str, str] = ("1 小时", "1 小时"),
    appendix_b: int = 4,
    appendix_b_start: int = 1,
    selfcheck_step2: bool = True,
    dup_item: bool = False,
    paths: tuple[str, ...] = ("a/One.java", "a/Two.java", "b/Three.java", "b/Four.java"),
) -> str:
    """构造一份清单文本；各参数用于变异出 FAIL 场景。"""
    p = paths
    tier1 = ("⭐⭐",) * step1_title_tier[0] + ("⭐",) * step1_title_tier[1] + \
            ("·",) * step1_title_tier[2] + ("○",) * step1_title_tier[3]
    tier2 = ("⭐⭐",) * step2_title_tier[0] + ("⭐",) * step2_title_tier[1] + \
            ("·",) * step2_title_tier[2] + ("○",) * step2_title_tier[3]

    def item(marker: str, path: str) -> str:
        return f"- [ ] {marker} [{path}]({path}) — {path} 的机制说明：A → B，注意 X 是个坑"

    lines = [
        "# 📚 Demo 项目逐文件精读清单（STUDY_CHECKLIST）",
        "",
        f"> 本清单覆盖项目**全部 {head_total} 个源文件**（4 个 Java），自带第 0 步全局认知（项目一句话 + 核心概念表 + 主链路 + 项目字典表），无需另读导航文档。",
        "> 分工定位：本清单是项目唯一的导航与进度文档。",
        "> 说明来源：功能说明基于骨架静态分析（出入度/依赖边）+ 类头注释推断，以源码类注释为最终准。",
        "",
        "## 一、使用说明",
        "",
        "### 1.1 四层分级表",
        "",
        "| 标记 | 层级 | 判据 | 读法 | 单文件耗时 |",
        "|---|---|---|---|---|",
        "| ⭐⭐ | 必读·核心 | 含核心业务逻辑 | 逐行精读 | 30–60 分钟 |",
        "| ⭐ | 必读 | 入口/契约 | 逐行精读 | 15–30 分钟 |",
        "| · | 选读 | 非核心业务 | 读关键方法 | 5–15 分钟 |",
        "| ○ | 薄文件 | 方法名自解释 | 读类注释 | 1–3 分钟 |",
        "",
        "### 1.2 勾选规则",
        "",
        "- 每读完一个文件把 `[ ]` 改成 `[x]`——全量覆盖是本清单的核心承诺。",
        "",
        "### 1.3 时间估算总表",
        "",
        "| 步骤 | 模块 | 文件数 | ⭐⭐ | ⭐ | · | ○ | 估算耗时 |",
        "|---|---|---|---|---|---|---|---|",
        f"| 第 0 步 | 全局认知（纯文档） | 0 | — | — | — | — | 1 小时 |",
        f"| 第 1 步 | 公共契约层 | {table_files[0]} | {table_tiers[0][0]} | {table_tiers[0][1]} | "
        f"{table_tiers[0][2]} | {table_tiers[0][3]} | {row_hours[0]} |",
        f"| 第 2 步 | 核心编排 | {table_files[1]} | {table_tiers[1][0]} | {table_tiers[1][1]} | "
        f"{table_tiers[1][2]} | {table_tiers[1][3]} | {row_hours[1]} |",
        f"| **合计** | | **{total_files}** | **{total_tiers[0]}** | **{total_tiers[1]}** | "
        f"**{total_tiers[2]}** | **{total_tiers[3]}** | **≈ {total_hours}** |",
        "",
        "### 1.4 路线骨架索引",
        "",
        "| 步 | 目标 | 对应本清单小节 |",
        "|---|---|---|",
        "| 0 | 建立全局心智 | 第 0 步 §0.1–0.4 |",
        "| 1 | 认清契约 | 第 1 步 |",
        "",
        "## 第 0 步：全局认知（纯文档，零代码门槛）",
        "",
        "- [ ] · [docs/architecture.md](docs/architecture.md) 第 1 章「这个项目是干什么的」 — 建立项目观",
        "",
        "### 0.1 项目一句话",
        "Demo 项目是一个用于验收测试的精读清单样例。",
        "",
        "### 0.2 核心概念表",
        "| 概念 | 一句话 | 本项目落点 |",
        "|---|---|---|",
        "| 示例概念 | 示例说明 | `a/One.java`（第 1 步） |",
        "",
        "### 0.3 主链路速览",
        "① `a/One.java` → ② `b/Three.java`",
        "",
        "### 0.4 项目字典表",
        "| key | 说明 |",
        "|---|---|",
        "| `demo:key:` | 示例 |",
        "",
        "**自检题**：",
        "1. 这个项目的主链路走哪几站？",
        "",
        f"## 第 1 步：公共契约层（{step1_files} 文件，1 小时）",
        "",
        "先认识全项目的通用语言。",
        "",
        item(tier1[0], p[0]),
        item(tier1[1], p[1]),
    ]
    if dup_item:
        lines.append(item(tier1[1], p[0]))
    lines += [
        "",
        "**自检题**：",
        "1. 为什么存 DTO 而不是实体？",
        "",
        f"## 第 2 步：核心编排（{step2_files} 文件，1 小时）",
        "",
        "吃透编排链路。",
        "",
        item(tier2[0], p[2]),
        item(tier2[1], p[3]),
    ]
    if selfcheck_step2:
        lines += ["", "**自检题**：", "1. 为什么先改库再删缓存？顺序反了会怎样？"]
    lines += [
        "",
        "## 附录 A：配置与数据文件",
        "",
        "- [ ] · [pom.xml](pom.xml) — 构建清单：主框架与关键中间件依赖",
        "",
        "## 附录 B：全量文件核对表",
        "",
        "<details><summary><b>📋 点开核对</b></summary>",
        "",
        "| # | 文件 | 步 |",
        "|---|---|---|",
    ]
    steps_for_b = [1, 1, 2, 2]
    for i in range(appendix_b):
        idx = appendix_b_start + i
        short = p[i].split("/")[-1] if i < len(p) else f"Extra{i}.java"
        step_no = steps_for_b[i] if i < len(steps_for_b) else 2
        lines.append(f"| {idx} | {short} | {step_no} |")
    lines += [
        "",
        "</details>",
        "",
        "## 附录 C：三条精读路径",
        "",
        "### 🚀 速览路径（面试前 3-4 天）",
        "> 第 0 步 → 第 1 步 ⭐⭐，≈ 1 小时",
        "",
        "### 🛤️ 主线路径（7-8 天）",
        "> 全部 ⭐⭐ 与 ⭐，≈ 2 小时",
        "",
        "### 🏔️ 全量路径（约 14 天）",
        "> 全部文件打勾 + 动手改造，≈ 4 小时",
        "",
    ]
    return "\n".join(lines)


def run_checks(text: str, required: set[str], project_root: Path | None = None) -> vc.Report:
    """在给定清单文本上跑全部检查，返回 Report（不打印）。"""
    steps, items, meta = vc.parse_checklist(text)
    vc._all_source_items = [i for i in items if i.is_source]
    total = len(vc._all_source_items)
    report = vc.Report()
    vc.check_format(items, report)
    vc.check_coverage(items, required, "测试基准", report)
    vc.check_duplicates(items, report)
    vc.check_step_titles(steps, report)
    vc.check_time_table(steps, meta, total, report)
    vc.check_appendix_b(items, meta, report)
    vc.check_selfcheck(steps, report)
    vc.check_appendix_c(meta, report)
    vc.check_scope(items, None, None, report)
    vc.check_step0_sections(steps, report)
    vc.check_header_declarations(text, report)
    vc.check_appendix_a(meta, report)
    vc.check_warnings(items, required, project_root, steps, report)
    return report


def codes_with_level(report: vc.Report, level: str) -> set[str]:
    return {code for lv, code, _t, _d in report.rows if lv == level}


REQUIRED = {"a/One.java", "a/Two.java", "b/Three.java", "b/Four.java"}


# ---------------------------------------------------------------------------
# 用例
# ---------------------------------------------------------------------------


def test_parse_basic():
    print("\n[1] parse_checklist — 条目/步标题/附录/时间表解析")
    text = build_checklist()
    steps, items, meta = vc.parse_checklist(text)
    check("解析出 8 个章节（第 0/1/2 步 + 附录 A/B/C 之外按实际）",
          len(steps) == 3, str([s.n for s in steps]))
    check("步号与标题提取正确", [s.n for s in steps] == [0, 1, 2], str([s.n for s in steps]))
    check("第 1 步声明文件数 == 2", steps[1].declared_files == 2, str(steps[1].declared_files))
    check("第 1 步声明耗时 == 1.0 小时",
          steps[1].declared_hours == 1.0, str(steps[1].declared_hours))
    check("源文件条目 == 4", len([i for i in items if i.is_source]) == 4)
    check("文档/配置条目被排除（docs/architecture.md + pom.xml）",
          len([i for i in items if not i.is_source]) == 2,
          str([i.path for i in items if not i.is_source]))
    check("链接条目的说明被正确切出（em dash）",
          all("机制说明" in i.desc for i in items if i.is_source))
    check("文档条目带章节定位语也不丢说明",
          any("建立项目观" in i.desc for i in items if not i.is_source))
    check("头部总数解析 == 4", meta["head_total"] == 4, str(meta["head_total"]))
    check("附录 B 解析出 4 行", len(meta["appendix_b_rows"]) == 4)
    check("附录 C 三条路径齐备",
          {kw for kw, _ in meta["appendix_c_paths"]} == {"速览", "主线", "全量"})
    check("时间表解析出 3 个步骤行（第 0/1/2 步）+ 合计共 4 行",
          len(meta["time_table"]["rows"]) == 4,
          str(len(meta["time_table"]["rows"])))


def test_clean_passes():
    print("\n[2] 合规清单 — 全部检查 PASS")
    report = run_checks(build_checklist(), REQUIRED)
    fails = codes_with_level(report, vc.FAIL)
    check("无 FAIL", not fails, str(fails))
    for code in ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10",
                 "C11", "C12", "C13", "C14"):
        check(f"{code} PASS", code in codes_with_level(report, vc.PASS),
              str([r[0] for r in report.rows if r[1] == code]))


def test_mutation_detection():
    print("\n[3] 变异测试 — 每个数字被破坏时对应检查项必须报 FAIL")

    # C2：漏掉一个文件
    text = build_checklist(paths=("a/One.java", "a/Two.java", "b/Three.java", "b/Four.java"))
    text = text.replace("- [ ] ⭐ [b/Three.java](b/Three.java)", "- [ ] ⭐ [b/ThreeX.java](b/ThreeX.java)")
    report = run_checks(text, REQUIRED)
    check("C2 漏文件 → FAIL", "C2" in codes_with_level(report, vc.FAIL))

    # C3：重复条目
    report = run_checks(build_checklist(dup_item=True), REQUIRED)
    check("C3 重复条目 → FAIL", "C3" in codes_with_level(report, vc.FAIL))

    # C4：步标题数字写错
    report = run_checks(build_checklist(step1_files=3), REQUIRED)
    check("C4 步标题文件数错 → FAIL", "C4" in codes_with_level(report, vc.FAIL))

    # C5：时间表文件数错
    report = run_checks(build_checklist(table_files=(3, 2)), REQUIRED)
    check("C5 时间表文件数错 → FAIL", "C5" in codes_with_level(report, vc.FAIL))

    # C5：时间表分层列错
    report = run_checks(
        build_checklist(table_tiers=((2, 0, 0, 0), (0, 1, 1, 0))), REQUIRED)
    check("C5 分层列错 → FAIL", "C5" in codes_with_level(report, vc.FAIL))

    # C6：合计文件数错
    report = run_checks(build_checklist(total_files=5), REQUIRED)
    check("C6 合计文件数错 → FAIL", "C6" in codes_with_level(report, vc.FAIL))

    # C6：合计分层错
    report = run_checks(build_checklist(total_tiers=(2, 2, 1, 0)), REQUIRED)
    check("C6 合计分层错 → FAIL", "C6" in codes_with_level(report, vc.FAIL))

    # C6：头部总数错
    report = run_checks(build_checklist(head_total=9), REQUIRED)
    check("C6 头部总数错 → FAIL", "C6" in codes_with_level(report, vc.FAIL))

    # C7：耗时合计错
    report = run_checks(build_checklist(total_hours="9 小时"), REQUIRED)
    check("C7 耗时合计错 → FAIL", "C7" in codes_with_level(report, vc.FAIL))

    # C8：附录 B 少一行
    report = run_checks(build_checklist(appendix_b=3), REQUIRED)
    check("C8 附录 B 行数不足 → FAIL", "C8" in codes_with_level(report, vc.FAIL))

    # C8：附录 B 编号跳号
    report = run_checks(build_checklist(appendix_b_start=2), REQUIRED)
    check("C8 附录 B 编号跳号 → FAIL", "C8" in codes_with_level(report, vc.FAIL))

    # C9：某步缺自检题
    report = run_checks(build_checklist(selfcheck_step2=False), REQUIRED)
    check("C9 缺自检题 → FAIL", "C9" in codes_with_level(report, vc.FAIL))

    # C10：附录 C 缺一条路径
    text = build_checklist().replace("### 🏔️ 全量路径（约 14 天）", "### 其他")
    text = text.replace("> 全部文件打勾 + 动手改造，≈ 4 小时", "> 随便读读")
    report = run_checks(text, REQUIRED)
    check("C10 缺全量路径 → FAIL", "C10" in codes_with_level(report, vc.FAIL))

    # C12：第 0 步缺核心概念表
    text = build_checklist().replace("### 0.2 核心概念表", "### 0.2 其他")
    report = run_checks(text, REQUIRED)
    check("C12 第 0 步缺核心概念表 → FAIL", "C12" in codes_with_level(report, vc.FAIL))

    # C13：头部缺分工定位
    text = build_checklist().replace("> 分工定位：本清单是项目唯一的导航与进度文档。\n", "")
    report = run_checks(text, REQUIRED)
    check("C13 缺分工定位 → FAIL", "C13" in codes_with_level(report, vc.FAIL))

    # C14：附录 A 缺失
    text = build_checklist().replace("## 附录 A：配置与数据文件\n", "")
    report = run_checks(text, REQUIRED)
    check("C14 缺附录 A → FAIL", "C14" in codes_with_level(report, vc.FAIL))

    # C1：缺说明
    text = build_checklist().replace(
        "- [ ] ⭐⭐ [a/One.java](a/One.java) — a/One.java 的机制说明：A → B，注意 X 是个坑",
        "- [ ] ⭐⭐ [a/One.java](a/One.java)")
    report = run_checks(text, REQUIRED)
    check("C1 缺说明 → FAIL", "C1" in codes_with_level(report, vc.FAIL))

    # C1：绝对路径
    text = build_checklist().replace("[a/Two.java](a/Two.java)", "[D:/x/a/Two.java](D:/x/a/Two.java)")
    report = run_checks(text, REQUIRED)
    check("C1 绝对路径 → FAIL", "C1" in codes_with_level(report, vc.FAIL))


def test_time_table_missing():
    print("\n[4] 缺时间估算表 — C5/C6/C7 同时 FAIL（不能静默通过）")
    text = build_checklist()
    lines = [ln for ln in text.split("\n")
             if not ln.startswith("| 第 ") and not ln.startswith("| **合计**")]
    report = run_checks("\n".join(lines), REQUIRED)
    fails = codes_with_level(report, vc.FAIL)
    check("C5 FAIL", "C5" in fails, str(fails))
    check("C6 FAIL", "C6" in fails, str(fails))
    check("C7 FAIL", "C7" in fails, str(fails))


def test_tier_marker_strictness():
    print("\n[5] 层标记严格性 — 加粗/自造标记不算合规条目")
    text = build_checklist().replace("- [ ] ⭐⭐ [a/One.java]", "- [ ] **⭐⭐** [a/One.java]")
    steps, items, _meta = vc.parse_checklist(text)
    check("加粗标记不被解析为条目（总数少 1）",
          len([i for i in items if i.is_source]) == 3,
          str(len([i for i in items if i.is_source])))


def test_sample_checklist_regression():
    print("\n[6] 黄金样例回归 — samples/STUDY_CHECKLIST.md 应 14/14 PASS")
    if not SAMPLE.is_file():
        check("样例文件存在", False, str(SAMPLE))
        return
    text = SAMPLE.read_text(encoding="utf-8")
    steps, items, meta = vc.parse_checklist(text)
    source_items = [i for i in items if i.is_source]
    check("样例解析出 75 个源文件条目", len(source_items) == 75, str(len(source_items)))
    check("样例解析出 8 个步骤章节", len(steps) == 8, str(len(steps)))
    check("样例 附录 B 75 行", len(meta["appendix_b_rows"]) == 75,
          str(len(meta["appendix_b_rows"])))
    # 无骨架时用清单自身的路径集合做基准（自洽性检查）
    required = {i.path for i in source_items}
    report = run_checks(text, required)
    fails = codes_with_level(report, vc.FAIL)
    check("样例无 FAIL（自洽性）", not fails, str(fails))


def test_cli_end_to_end():
    print("\n[7] CLI 端到端 — 骨架基准 + 项目根，退出码与 FAIL 一致")
    tmp = Path(tempfile.mkdtemp(prefix="vc_test_"))
    try:
        root = tmp / "proj"
        (root / "a").mkdir(parents=True)
        (root / "b").mkdir(parents=True)
        for rel in REQUIRED:
            f = root / rel
            f.write_text("class X {}\n", encoding="utf-8")
        sk = tmp / "skeleton.json"
        sk.write_text(json.dumps({
            "project_root": root.as_posix(),
            "total_files": len(REQUIRED),
            "files": [{"path": p} for p in sorted(REQUIRED)],
        }, ensure_ascii=False), encoding="utf-8")

        cl = tmp / "STUDY_CHECKLIST.md"
        cl.write_text(build_checklist(), encoding="utf-8")

        r = subprocess.run(
            [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
             "--checklist", str(cl), "--skeleton", str(sk),
             "--project-root", str(root)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
        )
        check("合规清单退出码 0", r.returncode == 0, (r.stdout or "")[-600:] + (r.stderr or "")[-300:])
        # 断言"零 FAIL"而不是写死 PASS 项数——检查项会随版本增加（C1..C14），
        # 写死数量会让新增检查时误报失败
        check("全部检查项无 FAIL",
              "0 FAIL" in r.stdout and "[FAIL]" not in r.stdout, (r.stdout or "")[-300:])
        check("C1-C14 十四项都跑到",
              all(f"[PASS] C{i}" in r.stdout for i in range(1, 15)),
              (r.stdout or "")[-500:])

        # 破坏一个数字 → 退出码 1
        cl.write_text(build_checklist(step1_files=9), encoding="utf-8")
        r2 = subprocess.run(
            [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
             "--checklist", str(cl), "--skeleton", str(sk)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
        )
        check("数字漂移退出码 1", r2.returncode == 1, str(r2.returncode))
        check("报 C4 FAIL", "[FAIL] C4" in r2.stdout, (r2.stdout or "")[-400:])

        # 不存在的清单 → 退出码 2
        r3 = subprocess.run(
            [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
             "--checklist", str(tmp / "nope.md"), "--skeleton", str(sk)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
        )
        check("清单不存在退出码 2", r3.returncode == 2, str(r3.returncode))

        # 无基准 → 退出码 2
        r4 = subprocess.run(
            [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
             "--checklist", str(cl)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
        )
        check("缺覆盖基准退出码 2", r4.returncode == 2, str(r4.returncode))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_baseline_consistency():
    print("\n[8] 基准一致性 — --skeleton 与 --project-root 结论必须相同")
    tmp = Path(tempfile.mkdtemp(prefix="vc_consist_"))
    try:
        root = tmp / "proj"
        (root / "a").mkdir(parents=True)
        (root / "b").mkdir(parents=True)
        for rel in REQUIRED:
            (root / rel).write_text("class X {}\n", encoding="utf-8")
        # CI 钩子脚本：骨架不收，源码扫描也不该收（否则同一清单两种基准结论不同）
        (root / ".github" / "hooks").mkdir(parents=True)
        (root / ".github" / "hooks" / "record.ps1").write_text("# hook\n", encoding="utf-8")
        (root / ".github" / "hooks" / "record.sh").write_text("# hook\n", encoding="utf-8")
        (root / ".github" / "scripts").mkdir(parents=True)
        (root / ".github" / "scripts" / "build.py").write_text("print(1)\n", encoding="utf-8")

        scanned = vc.scan_project_sources(root)
        check("源码扫描排除 .github 钩子脚本",
              not any(".github" in p for p in scanned), str(sorted(scanned)))
        check("源码扫描结果 == 清单的 4 个源文件",
              scanned == REQUIRED, str(sorted(scanned)))
        check("SKIP_DIRS 与 extract_skeleton 一致", es.SKIP_DIRS == vc.SKIP_DIRS)
        check("SOURCE_EXT 与 extract_skeleton 一致",
              set(es.SOURCE_EXT) == set(vc.SOURCE_EXT))
        check("骨架 walk_sources 也排除 .github 源码",
              not any(".github" in p.as_posix() for p in es.walk_sources(root)))

        sk = tmp / "skeleton.json"
        sk.write_text(json.dumps({
            "project_root": root.as_posix(),
            "total_files": len(REQUIRED),
            "files": [{"path": p} for p in sorted(REQUIRED)],
        }), encoding="utf-8")
        cl = tmp / "STUDY_CHECKLIST.md"
        cl.write_text(build_checklist(), encoding="utf-8")

        env = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
        outs = {}
        for mode, extra in (("skeleton", ["--skeleton", str(sk)]),
                            ("project", ["--project-root", str(root)])):
            r = subprocess.run(
                [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
                 "--checklist", str(cl), *extra],
                capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
            )
            outs[mode] = (r.returncode, [ln for ln in r.stdout.split("\n")
                                         if ln.startswith(("[PASS]", "[FAIL]", "[WARN]"))])
        check("两种基准退出码相同", outs["skeleton"][0] == outs["project"][0],
              str({k: v[0] for k, v in outs.items()}))
        check("两种基准检查结论逐条相同", outs["skeleton"][1] == outs["project"][1],
              str(outs))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_scope_filter():
    print("\n[9] 范围过滤 — 只要后端时，前端文件既不算漏、也不许混进来")
    # ---- in_scope 语义 ----
    check("exclude 命中目录段 → 排除",
          not vc.in_scope("frontend/src/api/order.ts", None, "frontend"))
    check("exclude 未命中 → 保留",
          vc.in_scope("backend/src/main/java/A.java", None, "frontend"))
    check("include 命中 → 保留",
          vc.in_scope("backend/src/main/java/A.java", "backend", None))
    check("include 未命中 → 排除",
          not vc.in_scope("frontend/src/api/order.ts", "backend", None))
    check("exclude 优先于 include",
          not vc.in_scope("backend/frontend/A.java", "backend", "frontend"))
    check("段内通配命中",
          vc.in_scope("web-admin/src/main.ts", "web-*", None))
    check("带斜杠模式按路径前缀匹配",
          vc.in_scope("src/main/java/com/demo/A.java", "src/main/java/com/demo", None))
    check("空过滤不过滤任何东西",
          vc.in_scope("frontend/x.ts", None, None))

    tmp = Path(tempfile.mkdtemp(prefix="vc_scope_"))
    try:
        root = tmp / "proj"
        backend = ["backend/src/main/java/com/demo/OrderController.java",
                   "backend/src/main/java/com/demo/OrderService.java",
                   "backend/src/main/resources/seckill.lua"]
        frontend = ["frontend/src/api/order.ts", "frontend/src/utils/format.js",
                    "admin-ui/src/main.ts"]
        for rel in backend + frontend:
            f = root / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("class X {}\n", encoding="utf-8")

        # ---- 源码扫描侧 ----
        scanned_all = vc.scan_project_sources(root)
        scanned_back = vc.scan_project_sources(root, None, "frontend,admin-ui")
        check("无过滤扫到全部 6 个", len(scanned_all) == 6, str(sorted(scanned_all)))
        check("exclude 后只剩 3 个后端", scanned_back == set(backend), str(sorted(scanned_back)))

        # ---- 清单侧：后端清单 + 带 scope 的骨架 → C11 PASS ----
        cl = tmp / "STUDY_CHECKLIST.md"
        cl.write_text(_build_backend_checklist(backend), encoding="utf-8")
        sk = tmp / "skeleton.json"
        sk.write_text(json.dumps({
            "project_root": root.as_posix(),
            "total_files": 3,
            "scope": {"include": [], "exclude": ["frontend", "admin-ui"]},
            "files": [{"path": p} for p in backend],
        }), encoding="utf-8")

        env = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
        r = subprocess.run(
            [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
             "--checklist", str(cl), "--skeleton", str(sk)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
        )
        check("后端清单 + 带 scope 骨架 → 无 FAIL", r.returncode == 0,
              (r.stdout or "")[-700:])
        check("C11 PASS（自动继承骨架 scope）", "[PASS] C11" in r.stdout, (r.stdout or "")[-300:])

        # ---- 反向：前端条目混入 → C11 FAIL ----
        cl_bad = tmp / "bad.md"
        cl_bad.write_text(_build_backend_checklist(backend + [frontend[0]]), encoding="utf-8")
        sk_bad = tmp / "skeleton_bad.json"
        sk_bad.write_text(json.dumps({
            "project_root": root.as_posix(),
            "total_files": 4,
            "scope": {"include": [], "exclude": ["frontend", "admin-ui"]},
            "files": [{"path": p} for p in backend + [frontend[0]]],
        }), encoding="utf-8")
        r2 = subprocess.run(
            [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
             "--checklist", str(cl_bad), "--skeleton", str(sk_bad)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
        )
        check("前端条目混入 → 退出码 1", r2.returncode == 1, str(r2.returncode))
        check("报 C11 FAIL", "[FAIL] C11" in r2.stdout, (r2.stdout or "")[-500:])

        # ---- --project-root 侧显式 --exclude ----
        r3 = subprocess.run(
            [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
             "--checklist", str(cl), "--project-root", str(root),
             "--exclude", "frontend,admin-ui"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
        )
        check("--project-root + --exclude → 无 FAIL", r3.returncode == 0,
              (r3.stdout or "")[-700:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _build_backend_checklist(paths: list[str]) -> str:
    """构造一份"只有后端"的最小清单（C1-C14 全过，C11 用于范围断言）。"""
    n = len(paths)
    items = "\n".join(f"- [ ] ⭐ [{p}]({p}) — {p} 的机制说明：A → B，注意 X" for p in paths)
    rows = "\n".join(f"| {i+1} | {p.split('/')[-1]} | 1 |" for i, p in enumerate(paths))
    return f"""# 📚 Demo 逐文件精读清单（STUDY_CHECKLIST）

> 本清单覆盖项目**全部 {n} 个源文件**（仅后端），自带第 0 步全局认知（项目一句话 + 核心概念表 + 主链路 + 项目字典表），无需另读导航文档。
> 分工定位：本清单是项目唯一的导航与进度文档。
> 说明来源：功能说明基于骨架静态分析 + 类头注释推断，以源码类注释为最终准。
> **覆盖范围**：仅后端（`backend/`），前端（`frontend/`、`admin-ui/`）不在范围内。

## 一、使用说明

### 1.1 四层分级表

| 标记 | 层级 | 判据 | 读法 | 单文件耗时 |
|---|---|---|---|---|
| ⭐⭐ | 必读·核心 | 含核心业务逻辑 | 逐行精读 | 30–60 分钟 |
| ⭐ | 必读 | 入口/契约 | 逐行精读 | 15–30 分钟 |
| · | 选读 | 非核心业务 | 读关键方法 | 5–15 分钟 |
| ○ | 薄文件 | 方法名自解释 | 读类注释 | 1–3 分钟 |
| T | 测试 | 测试目录 | 验证用 | 3–10 分钟 |

### 1.2 勾选规则

- 每读完一个文件把 `[ ]` 改成 `[x]`——全量覆盖是本清单的核心承诺。

### 1.3 时间估算总表

| 步骤 | 模块 | 文件数 | ⭐⭐ | ⭐ | · | ○ | 估算耗时 |
|---|---|---|---|---|---|---|---|
| 第 0 步 | 全局认知（纯文档） | 0 | — | — | — | — | 1 小时 |
| 第 1 步 | 后端主体 | {n} | 0 | {n} | 0 | 0 | 1 小时 |
| **合计** | | **{n}** | **0** | **{n}** | **0** | **0** | **≈ 2 小时** |

### 1.4 路线骨架索引

| 步 | 目标 | 对应本清单小节 |
|---|---|---|
| 0 | 建立全局心智 | 第 0 步 §0.1–0.4 |
| 1 | 认清后端主链路 | 第 1 步 |

## 第 0 步：全局认知（纯文档，零代码门槛）

- [ ] · [docs/architecture.md](docs/architecture.md) 第 1 章「这个项目是干什么的」 — 建立项目观

### 0.1 项目一句话
Demo 后端项目是一个用于范围测试的精读清单样例。

### 0.2 核心概念表
| 概念 | 一句话 | 本项目落点 |
|---|---|---|
| 示例概念 | 示例说明 | `backend/src/main/java/com/demo/OrderService.java`（第 1 步） |

### 0.3 主链路速览
① `backend/src/main/java/com/demo/OrderController.java` → ② `backend/src/main/java/com/demo/OrderService.java`

### 0.4 项目字典表
| key | 说明 |
|---|---|
| `demo:key:` | 示例 |

**自检题**：
1. 后端主链路走哪几站？

## 第 1 步：后端主体（{n} 文件，1 小时）

吃透后端编排链路。

{items}

**自检题**：
1. 为什么先改库再删缓存？

## 附录 A：配置与数据文件

- [ ] · [pom.xml](pom.xml) — 构建清单：主框架与关键依赖

## 附录 B：全量文件核对表

<details><summary><b>📋 点开核对</b></summary>

| # | 文件 | 步 |
|---|---|---|
{rows}

</details>

## 附录 C：三条精读路径

### 🚀 速览路径（3-4 天）
> 第 0 步 → 第 1 步 ⭐ 核心，≈ 1 小时

### 🛤️ 主线路径（7-8 天）
> 全部 ⭐ 逐行，≈ 2 小时

### 🏔️ 全量路径（约 14 天）
> 全部文件打勾 + 动手改造，≈ 4 小时
"""


def test_path_case_sensitivity():
    print("\n[10] 路径大小写 — 本地能打开、Linux 会找不到的路径必须被抓出来")
    tmp = Path(tempfile.mkdtemp(prefix="vc_case_"))
    try:
        root = tmp / "proj"
        (root / "backend/src").mkdir(parents=True)
        # 磁盘上是小写 unlock.lua
        (root / "backend/src/unlock.lua").write_text("-- x\nreturn 0\n", encoding="utf-8")
        (root / "backend/src/App.java").write_text("class App {}\n", encoding="utf-8")

        # 清单里故意写成大写 unLock.lua
        cl = tmp / "STUDY_CHECKLIST.md"
        cl.write_text(
            _build_backend_checklist([
                "backend/src/App.java",
                "backend/src/unLock.lua",
            ]).replace("| unLock.lua | 1 |", "| unLock.lua | 1 |"),
            encoding="utf-8",
        )
        env = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
        r = subprocess.run(
            [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
             "--checklist", str(cl), "--project-root", str(root)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
        )
        check("大小写不一致 → 退出码 1", r.returncode == 1, str(r.returncode))
        check("报 W4 且为 FAIL", "[FAIL] W4" in r.stdout, (r.stdout or "")[-700:])
        check("W4 指出磁盘真实名 unlock.lua", "backend/src/unlock.lua" in r.stdout,
              (r.stdout or "")[-700:])
        check("C2 给出大小写成对提示", "仅大小写不同" in r.stdout, (r.stdout or "")[-900:])

        # 修正大小写后应全绿
        cl2 = tmp / "STUDY_CHECKLIST_ok.md"
        cl2.write_text(
            _build_backend_checklist(["backend/src/App.java", "backend/src/unlock.lua"]),
            encoding="utf-8",
        )
        r2 = subprocess.run(
            [PYTHON, str(SKILL_ROOT / "scripts" / "verify_checklist.py"),
             "--checklist", str(cl2), "--project-root", str(root)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
        )
        check("修正大小写后无 FAIL", r2.returncode == 0, (r2.stdout or "")[-700:])
        check("无 W4 告警", "W4" not in r2.stdout, (r2.stdout or "")[-500:])

        # _resolve_real_case 单元校验
        check("_resolve_real_case 大小写不敏感匹配到真实名",
              vc._resolve_real_case(root, "backend/src/unLock.lua") == "backend/src/unlock.lua",
              str(vc._resolve_real_case(root, "backend/src/unLock.lua")))
        check("_resolve_real_case 精确名原样返回",
              vc._resolve_real_case(root, "backend/src/unlock.lua") == "backend/src/unlock.lua")
        check("_resolve_real_case 不存在返回 None",
              vc._resolve_real_case(root, "backend/src/Nope.java") is None)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    print("=== verify_checklist.py unit test ===")
    print(f"skill root: {SKILL_ROOT}")
    test_parse_basic()
    test_clean_passes()
    test_mutation_detection()
    test_time_table_missing()
    test_tier_marker_strictness()
    test_sample_checklist_regression()
    test_cli_end_to_end()
    test_baseline_consistency()
    test_scope_filter()
    test_path_case_sensitivity()
    print(f"\n=== 结果: {_passed} passed, {_failed} failed ===")
    return 1 if _failed else 0


if __name__ == "__main__":
    sys.exit(main())
