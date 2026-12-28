# agent 记忆的读写与选型（简版）

## 一、记忆的形成与使用

**记忆是 agent 为后续决策保留的信息。** 请求说明操作目标，受理回执说明请求已提交。agent 读到受理回执后，还要查询执行结果，才能判断任务是否完成。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔2〕](https://arxiv.org/html/2512.13564v2)

采集取得对话、指令、工具回执或导入材料，记录来源和时间。写入时可以保留原对话或执行记录（trace），也可从中抽取事实或规则。抽取结果还要经过写入，才会成为可查的记忆。**写入时对齐**将原文或提炼结果与已有的相关记忆对比，决定新增、更新、删除或跳过。[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔5〕](https://docs.mem0.ai/api-reference/memory/add-memories)[〔6〕](https://arxiv.org/pdf/2504.19413v1#page=4)[〔26〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)

**写入后整理**可定时或在满足条件时触发。系统按需复查已有记忆，合并重复条目、清理过时信息、归纳事实或规则。对齐和整理可以独立执行，也可以先后执行。若在后台提炼，请求返回时新事实可能尚未生成。读取时可预先加载或按任务检索，使用时由 agent 判断哪些依据适用，再回答或行动。[〔2〕](https://arxiv.org/html/2512.13564v2)[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔7〕](https://docs.letta.com/agent-sdk/memory)

短期记忆包括上下文窗口或缓存中的近期对话，主要供当前会话使用。长期记忆在采集后持久保存，可跨会话读取和使用。工作记忆是 agent 围绕当前工作维护的待办、进度和中间结论，可以保存下来供后续会话恢复。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔24〕](https://arxiv.org/html/2408.09559v1)

按内容与功能划分，情景记忆保留具体事件及其经过，语义记忆表达事实、概念及其关系，程序记忆描述约束或特定任务的标准流程。一条记忆可兼有多种功能。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔2〕](https://arxiv.org/html/2512.13564v2)

## 二、个人记忆的维护与复用

### 个人记忆的读写架构

以发布任务为例。周三，发布系统确认 A 项目的生产流量为 5%。周四，agent 根据记忆回答“上次确认是 5%”。用户随后要求调至 20%，并规定后续涉及 A 项目的会话都要先查发布系统。

短期记忆保留原始请求，agent 把调至 20% 列入工作记忆的待办，把核验规则直接写入程序记忆。提交时保存发布单号。若任务中断，agent 从会话中核对目标，从工作记忆恢复进度，从个人长期记忆读取核验规则，再核对项目和环境，按发布单号查询结果。状态未明时暂停重复提交。[〔24〕](https://arxiv.org/html/2408.09559v1)[〔25〕](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)[〔35〕](https://openai.github.io/openai-agents-python/sessions/)

请求和回执一同保留为情景记忆。确认成功后，agent 才完成待办，将语义记忆中的上次确认值从 5% 更新为 20%。若执行失败，转入排查。事后可清理已完成的待办、合并重复回执，归纳核验流程并按复盘需要归档旧值。

### 个人记忆的代表架构

1. **Mem0 托管版按写入配置保存事实或原话。** 应用提交消息时，系统默认提炼事实并去重。关闭推断（`infer=false`）可逐条导入用户和助手的消息文本，系统消息会被跳过。直接导入只对同一范围内完全相同的文本去重。Dream 可合并重复的事实，识别冲突后标记被替代的旧事实。按问题搜索时，默认返回未被替代的相关记忆。单次写入不会自动保存原文和事实两份内容，完整回放还要另存原始消息。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔5〕](https://docs.mem0.ai/api-reference/memory/add-memories)[〔48〕](https://docs.mem0.ai/platform/features/dream)[〔49〕](https://docs.mem0.ai/changelog/platform)[〔52〕](https://docs.mem0.ai/platform/features/direct-import)
2. **AWS AgentCore 分别保存事件和事实。** 应用按参与者和会话写入事件，随后可按会话读回原文。语义策略生效后，后台只从新事件中的用户和助手消息提炼事实，与已有事实比较后新增、更新或跳过。应用按命名空间和问题检索长期事实。提炼完成前可以先查事件，结果只见于工具回执时须另查回执。[〔27〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔28〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-saving-and-retrieving-insights.html)[〔36〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)[〔57〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-system-prompt.html)
3. **MemoryOS 论文原型按主题归集对话。** 短期队列满时，最早的问答移入中期，按相似度归入已有主题或新建主题。访问次数、页数和最近访问时间决定主题热度。热度超过阈值后更新长期知识和特征，容量不足时淘汰热度最低的主题。回答时读取全部近期问答，中期先选主题再取相关原文，长期读取双方档案和用户特征，再检索相关的用户知识和助手特征。[〔32〕](https://aclanthology.org/2025.emnlp-main.1318.pdf)

MemoryOS 论文固定 GPT-4o-mini，移除整个中期模块后，LoCoMo 多跳题的答案 F1（综合精确率与召回率）从 **41.15 降至 12.12**。需要串联线索时可优先验证主题检索。该模块还参与对话归类和知识提炼，实验无法单独估算增加一层的收益。[〔32〕](https://aclanthology.org/2025.emnlp-main.1318.pdf)

### 存储结构与写入策略

**存储分层与内容提炼。** 本文按内容的派生关系计层。各层都能为回答提供材料，索引和标签不另计层。

1. **不分层。** OpenAI Agents SDK 和 LlamaIndex 可按标识顺序读取消息，便于核对原话，查某项事实仍要翻查历史。[〔35〕](https://openai.github.io/openai-agents-python/sessions/)[〔43〕](https://developers.llamaindex.ai/python/framework/module_guides/storing/chat_stores/)
2. **两层。** AgentCore 在写入新事件后提炼事实，Google Memory Bank 可由应用按轮或在会话结束时发起提炼。保留事件后，应用既能查事实，也能回查原文，提炼完成前查到的可能仍是旧值。[〔27〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔44〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank)
3. **三层。** MemoryOS 从主题提炼知识，EverMemOS 论文原型把经历归入场景后更新画像。两者都能借助主题或场景查找分散的经历，归类错误可能造成漏检。[〔32〕](https://aclanthology.org/2025.emnlp-main.1318.pdf)[〔45〕](https://aclanthology.org/2026.acl-long.2125.pdf)

只看可供回答的记忆时，Mem0 托管版的普通写入按一层分析。另行开启 Dream 归纳功能后，系统可定期从启用后新增且仅带用户标识的记忆提炼规律。申请启用画像测试功能后，可异步生成画像并单独读取。两者都从原记忆派生时，并列在第二层。[〔46〕](https://docs.mem0.ai/platform/features/user-profiles)[〔48〕](https://docs.mem0.ai/platform/features/dream)

**记忆分类与更新范围。** Claude Code 按专题笔记、Mem0 托管版按标签查找事实和做法，流程分散时仍须逐处修订。MIRIX 论文原型用六个组件分管情景、语义、程序等记忆。单独修订程序记忆可以保留过去的操作经过，仍须核查其他组件对旧步骤的引用。[〔8〕](https://code.claude.com/docs/en/memory)[〔33〕](https://arxiv.org/html/2507.07957v1)[〔47〕](https://docs.mem0.ai/platform/features/custom-categories)

**写入时的冲突处理。** 旧事实能否继续作为当前值使用，取决于新事实如何写入。

1. Letta 追加归档片段，LangGraph Store 用新键逐条写入，历次说法都能查到，读取时须自行判定当前值。[〔55〕](https://docs.letta.com/v1-sdk/memory/archival-memory)[〔56〕](https://docs.langchain.com/oss/javascript/langgraph/stores)
2. Google Memory Bank 和 AgentCore 语义策略可整合新旧事实，接受更正后直接更新原条目，依据不足时可能跳过。[〔26〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)[〔36〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)[〔57〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-system-prompt.html)
3. Mem0 托管版标记被替代的记忆，Zep 可结束旧关系的有效期，便于追溯。查询时须区分当前与历史。[〔11〕](https://arxiv.org/html/2501.13956v1)[〔29〕](https://help.getzep.com/searching-the-graph)[〔48〕](https://docs.mem0.ai/platform/features/dream)[〔49〕](https://docs.mem0.ai/changelog/platform)

Mem0 开源版 Python v2.2.1 的普通推断路径在提炼去重后追加，修改原条目须显式更新。2025 年论文由模型决定增删改，托管版另有后台替代机制。[〔6〕](https://arxiv.org/pdf/2504.19413v1#page=4)[〔48〕](https://docs.mem0.ai/platform/features/dream)[〔53〕](https://docs.mem0.ai/platform/platform-vs-oss)[〔54〕](https://github.com/mem0ai/mem0/blob/v2.2.1/mem0/memory/main.py)

### 读取、历史查询与保留

**上下文加载与记忆检索。** Claude Code 和 GitHub Copilot 可按仓库或路径加载规则，必读项不依赖提问用词，但会占用上下文。Mem0 和 Zep 按问题检索事实或关系，减少无关输入，换种问法却可能漏检。编程时可预先加载仓库规范，遇到报错再查相关经历。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔8〕](https://code.claude.com/docs/en/memory)[〔29〕](https://help.getzep.com/searching-the-graph)[〔38〕](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/customize-copilot/configure-custom-instructions/add-repository-instructions-in-your-ide)

LongMemEval-M 独立实验用 Stella V5 1.5B 检索 500 道题的证据，固定返回排名前十的整轮问答原文。用于匹配问题的检索键从用户原话改为原话加事实，证据召回率从 **69.2% 升至 78.4%**，只用事实则为 65.4%。保留原话并补充事实值得验证，代价是额外抽取和索引。实验未评测 Mem0 或 Zep。[〔12〕](https://arxiv.org/html/2410.10813v2)

**修订历史与时态查询。** OpenAI Agents SDK 和 LlamaIndex 可核对原话，须逐条还原经过。Google Memory Bank 的修订快照和 Mem0 托管版的替代记录便于追查改动，修改时间未必是业务生效时间。Zep 分别按事实有效期和系统获知时间查询，适合复盘迟到的回执，须维护并核实两组时间。[〔11〕](https://arxiv.org/html/2501.13956v1)[〔29〕](https://help.getzep.com/searching-the-graph)[〔35〕](https://openai.github.io/openai-agents-python/sessions/)[〔43〕](https://developers.llamaindex.ai/python/framework/module_guides/storing/chat_stores/)[〔49〕](https://docs.mem0.ai/changelog/platform)[〔58〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/revisions)

**记忆衰减、到期与删除。** OpenClaw 可降低旧笔记的检索权重，仍可能命中。Mem0 托管版到期后默认从搜索和列表隐藏，按标识仍可复查。若要限制留存期，Google Memory Bank 可配置到期删除，LangGraph Store 还可配置清扫周期。须核实删除完成时间，长期复盘所需的回执宜另存。[〔10〕](https://docs.mem0.ai/platform/features/memory-expiration)[〔30〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/setup)[〔37〕](https://docs.langchain.com/langsmith/cli)[〔59〕](https://docs.openclaw.ai/concepts/memory-search)

## 三、组织记忆的发布与复用

### 组织记忆的代表架构

1. **Context0 直接保存项目讨论。** 应用以项目身份同步获准的群消息，分组保存原文并提取事实，Dream 可继续修订。项目授权后，成员按组查询已编入索引且可见的原文和有效事实，用于交接。写入回执不保证材料已经可查。应用可另查个人记忆供当次使用，撤权后成员不能再查询项目材料。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)
2. **ShareMem 论文原型分两步更新经验。** 模型参考相近经验更新个人库，只有已采纳的增删改才交给共享模块。共享模块检索同一范围的相关经验，独立决定是否修订，个人删除不必然导致共享删除。执行时，系统在允许的范围内联合检索本人和共享经验。VitaBench 2.0 和 MemoryCode 的共享流程说明应查哪些偏好，具体值只查本人，任务开始时先查，执行中可补查。Mind2Web 没有偏好库。[〔16〕](https://arxiv.org/html/2609.32511v1)
3. **OpenCastle 经团队评审发布经验。** 接入 OpenCastle 后，Claude Code 在会话结束时自动提名，Codex 使用者可手动提名。项目笔记进入仓库工作区，个人偏好留在本机。评审合并后，仓库成员可通过索引查阅经验。Claude Code 加载标题和路径，Codex 按指令读索引。维护者可将反复使用的步骤写成团队技能，供相关编程任务加载。[〔31〕](https://www.opencastle.dev/docs/teams/)

### 写入、归纳与发布

**共享记忆的生成与筛选。** Context0 和 AgentArts 可直接处理获准的项目材料，保留讨论依据，须先排除私密内容。ShareMem 和 OpenCastle 从个人记忆中筛选，减少重复处理，未入选的失败经过须另查。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔14〕](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)[〔16〕](https://arxiv.org/html/2609.32511v1)[〔31〕](https://www.opencastle.dev/docs/teams/)

GitHub Copilot 写入时区分仓库事实与个人偏好，OpenCastle 在提名时检查归属。按内容筛选也可与分别提炼并用。AgentArts 允许项目和成员策略各自处理同一批消息，可能只更新一方。若要求同时生效，应用还需协调提交。[〔14〕](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔31〕](https://www.opencastle.dev/docs/teams/)

ShareMem 在 MemoryCode 三个子集内固定 Qwen 3.6-27B、历史对话、评测题和本人编程要求，每次合计最多检索 5 条经验。共享模块改为读取个人库采纳的变更后，两个库的建库总用量从约 **743 万降至 376 万 token**，比直接读取会话少约 49%。三个子集等权计算的编程要求符合度均分从 65.62 升至 69.32。两种方案分别建库，节省量取决于采纳比例，不能推算在线延迟。[〔16〕](https://arxiv.org/html/2609.32511v1)

**跨会话归纳与经验复用。** AWS AgentCore 在目标完成或交互结束时划分经历，限定参与者或策略范围后，跨会话查找相似的成功经历并归纳建议。参与者也可能是 agent，实际样本未必来自多人。ShareMem 根据个人库采纳的变更修订共享步骤，OpenCastle 由维护者把反复出现的教训写入技能。两者都可纳入前一步保留的失败教训。[〔16〕](https://arxiv.org/html/2609.32511v1)[〔17〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔18〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)[〔22〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)[〔31〕](https://www.opencastle.dev/docs/teams/)

AWS 从 τ²-bench 抽取客服任务，固定 Claude 3.7，比较读取具体经历与读取归纳建议的效果。改为读取建议后，四次尝试中至少成功三次的任务占比在零售场景从 43.4% 升至 55.7%，在航空场景从 43% 降至 41%。读取方式须在目标流程中验证。实验没有比较归纳时机或失败经历的筛选方式。[〔18〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)

**共享规则的发布与审核。** ChatGPT 项目编辑者修改指令或 Claude Code 管理员下发规则后，下次加载即可采用，适合已审定的要求。OpenCastle 等待评审合并后才在仓库生效，发布较晚，但可以事先剔除分支专用命令。[〔8〕](https://code.claude.com/docs/en/memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔31〕](https://www.opencastle.dev/docs/teams/)

### 访问控制、检索与撤回

**资料访问权限。** ChatGPT 共享项目和 Claude 经典项目可按角色授权。前者允许成员回查项目聊天，后者的成员聊天默认私有，复盘时需补交获准公开的依据。Context0 的授权覆盖同一项目身份下所有分组。读者名单不同时应分设项目身份，按组查询不能隔离权限。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔39〕](https://support.claude.com/en/articles/9519189-manage-project-visibility-and-sharing)[〔40〕](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)

**规则的分发范围。** GitHub Copilot 的仓库事实限于原仓库，可减少专用命令误传。OpenCastle 可将技能纳入共同基线，供其他仓库按版本引入，普通笔记不会随之传播。Claude Code 和 Windsurf 企业版可向受管设备统一部署，专用步骤须限定环境。获得规则不代表有权查阅原项目材料。[〔8〕](https://code.claude.com/docs/en/memory)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔31〕](https://www.opencastle.dev/docs/teams/)[〔60〕](https://docs.devin.ai/windsurf/plugins/cascade/memories)

**个人与共享记忆的检索范围。** ChatGPT 共享项目排除项目外的个人记忆，必要偏好须在项目内重述。Context0 和 Zep 允许应用分别查询授权来源，便于按任务取舍，也须分别检查权限。ShareMem 按适用范围确定优先级，同一级内将本人和共享经验按相关度一起排序，结果不足时才查下一级。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔16〕](https://arxiv.org/html/2609.32511v1)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔29〕](https://help.getzep.com/searching-the-graph)

ShareMem 论文表 12 用 Qwen 3.6-27B 评测 Mind2Web 网页任务。每组固定任务分配，每次合计最多检索 5 条经验。每轮 252 项任务，每步须选对元素和动作。步骤成功率先按任务等权平均，再取三个随机种子的均值。[〔16〕](https://arxiv.org/html/2609.32511v1)

1. **开放共享。** 本人没有同一网站的经验时，开放共享后步骤成功率从 **43.06% 升至 47.16%**。另一组有 98.81% 的任务已有同一网站的经验，成功率从 44.61% 降至 44.48%。各组分别建库，只能在组内比较。宜优先验证共享能否补足本人缺少的经验。[〔16〕](https://arxiv.org/html/2609.32511v1)
2. **调整排序。** 论文表 10 沿用本人没有同一网站经验的一组，两种方案都开放共享，固定经验库、任务和每次 5 条的检索上限。从仅按相似度排序改为优先选取同一网站的经验后，Qwen 从 46.22% 升至 47.16%，Gemma 4-26B 从 43.33% 降至 43.13%。两项对照共用 Qwen 的 47.16%，增益不能相加。[〔16〕](https://arxiv.org/html/2609.32511v1)

**当次读取与长期留存。** Context0 的项目材料不参与个人记忆的自动提取。离开 ChatGPT 共享项目时，成员可以主动把自己的聊天复制到新的私有项目。读取或复制都不能证明后续更正会自动写入个人长期记忆。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

**来源变化与撤回。** OpenCastle 可集中检查引用文件，GitHub Copilot 在使用前核对当前分支。AgentCore 和 Mem0 托管版可通知应用处理记忆变更，单改外部文件不会触发这类通知。[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔31〕](https://www.opencastle.dev/docs/teams/)[〔34〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)[〔61〕](https://docs.mem0.ai/platform/features/webhooks)

删除唯一来源后，Zep v4 会清理失去依据的关系，Hindsight 会删除从该文档提取的记忆。其他事件仍支持的关系在 Zep 中保留。AgentCore 删除短期事件后仍保留长期记忆，便于分别设置保留期。若需一并撤回，须另删派生记忆，并核查已复制的内容。[〔19〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/short-term-delete-event.html)[〔41〕](https://help.getzep.com/v4/deleting-data-from-the-graph)[〔42〕](https://hindsight.ai/oss/developer/api/documents)

## 来源与证据

核对日期为 2026 年 12 月 28 日。

〔1〕 [CoALA｜Sumers 等，TMLR 2024](https://arxiv.org/html/2309.02427v3#S4.SS1)

〔2〕 [Memory in the Age of AI Agents｜Hu 等](https://arxiv.org/html/2512.13564v2)

〔3〕 [LangChain｜Memory overview](https://docs.langchain.com/oss/python/concepts/memory)

〔4〕 [Mem0｜How it works](https://docs.mem0.ai/core-concepts/how-it-works)

〔5〕 [Mem0｜Add Memories](https://docs.mem0.ai/api-reference/memory/add-memories)

〔6〕 [Mem0 论文｜Chhikara 等，2025](https://arxiv.org/pdf/2504.19413v1#page=4)

〔7〕 [Letta Agent SDK｜Memory](https://docs.letta.com/agent-sdk/memory)

〔8〕 [Claude Code｜Memory](https://code.claude.com/docs/en/memory)

〔10〕 [Mem0 Platform｜Memory expiration](https://docs.mem0.ai/platform/features/memory-expiration)

〔11〕 [Zep｜A Temporal Knowledge Graph Architecture for Agent Memory](https://arxiv.org/html/2501.13956v1)

〔12〕 [LongMemEval｜Wu 等，ICLR 2025](https://arxiv.org/html/2410.10813v2)

〔13〕 [阿里云 PolarDB｜Context0 项目群记忆接入最佳实践](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)

〔14〕 [华为云 AgentArts｜记忆组织与隔离](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)

〔15〕 [GitHub Copilot｜Copilot Memory](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)

〔16〕 [ShareMem｜Learning from Others, Acting for You](https://arxiv.org/html/2609.32511v1)

〔17〕 [AWS AgentCore｜Episodic memory strategy](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)

〔18〕 [AWS｜Build agents to learn from experiences](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)

〔19〕 [AWS AgentCore｜Delete an event](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/short-term-delete-event.html)

〔20〕 [OpenAI｜Projects in ChatGPT](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

〔22〕 [AWS AgentCore｜Memory terminology](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)

〔24〕 [HiAgent｜Hierarchical Working Memory Management](https://arxiv.org/html/2408.09559v1)

〔25〕 [Anthropic｜Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)

〔26〕 [Google Cloud｜Memory Bank 的生成步骤](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)

〔27〕 [AWS AgentCore｜Memory types](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)

〔28〕 [AWS AgentCore｜Save and retrieve insights](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-saving-and-retrieving-insights.html)

〔29〕 [Zep｜Searching the Graph](https://help.getzep.com/searching-the-graph)

〔30〕 [Google Cloud｜Set up Memory Bank](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/setup)

〔31〕 [OpenCastle｜Teams](https://www.opencastle.dev/docs/teams/)

〔32〕 [MemoryOS｜Kang 等，EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1318.pdf)

〔33〕 [MIRIX｜Wang 等，2025](https://arxiv.org/html/2507.07957v1)

〔34〕 [AWS AgentCore｜Memory record streaming](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)

〔35〕 [OpenAI Agents SDK｜Sessions](https://openai.github.io/openai-agents-python/sessions/)

〔36〕 [AWS AgentCore｜Semantic memory strategy](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)

〔37〕 [LangGraph｜CLI 配置](https://docs.langchain.com/langsmith/cli)

〔38〕 [GitHub Copilot｜Repository custom instructions](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/customize-copilot/configure-custom-instructions/add-repository-instructions-in-your-ide)

〔39〕 [Anthropic｜Manage project visibility and sharing](https://support.claude.com/en/articles/9519189-manage-project-visibility-and-sharing)

〔40〕 [Anthropic｜Create and manage projects](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)

〔41〕 [Zep v4｜Deleting data from the graph](https://help.getzep.com/v4/deleting-data-from-the-graph)

〔42〕 [Hindsight｜Documents](https://hindsight.ai/oss/developer/api/documents)

〔43〕 [LlamaIndex｜Chat Stores](https://developers.llamaindex.ai/python/framework/module_guides/storing/chat_stores/)

〔44〕 [Google Cloud｜Memory Bank overview](https://docs.cloud.google.com/gemini/platform/scale/memory-bank)

〔45〕 [EverMemOS｜ACL 2026](https://aclanthology.org/2026.acl-long.2125.pdf)

〔46〕 [Mem0 Platform｜User Profiles](https://docs.mem0.ai/platform/features/user-profiles)

〔47〕 [Mem0 Platform｜Custom Categories](https://docs.mem0.ai/platform/features/custom-categories)

〔48〕 [Mem0 Platform｜Dream](https://docs.mem0.ai/platform/features/dream)

〔49〕 [Mem0 Platform｜Changelog](https://docs.mem0.ai/changelog/platform)

〔52〕 [Mem0 Platform｜Direct import](https://docs.mem0.ai/platform/features/direct-import)

〔53〕 [Mem0｜Platform vs OSS](https://docs.mem0.ai/platform/platform-vs-oss)

〔54〕 [Mem0 OSS｜v2.2.1 Memory.add](https://github.com/mem0ai/mem0/blob/v2.2.1/mem0/memory/main.py)

〔55〕 [Letta｜Archival memory](https://docs.letta.com/v1-sdk/memory/archival-memory)

〔56〕 [LangGraph｜Stores](https://docs.langchain.com/oss/javascript/langgraph/stores)

〔57〕 [AWS AgentCore｜Semantic strategy prompts](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-system-prompt.html)

〔58〕 [Google Cloud｜Memory revisions](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/revisions)

〔59〕 [OpenClaw｜Memory search](https://docs.openclaw.ai/concepts/memory-search)

〔60〕 [Windsurf｜Cascade memories and rules](https://docs.devin.ai/windsurf/plugins/cascade/memories)

〔61〕 [Mem0 Platform｜Webhooks](https://docs.mem0.ai/platform/features/webhooks)
