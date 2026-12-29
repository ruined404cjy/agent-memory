# agent 记忆的读写与选型（简版）

## 1 基本概念

**记忆是 agent 为后续决策保留的信息。** 一次发布已确认开放 20% 的流量，下一阶段建议扩大至 80%。只记最后一个数字，就可能把建议当成执行结果。采集时应保留对话、工具回执和 trace 中的调用顺序。写入时可保存原文，也可对照已有事实决定增改、删除或跳过。后台再按需归纳经验。读取时按任务选取材料，行动前还要核对当前状态。[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔4〕](https://arxiv.org/pdf/2504.19413v1#page=4)

短期记忆主要用于当前会话，长期记忆可跨会话复用。工作记忆包含 agent 维护的待办、进度和中间结果。按用途区分，情景记忆保留发布经过，语义记忆表达已确认的配置，程序记忆说明核验步骤。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)

## 2 个人记忆

### Mem0 的写入与更正

用户原先要求“每次发布前都要我确认”，后来改为“只有正式发布才需要我确认”。两条要求对测试发布的规定相反。接手的 agent 需要知道第二条已经取代第一条，才能判断测试发布前是否需要确认。

**Python 开源版 2.2.1 先判断是否生成程序记忆。** 调用记忆接口的业务代码称为接入程序。接入程序同时提供 `agent_id` 并指定 `memory_type="procedural_memory"` 时，模型把操作步骤和结果写成一条摘要，即使 `infer=False` 也会生成摘要。[〔60〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L817-L966)[〔73〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L1975-L2051)

其余请求按 `infer` 二选一。[〔60〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L817-L966)[〔72〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L982-L1208)

1. 默认的 `infer=True` 让模型参考近期消息和相关记忆，从新消息中提取事实和偏好。系统去重后把这些内容追加为新条目。
2. `infer=False` 跳过提取，逐条保存有效的非系统消息。

