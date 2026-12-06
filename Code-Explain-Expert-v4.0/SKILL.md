---
name: code-explain-expert
description: 通读大型项目源码，生成项目导航文档（ZHIDAO.md）、逐文件精读清单（STUDY_CHECKLIST.md）、README、Description（中英双版），再逐文件批量添加"逐行密度"的意图级代码注释（逻辑单元全覆盖：每个分支/外部调用/关键赋值/字段必注；函数级注释 100%，单文件密度门槛机器验收），让新人阅读陌生/自有项目像看带批注和地图的书。Use when the user asks to add intent-level line-by-line comments across a whole project. 触发场景：①"帮我通读这个项目，给所有核心业务模块加上中文业务注释"；②"帮我把 XX 包/模块下所有类深度注释一遍"；③"追踪 XX 接口从 Controller 到数据库的完整调用链并加注释"；④"帮我给这个项目写个 README"；⑤"帮我写个项目简介 / Description"；⑥"帮我列个逐文件精读清单 / 全量阅读顺序 / 不想跳过任何文件 / 项目太大不知道从哪开始读 / 想要一份能打勾的阅读进度表 / 清单就够了不用写导航文档（可用清单代替 ZHIDAO 独立交付）/ 清单只要后端不写前端（范围过滤）"。适用于存在标准项目结构（pom.xml / build.gradle / package.json / go.mod / pyproject.toml 等）的多文件工程，兼容 Java/Python/JS/TS/Go/Lua 等主流语言。不触发：单段代码讲解、代码重构、运行故障修复、无项目结构的单文件脚本。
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

**触发场景**：用户要"逐文件精读"/"全量阅读清单"/"不想跳过任何文件"/"全量阅读顺序"/被项目规模吓退需破除"庞大幻觉"时。

**两种模式（先选模式，再动笔）**：
- **并存模式**（默认）：ZHIDAO.md 讲机制做地图，STUDY_CHECKLIST 管进度做书签，清单第 0 步引用 ZHIDAO 章节。
- **独立模式（checklist-only）**：用户明说"只要清单"/"清单代替导航文档"/"不用写 ZHIDAO"时走这条——**不生成 ZHIDAO.md**，改由清单第 0 步的**自足版全局认知**承担导航职责（项目一句话 + 核心概念表 + 主链路编号链 + 项目字典表，四节缺一不可）。既然没有 ZHIDAO 兜底，清单必须自己撑得住"零代码门槛起步"，否则就是缺斤少两。

**范围（前后端分离项目必读）**：用户说"我只需要后端 / 别写前端 / 后端就行"时，清单**只覆盖后端**。范围必须做进脚本而不是只写在文档里——否则骨架按全仓收文件、清单只写后端，C2 会把一份完全正确的后端清单判成"漏 N 个文件"：

```bash
# ① 勘察时限定范围（scope 记入 skeleton.json，验收侧自动继承）
python scripts/extract_skeleton.py --root <项目根> --task-id <task-id> --exclude frontend,web,admin-ui
#   --include/--exclude 匹配路径的目录段或文件名（段内支持 * 通配），--exclude 优先
# ② 清单按骨架 files[] 写（天然只有后端），并在头部 blockquote 追加一行范围声明
# ③ 验收自动继承骨架 scope；也可显式复述 --exclude frontend,web
```

**头部必须声明范围**：`> **覆盖范围**：仅后端（backend/）；前端（frontend/、admin-ui/）不在本清单范围内。`——读者打开清单第一件事是确认"我要读的东西在不在里面"，不声明会被误读成"这项目只有这些文件"。C11 检查守住这条承诺：声明了范围却混入范围外文件 → FAIL。边界诚实说明：`.vue` 这类模板本就不在源码扩展名表内（不收也不算漏），但同目录的 `.ts/.js` 会被算进范围，需 `--exclude` 明确排除（详见 guide §1.5）。

**输入**：skeleton.json 的 `files[]`（全量文件路径）+ `dependency_links`（拓扑排序）+ `quick_start_files`（入口→中间→核心）+ ZHIDAO.md（仅并存模式，复用其路线骨架与模块职责表）。

