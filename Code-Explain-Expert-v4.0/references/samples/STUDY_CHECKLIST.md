# 📚 PeakPoint（峰点）逐文件精读清单（STUDY_CHECKLIST）

> 本清单覆盖项目**全部 75 个源文件**（73 个 Java + 2 个 Lua），自带第 0 步全局认知（项目一句话 + 核心概念表 + 主链路 + 项目字典表），无需另读导航文档；所有源码已带逐行意图级注释，直接打开即读。
> 分工定位：本清单是项目唯一的导航与进度文档——第 0 步讲全局与机制，第 1–7 步管逐文件精读与进度。
> 说明来源：功能说明基于骨架静态分析（出入度/依赖边）+ 类头注释推断，以源码类注释为最终准。

---

## 一、使用说明

### 1.1 四层分级表

| 标记 | 层级 | 判据 | 读法 | 单文件耗时 |
|---|---|---|---|---|
| ⭐⭐ | 必读·核心 | 含核心业务逻辑/并发机制（秒杀编排、缓存模板、MQ 消费、状态计算） | 逐行精读 + 对照第 0 步核心概念表 | 30–60 分钟 |
| ⭐ | 必读 | 入口/契约/机制文件（Controller、拦截器、配置中心、Lua、分布式锁） | 逐行精读 | 15–30 分钟 |
| · | 选读 | 含业务逻辑但非核心（辅助 Service、工具类、上传） | 读类头注释 + 关键方法 | 5–15 分钟 |
| ○ | 薄文件 | 方法名自解释（PO/DTO/Mapper 接口/空壳实现/常量类） | 读类注释一句话 | 1–3 分钟 |

### 1.2 勾选规则

- 每读完一个文件把 `[ ]` 改成 `[x]`——**全量覆盖是本清单的核心承诺**，读完 75 个即通读全项目。
- 路径约定：均相对项目根目录，`src/main/java/com/hmdp/` 下文简写为 `…/`（表格与清单里为可点击的完整路径）。
- ⭐⭐ 文件读完必须能答对当步自检题，答不出回炉重读。

### 1.3 时间估算总表

| 步骤 | 模块 | 文件数 | ⭐⭐ | ⭐ | · | ○ | 估算耗时 |
|---|---|---|---|---|---|---|---|
| 第 0 步 | 全局认知（纯文档） | 0 | — | — | — | — | 1.5 小时 |
| 第 1 步 | 公共契约层 | 6 | 0 | 1 | 0 | 5 | 0.5 小时 |
| 第 2 步 | 登录与会话 | 11 | 1 | 8 | 0 | 2 | 2.5 小时 |
| 第 3 步 | 缓存工具箱 | 10 | 1 | 5 | 2 | 2 | 2.5 小时 |
| 第 4 步 | 商铺查询与 GEO | 10 | 1 | 1 | 2 | 6 | 2 小时 |
| 第 5 步 | 优惠券秒杀 | 17 | 2 | 4 | 1 | 10 | 4.5 小时 |
| 第 6 步 | 博客与社交互动 | 15 | 0 | 4 | 0 | 11 | 2.5 小时 |
| 第 7 步 | 支撑功能 | 6 | 0 | 0 | 3 | 3 | 1 小时 |
| **合计** | | **75** | **5** | **23** | **8** | **39** | **≈ 17 小时** |

### 1.4 七步路线骨架索引（本清单压缩为 7 步）

| 步 | 目标 | 对应本清单小节 |
|---|---|---|
| 0 | 建立全局心智：项目是什么、10 个核心概念、3 条主链路、Redis key 字典 | 第 0 步 §0.1–0.4 |
| 1 | 认清"营业用纸"：统一返回、DTO、常量表 | 第 1 步 |
| 2 | 吃透登录会话：token + Redis Hash + 双层拦截器 + ThreadLocal | 第 2 步 |
| 3 | 吃透缓存工具箱：穿透/击穿/互斥锁/逻辑过期/全局 ID/分布式锁 | 第 3 步 |
| 4 | 吃透商铺查询：缓存落地、先库后删、GEO 附近搜 | 第 4 步 |
| 5 | 吃透秒杀全链路：Lua 原子校验 → MQ 异步 → 死信兜底 → 幂等落库 | 第 5 步 |
| 6 | 吃透社交互动：点赞 ZSet、关注 Set、Feed 推拉、滚动分页 | 第 6 步 |
| 7 | 收尾支撑：用户详情、图片上传、密码加密 | 第 7 步 |

---

## 第 0 步：全局认知（纯文档，零代码门槛）

### 0.1 项目一句话

**PeakPoint（峰点）是一个本地生活点评 + 优惠券秒杀后端**：Spring Boot + MyBatis-Plus + Redis + RabbitMQ，跑通"商铺查询、登录会话、缓存三件套、秒杀下单、点赞关注 Feed"主流程；它不是一个 CRUD 练习，而是一套把 Redis 高并发用法落到可运行代码里的"Redis 沙盘"。

