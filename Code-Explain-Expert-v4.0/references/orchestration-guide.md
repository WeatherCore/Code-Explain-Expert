# 五阶段流水线详解（Orchestrator 操作手册）

本文是 SKILL.md 工作流的分支细节。按当前模式读取对应阶段。

## 阶段 0：写入前确认护栏（所有模式的前置，先于一切写入）

**目的**：保证用户知情同意，跳过非源码文件。**v4.0 起不再替用户备份**——备份与版本控制由用户自己负责。

执行步骤：
1. **不执行任何 git 写操作，不造任何 .bak / .cc_hash.json / .cc_split 文件**。备份是用户的事，skill 只告知不替决策。
2. 跳过清单（不读不注）：测试目录（test/tests/spec/__tests__/e2e）、配置、文档、静态资源、构建产物（target/dist/node_modules/.git/__pycache__）。`extract_skeleton.py` 已内置过滤，但 LLM 在定向场景手动指定 `--files` 时需自查。
3. **批量写回前向用户确认**：列出本次将修改的文件清单（含行数估计与意图注释条数预估），并提醒"请按你自己的方式做好备份（git commit、拷贝副本、IDE 本地历史等均可），本 skill 不替你备份、也不动你的 git 状态"。用户确认后再写。

## 阶段 1：勘察（Scout）

**目的**：在不读实现代码的情况下，建立全仓库心智地图。

执行步骤：
0. **生成任务隔离 ID**（每次任务开始，先于一切脚本调用）：格式 `task-<YYYYMMDDTHHMM>-<4位随机>`（如 `task-20261107T0545-a3f2`）。生成后告知用户"本次任务的中间产物在 skill 目录 `.work/<task-id>/` 下"。多个并行会话共享同一 skill 目录，task-id 是产物隔离边界；后续所有脚本调用都带同一个 `--task-id`。
1. `python scripts/extract_skeleton.py --root <项目根> --task-id <task-id> [--include ...] [--exclude ...]`
   - **自动落盘到 skill 目录下 `.work/<task-id>/skeleton.json`**（不污染客户项目），LLM 用 Read 工具读取
   - 产出：模块分布、文件清单、每个文件的类/方法签名/imports/引用类型/依赖边/已有注释率
   - **范围过滤**：前后端分离且只要后端时加 `--exclude frontend,web,admin-ui`（或 `--include backend,server`）。范围会记进骨架的 `scope` 字段，清单验收自动继承——范围没进骨架，后端清单会被 C2 判成漏文件（guide §1.5）
2. 读项目 README（若存在）与 `.work/<task-id>/skeleton.json` 的 `modules`、`dependency_links`
3. 识别：语言（`language_hint`）、总文件数、核心模块（依赖边入度最高的文件 = 被依赖最多 = 越底层越重要；出度高的 = 编排者）

**优先级决策输入**（给 LLM 的全局上下文 = 骨架 JSON + README）：
- 出度高的文件（Controller/入口）：先注释，读者先看到入口
- 入度高的文件（Service/Domain）：核心业务，优先但可稍后（理解其调用方后再注释更准）
- `existing_Explain_ratio` < 0.1 的文件：注释真空区，值得优先
- 跳过：配置文件、文档、静态资源、测试（脚本已过滤）

**定向攻坚模式**（场景 B）：`--path <目标目录>` 只扫目标；同时读一次全仓 `modules` 概要定位目标模块在整体中的位置（先宏观定位，再微观精读）。

## 阶段 2：生成 ZHIDAO.md（全量模式必需）

> **独立模式跳过本阶段**：用户只要精读清单（"清单就够了，不用写导航文档"）时，不生成 ZHIDAO.md，直接进阶段 2d；导航职责由清单第 0 步的自足版全局认知承担（见 `study-checklist-guide.md` §5.2）。

1. 按 `references/navigation-guide.md`（唯一权威：10 章黄金模板 + 风格特征 + 验收清单）生成；风格把握不准时对照 `references/samples/ZHIDAO.md`（用户认可的黄金样例）
2. 五个通用板块缺一不可：技术栈识别 / 目录树 / 模块职责 / 依赖流向 / 推荐阅读路径（在 10 章模板中的落点见 navigation-guide.md §1.2）
3. 依赖流向数据来源：`dependency_links` + 模块推断，可手绘 ASCII 图或 Mermaid
4. 推荐阅读路径：从低依赖到高依赖（先工具/领域模型，后 Service，最后 Controller/入口），标出"快速上手 3 文件"
5. 输出 `ZHIDAO.md` 到项目根目录，交付用户确认后再进入阶段 3

