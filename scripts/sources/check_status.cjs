// Inspect official detail pages for positions missing from the latest directories.
const fs = require('node:fs');
const {chromium} = require('playwright');
const [input, output] = process.argv.slice(2);
const closed = /^(?:(?:抱歉[，,！! ]*)?(?:该|此|当前|您查看的|您访问的)?(?:岗位|职位|职缺)(?:已经|现已|已)?(?:下线|关闭|停止招聘|结束招聘|过期|撤销|不再招聘|招满|停止投递)|该职位已结束|招聘已结束|已停止招聘|该职位暂不接受申请|This (?:job|position) is (?:no longer (?:available|accepting applications)|closed))(?:[，,]去看看其他机会吧)?[。！!，, ]*$/i;
const hosts = /(^|\.)(mokahr\.com|tencent\.com|qq\.com|bytedance\.com|alibaba\.com|aliyun\.com|taotian\.com|quark\.cn|meituan\.com|jd\.com|ctrip\.com|xiaohongshu\.com|kuaishou\.cn)$/;
const affiliateHosts=new Set(JSON.parse(fs.readFileSync(__dirname+'/alibaba.json')).map(([,url])=>new URL(url).hostname));
(async () => {
  const jobs = JSON.parse(fs.readFileSync(input)), evidence = [];
  const browser = await chromium.launch(process.env.CHROME_CHANNEL ? {channel:process.env.CHROME_CHANNEL} : {});
  try {
    async function worker() {
      const page = await browser.newPage({locale:'zh-CN'});
      for (let j; (j=jobs.shift());) {
        const url = new URL(j.url);
        if (url.protocol!=='https:' || (!hosts.test(url.hostname) && !affiliateHosts.has(url.hostname) && url.hostname!=='career.fliggy.com')) continue;
        try {
          await page.goto(j.url,{waitUntil:'domcontentloaded',timeout:18000});
          await page.waitForFunction(() => /投递|申请|下线|关闭|招聘已结束|不存在|过期|不再招聘|no longer available/i.test(document.body.innerText),null,{timeout:6500}).catch(()=>{});
          const text = await page.locator('body').innerText();
          const lines = text.split('\n').map(x=>x.trim()).filter(Boolean);
          const line = lines.find(v=>closed.test(v));
          // A redirect to a job directory or a login is inconclusive.
          if (page.url().includes(j.officialId||j.id) && line)
            evidence.push({company:j.company,id:j.officialId||j.id,url:j.url,status:'closed',evidence:line});
          else if (page.url().includes(j.officialId||j.id) && lines.some(v=>v===j.title) &&
                   await page.getByRole('button',{name:/^(?:立即申请|申请职位|投递简历|立即投递|申请此职位|Apply now)$/i}).first().isEnabled({timeout:1000}).catch(()=>false))
            evidence.push({company:j.company,id:j.officialId||j.id,url:j.url,status:'open',evidence:'官网详情匹配职位名称并提供申请按钮'});
          else if (process.env.CHECK_DEBUG) console.log(j.id,lines.slice(-12).join(' ').slice(0,160));
        } catch { /* network errors never establish closure */ }
      }
      await page.close();
    }
    await Promise.all([worker(),worker(),worker()]);
  } finally { await browser.close(); }
  fs.writeFileSync(output,JSON.stringify(evidence));
  console.log('取得明确详情状态',evidence.length,'其中关闭',evidence.filter(j=>j.status==='closed').length);
})().catch(e=>{console.error(e);process.exitCode=1;});
