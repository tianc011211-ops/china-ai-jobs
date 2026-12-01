# 中国 AI 岗位库

在一个地方查 11 家科技公司的 AI 社招、校招和实习，直接读招聘方写的职责和要求。如果还没想好投哪家公司、做哪个方向，把简历交给自己的 Agent，随库更新的 **ai-job-fit** 会帮你选出值得先投的岗位，并指出简历里的哪段经历能说明你合适。

**[查官网岗位](https://tianc011211-ops.github.io/china-ai-jobs/#jobs)　·　[先看一份简历的推荐结果](https://tianc011211-ops.github.io/china-ai-jobs/skill/)　·　[下载 Skill（ZIP，约 10 MB）](https://tianc011211-ops.github.io/china-ai-jobs/downloads/ai-job-fit.zip)　·　[安装与使用](#安装与使用)**

## 没有目标岗位，能从简历里找到什么？

沈禾做过零售软件实施、经营分析，还给朋友的工作室写过对账工具。这份模拟简历只写了现居杭州。我们用 2026 年 11 月 30 日的招聘原文，分别问了两次。

| 怎么问 | 推荐了什么，为什么 |
| --- | --- |
| 不限公司和方向，先投哪份？ | **字节跳动「AI产品经理-用户研究Agent」。** 招聘方接受个人原型，也看重怎样验证效果。工作室两名成员用过沈禾做的对账工具。客服知识库改过检索规则后，90 道历史题里引用有效条款的从 57 道增至 70 道。两段经历各能回答一个面试问题。 |
| 只在淘宝店小蜜、美团、京东、携程四个岗位中选呢？ | **能去北京时，首投美团「大模型运营」。** 店小蜜的业务更贴近零售实施，但累计服务 4 家客户，并不能确定项目是否同期推进，简历也没交代对接口对接的理解。模拟求职者先补了错开两家客户验收日的经历，美团仍排第一。再补上亲自测试接口请求和返回的实例，店小蜜才升到四岗之首。 |

你可以对照完整简历逐项看依据，也可以用同一份材料自己跑一次。[模拟简历、两次完整推荐与后续追问](cases/resume-job-fit.md)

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

ai-job-fit 目前为试用版，下载包内含推荐规则、岗位索引、招聘原文和本地查询脚本。下面以 Codex 为例。

**1. 装进你的求职项目。** 在 Mac 或 Linux 上，打开准备用来放简历的文件夹，在终端运行两行命令。需要 Python 3.9 或更高版本。

```sh
curl -fsSL https://tianc011211-ops.github.io/china-ai-jobs/downloads/ai-job-fit.zip -o ai-job-fit.zip &&
python3 -m zipfile -e ai-job-fit.zip .agents/skills
```

也可以[直接下载 ZIP](https://tianc011211-ops.github.io/china-ai-jobs/downloads/ai-job-fit.zip)，解压后把整个 `ai-job-fit` 文件夹放进求职项目的 `.agents/skills/`。安装完应能看到 `.agents/skills/ai-job-fit/SKILL.md`。

**2. 用 Codex 打开同一个文件夹，新建对话。** 附上简历，或贴出教育、工作和项目经历。可以直接这样问。

> 用 $ai-job-fit 读我的简历。哪些 AI 岗位值得先投？请跨公司比较，说明第一份为什么更合适、我该讲哪段经历，并附招聘官网链接。

Agent 会分开计算全职、相关工作和 AI 项目经历，把本人负责的工作逐项对照招聘原文。有合适的岗位，默认推荐 **1–3 份**。关键条件缺证据的岗位会单列待确认，列出还缺什么，每轮只问最影响投递顺序的一件事。[完整推荐规则](skills/ai-job-fit/SKILL.md) · [三家 AI 产品社招分别怎样算年限](cases/ai-product-manager.md)

<details>
<summary>看实习案例 · 同一家公司，每周能去 4 天，可以投哪份？</summary>

一位本科在读的同学给 120 条校园问答做过标注，用 SQL 分析了答非所问和引用过期规定等错误。北京、上海都可以，每周最多 4 天，能实习 6 个月。以下两份岗位最近在官网可见的日期都是 **2026 年 11 月 30 日**。

| 岗位 | 读完原文后的判断 |
| --- | --- |
| [小红书 · AI 对话策略产品实习生（上海）](https://job.xiaohongshu.com/campus/position/22508) | **值得先联系。** 招聘方要求本科及以上在读、能用数据定位体验问题。给问答标注错误、分析问题类型的项目可以举证。模型训练经历属于加分项。原文未写每周到岗天数，投递时要确认能否接受 4 天。 |
| [小红书 · AI 策略产品经理实习（北京，大模型 / Agent 方向）](https://job.xiaohongshu.com/campus/position/21729) | **按当前时间安排可以跳过。** 虽然也做对话策略，招聘方明确要求每周到岗 5 天、连续至少 6 个月，还要求一周内到岗。每周最多 4 天已经与第一项冲突。 |

**简历先改哪里？** 如果原来只写了「熟悉 SQL 和 AI 产品」，可以改成「在校园问答项目里标注 120 条回答，用 SQL 统计答非所问、引用过期规定等问题各有多少」。如果你确实据此改过回答策略，再补上改了什么、怎样验证。面试时可以带一条最难归类的问答，解释自己的判断。

</details>

岗位检索在本地完成，简历由你选用的 Agent 处理。岗位库网站不收简历。重新下载并解压即可更新本地岗位数据。

## 覆盖范围与更新

覆盖字节跳动、阿里巴巴、腾讯、美团、京东、携程、小红书、快手、DeepSeek、Kimi（月之暗面）和智谱（GLM）。每周一、周四核对公开招聘入口，同步更新网站、CSV 和 Skill。**2026 年 11 月 30 日核查时，14,907 个岗位近期在官网可见。** 详情返回 404 或招聘方明确关闭，就从在招列表和推荐中移除，历史原文留档。新开的专项入口或仅内推岗位仍可能漏收。[最新核查记录](updates/runs/) · [收录与失效规则](updates/maintenance.md)

招聘要求本身也会变。DeepSeek 的「数据分析师」沿用同一编号，后来在同一页单列了风控策略方向。做产品分析的人可以讲一次分析如何改变产品决策。投风控的人则要拿出策略上线和评估效果的经历。项目保留了两版文字，读者可以逐条核对。[对读两版招聘原文](updates/2026-11-30.md) · [更多市场观察](https://tianc011211-ops.github.io/china-ai-jobs/#market)

发现遗漏或失效的职位，欢迎附上招聘官网链接。想在下一轮招聘时回来查，可以给仓库点个 Star。[提交补录或纠错](https://github.com/tianc011211-ops/china-ai-jobs/issues/new?template=correction.md) · [参与维护](CONTRIBUTING.md)
