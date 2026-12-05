---
name: code-explain-expert
description: 通读大型项目源码，生成项目导航文档（ZHIDAO.md）、README、Description（中英双版），再逐文件批量添加"逐行密度"的意图级代码注释（逻辑单元全覆盖：每个分支/外部调用/关键赋值/字段必注；函数级注释 100%，单文件密度门槛机器验收），让新人阅读陌生/自有项目像看带批注和地图的书。Use when the user asks to add intent-level line-by-line comments across a whole project. 触发场景：①"帮我通读这个项目，给所有核心业务模块加上中文业务注释"；②"帮我把 XX 包/模块下所有类深度注释一遍"；③"追踪 XX 接口从 Controller 到数据库的完整调用链并加注释"；④"帮我给这个项目写个 README"；⑤"帮我写个项目简介 / Description"；⑥"帮我列个逐文件精读清单 / 全量阅读顺序 / 项目太大不知道从哪开始读 / 不想跳过任何文件"。适用于存在标准项目结构（pom.xml / build.gradle / package.json / go.mod / pyproject.toml 等）的多文件工程，兼容 Java/Python/JS/TS 等主流语言。不触发：单段代码讲解、代码重构、运行故障修复、无项目结构的单文件脚本。
---

# Code Explain Expert

## Goal
用「先宏观后微观」的方式让大模型完整理解项目后，产出①结构化导航文档 ZHIDAO.md（项目地图）、②可选的 README.md（项目门面）与 Description.md（中英双版项目名片）、③逐文件"逐行密度"意图级注释（代码批注：逻辑单元全覆盖——每个分支/外部调用/关键赋值/字段必注），把陌生项目变成可通读的"带批注实体书"。核心承诺：**只加注释，绝不改逻辑；注释密度有机器验收门槛（函数 100% / 关键逻辑行 ≥90% / 注释-代码比 ≥0.8，单文件判定），不达标不算完成；写入前必先告知用户待改清单并等确认**。

## Workflow
五阶段流水线，**Step 0 是写入前确认护栏，每次必做，先于一切写入**：

### Step 0：写入前确认护栏（告知 + 跳过清单）
- **写入前必须告知用户并等确认**（不替用户做备份决策）：
  - 列出本次将修改的文件清单（含行数估计与意图注释条数预估）。
  - 提醒用户："成熟程序员动项目前请按你自己的方式做好备份/版本控制（git commit、拷贝副本、IDE 本地历史等均可），本 skill 不替你备份、也不动你的 git 状态。"
  - 用户确认后再写。
- **跳过清单**（一律不读不注）：测试（test/tests/spec/__tests__/e2e）、配置、文档、静态资源、构建产物（target/dist/node_modules/.git/__pycache__）。

### Step 1：勘察（Scout）
- **生成任务隔离 ID（每次任务必做，并行会话防覆盖的关键）**：格式 `task-<YYYYMMDDTHHMM>-<4位随机>`，例如 `task-20261107T0545-a3f2`（随机部分从 `a-z0-9` 取 4 位）。生成后告知用户一句："本次任务的中间产物在 skill 目录 `.work/<task-id>/` 下"。**后续所有脚本调用都必须带同一个 `--task-id`**——多个并行会话共享同一 skill 目录，task-id 是产物隔离边界，缺了会互相覆盖或被脚本拒绝。
- 跑 `scripts/extract_skeleton.py --root <项目根> --task-id <task-id>`，提取全仓库骨架 JSON。**自动落盘到 skill 目录下 `.work/<task-id>/skeleton.json`**（不污染客户项目），LLM 用 Read 工具读取。
- **绝不跳过此步直接读单个源码文件**——骨架 JSON 是后续决策的全局上下文。

### Step 2：宏观导航（全量模式必需）
- 基于 skeleton.json（Step 1 读进上下文的），按 `navigation-guide.md`（10 章黄金模板）生成 `ZHIDAO.md`，输出到**目标项目根目录**（这是用户要的产物，不是中间文件）。
- 先输出给用户确认，再进入注释环节。