## 阶段 2d：生成 STUDY_CHECKLIST.md（学习者模式，可选）

**目的**：给"要全量精读"的用户一份可打勾、可估算时间、可自测的路线图。与阶段 2 的地图互补（地图讲机制，清单管进度），也可独立交付。

执行步骤：
1. 读 `references/study-checklist-guide.md`（唯一权威）+ 本任务 `.work/<task-id>/skeleton.json`
2. 先定模式：并存（阶段 2 已生成 ZHIDAO，第 0 步引用其章节）还是独立（不生成 ZHIDAO，第 0 步内联全局认知四节）
3. **再定范围**：用户只要后端时，骨架必须用 `--exclude frontend,web`（或 `--include backend`）重跑——范围没进骨架，C2 会把后端清单判成漏文件；清单头部同步加一行范围声明（guide §1.5）
4. 按七板块骨架写：头部三行声明（+ 范围声明）→ 使用说明 → 第 0 步 → 第 1…N 步 → 附录 A/B/C
5. 逐文件条目按四层分级；说明密度按层递减；⭐⭐/⭐ 必须带机制链/坑/契约之一
6. 每步末尾写 2–5 道可判分自检题（禁送分题）
7. **交付前必跑 `python scripts/verify_checklist.py --checklist <项目根>/STUDY_CHECKLIST.md --skeleton .work/<task-id>/skeleton.json --project-root <项目根>`**：11 项检查（含 C11 范围守卫），FAIL 清零才交付；有增删条目或改范围必须重跑（数字分布在 4 个板块，改一处要同步 4 处）
8. 大项目（`total_files > 200`）先做单模块完整样板给用户验收，再铺全量

**与注释阶段的关系**：清单可先于注释产出（读者按清单读未注释代码），也可在注释之后产出（读者读带注释代码）。若注释已完成，清单条目说明可引用注释里的机制描述，一致性更好。

## 阶段 3：精准注释（核心循环，v4.1 逐行密度）

**批处理协议（上下文预算红线）**：
- 每轮处理 **1-2 个文件**（大文件 > 500 行**单文件单轮**）——逐行密度下单文件的注释量约为代码量的 0.8-1 倍，旧版"每轮 3-5 文件"预算不再适用
- **一遍到位**：类/方法/行级注释在同一遍写全（逻辑单元全覆盖，判据见 `comment-style-guide.md` §1/§3.1）。**不存在"第二遍补行内"**——旧版两遍策略在轮次预算下第二遍几乎从不发生，逐行必须一次完成
- 每轮流程：
  1. 从优先级队列取下一批文件（从 `.work/<task-id>/skeleton.json` 的 `files` 数组提取路径）
  2. `python scripts/fetch_sources.py --root <项目根> --task-id <task-id> --files <逗号分隔路径> --max-bytes 60000`（**自动落盘到 `.work/<task-id>/batch.txt`**，LLM 用 Read 工具读取；也可用 `--from-skeleton` + `--ids`/`--top` 按骨架索引捞取）
  3. 读取 `.work/<task-id>/batch.txt` 的源码批次，按 `references/comment-style-guide.md`（v4.1 逐行密度）+ `references/language-adaptation.md` 生成注释
  4. 用编辑工具逐文件写入（只新增注释行，不触碰逻辑行）
  5. **单文件立即验收**（见下方"密度验收循环"），PASS 才记录该文件已完成
- 每完成 5 个文件自查：git 仓库用 `git diff --stat` 确认只有注释行新增、无逻辑变更；非 git 仓库用 `fetch_sources.py` 重新捞原文件比对

**大文件切块**（单文件 > 500 行）：
- 先跑 `python scripts/bigfile_split.py --file <file> --task-id <task-id> --max-lines 800 --overlap 40`（**自动落盘到 `.work/<task-id>/chunks.json`**，不污染客户项目）
- **v4.0：切块清单 JSON 只含行号区间，`chunk_file` 字段始终为 None，不再落盘切块文件到客户项目**（v3 的 `.cc_split/` 已移除）
- 逐块注释：用 Read 工具按 `start_line`/`end_line` 的 offset/limit 读取源文件对应行区间，**逐块一遍到位（类/方法/行级注释同遍写全）**；相邻块共享 overlap 行保证连续性
- 写回时按原始行号区间映射，避免错位

