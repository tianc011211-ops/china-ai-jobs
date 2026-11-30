# 一个岗位何时入库、何时退出推荐

每周一、周四北京时间 09:17，从公司的公开社招、校招和实习目录开始翻页。字节、阿里等有多个事业部或入口的公司按入口分别记录。数据更新后，网站、CSV 和可下载的推荐 Skill 使用同一份岗位库。[查看最近一次运行](https://github.com/tianc011211-ops/china-ai-jobs/actions/workflows/update-jobs.yml) · [最新逐入口页数与记录数](../docs/data/coverage.json)

| 你看到的状态 | 依据 | 在网站与 Skill 中怎样使用 |
| --- | --- | --- |
| 近期官网在列 | 最近 10 天见过同一公司、同一编号的官网职位，或详情页仍显示匹配的职位名称与有效申请按钮 | 默认展示，可进入推荐清单。投递时以官网为准 |
| 待复核 | 一轮可完整核对的目录未见该编号，或上次正面证据已超过 10 天 | 网站可查。推荐清单暂时移出 |
| 连续未再列出 | 在两个不同日期，该岗位所属的可比目录均完整返回，且两次都没有该编号 | 进入归档。它重新出现在官网目录后可以恢复 |
| 官网已关闭 | 同一官网编号的详情页明确提示停止招聘等状态 | 进入归档，保留招聘方提示。重新推荐需要在详情页重新看到有效的申请入口 |

网络超时、登录页、通用 404、官网没有给出总数、分页中总数变动、目录上限和只搜一个词都可能让岗位消失。能从这类目录看到的岗位照常登记，缺席不作为下线证据。同一入口数量比上一次可靠目录突然下降超过 30%，这一轮只用来确认出现过的岗位。重复运行同一天的抓取只算一次。

## 能从这份数据读出什么

公司和官网职位编号共同标识一条记录。同一个编号可以更名、修改正文、增加方向或重新开放。首次在本站出现的日期、官网发布或更新的日期、最近在官网见到的日期分别保存。岗位消失的原因通常没有公开，无法据此判断招满、取消编制或转入内推。

同一职位在多个入口出现时合并。全职与实习均可的职位能从两个筛选找到，累计数里只算一份。无法取得可读招聘正文的历史条目保留官网入口，Skill 只用有正文的在列岗位做推荐。网站的词频、方向分布和历史案例保留研究日期，以便复算。

## 维护或复跑

在仓库根目录安装 Python 3.11+、Node.js 和 Chromium 后，可独立运行下面的命令。它们只访问公开招聘页面。输出目录只含本次运行的临时记录。对外发布的文件隐去识别出的邮箱、手机号和微信号。下载 Skill 的求职者只需 Python 3.9+。

```sh
python3 -m pip install requests beautifulsoup4
npm install --no-save --no-package-lock playwright
npx playwright install chromium
scan_dir=$(mktemp -d)
scan_date=$(TZ=Asia/Shanghai date +%F)
python3 scripts/sources/fetch.py "$scan_dir" --date "$scan_date"
python3 scripts/check_candidates.py "$scan_dir"
node scripts/sources/check_status.cjs "$scan_dir/detail-candidates.json" "$scan_dir/status.json"
python3 scripts/refresh.py "$scan_dir" --date "$scan_date"
python3 scripts/package_skill.py
python3 scripts/validate_catalog.py
```

每周四另行复查官网导航中的新实习项目、校招批次、事业部入口，以及覆盖异常的目录。核实新的入口后，把它加入例行采集。

每轮详细核查按公司轮换，优先检查重新出现的已关闭岗位。详情页暂时读不到，旧版正文和上次正面证据继续保留。每次发布都有 Git 版本，可按日期查看新增、正文有改动、明确关闭、恢复及逐入口覆盖。[各期更新记录](runs/)
