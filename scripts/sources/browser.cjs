const {chromium}=require('playwright');
const fs=require('node:fs');const path=require('node:path');
const base={byte:'https://jobs.bytedance.com/experienced/position',bycamp:'https://jobs.bytedance.com/campus/position',ali:'https://talent-holding.alibaba.com/off-campus/position-list?lang=zh',qc:'https://talent.quark.cn/off-campus/position-list?lang=zh',ac:'https://careers.aliyun.com/off-campus/position-list?lang=zh',tc:'https://talent.taotian.com/off-campus/position-list?lang=zh',ks:'https://zhaopin.kuaishou.cn/#/official/social/',kst:'https://zhaopin.kuaishou.cn/#/official/trainee/',trip:'https://careers.ctrip.com/#/experienced/jobList',tripc:'https://careers.ctrip.com/#/campus/jobList'};
base.alicampus='https://campus-talent.alibaba.com/campus/position-list';
const aliGroup=JSON.parse(fs.readFileSync(__dirname+'/alibaba.json'));
for(const [i,[,home]] of aliGroup.entries())base['ag'+i]=new URL('/off-campus/position-list?lang=zh',home).href;
base.ag3='https://career.fliggy.com/off-campus/position-list?lang=zh';
const aliInternationalCircle='60005';
base.ag4='https://talent.alibaba.com/off-campus/position-list?lang=zh&circleCodes='+aliInternationalCircle;
base.ag13='https://talent.alibaba.com/off-campus/position-list?lang=zh&circleCodes=80266'; // 盒马官网重定向到这个招聘频道。
const spec={
 byte:['/search/job/posts','li.atsx-pagination-next','id title description requirement city_list city_info job_category recruit_type publish_time'],
 ali:['/position/search','', 'id name description requirement workLocations modifyTime categoryName experience degree'],
 ks:['/open/positions/simple','li.ant-pagination-next','id name workLocationsCode description positionDemand updateTime departmentName'],
 trip:['/getJobAd','li.ant-pagination-next','fromId jobTitle cityName publishDate requirements jobFamilyGroupName']};
