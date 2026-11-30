# 中国 AI 岗位库 · AI 人才观察

从 11 家公司的招聘官网找 AI 工作。按社招、校招、实习筛选 14 个方向，查完整职责和要求。也可以把简历交给自己的 Agent，让它挑出值得投的岗位，逐条解释你满足哪项要求、还缺什么证据。

**[打开岗位库](https://tianc011211-ops.github.io/china-ai-jobs/#jobs)　·　[下载岗位推荐 Skill](https://tianc011211-ops.github.io/china-ai-jobs/downloads/ai-job-fit.zip)　·　[直接下载岗位 CSV](https://tianc011211-ops.github.io/china-ai-jobs/data/catalog.csv)**

同样提到 AI，三个招聘团队实际在找不同的经历。

| 你想投什么 | 招聘团队看什么 | 简历里值得写什么 |
| --- | --- | --- |
| 千问办公 Agent · 产品社招 | 至少三年互联网产品经验，大型 Agent 项目属于优先项 | 如果你有四年产品经验、其中一年做会议助手，可以先过年限这一关。再写你怎样判断用户的办公任务完成了，后来改了哪一步。[看岗位](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?job=100018640019) |
| 小红书对话策略 · 产品实习 | 本科及以上在读、能用数据定位问题属于必备条件。参与过模型训练或数据构建属于加分项 | 可以用一个课程项目讲清你从哪些对话发现了什么问题、如何验证判断。招聘方没有把已有 AI 实习经历列为硬门槛。[看岗位](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?job=22508) |
| 阿里云百炼 · 推理平台社招 | 要求能判断系统瓶颈，估算计算和带宽上限。CUDA 算子优化经验另列在加分项 | 写一次你亲自分析的慢请求，给出机器配置、理论上限和实测值，说明下一个实验为什么值得做。[看岗位](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?job=100004103003) |

如果你关心同一份产品简历为什么适合千问、却可能过不了番茄短剧的年限要求，这里有逐条对读。[三份 AI 产品经理岗位对照](cases/ai-product-manager.md)

## 让 Agent 用你的简历挑岗位

[下载 ZIP](https://tianc011211-ops.github.io/china-ai-jobs/downloads/ai-job-fit.zip)，解压出 `ai-job-fit` 文件夹。使用 Codex 时把整个文件夹放进 `~/.codex/skills/`，在新对话里粘贴或附上简历。其他支持 Agent Skills 并能运行 Python 的工具可使用相同的文件夹。

> 请用 $ai-job-fit 看这份简历。我找北京的社招岗位，偏 AI 产品或应用开发。挑三份值得投的，附官网链接。把硬门槛、加分项、我的证据写清楚，指出最值得补写的一段项目经历。

包内有岗位索引和招聘正文，检索在本地运行。网站不接收简历。招聘团队没有给出的匹配概率、面试通过率，Skill 不会估算。已关闭、待复核和超过时效的职位自动退出推荐。再次下载可以更新本地数据。[查看 Skill 的判断步骤](skills/ai-job-fit/SKILL.md)

## 去哪些公司，找什么工作

覆盖字节跳动、阿里巴巴、腾讯、美团、京东、携程、小红书、快手、DeepSeek、Kimi（月之暗面）和智谱（GLM）。从平台研发、模型训练、搜索推荐，到产品经理、设计运营、客户交付都可查。招聘类型只有社招、校招、实习，岗位方向可以另选。[查 AI 产品经理校招](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=product&kind=校招) · [查推理与算力岗位](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=infra) · [查智能体工程](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=agent)

想了解团队看重什么，可以对照任职要求、代表岗位和作品准备建议。市场观察同时给出证据的时间和范围，例如两届实习公告的 AI 岗占比，以及一个岗位十天前后怎样改变了对风控经历的要求。[职业画像](https://tianc011211-ops.github.io/china-ai-jobs/#people) · [市场观察](https://tianc011211-ops.github.io/china-ai-jobs/#market) · [术语与用例](https://tianc011211-ops.github.io/china-ai-jobs/#lexicon?read=glossary)

## 数据什么时候更新

每周一、周四北京时间 09:17 启动官网复查。先按公司和官网编号对照，再核对职责、要求和可见状态。一个职位从搜索里消失时，保留上次见到它的日期。官网详情返回 404 或写明停止招聘，当次移出在招列表和 Skill 推荐。归档保留原文、核验日期和原因。[更新规则与运行记录](updates/maintenance.md) · [本轮补查找回了什么](updates/2026-11-30-coverage.md)

| 可下载的数据 | 可以用它做什么 |
| --- | --- |
| [岗位与当前状态 CSV](docs/data/catalog.csv) | 自己按公司、城市、招聘类型和最近核验日期筛选。内含归档岗位 |
| [招聘原文归档](docs/data/originals) | 用公司和职位编号查职责、要求及加分项 |
| [11 月 20 日研究语料](docs/data/corpus.jsonl.gz) | 复算 14,450 个历史岗位中，去掉重复或不完整正文后得到的 12,808 份文本统计 |

克隆后运行 `python3 -m http.server 8000 --directory docs` 可本地浏览，`python3 scripts/reproduce.py` 可复算研究样本。跨期判断保留原来的分母和原文。[历史快照索引](docs/data/jobs.csv) · [11 月 30 日正文改写对照](updates/2026-11-30.md)

如果你在官网看到漏掉的方向、失效链接或新开的实习项目，附上官方链接和职位编号就能帮助补录。招聘文字归各公司权利人，申请条件与投递结果以官网为准。[提交补录或纠错](https://github.com/tianc011211-ops/china-ai-jobs/issues/new?template=correction.md)
