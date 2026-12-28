# agent 记忆的读写与选型（简版）

## 一、记忆的形成与使用

记忆是 agent 为后续决策保留的信息。采集取得对话、指令、工具回执或导入材料，标明出处和时间。写入可直接保存原文，也可先抽取事实或规则。抽取结果仍待确认，新增、更新或删除生效才改变记忆。[〔2〕](https://arxiv.org/html/2512.13564v2)[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔5〕](https://docs.mem0.ai/api-reference/memory/add-memories)

写入时可对齐新旧记忆，决定新增、更新、删除或跳过。写入后可按计划或在容量不足时整理，合并重复内容、归纳方法或清理失效记忆。两者可独立启用。整理无须新输入，后台处理允许请求先返回。[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔6〕](https://arxiv.org/pdf/2504.19413v1#page=4)[〔7〕](https://docs.letta.com/agent-sdk/memory)

读取时可预先加载记忆或按任务检索。使用时，agent 判断依据是否适用，再回答或行动。回执仅表明已受理时，还须核验结果。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔2〕](https://arxiv.org/html/2512.13564v2)

短期记忆限当前会话复用，长期记忆可跨会话复用。工作记忆是 agent 主动维护的待办、进度和中间结论，也可保存供后续会话恢复。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)

按内容看，情景记忆保留事件经过，语义记忆表达事实与关系，程序记忆规定在什么条件下如何做。同一段经历可以包含三类内容。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)

## 二、个人记忆的保存与复用

**中断后先核对进度。** 周三，发布系统确认 A 项目流量为 5%。周四，agent 根据记忆回答“上次确认是 5%”。用户要求调至 20%，并规定此后涉及 A 项目的会话先查发布系统。