### Step 2b：README 生成（可选，用户要求时做）
- 基于 skeleton.json + ZHIDAO.md（若已生成），按 `readme-guide.md`（黄金门面模板：居中头部+徽章、mermaid 架构图、emoji 章节头、编号快速开始、折叠收纳长内容，篇幅不设硬限制）生成或更新 `README.md`，输出到**目标项目根目录**；风格把握不准时对照 `samples/README/README1.md`（产品型）与 `samples/README/README2.md`（学习型）。
- **已有 README 时绝不覆盖**（除非用户明确要求重写）；"更新/补全"模式保留原文，只补缺失章节，新增内容用 `<!-- CC: 新增 -->` 标记。
- 用户没提 README 就不动——README 是用户的地盘，不请自来就是越权。

### Step 2c：Description 生成（可选，用户要求时做）
- 基于 skeleton.json + ZHIDAO.md（若已生成），按 `description-guide.md` 生成 `Description.md`（中英双版：中文版 ≤ 350 字符——GitHub About 硬约束，不设下限；英文版不设字数限制），输出到**目标项目根目录**。
- **含金量段必填**：生成前先列 **5-8 个候选机制**（逐一注明每个机制解决了什么问题），再挑最值得写的写入——跳过"先列后挑"直接写，是标签堆砌与编造机制的源头。机制必须可追溯到 ZHIDAO.md 或源码（不编造），每个机制附带它解决的问题或增效，不可只写"是 X 系统，能做 Y"。
- **已有 Description.md 时绝不覆盖**（除非用户明确要求重写）。
- 用户没提 Description 就不动。

### Step 2d：逐文件精读清单 STUDY_CHECKLIST.md（可选，学习者模式）

**触发场景**：用户要"逐文件精读"/"全量阅读清单"/"不想跳过任何文件"/被项目规模吓退需破除"庞大幻觉"时。**与 ZHIDAO 第 5 章互补**——ZHIDAO 是"导读捷径"（只标必读、跳过薄文件，给 AI 加注释的导航）；STUDY_CHECKLIST 是"全集"（全量文件全覆盖、每文件能打勾，给学习者的规模降伏工具）。**核心价值**：把"770 文件的黑盒"变成"770 文件中必读只 85 个、其余读类注释一句话即可"的路线图，让学习者不被目录数量吓退。

**输入**：skeleton.json 的 `files[]`（全量文件路径）+ `dependency_links`（依赖关系，用于拓扑排序）+ `quick_start_files`（入口→中间→核心顺序）+ ZHIDAO.md（若已生成，复用其 10 步路线骨架与模块职责表）。

**输出**：`STUDY_CHECKLIST.md` 到**目标项目根目录**。已有则绝不覆盖（除非用户明确要求重写）。

**4 层分级判据**（每文件前标注，基于 skeleton.json 的文件类型/出度/入度 + 命名推断 + ZHIDAO 已标的必读清单）：

| 标记 | 层级 | 判据 | 读法 | 单文件耗时 |
|---|---|---|---|---|
| ⭐⭐ | 必读·核心 | 出度/入度高 + 含核心业务逻辑/设计模式（编排中心 ServiceImpl、状态机、MQ 监听器、定时任务、分布式锁） | 逐行精读 | 30–60 分钟 |
| ⭐ | 必读 | 入口/契约文件（Controller、FeignClient、启动类、核心 Component、Config 关键项） | 逐行精读 | 15–30 分钟 |
| · | 选读 | 含业务逻辑但非核心（Service 实现、Aspect、Filter、Task、辅助 Component） | 读类头注释+关键方法 | 5–15 分钟 |
| ○ | 薄文件 | 方法名自解释（PO/DTO/VO/Enum/Query/Mapper 接口/注解/常量/Mapper XML） | 读类注释一句话 | 1–3 分钟 |
| T | 测试 | test/tests/spec 目录下 | 验证理解用，可后读 | 3–10 分钟 |

**阅读顺序算法**（被依赖者先读，拓扑排序）：
1. **按模块分组**（skeleton.json 的模块/包结构），模块顺序按 ZHIDAO 10 步路线（公共底座 → 核心编排 → 下游被调 → 鉴权 → AI → 剩余）
2. **模块内按 4 层排序**：⭐⭐ → ⭐ → · → ○ → T
3. **跨模块的编排中心**（出度最高）单独标注，挂多步子节（如 order 跨状态机/主链路/死信队列/定时任务 4 步，在模块节内用子标题标注对应 ZHIDAO 第几步）
4. **双模块服务**（api+app）路径前缀标注：`api/`（对外契约）或 `app/`（业务实现）