const write=(file,obj)=>{fs.writeFileSync(file+'.new',JSON.stringify(obj));fs.renameSync(file+'.new',file)};
(async()=>{const browser=await chromium.launch(process.env.CHROME_CHANNEL ? {channel:process.env.CHROME_CHANNEL} : {});try{
await Promise.all(process.argv.slice(2).map(async key=>{
const name=key.split(/[~@]/)[0],word=key.split('~')[1]||'',category=key.split('@')[1]||'',family=name.startsWith('by')?'byte':(name.startsWith('ag')||['ali','qc','ac','tc','alicampus'].includes(name))?'ali':name.startsWith('trip')?'trip':'ks';
const [endpoint,nextSel,fields]=spec[family];
const byteGroup=family==='byte'&&category?JSON.parse(fs.readFileSync(path.join(__dirname,'byte-categories.json'))).find(v=>v.name.replace(/[\s/]/g,'')===category):null;
const origin=byteGroup?byteGroup.url:base[name], sep=origin.includes('?')?'&':'?',url=word?origin+sep+(family==='byte'?'keywords':'search')+'='+encodeURIComponent(word):origin;
const page=await browser.newPage({locale:'zh-CN'});const file=path.join(process.env.SCAN_DIR,'ui-'+key+'.json'),report={board:key,url,checked:process.env.SCAN_DATE,pages:0,complete:false};
const all=new Map();const pick=(x)=>Object.fromEntries(fields.split(' ').map(f=>[f,x[f]]).filter(([,v])=>v!==undefined));
const store=()=>write(file,{report,jobs:[...all.values()]});
const parse=v=>{if(family==='byte')return [v.data.job_post_list,v.data.count];if(family==='ali')return [v.content.datas,v.content.totalCount];if(family==='ks')return [v.result.list,v.result.total];return [v.retValue.recruitJobAdList,v.retValue.total]};
let lastPage=0;
try{
 const matches=r=>{
  if(!new URL(r.url()).pathname.endsWith(endpoint)||r.status()!==200)return false;
  if(name!=='ag4')return true;
  // 阿里国际官网可能先返回未选事业部的结果。每一页都要核对事业部编号。
  try{
   const codes=r.request().postDataJSON()?.circleCodes;
   return Array.isArray(codes)&&codes.includes(aliInternationalCircle);
  }catch{return false}
 };
 let res;[res]=await Promise.all([page.waitForResponse(matches,{timeout:30000}),page.goto(url,{waitUntil:'domcontentloaded',timeout:35000})]);
 if(category&&family==='ali'){
  const city=category.startsWith('地点·');
  [res]=await Promise.all([page.waitForResponse(r=>{if(!matches(r))return false;const body=r.request().postDataJSON()||{};return Boolean(city?body.regions?.length:body.categories?.length)},{timeout:14000}),page.getByRole('checkbox',{name:city?category.slice(3):category,exact:true}).evaluate(n=>n.click())]);
 }
 for(;;){let [items,total]=parse(await res.json());if(!Array.isArray(items))throw Error('无职位列表');
  if(family==='ks'&&report.pages===0){
   const domestic=await page.locator('body').innerText();
   if(!new URL(res.url()).searchParams.has('workLocationCode')){const newer=await page.waitForResponse(r=>matches(r)&&new URL(r.url()).searchParams.get('workLocationCode')==='domestic',{timeout:7000}).catch(()=>null);if(newer){res=newer;[items,total]=parse(await res.json())}}
  }
  if(!report.pages){report.total=Number(total);report.size=items.length}report.latestTotal=Number(total);report.pages++;const seen=all.size;
  for(const x of items){const id=String(x.id||x.fromId);all.set(id,pick(x))}
  if(!items.length||report.pages*report.size>=total){report.complete=true;report.stop='末页';break}
  if(all.size===seen)throw Error('结果重复');if(report.pages===1||report.pages%12===0)store();
  const first=items[0].title||items[0].name||items[0].jobTitle;
  if(report.pages===1&&first)await page.getByText(first,{exact:false}).first().waitFor({state:'attached',timeout:9000}).catch(()=>{});
  let nxt;
  if(name==='alicampus'){nxt=page.getByText(String(report.pages+1),{exact:true}).first()}else if(family==='ali'){
    const ui=page.locator('[class*="agination"] [class*="ight"],[class*="agination"] [class*="ext"], [class*="ageSwitch"] [class*="ight"],[title="下一页"],[aria-label="下一页"],[class*="arrow-right"],[class*="arrowRight"]');
    nxt=ui.last();
    if(!await nxt.count()){
     const indicator=page.getByText(new RegExp('^'+report.pages+'\\s*/\\s*\\d+$')).last();await indicator.waitFor({timeout:6000});
     const html=await indicator.evaluate(x=>x.parentElement.parentElement.outerHTML.slice(0,2800));if(report.pages===1)fs.writeFileSync(path.join(process.env.SCAN_DIR,'ali-pagination.txt'),html);
     nxt=indicator.locator('xpath=following-sibling::*[1]');
     if(!await nxt.count())nxt=indicator.locator('..').locator('xpath=following-sibling::*[1]');
    }
  }else nxt=page.locator(nextSel).last();
  await nxt.waitFor({state:'attached',timeout:8000});
  if((await nxt.getAttribute('class')||'').includes('disabled')||await nxt.isDisabled()){report.stop='官网末页按钮禁用';report.complete=report.pages*report.size>=total;break}
  const want=report.pages+1;
  await page.waitForTimeout(200);
  [res]=await Promise.all([page.waitForResponse(r=>{if(!matches(r))return false;const s=new URL(r.url()).searchParams;let body={};try{body=r.request().postDataJSON()||{}}catch{};const n=family==='ali'?body.pageIndex:family==='ks'?s.get('pageNum'):family==='trip'?body.pager?.index:Number(body.offset)/report.size+1;return Number(n)===want},{timeout:15000}),nxt.evaluate(x=>x.click())]);lastPage=want;
 }
}catch(e){report.stop=String(e.message).slice(0,190);if(family==='ali'){fs.writeFileSync(process.env.SCAN_DIR+'/ali-dom-'+key+'.txt',await page.evaluate(()=>[...document.querySelectorAll('span,div,i,button,svg')].filter(x=>/^\d+\s*\/\s*\d+$/.test(x.textContent.trim())&&x.children.length<2).slice(-5).map(x=>x.parentElement.parentElement.outerHTML.slice(-2500)).join('\n')).catch(()=>''))}}
finally{store();console.log(key,report.pages,all.size,report.stop);await page.close()}
}));
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
