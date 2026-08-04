# 工具层优化设计：索引、描述规范与闭世界接地

> 适用对象：内网事故排查 agent（agent loop + 工具：代码搜索 / 日志查询 / 数据库 /
> Confluence）。本文档交给 AI 直接实施。
> 总原则：**索引隐入工具、分开治理**——每个工具内部维护自己领域的索引与元数据，
> agent 在推理时跨工具组合；**契约按输出路径配置**——每一条能把文字送到用户眼前的
> 路径（排查结论 / 答疑文本 / 强制收尾）都必须完整经过语言、接地、引用三类契约。

---

## 1. Confluence 工具：一套索引服务双模

Confluence 工具同时服务两种场景：排查取证（查 runbook / 架构文档 / 事故复盘）和
日常答疑（查操作指南 / 历史文档）。设计为一份索引 + 元数据分治，工具保持意图中立。

### 1.1 工具接口（意图中立的检索原语）

```
confluence_search(query, space?, doc_type?, updated_after?)
confluence_read(page_id)
```

### 1.2 索引元数据（分治发生在这一层）

每个文档/分块携带：

| 字段 | 说明 |
|---|---|
| space | 所属空间 |
| doc_type | runbook / architecture / incident_review / guide / meeting_notes（按标题模式+space归属+标签规则自动分类） |
| owner_team | 归属团队 |
| updated_at | 最后更新时间 |
| url | 页面链接 |

排序对近期文档加权。排查态由 prompt 引导 agent 带 doc_type 过滤（runbook /
architecture / incident_review 优先）；答疑态全量检索。

### 1.3 新鲜度外显（必做）

- 工具返回的每条结果**必须带 updated_at 和 url**。
- system prompt 增加一条：引用文档时注明更新时间；超过一年的架构类文档作为线索
  使用，结论仍需实时证据确认。
- 答疑回答末尾附页面链接。

### 1.4 权限边界（合规必做）

索引通常以服务账号抓取，其可见范围大于普通提问者。检索结果返回前按提问者身份
过滤：

- 索引中每条记录存储其 space 与页面权限标识（restricted 标记 + 允许的组/人）。
- confluence_search 执行时携带提问者身份，结果集在工具层按权限过滤后再返回
  agent——过滤在工具执行器层完成，不依赖 prompt。
- 受限页面对无权限者的正确表现 = 不存在（不返回"有一篇但你无权看"）。
- 无法获取细粒度权限时的降级策略：索引仅收录全员可见 space，受限 space 整体
  不入索引。

### 1.5 分块与读取有界

- 索引按段落/标题分块，单块 ≤ 800 token；search 返回命中块摘要而非整页。
- confluence_read 默认返回页面前 N 段（约 2000 token）+ 目录结构，支持
  section 参数按标题读取指定段落——长页面永不整页灌入上下文。

### 1.6 验收门对文档的定性

Confluence 返回内容**进入引用语料**（结论中可引用），但**不满足运行时覆盖要求**
——根因的 verification 不因文档记载而标记为运行时确认级别。实现为验收门中一行
来源判断：文档来源的引用不计入 runtime evidence。

---

## 2. 代码索引：符号层 + 接缝层

设计目标：把"点式 grep 命中"升级为"整条业务链一次取回"。核心认知：业务链的
关节在框架接缝处（注解路由、MQ topic、RPC、ORM 映射），接缝处静态调用关系天然
断开，因此索引的重心是**把接缝显式索引出来，以字符串为连接键跨缝缝合**。

### 2.1 符号层

- 用 tree-sitter（或 universal-ctags 起步）提取：符号定义、引用、调用边。
- 边采用名字匹配精度即可：索引的角色是地图，agent 拿到骨架后会读关节处的真实
  代码，读的一步兜住精度（引用溯源门本就强制真实读取）。
- 存储：每仓库或全局一个 SQLite 文件，由代码工具自行治理。

```sql
CREATE TABLE symbol   (repo, path, line, name, kind);          -- kind: class/func/method
CREATE TABLE sym_edge (from_repo, from_path, from_line, to_name, edge);  -- edge: calls/refs/extends
```

### 2.2 接缝层（本设计的核心价值）

按框架编写小型提取器，产出字符串键控的接缝表：

| 接缝类型 | 提取来源 | 连接键 |
|---|---|---|
| http_endpoint | @RequestMapping/@GetMapping、FastAPI 装饰器、Express 路由 → handler 符号 | 路由路径 |
| mq_produce / mq_consume | send/publish 调用点；@KafkaListener/@RabbitListener 等 | topic 字符串 |
| rpc_client | Feign/gRPC client 接口方法 | 路由路径（与目标仓库 http_endpoint 表join） |
| db_access | JPA @Table、MyBatis mapper、SQL 字面量 → 符号 | 表名 |
| scheduled | @Scheduled/cron 注册 | — |

```sql
CREATE TABLE seam (repo, path, line, seam_type, key, symbol);
```