**每行格式**：`- [ ] <标记> <相对路径> — <一句功能说明>`
- 功能说明基于命名 + 包路径 + skeleton.json 依赖关系推断，以源码类头注释为最终准
- 薄文件说明从简（"PO: X 实体"/"DTO: X"/"Mapper: X"），不必每个都写长句
- 必读⭐ 说明可稍详（标注核心机制，如"Seata @GlobalTransactional 下单 + 三层补偿兜底"）

**清单结构**（自顶向下）：
1. **使用说明**：4 层分级表 + 勾选规则 + 路径约定 + 说明来源声明
2. **时间估算总表**：每模块的文件数 + 必读数 + 估算耗时 + 总计
3. **10 步路线骨架索引**：每步目标 + 对应章节锚点
4. **第 0 步：全局认知**（纯文档，4 个 md，零代码门槛）—— 先读文档建立全局心智
5. **第 1 步起：各模块逐文件清单**（每模块 4 层 + 自检题）
6. **附录**：配置文件（pom/Mapper XML）+ 部署 + SQL 建库脚本
7. **三条精读路径**（清单末尾给出，按目标选）：
   - 速览路径：第 0 → 核心 3-4 步的必读⭐，3-4 天，面试前快速掌握核心机制
   - 主线路径：核心步骤全跑，7-8 天，彻底理解主链路
   - 全量路径：全部步骤 + 配置 + SQL，约 14 天，彻底吃透

**每步自检题**：每步末尾给 2-4 个自检题（来自该步核心机制的关键问句），答不出 → 重读对应⭐ 文件。

**大项目分批策略**（skeleton.json `total_files > 200`）：**先做一个模块完整清单作为格式样板让用户验收**（推荐选必读最多的模块，如公共底座 common），用户满意后再铺全量——避免一次写数百行格式不对要重做。这与"先看成品再纠偏、局部样例验收后再全量推进"的工作流一致。

**与 ZHIDAO 第 5 章的分工**：ZHIDAO 第 5 章给"10 步路线 + 必读 52 个"（速览用，给 AI 注释时定位优先级）；STUDY_CHECKLIST 给"全量 4 层 + 每文件打勾"（精读用，给学习者逐个推进）。两者可共存——ZHIDAO 是地图，STUDY_CHECKLIST 是逐页书签。

### Step 3：精准注释（核心循环，v4.1 逐行密度）
- 用 skeleton.json（`.work/<task-id>/skeleton.json`）作全局上下文决策优先级 → `scripts/fetch_sources.py --root <项目根> --task-id <task-id> --files <逗号分隔路径>` 按优先级分批捞取完整源码。**自动落盘到 `.work/<task-id>/batch.txt`**，LLM 用 Read 工具读取 → 逐文件生成注释并写回。
- **逐行密度，一遍到位**：类/方法/行级注释同一遍写全——逻辑单元全覆盖（每个分支/外部调用/关键赋值/字段必注，豁免清单见 `comment-style-guide.md` §3.1），**不存在"第二遍补行内"**。
- **每轮 1-2 个文件**（大文件 > 500 行单文件单轮）：逐行密度下单文件注释量约为代码量的 0.8-1 倍，批处理预算相应收窄。
- **单文件写完立即验收**：`scripts/verify_annotations.py`（逻辑零改动 + 密度三门槛），FAIL 按脚本列出的未覆盖行号补注复检，**PASS 才进入下一个文件**。
- 也可用 `--from-skeleton`（不传路径默认读本任务 `.work/<task-id>/skeleton.json`）+ `--ids` 或 `--top` 按骨架索引捞取。
- **超大文件**（> 500 行）：先跑 `scripts/bigfile_split.py --file <file> --task-id <task-id> --max-lines 800 --overlap 40` 切块。**自动落盘到 `.work/<task-id>/chunks.json`**（仅含行号区间），LLM 用 Read 工具读取，再按 offset/limit 逐块读源文件、**逐块一遍到位注释**。