- 技术栈：Java / Spring Boot 2.3.12 / MyBatis-Plus 3.4.3 / MySQL / Redis / RabbitMQ / Redisson / hutool
- 反复出现的术语：缓存穿透、缓存击穿、逻辑过期、一人一单、Lua 原子脚本、死信队列、Feed 推拉、ThreadLocal。

### 0.2 核心概念表

| 概念 | 一句话（是什么） | 本项目落点 |
|---|---|---|
| 缓存穿透 | 查一个数据库里也不存在的 key，请求每次打到 DB | `CacheClient#queryWithPassThrough`（第 3 步） |
| 缓存击穿 / 逻辑过期 | 热点 key 过期瞬间大量请求并发回源；本项目用"值里带过期时间 + 异步重建"规避 | `CacheClient#queryWithLogicalExpire` + `RedisData`（第 3 步） |
| 分布式锁 | 多实例互斥；setnx 抢锁，释放时用 Lua 原子校验线程标识 | `SimpleRedisLock` + `unlock.lua`（第 3 步） |
| Lua 原子脚本 | 把"查库存 → 判一人一单 → 扣库存 → 记名单"交给 Redis 单线程一次执行 | `seckill.lua`（第 5 步） |
| 一人一单 | 同一用户对同一秒杀券只能下一单，用 Set 记录已下单用户 | `seckill:order:` + `seckill.lua`（第 5 步） |
| 秒杀异步下单 / 死信兜底 | 资格校验通过后发 MQ，消费端落库削峰；TTL 到期转死信兜底 | `VoucherOrderServiceImpl` → `SeckillVoucherListener` + `QueueConfig`（第 5 步） |
| 登录会话 | 随机 token 作 key，Redis Hash 存 UserDTO，ThreadLocal 传递当前用户 | `UserServiceImpl` + 两层拦截器（第 2 步） |
| 点赞 ZSet / 关注 Set | 点赞按时间戳排序用 ZSet；关注关系用 Set 交集算共同关注 | `BlogServiceImpl` / `FollowServiceImpl`（第 6 步） |
| Feed 推拉 / 滚动分页 | 发笔记写粉丝收件箱（推）或读时聚合（拉），用 max/offset 游标滚动分页 | `BlogServiceImpl`（第 6 步） |
| GEO 附近商铺 | Redis GEO 存坐标，按半径查商铺 id 再用 `ORDER BY FIELD` 回表保序 | `ShopServiceImpl#queryShopByType`（第 4 步） |

### 0.3 主链路速览（1–3 条，每条 ≤ 8 站）

**主链路：秒杀下单**
① `VoucherOrderController#seckillVoucher`（收单）→ ② `VoucherOrderServiceImpl`（@PostConstruct 预热 + Lua 校验资格）→ ③ `seckill.lua`（库存/一人一单原子判定）→ ④ RabbitMQ `seckill.queue`（异步解耦）→ ⑤ `SeckillVoucherListener`（事务内幂等查重 + 落库 + 条件扣减）→ ⑥ `tb_voucher_order`（终态）

**主链路：登录会话**
① `UserController#login` → ② `UserServiceImpl#login`（随机 token + Hash 写 Redis）→ ③ `RefreshTokenInterceptor`（每次请求续期 30 分钟）→ ④ `LoginInterceptor`（ThreadLocal 无用户则 401）→ ⑤ `UserHolder`（ThreadLocal 当前用户）

**主链路：缓存查询**
① `ShopController#queryById` → ② `ShopServiceImpl#queryById`（逻辑过期）→ ③ `CacheClient#queryWithLogicalExpire`（未命中抢互斥锁 + 线程池重建）→ ④ `RedisData`（expireTime + data）→ ⑤ `tb_shop`（回源）

### 0.4 项目字典表（Redis key 一览）

| key 前缀 | 结构 | TTL | 写入 → 读取 |
|---|---|---|---|
| `login:code:` | String（验证码） | 2 分钟 | `UserServiceImpl#sendCode` → `login` |
| `login:token:` | Hash（UserDTO） | 30 分钟 | `UserServiceImpl#login` → `RefreshTokenInterceptor` |
| `cache:shop:` | String（JSON） | 30 分钟 | `CacheClient` 写入 → `ShopServiceImpl#queryById` |
| `cache:shopType:` | String（JSON List） | 30 分钟 | `ShopTypeServiceImpl#querySort` |
| `lock:shop:` | String（线程标识） | 10 秒 | `SimpleRedisLock#tryLock` → `unlock.lua` |
| `seckill:stock:` | String（库存） | 无（预热） | `VoucherOrderServiceImpl` 预热 → `seckill.lua` 扣减 |
| `seckill:order:` | Set（用户 id） | 无 | `seckill.lua` 一人一单判定 |
| `blog:liked:` | ZSet（用户 id + 时间戳） | 无 | `BlogServiceImpl` 点赞 / 取消 / 点赞榜 |
| `feed:` | ZSet（blogId + 时间戳） | 无 | `BlogServiceImpl` 推模式写粉丝收件箱 |
| `follows:` | Set（关注者 id） | 无 | `FollowServiceImpl` 关注 / 共同关注 |
| `sign:` | BitMap（按月） | 无 | `UserServiceImpl` 签到 / 连续签到 |
| `shop:geo:` | GEO（商铺坐标） | 无 | `ShopServiceImpl#queryShopByType` 附近商铺 |

