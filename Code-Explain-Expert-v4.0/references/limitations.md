# 已知限制（Known Limitations）

本文件诚实记录 v4.0 的已知限制，避免用户误以为输出是 100% 精确。所有这些限制都在注释阶段靠阅读真实源码补足，不影响最终注释质量。

## 1. 骨架提取（extract_skeleton.py）

### 1.1 Java/Kotlin/C# 类似语言（正则解析）

- **泛型参数**：`class Foo<T extends Comparable<T>>` 的多层泛型可能被截断，类名能识别但泛型边界丢失
- **嵌套/内部类**：正则只匹配顶层 `class/interface/enum` 声明，内部类不会单独出现在 `classes[]` 里（但会包含在外层类的 body 范围内）
- **Lombok 注解**：`@Data`、`@Builder` 等生成的合成方法不在 `methods[]` 中，但 Lombok 注解本身会被捕获到 `annotations[]`
- **跨行注解**：`@PostMapping(\n  value = "/pay"\n)` 这种跨行注解参数可能解析不全，方法签名会带"残留括号"
- **方法签名精度**：返回类型与参数列表用宽正则匹配，复杂签名（含泛型、可变参数、注解）可能略有偏移；**行号准确**，签名仅供 LLM 决策优先级用

### 1.2 Python（ast 解析，精度高）

- **Python 用 ast 模块**，类/方法/装饰器/继承精度等同于编译器
- **唯一限制**：`ast.parse` 在含语法错误的源文件上会失败（返回空结果），不会抛出。LLM 在注释阶段读真实源码时会发现语法错误
- **类型注解**：保留为字符串形式（`ast.unparse`），不解析为静态类型

### 1.3 JavaScript / TypeScript（正则解析）

- **类**：`class A extends B implements C` 能识别；mixin、trait、abstract 不在识别范围
- **顶层函数**：`function foo()` 与 `export function foo()` 能识别；箭头函数赋值 `const foo = () => {}` 不识别为顶层函数（这是已知限制）
- **装饰器**：TS 装饰器能识别但参数可能不全

### 1.4 Go（正则解析）

- **结构体方法**：`func (s *Service) Method()` 能识别为结构体方法；接口方法声明（`interface { ... }` 内的）不识别
- **导出/未导出**：注释规范要求导出标识符以标识符名开头，但 extract 不强制

## 2. 依赖关系（dependency_links）

- **构建逻辑**：基于"项目内类型名/函数名出现在其他文件文本中"的启发式匹配，不是真实的调用图
- **多态/接口**：`interface` 的实现类不会自动建立 implements 边
- **动态分发**：反射调用、字符串拼装的类名、依赖注入容器解析的调用关系都不在 dependency_links 内
- **wildcard import**：`import com.foo.*` 只能捕获 `*` 短名，依赖边可能漏建（这是 Java wildcard import 的固有限制）

## 3. 大文件切块（bigfile_split.py）

- **v4.0：切块文件不落盘到客户项目**（v3 的 `<file_dir>/.cc_split/<base>.NNN.txt` 已移除）。脚本默认自动落盘到 skill `.work/<task-id>/chunks.json`，切块清单 JSON 只含行号区间（`start_line`/`end_line`，`chunk_file` 始终为 None），LLM 用 Read 工具读 `.work/<task-id>/chunks.json` 拿行号区间，再按 offset/limit 读源文件对应行区间
- 按行数机械切块，**不感知语法边界**：可能在一个方法中间切断
- 相邻块通过 `--overlap` 行重叠保证连续性，默认 40 行

## 4. 语言覆盖

- **骨架提取**支持 14 种语言/脚本（Java/Kotlin/Python/JS/TS/Go/Rust/C/C++/C#/PHP/Ruby/Swift/Lua 等）
- **注释语法规范**只对 5 种语言（Java/Kotlin/Python/TS/JS/Go）给出明确示例（见 `language-adaptation.md`）
- 其他语言用通用规则（行注释 `//` 或 `#` 或 `--`、块注释 `/** */`），不强制特定文档注释格式

### 4.1 Lua（v4.1 起支持，含 Redis 脚本）

- **骨架**：识别 `function f()` / `local function f()` / `M.name = function()` 三种形态，`--` 行注释计入已有注释率。Lua 无类与 import 概念，`classes[]` 恒为空、依赖边不参与
- **密度统计**：`--` 行注释与 `--[[ ]]` 块注释按行注释处理（块注释不跨状态跟踪，按到行尾计）；字符串 `'...'` `"..."` `[[...]]` 会被剥离
- **已知偏差**：Redis 脚本是"一条命令流"而非函数集合，`funcs_total` 常为 0 → 函数级覆盖率恒 1.0（不会误伤）；关键逻辑行靠调用形态识别（`redis.call(` 等），判定偏保守
- **重要性提示**：在并发类项目里 Lua 常是正确性的唯一裁判（库存扣减/一人一单/锁释放），清单里应按 ⭐/⭐⭐ 列入，**不要因为"只有几十行"就给 ○**