**优先级队列维护**：骨架 JSON `files` 数组的索引即 ID。LLM 决策后可用 `--ids` 精确捞取，或将整个数组按重要性重排后 `--top N` 顺序捞取。

**密度验收循环（v4.1，每个文件的必经关卡）**：

1. 每写完一个文件立即跑：
   - 单文件：`python scripts/verify_annotations.py --density <文件>`（仅密度）或 `--original <原文件> --annotated <注释后文件>`（逻辑比对 + 密度）
   - git 仓库批量：`python scripts/verify_annotations.py --git-root <项目根>`（逻辑比对 + 密度一起出）
2. 三门槛（**单文件判定**，不做项目平均——项目平均会把个别注释真空文件稀释掉）：函数级注释 **100%**、关键逻辑行 **≥90%**、注释/代码比 **≥0.8**
3. FAIL → 脚本会列出未覆盖的函数与关键行行号 → 对照 `comment-style-guide.md` §3.1 补注 → 复检直到 PASS，**才允许进入下一个文件**
4. **豁免复核**：启发式统计宁严勿松，若某 FAIL 行实际属于豁免清单（getter/setter、日志行、纯转发、纯语法行等），LLM 复核后可豁免放行，但必须在进度报告中说明豁免理由
5. 全部完成后，最终报告附**密度汇总表**（每文件的 代码行/注释行/比值/函数覆盖/关键行覆盖）

## 超大项目策略（骨架 > 50 文件 或 源码 > 1MB）

- 分批全量：每轮处理 1-2 个文件，完成一轮向用户报告进度（如"已完成 2/42 个核心文件"）
- 分阶段：先核心模块（依赖边入度/出度 Top 20），后边缘模块；边缘模块可在用户确认后跳过
- 每轮开始前重读骨架 JSON 的 `modules` 概览（上下文可丢弃已处理文件的源码，保留骨架）
- 单文件 > 500 行：跑 `bigfile_split.py` 切块（默认 800 行/块、40 行重叠），逐块一遍到位（类/方法/行级同遍写全）

## 进度报告标准格式

每轮注释完成后向用户报告进度，用以下模板（可直接复制填空）。每 5 个文件或每个模块结束时报告一次；超大项目分阶段执行时，报告后等用户确认再进下一批。

```markdown
### 注释进度（第 N 轮）

- **已完成**：X / Y 个文件
- **当前模块**：<模块名>
- **本轮处理**：<file1>, <file2>, <file3>
- **下批预计**：<file4>, <file5>
- **风险点**：
  - `// 待确认` 标记 N 处（待核实清单见末尾汇总）
  - <其他风险：大文件切块 / 依赖边缺失 / existing_Explain_ratio 异常等>
- **自检结果**：`verify_annotations.py` PASS（逻辑零改动 + 密度三门槛达标）/ FAIL（已停止并提示回滚或补注）
- **密度汇总**（完成时）：文件级 代码行/注释行/比值/函数覆盖/关键行覆盖
```

**报告要点**：
- 进度数字必须准确（从骨架 JSON 的 `files` 数组与已处理清单对照）
- `// 待确认` 标记数必须如实汇总，不得隐瞒
- 自检结果必须跑 `verify_annotations.py` 后填入，不得跳过自检直接写 PASS

## 回滚指引（分场景）

注释自检 `verify_annotations.py` FAIL（检测到逻辑改动）时，**立即停止写入**，按以下场景提示用户回滚。**skill 绝不执行任何 git 写命令**，只提示命令由用户自己执行。

### 场景 A：git 仓库

提示用户执行（由用户自己跑）：
```bash
# 回滚单个文件
git checkout -- <file>
# 或
git restore <file>

# 回滚多个文件
git checkout -- <file1> <file2> <file3>
# 或
git restore <file1> <file2> <file3>
```

### 场景 B：非 git 仓库

提示用户从自己的备份恢复（Step 0 已提醒用户自行备份）：
- 拷贝副本：从副本覆盖回去
- IDE 本地历史：用 IDE 的 Local History 恢复（VS Code / IntelliJ / PyCharm 均支持）
- 未备份：诚实告知"未检测到可用备份，建议检查 IDE 本地历史"