**自检题**：
1. 缓存穿透和缓存击穿的区别是什么？分别对应本项目哪两个方法？
2. 秒杀请求从进入 Controller 到订单落库，一共经过哪 5 站？
3. `login:token:` 和 `seckill:stock:` 分别是什么数据结构、谁写入谁读取？
4. 逻辑过期方案未命中为什么不查库？谁负责预热？

---

## 第 1 步：公共契约层（6 文件，0.5 小时）

先认识全项目的"通用语言"，后面每一步都会反复用到。

- [ ] ○ [src/main/java/com/hmdp/dto/Result.java](src/main/java/com/hmdp/dto/Result.java) — 统一响应壳：success/errorMsg/data/total 四字段 + 4 个静态工厂，全项目入度最高的类
- [ ] ○ [src/main/java/com/hmdp/dto/UserDTO.java](src/main/java/com/hmdp/dto/UserDTO.java) — 脱敏用户 DTO：只含 id/nickName/icon，Redis 会话与 ThreadLocal 里的用户形态
- [ ] ○ [src/main/java/com/hmdp/dto/LoginFormDTO.java](src/main/java/com/hmdp/dto/LoginFormDTO.java) — 登录入参：phone/code/password 三字段
- [ ] ○ [src/main/java/com/hmdp/dto/ScrollResult.java](src/main/java/com/hmdp/dto/ScrollResult.java) — Feed 滚动分页返回壳：list + minTime 游标 + offset 偏移
- [ ] ⭐ [src/main/java/com/hmdp/utils/RedisConstants.java](src/main/java/com/hmdp/utils/RedisConstants.java) — 全项目 Redis key 前缀与 TTL 总表，读代码的"字典"
- [ ] ○ [src/main/java/com/hmdp/utils/SystemConstants.java](src/main/java/com/hmdp/utils/SystemConstants.java) — 分页大小/上传目录/昵称前缀等系统常量

**自检题**：
1. 前端如何判断一个接口成功还是失败？HTTP 状态码参与判断吗？
2. 为什么存 Redis 会话的是 UserDTO 而不是 User 实体？

---

## 第 2 步：登录与会话（11 文件，2.5 小时）

吃透"token + Redis Hash + 双层拦截器 + ThreadLocal"四件套。

- [ ] ⭐ [src/main/java/com/hmdp/HmDianPingApplication.java](src/main/java/com/hmdp/HmDianPingApplication.java) — 启动类：@MapperScan 扫 mapper、@EnableRabbit 开 MQ、exposeProxy=true 暴露 AopContext 代理
- [ ] ⭐ [src/main/java/com/hmdp/utils/UserHolder.java](src/main/java/com/hmdp/utils/UserHolder.java) — ThreadLocal 工具：当前登录用户的存/取/删，全项目"我是谁"的唯一来源
- [ ] ⭐ [src/main/java/com/hmdp/interceptor/RefreshTokenInterceptor.java](src/main/java/com/hmdp/interceptor/RefreshTokenInterceptor.java) — 第一层拦截器：取 token → 查 Redis → 装 ThreadLocal → 刷新 30min 有效期，永远放行
- [ ] ⭐ [src/main/java/com/hmdp/interceptor/LoginInterceptor.java](src/main/java/com/hmdp/interceptor/LoginInterceptor.java) — 第二层拦截器：ThreadLocal 无用户则 401，只做守门
- [ ] ⭐ [src/main/java/com/hmdp/config/MvcConfig.java](src/main/java/com/hmdp/config/MvcConfig.java) — 注册双层拦截器并排序（order 0→1），白名单决定游客可访问路径
- [ ] ⭐⭐ [src/main/java/com/hmdp/service/impl/UserServiceImpl.java](src/main/java/com/hmdp/service/impl/UserServiceImpl.java) — 发码/登录/注册/BitMap 签到：登录用随机 token + BeanUtil 转 Hash 写 Redis；签到用 SETBIT，连续签到用位运算
- [ ] ⭐ [src/main/java/com/hmdp/controller/UserController.java](src/main/java/com/hmdp/controller/UserController.java) — /user/code、/user/login、/user/me、/user/sign 等入口收单
- [ ] ⭐ [src/main/java/com/hmdp/service/IUserService.java](src/main/java/com/hmdp/service/IUserService.java) — 接口：sendCode/login/sign/signCount 四契约（岗位说明书）
- [ ] ⭐ [src/main/java/com/hmdp/config/WebExceptionAdvice.java](src/main/java/com/hmdp/config/WebExceptionAdvice.java) — 全局异常兜底：RuntimeException 统一转 Result.fail，堆栈不见用户
- [ ] ○ [src/main/java/com/hmdp/entity/User.java](src/main/java/com/hmdp/entity/User.java) — PO：tb_user 表映射（phone/password/nickName/icon）
- [ ] ○ [src/main/java/com/hmdp/mapper/UserMapper.java](src/main/java/com/hmdp/mapper/UserMapper.java) — Mapper：继承 BaseMapper 白嫖 CRUD

