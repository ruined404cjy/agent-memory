# agent 记忆的读写与选型（简版）

## 1 基本概念

**记忆是 agent 为后续决策保留的信息。** 一次发布已确认开放 20% 的流量，下一阶段建议扩大至 80%。只记最后一个数字，就可能把建议当成执行结果。采集时应保留对话、工具回执和 trace 中的调用顺序。写入时可保存原文，也可对照已有事实决定增改、删除或跳过。后台再按需归纳经验。读取时按任务选取材料，行动前还要核对当前状态。[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔4〕](https://arxiv.org/pdf/2504.19413v1#page=4)

短期记忆主要用于当前会话，长期记忆可跨会话复用。工作记忆维护待办和进度，可保存后恢复。按用途区分，情景记忆保留发布经过，语义记忆表达已确认的配置，程序记忆说明核验步骤。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)

## 2 个人记忆

“这次改动前先给我看计划”是否也适用于另一个仓库，取决于原话和其他任务的证据。Codex CLI 0.180.0 启用本地记忆 v2 后，可从同一主目录下的不同仓库取材。新会话启动后，后台并行提取符合条件的历史会话摘要，写入 SQLite，再串行整合。提示词要求把一次性条件留在原任务中。后续任务先读总摘要，按需回查会话摘要。引用次数影响后续入选，更正可在下次整合时生效。会话落选不代表原文已删除。[〔44〕](https://learn.chatgpt.com/docs/customization/memories?surface=app)[〔50〕](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/state/src/runtime/memories.rs#L457-L515)[〔53〕](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/consolidation_v2.md#L13-L52)[〔54〕](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/ext/memories/templates/memories/read_path_v2.md#L1-L25)

**仓库约定适合随项目维护，跨项目偏好需要更广的依据。** Claude Code 在会话中写个人笔记，同仓库各工作树共用。启动时加载索引前 200 行或 25 KB，以先到者为准。专题按需读，清理会话后仍可直接修改笔记。ChatGPT 按设置利用对话、文件和已连接应用，后台综合多次对话，按问题选用背景。可见摘要未列出所有来源，删除聊天仍可能留下单独保存的记忆。[〔56〕](https://code.claude.com/docs/en/memory#auto-memory)[〔57〕](https://openai.com/index/chatgpt-memory-dreaming/)[〔58〕](https://help.openai.com/en/articles/8590148-memory-in-chatgpt)

## 3 组织记忆

**多个 agent 接续服务并跨客户归纳经验，优先验证 AWS AgentCore Memory 的情景策略。** 这项托管服务允许应用以人、agent 或系统为参与者。销售和客服共用客户标识，各自建立会话。[〔8〕](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)[〔9〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)

需复盘时保存事件，再从对话或 JSON 异步提取。获授权的接班者须按记忆资源、参与者和原会话查回执。已有原始档案时可直接提交提取，整理好的经验也能批量写入。[〔12〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-ingest-data.html)[〔22〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_BatchCreateMemoryRecords.html)[〔74〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_ListEvents.html)

AWS 按用途区分短期事件和长期记忆。事实、偏好和摘要可并行形成。对话中的用户和助手消息可用于提取事实及偏好，工具回执可用于评价一次处置。[〔7〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔15〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)[〔16〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/user-preference-memory-strategy.html)[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)

事实按完整命名空间归并，路径只按客户划分时可跨会话更新。情景策略从单次会话提取完整经历，再从多次经历归纳反思。反思可限于一位客户，也可扩大到同一资源、同一策略下的不同参与者。AWS 的 τ²-bench 抽样中，每题尝试 4 次，至少成功 3 次的题目占比在零售任务中以反思最高（55.7%），在航空任务中以具体经历最高（43%）。该实验未检验跨客户归纳的收益，企业应在同一模型和工单集上复测。[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔19〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)[〔33〕](https://aws.amazon.com/blogs/machine-learning/organizing-agents-memory-at-scale-namespace-design-patterns-in-agentcore-memory/)

**归纳范围与读权须分开。** Strands 适配器可按配置并行检索多条路径，将结果加入当前消息。它使用递归查询，若反思在父路径，可能连同下级个案一起取回。只开放反思时，可将经历保存在子路径，精确查询仅存反思的父路径，用身份与访问管理服务或网关限制递归读权，并检查反思正文是否泄露个案细节。[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔40〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_RetrieveMemoryRecords.html)[〔62〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-gateway-fgac.html)[〔64〕](https://github.com/aws/bedrock-agentcore-sdk-python/blob/be21280fdb41dca37b2e2f0bb22f4f71a91238a3/src/bedrock_agentcore/memory/integrations/strands/session_manager.py#L277-L945)

**按项目归档并逐人授权，优先验证阿里云 PolarDB Context0。** 会话保留近期上下文，长期记忆按提炼深度分层，从 L2 原文提取 L1 事实，再按组整理为 L0 实体卡和可选的事项。成员准则可跨组使用，也可生成画像。知识库另管文档。召回与装配按任务选择材料，启用后台整理后可复查冲突。托管群会话需显式开放只读知识检索，机器人入群不会自动归档全群历史。[〔24〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

接入新版成员授权接口后，应用凭项目 A 的密钥保存群消息，标明发言人。A 分别向 B、C 授权。每份授权覆盖 A 的全部分组，成员用本人密钥每次查一组，只取已索引且可见的原文片段和有效事实。读者名单不同的项目应分设身份。个人记忆另查，项目查询不会更新接收者画像。若对话又被写入，撤权时还须检查后续生成的个人摘要。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

要推广做法，可把个人经验晋升为知识文档，原记忆保留，文档按目标库授权。按新版手册，工作台由来源成员发起，手动及定时候选都须目标库管理员审核。B、C 的读权不能代替 A 发起晋升。会话工具指定目标库时会请求自动审批，还要满足会话范围、写权限和部署策略。飞书、钉钉源端撤权不会自动收回已导入副本。[〔27〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)[〔43〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/one-click-data-source-integration-import-feishu-and-dingtalk-documents-into-the-knowledge-base)

**复用对象决定授权方式。** Graphiti 保留关系失效时间，便于核对历史，应用负责校验图分区读权。Zep Cloud 可分别查询用户图与共享图，再合并结果，归纳仍在各图内进行。Cognee Cloud 可由来源团队管理员或组织管理员决定向提问团队发布回答文档，无须开放源数据集。[〔67〕](https://github.com/getzep/graphiti/blob/v1.0.1/graphiti_core/utils/maintenance/edge_operations.py#L771-L841)[〔68〕](https://help.getzep.com/v4/architecture-patterns)[〔72〕](https://docs.cognee.ai/cognee-cloud/functionality/memory-permissions)

## 4 企业多 agent 协同选型

**保留原始证据，限制重复转述进入长期记忆。** 发布单 PAY-61 的负责人确认流量已调至 20%，80% 仍是提议。多个 agent 转述同一建议不会增加确认依据。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)

同一 agent 既转述又提交新回执时，AgentCore 可按事件跳过长期提取。若某个角色只复述已有信息，Zep Cloud 可按角色排除图谱抽取。支持会话覆盖的 Context0 内置 agent 可为查阅资料的会话单独关闭自动写入并保留历史，项目群归档另行控制。过滤范围过大也会漏掉新证据。[〔27〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)[〔30〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_CreateEvent.html)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)[〔77〕](https://help.getzep.com/v4/sdk-reference/thread/add-messages)

**轮班交接按需查询，持续协作时可增加变更通知。** 接班者可用自己的权限查 Context0 项目原文和有效事实。持续协作时，应用可从 Kinesis 数据流接收 AgentCore 长期记忆变更通知，再提醒相关 agent 复核。执行前仍须查实时配置和审批结果。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)[〔78〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)

AWS 同账号同区域默认每秒可写 200 次事件、检索 30 次长期记忆，同一参与者同一会话每秒最多写 5 次含对话的事件。Context0 公测资料的写入延迟只计到请求返回。应分别压测大量独立会话与同一项目集中写入，测量从提交到原文、事实首次可查的时间。查询期间撤销 B 的权限，确认 B 从接口和缓存均取不到证据，C 仍可查到。[〔24〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)[〔29〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

## 来源与证据

核对日期为 2026 年 12 月 28 至 29 日。

〔1〕 [CoALA｜Sumers 等，TMLR 2024](https://arxiv.org/html/2309.02427v3#S4.SS1)

〔3〕 [LangChain｜Memory overview](https://docs.langchain.com/oss/python/concepts/memory)

〔4〕 [Mem0 论文｜Chhikara 等，2025](https://arxiv.org/pdf/2504.19413v1#page=4)

〔6〕 [阿里云 PolarDB｜Context0 项目群记忆接入最佳实践](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)

〔7〕 [AWS AgentCore｜Memory types](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)

〔8〕 [AWS｜Cross-agent semantic memory](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)

〔9〕 [AWS AgentCore｜Memory terminology](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)

〔12〕 [AWS AgentCore｜Ingest content into long-term memory](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-ingest-data.html)

〔15〕 [AWS AgentCore｜Semantic memory strategy](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)

〔16〕 [AWS AgentCore｜User preference memory strategy](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/user-preference-memory-strategy.html)

〔18〕 [AWS AgentCore｜Episodic memory strategy](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)

〔19〕 [AWS｜Build agents to learn from experiences](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)

〔22〕 [AWS AgentCore｜BatchCreateMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_BatchCreateMemoryRecords.html)

〔24〕 [阿里云 PolarDB｜什么是上下文服务（Context0）](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)

〔27〕 [阿里云 PolarDB｜agent 操作指南](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)

〔29〕 [AWS AgentCore｜Quotas for Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html)

〔30〕 [AWS AgentCore｜CreateEvent](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_CreateEvent.html)

〔33〕 [AWS｜Namespace design patterns](https://aws.amazon.com/blogs/machine-learning/organizing-agents-memory-at-scale-namespace-design-patterns-in-agentcore-memory/)

〔39〕 [阿里云｜Context0 API 手册，2026-12-10](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

〔40〕 [AWS AgentCore｜RetrieveMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_RetrieveMemoryRecords.html)

〔43〕 [阿里云｜飞书与钉钉文档载入知识库](https://help.aliyun.com/zh/polardb/polardb-for-xscale/one-click-data-source-integration-import-feishu-and-dingtalk-documents-into-the-knowledge-base)

〔44〕 [OpenAI｜Codex memories](https://learn.chatgpt.com/docs/customization/memories?surface=app)

〔50〕 [Codex｜整合材料的选择](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/state/src/runtime/memories.rs#L457-L515)

〔53〕 [Codex｜整合提示词](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/consolidation_v2.md#L13-L52)

〔54〕 [Codex｜读取 v2 记忆](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/ext/memories/templates/memories/read_path_v2.md#L1-L25)

〔56〕 [Anthropic｜Claude Code auto memory](https://code.claude.com/docs/en/memory#auto-memory)

〔57〕 [OpenAI｜ChatGPT memory and dreaming](https://openai.com/index/chatgpt-memory-dreaming/)

〔58〕 [OpenAI｜Memory in ChatGPT](https://help.openai.com/en/articles/8590148-memory-in-chatgpt)

〔62〕 [AWS｜Memory 细粒度权限](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-gateway-fgac.html)

〔64〕 [AWS Python SDK｜Strands 会话适配器](https://github.com/aws/bedrock-agentcore-sdk-python/blob/be21280fdb41dca37b2e2f0bb22f4f71a91238a3/src/bedrock_agentcore/memory/integrations/strands/session_manager.py#L277-L945)

〔67〕 [Graphiti 1.0.1｜关系失效](https://github.com/getzep/graphiti/blob/v1.0.1/graphiti_core/utils/maintenance/edge_operations.py#L771-L841)

〔68〕 [Zep Cloud v4｜Architecture patterns](https://help.getzep.com/v4/architecture-patterns)

〔72〕 [Cognee Cloud｜Memory permissions](https://docs.cognee.ai/cognee-cloud/functionality/memory-permissions)

〔74〕 [AWS AgentCore｜ListEvents](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_ListEvents.html)

〔77〕 [Zep Cloud v4｜Add thread messages](https://help.getzep.com/v4/sdk-reference/thread/add-messages)

〔78〕 [AWS AgentCore｜Memory record streaming](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)