**输出**：`STUDY_CHECKLIST.md` 到**目标项目根目录**。已有则绝不覆盖（除非用户明确要求重写）。

**唯一权威规范**：先读 `references/study-checklist-guide.md`（15 节：价值主张 / 两种模式 / **范围过滤** / 七板块骨架 / 四层判据 / 排序算法 / 自检题设计 / 数字口径 / 机器验收 / 大项目分批 / 反例清单），笔法把握不准时对照 `samples/STUDY_CHECKLIST.md`（75 文件 Java 项目黄金样例，`verify_checklist.py` 实测 11/11 PASS）。

**七板块结构（顺序不可乱）**：头部三行声明（覆盖范围/分工定位/说明来源）→ 一、使用说明（4 层分级表 + 勾选规则 + 时间估算总表 + 路线骨架索引）→ 第 0 步全局认知 → 第 1…N 步模块清单（每步：一句导语 + 逐文件条目 + 自检题）→ 附录 A 配置与数据文件 → 附录 B 全量核对表（`<details>` 折叠，编号 1..N）→ 附录 C 三条精读路径。

**4 层分级判据**（每文件前标注；判据落地口径见 guide §4.1）：

| 标记 | 层级 | 判据 | 读法 | 单文件耗时 |
|---|---|---|---|---|
| ⭐⭐ | 必读·核心 | 含核心业务逻辑/并发机制/编排中心（秒杀编排、缓存模板、MQ 消费、状态机、分布式锁、Lua 原子脚本） | 逐行精读 | 30–60 分钟 |
| ⭐ | 必读 | 入口/契约/机制文件（Controller、拦截器、启动类、配置中心、Lua、全局异常） | 逐行精读 | 15–30 分钟 |
| · | 选读 | 含业务逻辑但非核心（辅助 Service、工具类、上传、加解密） | 读类头注释+关键方法 | 5–15 分钟 |
| ○ | 薄文件 | 方法名自解释（PO/DTO/VO/Enum/Mapper 接口/空壳实现/常量类/XML） | 读类注释一句话 | 1–3 分钟 |
| T | 测试 | test/tests/spec 目录下（需 `--include-tests` 重跑骨架） | 验证理解用，可后读 | 3–10 分钟 |

**每行格式**：`- [ ] <标记> [完整相对路径](完整相对路径) — <一句功能说明>`
- 分隔符必须是 `—`（em dash + 前后空格）；源文件条目**必须写成可点击链接**，不许用类名简称。
- 说明密度按层递减（guide §6.2）：⭐⭐ 给**机制链**（`A → B → C`）且至少带一处坑/取舍；⭐ 给入口清单；· 给关键方法名；○ 给 `PO: 表名（字段）` 级短标签。
- **⭐⭐/⭐ 的说明不能只写"是什么"**：机制链、坑与隐患、跨文件契约三类信号至少占一类——这是清单区别于目录树的地方。

**阅读顺序算法**（被依赖者先读）：模块序按路线骨架（全局认知 → 公共底座 → 核心编排 → 下游被调 → 鉴权横切 → 边缘支撑）→ 模块内按 ⭐⭐→⭐→·→○→T → 编排中心只在首次出现的步列一次（重复列会让附录 B 与勾选计数对不上）→ Controller 紧跟其 ServiceImpl 相邻排。步数控制在 7–10 步。

**每步自检题**（2–5 题，第 0 步也要有）：四类题型至少覆盖前两类——①为什么这么设计（反事实）②边界/异常/并发 ③跨文件关联 ④具体常量/行号。**禁止送分题**（"这步讲了什么"、"XxxService 的作用是什么"）。勾选规则里写明"⭐⭐ 文件答不出当步自检题 → 回炉重读"，让自检题成为验收关口。

**数字自洽（机器验收强制）**：口径为"只数源码扩展名条目"（`.xml/.yaml/.sql/.md` 不计入文件数与分层）。步标题 `（N 文件）`、时间估算总表逐行与合计、附录 B 行数、头部总数**四处必须相等**，且都等于清单实际条目数。写完立即跑验收（**FAIL 必须清零才交付**）：

