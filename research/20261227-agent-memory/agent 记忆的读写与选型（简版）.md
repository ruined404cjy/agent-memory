# agent 记忆的读写与选型（简版）

## 一、记忆的形成与使用

**记忆是 agent 为后续决策保留的信息。** 请求说明操作目标，受理回执说明请求已提交。agent 读到受理回执后，还要查询执行结果，才能判断任务是否完成。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔2〕](https://arxiv.org/html/2512.13564v2)

采集取得对话、指令、工具回执或导入材料，记录来源和时间。写入时可以保留原对话或执行记录（trace），也可从中抽取事实或规则。抽取只改变表达。**写入时对齐**将原文或提炼结果与已有的相关记忆对比，决定新增、更新、删除或跳过。只有实际写入才改变留存内容。[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔5〕](https://docs.mem0.ai/api-reference/memory/add-memories)[〔6〕](https://arxiv.org/pdf/2504.19413v1#page=4)[〔26〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)

**写入后整理**可定时或在满足条件时触发。系统按需复查已有记忆，合并重复条目、清理过时信息、归纳事实或规则。对齐和整理可以独立执行。若在后台提炼，请求返回时新事实可能尚未生成。读取时可预先加载或按任务检索，使用时由 agent 判断哪些依据适用，再回答或行动。[〔2〕](https://arxiv.org/html/2512.13564v2)[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔7〕](https://docs.letta.com/agent-sdk/memory)

短期记忆包括上下文窗口或缓存中的近期对话，主要供当前会话使用。长期记忆持久保存，可跨会话复用。工作记忆是 agent 围绕当前工作维护的待办、进度和中间结论，可以保存下来供后续会话恢复。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔24〕](https://arxiv.org/html/2408.09559v1)

按内容与功能划分，情景记忆保留具体事件及其经过，语义记忆表达事实、概念及其关系，程序记忆描述约束或特定任务的标准流程。一条记忆可兼有多种功能。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔2〕](https://arxiv.org/html/2512.13564v2)

## 二、个人记忆的维护与复用

**接续对话可保留原文，反复查值可另存事实。** 需要串联多次会话中的线索时，再考虑增设主题层。生产操作还要核对发布系统的回执。

### 中断后的任务恢复

周三，发布系统确认 A 项目的生产流量为 5%。周四，agent 根据记忆回答“上次确认是 5%”。用户随后要求调至 20%，并规定后续涉及 A 项目的会话都要先查发布系统。

会话保留原始请求，agent 把调至 20% 列入工作记忆的待办，把核验规则直接写入程序记忆。提交时保存发布单号。若任务中断，agent 从会话核对目标，从工作记忆恢复进度，再核对项目和环境，按原单查结果。状态未明时暂停重复提交。[〔24〕](https://arxiv.org/html/2408.09559v1)[〔25〕](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)[〔35〕](https://openai.github.io/openai-agents-python/sessions/)

请求和回执一同保留为情景记忆。确认成功后，agent 才完成待办，将语义记忆中的上次确认值从 5% 更新为 20%。若执行失败，转入排查。事后可清理已完成的待办、合并重复回执，归纳核验流程并按复盘需要归档旧值。

### 分层依据与层数

沿内容的派生关系计层，各层可以分别维护和查询。只保留一种可查内容时称为不分层。并列的功能模块不增加层数。

1. **不分层。** OpenAI Agents SDK 的 `SQLiteSession` 和 LlamaIndex 的 `SimpleChatStore` 分别按会话标识和应用指定的键续读有序消息。接续原话只需维护一份历史，查确认值还要从中找出回执。[〔35〕](https://openai.github.io/openai-agents-python/sessions/)[〔43〕](https://developers.llamaindex.ai/python/framework/module_guides/storing/chat_stores/)
2. **两层。** AgentCore 和 Google Memory Bank 都可从会话事件直接提炼长期事实，便于反复查询。前者启用语义策略后由新事件触发后台处理，只从用户和助手消息提炼，工具回执须另查。后者由应用按轮或在会话结束时发起生成。[〔27〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔28〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-saving-and-retrieving-insights.html)[〔36〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)[〔44〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank)
3. **三层。** 线索分散时，MemoryOS 和 EverMemOS 两个论文原型都增设主题层。MemoryOS 在队列满时把早期对话归入主题，热度达标后提炼长期知识。论文图 2b 固定 GPT-4o-mini，移除整个中期记忆模块后，LoCoMo 多跳题的答案 F1（综合精确率与召回率）从 41.15 降至 12.12。该模块参与归组、检索和长期知识提炼，无法单独估算增加一层的收益。低热度主题可能被淘汰，必要回执宜另存。EverMemOS 在话题切换时形成经历，归入场景后按摘要更新画像。查询时可按场景找回相关经历。[〔32〕](https://aclanthology.org/2025.emnlp-main.1318.pdf)[〔45〕](https://aclanthology.org/2026.acl-long.2125.pdf)

Mem0 Platform 默认提炼并查询事实，这条路径不分层。设为 `infer=false` 可改存原始消息，单次写入不会因此同时生成原文和事实两份记忆。申请启用画像测试功能后，系统从记忆异步生成画像，应用可分别查询事实和读取画像，按此路径计两层。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔5〕](https://docs.mem0.ai/api-reference/memory/add-memories)[〔46〕](https://docs.mem0.ai/platform/features/user-profiles)

### 内容的分类与维护

核验流程变化时，Claude Code 可按专题笔记定位规则，Mem0 Platform 可按标签筛选条目。分类维护简单，更正时要找全相关条目。若需保留旧操作经过、单独修订现行流程，MIRIX 论文原型用六个组件分管情景、语义、程序等记忆，检索时合用，跨组件引用仍需同步核对。[〔8〕](https://code.claude.com/docs/en/memory)[〔33〕](https://arxiv.org/html/2507.07957v1)[〔47〕](https://docs.mem0.ai/platform/features/custom-categories)

### 冲突事实的更正

Google Memory Bank 和启用语义策略的 AgentCore在生成时自动整合新旧事实，减少逐条修改的工作。测试与生产应分开管理，以免测试值覆盖生产值。Mem0 Platform 默认提炼、去重后追加，不同陈述可以并存。应用须核对项目、环境和发布单号，按记忆标识更正，并保留原回执。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔26〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)[〔36〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)

### 迟到回执与历史回查

假设周四 10 时，生产流量从 5% 调至 20%，agent 到 12 时才收到成功回执并更新记忆。偶尔复盘可查原文。要核对 11 时的状态，Mem0 关闭推断后可查原始消息，OpenAI Agents SDK 可续读会话。读到 11 时只能确认上次为 5%，还须读到 12 时的回执才能查明变更何时生效。[〔5〕](https://docs.mem0.ai/api-reference/memory/add-memories)[〔35〕](https://openai.github.io/openai-agents-python/sessions/)

频繁复盘时，Zep 可按两组时间直接查历史版本。按有效时间查，11 时实际已生效的是 20%。按系统时间查，11 时已知的最后确认值仍是 5%。这需要维护两组时间，推断出的生效时间还须核对回执。[〔11〕](https://arxiv.org/html/2501.13956v1)[〔29〕](https://help.getzep.com/searching-the-graph)

### 到期后的保留

Google Memory Bank、LangGraph Store 和 Mem0 Platform 默认均可长期保留记忆。为临时偏好设定期限后，Google Memory Bank 到期即停止检索，随后删除。LangGraph Store 按周期清除过期条目。Mem0 Platform 的常规搜索和列表跳过到期条目，偶尔复核时仍可按标识取回，彻底移除须另行删除。复盘所需回执宜单独留存。[〔10〕](https://docs.mem0.ai/platform/features/memory-expiration)[〔30〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/setup)[〔37〕](https://docs.langchain.com/langsmith/cli)

### 规则加载与经验检索

编程时，Claude Code 和 GitHub Copilot 可加载仓库通用规则，涉及特定文件时再加载路径规则。必读项不依赖问法，但会持续占用上下文。[〔8〕](https://code.claude.com/docs/en/memory)[〔38〕](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/customize-copilot/configure-custom-instructions/add-repository-instructions-in-your-ide)

偶尔查阅的排错经验可通过 Mem0 或 Zep 按问题检索，减少无关输入。若换种问法就容易漏查，可给原话补充检索线索。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔29〕](https://help.getzep.com/searching-the-graph)

LongMemEval-M 独立实验未评测 Mem0 或 Zep 的产品接口。研究在 500 道题上用 Stella V5 1.5B 检索，始终取前十项，每项返回一轮对话原文。检索键从用户原话改为原话加抽取的事实，前十条证据召回率从 69.2% 升至 78.4%。仅用事实替换原话时降至 65.4%。这组结果支持保留原话并试验扩充检索键，具体应用还要衡量抽取开销。[〔12〕](https://arxiv.org/html/2410.10813v2)

## 三、组织记忆的发布与复用

**交接结果可选存回执，复盘原因还要保留决策依据。** 多个项目可以共用核验流程，仓库专用命令要分别确认。

### 项目材料与规则发布

**回执的收录。** ChatGPT 共享项目和 Claude 经典项目的编辑者可只上传最终回执，遗漏要由成员补齐。若还需保留前后讨论，应用可按 Context0 的接入方案，以获授权的项目身份同步选定群的消息，区分提议值与确认值。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔39〕](https://support.claude.com/en/articles/9519189-manage-project-visibility-and-sharing)[〔40〕](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)

**内容的归属。** GitHub Copilot 在形成记忆时区分仓库事实与用户偏好，OpenCastle 在提名时按已有标记筛选项目笔记。这样可把核验流程交给项目，把阅读偏好留给本人。若两边都需要完整讨论，AgentArts 可让项目策略和项目内成员策略分别提炼同一批消息。两边可能重复处理，未必都产生记忆或同时生效。[〔14〕](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔31〕](https://www.opencastle.dev/docs/teams/)

**直接读会话。** Context0 和 AgentArts 可直接从群消息或会话提炼项目事实，便于尽早交接，须先排除私密内容。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔14〕](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)

**先筛选再共享。** OpenCastle 可从本机项目笔记提名，ShareMem 论文原型只处理个人库采纳的变更，可能漏掉未入选的做法。ShareMem 在 MemoryCode 三个子集内固定 Qwen 3.6-27B、对话、题目、本人编程要求和每次最多 5 条的检索上限。共享模块从直接读会话改为读已采纳的变更后，个人与共享建库总用量从约 743 万降至 376 万 token，约少 49%。两种方案分别建库，按对话和子集逐级等权平均，代码满足要求的百分制得分从 65.62 升至 69.32。节省量取决于变更采纳比例，未计人工评审。[〔16〕](https://arxiv.org/html/2609.32511v1)[〔31〕](https://www.opencastle.dev/docs/teams/)

**发布条件。** 已审定的规则可由 ChatGPT 编辑者直接写入共享项目指令，或由管理员通过 Claude Code 下发至受管设备，须写清适用环境。OpenCastle 可在 Claude Code 会话结束时自动提名，也可由成员手动提名。团队能在评审时剔除分支专用命令，经验要等合并后才在仓库共享。[〔8〕](https://code.claude.com/docs/en/memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔31〕](https://www.opencastle.dev/docs/teams/)

### 经验归纳与复用范围

**相似经历的归纳。** AgentCore 逐轮判断目标是否完成或交互是否结束，在一次会话内划出经历。新经历形成后，系统在同一参与者或同一策略内查找意图相近的成功经历，归纳做法。参与者也可能是 agent，扩大范围未必实际用到多人的经验。[〔17〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔18〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)[〔22〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)

AWS 在 τ²-bench 固定 Claude 3.7，比较读取具体经历与读取归纳建议的效果。改读建议后，四次尝试中至少成功三次的任务占比在零售场景从 43.4% 升至 55.7%，在航空场景从 43% 降至 41%。流程严格时，宜保留具体步骤。这项实验没有比较归纳时机。[〔18〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)

**入选条目的归纳。** OpenCastle 维护者可把反复提名的做法并入团队技能。ShareMem 在个人库采纳变更后查找相近的共享经验，按需修订步骤。只看入选条目可能遗漏失败经过。[〔16〕](https://arxiv.org/html/2609.32511v1)[〔31〕](https://www.opencastle.dev/docs/teams/)

**复盘依据。** ChatGPT 可查共享项目聊天，Context0 可查已同步的群消息。若讨论记录了调流原因，可对照回执核实谁批准了变更。Claude 经典项目共享知识库时，成员聊天仍默认私有。只上传回执可核实结果为 20%，解释原因还须补入获准的决策记录。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔39〕](https://support.claude.com/en/articles/9519189-manage-project-visibility-and-sharing)

**读取授权。** ChatGPT 和 Claude 经典项目可将查看与编辑权限分开，便于多人查阅、少数人维护。Context0 按来源身份授权，覆盖该身份下各组。读者不同宜分设身份，撤权可阻止后续查询，应用还须停用已取回的材料。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔39〕](https://support.claude.com/en/articles/9519189-manage-project-visibility-and-sharing)

**跨仓库复用。** OpenCastle 可由多个仓库引入共同基线，须处理版本冲突。Claude Code 可统一下发核验流程，须限定适用环境。GitHub Copilot 的仓库事实限原仓库使用，派生仓库需重新核实专用命令。共用核验流程的成员仍须另获授权才能查看项目回执。[〔8〕](https://code.claude.com/docs/en/memory)[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔31〕](https://www.opencastle.dev/docs/teams/)

### 当次调用与后续更正

**当次合用。** 采用 Context0 时，应用分别查询本人偏好和项目回执，当次合用，便于分开核对权限。ShareMem 让个人与共享经验共用检索名额，共享条目可能挤掉个人经验。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔16〕](https://arxiv.org/html/2609.32511v1)

**共享经验的适用条件。** ShareMem 表 12 用 Qwen 3.6-27B 评测分给 20 名模拟用户的 Mind2Web 网页任务。每组固定任务分配，每次最多取 5 条经验。本人没有同站经验时，开放共享后步骤成功率从 43.06% 升至 47.16%。另一组有 98.81% 的任务已有同站经验，成功率从 44.61% 降至 44.48%。每轮评测 252 项任务，每步须选对页面元素和动作，先按任务等权平均，再取三轮均值。各组分别建库，只能在组内比较开放共享前后的结果。[〔16〕](https://arxiv.org/html/2609.32511v1)

**合用时的排序。** ShareMem 论文表 10 在 Mind2Web 中选取本人没有同站经验的一组，固定经验库、任务和 5 条上限，两种排序都可用个人与共享经验。相似度混排改为同站优先后，步骤成功率在 Qwen 上从 46.22% 升至 47.16%，在 Gemma 4-26B 上从 43.33% 降至 43.13%。表 10 和表 12 共用 Qwen 的 47.16%，开放共享和改变排序的差值不能相加。编程团队宜在目标模型上另测同仓库优先的效果。[〔16〕](https://arxiv.org/html/2609.32511v1)

**项目内隔离。** ChatGPT 共享项目隔离项目外的个人记忆，必要的偏好须在项目内说明。成员离开时可主动将自己的聊天复制到新私有项目。当次合用和主动复制都不足以证明项目规则会自动回写个人长期记忆。另存副本时宜记录来源和版本，便于日后更正或撤回。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔16〕](https://arxiv.org/html/2609.32511v1)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

**复核时机。** OpenCastle 可集中排查引用文件已变的经验，AgentCore 可推送长期记忆变更通知，维护者仍须自行更正副本。分支频繁变化时，GitHub Copilot 在准备采用仓库事实时按当前分支核对代码引用，仍可能漏判。[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔21〕](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/)[〔31〕](https://www.opencastle.dev/docs/teams/)[〔34〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)

**撤回范围。** Zep v4 和 Hindsight 可随来源清理派生记忆。前者保留仍受其他事件支持的节点和关系，后者随文档删除从中提取的记忆。两者都需另查导出的副本。AgentCore 则分开清理，删除短期事件后仍保留长期记忆。若需一并撤回，须按来源另行删除。[〔19〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/short-term-delete-event.html)[〔34〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)[〔41〕](https://help.getzep.com/v4/deleting-data-from-the-graph)[〔42〕](https://hindsight.ai/oss/developer/api/documents)

高可用生产环境应保留独立核验途径。记忆服务不可用时，按发布单号查询发布系统。若仍无法核实状态或操作权限，应暂停变更并转人工复核。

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

〔21〕 [GitHub Engineering｜Building an agentic memory system for GitHub Copilot](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/)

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