**自检题**：
1. 为什么拦截器要拆两层？只留 LoginInterceptor 会丢什么能力？
2. `afterCompletion` 里不调 `UserHolder.removeUser()` 会出什么事？
3. 登录成功后 Redis 里的 Hash 有哪几个 field？30 分钟从什么时候开始倒数？
4. `signCount` 里 `(num & 1)` 和 `num >>>= 1` 合起来在干什么？

---

## 第 3 步：缓存工具箱（10 文件，2.5 小时）

本项目的"公共底座"，第 4、5 步的代码全部踩在它们肩膀上。

- [ ] ⭐⭐ [src/main/java/com/hmdp/utils/CacheClient.java](src/main/java/com/hmdp/utils/CacheClient.java) — 缓存三模板：穿透（空值缓存）/ 逻辑过期（独立线程池+互斥锁重建）/ 通用 set；泛型 + Function 回调的模板方法
- [ ] ⭐ [src/main/java/com/hmdp/utils/RedisData.java](src/main/java/com/hmdp/utils/RedisData.java) — 逻辑过期包装壳：expireTime + data，业务实体不变脏
- [ ] ⭐ [src/main/java/com/hmdp/utils/RedisIdWorker.java](src/main/java/com/hmdp/utils/RedisIdWorker.java) — 全局 ID：时间戳<<32 | Redis INCR 序列（按天分 key 防溢出）
- [ ] ⭐ [src/main/java/com/hmdp/utils/SimpleRedisLock.java](src/main/java/com/hmdp/utils/SimpleRedisLock.java) — 手写分布式锁：setnx 抢锁 + Lua 校验线程标识释放（防误删他人锁）
- [ ] ⭐ [src/main/resources/unlock.lua](src/main/resources/unlock.lua) — 锁释放原子脚本：GET 比对标识一致才 DEL（文件名与 SimpleRedisLock 引用的 `unlock.lua` 一致）
- [ ] ⭐ [src/main/java/com/hmdp/utils/ILock.java](src/main/java/com/hmdp/utils/ILock.java) — 锁接口：tryLock/delLock 两契约
- [ ] · [src/main/java/com/hmdp/config/RedissonConfig.java](src/main/java/com/hmdp/config/RedissonConfig.java) — Redisson 客户端声明（本项目备胎，未实际使用其锁）
- [ ] · [src/main/java/com/hmdp/config/MybatisConfig.java](src/main/java/com/hmdp/config/MybatisConfig.java) — MyBatis-Plus 分页插件注册
- [ ] ○ [src/main/java/com/hmdp/utils/RegexPatterns.java](src/main/java/com/hmdp/utils/RegexPatterns.java) — 手机号/邮箱/验证码正则常量
- [ ] ○ [src/main/java/com/hmdp/utils/RegexUtils.java](src/main/java/com/hmdp/utils/RegexUtils.java) — 正则校验工具（isPhoneInvalid 等）

**自检题**：
1. `queryWithPassThrough` 里 `json != null` 但 `isNotBlank` 为 false 时返回 null——这一步防的是什么？
2. 逻辑过期方案为什么未命中不查库？谁负责预热？
3. `SimpleRedisLock` 的 `ID_PREFIX`（UUID）解决什么问题？只用 `Thread.currentThread().getId()` 会怎样？
4. RedisIdWorker 的序列号为什么按天分 key 而不是用一个 key 一路自增？

---

## 第 4 步：商铺查询与 GEO（10 文件，2 小时）