## 5. STUDY_CHECKLIST.md 验收（verify_checklist.py）

### 5.1 口径

- **"源文件条目" = 扩展名属于源码集的条目**（`.java/.py/.ts/.go/.../.lua`）。`.xml/.yaml/.sql/.md` 条目（第 0 步文档链接、附录 A 配置与 SQL）**不计入**文件数与分层统计——这是黄金样例的既有口径，也是时间表能自洽的前提
- **耗时**按行内"X 小时"解析，合计容差 0.1 小时；分层耗时用区间中位数推算，脚本不复算各行耗时是否等于"文件数 × 中位数"（只校验"合计 ≈ 各行之和"）

### 5.2 解析的启发式边界

- **步标题**必须匹配 `## 第 N 步：…（M 文件…）`；写成 `### 第三步`、`## Step 3`、`（M 个文件）`（"个"字在数字后）以外的变体会被 C4 报"缺少声明"——按 guide §2 的固定格式写
- **条目行**必须匹配 `- [ ] <标记> <路径> — <说明>`；标记只认 `⭐⭐/⭐/·/○/T` 五个字符。用 `**⭐**`（加粗）或 `[*]` 会被 C1 报格式不合规
- **附录 B 对齐**用"路径后缀匹配"（`endswith("/" + 短路径)` 或文件名相等）：若项目里存在**同名文件**（如两个 `index.ts`），可能匹配到错的那个，需人工确认一次
- **路径大小写校验（W4）需要 `--project-root`**：只能逐段比对磁盘目录项的真实名称（Windows/macOS 文件系统大小写不敏感，`is_file()` 查不出差异）。不传 `--project-root` 时这项不执行——这是它必须出现在交付命令里的原因
- **时间表**依赖表头首格为 `步骤`、第 3–8 列为 `文件数/⭐⭐/⭐/·/○/估算耗时`；列序变了会解析失败（C5 直接 FAIL 而非静默通过）
- **`T`（测试）层不进时间表四列**：时间表只有 ⭐⭐/⭐/·/○ 四列，测试条目可列入清单但不参与该表统计——若项目测试文件多，可在表下另加一行说明

### 5.3 不做的事

- **不判断说明写得好不好**：`Result.java — 统一响应壳` 与 `Result.java — 全项目入度最高的返回契约，前端只认 success 布尔值` 在脚本眼里都是"合规"。质量靠 guide §6.2 的密度梯度 + §12 人工自检
- **不判断分层是否合理**：把 200 个文件全标 ⭐⭐ 也能 PASS（只有 W3 在"零个 ⭐⭐"时告警）。分层合理性靠人工自检与 guide §11 反例清单
- **不校验自检题质量**：只校验"有没有 `**自检题**` 块"（C9），不校验题目是否可判分
- **C12-C14 只查存在性**：第 0 步四节只看标题型行（`###` / `**...**`）里的关键词是否出现、头部三行声明只看关键行是否存在、附录 A 只看章节是否存在；内容对不对、写得好不好仍靠人工自检（guide §12）

### 5.4 范围过滤（`--include` / `--exclude`）的边界

清单可以只覆盖一部分代码（典型：**只写后端、不写前端**，见 guide §1.5）。范围由 `extract_skeleton.py` 与 `verify_checklist.py` 的同名参数控制，语义一致：

- **匹配口径**：按**路径的目录段或文件名**匹配，段内支持 `*` 通配（`web-*`）；带斜杠的模式按路径前缀匹配（`src/main/java/com/demo`）；`--exclude` 优先于 `--include`。不做 glob 全路径匹配、不解析构建图。
- **一致性保障**：骨架把范围记进 `skeleton.json` 的 `scope` 字段，`verify_checklist.py` **自动继承**；显式 CLI 参数优先于骨架记录。两侧口径不一致会导致 C2 误报"漏文件"（这正是加这个机制的原因）。
- **C11 是范围守卫**：声明了范围却把范围外文件写进清单 → FAIL。它防的是"说好只写后端，结果混进几个前端文件"——这类混入会带偏精读顺序，也让"全量覆盖"的语义含混。
- **`.vue` / 模板类文件本就不在 `SOURCE_EXT`**：`.vue`、`.svelte`、`.astro` 等组件模板不是源码扩展名，不收进骨架也不计入覆盖基准，因此**"漏"它们不会 FAIL**。但同目录的 `.ts` / `.js`（如 `frontend/src/api/order.ts`）**会**被算进范围，需 `--exclude frontend` 明确排除。
- **范围外的文件仍可能被引用**：清单里后端条目提到"前端调用此接口"属正常叙述，C11 只校验**条目路径**，不校验说明文字。
- **改了范围要重跑**：`scope` 变了等于覆盖基准变了，必须重跑 `verify_checklist.py`（C2/C6/附录 B 都可能随之变化）。

