# 阅读记录二　三个面向个人的配置

2026-12-24。[检索清单](../evidence/search.tsv) 的 03–08 记录入口。选择可沿论文或文档继续读到代码、且保存方式有差别的项目。GitHub API 当日返回的 star 数为 [Mem0](https://github.com/mem0ai/mem0) 70,922、[Letta 原仓库](https://github.com/letta-ai/letta) 25,816、[LangGraph](https://github.com/langchain-ai/langgraph) 46,732。本地响应摘录位于工作区根目录的 `local/sources/{mem0,letta,langgraph}.json`。数字仅说明关注度，不能替代论文引用、部署数量或效果数据。

## 1. Mem0 的自动写入会不会改写旧事实

1. [原论文 §2、图 2](https://arxiv.org/pdf/2504.19413v1#page=4) 的基础方案把新消息对、近期消息和异步摘要交给模型，每条候选再查相近旧记忆，由模型决定新增、修改、删除或不处理。图 3 的图存储变体另有流程。
2. [官方机制说明](https://docs.mem0.ai/core-concepts/how-it-works) 描述的自动抽取采用追加方式。沿 [Python 同步实现](https://github.com/mem0ai/mem0/blob/01e71093f862b7a76d83384433f7be3a955da06e/mem0/memory/main.py#L918-L1099) 读取默认推断路径。先按范围取最近 10 条消息，再以本批消息查 10 条近邻，把它们交给一次抽取调用。按文本哈希对已取回记录和批内候选去重，批量持久化。没有证据表明这一步会对全库做语义唯一性检查。
3. 继续读[搜索](https://github.com/mem0ai/mem0/blob/01e71093f862b7a76d83384433f7be3a955da06e/mem0/memory/main.py#L1642-L1730)和[显式修改、删除](https://github.com/mem0ai/mem0/blob/01e71093f862b7a76d83384433f7be3a955da06e/mem0/memory/main.py#L1829-L1903)。搜索取语义候选，结合后端可用的关键词结果和实体信号排序。不能把平台版所有信号套用到开源实现。
4. 需要验证的情形是两次陈述分别指向旧版和新版。文本不同，去重无法表达取代关系。此处没有运行模型，不能预测具体会抽出几条。

## 2. Letta 的常驻内容和按需读取

1. [MemGPT 图 3](https://arxiv.org/pdf/2310.08560v2) 区分当前上下文、可查的消息历史和外部归档。论文描述概念来源，产品行为另查文档。
2. [Letta V1 层次](https://docs.letta.com/v1-sdk/memory/context-hierarchy) → [记忆块](https://docs.letta.com/v1-sdk/memory/memory-blocks) → [归档](https://docs.letta.com/v1-sdk/memory/archival-memory)。前者持续进入上下文，可设只读。后者按片段写入，用工具按语义查询，开发者可通过接口删除。常驻内容占用每轮上下文，归档依赖调用时机。
3. 版本核对遇到一个差异。[原仓库说明](https://github.com/letta-ai/letta/blob/8816d3a8516893bfdc0fa14bfb1235226012e295/README.md) 已指向 letta-code，旧文件在该提交下返回 404。回到 0.16.8 标签的 [Block 表映射](https://github.com/letta-ai/letta/blob/1131535716e8a31c9a437f8695e25ac98f203a24/letta/orm/block.py#L20-L75) 和 [BlockManager](https://github.com/letta-ai/letta/blob/1131535716e8a31c9a437f8695e25ac98f203a24/letta/services/block_manager.py#L770-L807)。字段含标签、文本、字符上限、只读标志和乐观锁版本号。一个块可关联多个 Agent。
4. 多个 Agent 读到同一块可以服务同一个人。版本号可以帮助发现并发写冲突，无法判断某条结论能否代表整个项目。本次明确使用历史 V1 设计。

## 3. LangGraph 如何决定跨会话范围

1. [持久化](https://docs.langchain.com/oss/python/langgraph/persistence) → [长期记忆示例](https://docs.langchain.com/oss/python/langgraph/add-memory) → [BaseStore](https://github.com/langchain-ai/langgraph/blob/2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26/libs/checkpoint/langgraph/store/base/__init__.py#L756-L952)。线程检查点用于恢复执行。应用用命名空间和键写入 JSON 数据，并在新线程中读回。向量索引可选，使用方可以按已知键直接读取。
2. [内存实现](https://github.com/langchain-ai/langgraph/blob/2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26/libs/checkpoint/langgraph/store/memory/__init__.py#L238-L276) 对路径元组逐段做前缀比较。叶路径下若继续增加子层，也会命中子层。对比 [AWS 的精确路径与子树](03-organization.md) 时不能凭参数名称推测语义。
3. 用 [本地脚本](../evidence/namespace_probe.py) 验证前缀、同键更新和删除。安装包 4.4.2 中这两个模块与固定提交的文件逐字节相同。[输出](../evidence/observations.json) 为合成数据，未启用向量、外部数据库或授权中间件。它只检验指定接口。
