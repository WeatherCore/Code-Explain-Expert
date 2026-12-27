<div align="center">

# 📖 Code-Explain-Expert

**让 AI 通读你的整个代码库，生成自带全局认知的逐文件精读清单，再批量为每处代码写下「意图级」注释**

*Skeleton-first Navigation · Study Checklist · Intent-level Comments · Zero Logic Changes*

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/Dependencies-0-6DB33F?style=flat-square)]()
[![Runtimes](https://img.shields.io/badge/Runtimes-55+-FF6A00?style=flat-square)]()
[![Tests](https://img.shields.io/badge/Tests-352%2F352-009688?style=flat-square)]()
[![Version](https://img.shields.io/badge/Version-v4.2.0-8A2BE2?style=flat-square)]()
[![License](https://img.shields.io/badge/License-MIT-D4AF37?style=flat-square)](./LICENSE)

[快速开始](#-快速开始) · [效果对比](#-效果对比流水账-vs-意图级) · [架构总览](#️-架构总览) · [精读清单](#-逐文件精读清单当项目大到不敢打开) · [安全红线](#️-客户项目保护红线) · [版本演进](#-版本演进)

![Code-Explain-Expert 封面](./assets/readme-cover.png)

</div>

---

> ### 💭 它不重构你的代码，它让代码开口说话
>
> 接手一个几十万行的遗留仓库：不知道从哪读起，单看一个文件不知道它为什么存在，隐藏的坑全靠踩。**Code-Explain-Expert 用「先宏观后微观」两步解决**——先扫全仓骨架、生成自带全局认知的精读清单（STUDY_CHECKLIST.md），再带着全局视野分批写下意图级注释，让读代码像看一本带批注和地图的实体书。
>
> *It reads through your whole codebase, draws the map, and annotates the book — without changing a single line of logic.*

---

## 🖼️ 10 页看懂

从「770 个文件，0 张地图」的痛点，到五步流水线、三件交付物、14 项机器验收、六条安全红线，再到快速开始——下面 10 页是推广 PPT 的内页，按这个顺序读即可。封面与收尾页已分别在 README 顶部和底部展示；点击图片可查看 2560×1440 原图，完整 PPT 见 [Code-Explain-Expert-Promo_DSH.pptx](./Code-Explain-Expert-Promo_DSH/Code-Explain-Expert-Promo_DSH.pptx)。

<table>
  <tr>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-02.png"><img src="./assets/readme-slide-02.png" alt="02 痛点：770 个文件，0 张地图" width="100%"></a>
      <br><sub><b>02 · 770 个文件，0 张地图</b></sub>
    </td>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-03.png"><img src="./assets/readme-slide-03.png" alt="03 三大承诺：先给地图、再写批注、零逻辑改动" width="100%"></a>
      <br><sub><b>03 · 地图、批注、零逻辑改动</b></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-04.png"><img src="./assets/readme-slide-04.png" alt="04 五步流水线：确认护栏、勘察、精读清单、精准注释" width="100%"></a>
      <br><sub><b>04 · 五步流水线</b></sub>
    </td>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-05.png"><img src="./assets/readme-slide-05.png" alt="05 三件交付物：STUDY_CHECKLIST.md、README.md、Description.md" width="100%"></a>
      <br><sub><b>05 · 三件交付物</b></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-06.png"><img src="./assets/readme-slide-06.png" alt="06 逐文件精读清单：全局认知、四层分级、14/14 机器验收" width="100%"></a>
      <br><sub><b>06 · 逐文件精读清单</b></sub>
    </td>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-07.png"><img src="./assets/readme-slide-07.png" alt="07 意图级注释：流水账 vs 意图级" width="100%"></a>
      <br><sub><b>07 · 流水账 vs 意图级</b></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-08.png"><img src="./assets/readme-slide-08.png" alt="08 六条安全红线" width="100%"></a>
      <br><sub><b>08 · 六条安全红线</b></sub>
    </td>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-09.png"><img src="./assets/readme-slide-09.png" alt="09 机器验收结果：352 项测试、14/14 清单验收" width="100%"></a>
      <br><sub><b>09 · 机器验收结果</b></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-10.png"><img src="./assets/readme-slide-10.png" alt="10 四类使用场景：接手、交接、审计、面试" width="100%"></a>
      <br><sub><b>10 · 四类使用场景</b></sub>
    </td>
    <td width="50%" align="center">
      <a href="./assets/readme-slide-11.png"><img src="./assets/readme-slide-11.png" alt="11 快速开始：一句话安装或 npx skills add" width="100%"></a>
      <br><sub><b>11 · 快速开始</b></sub>
    </td>
  </tr>
</table>

---

## ✨ 三大设计支柱

|                                                    🗺️ 先宏观，后微观                                                    |                                                  📝 意图级，不流水账                                                   |                                                     🛡️ 零风险红线                                                     |
| :---------------------------------------------------------------------------------------------------------------------: | :-------------------------------------------------------------------------------------------------------------------: | :-------------------------------------------------------------------------------------------------------------------: |
| 不一头扎进 15 万行源码。先只扫全仓骨架（签名 / 依赖，不含实现）获得全局视野，生成 `STUDY_CHECKLIST.md`（第 0 步自带全局认知：项目一句话 / 核心概念表 / 主链路 / 项目字典表），再按优先级分批下注释——**像先看地图再进城**。 | 每条注释必须回答「为什么存在 / 解决什么业务问题 / 有什么坑」；已有注释与英文 docstring 一律保留；读不懂就标 `// 待确认`，**绝不编故事**。 | 只加注释不改逻辑，写入前必先给待改清单等确认；**不碰 git 写操作、不污染项目目录、不上传任何远端**——每一条都写进验证清单可自查。 |

## 🚀 功能全景

- 🦴 **14 语言骨架提取** — `scripts/extract_skeleton.py`：Java / Python / JS / TS / Go / Lua… 类与方法签名、import、跨文件依赖图；Python 用 `ast` 编译器级解析，不做正则猜测
- 📚 **STUDY_CHECKLIST.md 逐文件精读清单（唯一导航文档）** — `references/study-checklist-guide.md`：第 0 步自带全局认知（项目一句话 + 核心概念表 + 主链路编号链 + 项目字典表）+ 全量文件 4 层分级（⭐⭐/⭐/·/○/T）+ 每文件可打勾 + 机制链式说明 + 每步自检题 + 三条精读路径；导航与进度一册承担，不再另出导航文档
- 🔢 **清单机器验收** — `scripts/verify_checklist.py`：14 项检查（C1–C14：全量覆盖 / 步标题 / 时间表 / 附录 B / 头部总数、自检题、三条路径、范围守卫、第 0 步四节、头部声明、附录 A），把「全量不遗漏」从自觉变成可验证
- ✨ **README 黄金门面** — `references/readme-guide.md`：徽章 + mermaid 架构图 + 折叠收纳，150-400 行；产品型 / 学习型双黄金样例对照，风格不跑偏
- 📇 **Description 中英名片** — 中文版 ≤ 350 字符、英文版不设限，4 句话结构，直接可贴 GitHub About
- 📝 **意图级批量注释** — 按 `references/comment-style-guide.md` 用户黄金风格：拟人化比喻（总导演 / 快递箱 / 哨兵）、双语并存、防编造规则
- ✅ **注释零改动校验** — `scripts/verify_annotations.py`：只加注释、逻辑零改动（含字符串字面量；Python docstring 除外）+ 密度三门槛，支持 git 批量 / 单文件 / 仅密度三种模式
- 🔗 **链路追踪注释** — 沿 `skeleton.json` 的 `dependency_links` 从 Controller 追到 DB，只注释链路节点，不浪费一次注释
- 💡 **优先级决策** — 出度高的入口文件先注、被依赖多的核心先注；测试 / 配置 / 静态资源自动跳过
- 🧩 **超大项目编排** — `scripts/bigfile_split.py` 800 行/块、40 行重叠切块；仓库超 50 文件自动分批，每轮只处理 1-2 个文件
- 🏆 **黄金案例库** — 注释两套：`Gewu-Deep-Research/`（Agent 编排型）+ `Code-Probe/`（业务服务型）；README 两套：产品型 + 学习型；**精读清单两套：`samples/STUDY_CHECKLIST.original.md`（原始黄金案例，原样保留，笔法/结构参考）+ `samples/STUDY_CHECKLIST.md`（修订版，75 文件，机器验收 14/14 PASS）**
- 🛡️ **六条安全红线** — v4.0 因真实事故加固，见[下文](#️-客户项目保护红线)，违反即事故

## 🧱 最近加固（v4.1）

- **注释校验**：`verify_annotations.py` 保留字符串字面量参与比对，同长度字符串改动也会检出（Python docstring 除外）；Python/Lua 的 `//` 不再被误判为注释。
- **脚本边界**：`bigfile_split.py` 校验 `max_lines` / `overlap`；`fetch_sources.py` 限制源码路径必须落在 `--root` 内，`--out` 不得指向客户项目；`extract_skeleton.py` 的 `--path` / `--out` 同步约束。
- **扫描边界**：`SKIP_DIRS` 改按相对路径判断，项目位于 `build/`、`target/`、`out/` 等目录下不再被误扫成 0 文件；两脚本的 `SKIP_DIRS` / `SOURCE_EXT` 已对齐。
- **清单验收**：`verify_checklist.py` 增至 14 项（新增 C12 第 0 步四节 / C13 头部声明 / C14 附录 A）。
- **黄金案例**：`samples/STUDY_CHECKLIST.original.md` 原样保留为笔法/结构参考；修订版 `samples/STUDY_CHECKLIST.md` 通过 14/14。

## 📝 效果对比：流水账 vs 意图级

同样的代码，普通 AI 注释 vs 本 Skill 注释：

```java
// ❌ 流水账（普通 AI 注释）——删掉注释，读者信息零损失
// 调用 find 方法查订单
PaymentRecord record = paymentMapper.findByOrderNo(request.getOrderNo());
// 如果 record 为空
if (record == null) {
    // 创建新订单
    return createNewOrder(request);
}
```

```java
// ✅ 意图级（本 Skill 注释）——解释为什么、业务语义、隐藏约束
// 幂等闸门：网关回调可能重试，同单号二次进入直接返回，避免重复扣款
PaymentRecord record = paymentMapper.findByOrderNo(request.getOrderNo());
if (record != null) {
    // 已支付/处理中的订单不允许重复发起，与网关侧 dedup_key 双保险
    return PaymentResult.alreadyPaid();
}
// 先锁后扣：锁定订单防止并发扣款竞态
orderService.lockOrder(request.getOrderNo());
// 网关无补偿接口，扣款失败时订单保持锁定，由对账任务 2h 后解锁
PaymentResult result = paypalGateway.charge(request);
```

|          流水账（❌）          |                       意图级（✅）                       |
| ---------------------------- | ------------------------------------------------------- |
| `// 调用 pay`                | `// 幂等闸门：同单号二次进入直接返回，防网关回调重试重复扣款` |
| `// 设置状态为已支付`         | `// 状态: PAYING -> PAID；仅支付成功回调可触发，先校验当前态` |
| `// 遍历列表`                | `// 逆序遍历：后创建的任务优先处理（LIFO，与调度器契约一致）` |
| `// 获取用户信息`            | `// 从 Token 解析用户而非查库：SSO 会话优先，DB 仅作缓存兜底` |

除了严谨的意图级注释，还有用户认可的**黄金风格**加成——拟人化比喻降低理解门槛：

```python
# clarify_with_user（向用户澄清）：整个流程的"开门把关"。用户一句话可能很模糊，
# 这里让 Agent 判断"要不要先问清楚再开工"。如果配置里禁用了追问，就直接溜去写调研提纲
async def clarify_with_user(state, config) -> ...:
    """Analyze user messages..."""  # ← 原英文 docstring 保留，不删不改
```

> 🏆 以上正反例与黄金风格全部沉淀在 `references/comment-style-guide.md` 与两套黄金样例源码中，风格把握不准时随时对照。

## 🏗️ 架构总览

```mermaid
flowchart TB
    U["👤 用户一句话<br/>「通读这个项目，给核心模块加中文注释」"] --> S0

    subgraph SUB_SKILL ["⚙️ Skill 流水线 — 全程只读客户项目，中间产物落在 skill 自己的 .work/"]
        S0["🛡️ Step 0 写入确认<br/>待改文件清单 + 提醒自行备份"]
        S1["🦴 Step 1 勘察 · extract_skeleton.py<br/>类/方法签名 · import · 跨文件依赖图"]
        S2["📚 Step 2 精读清单 · study-checklist-guide.md<br/>第 0 步自足全局认知 + 全量 4 层分级 + 14 项机器验收"]
        S2B["✨ Step 2b/2c 可选<br/>README 门面 / Description 名片"]
        S3["📝 Step 3 微观 · fetch_sources.py<br/>按优先级分批捞全文 → 意图级注释写回"]
        S0 --> S1 --> S2 --> S2B --> S3
    end

    S1 -->|"skeleton.json 全局视野"| W["📦 skill 目录 .work/<br/>完成后一次性清理"]
    S3 -->|"git diff 只见注释行新增"| P["📁 客户项目源码<br/>逻辑零改动"]

    subgraph SUB_OUT ["📚 交付产物（落在客户项目根目录）"]
        R["✨ README.md 项目门面<br/>徽章 + mermaid · 150-400 行"]
        D["📇 Description.md 名片<br/>中文 ≤350 字符 · 英文不设限"]
        C["📚 STUDY_CHECKLIST.md 唯一导航文档<br/>第 0 步全局认知 · 全量 4 层分级 · 每文件打勾"]
    end

    S2 --> C
    S2B --> R
    S2B --> D
```

**技术栈**：纯 Python 标准库（ast / pathlib / json）· 零 pip 依赖 · 5 个确定性脚本 · 兼容 55+ Agent 运行时（Claude Code / Codex / Cursor / OpenClaw / Gemini CLI / OpenCode / CodeBuddy / Hermes / Workbuddy…）

---

## 📚 逐文件精读清单（当项目大到不敢打开）

清单第 0 步的全局认知解决"这项目是什么"，第 1–N 步解决**"从哪开始读、读到哪算读完、还有多少没读"**。

> 站在 770 个文件的仓库前，真正的问题不是看不懂代码，而是不读哪几个、读完没有。清单把它变成一张能打勾、能估算时间、能自测的路线表。

### 四层分级：把「770 个文件」变成「必读 85 个」

| 标记 | 层级 | 判据 | 读法 | 单文件 |
|---|---|---|---|---|
| ⭐⭐ | 必读·核心 | 含核心业务逻辑/并发机制/编排中心（秒杀编排、缓存模板、MQ 消费、分布式锁、Lua 原子脚本） | 逐行精读 | 30–60 分钟 |
| ⭐ | 必读 | 入口/契约/机制文件（Controller、拦截器、启动类、配置中心、全局异常） | 逐行精读 | 15–30 分钟 |
| · | 选读 | 含业务逻辑但非核心（辅助 Service、工具类、上传） | 读类头注释+关键方法 | 5–15 分钟 |
| ○ | 薄文件 | 方法名自解释（PO/DTO/Mapper/空壳实现/常量） | 读类注释一句话 | 1–3 分钟 |
| T | 测试 | test/spec 目录下 | 验证理解用，可后读 | 3–10 分钟 |

### 每个条目长什么样

```markdown
- [ ] ⭐⭐ [src/main/java/com/hmdp/service/impl/VoucherOrderServiceImpl.java](…) — 秒杀总指挥：@PostConstruct 预热（setIfAbsent 防覆盖）→ Lua 原子校验（0/1/2/-1 码）→ 组装订单发 RabbitMQ
- [ ] ⭐  [src/main/java/com/hmdp/config/QueueConfig.java](…) — MQ 拓扑：X→QA（10s TTL + 死信路由 Y/YD）→ QD；Jackson JSON 转换器（JavaTimeModule）
- [ ] ○  [src/main/java/com/hmdp/entity/Shop.java](…) — PO：tb_shop 表（含经纬度 x/y；distance 为 @TableField(exist=false) 展示字段）
```

四条不可让渡的承诺，也是它区别于"把目录树复制一遍"的地方：

1. **全量覆盖** — skeleton 里的文件一个不漏（所以清单能回答"还有多少没读"）
2. **数字自洽** — 步标题、时间估算表、附录 B 核对表、头部总数四处互相对得上
3. **每题可判分** — 每步末尾 2–5 道自检题（为什么这么设计 / 边界并发 / 跨文件关联 / 具体常量），**答不出就回炉重读**
4. **导航自足** — 第 0 步四节（项目一句话 / 核心概念表 / 主链路编号链 / 项目字典表）缺一不可，读者只读这一份清单就能建立全局心智

说明密度按层递减：⭐⭐ 给**机制链**（`A → B → C`）并至少带一处坑或取舍；○ 层一句短标签就够。`VoucherOrderServiceImpl` 那条里的「setIfAbsent 防覆盖」、`seckill.lua` 那条里的「L37 XADD 是原版残留，无人消费」——目录树不会告诉你哪里有坑，清单会。

### 为什么它需要机器验收

那四个数字分布在 4 个板块，删一个文件要同步改 4 处。人做不到不漂移：黄金样例是人工精修过的清单（时间表、分层、附录 B、耗时合计全部自洽），跑一遍 `verify_checklist.py` 仍查出 1 处——第 7 步标题写 7 文件、实际 6 条。这一处已修，现在样例是 **14/14 PASS**。

```bash
python scripts/verify_checklist.py --checklist <项目根>/STUDY_CHECKLIST.md \
    --skeleton .work/<task-id>/skeleton.json --project-root <项目根>
```

| 检查 | 抓什么 |
|---|---|
| C1 行格式 | 层标记非法 / 缺说明 / 绝对路径 / 源文件条目没写成可点链接 |
| **C2 全量覆盖** | 有文件没列进清单（**核心承诺**） |
| C3 重复条目 | 同一文件列了两次（计数会与附录 B 对不上） |
| C4 步标题 | 标题写 `（7 文件）` 实际 6 条 |
| C5–C7 时间表 | 逐行文件数/分层四列不符、合计不等于各行之和、耗时没重算 |
| C8 附录 B | 编号跳号、行数不符、与主体条目对不上一一对应 |
| C9 自检题 | 某步没有 `**自检题**` 块 |
| C10 三条路径 | 速览/主线/全量缺哪条 |
| C11 范围守卫 | 说好只写后端却混入前端文件 |
| C12 第 0 步四节 | 项目一句话/核心概念表/主链路/项目字典表缺哪节 |
| C13 头部声明 | 覆盖范围/分工定位/说明来源缺哪行 |
| C14 附录 A | 缺『配置与数据文件』章节 |

FAIL 必须清零才交付；WARN（覆盖外条目 / 死链 / 结构异常）要在报告里逐条说明理由。

### 清单自带全局认知（不再单独出导航文档）

第 0 步固定内联四节：项目一句话 + 核心概念表（每个概念落到具体文件）+ 主链路编号链（≤8 站）+ 项目字典表（Redis key / 错误码 / 状态枚举），四节缺一不可。读者只读这一份清单就能建立全局心智，因此导航与进度统一由 `STUDY_CHECKLIST.md` 承担，不再单独生成其他导航文档。

### 三条精读路径（附录 C）

| 路径 | 人群 | 子集 | 耗时 | 产出 |
|---|---|---|---|---|
| 🚀 速览 | 面试前 3–4 天 | 第 0 步 + 公共契约 + 各步 ⭐⭐ + 主业务全步 | ≈ 60% | 扛住 80% 深挖提问 |
| 🛤️ 主线 | 7–8 天（推荐） | 全部 ⭐⭐ 与 ⭐ 逐行，· 选读，○ 快翻 | ≈ 100% | 每个机制能画图、能答自检题 |
| 🏔️ 全量 | 约 14 天 | 全文件打勾 + 配置 + SQL 逐表 + 动手改造 | ×1.8–2 | 压测数据 + 改造记录，简历有据可依 |

---

## 🚀 快速开始

### 环境要求

| 组件      | 要求                                                        | 说明                       |
| --------- | ----------------------------------------------------------- | -------------------------- |
| Agent 运行时 | Claude Code / Codex / Cursor / OpenClaw / Gemini CLI 等，任选其一 | Skill 本体是 Markdown，运行时负责执行 |
| Python    | 3.8+                                                        | 仅 5 个确定性脚本用到       |
| 依赖安装  | 无                                                          | 纯标准库，`pip install` 都不需要 |

### 1️⃣ 一句话安装

打开你正在用的 agent，直接告诉它：

```
帮我安装这个 skill：https://github.com/WeatherCore/Code-Explain-Expert
```

### 2️⃣ 通用 CLI 安装（55+ runtime）

```bash
npx skills add WeatherCore/Code-Explain-Expert
# 需要指定运行时时：-a claude-code / -a codex / -a cursor / -a openclaw
```

### 3️⃣ 体验核心链路（六大场景任选）

| 场景          | 你怎么说                                                     | Skill 做什么                                          |
| ------------- | ------------------------------------------------------------ | ----------------------------------------------------- |
| A 全量填充    | 「通读这个项目，给核心业务模块加上中文业务注释」             | 勘察 → 生成 STUDY_CHECKLIST.md（自带全局认知）→ 分批注释全仓 |
| B 定向攻坚    | 「把 payment 包下所有类深度注释一遍」                        | 只扫目标目录 → 直接注释                               |
| C 链路追踪    | 「追踪用户下单接口从 Controller 到 DB 的完整调用链并加注释」 | 沿 dependency_links 追踪 → 只注释链路节点             |
| D README      | 「帮我给这个项目写个 README」                                | 勘察 → 按黄金门面模板生成/更新 README（已有绝不覆盖） |
| E Description | 「帮我写个项目简介 / Description」                           | 勘察 → 生成中英双版 Description.md                    |
| F 精读清单    | 「列个逐文件精读清单，不想跳过任何文件」                     | 勘察 → 第 0 步自足全局认知 + 全量 4 层分级 + 自检题 + 三条路径 → 14 项验收 |

无论哪个场景，**写入前都会先给你待改文件清单 + 自行备份提醒，你确认后才动笔**。

<details>
<summary><b>🚫 什么时候不会触发</b>（走普通问答，点击展开）</summary>

- 单段代码讲解（无完整项目结构）
- 代码重构 / 改业务实现
- 运行故障修复 / 调试
- 多项目对比 / 技术选型

</details>

## 🛡️ 客户项目保护红线

v3 曾发生「客户项目被误传远端仓库」事故，v4.0 因此全面加固。以下六条写入 SKILL.md 验证清单，**违反即事故**：

| # | 红线                 | 具体约束                                                                                                  |
| - | -------------------- | --------------------------------------------------------------------------------------------------------- |
| 1 | 不执行任何 git 写操作 | commit / push / stash / branch / checkout / tag / reset / add / merge / rebase 一律禁止，只允许只读查询   |
| 2 | 不污染客户项目目录   | `.bak` / `skeleton.json` / `chunks.json` 等中间文件全部落 skill 目录 `.work/`，完成后清理                 |
| 3 | 不上传任何远端       | GitHub / GitLab / Gitee / 内部 Git / 网盘 / 对象存储，一个都不碰                                          |
| 4 | 不替用户做备份决策   | 备份与版本控制由用户自己负责，skill 只告知待改清单 + 提醒「请自行备份」                                   |
| 5 | 回滚由用户主导       | 只提示命令（`git checkout -- <files>` / `git restore <files>`），绝不代为执行                             |
| 6 | 已有文档绝不覆盖     | 已有 README / Description / STUDY_CHECKLIST 保持原样（除非用户明确要求重写），更新模式只补缺失章节并标记 `<!-- CC: 新增 -->` |

## 📁 项目结构

```
Code-Explain-Expert/
├── Code-Comment-Expert-v1.0/     # 🗄️ 归档：首版（Java/Python 双语言 + 备份护栏）
├── Code-Comment-Expert-v2.0/     # 🗄️ 归档：14 语言骨架 + 依赖图 + 黄金风格
├── Code-Explain-Expert-v3.0/     # 🗄️ 归档：工程补强找回 + 9 bug 修复
├── Code-Explain-Expert-v4.0/     # ✅ 正式版：实际使用只用这个
│   ├── SKILL.md                  # 🧠 控制层：触发 / 决策树 / 红线 / 验证清单
│   ├── scripts/                  # 🦴 5 个确定性脚本（纯标准库，零依赖）
│   ├── references/               # 📚 8 份规范 + 黄金样例库
│   └── tests/                    # 🧪 7 套测试 + fixtures 最小工程
├── Description.md                # 📇 项目名片（中英双版）
├── Code-Explain-Expert-Promo_CC/   # 🎬 推广 PPT（CC 版）
├── Code-Explain-Expert-Promo_DSH/  # 🎬 12 页推广 PPT（DSH 版，含源文件）
│   └── Code-Explain-Expert-Promo_DSH.pptx
├── assets/                       # 🖼️ README 配图（封面 / 10 页内页 / 收尾页）
├── LICENSE                       # 📜 MIT
└── README.md                     # 📄 你正在看的这份
```

<details>
<summary><b>📁 v4.0 完整目录结构</b>（点击展开）</summary>

```
Code-Explain-Expert-v4.0/
├── SKILL.md                      # 控制层：触发/工作流/决策树/红线/验证/资源
├── agents/openai.yaml            # OpenAI agent 路由配置
├── scripts/                      # 5 个确定性脚本（零外部依赖，纯标准库）
│   ├── extract_skeleton.py       #   骨架提取（14 语言含 Lua，Python 用 ast 精准解析）
│   ├── fetch_sources.py          #   按优先级分批捞取完整源码
│   ├── bigfile_split.py          #   超大文件行级切块（800 行/块、40 行重叠）
│   ├── verify_annotations.py     #   注释验收：逻辑零改动 + 密度三门槛
│   └── verify_checklist.py       #   精读清单 14 项机器验收（全量覆盖 + 数字自洽 + 范围守卫 + 结构检查）
├── references/                   # 按需加载的规范与样例
│   ├── readme-guide.md           #   README 黄金门面模板（徽章/mermaid/折叠，150-400 行）+ 绝不覆盖策略
│   ├── description-guide.md      #   Description 中英双版规范（中文 ≤ 350 字符、英文不设限）
│   ├── study-checklist-guide.md  #   精读清单唯一权威：第 0 步自足全局认知/七板块/4 层判据/自检题/数字口径
│   ├── comment-style-guide.md    #   意图级注释规范 + 正反例 + 防编造规则
│   ├── language-adaptation.md    #   语言注释语法（Java/Kotlin、Python、TS/JS、Go 明确示例 + 通用规则）
│   ├── orchestration-guide.md    #   流水线细节 + 批处理策略 + 失败排查表
│   ├── limitations.md            #   已知限制（诚实记录）
│   ├── parallel-acceptance-checklist.md  # 并发隔离手动验收清单
│   └── samples/                  #   用户认可的黄金样例（风格把握不准时对照）
│       ├── STUDY_CHECKLIST.original.md  # 原始黄金案例参考（原样保留，笔法/结构）
│       ├── STUDY_CHECKLIST.md    #   精读清单修订版（75 文件，验收 14/14 PASS）
│       ├── Mall-Order/           #   意图级注释黄金样例 · Java 业务型
│       ├── Gewu-Deep-Research/   #   意图级注释黄金样例 · Agent 编排型
│       ├── Code-Probe/           #   意图级注释黄金样例 · 业务服务型（services 层 5 文件全注释）
│       ├── README/               #   README 黄金门面样例：README1 产品型 / README2 学习型
│       └── Description/          #   Description 四套样例（按项目类型对号入座）
└── tests/                        # 7 套测试 + fixtures
    ├── test_smoke.py             #   冒烟：脚本可执行性 + Lua 支持 + 客户项目零污染 + .work/ 生命周期
    ├── test_verify_checklist.py  #   清单验收单测（含变异用例 + 基准一致性，防「永远 PASS」）
    └── fixtures/                 #   sample-java + sample-lua + sample-py 最小工程
```

</details>

> 完整工作流、决策树与验证清单的逐条导读，见 [Code-Explain-Expert-v4.0/SKILL.md](./Code-Explain-Expert-v4.0/SKILL.md)。

## 📈 版本演进

| 版本                           | 状态            | 关键变化                                                                                                        |
| ------------------------------ | --------------- | --------------------------------------------------------------------------------------------------------------- |
| `Code-Comment-Expert-v1.0`     | 🗄️ 归档（可对比） | Java/Python 双语言、备份护栏、hash 兜底；但缺决策树/验证，无黄金样例                                             |
| `Code-Comment-Expert-v2.0`     | 🗄️ 归档（可对比） | 14 语言骨架、依赖图、黄金风格样例；但丢失 v1 备份护栏，Python 解析退化为正则                                      |
| `Code-Explain-Expert-v3.0`     | 🗄️ 归档（可对比） | 找回 v1 全部 5 处工程补强，修复 v2 的 9 个 bug，新增 `limitations.md`                                            |
| `Code-Explain-Expert-v4.0`     | 🗄️ 归档（可对比） | 事故后安全加固（六条红线）；三产物（导航/README/Description）；五场景；黄金案例双倍扩容（注释两套 + README 两套）；冒烟 24/24 |
| **`Code-Explain-Expert-v4.0`（现行 v4.2.0 内容）** | ✅ **正式版**    | v4.2.0：**逐文件精读清单 STUDY_CHECKLIST**（第 0 步自足版全局认知 + 全量 4 层分级 + 自检题 + 三条路径；导航与进度统一由清单承担，不再单独出导航文档）+ 清单 14 项机器验收 + `.lua` 语言支持 + 测试 352 项 |

> v1.0 / v2.0 / v3.0 保留仅作版本对比与演进参考，实际使用请用 v4.0 目录（内容为 v4.2.0）。

<details>
<summary><b>🧪 验证与质量</b>（点击展开）</summary>

- **结构性校验**：`review_skill.py` 版本实测——v1.0 = 2 high / 3 medium，v2.0 = 0/0/0，v3.0 = 0/0/0，v4.0 = **0/0/0**、v4.1 = **0/0/0**
- **自动化测试**：`python tests/test_smoke.py` 等 7 个测试文件实测 **352 passed / 0 failed**（冒烟 44 + 清单验收 91 + 注释验收 73 + 骨架 57 + 并发隔离 43 + 取源 22 + 切块 22 = 352）
- **脚本端到端**：核心脚本在 `tests/fixtures/` 上跑通（Java 3 文件 2 依赖边；Python 2 文件 1 依赖边，测试文件正确跳过；Lua 2 文件含函数识别）
- **Python 解析精度**：用 `ast`（编译器级）替代正则，在黄金样例上精准识别类与跨文件依赖

</details>

<details>
<summary><b>⚠️ 已知限制</b>（诚实记录，点击展开）</summary>

骨架提取为结构推断（依赖图为启发式匹配，非精确调用图）；Java 泛型/Lombok/内部类、JS 箭头函数、动态分发/反射调用等无法 100% 精确。完整清单见 `references/limitations.md`。

</details>

## 🗺️ Roadmap

- [x] v1.0 双语言注释 + 备份护栏 + hash 兜底
- [x] v2.0 14 语言骨架 + 依赖图 + 黄金风格样例
- [x] v3.0 找回全部工程补强 + 修复 9 bug + 已知限制清单
- [x] v4.0 六条安全红线 + 三产物 + 五场景 + 冒烟测试 24 项
- [x] v4.0+ 黄金案例双倍扩容 + README 黄金门面模板（本 README 即按该模板重写）
- [x] v4.1 逐文件精读清单 STUDY_CHECKLIST（第 0 步自足全局认知，取代单独导航文档）+ 14 项机器验收 + Lua 支持
- [x] v4.1 质量加固：Python/Lua `//` 注释解析、字符串零改动校验、路径约束、14 项清单验收
- [ ] 更多语言编译器级骨架解析（Rust / Kotlin / C#）
- [ ] 注释语言可选英文输出

---

<div align="center">

![Code-Explain-Expert 收尾页](./assets/readme-closing.png)

## 🤝 参与贡献

**Fork → Branch → PR**，欢迎提交新语言支持、新黄金样例与规范改进！

📜 本项目基于 [MIT License](./LICENSE) 开源 © 2026 Weather-Report

**如果这个 Skill 帮你读懂了一个陌生仓库，欢迎点一个 ⭐ Star，让下一个接手遗留项目的人少踩一天坑**

</div>
