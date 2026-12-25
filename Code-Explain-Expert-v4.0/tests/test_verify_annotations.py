#!/usr/bin/env python3
"""test_verify_annotations.py — verify_annotations.py 单元测试。

验证：strip_comments（Python/Java 注释+字符串+多行 docstring）/ compare（clean PASS dirty FAIL）/ verify_file_pair 端到端
+ v4.1 密度统计（keep_comments / 行注释掩码 / 关键逻辑行分类与豁免 / 函数头识别与覆盖 / 三门槛判定 / 黄金样例自举）。
纯标准库，python tests/test_verify_annotations.py 直接跑。
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import verify_annotations as va

CASES = SKILL_ROOT / "tests" / "fixtures" / "verify_cases"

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


def test_strip_comments_python():
    print("\n[1] strip_comments — Python 行注释/字符串")
    src = '# 行注释\nx = 1  # 行内注释\ns = "string with # not comment"\ny = \'single\'\n'
    stripped = va.strip_comments(src, "python")
    lines = stripped.split("\n")
    check("行注释行被清空", lines[0].strip() == "", repr(lines[0]))
    check("行内注释保留代码 x = 1", "x = 1" in lines[1] and "#" not in lines[1], repr(lines[1]))
    check("字符串内容被剥离（# 不当注释）", "string with" not in stripped)
    check("单引号字符串被剥离", "single" not in stripped)
    check("保留 = 号（代码结构在）", "=" in stripped)


def test_strip_comments_python_multiline_docstring():
    print("\n[2] strip_comments — Python 多行 docstring（跨行状态保持）")
    src = '"""多行\ndocstring\n跨行"""\ncode = 1\n'
    stripped = va.strip_comments(src, "python")
    check("docstring 内容被剥离", "多行" not in stripped and "docstring" not in stripped and "跨行" not in stripped)
    check("代码保留", "code = 1" in stripped)


def test_strip_comments_java():
    print("\n[3] strip_comments — Java 行注释/块注释/字符串")
    src = '// 行注释\nint x = 1; // 行内\n/* 块注释 */\nString s = "string // not comment";\n'
    stripped = va.strip_comments(src, "java")
    lines = stripped.split("\n")
    check("行注释清空", lines[0].strip() == "", repr(lines[0]))
    check("行内注释保留 int x = 1;", "int x = 1;" in lines[1], repr(lines[1]))
    check("块注释被剥离", "块注释" not in stripped)
    check("字符串内容被剥离（// 不当注释）", "string" not in stripped)
    check("保留 ; 号", ";" in stripped)


def test_strip_comments_java_multiline_block():
    print("\n[4] strip_comments — Java 多行块注释（跨行状态保持）")
    src = '/* 多行\n块注释\n跨行 */\nint code = 1;\n'
    stripped = va.strip_comments(src, "java")
    check("多行块注释内容被剥离", "多行" not in stripped and "块注释" not in stripped and "跨行" not in stripped)
    check("代码保留", "int code = 1;" in stripped)


def test_compare_clean():
    print("\n[5] compare — 只加注释（PASS）")
    original = 'def foo():\n    return 1\n'
    annotated = '# 注释\ndef foo():\n    # 行内\n    return 1\n'
    passed, diff = va.compare(original, annotated, "python")
    check("PASS（只加注释）", passed, str(diff))


def test_compare_dirty():
    print("\n[6] compare — 改了逻辑（FAIL）")
    original = 'def foo():\n    return 1\n'
    annotated = 'def foo():\n    return 2\n'  # 改了返回值
    passed, diff = va.compare(original, annotated, "python")
    check("FAIL（改了逻辑）", not passed)
    check("diff 非空", len(diff) > 0)


def test_compare_string_change_detected():
    print("\n[7] compare — 字符串字面量内容改动（FAIL，含同长度）")
    original = 'msg = "hello"\n'
    annotated = 'msg = "world"\n'
    passed, diff = va.compare(original, annotated, "python")
    check("同长度字符串改动 FAIL", not passed, str(diff))
    # Python docstring 文案改动不算逻辑改动
    orig_doc = '"""旧说明"""\ndef f():\n    """旧 doc"""\n    return 1\n'
    ann_doc = '"""新说明"""\ndef f():\n    """新 doc"""\n    return 1\n'
    passed2, diff2 = va.compare(orig_doc, ann_doc, "python")
    check("Python docstring 文案改动仍 PASS", passed2, str(diff2))
    # 非 docstring 字符串（URL/常量/文案）改动要 FAIL
    passed3, diff3 = va.compare('URL = "https://a.example"\n', 'URL = "https://b.example"\n', "python")
    check("非 docstring 字符串改动 FAIL", not passed3, str(diff3))


def test_compare_python_floor_division():
    print("\n[7b] compare — Python // 整除不是注释")
    original = "mid = (left + right) // 2\n"
    annotated = "mid = (left + right) // 3\n"
    passed, diff = va.compare(original, annotated, "python")
    check("// 后的逻辑改动被检出", not passed, str(diff))
    stripped = va.strip_comments(original, "python")
    check("strip_comments 保留 // 运算符", "//" in stripped, repr(stripped))


def test_strip_comments_lua_floor_division():
    print("\n[7c] strip_comments — Lua // 整除不是注释，-- 才是")
    src = "local x = a // b\n-- 这是注释\nreturn x\n"
    stripped = va.strip_comments(src, "lua")
    check("Lua // 保留", "//" in stripped, repr(stripped))
    check("Lua -- 注释被剥离", "这是注释" not in stripped, repr(stripped))
    passed, diff = va.compare("local x = a // b\n", "local x = a // c\n", "lua")
    check("Lua // 后的逻辑改动被检出", not passed, str(diff))


def test_strip_comments_keep_strings():
    print("\n[7d] strip_comments — keep_strings 保留字符串、仍剥注释")
    src = 's = "a // b"; // comment\n'
    stripped = va.strip_comments(src, "java", keep_strings=True)
    check("keep_strings 保留字符串", '"a // b"' in stripped, repr(stripped))
    check("注释仍被剥离", "comment" not in stripped, repr(stripped))


def test_verify_file_pair_end_to_end():
    print("\n[8] verify_file_pair — 端到端（fixtures）")
    passed, _ = va.verify_file_pair(CASES / "original.py", CASES / "annotated_clean.py")
    check("clean case PASS", passed)
    passed_dirty, _ = va.verify_file_pair(CASES / "original.py", CASES / "annotated_dirty.py")
    check("dirty case FAIL", not passed_dirty)


# ---------------------------------------------------------------------------
# v4.1 密度统计
# ---------------------------------------------------------------------------

GOLD_SAMPLE = SKILL_ROOT / "references" / "samples" / "Mall-Order" / "service" / "impl" / "OrderServiceImpl.java"


def test_strip_comments_keep_comments():
    print("\n[9] strip_comments keep_comments — 只剥字符串保留注释（密度统计的对照版）")
    src = 'x = 1  # 注释\ns = "a#b"\n'
    kept = va.strip_comments(src, "python", keep_comments=True)
    check("行尾注释被保留", "# 注释" in kept, repr(kept))
    check("字符串内容仍被剥离", "a#b" not in kept)
    stripped = va.strip_comments(src, "python")
    check("默认版注释仍被剥离", "注释" not in stripped)
    k_lines = kept.split("\n")
    s_lines = stripped.split("\n")
    check("有注释的行两版不同（掩码依据）", k_lines[0] != s_lines[0], repr((k_lines[0], s_lines[0])))
    check("无注释的行两版相同", k_lines[1] == s_lines[1], repr((k_lines[1], s_lines[1])))


def test_density_masks():
    print("\n[10] density_stats 掩码 — 行注释判定不受字符串内 // # 干扰")
    src = ('x = 1  # 注释\n'
           's = "https://example.com/#frag"\n'
           '# 纯注释行\n'
           'y = 2\n')
    st = va.density_stats(src, "python")
    check("URL 字符串不误判为注释（代码行=3）", st["code"] == 3, str(st["code"]))
    check("纯注释行=1（行尾注释不计入比值分子）", st["comment"] == 1, str(st["comment"]))


def test_is_critical():
    print("\n[11] is_critical — 关键逻辑行分类与豁免")
    yes = [
        ("if (existing != null) {", "java"),          # 分支
        ("int affected = orderMapper.deductStock(3);", "java"),  # 赋值+调用
        ("orderMapper.insert(order);", "java"),       # 外部调用
        ("private final OrderMapper orderMapper;", "java"),  # 字段声明
        ("private static final long PAY_TIMEOUT_MINUTES = 15;", "java"),
        ("count++;", "java"),                          # 自增
        ("total = a + b", "python"),                   # Python 赋值
        ("throw new BusinessException(\"x\");", "java"),
        ("return OrderVO.from(order);", "java"),       # 带调用的 return
        ("case \"PAID\":", "java"),                    # 状态机 case
    ]
    no = [
        ("import java.util.List;", "java"),            # import 豁免
        ("from collections import OrderedDict", "python"),
        ("log.info(\"callback ok\");", "java"),        # 日志行豁免
        ("this.orderMapper = orderMapper;", "java"),   # 构造器转发豁免
        ("this.name = name;", "java"),                 # setter 转发豁免
        ("return order;", "java"),                     # 纯 return 豁免
        ("return this.name;", "java"),
        (".orderNo(orderNo)", "java"),                 # 链式中间行豁免
        ("@Override", "java"),                         # 注解行豁免
        ("}", "java"),                                 # 纯标点
        ("break;", "java"),                            # 简单 break 豁免
    ]
    for s, lang in yes:
        check(f"关键: {s[:40]}", va.is_critical(s.strip(), lang))
    for s, lang in no:
        check(f"豁免: {s[:40]}", not va.is_critical(s.strip(), lang))


def test_continuation_line_not_critical():
    print("\n[12] 跨行调用参数片段 — 括号深度>0 且无 { 的行不算关键行")
    src = ("int affected = orderMapper.deductStock(\n"
           "        dto.getSkuId(), dto.getQuantity());\n"
           "    x = 1;\n")
    a = va.strip_comments(src, "java").split("\n")
    depths = va._paren_depths(a)
    check("首行（调用起点）是关键行", va._is_critical_line(0, a, depths, "java", set()))
    check("参数片段行不是关键行", not va._is_critical_line(1, a, depths, "java", set()))
    check("下一语句恢复关键行", va._is_critical_line(2, a, depths, "java", set()))


def test_find_functions_and_coverage():
    print("\n[13] find_functions / func_covered — 函数头识别与覆盖判定")
    py_src = ('import os\n'
              '\n'
              'def add(a, b):\n'
              '    """Add two numbers."""\n'
              '    return a + b\n'
              '\n'
              'def bare():\n'
              '    return 0\n')
    a = va.strip_comments(py_src, "python").split("\n")
    depths = va._paren_depths(a)
    funcs = va.find_functions(a, depths, "python")
    check("识别 2 个 Python 函数", len(funcs) == 2, str(funcs))
    raw = py_src.split("\n")
    has_comment = [False] * len(a)
    check("docstring 在体内首行 → 覆盖", va.func_covered(funcs[0][0], has_comment, a, raw, "python"))
    check("无任何注释 → 未覆盖", not va.func_covered(funcs[1][0], has_comment, a, raw, "python"))

    # Java：方法 + 构造器 + 控制流不误判
    java_src = ('public class Foo {\n'
                '    private int x;\n'
                '    public Foo(int x) {\n'
                '        this.x = x;\n'
                '    }\n'
                '    public int getX() {\n'
                '        if (x > 0) {\n'
                '            return x;\n'
                '        }\n'
                '        return 0;\n'
                '    }\n'
                '}\n')
    aj = va.strip_comments(java_src, "java").split("\n")
    dj = va._paren_depths(aj)
    fj = va.find_functions(aj, dj, "java")
    check("Java 识别 2 个（构造器+方法）", len(fj) == 2, str(fj))
    # 注释块在注解之上也覆盖（注解行跳过）
    ann_src = ('// 方法注释\n'
               '@Override\n'
               '@Transactional\n'
               'public void doIt() {\n'
               '}\n')
    aa = va.strip_comments(ann_src, "java").split("\n")
    da = va._paren_depths(aa)
    fa = va.find_functions(aa, da, "java")
    has_c = [i == 0 for i in range(len(aa))]   # 只有第 1 行是纯注释
    check("注解上方注释覆盖函数", len(fa) == 1 and va.func_covered(
        fa[0][0], has_c, aa, ann_src.split("\n"), "java"))


def test_density_verdict_thresholds():
    print("\n[14] density_verdict — 三门槛判定")
    # 全达标
    stats = {"ratio": 0.9, "func_cov": 1.0, "logic_cov": 0.95,
             "uncovered_lines": [], "uncovered_funcs": [],
             "comment": 9, "code": 10, "critical_covered": 19, "critical_total": 20,
             "funcs_covered": 3, "funcs_total": 3}
    ok, problems = va.density_verdict(stats)
    check("三门槛全过 → PASS", ok and not problems, str(problems))
    # 比值不达标
    stats2 = dict(stats, ratio=0.5)
    ok2, p2 = va.density_verdict(stats2)
    check("比值 0.5 → FAIL", not ok2 and any("注释/代码比" in x for x in p2), str(p2))
    # 关键行覆盖不达标
    stats3 = dict(stats, logic_cov=0.7, uncovered_lines=[12, 13])
    ok3, p3 = va.density_verdict(stats3)
    check("关键行 70% → FAIL 且报行号", not ok3 and any("L12" in x for x in p3), str(p3))
    # 函数覆盖不达标
    stats4 = dict(stats, func_cov=0.5, uncovered_funcs=[(7, "def bare()")])
    ok4, p4 = va.density_verdict(stats4)
    check("函数 50% → FAIL 且报函数", not ok4 and any("L7" in x for x in p4), str(p4))


def test_density_annotated_lines_covered():
    print("\n[15] density_stats — 覆盖判定：注释必须贴着关键行，隔代码不算")
    src = ('def f(x):\n'
           '    if x > 0:\n'
           '        # 这个注释属于下一行\n'
           '        return handle(x)\n'
           '    return 0\n')
    st = va.density_stats(src, "python")
    # if 行上方是 def（代码行）→ 未覆盖；return handle(x) 行上方是注释 → 覆盖
    check("关键行共 2（def 行不算，return 0 豁免）", st["critical_total"] == 2, str(st))
    check("未覆盖 1 行（if 行）", st["uncovered_lines"] == [2], str(st["uncovered_lines"]))


def test_gold_sample_density_pass():
    print("\n[16] 黄金样例自举 — 逐行密度标杆自身必须过三门槛")
    text = GOLD_SAMPLE.read_text(encoding="utf-8")
    st = va.density_stats(text, "java")
    ok, problems = va.density_verdict(st)
    check(f"OrderServiceImpl.java 密度 PASS（比={st['ratio']:.2f} 函数={st['funcs_covered']}/{st['funcs_total']}"
          f" 关键行={st['critical_covered']}/{st['critical_total']}）", ok, str(problems))


def test_verify_git_missing_git():
    print("\n[17] verify_git — git 不可用时返回 2（不是 traceback）")
    original_git = va._git

    def _boom(*args, **kwargs):
        raise FileNotFoundError("git")

    va._git = _boom
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            rc = va.verify_git(Path("."))
    finally:
        va._git = original_git
    check("git 不可用返回 2", rc == 2, str(rc))


def main() -> int:
    print("=== verify_annotations.py 单元测试 ===")
    test_strip_comments_python()
    test_strip_comments_python_multiline_docstring()
    test_strip_comments_java()
    test_strip_comments_java_multiline_block()
    test_compare_clean()
    test_compare_dirty()
    test_compare_string_change_detected()
    test_compare_python_floor_division()
    test_strip_comments_lua_floor_division()
    test_strip_comments_keep_strings()
    test_verify_file_pair_end_to_end()
    test_strip_comments_keep_comments()
    test_density_masks()
    test_is_critical()
    test_continuation_line_not_critical()
    test_find_functions_and_coverage()
    test_density_verdict_thresholds()
    test_density_annotated_lines_covered()
    test_gold_sample_density_pass()
    test_verify_git_missing_git()
    print(f"\n=== 结果: {_passed} passed, {_failed} failed ===")
    return 1 if _failed else 0


if __name__ == "__main__":
    sys.exit(main())