### 完成后清理
- 所有注释完成后，**只删除本任务的 `.work/<task-id>/` 目录**（中间产物是一次性的，不保留）。**绝不删整个 `.work/`**——里面可能有其他并行会话正在使用的 task 目录。三个脚本均为原子写（临时文件 + rename），产物只落在各自 task 目录内，残留不影响客户项目安全。
- 清理命令（用 Python；WorkBuddy sandbox 下 `shutil.rmtree` 可能被 safe-delete 拦截，需授权 Bash 命令后执行；被拦截就容忍——14 天后启动清扫会自动回收，见 limitations.md §7）：

  ```bash
  python -c "import shutil, os
  p = r'<skill目录>/.work/<task-id>'
  try:
      shutil.rmtree(p)
      print('cleaned')
  except Exception as e:
      print(f'清理被拦截: {e}。.work/<task-id>/ 在 skill 目录下不影响客户项目，被拦截可容忍（14 天后启动清扫自动回收）；如需立即清理请授权 Bash 命令后重试。')"
  ```

## Decision Tree
- **模式选择**（先分类再行动）：
  - 全量填充（场景 A）→ Step 0→1→2→（2b 可选）→3 全跑，按模块分批（每轮 1-2 文件）
  - 定向攻坚（场景 B）→ `extract_skeleton.py --root <项目根> --task-id <task-id> --path <目标目录>`，跳过全仓导航，直接 Step 3
  - 链路追踪（场景 C）→ 先 `extract_skeleton.py`，从 skeleton.json 的 `dependency_links` 沿调用链追踪，仅注释链路节点文件
  - README 生成（场景 D）→ 先 `extract_skeleton.py`，基于 skeleton.json 按 `readme-guide.md` 生成/更新 README.md（黄金门面模板：徽章+mermaid+emoji 章节+折叠，篇幅不设硬限制；已有 README 绝不覆盖，除非用户要求重写）
  - Description 生成（场景 E）→ 先 `extract_skeleton.py`，基于 skeleton.json + ZHIDAO.md（若已生成）按 `description-guide.md` 生成 Description.md（中文版 ≤ 350 字符不设下限、英文版不设限 + **含金量段必填**：先列 5-8 个候选机制再挑选，每个机制附带解决的问题或增效，已有绝不覆盖）
  - 逐文件精读清单生成（场景 F）→ 先 `extract_skeleton.py`，基于 skeleton.json 的 `files[]`/`dependency_links`/`quick_start_files` + ZHIDAO.md（若已生成）按 **Step 2d** 方法生成 `STUDY_CHECKLIST.md`（全量文件 4 层分级 ⭐⭐/⭐/·/○/T + 每文件 checkbox + 一句功能说明 + 拓扑排序阅读顺序 + 三条精读路径 + 每步自检题，给学习者破除"庞大幻觉"的规模降伏工具；大项目 >200 文件先做单模块样板验收再铺全量）
- **优先级决策**（用 skeleton.json 字段）：
  - 出度高的文件（Controller/入口）→ 先注释，读者先看到入口
  - 入度高的文件（Service/Domain）→ 核心业务，优先
  - `existing_Explain_ratio < 0.1` 的文件 → 注释真空区，优先
  - 跳过：配置文件、文档、静态资源、测试（脚本已过滤）
