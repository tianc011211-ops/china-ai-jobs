# 中国 AI 岗位库

一次查 11 家科技公司官网上的 AI 社招、校招和实习。按方向筛岗位，把不同公司写的职责和要求放在一起读，再去官网投递。有简历或项目经历，还可以用随库更新的 **ai-job-fit**，让自己的 Agent 帮你判断先投哪几份、哪段经历最能说明你合适。

**[打开岗位库 ↗](https://tianc011211-ops.github.io/china-ai-jobs/#jobs)　·　[下载岗位推荐 Skill（ZIP，约 10 MB）](https://tianc011211-ops.github.io/china-ai-jobs/downloads/ai-job-fit.zip)　·　[安装与使用](#安装与使用)**

## 从你现在要做的事开始

| 你想做什么 | 可以直接打开 |
| --- | --- |
| **找正在招的岗位**。先选社招、校招或实习，再筛公司和方向。点开职位可看工作地点、任职要求、官网链接和最近可见日期。 | [AI 产品经理校招](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=product&kind=校招) · [智能体工程实习](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=agent&kind=实习) · [AI 基础设施社招](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=infra&kind=社招) |
| **选方向、准备面试**。14 个职业方向分别看日常交付什么、招聘方怎么判断你做过这件事。遇到陌生术语，可以连同岗位用例一起读。 | [AI 产品经理的工作与经历要求](https://tianc011211-ops.github.io/china-ai-jobs/#people?profile=product) · [推理与算力岗位画像](https://tianc011211-ops.github.io/china-ai-jobs/#people?profile=infra) · [术语与用例](https://tianc011211-ops.github.io/china-ai-jobs/#lexicon?read=glossary) |
| **自己做一张岗位表**。CSV 里有公司、职位、方向、地点、招聘类型和状态。用 Excel 筛选，或按编号用 Python 取出职责和要求。 | [下载岗位 CSV](https://tianc011211-ops.github.io/china-ai-jobs/data/catalog.csv) · [字段说明与取原文示例](docs/data/README.md) |

**只在官网搜「AI」会漏掉什么？** 字节番茄有份招聘标题只写「策略产品」，打开职责才知道要优化内容召回模型。一次补查从旧目录和已有发布日期的记录里找回了至少 185 个此前漏收的岗位。你可以直接按工作方向发现这类机会。[番茄岗位原文](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?job=7654844172332386613) · [这 185 个岗位是怎么找到的](updates/2026-11-30-coverage.md)

准备推理工程面试时，「做过性能优化」还可以拆得更细。阿里云百炼的一份招聘要求算出计算和带宽的理论上限、定位实际瓶颈，CUDA 算子优化经验列在加分项。准备这个岗位，可以从一次你亲手定位瓶颈的过程讲起。[百炼推理岗位原文](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?job=100004103003)

<details>
<summary>查看岗位网站预览</summary>

<a href="https://tianc011211-ops.github.io/china-ai-jobs/#jobs"><img src="preview.png" width="760" alt="岗位库页面，可按公司、职业方向和招聘类型筛选，点开职位查看招聘原文"></a>

</details>

## 安装与使用

**ai-job-fit** 是给求职者的 Agent Skill（试用版）。下载包里有使用说明、岗位索引、招聘原文和查询脚本。下面以 Codex 为例。

**1. 装进你的求职项目。** 在 Mac 或 Linux 上，打开准备用来放简历的文件夹，在终端运行两行命令。需要 Python 3.9 或更高版本。

```sh
curl -fsSL https://tianc011211-ops.github.io/china-ai-jobs/downloads/ai-job-fit.zip -o ai-job-fit.zip &&
python3 -m zipfile -e ai-job-fit.zip .agents/skills
```

也可以[直接下载 ZIP](https://tianc011211-ops.github.io/china-ai-jobs/downloads/ai-job-fit.zip)，解压后把整个 `ai-job-fit` 文件夹放进求职项目的 `.agents/skills/`。安装完应能看到 `.agents/skills/ai-job-fit/SKILL.md`。

**2. 用 Codex 打开同一个文件夹，新建对话。** 附上简历，说「用 $ai-job-fit 帮我挑值得先投的岗位，告诉我该讲哪段经历」。可以先不选职位名称。Agent 会核对已完成和在读的学历、各段工作的时间、项目里由你交付的部分，再用这些经历对照招聘原文。也可以像下面这样直接描述项目。

> 用 $ai-job-fit 帮我从小红书的 AI 产品实习里挑岗位。我本科在读，北京、上海都可以，每周最多 4 天，能实习 6 个月。课程里我给 120 条校园问答做过标注，用 SQL 统计了答非所问、引用过期规定等问题。没有做过模型训练。请给我官网链接，说清楚哪份值得先投、哪条要求我还欠证据，以及简历先改哪一句。

### 同一份简历，两份实习怎么选

下面用这段虚构经历对照下载包里两份真实招聘原文，两份岗位最近在官网可见的日期都是 **2026 年 11 月 30 日**。

| 岗位 | 读完原文后的判断 |
| --- | --- |
| [小红书 · AI 对话策略产品实习生（上海）](https://job.xiaohongshu.com/campus/position/22508) | **值得先联系。** 招聘方要求本科及以上在读、能用数据定位体验问题。给问答标注错误、分析问题类型的项目可以举证。模型训练经历属于加分项。原文未写每周到岗天数，投递时要确认能否接受 4 天。 |
| [小红书 · AI 策略产品经理实习（北京，大模型 / Agent 方向）](https://job.xiaohongshu.com/campus/position/21729) | **按当前时间安排可以跳过。** 虽然也做对话策略，招聘方明确要求每周到岗 5 天、连续至少 6 个月，还要求一周内到岗。每周最多 4 天已经与第一项冲突。 |

**简历先改哪里？** 如果原来只写了「熟悉 SQL 和 AI 产品」，可以改成「在校园问答项目里标注 120 条回答，用 SQL 统计答非所问、引用过期规定等问题各有多少」。如果你确实据此改过回答策略，再补上改了什么、怎样验证。面试时可以带一条最难归类的问答，解释自己的判断。

默认给 **1–3 份优先投的岗位**，说明首选和最接近的备选差在哪里。比如你交付过 4 家客户，招聘方要求「能并行推进多个项目」，Agent 会看哪些项目同期进行、你怎样协调。关键要求在简历里找不到依据时，这份工作会列入「待确认」。你能看到还有哪些条件要核实，每轮只需回答最影响排序的一个问题。相邻方向有项目证据才单列。[查看完整推荐规则](skills/ai-job-fit/SKILL.md) · [三家 AI 产品社招分别怎样算工作年限](cases/ai-product-manager.md)

岗位检索在本地完成，简历由你选用的 Agent 处理。岗位库网站不收简历。重新下载并解压即可更新本地岗位数据。

## 覆盖范围与更新

覆盖字节跳动、阿里巴巴、腾讯、美团、京东、携程、小红书、快手、DeepSeek、Kimi（月之暗面）和智谱（GLM）。每周一、周四核对公开招聘入口，同步更新网站、CSV 和 Skill。**2026 年 11 月 30 日核查时，14,907 个岗位近期在官网可见。** 详情返回 404 或招聘方明确关闭，就从在招列表和推荐中移除，历史原文留档。新开的专项入口或仅内推岗位仍可能漏收。[最新核查记录](updates/runs/) · [收录与失效规则](updates/maintenance.md)

招聘要求本身也会变。DeepSeek 的「数据分析师」沿用同一编号，后来在同一页单列了风控策略方向。做产品分析的人可以讲一次分析如何改变产品决策。投风控的人则要拿出策略上线和评估效果的经历。项目保留了两版文字，读者可以逐条核对。[对读两版招聘原文](updates/2026-11-30.md) · [更多市场观察](https://tianc011211-ops.github.io/china-ai-jobs/#market)

发现遗漏或失效的职位，欢迎附上招聘官网链接。想在下一轮招聘时回来查，可以给仓库点个 Star。[提交补录或纠错](https://github.com/tianc011211-ops/china-ai-jobs/issues/new?template=correction.md) · [参与维护](CONTRIBUTING.md)
