# agent 记忆的读写与选型（简版）

## 一　记忆的形成与使用

一条变更请求和一份成功回执都可能写着“20%”。前者说明要做什么，后者才说明做成了什么。agent 为后续决策保留的信息构成记忆。若只留下数值，下一次就很难判断应当继续执行、核验结果，还是直接回答问题。

采集时先取得对话、指令、工具回执或导入材料，标明出处。写入前可以沿用原文，也可以抽取事实。抽取结果还需经过取舍，写入才改变已存记忆。读取时，系统按预设加载或按任务检索。agent 再核对材料的适用条件，决定如何回答或行动。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔2〕](https://arxiv.org/html/2512.13564v2)[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)

写入时对齐从新内容出发，核对已有记忆，决定新增、更新、删除或跳过。整理则从已有记忆出发，按计划或在压缩上下文时合并重复的记忆、归纳方法。两者可单独启用，也可配合使用。放到后台处理时，请求可以先返回，提炼结果可能稍后才可用。[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)[〔6〕](https://arxiv.org/pdf/2504.19413v1#page=4)[〔7〕](https://docs.letta.com/agent-sdk/memory)

短期记忆只供当前会话使用，长期记忆可跨会话复用。工作记忆是 agent 为推进目标而维护的待办、进度和中间结论，保存后也可供下次续办。按内容和功能看，情景记忆记录经过，语义记忆表达事实及关系，程序记忆规定在什么条件下如何行动。同一段经历可以兼有三类内容。[〔1〕](https://arxiv.org/html/2309.02427v3#S4.SS1)[〔2〕](https://arxiv.org/html/2512.13564v2)[〔3〕](https://docs.langchain.com/oss/python/concepts/memory)

## 二　个人记忆的读写与选型

周三，用户要求把 A 项目的流量设为 5%，发布系统确认成功。周四，用户询问比例，agent 从长期记忆中查到这次确认，回答“上次确认是 5%”。用户随后要求调至 20%，并规定此后涉及 A 项目的会话都要先查发布系统。

本轮问答留在短期记忆中。agent 把“将流量调至 20% 并核验结果”列为待办，把明确给出的核验规则存为程序记忆。无论成败，请求与回执都可作为情景记忆留存。只有成功回执与项目、环境及发布项相符，agent 才把语义记忆中的上次确认值改为 20%，完成待办。若变更失败，5% 仍是上次确认值，核验规则也继续有效。

**先按查询需要决定保存什么。** 偶尔查原话，可关闭 Mem0 的推断，逐条保存消息。经常查比例又要复盘，建议参照 Zep 论文，分存事件和事实，回执更正时连同事实一起核对。调用方已核实的事实可直接交给 Google Cloud Memory Bank 整合。会话量大时，AWS AgentCore 可按策略异步提炼新事件，减少逐条筛选，但事件写入后还要等提炼完成才能查到新事实。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔5〕](https://docs.mem0.ai/api-reference/memory/add-memories)[〔11〕](https://arxiv.org/html/2501.13956v1)[〔26〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)[〔27〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔28〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-saving-and-retrieving-insights.html)

**反复维护同一主题时再增设中间层。** AgentCore 可从会话事件直接提炼长期记忆。MemoryOS 论文在两者之间维护主题，便于汇集分散线索，也要按热度决定提炼和淘汰。生产回执应单独保存，按复盘期限清理，避免原件随低热度主题一起被淘汰。编程时，命令、缘由和步骤若总是一起查，可参照 Claude Code 合写专题笔记。若事件、事实和规则的更新条件不同，可参照 MIRIX 论文，分开维护情景、语义和程序记忆，查询时再合用。[〔8〕](https://code.claude.com/docs/en/memory)[〔27〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)[〔32〕](https://aclanthology.org/2025.emnlp-main.1318.pdf)[〔33〕](https://arxiv.org/html/2507.07957v1)

**更正、清理和加载各有依据。** Mem0 去重后追加新陈述，应用可按标识改错。Memory Bank 自动整合可减少手工比对，仍须防止混淆测试与生产环境。追查迟到的回执时，Zep 可分别查事实何时生效、系统何时获知。Memory Bank 默认不自动到期，配置期限后到期删除。Mem0 到期后仍可按标识取回，彻底移除还要另行删除。[〔4〕](https://docs.mem0.ai/core-concepts/how-it-works)[〔10〕](https://docs.mem0.ai/platform/features/memory-expiration)[〔26〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)[〔29〕](https://help.getzep.com/searching-the-graph)[〔30〕](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/setup)

保留多年的记忆也可以只在需要时读取。编程建议将通用规则放入 Claude Code 启动时加载的 `CLAUDE.md`，目录规则按路径加载，专题笔记按索引查阅。这样能节省上下文，代价是路径漏配或索引遗漏时可能读不到关键步骤。[〔8〕](https://code.claude.com/docs/en/memory)

## 三　组织记忆的发布与复用

“A 项目发布前要核验，我负责执行。”这段讨论既包含项目规则，也包含个人待办。获授权的应用可用 Context0 的项目身份同步群消息。参照 GitHub Copilot 区分仓库事实与个人偏好的做法，建议逐条判断归属，减少重复。若两项都依赖完整语境，可用 AgentArts 的两套策略各读整段，分别生成和维护。两边即使都有结果，也未必同时生效。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔14〕](https://support.huaweicloud.com/highcode-agentarts/agentarts_10_143.html)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)

在 Claude Code 中，已确定的规则可由仓库维护者随代码提交，也可由管理员向受管设备统一下发。前者便于按项目修订，后者要限定适用环境。[〔8〕](https://code.claude.com/docs/en/memory)

**个人经验何时可以共享，取决于筛选的触发条件和发布流程。** ShareMem 论文的对照组直接从原会话提炼共享经验，无须等待个人记忆更新。两阶段方案先在本地采纳变更，再由系统独立判断是否更新共享经验。在论文的三组编程任务中，这种方式保留的共享条目更少。[〔16〕](https://arxiv.org/html/2609.32511v1)

编程时可借助 OpenCastle 在 Claude Code 会话结束时自动提名，或在 Codex 中手动提名。前者减少遗漏，后者便于选择时机，两者都要等评审合并后才在仓库共享。[〔31〕](https://www.opencastle.dev/docs/teams/)

AgentCore 逐轮检查，在目标完成或交互结束时形成一段经历。跨会话归纳时，先把样本限定在同一参与者或同一策略内，再从中选取意图相近的成功经历，归纳做法。参与者也可能是 agent 或系统。扩大范围可能补足新人缺少的案例，也可能引入不适用的做法。[〔17〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔18〕](https://aws.amazon.com/blogs/machine-learning/build-agents-to-learn-from-experiences-using-amazon-bedrock-agentcore-episodic-memory/)[〔22〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-terminology.html)

**本人越缺少同类经验，越值得先验证共享的收益。** ShareMem 论文在 20 名模拟用户之间重新分配示范和任务，用 Qwen3.6-27B 完成 Mind2Web 网页任务。与只查本人经验相比，在本人没有同一网站操作经验的实验组中，允许加入共享经验后，步骤成功率高出 4.10 个百分点。在本人已有同站经验的任务占 98.81% 的组中，这一指标低了 0.13 个百分点，差距接近零。各组重新构建了经验池，不能据此设定共享门槛。编程场景建议先在新人任务中检验收益和误用风险。[〔16〕](https://arxiv.org/html/2609.32511v1)

**取材、查阅和沿用分别决定。** 复盘 A 项目为何调至 20%，回执能证实结果，解释原因还需获准使用的处置经过。Context0 同一项目身份下各组共用授权，读者不同应分设身份。Copilot 的派生仓库不自动继承原仓库记忆。多个仓库可通过 OpenCastle 显式选用共用规范，处理本地覆盖与版本冲突。沿用规范不会自动获得其他项目回执的读取权。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔17〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/episodic-memory-strategy.html)[〔31〕](https://www.opencastle.dev/docs/teams/)

**当次读取和复制留存有不同后果。** 撰写发布说明时，应用可通过 Context0 分别查询本人偏好和项目证据，在当次写作中合用。自己的聊天可以保留在 ChatGPT 共享项目内，也可以在离开前主动复制到私有项目。副本便于独立查阅，后续更正需另行核对。这两项功能均未证明项目结论会自动写入个人长期记忆。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔20〕](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

更正发生后，Copilot 可在使用前重查分支中的代码引用，OpenCastle 可集中列出引用文件已变的经验。AgentCore 能推送长期记忆变更通知，接收方仍须按来源和版本追查副本。撤销 Context0 授权能阻止后续查询，删除 AgentCore 源事件却不会连带删除派生记忆。[〔13〕](https://help.aliyun.com/zh/polardb/best-practices-for-integrating-context0-project-group-memory)[〔15〕](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)[〔19〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/short-term-delete-event.html)[〔21〕](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/)[〔31〕](https://www.opencastle.dev/docs/teams/)[〔34〕](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)

**高可用生产场景要保留独立的核验途径。** 记忆服务中断时，直接向发布系统核实状态和操作权限。无法核实时，建议暂停变更并转人工复核，代价是延后发布。

## 来源与证据

核对日期为 2026 年 12 月 27 日。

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

〔26〕 [Google Cloud｜Memory Bank 的生成步骤](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/generate-memories)

〔27〕 [AWS AgentCore｜Memory types](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)

〔28〕 [AWS AgentCore｜Save and retrieve insights](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-saving-and-retrieving-insights.html)

〔29〕 [Zep｜Searching the Graph](https://help.getzep.com/searching-the-graph)

〔30〕 [Google Cloud｜Set up Memory Bank](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/setup)

〔31〕 [OpenCastle｜Teams](https://www.opencastle.dev/docs/teams/)

〔32〕 [MemoryOS｜Kang 等，EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1318.pdf)

〔33〕 [MIRIX｜Wang 等，2025](https://arxiv.org/html/2507.07957v1)

〔34〕 [AWS AgentCore｜Memory record streaming](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-record-streaming.html)