- **语言分支**：Java / Python / JS / TS / Go → 读 `language-adaptation.md` 对应章节
- **导航文档**：生成 ZHIDAO.md 前读 `navigation-guide.md`（唯一权威：10 章黄金模板 + 风格特征 + 快速上手 3 文件 + 验收清单）；第 5 章"阅读顺序建议"与第 9 章学习路线起点**直接引用 skeleton.json 的 `quick_start_files` 字段**（入口→中间→核心，数据驱动，不凭感觉）
- **README**：生成 README.md 前读 `readme-guide.md`（黄金门面模板 + 两类场景 + 三产物定位区别 + 已有 README 绝不覆盖策略），风格对照 `samples/README/`
- **Description**：生成 Description.md 前读 `description-guide.md`（中文版 ≤ 350 字符不设下限、英文版不设限 + **含金量段必填**：先列 5-8 个候选机制再挑选，每个机制附带解决的问题或增效 + 3-4 句灵活结构 + 描述正文纯文本无 markdown），风格按项目类型对照四套样例 `samples/Description/`：`Description1.md`（12306：高并发业务型，含金量在机制清单密度）、`Description2.md`（格物：Agent 编排型，含金量在编排与稳定性）、`Description3.md`（Code Explain Expert：工程约束型，含金量在工程承诺）、`Description4.md`（Code-Probe：小而美工具型，含金量在机制自带效果尾巴）
- **注释风格**：生成注释前读 `comment-style-guide.md`（唯一权威：v4.1 逐行密度 + 逻辑单元全覆盖判据 + 豁免清单 + 正反例速查 + 防编造规则）；密度标杆对照 `samples/Mall-Order/service/impl/OrderServiceImpl.java`（Java 业务型，三门槛全过的示范），风格对照 `samples/Gewu-Deep-Research/`（Agent 编排型）、`samples/Code-Probe/`（Python 业务型）与 `samples/Mall-Order/` 其余文件（接口与实现注释分工），导航文档对照 `samples/ZHIDAO.md`
- **超大项目**（skeleton.json `total_files > 50` 或源码总量 > 1MB）→ 读 `orchestration-guide.md` 的批处理策略，分阶段执行，每轮只处理 1-2 个文件
- **大文件**（单文件 > 500 行）→ 跑 `scripts/bigfile_split.py --task-id <task-id>` 切块，逐块一遍到位注释（类/方法/行级同遍写全）
- **流水线失败** → 查 `orchestration-guide.md` 末尾"失败排查表"
- **注释自检**（每个文件写完立即跑，Step 3 必经关卡）：`scripts/verify_annotations.py --git-root <项目根>`（git 仓库）或 `--original <原文件> --annotated <注释后文件>`（非 git 仓库）或 `--density <文件>`（仅密度）——验证①只加注释未改逻辑，②密度三门槛（函数级 100%、关键逻辑行 ≥90%、注释/代码比 ≥0.8，单文件判定）。逻辑改动 FAIL 立即停止并提示用户回滚（只提示 `git checkout -- <files>` / `git restore <files>`，skill 绝不执行 git 写命令）；密度 FAIL 按未覆盖行号补注复检，PASS 才进入下一个文件

## Constraints
红线规则（不可违反）：

**v4.0 客户项目保护红线（最高优先级，违反即事故）**：
- **绝不执行任何 git 写操作**：`git commit` / `git push` / `git stash` / `git branch` / `git checkout` / `git tag` / `git reset` / `git add` / `git merge` / `git rebase` 等一切会修改 git 状态或历史的命令，一律禁止。只允许 git 只读操作（`git status` / `git diff` / `git log` / `git show` / `git reflog` / `git branch -a` / `git cat-file`），仅用于变更检测与自查。
- **绝不在客户项目目录内造任何缓存/备份/中间文件**：禁止造 `.bak` / `.bak-<timestamp>` / `.cc_hash.json` / `.cc_split/` 等任何文件。所有中间产物（skeleton.json / batch.txt / chunks.json）**自动落盘到 skill 目录下 `.work/<task-id>/` 子目录**（任务级隔离，并行会话互不覆盖），不写到客户项目；完成后只清理自己的 `.work/<task-id>/`。
- **绝不把客户项目代码上传到任何远端**：禁止 push 到 GitHub / GitLab / Gitee / 内部 Git 服务器，禁止上传到网盘 / 对象存储 / paste 服务。客户项目代码只在本机处理。
- **备份与版本控制完全由用户自己负责**：成熟程序员动项目前自有备份方式（git commit、拷贝副本、IDE 本地历史、外部快照等），skill 不替用户做这个决策、不替用户执行备份。Step 0 只**告知**用户即将修改的文件清单并提醒"请自行备份"，不执行任何备份动作。

