# AI 人才观察

从招聘原文看中国科技公司的 AI 岗位在做什么、要求什么。可以查一份工作的实际门槛，可以比较同一个岗位名称在几家公司的分工，也可以下载正文，自己检验这里的判断。

**[打开网站](https://tianc011211-ops.github.io/china-ai-jobs/)　·　[按公司、城市或方向找岗位](https://tianc011211-ops.github.io/china-ai-jobs/#jobs)　·　[下载岗位索引 CSV](https://tianc011211-ops.github.io/china-ai-jobs/data/jobs.csv)**

11 月 20 日招聘快照覆盖 **11 家公司、14 个方向、14,450 条岗位**。其中 14,445 条有留存正文，12,808 份进入文本统计。最近一次定点复核是 **2026 年 11 月 30 日**。

## 本期值得带走什么

| 如果你想知道 | 可以从这里开始 |
| --- | --- |
| AI 产品经理说的“三年经验”怎么算？ | 番茄要求三年 AI 产品经理经验，千问办公接受三年互联网产品经验，美团闪购还会看候选人做过什么可用原型。[三份岗位逐项对照](cases/ai-product-manager.md) |
| Agent 没把任务做完，谁负责？ | 招聘里同时写到工具环境与任务验收的，智能体工程有 121/878 份，AI 产品经理有 33/1,590 份。美团的一份产品岗恰好漏出了词表。看原文怎样改变对数字的解释。[读研究与反例](https://tianc011211-ops.github.io/china-ai-jobs/#market?read=deep-read) |
| 值得回来追踪的变化是什么？ | 同一份 DeepSeek 数据分析师招聘，十天后明确列出产品分析与风控策略两个方向。如果只看新职位编号，这次变化一次也数不到。[11 月 30 日两版对照](updates/2026-11-30.md) |

![网站首页与岗位方向分布](preview.png)

## 查岗位与术语

覆盖字节跳动、阿里巴巴、腾讯、美团、京东、携程、小红书、快手、DeepSeek、Kimi（月之暗面）和智谱（GLM）。每份岗位保留官网链接，详情可展开本期留存正文。筛选后的地址和详情页地址都可以直接分享。

[AI 产品经理画像](https://tianc011211-ops.github.io/china-ai-jobs/#people?profile=product)　·　[阿里巴巴的 AI 产品经理](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?company=阿里巴巴&topic=product)　·　[评测与质量岗位](https://tianc011211-ops.github.io/china-ai-jobs/#jobs?topic=eval)　·　[查术语与实例](https://tianc011211-ops.github.io/china-ai-jobs/#lexicon?read=glossary)

## 拿数据自己验证

| 文件 | 一行代表什么 |
| --- | --- |
| [岗位索引 CSV](docs/data/jobs.csv) | 一条官网职位记录。用“公司/官网编号”连接不同日期的观察。含工作地点、招聘类型、主要方向和官网链接。Excel 可直接打开。 |
| [统计语料 JSONL.GZ](docs/data/corpus.jsonl.gz) | 一份进入词频分析的正文，包含公司、岗位编号、方向、清洗后的职责与要求。解压后每行是一个 JSON 对象。 |
| [当期原文](docs/data/originals) | 按招聘入口分文件压缩。每个文件以官网编号为键，保留职责与要求或招聘方合并发布的整段正文。网页会按需读取。 |

克隆仓库后，使用 Python 3 运行以下命令，可以复算上表的共现比例、逐公司分母，以及补进“Tool 调用”这种写法的影响。脚本直接匹配公开语料，运行时无需联网或安装依赖。

```sh
python3 scripts/reproduce.py
```

在本机打开网站可运行 `python3 -m http.server 8000 --directory docs`，然后访问 `http://localhost:8000`。

岗位需求以公司公开文本为依据。一个职位可能对应多个工种、城市或招聘人数，同一公司也可能多次发布相同正文。网页列出逐家公司检索了哪些入口、哪些列表有上限，以及哪些岗位只留有职位信息。申请前请核对官网状态。[来源与统计口径](https://tianc011211-ops.github.io/china-ai-jobs/#sources)

## 更新与纠错

整批快照和定点复核分别记录。复核保留观察日期、公司和职位编号，允许读者比较前后两版。想持续跟踪可以点 Star 收藏，发现分错方向、误读加分项或招聘正文变化，欢迎带着官网链接和具体条目来讨论。[更新记录](updates/2026-11-30.md) · [提交纠错或岗位变化](https://github.com/tianc011211-ops/china-ai-jobs/issues/new?template=correction.md)

有两版整批快照时，可运行 `python3 scripts/compare_snapshots.py 旧版/docs/data 新版/docs/data`。脚本分别列出首次出现、本期未检出、正文改写和新取得正文的岗位，忽略空格与换行差异。“未检出”也可能源于入口或抓取覆盖变化，判断职位是否关闭仍需核对官网。

招聘文字来自各公司公开招聘渠道，原文归其权利人。公开归档略去识别到的直接联系方式，完整申请信息以招聘官网为准。