### 场景 C：部分文件已写（混合状态）

列出已写文件清单供用户核对，区分 PASS / FAIL 状态：
```markdown
### 已写入文件清单（供回滚核对）

| # | 文件 | 自检状态 | 建议 |
|---|------|----------|------|
| 1 | <file1> | PASS（只加了注释） | 保留 |
| 2 | <file2> | FAIL（检测到逻辑改动） | 回滚（git checkout / 从备份恢复） |
| 3 | <file3> | 未写入 | 跳过 |
```

用户确认后，对 FAIL 文件按场景 A 或 B 回滚，PASS 文件可保留。回滚后重新只加注释（不碰逻辑行）。

## 失败排查

| 现象 | 排查 |
|---|---|
| extract_skeleton 输出 0 文件 | 项目无标准构建标志 / 源码扩展名不在支持列表 / 目录被 SKIP_DIRS 命中 |
| 依赖边为 0 | 项目类型名提取失败（少见语言），依赖图降级为模块级（模块职责仍可用） |
| fetch_sources 捞取为空 | 路径写错（用骨架 JSON 的 `path` 字段，不是绝对路径）；或所有文件都超过 `--max-bytes` 上限，需调大该值 |
| fetch_sources 提示"因 max-bytes 截断" | 正常行为，被列出的文件留到下一批；用更大的 `--max-bytes` 或更小的 `--files` 范围 |
| bigfile_split 切块数为 1 | 文件未超 `--max-lines` 阈值，无需切块；正常情况 |
| bigfile_split 输出 chunk_file 为 None | v4.0 正常行为：切块清单自动落盘到 `.work/<task-id>/chunks.json`，`chunk_file` 字段为 None（不再落盘到客户项目），用 Read 工具读 `.work/<task-id>/chunks.json` 拿行号区间，再按 offset/limit 读源文件 |
| 脚本报"缺少必填参数 --task-id" | 每次任务开始必须先生成 task-id（格式 `task-<YYYYMMDDTHHMM>-<4位随机>`），之后所有脚本调用都带同一个 `--task-id`；详见 orchestration-guide.md 阶段 1 第 0 步 |
| 脚本报"task-id 疑似跨项目复用" | 该 task 目录里的产物属于另一个项目（手滑复用了并行会话的 task-id）：换一个新 task-id 重新开始本任务，绝不沿用别人的 |
| 注释写入后 git diff 显示逻辑变更 | 立即停止，**提示用户**执行 `git checkout -- <file>` 或 `git restore <file>`（由用户自己执行，skill 不代为执行），重新只加注释 |
| `verify_annotations.py` FAIL | 自检检测到逻辑改动，立即停止写入；按上方"回滚指引"分场景提示用户回滚（skill 绝不执行 git 写命令）；回滚后重新只加注释 |
| `verify_annotations.py` 密度 FAIL（比值/函数/关键行不达标） | 不算完成：按脚本列出的未覆盖行号与函数，对照 `comment-style-guide.md` §3.1 补注后复检；豁免清单内的行由 LLM 复核放行并在进度报告说明理由 |
| `verify_checklist.py` C2 FAIL（全量覆盖缺失） | 有文件没列进清单：从 skeleton.json `files[]` 差集里逐个补条目到对应步，并同步该步标题数字、时间表该行、附录 B —— 四处一起改，改完重跑 |
| `verify_checklist.py` C4/C5/C6/C7/C8 FAIL（数字不自洽） | 数字分布在 4 个板块（步标题 / 时间表 / 附录 B / 头部总数），任何增删都要四处同步：以脚本打印的"实测值"为准改，不要凭记忆改 |
| `verify_checklist.py` W1（清单条目不在骨架基准中） | 多为骨架不支持的扩展名（如早期 `.lua`）或手动跳过的文件：确认该文件确实该精读就保留条目并在报告说明；若是脚本覆盖缺口，补齐骨架扩展名后重跑 |
| `verify_checklist.py` W2（路径不存在） | 路径拼错或文件已删除：用骨架的 `path` 字段校正（相对项目根、正斜杠），别用绝对路径 |
| `verify_checklist.py` W4（路径大小写不一致，FAIL） | 清单写 `unLock.lua`、磁盘是 `unlock.lua`：Windows/macOS 能打开但 Linux 部署会 ClassPathResource 找不到。照 W4 打印的「磁盘实际是 …」改正大小写，并同步附录 B 与说明文字 |
| `verify_checklist.py` 报"需提供 --skeleton 或 --project-root" | 覆盖判定必须有基准：给 `--skeleton .work/<task-id>/skeleton.json`（推荐，与清单同源）或 `--project-root <项目根>`（无骨架时扫源码） |
| `verify_checklist.py` C11 FAIL（条目越出声明范围） | 说好只写后端却混进了前端条目：删掉该条目并同步步标题数字/时间表/附录 B；或本次本来就该覆盖前端——那就去掉 `--exclude` 重跑骨架 |
| 后端清单被 C2 判"漏 N 个文件"（N 多为前端文件） | 骨架没带范围：用 `--exclude frontend,web` 重跑 `extract_skeleton.py`，再跑验收（scope 会自动继承）。不要靠删清单条目去"凑"基准 |
| 用户要求回滚 | **只提示命令，不执行**：git 仓库提示 `git checkout -- <files>` 或 `git restore <files>`（由用户执行）；非 git 仓库提示用户从自己的备份恢复。本 skill 绝不执行任何 git 写命令 |

