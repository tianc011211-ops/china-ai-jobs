# 怎样补录岗位、纠正文案或修复采集

**发现漏收或失效岗位，贴招聘官网链接就能参与。** 附上公司名、职位编号（如果有）和看到的日期。新开的实习项目或事业部招聘入口，可以直接贴目录地址。纠正岗位解读时，请指出原文哪一句属于硬门槛、优先项或工作职责。公开 Issue 只需要招聘资料，请把简历和个人联系方式留在自己的 Agent 中。[提交补录或纠错](https://github.com/tianc011211-ops/china-ai-jobs/issues/new?template=correction.md)

## 改代码或预览网站

在仓库根目录运行 `python3 -m http.server 8000 --directory docs`，用浏览器打开 `http://localhost:8000/` 即可预览岗位库。改 README、案例或数据说明时，核对文中引用的本站编号、官网原文和数据日期。

新增官网入口或修复翻页时，按受影响的入口试抓。下面的命令只抓 DeepSeek 社招，临时目录可用来核对官网编号、职责和要求。依赖安装和完整发布流程见维护文档。

```sh
scan_dir=$(mktemp -d)
python3 scripts/sources/fetch.py "$scan_dir" --sources dm
```

提交采集修改时，说明影响的公司和入口，附上试抓日期、实际读到的页数与编号数。用局部试抓结果核验改动，公开的整库数据由例行更新统一生成。[采集和核验规则](updates/maintenance.md) · [数据文件说明](docs/data/README.md) · [返回项目首页](README.md)
