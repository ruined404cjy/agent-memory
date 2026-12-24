# 阅读记录三　跨人使用的两种实现

2026-12-24。先从“甲做过的事能否帮助乙”查证。纳入条件是官方材料能定位跨人复用的具体场景，并至少能查到写入或查询范围。检索 09–19 见[清单](../evidence/search.tsv)。搜索命中只作为线索。本次只深入以下两例。

## 1. GitHub Copilot Memory

### 1.1 从产品规则查到原始案例

1. 由检索 12、14 找到[产品文档](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)。同一产品有个人偏好和仓库事实，适用对象决定分类，范围不清时文档说明会请求澄清。仓库事实只在原仓库生效，组织下多个仓库不会汇成一份，派生仓库也不复制原仓库记忆。
2. 检索 15 无结果，改用文章题目关键词后，由 16、18 找到 [GitHub 工程文章](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/)。文章的例子由代码评审发现客户端、服务端和文档中的版本号共同更新。记忆保存主题、事实、引用位置和保存理由。后一个 Agent 可以根据引用检查是否还需同步。该例适合说明经验从谁传给谁。
3. 工程文章讲当时如何取近期记录。当前文档另有投票、筛选和到期规则。对现在的行为采用文档，只用工程文章解释示例及当时的测试。无法据此反推物理表、索引、排序公式或逐条核验成功率。

### 1.2 容易误读的条件

| 操作 | 个人偏好 | 仓库事实 |
| --- | --- | --- |
| 形成 | 来自本人交互，需可识别用户 | 用户需有仓库写权限且启用功能，适用范围为该仓库 |
| 使用与查看 | 可随本人跨仓库使用，商业许可还受计费主体约束。共享会话可能展示其中的偏好 | 符合使用条件且有读权限的成员可受益。设置页查看和删除还需要写权限及相应配置 |
| 支撑材料 | 可引用本人原话 | 通常引用代码。文档另说明通过口述形成的记忆会记录原话 |
| 失效 | 默认 90 天，不能另设个人期限 | 默认 90 天，组织或企业可设 7–180 天，两者同时设置取较短值 |

1. 两类记忆的期限按创建或后续正向投票重新起算，仅取回不会续期。低票记录可能停止使用并在列表中隐藏，之后才到期删除。显式删除是单独操作。证据见产品文档的 Data stored、How memories are reinforced and retired、Retention and expiry。
2. 表示“适用于个人”和“仅本人可管理”是两个判断。Business 和 Enterprise 管理员可能查看、导出或删除所辖偏好。不能把范围字段直接等同于访问策略。
3. 代码引用的核对由 Agent 判断，产品文档明确没有硬保证。工程文章的对照比较启用与关闭记忆，未隔离跨人共享、引用核对、检索或其他单项贡献。

## 2. Amazon Bedrock AgentCore Memory

### 2.1 先看写入，再看不同查询

1. [记忆类型](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html) 给出从短期事件异步生成长期记录的路径。[语义策略](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html) 处理用户和助手角色消息，先抽取，再决定写新记录还是整合到已有记录。产品还有其他策略，不能假定全部算法相同。
2. [命名空间文档](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/specify-long-term-memory-organization.html) 允许按会话、主体、策略组织，支持租户和团队等自定义变量。主体可以是用户，也可以是用户与 Agent 的组合。
3. [官方工程文章](https://aws.amazon.com/blogs/machine-learning/organizing-agents-memory-at-scale-namespace-design-patterns-in-agentcore-memory/) 的图 1 说明同一命名空间内归并的边界。图 2 对比精确查询和子树查询。图 3 给出租户、服务、组件、团队、主体和会话分层的工程支持场景。示例在同一租户下从支付服务层查询不同工程师遇到的死锁问题，保留各自的记录。
4. [读取说明](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-retrieve-records.html) 和 [API](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_RetrieveMemoryRecords.html) 表明，`namespace` 是精确范围，`namespacePath` 指定子树。语义查询可限定策略并选择前若干条。扩大搜索范围并不保证取齐每个成员的证据，也不会因一次查询就改写记录。

### 2.2 授权和缺字段的两个分支

1. 官方工程文章的 IAM（身份与访问管理）示例对精确读取和子树读取分别检查 `bedrock-agentcore:namespace` 和 `bedrock-agentcore:namespacePath`，写入可用 `bedrock-agentcore:namespaceVariable/tenant` 约束租户值。校验格式无法证明调用者属于这个租户。
2. 若请求通过授权，但缺少策略模板引用的变量，命名空间文档说明事件可以成功保存，受影响策略跳过抽取，监控项为 `NamespaceResolutionFailure`。若授权本身要求该变量，缺值会使对应允许条件不成立，在无其他授权时请求即被拒绝。这两个结果发生在不同阶段。
3. 文档不保证跨主体查询会筛出组织认可的结论，也未由本次材料核实撤权、事件删除到所有派生记录失效的时限。云服务未开通实测。

## 3. 后续制图可回查的原图

| 来源及定位 | 适合说明的内容 | 制图时应保留的限定 |
| --- | --- | --- |
| LongMemEval 图 4、表 3 | 索引键、返回值与阅读的区别 | 表中比较固定读者和返回粒度 |
| Mem0 图 2、MemGPT 图 3 | 自动抽取与分层上下文 | 均为原论文版本 |
| GitHub 工程文章的 Memory storage、Memory usage | 代码证据如何被下一次任务复用 | 将文章中的流程与现行产品规则分开 |
| AWS 工程文章图 1–3 | 归并边界、检索范围和团队层级 | 授权需单独表示，子树查询有结果数量限制 |