原会话保留请求和回执。agent 将调至 20% 列为待办，提交时保存发布单号。中断后核对项目和环境，按原单查结果，状态不明时暂停重复提交。情景记忆保留成败经过。语义记忆表达事实，确认成功才将上次确认值改为 20%。程序记忆规定行动条件，核验规则可直接保存。整理时移除已完成的待办，归档旧值。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔24〕](https://arxiv.org/html/2408.09559v1)[〔25〕](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)

**层数取决于哪些内容需要独立查询。**

1. OpenAI Agents SDK 的 `SQLiteSession` 按会话标识读写消息和工具结果，这条历史路径不分层。恢复暂停的执行还需保存运行状态。[〔35〕](https://openai.github.io/openai-agents-python/sessions/)
2. AWS AgentCore 语义策略分两层。事件原文按会话查，长期事实按语义查。后台只从用户和助手消息中提炼事实，回执须另查。[〔27〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔28〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-saving-and-retrieving-insights.html)[〔36〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/semantic-memory-strategy.html)
3. MemoryOS 论文用三层串联线索。短期队列可读近期对话，满后将最早对话移入中期库，按主题查原文。热度达标后提炼到长期库，可查偏好和事实。低热度主题可能被淘汰，回执宜另存。[〔32〕](https://aclanthology.org/2025.emnlp-main.1318.pdf)

MemoryOS 图 2b 固定 GPT-4o-mini，LoCoMo 多跳题的答案 F1（综合精确率与召回率）从完整系统的 41.15 降至移除中期模块后的 12.12。聚合与检索同时改变，分差不能只归于层数。[〔32〕](https://aclanthology.org/2025.emnlp-main.1318.pdf)

编程时可用 Claude Code 专题笔记合写命令和排错经过，命令变化后逐段复核。若经过、事实与规则的更新周期不同，可参照 MIRIX 论文分组件维护，检索时合用。[〔8〕](https://code.claude.com/docs/en/memory)[〔33〕](https://arxiv.org/html/2507.07957v1)

**更正与回查。** Mem0 默认提炼去重后追加，应用按标识更正。Google Memory Bank 自动整合同一范围的新旧事实，须分清测试与生产环境。核对原话可在 Mem0 关闭推断后保存消息。常处理迟到的回执，可用 Zep 分查事实何时生效、系统何时获知。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔5〕](https://docs.mem0.ai/api-reference/memory/add-memories)[〔26〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)[〔29〕](https://help.getzep.com/searching-the-graph)

**保留与读取。** Mem0 默认长期保留，到期退出常规检索，仍可按标识查回。Memory Bank 默认不到期，设定期限后到期不可检索，随后删除。Claude Code 启动时加载通用规则，按路径加载目录规则。偶用经验可通过 Mem0 按问题检索，减少无关输入。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔8〕](https://code.claude.com/docs/en/memory)[〔10〕](https://docs.mem0.ai/platform/features/memory-expiration)[〔30〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/setup)

独立评测 LongMemEval-M 用 Stella V5 1.5B 检索，固定返回整轮原文。检索键从用户原话扩充为原话加抽取的事实，前十条证据召回率从 69.2% 升至 78.4%。[〔12〕](https://arxiv.org/html/2410.10813v2)

## 三、组织记忆的发布与复用

应用可用 Context0 项目身份同步群内回执与讨论，保留语境。ChatGPT 项目编辑者可只上传核实后的回执，遗漏须补齐。参照 GitHub Copilot 按适用对象分流，“发布前核验”归项目，“这次由我执行”留给本人。AgentArts 可按项目和项目内成员分别提炼整段讨论，未保证生成两份记忆或同时生效。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔14〕](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

AgentArts 直接处理原会话，须筛去私密信息。ShareMem 论文原型从个人库采纳的变更中筛选共享方法。管理员可通过 Claude Code 向受管设备下发已确认的规则。OpenCastle 支持会话结束时自动提名和手动提名，代码评审可筛除分支专用命令，合并后再共享。[〔8〕](https://code.claude.com/docs/en/memory)[〔14〕](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)[〔16〕](https://arxiv.org/html/2609.32511v1)[〔31〕](https://www.opencastle.dev/docs/teams/)

ShareMem 表 4 和表 9 在 MemoryCode 三个子集内固定 Qwen 3.6-27B、对话、题目、偏好和检索预算。共享模块从直接读会话改为只读取个人库已采纳的变更，含个人阶段的建库用量从约 743 万降至 376 万 token，少约 49%。按适用规则给代码评分，再按对话、子集逐级等权平均，得分从 65.62 升至 69.32。两组分别建库，未计人工评审。[〔16〕](https://arxiv.org/html/2609.32511v1)

**优先验证共享能否补足经验。** AgentCore 逐轮判断目标是否完成或交互是否结束，形成经历后在同一参与者或策略内找意图相近的成功经历，归纳方法。参与者也可能是 agent，未必跨人。ShareMem 共享操作步骤，另查本人偏好，采用前还须核对适用条件。[〔16〕](https://arxiv.org/html/2609.32511v1)[〔17〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔18〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)[〔22〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)

ShareMem 表 12 用 Qwen 在 Mind2Web 模拟 20 名用户，每轮评测相同的 252 项任务，每次最多取 5 条，不单独输入个人偏好。每步须选对元素和动作，按任务等权平均后取三轮均值。本人无同站经验时，共享后步骤成功率从 43.06% 升至 47.16%。另一组有 98.81% 的任务已有同站经验，共享后低 0.13 个百分点。各组重新分配任务并建库，不能据此设定门槛。[〔16〕](https://arxiv.org/html/2609.32511v1)

复盘 A 项目为何调至 20%，只取回执可核实结果，解释原因还需获准的处置经历。Context0 项目授权覆盖各分组，读者不同须分设身份。ChatGPT 按角色区分查阅与编辑权。派生仓库不继承 Copilot 仓库事实。OpenCastle 可显式引入共用规范，须处理版本冲突。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔17〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔31〕](https://www.opencastle.dev/docs/teams/)

Context0 分别查询本人偏好与项目证据，当次合用。ShareMem 联合检索个人与共享经验。ChatGPT 共享项目不读项目外的个人记忆，离开时可将本人聊天复制到新私有项目。项目内读取和显式复制均不能证明组织规则会自动回写个人长期记忆。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔16〕](https://arxiv.org/html/2609.32511v1)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

ShareMem 表 10 比较两种排序。两者均检索个人和共享经验，使用相同的经验库、任务和 5 条上限。从相似度混排改为同站优先后，三轮平均步骤成功率在 Qwen 上从 46.22% 升至 47.16%，在 Gemma 4-26B 上从 43.33% 降至 43.13%。两表共用 47.16%，增益不能相加。编程时应另测同仓库优先的效果。[〔16〕](https://arxiv.org/html/2609.32511v1)

Copilot 使用前核对当前分支的代码引用，OpenCastle 可集中复核引用文件已变的经验，AgentCore 可推送长期记忆变更通知。撤销 Context0 授权可阻止后续查询，已取回的材料须另行停用，移除 ChatGPT 项目文件仍需追查副本，删除 AgentCore 源事件不会自动清除派生记忆，也不能据此认定已经发出长期记忆删除通知。高可用生产无法核实状态或权限时应暂停变更。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔19〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/short-term-delete-event.html)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)[〔21〕](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/)[〔31〕](https://www.opencastle.dev/docs/teams/)[〔34〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)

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