## 6. 不在 Skill 边界内

以下任务本 Skill 明确不做（应走其他 skill 或普通问答）：

- 修改业务逻辑、修复 bug、重构代码
- 运行项目、调试启动错误
- 单文件脚本/算法题讲解
- 多项目对比、技术选型
- 生成测试用例
- 变更检测 / 增量注释更新（v4.0 已移除，不做 diff 比对）

详见 SKILL.md 的 description 与 Constraints。

## 7. v4.0 客户项目保护红线（强制约束）

以下行为 v4.0 起一律禁止，违反即事故：

- **不执行任何 git 写操作**（commit / push / stash / branch / checkout / tag / reset / add / merge / rebase 等），只允许 git 只读操作（status / diff / log / show / reflog / branch -a / cat-file）
- **不在客户项目目录内造任何缓存/备份/中间文件**（.bak / .bak-<timestamp> / .cc_hash.json / .cc_split/ / skeleton.json / batch.txt / chunks.json 等）。所有中间产物**自动落盘到 skill 目录下 `.work/<task-id>/` 子目录**（任务级隔离，并行会话互不覆盖），不写到客户项目；完成后只清理自己的 `.work/<task-id>/`
- **不把客户项目代码上传到任何远端**（GitHub / GitLab / Gitee / 内部 Git 服务器 / 网盘 / 对象存储 / paste 服务）
- **不替用户做备份决策**：备份与版本控制完全由用户自己负责，skill 只告知待改清单并提醒"请自行备份"，不执行任何备份动作
- **回滚由用户主导**：只提示回滚命令，不代为执行任何 git 写命令

## 8. WorkBuddy 沙箱下的 .work/ 清理限制 与 并发行为

### 8.1 沙箱清理限制

- **现象**：在 WorkBuddy sandbox 内执行 `shutil.rmtree('.work/<task-id>')` 会被 safe-delete 拦截，报错 `windows-sandbox-recycle-bin-unavailable`（沙箱内回收站不可用，safe-delete fail-closed 拒绝删除）
- **影响范围**：仅影响 `.work/` 清理步骤，**不影响客户项目安全**（`.work/` 在 skill 目录下，不在客户项目内）
- **为什么不阻塞**：产物只在各自 `.work/<task-id>/` 内且写盘为原子替换，残留不会污染任何会话；`extract_skeleton.py` 启动时自动删除 mtime 超过 **14 天**的 `task-*` 目录与旧版散文件，垃圾不积累
- **如需立即清理**：① 在 Bash 工具中授权命令（escalation）后执行清理命令；② 或提示用户手动删除该 `.work/<task-id>/` 目录

### 8.2 并发行为（v4.0 起任务级隔离）

- **历史 bug**：v4.0 早期版本中间产物固定写在 `.work/skeleton.json` 等共享路径且裸覆盖写，多个并行会话（哪怕分析不同项目）互相覆盖对方的 skeleton.json / batch.txt / chunks.json——因为 `.work` 锚定 skill 自身目录，所有会话解析出同一条绝对路径。
- **现机制**：
  - **任务级隔离**：三个脚本均要求必填参数 `--task-id`，产物落盘 `.work/<task-id>/`，缺参或非法（只允许 `[A-Za-z0-9_-]`，≤64 字符，防路径逃逸）直接报错退出。
  - **原子写**：写盘一律"同目录临时文件 + `os.replace`"，并行读者不会读到半截文件。
  - **交叉污染保险丝**：skeleton.json 记录 `project_root`，`extract_skeleton.py` 写入前与 `fetch_sources.py --from-skeleton` 读取时校验其与 `--root` 一致，不一致拒绝执行（防 task-id 被跨项目复用导致拿 A 项目清单注释 B 项目）。
  - **陈旧清扫**：`extract_skeleton.py` 启动时删除 `.work/` 下 mtime 超 14 天的 `task-*` 目录与旧版散文件（活跃任务不可能活 14 天，不会误删并行会话）。
- **仍需遵守的纪律**：收尾清理**只删自己的 `.work/<task-id>/`**，绝不删整个 `.work/`（整删会端掉并行会话正在使用的任务目录）；task-id 在同一次任务全程保持一致，绝不复用其他会话的 task-id。