```bash
python scripts/verify_checklist.py --checklist <项目根>/STUDY_CHECKLIST.md \
    --skeleton .work/<task-id>/skeleton.json --project-root <项目根>
```

11 项检查：C1 行格式 / C2 全量覆盖（核心承诺）/ C3 重复条目 / C4 步标题文件数 / C5 时间表逐行对账 / C6 合计与总数 / C7 耗时合计 / C8 附录 B 编号与一一对应 / C9 每步自检题 / C10 附录 C 三条路径 / C11 条目不得越出声明范围；W1 覆盖外条目 / W2 死链 / W3 结构异常 / **W4 路径大小写与磁盘不一致（FAIL 级）**。WARN 需在交付报告中逐条说明理由。

**能传 `--project-root` 就一定要传**：不传只能靠骨架做覆盖判定，拿不到 W2 / W4。而 W4 抓的正是 `unLock.lua` / `unlock.lua` 这类「Windows 能跑、Linux 部署 ClassPathResource 找不到」的路径错误。C2 若发现缺文件与多条目成对（仅大小写不同），会直接提示疑似清单路径写错——那就去改路径，别去补文件。

**大项目分批**（`total_files > 200`）：先做一个模块的**完整清单**作格式样板让用户验收（选必读最多的模块，最能暴露分级是否合理），认可后再铺全量——一次写 300 行发现格式不对要重做，代价远高于一次样板确认。

**与 ZHIDAO 第 5 章的分工**：ZHIDAO 第 5 章给"10 步路线 + 必读 N 个"（速览用，给 AI 注释时定位优先级，允许跳过薄文件）；STUDY_CHECKLIST 给"全量 4 层 + 每文件打勾"（精读用，给学习者逐个推进，**不允许遗漏**）。并存时两者互补——ZHIDAO 是地图，STUDY_CHECKLIST 是逐页书签；独立模式下清单同时承担两者职责。

### Step 3：精准注释（核心循环，v4.1 逐行密度）
- 用 skeleton.json（`.work/<task-id>/skeleton.json`）作全局上下文决策优先级 → `scripts/fetch_sources.py --root <项目根> --task-id <task-id> --files <逗号分隔路径>` 按优先级分批捞取完整源码。**自动落盘到 `.work/<task-id>/batch.txt`**，LLM 用 Read 工具读取 → 逐文件生成注释并写回。
- **逐行密度，一遍到位**：类/方法/行级注释同一遍写全——逻辑单元全覆盖（每个分支/外部调用/关键赋值/字段必注，豁免清单见 `comment-style-guide.md` §3.1），**不存在"第二遍补行内"**。
- **每轮 1-2 个文件**（大文件 > 500 行单文件单轮）：逐行密度下单文件注释量约为代码量的 0.8-1 倍，批处理预算相应收窄。
- **单文件写完立即验收**：`scripts/verify_annotations.py`（逻辑零改动 + 密度三门槛），FAIL 按脚本列出的未覆盖行号补注复检，**PASS 才进入下一个文件**。
- 也可用 `--from-skeleton`（不传路径默认读本任务 `.work/<task-id>/skeleton.json`）+ `--ids` 或 `--top` 按骨架索引捞取。
- **超大文件**（> 500 行）：先跑 `scripts/bigfile_split.py --file <file> --task-id <task-id> --max-lines 800 --overlap 40` 切块。**自动落盘到 `.work/<task-id>/chunks.json`**（仅含行号区间），LLM 用 Read 工具读取，再按 offset/limit 逐块读源文件、**逐块一遍到位注释**。

