# agent 记忆的读写与选型（简版）

## 1 组织场景与来源

大量 agent 轮班工作时，接班者需要核对已确认的决定，团队也希望复用处置经验。若把原始会话一并开放，个人信息会随着经验流转。**建议将项目证据、可复用经验和执行进度分开管理。** 项目交接优先验证阿里云 PolarDB Context0 的成员授权。多类 agent 接续服务同一客户、从多次处置中归纳经验，优先验证 AWS AgentCore Memory。两款产品在目标负载下的故障恢复能力都需实测。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔8〕](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔30〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/disaster-recovery-memory.html)

**组织记忆供获授权的成员或 agent 跨任务复用。** 会话可以由人、其他 agent 或业务系统发起。应用可以保存对话、工具回执和执行记录（trace），也可以从中提炼事实，写入时与已有内容对照，事后再合并重复条目、归纳经验。应用可以用项目身份保存讨论。发布规程等非会话文档可直接接入知识库，通过检索增强生成（RAG）引用相关段落并核对版本。[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔4〕](https://arxiv.org/pdf/2504.19413v1#page=4)[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔9〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)[〔23〕](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-retrieval.html)[〔24〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)

**分类说明内容的用途，分层依据则因产品而异。** 一次发布的经过属于情景记忆，确认的发布配置属于语义记忆，核验步骤属于程序记忆。待办和执行进度属于工作记忆，可以保存下来跨会话恢复。短期与长期主要区分复用的时间和会话范围。从原文提取事实，再汇总画像，形成三个层次。同一批原文直接生成的事实、偏好和摘要则是并列结果。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔2〕](https://arxiv.org/html/2512.13564v2)[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔14〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/built-in-strategies.html)[〔25〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/context0-agent-memory)

## 2 两款产品架构

**AWS AgentCore Memory 支持多个 agent 接续服务同一客户。** AWS 案例中的销售和客服分别建立会话，沿用同一客户标识，共用记忆资源。集成程序校验身份，处理重试和审计。应用可先保存事件，再由后台提取长期记忆。若直接提交提取，原文须另存。已有的处置经验也可直接批量写入。[〔7〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔8〕](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)[〔11〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/short-term-create-event.html)[〔12〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-ingest-data.html)[〔22〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_BatchCreateMemoryRecords.html)

短期记忆保存会话事件，长期记忆以文本和元数据提供给应用。语义和偏好策略记录客户事实及其选择适用的条件，摘要策略保留局部讨论和全会话概况。情景策略从一次会话中整理出完整经历，再从多次经历中归纳反思，两者均可检索。经历可按客户保存，反思可限于同一客户，也可扩大到同一记忆资源、同一策略下的不同参与者。企业应另行授权读者，限制父路径递归查询，避免取回团队反思时一并读到客户个案。[〔14〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/built-in-strategies.html)[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔40〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_RetrieveMemoryRecords.html)

**阿里云 PolarDB Context0 分别管理会话、长期记忆和知识库。** 飞书和钉钉的托管群中，同群发言人共用专用群会话，与私聊分开。开启群只读授权后，群可查指定的公开知识。机器人入群不会自动把全群历史存为项目记忆。[〔24〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

在新版项目群接入方案中，应用使用项目 A 的密钥写入群消息，保留发言人和标签。长期记忆从 L2 原文提取 L1 事实，再由事实汇总 L0 画像。A 分别向 B、C 授权，每份授权覆盖 A 的全部分组。成员用自己的密钥一次选一个分组，共享查询只返回可见的原文片段和有效事实。事项、成员准则和画像不随授权开放。读者名单不同的项目应分设身份。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔25〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/context0-agent-memory)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

## 3 组织共享与生产选型

**交接个案可以直接授权，推广做法还需决定如何归纳和发布。** 成员可以查获准的团队反思、项目证据或知识文档，供当次任务引用。Context0 的个人记忆需另查，由应用组合结果。共享查询不会自动更新接收者的画像。项目撤权后还须处理应用缓存。从飞书、钉钉载入的文档另按目标库授权，源端撤权或删除不会自动清除已有副本。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔28〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/permissions-and-access-control)[〔43〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/one-click-data-source-integration-import-feishu-and-dingtalk-documents-into-the-knowledge-base)