- [ ] ⭐⭐ [src/main/java/com/hmdp/service/impl/ShopServiceImpl.java](src/main/java/com/hmdp/service/impl/ShopServiceImpl.java) — 缓存查询落地（逻辑过期）/ 先库后删更新（@Transactional）/ GEO 半径 5000m + order by field 保序回查
- [ ] ⭐ [src/main/java/com/hmdp/controller/ShopController.java](src/main/java/com/hmdp/controller/ShopController.java) — /shop/{id}、/shop/of/type（带可选坐标 x/y）、/shop/of/name 模糊分页
- [ ] · [src/main/java/com/hmdp/service/impl/ShopTypeServiceImpl.java](src/main/java/com/hmdp/service/impl/ShopTypeServiceImpl.java) — 分类 List 缓存：命中直接拆 JSON，未命中查库逐个 rightPush（尾部保留旧版注释实现）
- [ ] · [src/main/java/com/hmdp/controller/ShopTypeController.java](src/main/java/com/hmdp/controller/ShopTypeController.java) — /shop-type/list 入口
- [ ] ○ [src/main/java/com/hmdp/entity/Shop.java](src/main/java/com/hmdp/entity/Shop.java) — PO：tb_shop 表（含经纬度 x/y；distance 为 @TableField(exist=false) 展示字段）
- [ ] ○ [src/main/java/com/hmdp/entity/ShopType.java](src/main/java/com/hmdp/entity/ShopType.java) — PO：tb_shop_type 表（createTime/updateTime 带 @JsonIgnore）
- [ ] ○ [src/main/java/com/hmdp/mapper/ShopMapper.java](src/main/java/com/hmdp/mapper/ShopMapper.java) — Mapper：空接口
- [ ] ○ [src/main/java/com/hmdp/mapper/ShopTypeMapper.java](src/main/java/com/hmdp/mapper/ShopTypeMapper.java) — Mapper：空接口
- [ ] ○ [src/main/java/com/hmdp/service/IShopService.java](src/main/java/com/hmdp/service/IShopService.java) — 接口：queryById/update/queryShopByType 契约
- [ ] ○ [src/main/java/com/hmdp/service/IShopTypeService.java](src/main/java/com/hmdp/service/IShopTypeService.java) — 接口：querySort 契约

**自检题**：
1. `update` 为什么先改库再删缓存？顺序反了会出什么脏数据窗口？
2. GEO 查到的 shopId 列表为什么要用 `ORDER BY FIELD(id,...)` 回查？
3. `saveShop2Redis` 在什么场景被调用？它是谁的前置条件？

---

## 第 5 步：优惠券秒杀（17 源文件 + 1 个 Mapper XML，4.5 小时）⭐⭐ 全项目含金量最高

按"发券 → 校验 → 发消息 → 消费落库"的顺序读，Lua 脚本放中间对照。

- [ ] ○ [src/main/java/com/hmdp/entity/Voucher.java](src/main/java/com/hmdp/entity/Voucher.java) — PO：tb_voucher 表（stock/beginTime/endTime 为 exist=false，真实值在秒杀表）
- [ ] ○ [src/main/java/com/hmdp/entity/SeckillVoucher.java](src/main/java/com/hmdp/entity/SeckillVoucher.java) — PO：tb_seckill_voucher 表（voucherId 为 IdType.INPUT 主键，与券一对一）
- [ ] ○ [src/main/java/com/hmdp/entity/VoucherOrder.java](src/main/java/com/hmdp/entity/VoucherOrder.java) — PO：tb_voucher_order 表（id 为 IdType.INPUT——订单号由 RedisIdWorker 生成）
- [ ] ○ [src/main/java/com/hmdp/mapper/VoucherMapper.java](src/main/java/com/hmdp/mapper/VoucherMapper.java) — Mapper：唯一手写方法 queryVoucherOfShop（SQL 在 XML）
- [ ] ○ [src/main/resources/mapper/VoucherMapper.xml](src/main/resources/mapper/VoucherMapper.xml) — SQL：LEFT JOIN 秒杀表带出库存/起止时间
- [ ] ○ [src/main/java/com/hmdp/mapper/SeckillVoucherMapper.java](src/main/java/com/hmdp/mapper/SeckillVoucherMapper.java) — Mapper：空接口
- [ ] ○ [src/main/java/com/hmdp/mapper/VoucherOrderMapper.java](src/main/java/com/hmdp/mapper/VoucherOrderMapper.java) — Mapper：空接口
- [ ] ○ [src/main/java/com/hmdp/service/IVoucherService.java](src/main/java/com/hmdp/service/IVoucherService.java) — 接口：queryVoucherOfShop / addSeckillVoucher
- [ ] ○ [src/main/java/com/hmdp/service/ISeckillVoucherService.java](src/main/java/com/hmdp/service/ISeckillVoucherService.java) — 接口：空（继承 IService）
- [ ] ○ [src/main/java/com/hmdp/service/IVoucherOrderService.java](src/main/java/com/hmdp/service/IVoucherOrderService.java) — 接口：seckillVoucher 契约
- [ ] · [src/main/java/com/hmdp/service/impl/VoucherServiceImpl.java](src/main/java/com/hmdp/service/impl/VoucherServiceImpl.java) — 新增秒杀券：双表落库（@Transactional）+ Redis 库存预热
- [ ] ○ [src/main/java/com/hmdp/service/impl/SeckillVoucherServiceImpl.java](src/main/java/com/hmdp/service/impl/SeckillVoucherServiceImpl.java) — 空壳实现
- [ ] ⭐ [src/main/java/com/hmdp/controller/VoucherController.java](src/main/java/com/hmdp/controller/VoucherController.java) — /voucher 新增普通券、/voucher/seckill 新增秒杀券、/voucher/list/{shopId} 查券
- [ ] ⭐ [src/main/java/com/hmdp/controller/VoucherOrderController.java](src/main/java/com/hmdp/controller/VoucherOrderController.java) — /voucher-order/seckill/{id} 秒杀下单唯一入口
- [ ] ⭐⭐ [src/main/java/com/hmdp/service/impl/VoucherOrderServiceImpl.java](src/main/java/com/hmdp/service/impl/VoucherOrderServiceImpl.java) — 秒杀总指挥：@PostConstruct 预热（setIfAbsent 防覆盖）→ Lua 原子校验（0/1/2/-1 码）→ 组装订单发 RabbitMQ
- [ ] ⭐ [src/main/java/com/hmdp/config/QueueConfig.java](src/main/java/com/hmdp/config/QueueConfig.java) — MQ 拓扑：X→QA（10s TTL + 死信路由 Y/YD）→ QD；Jackson JSON 转换器（JavaTimeModule）
- [ ] ⭐⭐ [src/main/java/com/hmdp/listener/SeckillVoucherListener.java](src/main/java/com/hmdp/listener/SeckillVoucherListener.java) — MQ 消费者：TransactionTemplate 事务内幂等查重 + 落库 + `stock>0` 条件扣减；basicAck/basicNack 手动确认
- [ ] ⭐ [src/main/resources/seckill.lua](src/main/resources/seckill.lua) — 秒杀原子裁判：库存判断→一人一单→扣库存→记名单（注意 L37 XADD 为原版残留，无人消费）

