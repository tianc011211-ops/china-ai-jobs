const {chromium}=require('playwright');
const fs=require('node:fs');
const boards={dm:['social-recruitment/high-flyer/140576','社招'],km:['apply/moonshot/148506','社招'],kc:['campus-recruitment/moonshot/148507','校招'],zm:['social-recruitment/zphz/148983','社招'],zc:['campus-recruitment/zphz/148984','校招']};
(async()=>{const b=await chromium.launch(process.env.CHROME_CHANNEL ? {channel:process.env.CHROME_CHANNEL} : {});try{
 for(let start=0;start<process.argv.length-2;start+=3)await Promise.all(process.argv.slice(start+2,start+5).map(async key=>{
  const [path,kind]=boards[key],url='https://app.mokahr.com/'+path+'#/jobs';const p=await b.newPage({locale:'zh-CN'}), rows=new Map(),report={board:key,url,checked:process.env.SCAN_DATE,pages:0,complete:false}; const store=()=>fs.writeFileSync(process.env.SCAN_DIR+'/list-'+key+'.json',JSON.stringify({jobs:[...rows.values()],report}));
  try{await p.goto(url,{waitUntil:'domcontentloaded',timeout:30000}); const card='a[href^="#/job/"]:has(span[class*="title-"])';await p.locator(card).first().waitFor({timeout:22000});await p.waitForFunction(()=>/[1-9][\d,]*\s*结果/.test(document.body.innerText),null,{timeout:15000});
   report.total=Number((await p.locator('body').innerText()).match(/([\d,]+)\s*结果/)[1].replace(/,/g,''));
   for(;;){const items=await p.locator(card).evaluateAll(els=>els.map(a=>{
    const grab=(sel)=>a.querySelector(sel)?.innerText?.trim()||'';
    const content=a.querySelector('[class*="job-description-"]');
    const detail=content?[...content.children].map(n=>(n.innerText||n.textContent).trim()).filter(Boolean).join('\n'):'';
    const meta=[...a.querySelectorAll('[class*="info-"] .no-adaptive-tooltip')].map(n=>n.textContent.trim()).filter(Boolean);
    return {id:a.href.split('/').at(-1),url:a.href,title:grab('span[class*="title-"]'),meta,whole:detail||grab('[class*="short-description-"]'),date:grab('[class*="published-at"]').match(/\d{4}-\d\d-\d\d/)?.[0]||''};
   }));
   if(!items.length||items.some(j=>!j.id||!j.title))throw Error('职位卡缺少标题或编号');
   const previous=rows.size;
   for(const j of items){j.url='https://app.mokahr.com/'+path+'#/job/'+j.id;j.group=j.meta.join(' / ');j.city=j.meta.find(x=>/市|北京|上海|江苏|浙江|深圳|香港|新加坡|美国|Remote|远程|全国|省|区|·/.test(x))||'';j.kind=j.meta.some(x=>/实习/.test(x))||j.title.includes('实习')?'实习':kind;j.dateKind='发布';j.d='';j.r='';delete j.meta;rows.set(j.id,j);}
   report.pages++;if(previous===rows.size)throw Error('列表重复');store();
   const nxt=p.locator('button[class*="Pagination-forward"]').last();
   if(report.pages*Math.max(items.length,30)>=report.total||!await nxt.count()||await nxt.isDisabled()){report.complete=true;report.stop='末页';break}
   const previousIds=items.map(j=>j.id).join(',');await nxt.evaluate(x=>x.click());await p.waitForFunction(([s,ids])=>{const links=[...document.querySelectorAll(s)];return links.length&&links.map(x=>x.href.split('/').at(-1)).join(',')!==ids},[card,previousIds],{timeout:20000});await p.waitForTimeout(280);
   }
  }catch(e){report.stop=String(e.message).slice(0,130)}finally{store();console.log(key,rows.size,report);await p.close();}
 }));
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
