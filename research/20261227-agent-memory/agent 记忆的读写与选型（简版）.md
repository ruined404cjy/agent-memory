# agent 记忆的读写与选型（简版）

## 1 基本概念

**记忆是 agent 为后续决策保留的信息。** 一次发布已确认开放 20% 的流量，下一阶段建议扩大至 80%。只记最后一个数字，就可能把建议当成执行结果。采集时应保留对话、工具回执和 trace 中的调用顺序。写入时可保存原文，也可对照已有事实决定增改、删除或跳过。后台再按需归纳经验。读取时按任务选取材料，行动前还要核对当前状态。[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔4〕](https://arxiv.org/pdf/2504.19413v1#page=4)

短期记忆主要用于当前会话，长期记忆可跨会话复用。工作记忆维护待办和进度，可保存后恢复。按用途区分，情景记忆保留发布经过，语义记忆表达已确认的配置，程序记忆说明核验步骤。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)

## 2 个人记忆

**Mem0 的写入方式决定以后能检索到什么。** Python 开源版 2.2.1 默认参考近期消息和相关记忆，提取事实和偏好，去重后新增。普通写入关闭 `infer` 后逐条保存有效的非系统消息。若指定 agent 标识和程序记忆类型，会优先由模型整理操作步骤和结果。三条路径都可生成长期记忆条目，近期消息只辅助提取。[〔60〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L817-L966)[〔61〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/storage.py#L150-L324)[〔86〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L982-L1208)[〔87〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L1975-L2051)

**事实需要更正时，先确认版本。** Python 开源版 1.0.11 会判断是否改写已有记忆。2.2.1 默认提取只新增，新旧说法可能同时被检索到。只需现值时，调用记忆服务的业务代码（下称接入程序）应按条目标识更新或删除。托管平台 v3 在提取后用 Dream 标记被替代的事实，默认检索取有效版本。需保留历史时可另行包含旧版本。[〔52〕](https://docs.mem0.ai/migration/oss-v2-to-v3)[〔59〕](https://docs.mem0.ai/migration/platform-v2-to-v3)[〔84〕](https://github.com/mem0ai/mem0/blob/144627c4ce5bc4db6acac17cbd158065f2b27a8d/mem0/memory/main.py#L443-L697)[〔90〕](https://docs.mem0.ai/platform/features/dream)[〔108〕](https://docs.mem0.ai/api-reference/memory/search-memories)

**范围标识也会改变查询结果。** 在托管平台同时指定用户与 agent 时，默认提取按发言者分别归属，两者都要查时用 OR。关闭提取后，同一条消息可以保留这两个标识。Python 开源版常规写入也可以保留组合标识。[〔60〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L817-L966)[〔91〕](https://docs.mem0.ai/platform/features/entity-scoped-memory)[〔92〕](https://docs.mem0.ai/platform/features/direct-import)

Claude Code 自动记忆适合随仓库保存项目约定。Codex 本地记忆 v2 可跨仓库整合偏好，要求保留单次任务的适用条件。ChatGPT 的 Dreaming 随时间更新偏好和行程。OpenAI 公布的偏好遵循率从只保存记忆的 31.4% 升至采用 Dreaming V3 的 71.3%，这是不同代整体方案的评测结果。[〔44〕](https://learn.chatgpt.com/docs/customization/memories?surface=app)[〔48〕](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/stage_one_system_v2.md#L15-L35)[〔53〕](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/consolidation_v2.md#L13-L52)[〔56〕](https://code.claude.com/docs/en/memory#auto-memory)[〔57〕](https://openai.com/index/chatgpt-memory-dreaming/)

## 3 组织记忆

**多个 agent 接续服务并跨客户归纳经验，优先验证 AWS AgentCore Memory 的情景策略。** 销售和客服沿用同一客户标识，各自建立会话。参与者也可以是 agent 或系统。[〔8〕](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)[〔9〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)

需复盘时保存事件，再从对话或 JSON 异步提取。获授权的接班者须按记忆资源、参与者和原会话查回执。已有原始档案时可直接提交提取，整理好的经验也能批量写入。[〔12〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-ingest-data.html)[〔22〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_BatchCreateMemoryRecords.html)[〔74〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_ListEvents.html)

AWS 按用途区分短期事件和长期记忆。事实、偏好和摘要可并行形成。对话中的用户和助手消息可用于提取事实及偏好，工具回执可用于评价一次处置。[〔7〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔15〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)[〔16〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/user-preference-memory-strategy.html)[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)

事实按完整命名空间归并，路径只按客户划分时可跨会话更新。情景策略从单次会话提取完整经历，再从多次经历归纳反思。反思可限于一位客户，也可扩大到同一资源、同一策略下的不同参与者。AWS 的 τ²-bench 抽样中，每题尝试 4 次，至少成功 3 次的题目占比在零售任务中以反思最高（55.7%），在航空任务中以具体经历最高（43%）。该实验未检验跨客户归纳的收益，企业应在同一模型和工单集上复测。[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔19〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)[〔33〕](https://aws.amazon.com/blogs/machine-learning/organizing-agents-memory-at-scale-namespace-design-patterns-in-agentcore-memory/)

**归纳范围与读权须分开。** Strands 适配器可按配置并行检索多条路径，将结果加入当前消息。它使用递归查询，若反思在父路径，可能连同下级个案一起取回。只开放反思时，可将经历保存在子路径，精确查询仅存反思的父路径，用身份与访问管理服务或网关限制递归读权，并检查反思正文是否泄露个案细节。[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔40〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_RetrieveMemoryRecords.html)[〔62〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-gateway-fgac.html)[〔64〕](https://github.com/aws/bedrock-agentcore-sdk-python/blob/be21280fdb41dca37b2e2f0bb22f4f71a91238a3/src/bedrock_agentcore/memory/integrations/strands/session_manager.py#L277-L945)

**按项目归档并逐人授权，优先验证阿里云 PolarDB Context0。** 接入程序为个人和项目分别建立成员身份。各成员独立保存会话和记忆，长期记忆按提炼深度分层，从 L2 原文提取 L1 事实，再按组整理为 L0 实体卡和可选的事项。成员准则可跨组使用，也可生成画像。手动登记的准则初始启用并锁定，自动提取时须核验来源。知识库另管文档。召回与装配按任务选择材料，启用后台整理后可复查冲突。托管群会话需显式开放只读知识检索，机器人入群不会自动归档全群历史。[〔24〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

接入新版成员授权接口后，接入程序凭项目 A 的密钥保存群消息，标明发言人。A 分别向 B、C 授权。每份授权覆盖 A 的全部分组，成员用本人密钥每次查一组，只取已索引且可见的原文片段和有效事实。读者名单不同的项目应分设身份。个人记忆另查，项目查询不会更新接收者画像。若对话又被写入，撤权时还须检查后续生成的个人摘要。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

要推广做法，可把自有记忆晋升为知识文档，原记忆保留，文档按目标库授权。按新版手册，工作台由来源成员发起，手动及定时候选都须目标库管理员审核。B、C 的读权不能代替 A 发起晋升。会话工具指定目标库时会请求自动审批，还要满足会话范围、写权限和部署策略。飞书、钉钉源端撤权不会自动收回已导入副本。[〔27〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)[〔43〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/one-click-data-source-integration-import-feishu-and-dingtalk-documents-into-the-knowledge-base)

**需要分别跟进成员分工时，可从同一段群聊提取不同视角的摘要。** EverMemOS 1.0 架构图将群组记忆连到每位成员。在 EverOS 的开源实现中，群组和个人事件摘要可并行提取。群内相关对话积累到一定数量后，系统再结合参与者名单和已有画像，尝试更新个人画像。若只需核对共同决定，优先按项目授权查询，减少逐人提取和更正的成本。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔79〕](https://www.tanka.ai/blogs/memory-is-not-storage-it-is-intelligent-data)[〔80〕](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/docs/dev_docs/memory_types_guide.md#L51-L67)[〔81〕](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/src/biz_layer/mem_memorize.py#L613-L721)[〔82〕](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/src/biz_layer/mem_memorize.py#L193-L403)

**复用对象决定授权方式。** Graphiti 保留关系失效时间，便于核对历史，接入程序负责校验图分区读权。Zep Cloud 可分别查询用户图与共享图，再合并结果，归纳仍在各图内进行。Cognee Cloud 可由来源团队管理员或组织管理员决定向提问团队发布回答文档，无须开放源数据集。[〔67〕](https://github.com/getzep/graphiti/blob/v1.0.1/graphiti_core/utils/maintenance/edge_operations.py#L771-L841)[〔68〕](https://help.getzep.com/v4/architecture-patterns)[〔72〕](https://docs.cognee.ai/cognee-cloud/functionality/memory-permissions)

## 4 企业多 agent 协同选型

**保留原始证据，限制重复转述进入长期记忆。** 发布单 PAY-61 的负责人确认流量已调至 20%，80% 仍是提议。多个 agent 转述同一建议不会增加确认依据。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)

同一 agent 既转述又提交新回执时，AgentCore 可按事件跳过长期提取。若某个角色只复述已有信息，Zep Cloud 可按角色排除图谱抽取。支持会话覆盖的 Context0 内置 agent 可为查阅资料的会话单独关闭自动写入并保留历史，项目群归档另行控制。过滤范围过大也会漏掉新证据。[〔27〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)[〔30〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_CreateEvent.html)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)[〔77〕](https://help.getzep.com/v4/sdk-reference/thread/add-messages)

**轮班交接按需查询，持续协作时可增加变更通知。** 接班者可用自己的权限查 Context0 项目原文和有效事实。持续协作时，接入程序可从 Kinesis 数据流接收 AgentCore 长期记忆变更通知，再提醒相关 agent 复核。执行前仍须查实时配置和审批结果。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)[〔78〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)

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

〔48〕 [Codex｜逐会话提取](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/stage_one_system_v2.md#L15-L35)

〔52〕 [Mem0｜开源算法迁移](https://docs.mem0.ai/migration/oss-v2-to-v3)

〔53〕 [Codex｜整合提示词](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/consolidation_v2.md#L13-L52)

〔56〕 [Anthropic｜Claude Code auto memory](https://code.claude.com/docs/en/memory#auto-memory)

〔57〕 [OpenAI｜ChatGPT memory and dreaming](https://openai.com/index/chatgpt-memory-dreaming/)

〔59〕 [Mem0｜托管平台算法迁移](https://docs.mem0.ai/migration/platform-v2-to-v3)

〔60〕 [Mem0｜Python 2.2.1 写入分流](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L817-L966)

〔61〕 [Mem0｜Python 2.2.1 近期消息和变更历史](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/storage.py#L150-L324)

〔62〕 [AWS｜Memory 细粒度权限](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-gateway-fgac.html)

〔64〕 [AWS Python SDK｜Strands 会话适配器](https://github.com/aws/bedrock-agentcore-sdk-python/blob/be21280fdb41dca37b2e2f0bb22f4f71a91238a3/src/bedrock_agentcore/memory/integrations/strands/session_manager.py#L277-L945)

〔67〕 [Graphiti 1.0.1｜关系失效](https://github.com/getzep/graphiti/blob/v1.0.1/graphiti_core/utils/maintenance/edge_operations.py#L771-L841)

〔68〕 [Zep Cloud v4｜Architecture patterns](https://help.getzep.com/v4/architecture-patterns)

〔72〕 [Cognee Cloud｜Memory permissions](https://docs.cognee.ai/cognee-cloud/functionality/memory-permissions)

〔74〕 [AWS AgentCore｜ListEvents](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_ListEvents.html)

〔77〕 [Zep Cloud v4｜Add thread messages](https://help.getzep.com/v4/sdk-reference/thread/add-messages)

〔78〕 [AWS AgentCore｜Memory record streaming](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)

〔79〕 [Tanka｜EverMemOS 1.0 Architecture](https://www.tanka.ai/blogs/memory-is-not-storage-it-is-intelligent-data)

〔80〕 [EverOS｜Memory Types Guide](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/docs/dev_docs/memory_types_guide.md#L51-L67)

〔81〕 [EverOS｜群聊事件摘要与聚类](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/src/biz_layer/mem_memorize.py#L613-L721)

〔82〕 [EverOS｜画像提取](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/src/biz_layer/mem_memorize.py#L193-L403)

〔84〕 [Mem0｜Python 1.0.11 写入](https://github.com/mem0ai/mem0/blob/144627c4ce5bc4db6acac17cbd158065f2b27a8d/mem0/memory/main.py#L443-L697)

〔86〕 [Mem0｜Python 2.2.1 批量写入](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L982-L1208)

〔87〕 [Mem0｜Python 2.2.1 单条写入](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L1975-L2051)

〔90〕 [Mem0｜托管平台 Dream](https://docs.mem0.ai/platform/features/dream)

〔91〕 [Mem0｜托管平台的归属规则](https://docs.mem0.ai/platform/features/entity-scoped-memory)

〔92〕 [Mem0｜托管平台直接导入](https://docs.mem0.ai/platform/features/direct-import)

〔108〕 [Mem0｜托管平台检索接口](https://docs.mem0.ai/api-reference/memory/search-memories)
