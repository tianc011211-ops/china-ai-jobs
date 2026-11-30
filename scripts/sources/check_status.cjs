// Inspect only the official job page and the matching job-detail request.
const fs = require('node:fs');
const closed = /^(?:(?:抱歉[，,！! ]*)?(?:该|此|当前|您查看的|您访问的)?(?:岗位|职位|职缺)(?:已经|现已|已)?(?:下线|下架|失效|关闭|停止招聘|结束招聘|过期|撤销|不再招聘|招满|停止投递)|该职位已结束|招聘已结束|已停止招聘|该职位暂不接受申请|当前职位无法投递|This (?:job|position) is (?:no longer (?:available|accepting applications)|closed))(?:[，,](?:去看看其他机会吧|欢迎投递其他职位|可查看其他招聘中的职位并投递))?[。！!，, ]*$/i;
const hosts = /(^|\.)(mokahr\.com|tencent\.com|qq\.com|bytedance\.com|alibaba\.com|aliyun\.com|taotian\.com|quark\.cn|meituan\.com|jd\.com|ctrip\.com|xiaohongshu\.com|kuaishou\.cn)$/;
const affiliateHosts = new Set(JSON.parse(fs.readFileSync(__dirname+'/alibaba.json')).map(([,url])=>new URL(url).hostname));
function official(url) {
  return url.protocol==='https:' && (hosts.test(url.hostname) || affiliateHosts.has(url.hostname) || ['career.fliggy.com','tencent.wd1.myworkdayjobs.com'].includes(url.hostname));
}
function notFound(status, url, title, lines) {
  if (status===404) return '官网职位详情返回 HTTP 404';
  const errorRoute=/(?:^|[/#])(?:404|not[-_]?found)(?:[./?#]|$)/i.test(url.pathname+url.hash);
  const errorTitle=/^\s*404(?:\s*[|｜—–-]|\s+not found|\s*$)/i.test(title);
  const errorLine=/^(?:404(?:\s*[-:：·|]\s*|\s+)?(?:not found|页面不存在|页面未找到|没有找到页面|page not found)?|(?:page not found|页面不存在)\s*[（(]?404[)）]?)$/i;
  return errorRoute || errorTitle || (lines.length<12 && lines.some(s=>errorLine.test(s))) ? '官网职位详情显示 404 页面' : '';
}
function matchingDetail(url, kind, body, id) {
  const parts=url.pathname.split('/').filter(Boolean);
  const pathId=parts.at(-1)===id && /^(?:jobs?|positions?|posts?)$/i.test(parts.at(-2)||'');
  if (!['xhr','fetch'].includes(kind) || (!/detail|bypostid/i.test(url.pathname) && !pathId)) return false;
  const keys=/^(?:id|job_?id|position_?id|post_?id|jobUnionId|fromId|requementId|requirementId|publishId|uuid)$/i;
  if (pathId || parts.at(-1)===id || Array.from(url.searchParams).some(([k,v])=>keys.test(k) && v===id)) return true;
  return Boolean(body && typeof body==='object' && Object.entries(body).some(([k,v])=>keys.test(k) && String(v)===id));
}
async function run(input, output) {
  const jobs=JSON.parse(fs.readFileSync(input)), evidence=[];
  const {chromium}=require('playwright');
  const browser=await chromium.launch(process.env.CHROME_CHANNEL ? {channel:process.env.CHROME_CHANNEL} : {});
  const context=await browser.newContext({locale:'zh-CN'});
  async function worker() {
    for (let j; (j=jobs.shift());) {
      const url=new URL(j.url), id=j.officialId||j.id;
      if (!official(url)) continue;
      const page=await context.newPage();
      let found404='';
      const record=(status,detail,code)=>evidence.push({company:j.company,id,url:j.url,status,evidence:detail,...(code?{reasonCode:code}:{})});
      page.on('response',async response=>{
        try {
          const target=new URL(response.url()), req=response.request();
          if (!official(target)) return;
          if (response.status()===404 && req.isNavigationRequest() && req.frame()===page.mainFrame()) {
            found404='官网职位详情返回 HTTP 404';
            return;
          }
          if (!matchingDetail(target,req.resourceType(),req.postDataJSON(),id)) return;
          if (response.status()===404) found404='对应职位编号的官网详情接口返回 HTTP 404';
          else if (response.ok() && /json/i.test(response.headers()['content-type']||'')) {
            const data=await response.json();
            if (data && [data.code,data.Code,data.status,data.statusCode].some(n=>String(n)==='404')) found404='对应职位编号的官网详情接口返回状态码 404';
          }
        } catch { /* other requests do not establish availability */ }
      });
      try {
        const res=await page.goto(url.href,{waitUntil:'domcontentloaded',timeout:18000});
        if (!res) continue;
        let dead=official(new URL(res.url())) && notFound(res.status(),new URL(res.url()),'',[]);
        if (!dead) {
          await page.waitForFunction(([title,pattern])=>{
            const lines=document.body.innerText.split('\n').map(v=>v.trim());
            return /404|not[-_]?found/i.test(location.pathname+' '+document.title) || lines.some(v=>/^404\b/.test(v) || new RegExp(pattern,'i').test(v)) || lines.includes(title);
          },[j.title,closed.source],{timeout:5500}).catch(()=>{});
          const final=new URL(page.url());
          if (!official(final)) {
            if (found404) record('closed',found404,'not_found');
            continue;
          }
          const lines=(await page.locator('body').innerText()).split('\n').map(x=>x.trim()).filter(Boolean);
          dead=notFound(0,final,await page.title(),lines)||found404;
          if (!dead && page.url().includes(id)) {
            const line=lines.find(v=>closed.test(v));
            if (line) record('closed',line);
            else if (lines.includes(j.title)) {
              const button=page.getByRole('button',{name:/^(?:立即申请|申请职位|投递简历|立即投递|申请此职位|Apply now)$/i}).first();
              if (await button.isVisible() && await button.isEnabled() && await button.evaluate(el=>!Array.from(el.classList).some(s=>/(?:^|[-_])disabled$/i.test(s)) && getComputedStyle(el).pointerEvents!=='none'))
                record('open','官网详情匹配职位名称并提供申请按钮');
            }
          }
        }
        if (dead) record('closed',dead,'not_found');
      } catch { if (found404) record('closed',found404,'not_found'); }
      finally { await page.close(); }
    }
  }
  try { await Promise.all(Array.from({length:5},worker)); } finally { await browser.close(); }
  fs.writeFileSync(output,JSON.stringify(evidence));
  console.log('取得详情状态',evidence.length,'其中 404',evidence.filter(j=>j.reasonCode==='not_found').length);
}
module.exports={notFound,matchingDetail,closed};
if (require.main===module) run(...process.argv.slice(2)).catch(e=>{console.error(e);process.exitCode=1;});
