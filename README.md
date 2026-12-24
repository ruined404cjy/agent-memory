# Agent 记忆与数据管理调研

本仓库从数据库和数据基础设施的角度，研究任务经验怎样形成、保存、更新和复用。首期关注从个人到团队时发生的变化。

## 2026 年 12 月 24 日

| 阅读目的 | 入口 |
| --- | --- |
| 准备例会 | [约 90 秒的口述稿与备问](research/20261224-memory/briefing.md) |
| 了解原理和比较结论 | [从个人记忆到团队记忆](research/20261224-memory/report.md) |
| 按问题回查 | [流程与论文对照](research/20261224-memory/notes/01-pipeline.md) · [个人框架代码](research/20261224-memory/notes/02-personal.md) · [组织案例与图表位置](research/20261224-memory/notes/03-organization.md) |
| 核查来源 | [检索清单](research/20261224-memory/evidence/search.tsv) · [来源网址、版本及 SHA-256](research/20261224-memory/evidence/sources.tsv) |
| 复核本地结果 | [LangGraph 示例](research/20261224-memory/evidence/namespace_probe.py) · [预期输出](research/20261224-memory/evidence/observations.json) |

本期对照三种个人配置和两个团队案例，关注一名成员的经验如何被另一名成员使用。本期未扩展组织样本或开展正式评测。后续制作演示文稿时，页面需独立可读，图表旁保留案例、结论、证据来源和适用条件。

## 资料分层

1. 版本库保留自写的报告、简报、阅读笔记、证据索引和小型可复核示例。每个专题放在 `research/YYYYMMDD-topic/`。
2. 本机 `local/search/` 按序号保存检索词和工具返回的原始结果。`local/papers/` 保存论文 PDF 和按页提取的文本。`local/sources/` 保存网页、固定源码、文本与来源元数据。清单中的相对路径从仓库根目录开始，原始材料只在本机保存。网页可能更新，校验值标识当次抓取的文件。
3. `.tmp/` 放一次性脚本和检查输出，`.venv/` 放本地依赖。上述本机目录均由 Git 忽略。

## 复核 LangGraph 示例

从仓库根目录运行以下命令。示例使用 Python 3.12 和 `langgraph-checkpoint 4.4.2`，无需模型密钥或数据库服务。测试检查前缀搜索、同键改写和应用另存副本的行为。

```bash
set -eo pipefail
dir=research/20261224-memory/evidence
uv run --python 3.12 --with langgraph-checkpoint==4.4.2 python "$dir/namespace_probe.py" | diff -u "$dir/observations.json" -
```