键的解析规则（实现关键，字面量只是最简单的一档）：

1. 字面量直接入表。
2. 常量引用解析一层：`publish(TOPIC_ORDER)` → 查 TOPIC_ORDER 的常量定义取值
   （同仓库内静态 final / 模块级常量）。
3. 配置占位符解析：`"${mq.order.topic}"` → 在仓库的配置文件
   （application*.yml/properties/.env）中查键取值；多环境取默认档。
4. 以上都解析不出的记为 `key = <dynamic>` 并保留调用点——**不许静默丢弃**。
   code_map 输出中汇总 unresolved seams 数量，code_trace 走到 dynamic 键时
   明确返回"此处连接键运行时才确定，建议用 log_search 按调用点日志确认"。

跨缝缝合规则：`mq_produce.key = mq_consume.key` 连接生产消费两端；
`rpc_client.key = http_endpoint.key` 连接跨仓库调用——所有仓库进同一套索引后，
跨仓库业务链自动成立。路由键匹配前做规范化：路径变量归一
（`/users/{id}` ≡ `/users/:id` ≡ `/users/<int:id>`）、大小写与尾斜杠统一。

### 2.3 新增工具原语（grep 系保留不动，索引为增量能力）

```
code_map(repo?)
  → 仓库鸟瞰：HTTP 入口清单、MQ topic 清单、核心实体、表访问汇总

code_trace(entry, direction=down|up, depth=6)
  → 从入口/符号出发沿 符号边+接缝 走链，每跳带 file:line：
    POST /api/orders → OrderController.create → OrderService.place
    → publish[topic: order.created] ⇢ 跨缝 ⇢ OrderWorker.onCreated
    → table: orders
  → 链走出当前仓库时明确返回："chain crosses to repo B via topic 'order.created',
    continue with code_trace(repo=B, ...)"

输出有界（ACI 铁律，两个工具都适用）：

- code_map 输出 ≤ 100 行；超出时按类别截断并标注 "… +N more (narrow with repo/
  filter params)"。
- code_trace 每跳只列符号+file:line 一行；单节点扇出 > 5 时列前 5 条并标注
  "+N more callers/callees, expand with code_trace(symbol=...)"；深度默认 6，
  环路检测（同一符号在链上出现第二次即停并标注 cycle）。
```

### 2.4 治理

- 索引重建挂在代码同步动作之后，按 git diff 增量更新。
- 索引记录 built_at 与 git ref；工具返回携带 ref，供 agent 对照日志时间戳判断
  代码版本与事故时点的一致性。旧可以接受，旧必须写在脸上。

### 2.5 提取器的验收方式

建一个黄金测试仓库（fixture repo）：一个最小多模块工程，覆盖每类接缝各 2-3 个
实例（含字面量 / 常量间接 / 配置占位符 / 动态键各档）。每个提取器的单测 =
对黄金仓库跑索引，断言 seam 表内容逐条相符。改提取器必跑。

### 2.6 实施顺序

1. 接缝层的 http_endpoint + mq 两类提取器（业务链断裂最疼的两处）+ 黄金仓库
2. 符号层用 ctags 起步
3. code_trace 缝合逻辑与两个新工具
4. rpc / db_access / scheduled 提取器补齐

---

## 3. 工具描述规范

工具描述是 agent 的路由表，按以下规范重写全部工具描述。

### 3.1 描述模板（复杂工具 3-6 句，简单工具 1-2 句）

```
[一句话定义]
Use for: [它回答什么问题]
Do NOT use for: [边界情况 — 该用哪个相邻工具]（有相邻工具时必写）
Good queries: [1-2 个好示例] / Bad: [1 个反例]（检索类工具必写）
Returns: [返回形状与上限]
[工具专属的领域智慧一句]（如适用）
```

示例（confluence_search）：

```
Search team documentation (runbooks, architecture docs, guides, incident reviews).
Use for: how a system is DESIGNED to work, operational procedures, historical context.
Do NOT use for: what actually happened at runtime (log_search) or how code actually
behaves (code_search / code_trace).
Returns: up to 10 results with title, doc_type, updated_at, url.
Docs may be stale — check updated_at before trusting.
```

### 3.2 参数描述

每个参数写明：格式与示例（如 `"yyyy-MM-dd HH:mm"`）、何时省略、省略的行为。

### 3.3 领域智慧的分布原则

横切方法论放 system prompt；工具专属的使用智慧放该工具描述内（就近命中）。

### 3.4 空结果与报错作为运行时提示（每个检索类工具必配）

空结果返回中内嵌下一步指引，在犯错瞬间到达：

- code_search 空 → 提示换英文标识符风格关键词、或先 code_map 定位
- log_search 空 → 提示搜系统写入的内容（ids/endpoint/错误串），并带时间窗
- confluence_search 空 → 见第 4.4 节（给出合法出路）
- code_trace 断链 → 指明跨到哪个仓库、如何继续

### 3.5 迭代机制