两条发布要求可能同时被检索到。接入程序须核对用户更正的时间和适用范围。若新要求完全取代旧要求且只需保留现行规则，可按旧条目标识更新正文。若新要求已单独保存，可删除失效的旧条目。[〔52〕](https://docs.mem0.ai/migration/oss-v2-to-v3)[〔72〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L982-L1208)[〔85〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L1393-L1717)[〔99〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L1829-L1903)

**托管平台 v3 在提取新条目后由 Dream 整理记忆。** 若识别出更正，Dream 将旧要求指向新要求。默认检索会用现行要求替换命中的旧要求。若新条目补全了已有事实，Dream 可将旧条目并入更完整的条目。两种操作都保留原条目，追溯时可分别要求返回被替代或已合并的条目。[〔59〕](https://docs.mem0.ai/migration/platform-v2-to-v3)[〔76〕](https://docs.mem0.ai/platform/features/dream)[〔94〕](https://docs.mem0.ai/api-reference/memory/search-memories)

Pro 及以上套餐可按项目另行开启定期归纳。用户至少有 20 条记忆才参与归纳，材料限于开启后新增且只带用户标识的条目。系统从中总结规律，另存带来源链接的新条目。[〔76〕](https://docs.mem0.ai/platform/features/dream)

**范围标识也会改变查询结果。** 在托管平台同时指定用户与 agent 时，平台默认将用户发言中的事实归给用户，将助手发言中的事实归给 agent，要同时查询双方的条目，应以 `OR` 组合条件。在托管平台关闭提取后，同一条消息可以保留这两个标识。Python 开源版常规写入也可以保留组合标识。[〔60〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L817-L966)[〔77〕](https://docs.mem0.ai/platform/features/entity-scoped-memory)[〔78〕](https://docs.mem0.ai/platform/features/direct-import)

### 个人记忆的归纳范围、更新与读取

仓库约定适合保存在 Claude Code 的项目笔记中，同一仓库的多个工作树共用笔记。Codex 本地记忆 v2 可跨仓库整合偏好，整理时需保留“仅本次发布”等限制。用 Mem0 管理业务规则时，应明确由接入程序维护现行条目，还是由托管平台识别更正。ChatGPT 通过 Dreaming 整理跨对话偏好，删除原对话后仍需检查另存的记忆。[〔44〕](https://learn.chatgpt.com/docs/customization/memories?surface=app)[〔48〕](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/stage_one_system_v2.md#L15-L35)[〔53〕](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/consolidation_v2.md#L13-L52)[〔56〕](https://code.claude.com/docs/en/memory#auto-memory)[〔57〕](https://openai.com/index/chatgpt-memory-dreaming/)[〔58〕](https://help.openai.com/en/articles/8590148-memory-in-chatgpt)[〔72〕](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L982-L1208)[〔76〕](https://docs.mem0.ai/platform/features/dream)

## 3 组织记忆

### AWS AgentCore Memory 的客户服务部署

1. **按客户归档。** 销售、客服、推荐和新用户引导四类 agent 共用一个记忆资源。同一客户沿用同一个参与者标识（`actorId`），不同会话各有会话标识（`sessionId`）。部署在 AWS Lambda 上的接入程序核对客户标识、补充元数据，再提交会话事件。[〔8〕](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)[〔34〕](https://d2908q01vomqb2.cloudfront.net/f1f836cb4ea6efb2a0b1b99f41ad8b103eff4b59/2026/12/04/agentcore_memory_architecture_v2.png)
2. **按用途保存。** 系统在组织和客户对应的路径下分别保存事实、偏好及会话摘要。事实和偏好可跨会话更新，摘要按会话分别保存。[〔8〕](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)[〔33〕](https://aws.amazon.com/blogs/machine-learning/organizing-agents-memory-at-scale-namespace-design-patterns-in-agentcore-memory/)[〔34〕](https://d2908q01vomqb2.cloudfront.net/f1f836cb4ea6efb2a0b1b99f41ad8b103eff4b59/2026/12/04/agentcore_memory_architecture_v2.png)
3. **按职责读取。** 推荐 agent 可读取偏好和事实来选择产品。客服 agent 处理退货时还可获准查阅会话摘要。客户自述“所有订单都可以全额退款”即使被记为事实，也需要客服向订单系统核实退款资格。[〔8〕](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)

### AgentCore 的写入、存储与归纳

1. **写入事件。** 接入程序用 `CreateEvent` 保存对话和工具回执。已有外部档案时，也可用 `IngestData` 直接提交提取，原文仍须回到外部档案查阅。[〔7〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔12〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-ingest-data.html)[〔66〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_ListEvents.html)
2. **保存长期记录。** AWS 示例中的三种策略分别整理事实、偏好和会话摘要。系统只归并同一完整路径下的事实。按客户存放的事实可跨会话更新。若分会话存放，查询共同父路径可以找到多份记录，系统不会在查询时重新归并它们。[〔8〕](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)[〔33〕](https://aws.amazon.com/blogs/machine-learning/organizing-agents-memory-at-scale-namespace-design-patterns-in-agentcore-memory/)
3. **情景策略从单次会话提炼经历。** 系统逐轮判断任务是否结束，把本次任务的意图、步骤、成败和处置评价写成一条长期记忆。一次会话可有多段经历。[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔91〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-episodic-prompt.html#reflection-generation-instructions)
4. **四种内置策略中，只有情景策略会从多段经历归纳反思。** 处理新经历时，系统在反思路径允许的范围内按意图查找相似的历史成功经历，与本次经历对照。若现有反思未覆盖这些经验，系统可新增或更新处置建议。经历按客户存放时，反思沿用客户路径只参考本人的经历。改用策略路径后，可在同一资源、同一策略下跨客户检索，每次选出的经历仍可能只涉及一位客户。系统直接比较已写入的经历，无须先逐人归纳。AWS 的策略指南和技术文章未给出固定的触发周期、最低经历数、最低客户数或相似度阈值。[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔19〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)[〔91〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-episodic-prompt.html#reflection-generation-instructions)

**每个阶段分别授权读取。** 核对原始回执需要事件读权和原会话标识。读取客户事实或反思需要对应路径的长期记忆读权。Strands 会话适配器会递归查询，可能把反思路径下的客户个案一并取回。只开放建议时，应把个案与反思分开存放，精确查询仅存反思的路径并限制递归访问。[〔33〕](https://aws.amazon.com/blogs/machine-learning/organizing-agents-memory-at-scale-namespace-design-patterns-in-agentcore-memory/)[〔40〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_RetrieveMemoryRecords.html)[〔62〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-gateway-fgac.html)[〔64〕](https://github.com/aws/bedrock-agentcore-sdk-python/blob/be21280fdb41dca37b2e2f0bb22f4f71a91238a3/src/bedrock_agentcore/memory/integrations/strands/session_manager.py#L277-L945)[〔66〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_ListEvents.html)

### 阿里云 PolarDB Context0 的项目群授权

1. **项目分别授权。** 阿里云官方示例中，项目 A 和 D 都授权给小王 B。授权覆盖各项目的全部记忆组，每次查询只选一组。读者名单不同的项目应分别建立成员身份。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)
2. **查个人记忆。** B 用本人密钥，省略 `include_shared` 或设为 `false`，再指定 `agent_id="work"`，只查本人的工作组。省略组名时查默认组。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)
3. **查项目证据。** B 仍用本人密钥，设置 `include_shared=true` 和 `agent_id="refund"`。指定 `source_member_id=42` 只查 A，省略来源则查 A 和 D 的同名组。要对照个人安排，接入程序需合并两次查询的结果。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)

### Context0 的成员记忆、授权读取与文档晋升

**个人和项目按成员归档，按组整理。** 接入程序以 A 的身份写入项目群消息，以 B 的身份写入个人会话。两者都可记录工具结果、补录历史消息。个人笔记也可按消息提交。各组从 L2 原文提取 L1 事实，再汇总成 L0 实体卡。自动整理事项默认关闭，开启后可跟踪任务进展。[〔24〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

**提炼深度与作用域分别划分。** 长期记忆指南区分会话、用户和工作空间三种作用域。全员适用的规范可以供整个工作空间读取。只面向部分成员的项目，则可用独立成员身份逐人授权。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔25〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/context0-agent-memory)

**成员准则供本人跨组使用。** 本人可以直接登记长期要求，无须先写入会话。系统从长期声明和事实中归纳准则时，须核验证据并与已有准则比较。冲突时保留原准则。有效准则可形成成员画像。[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

**项目授权只开放部分证据。** B 指定项目 A 和 `refund` 组后，可查已索引且可见的原文片段和有效事实。A 的实体卡、事项、准则和画像不随授权开放。查询本身不会更新 B 的个人画像，若接入程序又把结果写入个人会话，撤权时还须检查从中生成的摘要。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

若要分别跟进成员分工，可参考 EverMemOS 对群组记忆和个人记忆的划分。EverOS 开源实现可从同一段群聊并行生成群组摘要及各参与者的个人摘要。若只需核对共同决定，按项目保存一份原文即可减少重复整理和更正的工作。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔69〕](https://www.tanka.ai/blogs/memory-is-not-storage-it-is-intelligent-data)[〔70〕](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/docs/dev_docs/memory_types_guide.md#L51-L67)[〔71〕](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/src/biz_layer/mem_memorize.py#L613-L721)

**发布知识文档要由来源成员发起。** 按工作台的来源限制，B 可查阅 A 的项目证据，但不能仅凭读权代 A 提交这些记忆。按 2026 年 12 月 10 日接口手册，工作台定时功能默认关闭。启用后生成的草稿与手动提交的草稿都须目标库管理员审核。会话工具指定目标库时可请求自动审批，仍须满足会话范围、写权限和部署策略。晋升后原记忆保留，文档按目标库权限读取。[〔27〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

**已有文档可直接导入知识库。** 企业可上传规程或同步外部资料，解析并建立索引后按库权限检索，无须先生成成员记忆。[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

## 4 企业多 agent 协同选型

**选型先看接班者需要什么。** 若要从多个客户的服务经历中提炼共同方法，可先验证 AgentCore 的情景策略。应按允许共同归纳的客户范围划分资源和策略。若要让接班者凭自己的身份核对群聊原文，可先验证 Context0 的项目授权。若任务只需查阅生效规程，可直接采用有版本和权限管理的知识库。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔10〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/specify-long-term-memory-organization.html)[〔18〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔23〕](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-retrieval.html)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

**保留原始证据，限制重复转述进入长期记忆。** 发布单 PAY-61 的负责人确认流量已调至 20%，80% 仍是提议。多个 agent 转述同一建议不会增加确认依据。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)

同一 agent 既传达建议又提交执行回执时，接入程序可让 AgentCore 只跳过纯转述事件的长期提取，保留含新回执的事件供提取。若某个角色只复述已有信息，Zep Cloud 可按角色排除图谱抽取。在支持按会话设置策略的 Context0 内置 agent 中，接入程序可以为只查资料的会话关闭自动写入，保留会话历史。项目群归档另行控制。过滤范围过大也会漏掉新证据。[〔27〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)[〔30〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_CreateEvent.html)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)[〔67〕](https://help.getzep.com/v4/sdk-reference/thread/add-messages)

**轮班交接按需查询，持续协作时可增加变更通知。** 接班者可用自己的权限查 Context0 项目原文和有效事实。持续协作时，接入程序可从 Kinesis 数据流接收 AgentCore 长期记忆变更通知，再提醒相关 agent 复核。执行前仍须查实时配置和审批结果。[〔6〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)[〔68〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)

在 AWS 同一账号的同一区域内，默认每秒可写 200 次事件、检索 30 次长期记忆，同一参与者同一会话每秒最多写 5 次含对话的事件。Context0 公测资料的写入延迟只计到请求返回。应分别压测大量独立会话与同一项目集中写入，测量从提交到原文、事实首次可查的时间。另以 Context0 项目 A 同时授权 B 和 C 为例，在查询期间撤销 B 的权限，确认 B 从接口和缓存均取不到证据，C 仍可查到。[〔24〕](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)[〔29〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html)[〔39〕](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

## 来源与证据

核对日期为 2026 年 12 月 28 至 29 日。

〔1〕 [CoALA｜Sumers 等，TMLR 2024](https://arxiv.org/html/2309.02427v3#S4.SS1)

〔3〕 [LangChain｜Memory overview](https://docs.langchain.com/oss/python/concepts/memory)

〔4〕 [Mem0 论文｜Chhikara 等，2025](https://arxiv.org/pdf/2504.19413v1#page=4)

〔6〕 [阿里云 PolarDB｜Context0 项目群记忆接入最佳实践](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)

〔7〕 [AWS AgentCore｜Memory types](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)

〔8〕 [AWS｜Cross-agent semantic memory](https://aws.amazon.com/blogs/machine-learning/cross-agent-semantic-memory-with-amazon-bedrock-agentcore/)

〔10〕 [AWS AgentCore｜Specify long-term memory organization with namespaces](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/specify-long-term-memory-organization.html)

〔12〕 [AWS AgentCore｜Ingest content into long-term memory](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-ingest-data.html)

〔18〕 [AWS AgentCore｜Episodic memory strategy](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)

〔19〕 [AWS｜Build agents to learn from experiences](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)

〔23〕 [AWS Bedrock｜Knowledge Bases](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-retrieval.html)

〔24〕 [阿里云 PolarDB｜什么是上下文服务（Context0）](https://help.aliyun.com/zh/polardb/polardb-for-xscale/what-is-context0)

〔25〕 [阿里云 PolarDB｜Context0 长期记忆](https://help.aliyun.com/zh/polardb/polardb-for-xscale/context0-agent-memory)

〔27〕 [阿里云 PolarDB｜agent 操作指南](https://help.aliyun.com/zh/polardb/polardb-for-xscale/agent-operation-guide-from-the-first-conversation-to-advanced-features)

〔29〕 [AWS AgentCore｜Quotas for Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html)

〔30〕 [AWS AgentCore｜CreateEvent](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_CreateEvent.html)

〔33〕 [AWS｜Namespace design patterns](https://aws.amazon.com/blogs/machine-learning/organizing-agents-memory-at-scale-namespace-design-patterns-in-agentcore-memory/)

〔34〕 [AWS｜多 agent 共用客户记忆原图](https://d2908q01vomqb2.cloudfront.net/f1f836cb4ea6efb2a0b1b99f41ad8b103eff4b59/2026/12/04/agentcore_memory_architecture_v2.png)

〔39〕 [阿里云｜Context0 API 手册，2026-12-10](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20261210/hvulvc/Context0-API-202612109.pdf)

〔40〕 [AWS AgentCore｜RetrieveMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_RetrieveMemoryRecords.html)

〔44〕 [OpenAI｜Codex memories](https://learn.chatgpt.com/docs/customization/memories?surface=app)

〔48〕 [Codex｜逐会话提取](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/stage_one_system_v2.md#L15-L35)

〔52〕 [Mem0｜开源算法迁移](https://docs.mem0.ai/migration/oss-v2-to-v3)

〔53〕 [Codex｜整合提示词](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/memories/write/templates/memories/consolidation_v2.md#L13-L52)

〔56〕 [Anthropic｜Claude Code auto memory](https://code.claude.com/docs/en/memory#auto-memory)

〔57〕 [OpenAI｜ChatGPT memory and dreaming](https://openai.com/index/chatgpt-memory-dreaming/)

〔58〕 [OpenAI｜Memory in ChatGPT](https://help.openai.com/en/articles/8590148-memory-in-chatgpt)

〔59〕 [Mem0｜托管平台算法迁移](https://docs.mem0.ai/migration/platform-v2-to-v3)

〔60〕 [Mem0｜Python 2.2.1 写入分流](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L817-L966)

〔62〕 [AWS｜Memory 细粒度权限](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-gateway-fgac.html)

〔64〕 [AWS Python SDK｜Strands 会话适配器](https://github.com/aws/bedrock-agentcore-sdk-python/blob/be21280fdb41dca37b2e2f0bb22f4f71a91238a3/src/bedrock_agentcore/memory/integrations/strands/session_manager.py#L277-L945)

〔66〕 [AWS AgentCore｜ListEvents](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_ListEvents.html)

〔67〕 [Zep Cloud v4｜Add thread messages](https://help.getzep.com/v4/sdk-reference/thread/add-messages)

〔68〕 [AWS AgentCore｜Memory record streaming](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)

〔69〕 [Tanka｜EverMemOS 1.0 Architecture](https://www.tanka.ai/blogs/memory-is-not-storage-it-is-intelligent-data)

〔70〕 [EverOS｜Memory Types Guide](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/docs/dev_docs/memory_types_guide.md#L51-L67)

〔71〕 [EverOS｜群聊事件摘要与聚类](https://github.com/EverMind-AI/EverOS/blob/806ad0555a09245ec90ad936e848bee9c64c6a49/src/biz_layer/mem_memorize.py#L613-L721)

〔72〕 [Mem0｜Python 2.2.1 批量写入](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L982-L1208)

〔73〕 [Mem0｜Python 2.2.1 单条写入](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L1975-L2051)

〔76〕 [Mem0｜托管平台 Dream](https://docs.mem0.ai/platform/features/dream)

〔77〕 [Mem0｜托管平台的归属规则](https://docs.mem0.ai/platform/features/entity-scoped-memory)

〔78〕 [Mem0｜托管平台直接导入](https://docs.mem0.ai/platform/features/direct-import)

〔85〕 [Mem0｜Python 2.2.1 检索](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L1393-L1717)

〔91〕 [AWS｜反思生成与更新](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-episodic-prompt.html#reflection-generation-instructions)

〔94〕 [Mem0｜托管平台检索接口](https://docs.mem0.ai/api-reference/memory/search-memories)

〔99〕 [Mem0｜Python 2.2.1 更新和删除](https://github.com/mem0ai/mem0/blob/94c3fe9f238f3dbf29c9ce98643bd71eb13077cd/mem0/memory/main.py#L1829-L1903)
