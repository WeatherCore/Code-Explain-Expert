# `.work` 并发隔离 — 手动并行验收清单

> 部署前由你本人执行。自动化回归(`tests/test_concurrent_isolation.py`,43 项)已全绿,
> 本清单补的是自动化覆盖不到的部分:真实多会话 + 真实 LLM 行为 + 真实清理动作。
> 预计耗时:10~15 分钟。

---

## 准备

- 3 个不同的测试项目(任选小型项目;可用 `tests/fixtures/sample-py`、`sample-java`,
  再临时复制一份改名充当第三个,或用你手边任意小项目)。
- 3 个并行会话(同一 skill 安装目录,即模拟线上并行场景)。
- 不需要 git,项目无版本控制也行。

---

## A. 并行互不覆盖(核心场景)

| # | 步骤 | 预期 |
|---|---|---|
| A1 | 三个会话**同时**分别对三个不同项目发起"给核心模块加注释"任务 | 各会话 Step 1 都报出自己的 task-id(形如 `task-20261107T1030-x1y2`)并告知产物目录 `.work/<task-id>/` |
| A2 | 三个会话都进入 Step 1 后,查看 skill 目录下 `.work/` | 存在 **3 个不同的 `task-*` 目录**,每个目录里有各自的 `skeleton.json` |
| A3 | 抽查每个 `skeleton.json` 的 `project_root` 字段 | 三者各指向各自的项目根,互不相同 |
| A4 | 等三个会话都进入 Step 3(开始捞源码/写注释) | 各 `.work/<task-id>/batch.txt` 只含自己项目的文件头(`FILE: <路径>`);任何会话不报 "task-id 疑似跨项目复用" |
| A5 | 任务全部结束后查看 `.work/` | 三个 task 目录各自被本会话清理(若 sandbox 拦截则保留,属预期,见 C 组) |

**A 组失败判据**:任一会话的 skeleton/batch 内容出现**别的项目**的文件路径 → 隔离失效,停止部署。

---

## B. 防护行为抽查(可选,5 分钟)

| # | 步骤 | 预期 |
|---|---|---|
| B1 | 手动跑 `python scripts/extract_skeleton.py --root <某项目>`(**不带** `--task-id`) | exit 2,报错文案含 `--task-id` 与 `SKILL.md` |
| B2 | 手动跑 `python scripts/extract_skeleton.py --root <某项目> --task-id ../evil` | exit 2,报"非法 --task-id",`.work/` 下无新目录 |
| B3 | 手动跑 `python scripts/extract_skeleton.py --root <项目A> --task-id <B项目占用的task-id>` | exit 1,报 "task-id 疑似跨项目复用",B 的 skeleton 未被覆盖 |

---

## C. 清理纪律与自愈

| # | 步骤 | 预期 |
|---|---|---|
| C1 | 任一正常结束的会话,检查其收尾动作 | 只删除自己的 `.work/<task-id>/`,**没有** `rmtree` 整个 `.work/` 的动作 |
| C2 | 人为保留一个 task 目录(把 mtime 改到 15 天前:`python -c "import os,time; os.utime(r'<skill目录>/.work/task-xxx', (0,0))"`),再跑一次 `extract_skeleton.py --task-id <新id> --root <任一项目>` | stdout 出现 `[INFO] 陈旧清扫`,15 天目录被删,新目录与其他目录完好 |
| C3 | 全部结束后看 `.work/` | 没有任何 `.tmp` 文件残留 |

---

## D. 语义回归(确认隔离没改坏原有功能)

| # | 步骤 | 预期 |
|---|---|---|
| D1 | 单会话跑一个完整小项目任务(Step 0→3) | STUDY_CHECKLIST.md 正常产出(含第 0 步自足版全局认知);注释密度自检照常 PASS |
| D2 | 大文件(>500 行)路径 | `bigfile_split.py` 落盘 `.work/<task-id>/chunks.json`,切块注释流程正常 |
| D3 | 自动化:`python tests/test_concurrent_isolation.py`(及其余 6 个测试) | 7 套件全 rc=0 |

---

## 通过标准

A 组全过 + C1 + C3 = **可部署**。B/D 组失败按失败项修复后重验。

## 部署(验收通过后,由你本人执行)

1. 停止所有正在运行该 skill 的会话(避免热替换时读到半新半旧的脚本)。
2. 将 `Code-Explain-Expert-v4.0/` 整体同步到安装目录(覆盖 SKILL.md、scripts/、references/、tests/)。
3. **部署后删除安装目录里的旧 `.work/`**(若有)——旧版散文件 `skeleton.json`/`batch.txt`/`chunks.json`
   已无读取方,留着只占地方;新的清扫机制 14 天后也会回收它,删除只是提前一步。
4. 用 B1 做一次部署后冒烟(缺 `--task-id` 应报错)。