**注释质量红线**：
- **批量写回前向用户确认**：告知将修改的文件清单与风险；用户未确认不得批量写。本 skill 默认直接写入源文件，因此确认环节不可省。
- **只加注释，永不修改业务逻辑代码**；发现疑似 bug 只写注释标注（如 `// [注意] 潜在NPE：...`），禁止顺手修复。
- **不覆盖已有有效注释**：原文件已存在的注释（含 TODO、说明性注释、英文 docstring）一律保留；`extract_skeleton.py` 输出的 `existing_Explain_ratio` 用于判断是否需要补充。已有注释质量差时保留原文，下方追加意图级注释并用 `[补充]` 前缀标注。
- **不编造**：遇到读不懂的代码，注释写 `// 待确认：此处逻辑疑似 X，但未找到对应业务文档，需与负责人核实`，而非臆测业务意图。
- **业务意图优先 + 逻辑单元全覆盖（v4.1 逐行密度）**：每个 if/循环分支、每次外部调用（RPC/HTTP/DB/MQ）、每个有业务含义的赋值、每个字段必须有注释；行级注释解释"为什么存在、扮演什么角色、隐藏约束或后果"，允许"复述+意图"混合，**禁止纯复述**（如 `// 调用 pay`）。豁免清单（不注不算偷工）：getter/setter 与 Lombok 生成物、纯转发赋值/return、日志行、纯语法行（import/单独右括号/链式中间行）；DTO 字段用一行短注。
- **先宏观后微观**：必须先生成/确认 ZHIDAO.md，再开始逐文件注释；未生成导航文档不得直接进入注释环节（定向攻坚模式除外，但需先说明目标模块在项目中的位置）。
- **跳过非源码文件**：配置文件、文档、静态资源、测试代码、构建产物一律不加注释（识别逻辑内置在 `extract_skeleton.py`）。
- **上下文预算**：每轮注释最多 1-2 个文件（大文件单文件单轮），防止信息过载导致注释质量与密度双降；超大项目分阶段执行并报告进度。
- **密度不达标不算完成**：`verify_annotations.py` 密度三门槛（函数级 100%、关键逻辑行 ≥90%、注释/代码比 ≥0.8）单文件判定，FAIL 必须补注复检；豁免清单内的误报由 LLM 复核放行并说明理由。
- **回滚由用户主导**：若用户要求回滚，**只提示**命令（git 仓库：`git checkout -- <files>` 或 `git restore <files>`，由用户自己执行），本 skill **绝不执行**任何 git 回滚命令；非 git 仓库提示用户从自己的备份恢复。

## Validation
- **Step 0 后**：已向用户告知待写入文件清单与"请自行备份"提醒，用户已确认（**不验证任何备份产物**——备份是用户的事，skill 不创建也不依赖）
- **Step 1 后**：`extract_skeleton.py` 退出码 0，skeleton.json 可解析，`total_files > 0`，`files[]` 不含测试/构建产物路径
- **Step 2 后**：ZHIDAO.md 含核心章节（第 1/3/4/5/9 章不可省），且按 `navigation-guide.md` 的 10 章黄金模板与风格特征生成；第 5 章"阅读顺序建议"引用了 skeleton.json 的 `quick_start_files` 字段（入口→中间→核心顺序，对照 `navigation-guide.md` §1.3）
- **Step 2b 后**（若执行）：README.md 居中头部齐备（emoji 项目名 + 一句话定位 + 徽章行），至少 1 张可渲染的 mermaid 架构图，快速开始命令可复制即用，长内容已用 `<details>` 折叠，项目结构章节指向 ZHIDAO.md，已有 README 未被覆盖（对照 `readme-guide.md` §8 验收清单）
- **Step 2c 后**（若执行）：Description.md 含中英双版，中文版 ≤ 350 字符（不设下限）、英文版不设限但保持名片定位，**含金量段存在**（具体技术机制非标签，每个机制附带它解决的问题或增效），机制经过"先列 5-8 个候选再挑选"的提取流程，4 个维度齐备（是什么 / 含金量 / 技术栈+工程构成 / 目标场景，可融合到 3-4 句），描述正文纯文本无 markdown 语法（对照 `description-guide.md` §9 验收清单）
- **Step 2d 后**（若执行）：STUDY_CHECKLIST.md ①全量文件覆盖——文件总数与 skeleton.json `files[]` 一致，**无遗漏**（这是本产物的核心承诺，区别于 ZHIDAO 第 5 章的"跳过"策略）；②4 层分级标注齐全（⭐⭐/⭐/·/○/T，判据见 Step 2d 表）；③阅读顺序按拓扑排序（被依赖者先读，模块顺序按 ZHIDAO 10 步路线）；④每文件一行 `- [ ] <标记> <路径> — <一句功能说明>`；⑤含时间估算总表 + 10 步路线骨架索引 + 三条精读路径（速览/主线/全量）+ 每步自检题；⑥已有 STUDY_CHECKLIST.md 未被覆盖（除非用户要求重写）；⑦大项目（>200 文件）走了"先单模块样板验收再铺全量"流程
- **Step 3 后**：逐文件密度自检通过 + 抽查 2-3 个已注释文件，确认
  ①注释为逐行密度（逻辑单元全覆盖，对照 `comment-style-guide.md` §5.4 示范段与密度标杆），无纯复述
  ②原逻辑代码零改动（**跑 `scripts/verify_annotations.py --git-root <项目根>` 自动检测**：PASS = 只加注释；FAIL = 有逻辑改动，立即停止并提示用户回滚。非 git 仓库用 `--original <原文件> --annotated <注释后文件>` 单文件比对；该脚本只调 git 只读命令，不修改 git 状态）
  ③**密度三门槛全过（单文件判定）**：函数级注释 100%、关键逻辑行覆盖率 ≥90%、注释/代码比 ≥0.8；豁免清单内的未覆盖行已由 LLM 复核放行并在进度报告说明理由
  ④已有注释（含英文 docstring）未被覆盖
  ⑤无 `// 待确认` 之外的臆测性业务描述（防编造自检）
  ⑥注释里的实现机制描述能追溯到 skeleton.json 的行号/类名/方法（证据可追溯，对照 `comment-style-guide.md` §3.5；行级短注豁免行号标注）
