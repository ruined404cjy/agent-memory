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

请求、回执和排查经过分散在几次会话中。沿内容的派生关系计层，每层都能单独维护和查询，并列的功能模块不增加层数。

1. **不分层。** OpenAI Agents SDK 和 LlamaIndex 可按会话或指定标识续读原话。复盘时可核对原意，查确认值还要找到相应会话和回执。[〔35〕](https://openai.github.io/openai-agents-python/sessions/)[〔43〕](https://developers.llamaindex.ai/python/framework/module_guides/storing/chat_stores/)
2. **两层。** 从会话提炼事实后可直接查到 20%，生成前可能仍查到 5%。AgentCore 启用语义策略后由新事件触发后台提炼，只处理用户和助手消息，单独的工具回执须另查。Google Memory Bank 由应用按轮或在会话结束时发起提炼。[〔27〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔28〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-saving-and-retrieving-insights.html)[〔36〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)[〔44〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank)
3. **三层。** MemoryOS 论文原型在队列满时把早期对话归入主题，从高热度主题提炼知识，容量不足时淘汰低热度主题。EverMemOS 论文原型在话题切换时形成经历，归入场景后按摘要更新画像。按主题查询可串联线索，归错主题或淘汰后可能漏查，重要回执宜另存。[〔32〕](https://aclanthology.org/2025.emnlp-main.1318.pdf)[〔45〕](https://aclanthology.org/2026.acl-long.2125.pdf)

MemoryOS 论文固定 GPT-4o-mini，移除整个中期模块后，LoCoMo 多跳题的答案 F1（综合精确率与召回率）从 41.15 降至 12.12。模块同时参与归组、检索和提炼，无法单独估算增加一层的收益。[〔32〕](https://aclanthology.org/2025.emnlp-main.1318.pdf)

Mem0 托管版默认提炼事实，关闭推断（`infer=false`）可改存用户和助手的消息文本。单用其中一路只查一层，无法据此回放完整 trace。另开 Dream 归纳功能可定期从合格记忆提炼规律。申请启用画像测试功能后，可异步生成画像并单独读取。规律和画像可并存，都从事实派生时合计仍为两层。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔5〕](https://docs.mem0.ai/api-reference/memory/add-memories)[〔46〕](https://docs.mem0.ai/platform/features/user-profiles)[〔48〕](https://docs.mem0.ai/platform/features/dream)[〔52〕](https://docs.mem0.ai/platform/features/direct-import)

### 核验流程的单独修订

若将“直接重试”改为“先查原单”，Claude Code 可按专题笔记查找，Mem0 托管版可按标签筛选。无需另设模块，但分散的旧步骤仍要逐处改，换标签不会改写内容。MIRIX 论文原型用六个组件分管情景、语义、程序等记忆，可只改程序记忆，保留上次重试的经过。其他组件引用的旧步骤仍须核查。[〔8〕](https://code.claude.com/docs/en/memory)[〔33〕](https://arxiv.org/html/2507.07957v1)[〔47〕](https://docs.mem0.ai/platform/features/custom-categories)

### 确认新值后的旧值处理

生产流量从 5% 调至 20%，回执已核实。再查现值时，旧值有三种去向。

1. **两值并存。** Letta 追加归档片段，LangGraph Store 逐次用新键写入，便于复查，须自行判定现值。[〔55〕](https://docs.letta.com/v1-sdk/memory/archival-memory)[〔56〕](https://docs.langchain.com/oss/javascript/langgraph/stores)
2. **采信新值后改为 20%。** Google Memory Bank 和 AgentCore 语义策略可整合同一事实，省去反复判读，须防测试值覆盖生产值。[〔26〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)[〔36〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)[〔57〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-system-prompt.html)
3. **5% 失效，20% 有效。** Mem0 托管版的 Dream 自动识别替代关系，默认搜索排除被替代项。Zep 可结束旧关系的有效期。两者都便于追溯，须核实失效标记是否正确。[〔11〕](https://arxiv.org/html/2501.13956v1)[〔29〕](https://help.getzep.com/searching-the-graph)[〔48〕](https://docs.mem0.ai/platform/features/dream)[〔49〕](https://docs.mem0.ai/changelog/platform)

Mem0 开源版（OSS）Python v2.2.1 的普通写入经提炼、去重后追加，修改原条目须由应用按标识显式更新。2025 年论文中由模型决定增删改的算法与该版本不同。[〔6〕](https://arxiv.org/pdf/2504.19413v1#page=4)[〔53〕](https://docs.mem0.ai/platform/platform-vs-oss)[〔54〕](https://github.com/mem0ai/mem0/blob/v2.2.1/mem0/memory/main.py)

### 迟到回执与历史回查

若周四 10 时变更生效，12 时才收到回执并更新记忆，复盘 11 时的决策就要区分实际值与当时已知值。

1. **查原话。** OpenAI Agents SDK 和 LlamaIndex 可核对原意。读到 11 时只知上次为 5%，还须翻查 12 时的回执才能确定生效时间。[〔35〕](https://openai.github.io/openai-agents-python/sessions/)[〔43〕](https://developers.llamaindex.ai/python/framework/module_guides/storing/chat_stores/)
2. **查修订或替代项。** Google Memory Bank 可查修订快照，Mem0 托管版可在搜索中纳入被替代项。两者都能追查 5% 改为 20% 的记录。仅凭修订时间或事件时间排序仍无法确定 11 时的实际值。[〔49〕](https://docs.mem0.ai/changelog/platform)[〔51〕](https://docs.mem0.ai/platform/features/temporal-reasoning)[〔58〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/revisions)
3. **按两组时间查。** Zep 按有效期查得 11 时已生效的 20%，按系统获知时间查得当时已知的 5%。频繁复盘可直接查询，须维护两组时间并核实推断出的生效时间。[〔11〕](https://arxiv.org/html/2501.13956v1)[〔29〕](https://help.getzep.com/searching-the-graph)

### 临时说明的保留与清理

同一条临时说明存放 30 天，期间未读。假定设有期限的方案均已过期。

1. OpenClaw 在混合检索中将带日期的笔记权重减半，可减少干扰，仍可命中并读取原文。[〔59〕](https://docs.openclaw.ai/concepts/memory-search)
2. Mem0 托管版到期后默认从搜索和列表隐藏，仍可按标识复查。可选的检索衰减只调整得分。[〔10〕](https://docs.mem0.ai/platform/features/memory-expiration)[〔50〕](https://docs.mem0.ai/platform/features/memory-decay)
3. 设定期限后，Google Memory Bank 到期停止检索并删除，LangGraph Store 还要配置清扫周期。为避免复查时默认续期，可关闭读取续期再测。清除后不可读，保留期有上限时须验证删除时间。[〔30〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/setup)[〔37〕](https://docs.langchain.com/langsmith/cli)

### 规则加载与经验检索

改发布脚本时，即使只提到报错，Claude Code 和 GitHub Copilot 仍可按仓库或路径加载核验规则，代价是占用上下文。Mem0 和 Zep 可按报错检索经历，减少无关输入，但换种问法可能漏查。加载和检索可以合用。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔8〕](https://code.claude.com/docs/en/memory)[〔29〕](https://help.getzep.com/searching-the-graph)[〔38〕](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/customize-copilot/configure-custom-instructions/add-repository-instructions-in-your-ide)

LongMemEval-M 独立实验用 Stella V5 1.5B 检索 500 道题的证据，固定返回前十轮对话原文。检索键仅用事实、仅用原话、原话加事实时，证据召回率分别为 65.4%、69.2%、78.4%。漏检时可试用原话加事实，并核算抽取开销。该实验未评测 Mem0 或 Zep。[〔12〕](https://arxiv.org/html/2410.10813v2)

## 三、组织记忆的发布与复用

**交接结果可选存回执，复盘原因还要保留决策依据。** 多个项目可以共用核验流程，仓库专用命令要分别确认。

### 项目材料与规则发布

**共享端的取材时机。** 讨论中已有成功回执和首次失败的原因，个人库尚未更新，也无人提名。

1. Context0 和 AgentArts 已可从获准的群消息或会话取材，可提前准备交接，须排除私密内容。成员何时能查到还须另测。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔14〕](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)
2. ShareMem 论文原型只读个人库采纳的增删改，可减少重复提炼。若只采纳成功结果，共享端就看不到失败经过。[〔16〕](https://arxiv.org/html/2609.32511v1)
3. OpenCastle 可在会话结束时自动提名，也可手动提名。失败教训能单独提交评审，未提名的经验暂不共享。[〔31〕](https://www.opencastle.dev/docs/teams/)

ShareMem 在 MemoryCode 三个子集内固定 Qwen 3.6-27B、对话、题目、本人编程要求和每次 5 条的检索上限。共享模块从读会话改为读已采纳的变更，个人与共享建库合计从约 743 万降至 376 万 token，约少 49%。两种方案分别建库，三个子集等权计算的编程要求符合度均分从 65.62 升至 69.32。仍须另查遗漏的经历。节省量取决于采纳比例，未计人工评审。[〔16〕](https://arxiv.org/html/2609.32511v1)

**个人偏好与项目规则的归属。** 同一段话既说“我希望先看摘要”，又要求“发布前先查系统”。GitHub Copilot 写入时区分归属，OpenCastle 提名时筛选项目笔记。偏好归本人，核验规则归项目，错标仍可能误传。[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔31〕](https://www.opencastle.dev/docs/teams/)

按归属分配可与双策略提炼并用。AgentArts 的项目和成员策略可分别读完整讨论，提炼后再限制共享。两边可能重复处理，各自写入不同记忆，也可能只更新一边。若要求同时生效，须另行协调提交。[〔14〕](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)

**规则生效的时点。** 一条核验规则附有分支专用命令。ChatGPT 编辑者修改项目指令或 Claude Code 管理员下发设备指令后，其他成员下次加载即可采用，适合已审定的规则，发布前须限定分支。OpenCastle 要等提名经评审合并后才共享，可剔除专用命令，等待期间其他成员仍用原规则。[〔8〕](https://code.claude.com/docs/en/memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔31〕](https://www.opencastle.dev/docs/teams/)

### 经验归纳与复用范围

**失败教训能否入选。** 多次发布中，有的查单后成功，有的以失败告终。AgentCore 逐轮判断目标是否完成或交互是否结束，在一次会话内划出经历。随后限定同一参与者或同一策略，跨会话查找意图相近的成功经历，便于归纳有效步骤。单独失败的经历不在这批样本中。参与者也可能是 agent，跨参与者未必涉及多人。[〔17〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔18〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)[〔22〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)

ShareMem 可据个人库采纳的变更修订共享步骤，OpenCastle 维护者可把反复提名的做法并入团队技能。两者都能纳入已总结的失败教训，但未入选的原因仍须查原始材料。[〔16〕](https://arxiv.org/html/2609.32511v1)[〔31〕](https://www.opencastle.dev/docs/teams/)

AWS 在 τ²-bench 固定 Claude 3.7，比较读取具体经历与读取归纳建议的效果。改读建议后，四次尝试中至少成功三次的任务占比在零售场景从 43.4% 升至 55.7%，在航空场景从 43% 降至 41%。读取方式须在目标流程中验证。实验没有比较归纳时机或失败经历的筛选方式。[〔18〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)

**复盘能查到的依据。** 回执只写结果为 20%，原因只见于讨论。ChatGPT 共享项目可同时收录回执和项目聊天，Context0 可查获准同步的群消息。成员能对照讨论查明原因，仍须核实谁作了决定。Claude 经典项目的成员聊天默认私有。只上传回执可限制公开内容，同事只能确认结果，复盘时要补交决策记录。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔39〕](https://support.claude.com/en/articles/9519189-manage-project-visibility-and-sharing)[〔40〕](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)

**只向生产组开放回执。** ChatGPT 和 Claude 经典项目可单建项目，授予生产组查看权，改指令还需编辑权，撤权须检查群组授权。Context0 对来源身份的授权覆盖该身份下全部分组，便于统一管理。若生产组和测试组须分别撤权，应分设来源身份，查询时筛选组名无法隔离权限。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔39〕](https://support.claude.com/en/articles/9519189-manage-project-visibility-and-sharing)

**核验规则的分发范围。** 同一受管设备上，规则源自仓库 A，只有 A、B 引入共同基线。

1. GitHub Copilot 的仓库事实只供 A 使用，可防止专用命令误传，其他仓库须另行配置。[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)
2. OpenCastle 的基线指令供 A、B 使用，便于分批采用，C 须另行引入。[〔31〕](https://www.opencastle.dev/docs/teams/)
3. Claude Code 和 Windsurf 企业版的设备指令可覆盖 A、B、C，便于统一部署，专用步骤须限定条件。收到规则不代表有权查 A 的回执。[〔8〕](https://code.claude.com/docs/en/memory)[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔60〕](https://docs.devin.ai/windsurf/plugins/cascade/memories)

### 当次调用与后续更正

**先确定可用来源，再分配检索名额。** 同一网站的七条操作经验中，项目外有两条个人经验，项目内有五条。按相关度从高到低依次为个人甲、项目 1 至 5、个人乙。以下假设应用最多取五条，未对产品做同题实测。

1. 允许合用时，应用可用 Context0 或 Zep 分别查询两类来源。为个人预留两条可让甲、乙和项目 1 至 3 入选。这样能保留乙，但要分别查询，且比合排少取项目 4。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔29〕](https://help.getzep.com/searching-the-graph)
2. 同样允许合用时，ShareMem 在同站经验中按相关度合排，甲和项目 1 至 4 入选。名额随排名变化，乙落选。[〔16〕](https://arxiv.org/html/2609.32511v1)
3. ChatGPT 共享项目排除项目外个人记忆，只有项目 1 至 5 符合来源条件。回答依据限于项目，必要偏好须在项目内重述。[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

当次合用不代表自动回写个人长期记忆。离开 ChatGPT 共享项目时，成员可主动将自己的聊天复制到新私有项目。原件更正或撤回后，还须另查副本。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔16〕](https://arxiv.org/html/2609.32511v1)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

**共享的效果。** ShareMem 论文表 12 用 Qwen 3.6-27B 评测 Mind2Web 网页任务。每组固定任务分配，每次最多取 5 条。每轮 252 项任务，每步须选对元素和动作，先按任务等权平均，再取三个随机种子的均值。本人无同站经验时，开放共享后步骤成功率从 43.06% 升至 47.16%。另一组有 98.81% 的任务已有同站经验，成功率从 44.61% 降至 44.48%。各组分别建库，宜优先验证共享能否补足缺少的经验。[〔16〕](https://arxiv.org/html/2609.32511v1)

**排序的效果。** 表 10 沿用本人无同站经验的一组，两边均开放共享，固定经验库、任务和 5 条上限。相似度混排改为同站优先后，Qwen 从 46.22% 升至 47.16%，Gemma 4-26B 从 43.33% 降至 43.13%。两项对照共用 Qwen 的 47.16%，4.10 和 0.94 个百分点不能相加。实验未比较预留名额和合排。[〔16〕](https://arxiv.org/html/2609.32511v1)

**旧指令的复核时机。** 发布脚本已改，记忆仍保留旧命令。

1. AgentCore 的长期记忆通知和 Mem0 托管版的事件通知（Webhooks）可供副本维护者订阅。单改脚本不会触发这些通知。记忆更正后，接收方仍须定位并更新副本。[〔34〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)[〔61〕](https://docs.mem0.ai/platform/features/webhooks)
2. 运行 OpenCastle 的 `doctor` 可集中发现引用文件有变，便于提前排查。维护者还须判断旧命令是否失效。[〔31〕](https://www.opencastle.dev/docs/teams/)
3. GitHub Copilot 准备采用仓库事实时才核对当前分支的代码引用。这样省去遍查各分支的成本，未用到的旧指令仍可能留在库中。[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔21〕](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/)

**删除唯一来源后的结果。** Zep v4 会清理失去唯一依据的关系，Hindsight 会删除从该文档提取的记忆，减少遗漏。若另有事件支持同一事实，Zep 会保留相应关系。共享摘要和外部副本仍须另查。AgentCore 删除短期事件后保留长期记忆，便于单独设定保留期。若需同步撤回，须另行删除。[〔19〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/short-term-delete-event.html)[〔34〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)[〔41〕](https://help.getzep.com/v4/deleting-data-from-the-graph)[〔42〕](https://hindsight.ai/oss/developer/api/documents)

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

〔48〕 [Mem0 Platform｜Dream](https://docs.mem0.ai/platform/features/dream)

〔49〕 [Mem0 Platform｜Changelog](https://docs.mem0.ai/changelog/platform)

〔50〕 [Mem0 Platform｜Memory decay](https://docs.mem0.ai/platform/features/memory-decay)

〔51〕 [Mem0 Platform｜Temporal reasoning](https://docs.mem0.ai/platform/features/temporal-reasoning)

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
