#!/usr/bin/env python3
"""test_smoke.py — 四个脚本的轻量冒烟测试（纯标准库，不依赖 pytest）。

验证目标（上线前回归保障）：
1. extract_skeleton / fetch_sources / bigfile_split / verify_checklist 四个脚本能跑通
2. 输出 JSON 合法、字段符合 SKILL.md 约定
3. 客户项目零污染：跑完脚本后 fixtures 目录无新增 .json/.txt/.bak 文件
4. .work/ 默认落盘 + 清理生命周期正常
5. Lua 支持：骨架识别 .lua 并进 files[]；密度统计能吃 .lua
6. verify_checklist 端到端：黄金样例在 fixtures 骨架上 FAIL 清零

跑法：
    python tests/test_smoke.py
    # 或从项目根：python -m tests.test_smoke

不验证注释质量与清单文笔（那是 LLM 行为，非脚本行为）；只验证脚本的确定性输出。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
PYTHON = sys.executable
SCRIPTS = SKILL_ROOT / "scripts"
FIXTURES = SKILL_ROOT / "tests" / "fixtures"
WORK_DIR = SKILL_ROOT / ".work"
# 并发隔离机制（v4.0）：三个脚本要求必填 --task-id，产物落 .work/<task-id>/
TASK_ID = "task-test-smoke"
TASK_DIR = WORK_DIR / TASK_ID

SAMPLE_PY = FIXTURES / "sample-py"
SAMPLE_JAVA = FIXTURES / "sample-java"
SAMPLE_LUA = FIXTURES / "sample-lua"
SAMPLE_CHECKLIST = SKILL_ROOT / "references" / "samples" / "STUDY_CHECKLIST.md"

_passed = 0
_failed = 0


def _safe_rmtree(path: Path, retries: int = 5, delay: float = 0.5) -> bool:
    """带重试的 rmtree。Windows 上 subprocess 刚退出时文件句柄可能延迟释放，
    且防病毒软件可能短暂锁定新创建的文件，单次 rmtree 偶发 PermissionError。
    重试 5 次 × 0.5s = 2.5s 足以覆盖绝大多数情况。不用 ignore_errors=True 掩盖问题。
    """
    import time
    last_err: Exception | None = None
    for i in range(retries):
        try:
            shutil.rmtree(path)
            return True
        except FileNotFoundError:
            return True
        except OSError as e:
            last_err = e
            if i < retries - 1:
                time.sleep(delay)
    print(f"  [warn] rmtree 重试 {retries} 次仍失败: {last_err}", file=sys.stderr)
    return False


def _run(script: str, *args: str) -> subprocess.CompletedProcess:
    """跑脚本，返回 CompletedProcess。失败时 stdout/stderr 仍可读。

    子进程强制 UTF-8 输出 + 父进程按 UTF-8 解码：Windows 控制台默认 GBK 时，
    中文 stderr 若走 locale 编码会让 subprocess 解码线程崩溃（stderr 变 None）。
    """
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [PYTHON, str(SCRIPTS / f"{script}.py"), *args],
        capture_output=True,
        text=True,
        encoding="utf-8", errors="replace",
        env=env,
        cwd=str(SKILL_ROOT),
    )


def check(name: str, cond: bool, detail: str = "") -> None:
    global _passed, _failed
    if cond:
        _passed += 1
        print(f"  [PASS] {name}")
    else:
        _failed += 1
        print(f"  [FAIL] {name} {detail}")


def snapshot_files(root: Path) -> set[str]:
    """快照 root 下所有相对路径（用于前后比对，检测是否被污染）。"""
    return {str(p.relative_to(root)).replace("\\", "/") for p in root.rglob("*") if p.is_file()}


def test_extract_skeleton_py():
    print("\n[1] extract_skeleton.py — sample-py")
    before = snapshot_files(SAMPLE_PY)
    r = _run("extract_skeleton", "--root", str(SAMPLE_PY), "--task-id", TASK_ID, "--out", "-")
    check("exit 0", r.returncode == 0, r.stderr)
    try:
        sk = json.loads(r.stdout)
    except json.JSONDecodeError as e:
        check("stdout 是合法 JSON", False, str(e))
        return
    check("language_hint == python", sk.get("language_hint") == "python", sk.get("language_hint"))
    check("total_files == 2", sk.get("total_files") == 2, sk.get("total_files"))
    check("skipped_test_files == 1", sk.get("skipped_test_files") == 1, sk.get("skipped_test_files"))
    check("modules 含 app", "app" in (sk.get("modules") or {}))
    check("files[0] 含 existing_Explain_ratio 字段",
          "existing_Explain_ratio" in (sk.get("files") or [{}])[0])
    after = snapshot_files(SAMPLE_PY)
    check("客户项目零污染（无新增文件）", before == after, f"新增: {after - before}")


def test_extract_skeleton_java():
    print("\n[2] extract_skeleton.py — sample-java")
    r = _run("extract_skeleton", "--root", str(SAMPLE_JAVA), "--task-id", TASK_ID, "--out", "-")
    check("exit 0", r.returncode == 0, r.stderr)
    sk = json.loads(r.stdout)
    check("language_hint == java", sk.get("language_hint") == "java", sk.get("language_hint"))
    check("total_files == 3", sk.get("total_files") == 3, sk.get("total_files"))
    check("skipped_test_files == 1", sk.get("skipped_test_files") == 1, sk.get("skipped_test_files"))
    class_names = {c["name"] for f in sk.get("files", []) for c in f.get("classes", [])}
    check("识别 PaymentController/Service/Mapper 三个类",
          {"PaymentController", "PaymentService", "PaymentMapper"} <= class_names,
          class_names)


def test_extract_skeleton_lua():
    print("\n[3] extract_skeleton.py — sample-lua（.lua 语言支持）")
    r = _run("extract_skeleton", "--root", str(SAMPLE_LUA), "--task-id", TASK_ID, "--out", "-")
    check("exit 0", r.returncode == 0, r.stderr)
    try:
        sk = json.loads(r.stdout)
    except json.JSONDecodeError as e:
        check("stdout 是合法 JSON", False, str(e))
        return
    check("total_files == 2（.lua 进 files[]）", sk.get("total_files") == 2, sk.get("total_files"))
    langs = {f["language"] for f in sk.get("files", [])}
    check("language == lua", langs == {"lua"}, str(langs))
    funcs = {fn["name"] for f in sk.get("files", []) for fn in f.get("top_level_functions", [])}
    check("识别 local function compareAndDel", "compareAndDel" in funcs, str(funcs))
    # -- 行注释应计入已有注释率（一份注释充分的 Lua 不应是 0）
    ratios = {f["path"]: f["existing_Explain_ratio"] for f in sk.get("files", [])}
    check("已有注释率 > 0（-- 行注释被识别）",
          all(v > 0 for v in ratios.values()), str(ratios))


def test_fetch_sources():
    print("\n[4] fetch_sources.py — --files 模式")
    before = snapshot_files(SAMPLE_PY)
    r = _run("fetch_sources", "--root", str(SAMPLE_PY), "--task-id", TASK_ID,
             "--files", "app/payment.py,app/order_service.py", "--out", "-")
    check("exit 0", r.returncode == 0, r.stderr)
    check("输出含 PaymentClient 类名", "PaymentClient" in r.stdout)
    check("输出含 FILE 分隔符", "FILE: app/payment.py" in r.stdout)
    after = snapshot_files(SAMPLE_PY)
    check("客户项目零污染", before == after, f"新增: {after - before}")


def test_bigfile_split():
    print("\n[5] bigfile_split.py — 小文件（不切块）")
    r = _run("bigfile_split", "--file", str(SAMPLE_PY / "app" / "payment.py"),
             "--task-id", TASK_ID, "--out", "-")
    check("exit 0", r.returncode == 0, r.stderr)
    chunks = json.loads(r.stdout)
    check("返回 1 个切块（未超阈值）", len(chunks) == 1, str(len(chunks)))
    check("chunk_file == None（v4.0 不落盘切块文件）",
          chunks[0].get("chunk_file") is None, str(chunks[0].get("chunk_file")))
    check("含 start_line/end_line 字段",
          "start_line" in chunks[0] and "end_line" in chunks[0])


def test_verify_checklist():
    print("\n[6] verify_checklist.py — 黄金清单 + fixtures 骨架（FAIL 清零）")
    if not SAMPLE_CHECKLIST.is_file():
        check("黄金样例存在", False, str(SAMPLE_CHECKLIST))
        return

    # 用样例清单里的路径集合造一份等价骨架（写临时目录，不污染仓库），避免依赖外部真实项目
    text = SAMPLE_CHECKLIST.read_text(encoding="utf-8")
    sys.path.insert(0, str(SCRIPTS))
    import verify_checklist as vc
    _steps, items, _meta = vc.parse_checklist(text)
    paths = sorted(i.path for i in items if i.is_source)
    check("样例解析出 75 个源文件条目", len(paths) == 75, str(len(paths)))

    tmp = Path(tempfile.mkdtemp(prefix="smoke_checklist_"))
    try:
        sk_path = tmp / "skeleton.json"
        sk_path.write_text(json.dumps({
            "project_root": "(fixture) PeakPoint 样例骨架",
            "total_files": len(paths),
            "files": [{"path": p} for p in paths],
        }, ensure_ascii=False), encoding="utf-8")

        r = _run("verify_checklist", "--checklist", str(SAMPLE_CHECKLIST), "--skeleton", str(sk_path))
        check("exit 0", r.returncode == 0, (r.stdout or "")[-800:] + (r.stderr or "")[-300:])
        # 断言"零 FAIL"而非写死 PASS 项数（检查项随版本增加，写死会误报）
        check("全部检查项无 FAIL",
              "0 FAIL" in r.stdout and "[FAIL]" not in r.stdout, (r.stdout or "")[-300:])
        check("C1-C11 十一项都跑到",
              all(f"[PASS] C{i}" in r.stdout for i in range(1, 12)),
              (r.stdout or "")[-500:])

        # 变异：把步标题数字改坏，必须 FAIL（证明验收不是永远 PASS）
        broken = tmp / "broken.md"
        broken.write_text(text.replace("## 第 7 步：支撑功能（6 文件", "## 第 7 步：支撑功能（9 文件"),
                          encoding="utf-8")
        r2 = _run("verify_checklist", "--checklist", str(broken), "--skeleton", str(sk_path))
        check("数字被改坏 → 退出码 1", r2.returncode == 1, str(r2.returncode))
        check("报 C4 FAIL", "[FAIL] C4" in r2.stdout, (r2.stdout or "")[-400:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_scope_filter_smoke():
    print("\n[7] 范围过滤 — 骨架 --exclude 只收后端，scope 记入 skeleton.json")
    tmp = Path(tempfile.mkdtemp(prefix="smoke_scope_"))
    try:
        root = tmp / "proj"
        backend = ["backend/src/main/java/com/demo/A.java",
                   "backend/src/main/java/com/demo/B.java"]
        frontend = ["frontend/src/api/order.ts", "frontend/src/utils/fmt.js"]
        for rel in backend + frontend:
            f = root / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("class X {}\n", encoding="utf-8")

        task = "task-smoke-scope"
        r = _run("extract_skeleton", "--root", str(root), "--task-id", task,
                 "--exclude", "frontend")
        check("exit 0", r.returncode == 0, r.stderr)
        sk_path = WORK_DIR / task / "skeleton.json"
        check("骨架落盘", sk_path.is_file(), str(sk_path))
        sk = json.loads(sk_path.read_text(encoding="utf-8"))
        check("只收 2 个后端文件", sk["total_files"] == 2, str(sk["total_files"]))
        check("无前端文件", not any("frontend" in f["path"] for f in sk["files"]))
        check("scope.exclude 已记录", sk["scope"]["exclude"] == ["frontend"], str(sk.get("scope")))
        check("skipped_out_of_scope == 2", sk.get("skipped_out_of_scope") == 2,
              str(sk.get("skipped_out_of_scope")))
        _safe_rmtree(WORK_DIR / task)

        # 无过滤时应收到 4 个
        task2 = "task-smoke-scope-all"
        _run("extract_skeleton", "--root", str(root), "--task-id", task2)
        sk2 = json.loads((WORK_DIR / task2 / "skeleton.json").read_text(encoding="utf-8"))
        check("无过滤收到全部 4 个", sk2["total_files"] == 4, str(sk2["total_files"]))
        check("无过滤时 scope 为空", sk2["scope"] == {"include": [], "exclude": []},
              str(sk2.get("scope")))
        _safe_rmtree(WORK_DIR / task2)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_work_dir_lifecycle():
    print("\n[8] .work/<task-id>/ 默认落盘 + 清理生命周期")
    _safe_rmtree(TASK_DIR)
    r = _run("extract_skeleton", "--root", str(SAMPLE_PY), "--task-id", TASK_ID)
    check("exit 0", r.returncode == 0, r.stderr)
    check("默认落盘到 .work/<task-id>/skeleton.json", (TASK_DIR / "skeleton.json").is_file())
    check("stdout 提示落盘路径", str(TASK_DIR / "skeleton.json") in r.stdout, r.stdout)

    # fetch_sources --from-skeleton 不传路径默认读 .work/<task-id>/skeleton.json
    r2 = _run("fetch_sources", "--root", str(SAMPLE_PY), "--task-id", TASK_ID,
              "--from-skeleton", "--top", "1", "--out", "-")
    check("--from-skeleton 默认读 .work/<task-id>/skeleton.json", r2.returncode == 0, r2.stderr)

    # 清理（软断言：WorkBuddy sandbox 下 shutil.rmtree 会被 safe-delete 拦截，
    # 这是环境限制非 skill bug；只删本任务的 task 目录，不删整个 .work/——
    # 整删会端掉并行会话的目录，这正是并发隔离机制要防的）
    ok = _safe_rmtree(TASK_DIR)
    if ok and not TASK_DIR.exists():
        check("清理后 .work/<task-id>/ 不存在", True)
    else:
        print("  [SKIP] 清理被 safe-delete 拦截（sandbox 环境限制，非 skill bug）")


def main() -> int:
    print(f"=== Code-Explain-Expert v4.1 smoke test ===")
    print(f"skill root : {SKILL_ROOT}")
    print(f"python     : {PYTHON}")
    test_extract_skeleton_py()
    test_extract_skeleton_java()
    test_extract_skeleton_lua()
    test_fetch_sources()
    test_bigfile_split()
    test_verify_checklist()
    test_scope_filter_smoke()
    test_work_dir_lifecycle()
    print(f"\n=== 结果: {_passed} passed, {_failed} failed ===")
    return 1 if _failed else 0


if __name__ == "__main__":
    sys.exit(main())