- **完成标准**：所有目标文件注释完成且**逐文件密度自检 PASS**（最终报告附密度汇总表），ZHIDAO.md（与 README.md / Description.md，如用户需要）已生成，本任务的 `.work/<task-id>/` 目录已清理，向用户报告修改文件清单与遗留风险（含 `// 待确认` 标记的待核实点）

## Resources
- **scripts/**：`extract_skeleton.py`（Step 1）/ `fetch_sources.py`（Step 3）/ `bigfile_split.py`（大文件）/ `verify_annotations.py`（Step 3 自检：验证只加注释未改逻辑 + 密度三门槛验收，支持 `--git-root` 批量、`--original/--annotated` 单文件与 `--density` 仅密度三种模式）。前三个脚本均要求 `--task-id`（必填），默认自动落盘到 skill `.work/<task-id>/` 目录（任务级隔离 + 原子写，并行会话互不覆盖），不污染客户项目；`verify_annotations.py` 不落盘，只读比对；完成后只清理本任务的 `.work/<task-id>/`。
- **references/**：`navigation-guide.md`（Step 2 必读）、`readme-guide.md`（Step 2b 必读）、`description-guide.md`（Step 2c 必读）、`comment-style-guide.md`（Step 3 必读）、`language-adaptation.md`（语言分支）、`orchestration-guide.md`（流水线细节 + 密度验收循环 + 失败排查）、`limitations.md`（已知限制，含密度启发式统计的口径）
- **samples/**：用户认可的黄金样例——**逐行密度标杆**：`references/samples/Mall-Order/service/impl/OrderServiceImpl.java`（v4.1 逻辑单元全覆盖示范，密度把握不准时对齐它）；**风格参考（非密度标杆）**：`references/samples/Gewu-Deep-Research/`（Agent 编排型）、`references/samples/Code-Probe/`（Python 业务型）、`references/samples/Mall-Order/` 其余文件（Java 分层与接口/实现注释分工）；README 两套：`references/samples/README/README1.md`（产品型）与 `README2.md`（学习型）；Description 四套（按项目类型对号入座）：`references/samples/Description/Description1.md`（12306：高并发业务型）、`Description2.md`（格物：Agent 编排型）、`Description3.md`（Code Explain Expert：工程约束型）与 `Description4.md`（Code-Probe：小而美工具型）；导航：`references/samples/ZHIDAO.md`
