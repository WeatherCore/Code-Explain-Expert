#!/usr/bin/env python3
"""test_concurrent_isolation.py — .work 并发隔离回归测试（v4.0 任务级隔离机制）。

背景：v4.0 早期版本中间产物固定写在 skill 目录 `.work/skeleton.json` 等共享路径，
多会话并行（哪怕分析不同项目）互相覆盖。本测试锁定修复后的隔离机制不再退化。

验证目标（SKILL.md Step 1 / orchestration-guide.md "并发行为" / limitations.md §7.2）：
1. 缺 --task-id 直接报错退出（exit 2），不落盘
2. 非法 task-id（路径逃逸字符）报错退出
3. 各任务产物落在各自 .work/<task-id>/ 内，互不覆盖（多进程并行写者模拟）
4. 原子写：并行读者读到的 skeleton.json 永远是完整 JSON，无 .tmp 残留
5. 交叉污染保险丝：task 目录里 skeleton 的 project_root 与本次 --root 不一致时拒绝
6. 14 天陈旧清扫：删超龄 task-* 目录与旧版散文件，不碰新鲜目录

跑法：python tests/test_concurrent_isolation.py（纯标准库，无第三方依赖）
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
PYTHON = sys.executable
SCRIPTS = SKILL_ROOT / "scripts"
FIXTURES = SKILL_ROOT / "tests" / "fixtures"
SAMPLE_PY = FIXTURES / "sample-py"
WORK_ROOT = SKILL_ROOT / ".work"

_passed = 0
_failed = 0

# 子进程统一用 UTF-8 输出、父进程统一按 UTF-8 解码：
# Windows 控制台默认 GBK 时，中文 stderr 会让 subprocess 解码线程崩溃（stderr 变 None）
_CHILD_ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}
_TEXT_KW = {"encoding": "utf-8", "errors": "replace", "env": _CHILD_ENV}


def check(name: str, cond: bool, detail: str = "") -> None:
    global _passed, _failed
    if cond:
        _passed += 1
        print(f"  [PASS] {name}")
    else:
        _failed += 1
        print(f"  [FAIL] {name} {detail}")


def _run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [PYTHON, str(SCRIPTS / f"{script}.py"), *args],
        capture_output=True, text=True, cwd=str(SKILL_ROOT), **_TEXT_KW,
    )


def _make_project(tmp: Path, marker: str) -> Path:
    """造一个最小可分析项目（唯一文件含唯一类名，供 skeleton 差异化断言）。"""
    proj = tmp / f"proj-{marker}"
    (proj / "app").mkdir(parents=True)
    (proj / "app" / "core.py").write_text(
        f"class {marker.capitalize()}Core:\n    def run(self):\n        return '{marker}'\n",
        encoding="utf-8",
    )
    return proj


def test_missing_task_id_rejected():
    print("\n[1] 缺 --task-id 报错退出，不落盘")
    for script in ("extract_skeleton", "fetch_sources", "bigfile_split"):
        base_args = {
            "extract_skeleton": ["--root", str(SAMPLE_PY)],
            "fetch_sources": ["--root", str(SAMPLE_PY), "--files", "app/payment.py", "--out", "-"],
            "bigfile_split": ["--file", str(SAMPLE_PY / "app" / "payment.py"), "--out", "-"],
        }[script]
        r = _run(script, *base_args)
        check(f"{script} 缺 --task-id -> exit 2", r.returncode == 2,
              f"rc={r.returncode} stderr={r.stderr[:120]}")
        check(f"{script} 报错文案指向文档", "--task-id" in r.stderr and "SKILL.md" in r.stderr,
              r.stderr[:160])


def test_illegal_task_id_rejected():
    print("\n[2] 非法 task-id（路径逃逸）报错退出")
    bad_ids = ("..", "a/b", "a\\b", ".hidden", "-lead")
    before = {e.name for e in WORK_ROOT.iterdir()} if WORK_ROOT.is_dir() else set()
    for bad in bad_ids:
        r = _run("extract_skeleton", "--root", str(SAMPLE_PY), "--task-id", bad)
        check(f"task-id {bad!r} -> exit 2", r.returncode == 2, f"rc={r.returncode} {r.stderr[:100]}")
    # 所有非法 task-id 都不得在 .work/ 下新建任何条目
    # （不能用 (WORK_ROOT / "..").exists() 判断——它解析为 skill 根，恒存在）
    after = {e.name for e in WORK_ROOT.iterdir()} if WORK_ROOT.is_dir() else set()
    check("非法 task-id 未在 .work/ 新建任何目录", not (after - before), str(after - before))


def test_parallel_isolation():
    print("\n[3] 多进程并行写者——产物各归各的 task 目录，互不覆盖")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        procs = []
        ids = []
        for i in range(5):
            tid = f"task-test-par{i:02d}"
            ids.append(tid)
            proj = _make_project(tmp, f"p{i}")
            procs.append(subprocess.Popen(
                [PYTHON, str(SCRIPTS / "extract_skeleton.py"),
                 "--root", str(proj), "--task-id", tid],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                cwd=str(SKILL_ROOT), **_TEXT_KW,
            ))
        outs = [p.communicate() for p in procs]
        for tid, (out, err), p in zip(ids, outs, procs):
            sk_path = WORK_ROOT / tid / "skeleton.json"
            check(f"{tid} exit 0", p.returncode == 0, err[:150])
            if p.returncode == 0:
                sk = json.loads(sk_path.read_text(encoding="utf-8"))
                check(f"{tid} skeleton 归属正确（含 p 系列类）",
                      any("Core" in c["name"] for f in sk["files"] for c in f["classes"]),
                      str(sk["files"])[:120])
        # 互不覆盖：5 个目录 5 份文件各不相同
        contents = {(WORK_ROOT / t / "skeleton.json").read_text(encoding="utf-8") for t in ids}
        check("5 份 skeleton 内容互不相同（未互相覆盖）", len(contents) == 5, f"{len(contents)} distinct")


def test_atomic_readers():
    print("\n[4] 原子写——并行读者永不读到半截 JSON，无 .tmp 残留")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        tid = "task-test-atomic"
        proj = _make_project(tmp, "atom")
        # 先落一份
        r = _run("extract_skeleton", "--root", str(proj), "--task-id", tid)
        check("初版 skeleton 落盘", r.returncode == 0 and (WORK_ROOT / tid / "skeleton.json").is_file(),
              f"rc={r.returncode} {r.stderr or ''}"[:150])
        # 1 个写者反复覆盖写 + 3 个读者并发读，持续约 3 秒
        proj2 = _make_project(tmp, "atom2")
        stop = time.time() + 3.0
        writer = subprocess.Popen(
            [PYTHON, "-c", (
                "import subprocess,sys,time\n"
                "end=time.time()+2.5\n"
                "while time.time()<end:\n"
                f"    subprocess.run([sys.executable, r'{SCRIPTS / 'extract_skeleton.py'}',\n"
                f"        '--root', r'{proj2}', '--task-id', r'{tid}'], capture_output=True)\n"
            )],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=str(SKILL_ROOT),
        )
        bad_reads = 0
        reads = 0
        while time.time() < stop:
            try:
                json.loads((WORK_ROOT / tid / "skeleton.json").read_text(encoding="utf-8"))
                reads += 1
            except FileNotFoundError:
                bad_reads += 1  # 不应发生
            except json.JSONDecodeError:
                bad_reads += 1  # 半截文件 = 原子性被破坏
        writer.wait()
        tmps = [p.name for p in (WORK_ROOT / tid).iterdir() if p.name.endswith(".tmp")]
        check(f"读者完成 {reads} 次读取（>5 次才有统计意义）", reads > 5, str(reads))
        check("0 次读到半截/缺失", bad_reads == 0, f"{bad_reads} bad of {reads}")
        check("无 .tmp 残留", not tmps, str(tmps))


def test_cross_project_fuse():
    print("\n[5] 交叉污染保险丝——project_root 不一致时拒绝")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        tid = "task-test-fuse"
        proj_a = _make_project(tmp, "alpha")
        proj_b = _make_project(tmp, "beta")
        # A 项目占住 task 目录
        r = _run("extract_skeleton", "--root", str(proj_a), "--task-id", tid)
        check("A 项目骨架写入", r.returncode == 0, r.stderr[:150])
        # B 项目同 task-id 复用：写入侧拒绝
        r2 = _run("extract_skeleton", "--root", str(proj_b), "--task-id", tid)
        check("extract_skeleton 写入侧拒绝", r2.returncode == 1 and "跨项目复用" in r2.stderr,
              f"rc={r2.returncode} {r2.stderr[:150]}")
        check("A 的 skeleton 未被覆盖",
              json.loads((WORK_ROOT / tid / "skeleton.json").read_text(encoding="utf-8"))["project_root"]
              == proj_a.resolve().as_posix())
        # 读取侧：--from-skeleton 拿 B 项目来读 A 的骨架 -> 拒绝
        r3 = _run("fetch_sources", "--root", str(proj_b), "--task-id", tid,
                  "--from-skeleton", "--top", "1", "--out", "-")
        check("fetch_sources 读取侧拒绝", r3.returncode == 1 and "跨项目复用" in r3.stderr,
              f"rc={r3.returncode} {r3.stderr[:150]}")


def test_stale_sweep():
    print("\n[6] 14 天陈旧清扫——删超龄目录与旧版散文件，不碰新鲜目录")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        old_tid = "task-test-old"
        fresh_tid = "task-test-fresh"
        proj = _make_project(tmp, "sweep")
        # 造一个新鲜的
        r = _run("extract_skeleton", "--root", str(proj), "--task-id", fresh_tid)
        check("新鲜任务落盘", r.returncode == 0, r.stderr[:150])
        # 造一个 15 天前的旧目录
        old_dir = WORK_ROOT / old_tid
        old_dir.mkdir(parents=True, exist_ok=True)
        (old_dir / "skeleton.json").write_text("{}赃", encoding="utf-8")
        stale_ts = time.time() - 15 * 86400
        os.utime(old_dir, (stale_ts, stale_ts))
        # 造旧版散文件（15 天前）
        legacy = WORK_ROOT / "skeleton.json"
        legacy.write_text("{}", encoding="utf-8")
        os.utime(legacy, (stale_ts, stale_ts))

        r2 = _run("extract_skeleton", "--root", str(proj), "--task-id", fresh_tid)
        check("重跑 exit 0", r2.returncode == 0, r2.stderr[:150])
        check("超龄 task 目录被清", not old_dir.exists())
        check("超龄旧版散文件被清", not legacy.exists())
        check("新鲜目录幸存", (WORK_ROOT / fresh_tid / "skeleton.json").is_file())
        info = "陈旧清扫" in r2.stdout or "陈旧清扫" in r2.stderr
        check("stdout 报告清扫动作", info, r2.stdout[:200])


def test_lifecycle_from_skeleton():
    print("\n[7] 生命周期——--from-skeleton 默认读本任务目录 + batch.txt 头部标注")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        tid = "task-test-life"
        proj = _make_project(tmp, "life")
        r = _run("extract_skeleton", "--root", str(proj), "--task-id", tid)
        check("skeleton 落盘", r.returncode == 0, r.stderr[:150])
        check("落盘路径是 .work/<task-id>/skeleton.json",
              (WORK_ROOT / tid / "skeleton.json").is_file())
        r2 = _run("fetch_sources", "--root", str(proj), "--task-id", tid,
                  "--from-skeleton", "--top", "1", "--out", "-")
        check("--from-skeleton 默认读本任务目录", r2.returncode == 0, r2.stderr[:150])
        check("batch 头部含 TASK_ID", "TASK_ID: task-test-life" in r2.stdout, r2.stdout[:120])
        check("batch 头部含 PROJECT_ROOT", "PROJECT_ROOT:" in r2.stdout, r2.stdout[:160])
        # 收尾：模拟任务收尾只删自己的目录
        shutil.rmtree(WORK_ROOT / tid, ignore_errors=True)
        check("收尾删除后本任务目录不存在", not (WORK_ROOT / tid).exists())


def main() -> int:
    print("=== .work 并发隔离回归测试 ===")
    try:
        test_missing_task_id_rejected()
        test_illegal_task_id_rejected()
        test_parallel_isolation()
        test_atomic_readers()
        test_cross_project_fuse()
        test_stale_sweep()
        test_lifecycle_from_skeleton()
    finally:
        # 清理本测试产生的 task 目录（绝不删整个 .work/——本测试自身就是防这个的）
        for name in ("task-test-par00", "task-test-par01", "task-test-par02",
                     "task-test-par03", "task-test-par04", "task-test-atomic",
                     "task-test-fuse", "task-test-old", "task-test-fresh", "task-test-life"):
            shutil.rmtree(WORK_ROOT / name, ignore_errors=True)
        legacy = WORK_ROOT / "skeleton.json"
        if legacy.is_file() and legacy.read_text(encoding="utf-8") == "{}":
            legacy.unlink(missing_ok=True)
    print(f"\n=== 结果: {_passed} passed, {_failed} failed ===")
    return 1 if _failed else 0


if __name__ == "__main__":
    sys.exit(main())