### 完成后清理
- 所有注释完成后，**只删除本任务的 `.work/<task-id>/` 目录**（中间产物是一次性的，不保留）。**绝不删整个 `.work/`**——里面可能有其他并行会话正在使用的 task 目录。三个脚本均为原子写（临时文件 + rename），产物只落在各自 task 目录内，残留不影响客户项目安全。
- 清理命令（用 Python；WorkBuddy sandbox 下 `shutil.rmtree` 可能被 safe-delete 拦截，需授权 Bash 命令后执行；被拦截就容忍——14 天后启动清扫会自动回收，见 limitations.md §8）：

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
  - 逐文件精读清单生成（场景 F）→ 先 `extract_skeleton.py`，基于 skeleton.json 的 `files[]`/`dependency_links`/`quick_start_files` + ZHIDAO.md（仅并存模式）按 **Step 2d** 生成 `STUDY_CHECKLIST.md`：先读 `references/study-checklist-guide.md`，七板块结构 + 全量文件 4 层分级 ⭐⭐/⭐/·/○/T + 每文件 checkbox + 一句功能说明 + 拓扑排序 + 三条精读路径 + 每步自检题；写完**必须**跑 `scripts/verify_checklist.py`（10 项机器验收，FAIL 清零才交付）。大项目 >200 文件先做单模块样板验收再铺全量
  - 只要清单、不要导航文档（场景 F'，独立模式）→ 同上但**跳过 Step 2 的 ZHIDAO 生成**，改由清单第 0 步的**自足版全局认知**（项目一句话 + 核心概念表 + 主链路编号链 + 项目字典表，四节缺一不可）承担导航职责，交付时说明"本清单已内联全局认知，无需另生成 ZHIDAO"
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
- **精读清单自检**（Step 2d 交付前必经关卡）：`scripts/verify_checklist.py --checklist <项目根>/STUDY_CHECKLIST.md --skeleton .work/<task-id>/skeleton.json --project-root <项目根>`——11 项检查（C1 行格式 / C2 全量覆盖 / C3 重复条目 / C4 步标题文件数 / C5 时间表逐行 / C6 合计与总数 / C7 耗时 / C8 附录 B 编号与对应 / C9 自检题 / C10 三条路径 / C11 范围守卫）。**FAIL 必须清零才交付**（全量覆盖与数字自洽是本产物的核心承诺，不达标等于交了一份错地图）；WARN（W1 覆盖外条目 / W2 死链 / W3 结构异常）需在交付报告中逐条说明理由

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
- **Step 2d 后**（若执行）：STUDY_CHECKLIST.md ①全量文件覆盖——文件总数与 skeleton.json `files[]` 一致，**无遗漏**（这是本产物的核心承诺，区别于 ZHIDAO 第 5 章的"跳过"策略）；②4 层分级标注齐全（⭐⭐/⭐/·/○/T，判据见 Step 2d 表）；③阅读顺序按拓扑排序（被依赖者先读，模块顺序按路线骨架）；④每文件一行 `- [ ] <标记> [路径](路径) — <一句功能说明>`，源文件条目为**可点击链接**、分隔符为 `—`；⑤含头部三行声明（覆盖范围/分工定位/说明来源）+ 时间估算总表 + 路线骨架索引 + 附录 B 全量核对表 + 附录 C 三条精读路径 + 每步自检题；⑥已有 STUDY_CHECKLIST.md 未被覆盖（除非用户要求重写）；⑦大项目（>200 文件）走了"先单模块样板验收再铺全量"流程；⑧**`verify_checklist.py` 退出码 0（11 项 FAIL 清零，WARN 已逐条说明理由）**；⑨独立模式下全文无 ZHIDAO 引用且第 0 步四节（项目一句话/核心概念表/主链路编号链/项目字典表）齐备；⑩**限定了范围时（只写后端等）头部已声明范围、C11 PASS、骨架 scope 与清单一致**
- **Step 3 后**：逐文件密度自检通过 + 抽查 2-3 个已注释文件，确认
  ①注释为逐行密度（逻辑单元全覆盖，对照 `comment-style-guide.md` §5.4 示范段与密度标杆），无纯复述
  ②原逻辑代码零改动（**跑 `scripts/verify_annotations.py --git-root <项目根>` 自动检测**：PASS = 只加注释；FAIL = 有逻辑改动，立即停止并提示用户回滚。非 git 仓库用 `--original <原文件> --annotated <注释后文件>` 单文件比对；该脚本只调 git 只读命令，不修改 git 状态）
  ③**密度三门槛全过（单文件判定）**：函数级注释 100%、关键逻辑行覆盖率 ≥90%、注释/代码比 ≥0.8；豁免清单内的未覆盖行已由 LLM 复核放行并在进度报告说明理由
  ④已有注释（含英文 docstring）未被覆盖
  ⑤无 `// 待确认` 之外的臆测性业务描述（防编造自检）
  ⑥注释里的实现机制描述能追溯到 skeleton.json 的行号/类名/方法（证据可追溯，对照 `comment-style-guide.md` §3.5；行级短注豁免行号标注）