**自检题**：
1. 为什么资格校验必须放 Lua？Java 代码"查库存再扣库存"两步会发生什么竞态？
2. QA 队列的三个 arguments 分别是什么？一条消息在 QA 里滞留 10 秒后会去哪？
3. 消费端哪三道防线共同保证"不超卖、不重复"？每一道分别挡住哪类问题？
4. 预热为什么用 `setIfAbsent` 而不是 `set`？
5. Lua 返回 2 是什么含义？这个"名单"存在哪个 key 里？

---

## 第 6 步：博客与社交互动（15 文件，2.5 小时）

- [ ] ⭐ [src/main/java/com/hmdp/service/impl/BlogServiceImpl.java](src/main/java/com/hmdp/service/impl/BlogServiceImpl.java) — 笔记/点赞 ZSet（点赞人+时间戳）/ 点赞榜 Top5 / Feed 推模式（发笔记写粉丝收件箱）/ 滚动分页（max/offset 游标解析）
- [ ] ⭐ [src/main/java/com/hmdp/service/impl/FollowServiceImpl.java](src/main/java/com/hmdp/service/impl/FollowServiceImpl.java) — 关注 DB+Set 双写（先库后缓存）/ 共同关注 Set 交集
- [ ] ⭐ [src/main/java/com/hmdp/controller/BlogController.java](src/main/java/com/hmdp/controller/BlogController.java) — /blog 发笔记、/blog/like/{id} 点赞、/blog/of/follow Feed 流、/blog/hot 热榜
- [ ] ⭐ [src/main/java/com/hmdp/controller/FollowController.java](src/main/java/com/hmdp/controller/FollowController.java) — /follow/{id}/{isFollow} 关注取关、/follow/or/not 查询、/follow/common 共同关注
- [ ] ○ [src/main/java/com/hmdp/entity/Blog.java](src/main/java/com/hmdp/entity/Blog.java) — PO：tb_blog 表（icon/name/isLike 为 exist=false 展示字段）
- [ ] ○ [src/main/java/com/hmdp/entity/Follow.java](src/main/java/com/hmdp/entity/Follow.java) — PO：tb_follow 表（userId 关注者 + followUserId 被关注者）
- [ ] ○ [src/main/java/com/hmdp/entity/BlogComments.java](src/main/java/com/hmdp/entity/BlogComments.java) — PO：tb_blog_comments 表（parentId/answerId 支持楼中楼）
- [ ] ○ [src/main/java/com/hmdp/mapper/BlogMapper.java](src/main/java/com/hmdp/mapper/BlogMapper.java) — Mapper：空接口
- [ ] ○ [src/main/java/com/hmdp/mapper/FollowMapper.java](src/main/java/com/hmdp/mapper/FollowMapper.java) — Mapper：空接口
- [ ] ○ [src/main/java/com/hmdp/mapper/BlogCommentsMapper.java](src/main/java/com/hmdp/mapper/BlogCommentsMapper.java) — Mapper：空接口
- [ ] ○ [src/main/java/com/hmdp/service/IBlogService.java](src/main/java/com/hmdp/service/IBlogService.java) — 接口：6 个博客方法契约（注意 quert 拼写）
- [ ] ○ [src/main/java/com/hmdp/service/IFollowService.java](src/main/java/com/hmdp/service/IFollowService.java) — 接口：follow/isFollow/followCommons
- [ ] ○ [src/main/java/com/hmdp/service/IBlogCommentsService.java](src/main/java/com/hmdp/service/IBlogCommentsService.java) — 接口：空（继承 IService）
- [ ] ○ [src/main/java/com/hmdp/service/impl/BlogCommentsServiceImpl.java](src/main/java/com/hmdp/service/impl/BlogCommentsServiceImpl.java) — 空壳实现（评论功能预留）
- [ ] ○ [src/main/java/com/hmdp/controller/BlogCommentsController.java](src/main/java/com/hmdp/controller/BlogCommentsController.java) — 空壳控制器（预留）