## 完成后清理

所有注释 / ZHIDAO.md / STUDY_CHECKLIST.md / README.md / Description.md 生成完成后，**只删除本任务的 `.work/<task-id>/` 目录**（中间产物是一次性的，不保留）。**绝不删整个 `.work/`**——里面可能有其他并行会话正在使用的 task 目录：

```bash
python -c "import shutil, os
p = r'<skill目录>/.work/<task-id>'
try:
    shutil.rmtree(p)
    print('cleaned')
except Exception as e:
    print(f'清理被拦截: {e}。.work/<task-id>/ 在 skill 目录下不影响客户项目，被拦截可容忍（14 天后启动清扫自动回收）；如需立即清理请授权 Bash 命令后重试。')"
```

**⚠️ WorkBuddy 沙箱限制**：`shutil.rmtree` 在 sandbox 下可能被 safe-delete 拦截（报错 `windows-sandbox-recycle-bin-unavailable`），需授权 Bash 命令（escalation）后才能执行。这不影响客户项目安全（`.work/` 在 skill 目录下，不在客户项目内），也不影响并行会话（各任务产物在各自 `.work/<task-id>/` 内，写盘为原子替换）；清理被拦截时可容忍——`extract_skeleton.py` 每次启动会顺手删除 mtime 超过 14 天的 `task-*` 残留，垃圾不积累。如需立即清理：① 在 Bash 工具中授权命令后重试；② 或提示用户手动删除该 `.work/<task-id>/` 目录。

中间产物（skeleton.json / batch.txt / chunks.json）是一次性的，不保留。`.work/<task-id>/` 里没有任何需要持久化的内容——所有最终产物（ZHIDAO.md / STUDY_CHECKLIST.md / README.md / Description.md / 注释）都已写到客户项目根目录或源文件里。

## 并发行为（多会话并行跑本 skill）

- **隔离边界**：任务开始时生成的 `--task-id` 决定产物目录 `.work/<task-id>/`。并行会话（哪怕分析不同项目）只要各持自己的 task-id，产物物理隔离，互不覆盖。
- **原子写**：三个脚本写盘均为"同目录临时文件 + `os.replace` 原子替换"，并行读者不会读到半截文件；写失败时临时文件自动清理，不留 `.tmp` 残骸。
- **交叉污染保险丝**：skeleton.json 记录 `project_root`；`extract_skeleton.py` 写入前、`fetch_sources.py --from-skeleton` 读取时都会校验该字段与本次 `--root` 一致，不一致立即拒绝并提示"task-id 疑似跨项目复用"。
- **陈旧清扫**：`extract_skeleton.py` 启动时删除 `.work/` 下 mtime 超 14 天的 `task-*` 目录与旧版散文件（skeleton.json / batch.txt / chunks.json）。活跃任务不可能活 14 天，该规则不会误删并行会话正在写的目录。
- **唯一禁忌**：收尾清理只删自己的 `.work/<task-id>/`，**绝不删整个 `.work/`**——整删会把并行会话正在用的任务目录一并端掉。
