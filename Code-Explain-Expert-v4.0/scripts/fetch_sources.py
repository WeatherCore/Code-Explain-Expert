#!/usr/bin/env python3
"""fetch_sources.py — 精准捞取：按优先级/文件 ID 批量取出完整源码。

LLM 基于 skeleton.json 决策出注释优先级后，用本脚本分批捞取完整源码，
避免一次性将整个项目塞进上下文。

用法:
    python fetch_sources.py --root <项目根> --task-id <task-id> --files a.py,b.py
    python fetch_sources.py --root <项目根> --task-id <task-id> --from-skeleton --ids 0,3,5
    python fetch_sources.py --root <项目根> --task-id <task-id> --from-skeleton --top 5
    # --task-id 必填：与 extract_skeleton.py 生成时保持一致（产物隔离在 .work/<task-id>/）
    # --from-skeleton 不传路径时默认读 skill .work/<task-id>/skeleton.json
    # --out 不传时默认落盘到 skill .work/<task-id>/batch.txt；- = stdout；<路径> = 自定义
    # 安全约束：解析出的源码路径必须落在 --root 内；--out 不能指向客户项目目录内
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

# skill 工作目录：中间产物自动落盘到 .work/<task-id>/（任务级隔离），不污染客户项目
SKILL_ROOT = Path(__file__).resolve().parent.parent
WORK_ROOT = SKILL_ROOT / ".work"

FILE_HEADER = "\n\n" + "=" * 72 + "\nFILE: {path}\n" + "=" * 72 + "\n"


# ---------------------------------------------------------------------------
# 并发隔离：task-id 校验 / 原子写 / 交叉污染保险丝
# （与 extract_skeleton.py 同构；两处独立实现，脚本必须可单独拷走运行）
# ---------------------------------------------------------------------------

_TASK_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


def resolve_task_dir(task_id: str | None) -> Path:
    """校验 --task-id 并解析任务工作目录 `.work/<task-id>/`（必填，规则同 extract_skeleton.py）。"""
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
    """原子写盘：同目录临时文件 + os.replace（同 extract_skeleton.py）。"""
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


def check_skeleton_project_root(sk_path: Path, root: Path) -> None:
    """交叉污染保险丝（读取侧）：skeleton.json 属于别的项目时拒绝执行。

    fetch_sources 按 skeleton 的文件清单捞源码，若 task-id 被跨项目复用，
    会拿 A 项目清单去注释 B 项目文件——这是最贵的故障模式，宁可拒绝。
    """
    try:
        recorded = json.loads(sk_path.read_text(encoding="utf-8")).get("project_root")
    except (OSError, ValueError):
        print(f"[WARN] {sk_path} 无法解析（疑似旧版残留或半截文件），请重跑 extract_skeleton.py", file=sys.stderr)
        sys.exit(1)
    if recorded and Path(str(recorded)).resolve().as_posix() != root.as_posix():
        print(
            f"[ERROR] task-id 疑似跨项目复用：{sk_path} 记录的项目是 {recorded}，"
            f"本次 --root 是 {root.as_posix()}。请使用本任务自己的 task-id，"
            "或重跑 extract_skeleton.py。",
            file=sys.stderr,
        )
        sys.exit(1)


def resolve_paths(root: Path, args) -> list[str]:
    if args.files:
        return [p.strip() for p in args.files.split(",") if p.strip()]
    if args.from_skeleton is not None:
        # --from-skeleton 不传路径时 const 默认读 skill .work/<task-id>/skeleton.json
        sk_path = Path(args.from_skeleton)
        check_skeleton_project_root(sk_path, root)
        sk = json.loads(sk_path.read_text(encoding="utf-8"))
        files = sk.get("files", [])
        if args.ids:
            raw_ids = [i.strip() for i in args.ids.split(",") if i.strip()]
            try:
                nums = [int(i) for i in raw_ids]
            except ValueError:
                print("[ERROR] --ids 必须是逗号分隔的整数", file=sys.stderr)
                sys.exit(2)
            bad = [n for n in nums if n < 0 or n >= len(files)]
            if bad:
                print(f"[ERROR] --ids 越界: {bad}（skeleton 共 {len(files)} 个文件，"
                      f"索引 0..{len(files) - 1}）", file=sys.stderr)
                sys.exit(2)
            return [files[n]["path"] for n in nums]
        if args.top:
            return [f["path"] for f in files[: args.top]]
        print("[ERROR] 需提供 --ids 或 --top", file=sys.stderr)
        sys.exit(1)
    print("[ERROR] 需提供 --files 或 --from-skeleton", file=sys.stderr)
    sys.exit(1)


def main() -> int:
    parser = argparse.ArgumentParser(description="按优先级批量捞取完整源码，输出拼接批次文件")
    parser.add_argument("--root", required=True, help="项目根目录")
    parser.add_argument("--out", default=None, help="输出路径（默认自动落盘到 skill .work/<task-id>/batch.txt；- = stdout；<路径> = 自定义）")
    parser.add_argument("--task-id", default=None, help="任务隔离 ID（必填，与 extract_skeleton.py 生成时一致），产物落盘 .work/<task-id>/，并行会话互不覆盖")
    parser.add_argument("--files", default=None, help="逗号分隔的相对路径列表")
    parser.add_argument("--from-skeleton", nargs="?", const="", default=None,
                        help="从 skeleton.json 读取文件列表（不传路径默认读本任务 .work/<task-id>/skeleton.json）")
    parser.add_argument("--ids", default=None, help="skeleton.json 中 files 数组的索引，逗号分隔")
    parser.add_argument("--top", type=int, default=None, help="取 files 数组前 N 个")
    parser.add_argument("--max-bytes", type=int, default=60000, help="单个批次最大字节数（默认 60000）")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"[ERROR] 根目录不存在: {root}", file=sys.stderr)
        return 1

    task_dir = resolve_task_dir(args.task_id)
    # --from-skeleton 不带显式路径时，默认读本任务的 .work/<task-id>/skeleton.json
    if args.from_skeleton == "":
        args.from_skeleton = str(task_dir / "skeleton.json")

    paths = resolve_paths(root, args)
    if not paths:
        print("[ERROR] 未解析到任何文件", file=sys.stderr)
        return 1

    if args.out and args.out != "-":
        out_path = Path(args.out).resolve()
        if _is_within_root(out_path, root):
            print("[ERROR] --out 不能指向客户项目目录内；请用默认 "
                  ".work/<task-id>/batch.txt 或 stdout", file=sys.stderr)
            return 2

    resolved_paths: list[tuple[str, Path]] = []
    for rel in paths:
        candidate = Path(rel)
        resolved = candidate.resolve() if candidate.is_absolute() else (root / candidate).resolve()
        if not _is_within_root(resolved, root):
            print(f"[ERROR] 路径越出项目根: {rel}（只允许读取 --root 下的文件）", file=sys.stderr)
            return 2
        resolved_paths.append((resolved.relative_to(root).as_posix(), resolved))

    chunks: list[str] = []
    chunk_files: list[str] = []  # 与 chunks 一一对应的相对路径，用于打印
    current = 0
    skipped_due_to_size: list[str] = []
    for rel, p in resolved_paths:
        if not p.is_file():
            print(f"[WARN] 跳过不存在的文件: {rel}", file=sys.stderr)
            continue
        try:
            content = p.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"[WARN] 读取失败 {rel}: {exc}", file=sys.stderr)
            continue
        block = FILE_HEADER.format(path=rel) + content
        block_bytes = len(block.encode("utf-8"))
        if chunks and current + block_bytes > args.max_bytes:
            skipped_due_to_size.append(rel)
            continue  # 超批次上限，跳过本文件（不 break，继续看后续小文件能否塞进）
        chunks.append(block)
        chunk_files.append(rel)
        current += block_bytes

    if not chunks:
        print("[ERROR] 未捞取到任何内容", file=sys.stderr)
        return 1

    if skipped_due_to_size:
        print(f"[INFO] 因 max-bytes={args.max_bytes} 截断，以下文件留到下一批：", file=sys.stderr)
        for f in skipped_due_to_size:
            print(f"         - {f}", file=sys.stderr)

    batch_text = (
        f"TASK_ID: {args.task_id}\n"
        f"PROJECT_ROOT: {root.as_posix()}\n"
        f"GENERATED_AT: {time.strftime('%Y-%m-%dT%H:%M:%S')}\n"
    ) + "".join(chunks)
    summary = f"文件数: {len(chunks)} | 字节: {current}"
    if args.out == "-":
        print(batch_text)
        print(f"[OK] 批次已输出到 stdout | {summary}", file=sys.stderr)
        print(f"     已读取: {chunk_files}", file=sys.stderr)
    else:
        out_path = Path(args.out) if args.out else task_dir / "batch.txt"
        atomic_write_text(out_path, batch_text)
        print(f"[OK] 批次已写入 {out_path} | {summary}")
        print(f"     已读取: {chunk_files}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