Context0 可将个人经验整理成知识文档。工作台手动晋升由申请人确认来源、提交草稿，目标库管理者审核。自动发现的热点也须人工审核。晋升指南称定时任务默认自动入库，但接口手册第 161 页明确废弃自动审批。工作台定时功能须在部署和空间中启用，生成的候选按手册由人工审核。[〔26〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-knowledge-promotion)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

会话操作指南另有规定。允许晋升的开关默认关闭，开启后不指定目标库则生成待审草稿，指定库时会请求自动审批。能否入库取决于会话可用范围、写权限和部署策略，仍须查询结果。[〔27〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)

**并发容量要按实际调用量验证。** AWS 同账号同区域默认每秒可写入 200 次事件、检索 30 次长期记忆。同一参与者在同一会话内每秒最多写入 5 次含对话的事件。Context0 公测资料中的写入延迟只计到请求返回，原文和事实何时可查要分别测量。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔24〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)[〔29〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html)

我们建议在相同请求量下分别压测大量独立会话和集中写入同一项目，并在查询期间撤权，检查旧缓存是否仍会泄露材料。AWS 跨区方案要求应用分别复制原始事件和长期记忆，另存执行进度。Context0 还需确认授权、原文和索引的复制范围。故障切换演练应测量恢复用时、最近写入的丢失量和外部操作重复次数，确认接班者能按原单号查回执再续办。[〔24〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)[〔30〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/disaster-recovery-memory.html)

## 来源与证据

核对日期为 2026 年 12 月 28 日。

〔1〕 [CoALA｜Sumers 等，TMLR 2024](https://arxiv.org/html/2309.02427v3#S4.SS1)

〔2〕 [Memory in the Age of AI Agents｜Hu 等](https://arxiv.org/html/2512.13564v2)

〔3〕 [LangChain｜Memory overview](https://docs.langchain.com/oss/python/concepts/memory)

〔4〕 [Mem0 论文｜Chhikara 等，2025](https://arxiv.org/pdf/2504.19413v1#page=4)

〔6〕 [阿里云 PolarDB｜Context0 项目群记忆接入最佳实践](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)

〔7〕 [AWS AgentCore｜Memory types](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)

〔8〕 [AWS｜Cross-agent semantic memory](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)

〔9〕 [AWS AgentCore｜Memory terminology](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)

〔11〕 [AWS AgentCore｜Create an event](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/short-term-create-event.html)

〔12〕 [AWS AgentCore｜Ingest content into long-term memory](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-ingest-data.html)

〔14〕 [AWS AgentCore｜Built-in strategies](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/built-in-strategies.html)

〔18〕 [AWS AgentCore｜Episodic memory strategy](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)

〔22〕 [AWS AgentCore｜BatchCreateMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_BatchCreateMemoryRecords.html)

〔23〕 [AWS Bedrock｜Knowledge Bases](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-retrieval.html)

〔24〕 [阿里云 PolarDB｜什么是上下文服务（Context0）](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)

〔25〕 [阿里云 PolarDB｜Context0 长期记忆](https://help.aliyun.com/zh/polardb/polardb-for-xscale/context0-agent-memory)

〔26〕 [阿里云 PolarDB｜记忆晋升](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-knowledge-promotion)

〔27〕 [阿里云 PolarDB｜agent 操作指南](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)

〔28〕 [阿里云 PolarDB｜Context0 权限体系与访问控制](https://help.aliyun.com/zh/polardb/polardb-for-xscale/permissions-and-access-control)

〔29〕 [AWS AgentCore｜Quotas for Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html)

〔30〕 [AWS AgentCore｜Replicating AgentCore Memory across Regions](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/disaster-recovery-memory.html)

〔39〕 [阿里云｜Context0 API 手册，2026-12-10](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

〔40〕 [AWS AgentCore｜RetrieveMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_RetrieveMemoryRecords.html)

〔43〕 [阿里云｜飞书与钉钉文档载入知识库](https://help.aliyun.com/zh/polardb/polardb-for-xscale/one-click-data-source-integration-import-feishu-and-dingtalk-documents-into-the-knowledge-base)
