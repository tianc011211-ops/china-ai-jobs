# 中国 AI 岗位库

在 11 家科技公司的招聘官网中找 AI 社招、校招和实习。可以按方向和城市直接筛岗位，也可以把简历交给自己的 Agent，让它读招聘原文，说明哪几份值得先投、你有哪些经历能证明自己合适。

**[打开岗位库 ↗](https://tianc011211-ops.github.io/china-ai-jobs/#jobs)　·　[下载简历匹配 Skill](https://tianc011211-ops.github.io/china-ai-jobs/downloads/ai-job-fit.zip)　·　[下载岗位 CSV](https://tianc011211-ops.github.io/china-ai-jobs/data/catalog.csv)**

[AI 产品经理校招](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=product&kind=校招) · [智能体工程实习](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=agent&kind=实习) · [AI 基础设施社招](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=infra&kind=社招)

<a href="https://tianc011211-ops.github.io/china-ai-jobs/#jobs"><img src="preview.png" width="760" alt="岗位库页面预览，可按公司、职业方向和招聘类型筛选，再打开岗位原文"></a>

## 用自己的简历，判断先投哪份

假设你做了四年互联网产品，其中一年负责 AI 会议助手。**千问办公岗**要求三年互联网产品经验，你满足年限，简历接下来要讲清你怎样判断助手有没有完成用户的任务。**番茄短剧岗**写的是三年 AI 产品经理经验，还要求做过 B 端平台。按同一份履历，你在这一项上还差两年。[千问岗位原文](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?job=100018640019) · [番茄岗位原文](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?job=7617832509772302597) · [加入美团后对照三份要求](cases/ai-product-manager.md)

1. 下载上方 Skill 并解压。用 Codex 时，把整个 `ai-job-fit` 文件夹放进 `~/.agents/skills/`。本地查询需要 Python 3.9 或更高版本。[Codex 安装目录说明](https://learn.chatgpt.com/docs/build-skills)
2. 在自己的 Agent 对话里附上简历或粘贴项目经历，写明目标城市和招聘类型。比如一位在上海找实习的同学可以这样问。

   > 请用 $ai-job-fit 帮我挑 3 个上海的 AI 实习岗位。每个附招聘官网链接，列出我满足的要求、简历里还缺的证据，以及投递前最值得补写的一件事。

岗位索引和招聘正文随包提供，检索在本地运行。简历由你选用的 Agent 处理，岗位网站不接收简历。数据随网站更新，重新下载可取得新版。[查看推荐依据和使用方法](skills/ai-job-fit/SKILL.md)

## 查什么岗位，多久更新

覆盖字节跳动、阿里巴巴、腾讯、美团、京东、携程、小红书、快手、DeepSeek、Kimi（月之暗面）和智谱（GLM）。14 个方向包括基础模型、推理与算力、搜索推荐、产品、设计运营和客户解决方案等。[按方向查看工作内容与作品要求](https://tianc011211-ops.github.io/china-ai-jobs/#people)

看工程岗，阿里云百炼的推理招聘把定位系统瓶颈、估算计算和带宽上限列为要求，CUDA 算子优化经验列为加分项。看实习岗，小红书对话策略岗要求能用数据定位体验问题，参与过模型训练或数据构建属于加分项。[百炼推理岗位原文](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?job=100004103003) · [小红书实习岗位原文](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?job=22508)

每周一、周四更新。2026 年 11 月 30 日核查时，14,907 个岗位近期在官网可见。每条记录都标有官网链接和最近可见日期。详情返回 404 或招聘方明确关闭时，岗位当次退出在招列表和 Skill 推荐，仍可查归档。[最新运行](https://github.com/tianc011211-ops/china-ai-jobs/actions/workflows/update-jobs.yml) · [收录和失效规则](updates/maintenance.md)

## 下载数据，或读一次招聘要求怎样变化

| 你想做的事 | 从这里开始 |
| --- | --- |
| 用 Excel 筛岗位，或用 Python 按编号读取职责和要求 | [当前岗位 CSV](https://tianc011211-ops.github.io/china-ai-jobs/data/catalog.csv) · [数据文件和取原文示例](docs/data/README.md) |
| 看真实的招聘变化 | [DeepSeek 的同一份招聘怎样拆出风控方向](updates/2026-11-30.md) · [市场观察](https://tianc011211-ops.github.io/china-ai-jobs/#market) |
| 读懂岗位里的技术名词，或复算词频 | [术语与岗位用例](https://tianc011211-ops.github.io/china-ai-jobs/#lexicon?read=glossary) · [历史研究语料](docs/data/README.md#研究快照) |

发现新开的实习项目、一份遗漏的 AI 岗位，或一个失效链接，都欢迎贴招聘官网地址。[提交补录或纠错](https://github.com/tianc011211-ops/china-ai-jobs/issues/new?template=correction.md) · [参与维护](CONTRIBUTING.md) · [历次更新](updates/)