- **完成标准**：所有目标文件注释完成且**逐文件密度自检 PASS**（最终报告附密度汇总表），ZHIDAO.md（与 README.md / Description.md，如用户需要）已生成，本任务的 `.work/<task-id>/` 目录已清理，向用户报告修改文件清单与遗留风险（含 `// 待确认` 标记的待核实点）

## Resources
- **scripts/**：`extract_skeleton.py`（Step 1）/ `fetch_sources.py`（Step 3）/ `bigfile_split.py`（大文件）/ `verify_annotations.py`（Step 3 自检：验证只加注释未改逻辑 + 密度三门槛验收，支持 `--git-root` 批量、`--original/--annotated` 单文件与 `--density` 仅密度三种模式）/ `verify_checklist.py`（Step 2d 自检：STUDY_CHECKLIST.md 的 10 项机器验收——全量覆盖 + 步标题/时间表/附录 B/头部总数四处数字自洽 + 行格式 + 自检题 + 三条路径，支持 `--skeleton` 骨架基准与 `--project-root` 源码扫描基准）。前三个脚本均要求 `--task-id`（必填），默认自动落盘到 skill `.work/<task-id>/` 目录（任务级隔离 + 原子写，并行会话互不覆盖），不污染客户项目；`verify_annotations.py` 与 `verify_checklist.py` 不落盘，只读比对/校验；完成后只清理本任务的 `.work/<task-id>/`。
- **references/**：`navigation-guide.md`（Step 2 必读）、`readme-guide.md`（Step 2b 必读）、`description-guide.md`（Step 2c 必读）、`study-checklist-guide.md`（Step 2d 必读，唯一权威：两种模式 + 七板块骨架 + 4 层判据 + 排序算法 + 自检题设计 + 数字口径 + 10 项机器验收 + 大项目分批 + 反例清单）、`comment-style-guide.md`（Step 3 必读）、`language-adaptation.md`（语言分支）、`orchestration-guide.md`（流水线细节 + 密度验收循环 + 失败排查）、`limitations.md`（已知限制，含密度启发式统计与清单验收口径）
- **samples/**：用户认可的黄金样例——**逐行密度标杆**：`references/samples/Mall-Order/service/impl/OrderServiceImpl.java`（v4.1 逻辑单元全覆盖示范，密度把握不准时对齐它）；**精读清单标杆**：`references/samples/STUDY_CHECKLIST.md`（75 文件 Java 秒杀项目，330 行；四层分级口径、机制链写法、坑的标注、自检题设计、三条路径的唯一样板，`verify_checklist.py` 实测 10/10 PASS）；**风格参考（非密度标杆）**：`references/samples/Gewu-Deep-Research/`（Agent 编排型）、`references/samples/Code-Probe/`（Python 业务型）、`references/samples/Mall-Order/` 其余文件（Java 分层与接口/实现注释分工）；README 两套：`references/samples/README/README1.md`（产品型）与 `README2.md`（学习型）；Description 四套（按项目类型对号入座）：`references/samples/Description/Description1.md`（12306：高并发业务型）、`Description2.md`（格物：Agent 编排型）、`Description3.md`（Code Explain Expert：工程约束型）与 `Description4.md`（Code-Probe：小而美工具型）；导航：`references/samples/ZHIDAO.md`