从真实运行 timeline 中收集误调案例（该调 A 调了 B、该带参数没带），每个误调
对应修订一条描述，纳入失败标注仪表盘的标注维度。

---

## 4. 闭世界接地（答疑路径的契约）

问题定义：检索空手而归时，模型从训练知识中生成答案（如推荐外部软件），违反
内网知识边界。修复分四层，prompt 声明契约、代码强制执行。

### 4.1 System prompt 闭世界契约（直接加入）

```
You are an INTRANET assistant. Your knowledge boundary is what your tools return.
For any company-specific fact — guides, contacts, systems, procedures, tool
choices — answer ONLY from tool results. If your tools return nothing, say so
explicitly and point to where the answer likely lives (the owning team, the
relevant Confluence space); NEVER fill the gap from your own knowledge. Never
recommend external products, services, or websites. General engineering
knowledge (how Kafka works, what a race condition is) is fine; company facts
are not yours to know — only to retrieve.
```

红线位置：通用工程知识可用，公司事实类回答必须接地。

### 4.2 会话意图与首轮收尾规则的适配

现有规则"首轮文本收尾打回、必须提交结构化结论"只应作用于排查会话。适配方式
（收尾动作即意图声明，不要求用户预先选模式）：

- 首轮文本收尾的打回条件收窄为：**本轮使用过排查类工具（log/code/db/deploy/
  metric）** 时才打回要求结构化结论。
- 只用了文档检索（或未用工具）的文本收尾视为答疑，直接放行——纯 guide 提问
  零摩擦。
- 答疑会话后续如出现事故信号（用户贴出报错/告警），agent 照常转入排查态并以
  submit_conclusion 收尾，规则自然恢复作用。

### 4.3 答疑接地门（代码强制，复用引用语料）

文本收尾时执行：

```
if 本轮 observations 为空（未调工具，或全部空结果）
   and 答案不含"未找到"类标记（couldn't find / 没有找到 / not documented）:
     打回一次（一次性，封顶后放行并记审计事件）：
     "Your tools returned nothing this round. State that honestly and point
      to where to ask — do not answer from memory."
```

辅助保险：常见外部产品名单（Slack / Notion / Jira Cloud / GitHub.com /
Datadog 等 20-30 个），答案命中即打回一次。

部分泄漏的缓解（observations 非空但答案仍来自记忆的情形）：prompt 契约中增加
一条——公司事实类回答必须附来源（页面 url / 文档标题），且只允许陈述来源中
实际存在的内容；代码层辅助检查：observations 非空而答案未包含任何来源引用
（无 url、无页面标题匹配）时打回一次"cite the source you are answering from"。
该检查与 4.1 的 prompt 规则配合使用，承认其为启发式而非完备验证。

### 4.4 空结果的合法出路（治本）

模型在"没有合法方式提供帮助"时最容易编造。检索类工具的空结果返回一条可转述
的引导，使"诚实的查不到"本身成为有用回答：

```
"Nothing found in Confluence for 'XX 申请流程'. This may be undocumented.
 Suggest: ask the owning team, or check the [相关] space directly."
```

### 4.5 无法回答问题的记录（连接器需求的真实来源）

接地门每次触发落一条日志（问题原文 + 已尝试的工具）。按频率聚合后形成待接入
数据源清单（如组织架构/值班表 API 之于联系方式类问题）。

### 4.6 输出路径盘点（一次性检查项）

列出系统全部输出路径（排查结论提交 / 答疑文本收尾 / 强制收尾 / 其他），逐条
核对三类契约的覆盖：语言契约、接地契约、引用契约。每条路径×每类契约均有明确
的执行点或豁免理由。

---

## 5. 实施顺序与验收

| 阶段 | 内容 | 验收标准 |
|---|---|---|
| P1 | 4.1 契约 + 4.2 意图适配 + 4.3 接地门 + 4.4 空结果出路 | 纯 guide 提问文本收尾零打回；"资料中不存在的 guide/联系方式"提问回答为"未找到+指路"，不出现外部产品名；公司事实类回答附来源；接地门触发有审计事件 |
| P2 | 3.x 全部工具描述按规范重写 + 空结果提示铺齐 | 用历史误调案例回归：同样输入不再误调 |
| P3 | 1.x Confluence 元数据 + 权限过滤 + 分块有界 + 新鲜度外显 + 门定性 | 无权限用户检索受限页面 = 不存在；长页面读取有界；排查态检索命中 runbook 类优先；引用带更新时间；文档引用不计入运行时覆盖 |
| P4 | 2.x 代码索引（接缝层 http+mq 先行 + 黄金仓库）+ code_map/code_trace | 黄金仓库提取器单测全绿（含常量/配置/动态键各档）；对一条真实业务链执行 code_trace：一次调用返回完整链条骨架，每跳 file:line 可读代码验证，dynamic 键处有明确提示 |
| P5 | 4.5 无法回答日志 + 3.5 误调迭代机制 | 两周后产出按频率排序的数据源需求清单 |