**自检题**：
1. 点赞为什么用 ZSet 而不是 Set？score 存的是什么？
2. 取消点赞的"先减数据库再删 ZSet"与商铺更新的"先库后删"思路一致吗？两处都成功才一致的保证在哪？
3. Feed 滚动分页的 `offset` 什么情况下会大于 1？它解决什么错位问题？
4. 共同关注为什么能用一次 SINTER 算完？DB 里能这样算吗（要写什么 SQL）？

---

## 第 7 步：支撑功能（6 文件，1 小时）

- [ ] · [src/main/java/com/hmdp/controller/UploadController.java](src/main/java/com/hmdp/controller/UploadController.java) — 图片上传（UUID+hash 两级目录）/ 删除接口防路径穿越（前缀校验 + normalize 比对）
- [ ] · [src/main/java/com/hmdp/service/impl/UserInfoServiceImpl.java](src/main/java/com/hmdp/service/impl/UserInfoServiceImpl.java) — 空壳实现（用户详情）
- [ ] · [src/main/java/com/hmdp/utils/PasswordEncoder.java](src/main/java/com/hmdp/utils/PasswordEncoder.java) — MD5+随机盐加密工具（本项目当前未使用，备用）
- [ ] ○ [src/main/java/com/hmdp/entity/UserInfo.java](src/main/java/com/hmdp/entity/UserInfo.java) — PO：tb_user_info 表（城市/介绍/粉丝数/积分等）
- [ ] ○ [src/main/java/com/hmdp/mapper/UserInfoMapper.java](src/main/java/com/hmdp/mapper/UserInfoMapper.java) — Mapper：空接口
- [ ] ○ [src/main/java/com/hmdp/service/IUserInfoService.java](src/main/java/com/hmdp/service/IUserInfoService.java) — 接口：空（继承 IService）

**自检题**：
1. `deleteBlogImg` 防路径穿越用了哪两道校验？
2. `createNewFileName` 为什么用 hash 取两级目录而不是全塞一个目录？

---

## 附录 A：配置与数据文件（不计入 75 源文件，部署时用）

- [ ] · [src/main/resources/application.yaml](src/main/resources/application.yaml) — 8081 端口 / MySQL dingping 库 / Redis / RabbitMQ（**manual ACK 是手动确认的前提**，并发 5、prefetch 10）
- [ ] · [src/main/resources/db/hmdp.sql](src/main/resources/db/hmdp.sql) — 建库脚本：11 张表 + 测试数据（约 1284 行）
- [ ] · [pom.xml](pom.xml) — Spring Boot 2.3.12 + MyBatis-Plus 3.4.3 + Redisson 3.13.6 + starter-amqp + hutool

## 附录 B：全量文件核对表（75/75）

<details><summary><b>📋 点开核对：你的阅读进度覆盖了全部文件吗</b>（点击展开）</summary>