## 9. quick_start_files 启发式限制

skeleton.json 的 `quick_start_files` 字段基于 dependency_links 自动算出"快速上手 3 文件"，有以下启发式限制：

- **入口识别依赖命名特征**：算法优先选名字含 Controller/Router/Main/App/Index 等的文件作为入口。若项目用非主流命名（如入口叫 `BizFacade`、`Action`、`View`、`Routes`），可能漏选；退化为入度=0 时可能误选 Impl 等实现类（Spring 等框架里 Controller 依赖接口而非 Impl，静态分析建不出 Controller→Impl 边，Impl 入度=0 是假象）
- **中间节点选入口直接依赖里入度最高的**：可能选到枚举/DTO 等被广泛引用的底层类，而非 Service 等业务中间层。LLM 在 STUDY_CHECKLIST 第 0 步里可补充语义说明
- **核心/补充选全局入度排序**：可能是工具类/常量类/枚举而非业务核心。LLM 应结合 `reason` 字段判断
- **依赖 dependency_links 的准确性**：§2 列出的依赖边限制（多态/接口/wildcard import/动态分发）都会影响 quick_start_files 的质量

算法是数据驱动的近似，不保证完美——但比 LLM 凭感觉写阅读路径更可靠。LLM 拿到 quick_start_files 后应结合项目语义在 STUDY_CHECKLIST 第 0 步（主链路速览 / 路线骨架索引）里组织叙述，而非机械照搬。

## 10. 注释验收（verify_annotations.py v4.1 启发式）

### 10.1 逻辑零改动比对（compare）

- **字符串字面量保留参与比对**：`compare` 剥离注释、保留字符串内容，因此 SQL / URL / 报错文案 / 常量等字符串内容改动（包括同长度改动）会被判为逻辑改动
- **Python docstring 例外**：模块/类/函数体首条字符串表达式按 Python 语义视为 docstring，比对时忽略其文案变化；其他语言的 docstring / Javadoc 是注释，按注释剥离
- **注释符按语言区分**：`//` 与 `/* */` 只对 C 系/类 C 语言生效（Java/Kotlin/JS/TS/Go/Rust/C/C++/C#/PHP/Swift）；Python/Lua/Ruby 的 `//` 是整除运算符，不会被当注释
- **已知词法边界**：Java text block、JS 正则字面量、Rust raw string、Lua `--[[ ]]` 跨行块注释未做完整词法处理；极端写法可能误判，按“宁严勿松 + 人工复核”处理

### 10.2 密度统计（启发式）

密度三门槛（函数级 100% / 关键逻辑行 ≥90% / 注释-代码比 ≥0.8，单文件判定）用**启发式**统计，非编译级精确：

- **函数头识别靠正则**：Java/C# 依赖可见性修饰词（public/private/protected…）识别方法与构造器；JS/TS 依赖 function/箭头函数/方法形态；Python/Go/Rust/Swift/Ruby/PHP 有专属模式。无修饰词的 C 风格函数、宏生成的方法可能漏识别——漏识别 = 少要求，不会误伤
- **关键逻辑行靠特征匹配**：控制流关键字（if/for/while/switch/case/try/catch/except/throw/raise）、方法调用形态 `\w+(`、自增自减、赋值/字段声明都算关键行。豁免：日志行（log/logger/console/print…）、import/package/include、纯转发（`this.x = x` / `return this.name`）、以 `.` 开头的链式调用中间行、跨行调用参数片段（括号深度 > 0 且无 `{`）、简单 break/continue、注解行
- **比值口径**：注释行只数"纯注释行"（行尾注释计入覆盖、不计入比值——宁严勿松）；代码行含 import/注解行，纯标点行（`}`、`});`）不计；docstring/字符串不算注释行
- **覆盖判定**：注释必须"贴着"关键行（本行行尾，或上方连续的非代码区），隔着代码行的注释不算覆盖
- **宁严勿松**：启发式的误差方向是"多报未覆盖"而不是"漏报"——误报的 FAIL 由 LLM 对照 comment-style-guide.md §3.1 豁免清单复核放行（进度报告说明理由），漏报才是事故
- **接口/枚举文件**：接口方法声明与带参枚举常量也会被当作关键行/函数头要求注释，这与 v4.1 逐行密度要求一致（Mall-Order 的 OrderService/OrderStatus 样例均达标）
- **字符串内 `//` `#` 不误判**：注释掩码用"剥离字符串的保留注释版 vs 全剥离版"逐行差分得出，URL（`https://...`）等字符串内容不会被当成注释