| # | 文件 | 步 |
|---|---|---|
| 1 | HmDianPingApplication.java | 2 |
| 2 | config/MvcConfig.java | 2 |
| 3 | config/MybatisConfig.java | 3 |
| 4 | config/QueueConfig.java | 5 |
| 5 | config/RedissonConfig.java | 3 |
| 6 | config/WebExceptionAdvice.java | 2 |
| 7 | controller/BlogCommentsController.java | 6 |
| 8 | controller/BlogController.java | 6 |
| 9 | controller/FollowController.java | 6 |
| 10 | controller/ShopController.java | 4 |
| 11 | controller/ShopTypeController.java | 4 |
| 12 | controller/UploadController.java | 7 |
| 13 | controller/UserController.java | 2 |
| 14 | controller/VoucherController.java | 5 |
| 15 | controller/VoucherOrderController.java | 5 |
| 16 | dto/LoginFormDTO.java | 1 |
| 17 | dto/Result.java | 1 |
| 18 | dto/ScrollResult.java | 1 |
| 19 | dto/UserDTO.java | 1 |
| 20 | entity/Blog.java | 6 |
| 21 | entity/BlogComments.java | 6 |
| 22 | entity/Follow.java | 6 |
| 23 | entity/SeckillVoucher.java | 5 |
| 24 | entity/Shop.java | 4 |
| 25 | entity/ShopType.java | 4 |
| 26 | entity/User.java | 2 |
| 27 | entity/UserInfo.java | 7 |
| 28 | entity/Voucher.java | 5 |
| 29 | entity/VoucherOrder.java | 5 |
| 30 | interceptor/LoginInterceptor.java | 2 |
| 31 | interceptor/RefreshTokenInterceptor.java | 2 |
| 32 | listener/SeckillVoucherListener.java | 5 |
| 33 | mapper/BlogCommentsMapper.java | 6 |
| 34 | mapper/BlogMapper.java | 6 |
| 35 | mapper/FollowMapper.java | 6 |
| 36 | mapper/SeckillVoucherMapper.java | 5 |
| 37 | mapper/ShopMapper.java | 4 |
| 38 | mapper/ShopTypeMapper.java | 4 |
| 39 | mapper/UserInfoMapper.java | 7 |
| 40 | mapper/UserMapper.java | 2 |
| 41 | mapper/VoucherMapper.java | 5 |
| 42 | mapper/VoucherOrderMapper.java | 5 |
| 43 | service/IBlogCommentsService.java | 6 |
| 44 | service/IBlogService.java | 6 |
| 45 | service/IFollowService.java | 6 |
| 46 | service/ISeckillVoucherService.java | 5 |
| 47 | service/IShopService.java | 4 |
| 48 | service/IShopTypeService.java | 4 |
| 49 | service/IUserInfoService.java | 7 |
| 50 | service/IUserService.java | 2 |
| 51 | service/IVoucherOrderService.java | 5 |
| 52 | service/IVoucherService.java | 5 |
| 53 | service/impl/BlogCommentsServiceImpl.java | 6 |
| 54 | service/impl/BlogServiceImpl.java | 6 |
| 55 | service/impl/FollowServiceImpl.java | 6 |
| 56 | service/impl/SeckillVoucherServiceImpl.java | 5 |
| 57 | service/impl/ShopServiceImpl.java | 4 |
| 58 | service/impl/ShopTypeServiceImpl.java | 4 |
| 59 | service/impl/UserInfoServiceImpl.java | 7 |
| 60 | service/impl/UserServiceImpl.java | 2 |
| 61 | service/impl/VoucherOrderServiceImpl.java | 5 |
| 62 | service/impl/VoucherServiceImpl.java | 5 |
| 63 | utils/CacheClient.java | 3 |
| 64 | utils/ILock.java | 3 |
| 65 | utils/PasswordEncoder.java | 7 |
| 66 | utils/RedisConstants.java | 1 |
| 67 | utils/RedisData.java | 3 |
| 68 | utils/RedisIdWorker.java | 3 |
| 69 | utils/RegexPatterns.java | 3 |
| 70 | utils/RegexUtils.java | 3 |
| 71 | utils/SimpleRedisLock.java | 3 |
| 72 | utils/SystemConstants.java | 1 |
| 73 | utils/UserHolder.java | 2 |
| 74 | resources/seckill.lua | 5 |
| 75 | resources/unlock.lua | 3 |

</details>

## 附录 C：三条精读路径（按目标选）

### 🚀 速览路径（面试前 3-4 天）

> 第 0 步（1.5h）→ 第 1 步（0.5h）→ 第 2 步只读 ⭐⭐ UserServiceImpl + 两拦截器（1.5h）→ 第 3 步只读 ⭐⭐ CacheClient + SimpleRedisLock + RedisIdWorker（2h）→ 第 5 步全读（4.5h，秒杀是面试重灾区）
> **合计 ≈ 10 小时**，覆盖全部 ⭐⭐ 与核心 ⭐，能撑住 80% 的项目深挖提问。

### 🛤️ 主线路径（7-8 天，推荐求职者走这条）

> 第 0→7 步全部 ⭐⭐ 与 ⭐ 逐行精读，· 选读按需，○ 薄文件快速翻过。
> **合计 ≈ 17 小时**，达成"每个机制能画图、能答自检题"。

### 🏔️ 全量路径（约 14 天，彻底吃透）

> 75 个文件全部按清单读完打勾 + 配置文件 + hmdp.sql 建表语句逐表看一遍字段设计 + JMeter 压测实验（超卖/一人一单验证）+ 三个改造练习（Redisson 看门狗替换 SimpleRedisLock / 延迟插件替换 TTL 死信 / 补全评论功能）。
> **合计 ≈ 31 小时**，产出：压测数据 + 三处改进，简历与面试叙事全部有据可依。
