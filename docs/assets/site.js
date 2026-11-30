'use strict';
function openUpdate(){
 if(location.hash.split('?')[0]==='#deepseek-update')document.getElementById('deepseek-update').open=true;
}
openUpdate();window.addEventListener('hashchange',openUpdate);
async function startCatalog(retry=false){
async function archivedJSON(path){
 const response=await fetch(path);
 if(!response.ok)throw new Error('未能读取 '+path+' ('+response.status+')');
 const file=await response.blob();
 const signature=new Uint8Array(await file.slice(0,2).arrayBuffer());
 return signature[0]===31&&signature[1]===139?new Response(file.stream().pipeThrough(new DecompressionStream('gzip'))).json():file.text().then(JSON.parse);
}
const dataTag=document.getElementById('research-data');
const $=id=>document.getElementById(id);
const escapeHTML=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const h=escapeHTML;
async function readEdition(){
 let D;
 if(dataTag.dataset.parts){
  const [edition,...parts]=await Promise.all([dataTag.dataset.src,...dataTag.dataset.parts.split(' ')].map(archivedJSON));
  D=edition;D.jobs=parts.flat();
  for(const [group,fields] of [['terms',['hits','forms']],['signals',['hits','examples']],['requirements',['hits']]]){
    for(const row of D[group]){
      for(const field of fields)row[field]=Object.create(null);
      row.codes.forEach((code,i)=>{
        if(!code)return;
        row.variants[code-1].forEach((value,k)=>{if(value!==null)row[fields[k]][D.jobs[i].id]=value});
      });
      delete row.codes;delete row.variants;
    }
  }
 }else if(dataTag.dataset.src)D=await archivedJSON(dataTag.dataset.src);
 else D=await new Response(new Blob([Uint8Array.from(atob(dataTag.textContent.trim()),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
 return D;
}
const catalogLink=$('catalog-index');
let D, live, catalog, jobText, researchTask, textTask;
if(catalogLink){
 const response=await fetch(catalogLink.href,{cache:retry?'reload':'default',signal:window.AbortSignal?.timeout?.(30000)});
 if(!response.ok)throw new Error('岗位索引 HTTP '+response.status);
 live=await response.json();
 catalog=live.jobs.map(row=>{
   const j={...row[row.length-1]};
   live.fields.forEach((key,i)=>{j[key]=row[i]});
   j.state??='open';j.observed??=live.date;j.kind??=j.kinds.join(' / ');return j;
 });
 D={profiles:Object.fromEntries(Object.entries(live.topics).map(([k,name])=>[k,{name}])),research:{date:live.baseline},guide:live.guide};
}else{
 D=await readEdition();live=D.live||await archivedJSON('data/live.json.gz');
 const oldJobs=new Map(D.jobs.map(j=>[j.id,j]));
 catalog=live.jobs.map(j=>{
   const old=oldJobs.get(j.id),merged={...old,...j};
   if(old&&old.board!==j.board){merged.previous=old;merged.edition='index'}
   return merged;
 });
}
const jobsById=new Map(catalog.map(j=>[j.id,j]));
const today=new Date().toLocaleDateString('sv-SE',{timeZone:'Asia/Shanghai'});
const cutoff=new Date(Date.parse(today)-live.freshDays*86400000).toISOString().slice(0,10);
function jobStatus(j){
 if(j.state==='open')return j.observed<cutoff?'pending':'open';
 return j.state==='unverified'?'pending':j.state;
}
const stateNames={open:'官网在列',pending:'待复核',unlisted:'连续未再列出',closed:'官网已关闭'};
function statusLabel(j){
 return j.state==='closed' && j.reasonCode==='not_found'?'官网 404 已作废':stateNames[jobStatus(j)];
}
$('catalog-date').dateTime=live.date;$('catalog-date').textContent=live.date.replaceAll('-','.');
$('catalog-note').textContent='上次更新 '+live.date+'。双类型岗位可从两个入口找到。';
const companyNames=catalogLink?live.companies:Object.keys(D.companies);
const topicIds=Object.keys(D.profiles);
let termsByLabel,members,corpus,researchReady=false;
const companiesOf=list=>new Set(list.map(j=>j.company)).size;
const option=(v,l)=>'<option value="'+h(v)+'">'+h(l)+'</option>';
const showCompany=(name)=>D.jobs.filter(j=>j.company===name);
const cache=new Map();
const summaryStats=(t,scope)=>{
  const key=t.kind+'|'+t.label+'|'+scope;if(cache.has(key))return cache.get(key);
  const matches=corpus[scope].filter(j=>t.hits[j.id]);
  let tf=0,dut=0,req=0;
  for(const j of matches){const [a,b]=t.hits[j.id];tf+=a+b;dut+=Number(a>0);req+=Number(b>0)}
  const result={matches,df:matches.length,tf,dut,req,companies:companiesOf(matches)};cache.set(key,result);return result;
};
const sourceLink=(url,label,cl='external')=>'<a class="'+cl+'" href="'+h(url)+'" target="_blank" rel="noopener noreferrer">'+h(label)+' ↗</a>';
const jobEvidence=jobs=>jobs.map(j=>'<button class="jd-link" data-job="'+h(j.id)+'">'+h(j.company)+' · '+h(j.title)+' ↗</button>').join('');
$('hero-n').textContent=catalog.length.toLocaleString('zh-CN');
$('coverage-list').innerHTML=companyNames.map(name=>'<span>'+h(name)+'</span>').join('');
$('company-filter').innerHTML=option('all','全部公司')+companyNames.map(k=>option(k,k)).join('');
$('topic-filter').innerHTML=option('all','全部方向')+topicIds.map(k=>option(k,D.profiles[k].name)).join('');
$('kind-filter').innerHTML=option('all','全部招聘类型')+['社招','校招','实习'].map(k=>option(k,k)).join('');
let guide=new Map(D.guide.map(g=>[g[0],g]));
const aliases=new Map(D.guide.flatMap(g=>[g[0],...g[1]].map(a=>[a.toLowerCase(),g[0]])));
const guideFor=name=>guide.get(aliases.get(name.toLowerCase()));
document.querySelector('.all-guides').textContent='查全部 '+guide.size+' 个术语 ↗';
const regEscape=s=>s.replace(/[.*+?^\x24{}()|[\]\\]/g,'\\\x24&');
const markPattern=new RegExp([...aliases.keys()].sort((a,b)=>b.length-a.length).map(s=>(/^[a-z]/i.test(s)?'(?<![a-z])':'')+regEscape(s)+(/[a-z]$/i.test(s)?'(?![a-z])':'')).join('|'),'gi');
function annotated(value){
 let html='',last=0;const seen=new Set();
 for(const m of String(value).matchAll(markPattern)){
   const key=aliases.get(m[0].toLowerCase());
   if(seen.has(key)||seen.size>=3)continue;
   seen.add(key);html+=h(value.slice(last,m.index))+'<button class="gloss" data-guide="'+h(key)+'">'+h(m[0])+'</button>';last=m.index+m[0].length;
 }
 return html+h(value.slice(last));
}
function ranked(kind,scope){
  return D.terms.filter(t=>t.kind===kind).map(t=>({t,...summaryStats(t,scope)})).filter(v=>v.df).sort((a,b)=>b.df-a.df||b.tf-a.tf||a.t.label.localeCompare(b.t.label,'zh-CN'));
}
const palettes={word:['#263d96','#203464','#405487','#3e5987','#535c6b'],concept:['#84432b','#633e30','#924c2d','#805741','#70584d']};
function packWords(root,items,palette){
  root.replaceChildren();const width=root.clientWidth,height=root.clientHeight;
  if(!items.length){root.innerHTML='<p class="empty">此方向的岗位正文未出现词典里的概念。</p>';return}
  const max=items[0].df,min=items.at(-1).df;
  const entries=items.map(({t,df,tf},i)=>{
    const b=document.createElement('button');b.className='cloud-word';b.dataset.term=t.label;b.textContent=t.label;
    b.title=t.label+' · '+df+' 岗 / '+tf+' 次';b.setAttribute('aria-label',b.title);
    b.style.fontWeight=i<3?'750':i<8?'650':'510';b.style.color=palette[i%palette.length];root.append(b);
    const share=max===min ? .3 : (Math.sqrt(df)-Math.sqrt(min))/(Math.sqrt(max)-Math.sqrt(min));
    return {b,size:14+(width>450?32:24)*share};
  });
  const midX=width/2,midY=height/2;let success=false;
  for(const scale of [1,.93,.86,.78,.70]){
    const placed=[];let ok=true;
    for(let idx=0;idx<entries.length;idx++){
      const {b,size}=entries[idx];b.style.fontSize=Math.max(13,Math.round(size*scale))+'px';
      const w=b.offsetWidth,hh=b.offsetHeight;let box=null;
      const fits=(x,y)=>x>=0&&y>=0&&x+w<=width&&y+hh<=height&&placed.every(p=>x+w+3<=p.x||p.x+p.w+3<=x||y+hh+1<=p.y||p.y+p.hh+1<=y);
      for(let n=0;n<1500&&!box;n++){
        const a=n*.36+idx*2.23,rx=Math.sqrt(n)*4.7;
        const x=Math.round(midX-w/2+Math.cos(a)*rx*1.62),y=Math.round(midY-hh/2+Math.sin(a)*rx*.68);
        if(fits(x,y))box={x,y,w,hh};
      }
      for(let y=0;!box&&y+hh<=height;y+=4)for(let x=0;!box&&x+w<=width;x+=4)if(fits(x,y))box={x,y,w,hh};
      if(!box){ok=false;break}
      placed.push(box);b.style.left=box.x+'px';b.style.top=box.y+'px';
    }
    if(ok){success=true;break}
  }
  if(!success){
    root.style.display='flex';root.style.alignContent='center';root.style.justifyContent='center';root.style.alignItems='center';root.style.flexWrap='wrap';
    for(const {b,size} of entries){b.style.position='static';b.style.fontSize=Math.min(20,size)+'px'}
  }else{root.style.display='block'}
}
function clouds(){
  const scope=$('lex-scope').value,narrow=$('cloud-words').clientWidth<400;
  $('corpus-note').textContent=' 当前统计 '+corpus[scope].length+' 份职责和要求齐全、去重后的正文。';
  const concepts=ranked('concept',scope);
  const shortcuts=scope==='all'?[['混合专家模型','MoE'],['检索增强生成','RAG'],['智能体运行环境','Harness'],['模型即服务','MaaS']]:concepts.filter(v=>guideFor(v.t.label)).slice(0,4).map(v=>[guideFor(v.t.label)[0],v.t.label]);
  $('pinned-terms').innerHTML=shortcuts.map(([key,label])=>'<button data-guide="'+h(key)+'">'+h(label)+' ↗</button>').join('');
  for(const kind of ['word','concept']){
    const all=kind==='concept'?concepts:ranked(kind,scope);
    const selected=all.slice(0,narrow?15:19);
    const container=kind==='word'?'words':'concepts';
    packWords($('cloud-'+container),selected,palettes[kind]);
    $(container+'-foot').innerHTML='<span>'+ (kind==='word'?'按岗位覆盖数':'同义词归并 · 按覆盖数')+'</span><button data-dictionary="'+kind+'" class="jd-link">查看全部 '+all.length+' 个'+(kind==='word'?'词':'概念')+' ↗</button>';
  }
}
function signals(){
 const scope=$('lex-scope').value;
 const docs=corpus[scope],totals=new Map();
 for(const j of docs)totals.set(j.company,(totals.get(j.company)||0)+1);
 const reqRows=D.requirements.map((r,i)=>{
   const hits=docs.filter(j=>r.hits[j.id]),counts=new Map();
   for(const j of hits)counts.set(j.company,(counts.get(j.company)||0)+1);
   const average=[...totals].reduce((n,[c,total])=>n+(counts.get(c)||0)/total,0)/(totals.size||1);
   return {i,name:r.label,n:hits.length,companies:counts.size,average};
 }).sort((a,b)=>b.n-a.n);
 $('req-table').innerHTML='<table><thead><tr><th>能力</th><th>提及岗位</th><th>公司</th><th>公司等权</th></tr></thead><tbody>'+reqRows.map(r=>'<tr><td><button class="jd-link" data-req="'+r.i+'">'+h(r.name)+' ↗</button></td><td>'+r.n+' / '+docs.length+'</td><td>'+r.companies+'</td><td>'+(r.average*100).toFixed(1)+'%</td></tr>').join('')+'</tbody></table><p class="mini-note">公司等权是先算每家公司有多少比例的岗位提及，再对有正文的公司取平均，让大公司的发帖量不左右结果。</p>';
 const candidates=D.signals.map((s,i)=>({s,i,n:docs.filter(j=>s.hits[j.id]).length}));
 if(scope!=='all')candidates.sort((a,b)=>b.n/Object.keys(b.s.hits).length-a.n/Object.keys(a.s.hits).length);
 $('signals').innerHTML=candidates.filter(v=>v.n).slice(0,3).map(({s,i,n})=>{
   return '<article class="signal"><h4>'+h(s.title)+'</h4><p>'+annotated(s.desc)+'</p><button class="evidence-link" data-signal="'+i+'">两组词共同出现于 '+n+' / '+docs.length+' 岗 ↗</button></article>';
 }).join('');
}
$('lex-scope').addEventListener('change',()=>{clouds();signals();saveSection('lexicon')});
let cloudWidth=0;
function renderTrends(filter='全部'){
  const list=D.trends.filter(t=>filter==='全部'||(filter==='招聘' ? t.type==='校招' : t.type!=='校招'));
  $('trend-filters').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.trend===filter)));
  $('trends').innerHTML=list.map(t=>'<article class="trend"><small>'+h(t.company)+' / '+h(t.type)+'</small><h3>'+h(t.title)+'</h3><p class="metric">'+h(t.metric)+'</p><p class="period">'+h(t.start)+' → '+h(t.end)+'</p><p>'+annotated(t.detail)+'</p><p class="limit">'+h(t.limit)+'</p><nav aria-label="'+h(t.title)+' 来源">'+t.sources.map(s=>sourceLink(s.url,s.label+' · '+s.date)).join('')+'</nav><div class="trend-job">相关岗位　'+jobEvidence([jobsById.get(t.job)])+'</div></article>').join('');
}
$('trend-filters').onclick=e=>{const b=e.target.closest('button[data-trend]');if(b)requestResearch(()=>renderTrends(b.dataset.trend))};
function jobCases(ids){
  return '<ul class="job-cases">'+ids.map(id=>{
    const [point,facts]=D.portraits.cases[id];
    return '<li><strong>'+h(point)+'</strong><p>'+annotated(facts)+'</p>'+jobEvidence([jobsById.get(id)])+'</li>';
  }).join('')+'</ul>';
}
function deepReadPage(){
 const r=D.research,s=D.signals[r.signal],counter=jobsById.get(r.counterJob),alt=new Set(r.alternateHits);
 const types=['agent','product'];
 const count=docs=>[docs.filter(j=>s.hits[j.id]).length,docs.length];
 const share=([n,t])=>(100*n/t).toFixed(1)+'%';
 const stat=([n,t])=>n+' / '+t+'（'+share([n,t])+'）';
 const sums=types.map(k=>count(corpus[k]));
 const cohorts=companyNames.map(name=>[name,...types.map(k=>count(corpus[k].filter(j=>j.company===name)))]).filter(([,a,p])=>a[1]&&p[1]);
 const signs=[0,0,0];
 for(const [,a,p] of cohorts){const delta=a[0]*p[1]-p[0]*a[1];signs[delta>0?0:delta===0?1:2]++}
 const table=cohorts.map(([name,a,p])=>'<tr><th scope="row">'+h(name)+'</th><td>'+stat(a)+'</td><td>'+stat(p)+'</td></tr>').join('');
 const after=types.map((k,i)=>sums[i][0]+corpus[k].filter(j=>alt.has(j.id)).length);
 const example=r.example;
 $('dialog-kind').textContent='市场深读 · '+r.date+' 招聘快照';
 $('dialog-body').innerHTML='<article class="deep-read"><h2 id="dialog-title">'+h(r.title)+'</h2><p class="deep-read-lead">'+h(r.verdict)+'</p>'+
 '<h3>先问：是岗位真不同，还是公司样本混在一起？</h3><p>把同时写到「'+h(s.a)+'」和「'+h(s.b)+'」作为一个窄信号。智能体工程命中 <strong>'+stat(sums[0])+'</strong>，产品经理是 <strong>'+stat(sums[1])+'</strong>。在两类均有正文的 '+cohorts.length+' 家公司中，工程比例 '+signs[0]+' 家更高、'+signs[1]+' 家相同、'+signs[2]+' 家更低；腾讯接近持平，携程是反例且样本小。</p>'+
 '<details class="deep-read-cohorts"><summary>查看逐公司分母和命中数</summary><table><caption class="sr">各公司招聘正文共现比例</caption><thead><tr><th scope="col">公司</th><th scope="col">智能体工程</th><th scope="col">AI 产品经理</th></tr></thead><tbody>'+table+'</tbody></table></details>'+
 '<h3>再问：没写进词表，等于没人负责吗？</h3><p>'+h(r.counter)+'</p><p>'+jobEvidence([counter])+' '+sourceLink(counter.url,'招聘官网')+'</p>'+
 '<p>只把「Tool 调用」添加为第一组的同义写法，其他规则不变：智能体工程从 '+sums[0][0]+' 增到 '+after[0]+' 份，产品经理从 '+sums[1][0]+' 增到 '+after[1]+' 份。这个反例被找回，两组关键词的命中差距仍在。人工读正文也能看到另一类漏计：有的产品岗直接要求建立任务完成率的评测方法，却未同时使用这两组词。不能用命中率推断哪类岗位更常负责验收。</p>'+
 '<h3>'+h(example.title)+'</h3><p>'+h(example.context)+'</p><ol>'+example.rows.map(([label,detail])=>'<li><b>'+h(label)+'：</b>'+h(detail)+'</li>').join('')+'</ol>'+
 '<p class="deep-read-limit">'+h(r.limit)+' <button class="jd-link" data-signal="'+r.signal+'" data-scope="all">查看共现规则与命中正文 ↗</button></p></article>';
}
let lens='topic',profile='base';
function profiles(){
  $('mode-topic').setAttribute('aria-pressed',String(lens==='topic'));$('mode-company').setAttribute('aria-pressed',String(lens==='company'));
  const isTopic=lens==='topic',keys=isTopic?topicIds:companyNames;
  $('profile-list').innerHTML=keys.map(k=>'<button data-profile="'+h(k)+'" aria-pressed="'+(k===profile)+'">'+h(isTopic?D.profiles[k].name:k)+'<span>'+ (isTopic?members[k]:showCompany(k)).length+'</span></button>').join('');
  const p=isTopic?D.profiles[profile]:D.companies[profile],subset=isTopic?members[profile]:showCompany(profile);
  const heading=isTopic?D.profiles[profile].name:profile;
  const topic=D.portraits.directions[profile],company=D.portraits.employers[profile];
  const docs=subset.filter(j=>j.corpus);
  const requirements=D.requirements.map((r,i)=>({label:r.label,i,count:docs.filter(j=>r.hits[j.id]).length})).sort((a,b)=>b.count-a.count).filter(r=>r.count).slice(0,3);
  const scope=isTopic?profile:'company/'+profile;
  const topDirections=isTopic?'':'<p class="mini-note">本公司收录较多的方向为 '+topicIds.map(key=>[D.profiles[key].short,subset.filter(j=>j.topic===key).length]).sort((a,b)=>b[1]-a[1]).filter(([,n])=>n).slice(0,3).map(([label,n])=>h(label)+' '+n+' 岗').join('、')+'。</p>';
  const counts='<details class="role-examples profile-req"><summary>样本中的任职要求</summary><p class="mini-note">按提及岗位数列出前三项。分母为本组职责和要求齐全、去重后的正文，命中也包括加分项。</p>'+
    requirements.map(r=>'<button class="match-row" data-req="'+r.i+'" data-scope="'+h(scope)+'"><strong>'+h(r.label)+' ↗</strong><small>'+r.count+' / '+docs.length+' 岗提及</small></button>').join('')+topDirections+'</details>';
  const roleExamples=isTopic&&p.roleExamples ? '<details class="role-examples"><summary>这些细分岗位，各看重什么经历？</summary><ul>'+p.roleExamples.map(([id,label,detail])=>'<li><b>'+h(label)+'</b>　'+h(detail)+' <button data-job="'+h(id)+'" class="jd-link">查看这份岗位 ↗</button></li>').join('')+'</ul></details>' : '';
  $('profile-content').innerHTML='<span class="profile-eyebrow">'+h(heading)+' · '+h(D.research.date)+' 样本 '+subset.length+' 岗'+(isTopic?' / '+companiesOf(subset)+' 家公司':' / '+new Set(subset.map(j=>j.topic)).size+' 个方向')+'</span><h3>'+h(p.focus)+'</h3>'+
    (isTopic?'<p class="profile-deliver">'+annotated(p.deliver)+'</p>':'')+
    '<h4>'+(isTopic?'工作中要作什么判断':'同一家公司怎样分工')+'</h4><p>'+annotated(isTopic?topic.work:company[0])+'</p>'+
    '<h4>对照真实岗位的职责与门槛</h4>'+jobCases(isTopic?topic.jobs:company[2])+
    '<div class="portfolio"><h4>'+(isTopic?'可以拿什么作品说明能力':'申请这些团队可以怎样准备')+'</h4><p>'+annotated(isTopic?topic.exercise:company[1])+'</p></div>'+
    counts+roleExamples+'<button class="profile-search" data-filter-'+(isTopic?'topic':'company')+'="'+h(profile)+'">查看近期在招岗位 →</button>';
}
$('mode-topic').onclick=()=>requestResearch(()=>{lens='topic';profile='base';profiles();saveSection('people')});
$('mode-company').onclick=()=>requestResearch(()=>{lens='company';profile=companyNames[0];profiles();saveSection('people')});
$('profile-list').onclick=e=>{const b=e.target.closest('button[data-profile]');if(b){profile=b.dataset.profile;profiles();saveSection('people');$('profile-list').querySelector('[aria-pressed=true]')?.focus({preventScroll:true})}};
const normalize=value=>String(value).normalize('NFKC').toLowerCase();
const searchable=new Map(catalog.map(j=>[j.id,normalize([j.title,j.company,j.city,D.profiles[j.topic].name,j.kind,j.meta,j.id,j.officialId].filter(Boolean).join(' '))]));
function applyJobText(records){
 jobText=records;
 for(const j of catalog){
   const info=records[j.id];
   if(info)searchable.set(j.id,searchable.get(j.id)+' '+normalize([...(info.summaryD||[]),...(info.summaryR||[]),...Object.values(info.facts||{}).flat(),...(info.terms||[])].join(' ')));
 }
}
function loadJobText(){
 if(!textTask)textTask=archivedJSON(live.textURL).then(applyJobText).catch(error=>{textTask=null;throw error});
 return textTask;
}
if(!catalogLink)applyJobText(Object.fromEntries(catalog.map(j=>[j.id,{...j,terms:D.terms.filter(t=>t.hits[j.id]).map(t=>t.label)}])));
const pageSize=live.pageSize||12;let page=0,searchWaiting=false;
function completeSearch(){
 searchWaiting=true;
 loadJobText().then(()=>{searchWaiting=false;jobList()}).catch(()=>{
   searchWaiting=false;
   if($('query').value.trim())statusMessage('技能索引暂未载入，当前按职位、公司、地点和编号搜索。',()=>jobList());
 });
}
function jobList(){
 const c=$('company-filter').value,d=$('topic-filter').value,k=$('kind-filter').value;
 const query=$('query').value.normalize('NFKC').trim().toLowerCase().split(/\s+/).filter(Boolean);
 const state=$('status-filter').value;
 const partial=query.length>0&&!jobText;
 if(partial){
   statusMessage('正在补全技能和任职要求的搜索结果。');
   if(!searchWaiting)completeSearch();
 }else statusMessage('');
 const list=catalog.filter(j=>(state==='all'||(state==='archived'?['unlisted','closed'].includes(jobStatus(j)):jobStatus(j)===state))&&(c==='all'||c===j.company)&&(d==='all'||d===j.topic)&&(k==='all'||j.kinds.includes(k))&&query.every(t=>searchable.get(j.id).includes(t)));
 const pages=Math.max(1,Math.ceil(list.length/pageSize)),displayPage=Math.min(Math.max(0,page),pages-1);
 if(!partial)page=displayPage;
 const visible=list.slice(displayPage*pageSize,(displayPage+1)*pageSize);
 $('job-list').innerHTML=visible.map(j=>'<button class="job-row" data-job="'+h(j.id)+'"><span class="job-main"><b>'+h(j.title)+'</b><small>'+h(j.city||'官网未列地点')+(state==='open'?'':' · '+h(statusLabel(j)))+'</small></span><span>'+h(j.company)+'</span><span>'+h(D.profiles[j.topic].name)+'</span><span>'+h(j.kinds.join(' / '))+'</span><span class="arrow" aria-hidden="true">↗</span></button>').join('')||(partial?'':'<p class="empty">没有匹配的岗位。可以删除关键词或重置筛选。</p>');
 $('jobs-total').textContent='累计 '+catalog.length.toLocaleString('zh-CN')+' 岗';
 $('result-count').textContent=list.length?(partial?'已找到 ':'共 ')+list.length+' 岗 · 当前显示 '+(displayPage*pageSize+1)+'–'+(displayPage*pageSize+visible.length):(partial?'':'0 个匹配岗位');
 $('page-info').textContent=(displayPage+1)+' / '+pages;$('page-prev').disabled=displayPage===0;$('page-next').disabled=displayPage===pages-1;
}
$('filter-form').onsubmit=e=>e.preventDefault();
for(const id of ['query','company-filter','topic-filter','kind-filter','status-filter'])$(id).addEventListener(id==='query'?'input':'change',()=>{page=0;jobList();saveSection('jobs')});
function resetJobs(){$('query').value='';$('status-filter').value='open';for(const k of ['company-filter','topic-filter','kind-filter'])$(k).value='all';page=0}
$('clear').onclick=()=>{resetJobs();jobList();saveSection('jobs')};
function changePage(by){page+=by;jobList();saveSection('jobs');$('filter-form').scrollIntoView({block:'start'});}
$('page-prev').onclick=()=>changePage(-1);$('page-next').onclick=()=>changePage(1);
function filterJobs(k,v){resetJobs();$(k+'-filter').value=v;jobList();saveSection('jobs');$('jobs').scrollIntoView()}
for(const link of document.querySelectorAll('a[href="#sources"]'))link.addEventListener('click',()=>$('method-details').open=true);
if(location.hash==='#sources')$('method-details').open=true;
const reader=$('reader');let stack=[],opener=null,results=[],resultText=null,shown=0;
const localFiles=new Map(),localCache=new Map();
const hosted=document.documentElement.hasAttribute('data-local-originals')&&['127.0.0.1','localhost'].includes(location.hostname);
const published=Boolean(dataTag.dataset.src);
function sourceFiles(j){
 const k=j.board;
 if(k.startsWith('market-'))return [k+'.json'];
 const files=k==='tx'?['tencent-details.json']:k==='txc'?['txc-details.json']:[];
 if(['dm','km','kc','zm','zc'].includes(k))files.push('list-'+k+'.json','moka-details.json');
 else files.push('ui-'+k+'.json','list-'+k+'.json');
 if(k==='ac'||k==='byte')files.push(...[...localFiles.keys()].filter(n=>n.startsWith('ui-'+k+'~')||n.startsWith('ui-'+k+'@')));
 return files;
}
function sourceText(input){
 const value=String(input||'').trim();
 const meaningful=s=>/^(?:暂无(?:描述|详情|内容|信息)?|无|[-—]+|N\/?A)$/i.test(s)?'':s;
 if(!/<\/?(?:p|div|br|ol|ul|li|span|b|strong)\b/i.test(value))return meaningful(value);
 const box=document.createElement('textarea');
 box.innerHTML=value.replace(/<\s*br\b[^>]*>|<\/(?:p|div|li|ol|ul)>/gi,'\n').replace(/<[^>]+>/g,'');
 return meaningful(box.value.trim());
}
async function showLocal(j,place=$('local-copy')){
 if(!place)return;
 place.textContent='正在读取当期招聘原文…';
 const id=String(j.officialId||j.id);let best=[],bestScore=0;
 const fields=raw=>{
   const d=sourceText(raw.dutiesRaw||raw.d||raw.description),r=sourceText(raw.reqRaw||raw.r||raw.requirement||raw.positionDemand),w=sourceText(raw.whole||raw.requirements);
   return (w?[['官网合并发布的正文',w]]:[['岗位职责',d],['任职要求与加分项',r]]).filter(([,s])=>s);
 };
 if(published&&j.sourceState!=='missing'){
   try{
     if(!localCache.has(j.board))localCache.set(j.board,archivedJSON('data/originals/'+encodeURIComponent(j.board)+'.json.gz'));
     const raw=(await localCache.get(j.board))[id];
     if(raw)best=fields(raw);
   }catch{
     localCache.delete(j.board);
     place.textContent='本次未能载入采集原文。重新展开可重试，也可以打开招聘官网。';
     return;
   }
 }else if(hosted&&!localFiles.size){
   try{
     const response=await fetch('/original/'+encodeURIComponent(j.board)+'/'+encodeURIComponent(id));
     if(response.ok)best=fields(await response.json());
   }catch{}
 }
 for(const name of [j.board+'.json.gz',...sourceFiles(j)]){
   const file=localFiles.get(name);if(!file)continue;
   try{
     if(!localCache.has(name)){
       const data=name.endsWith('.gz')?await new Response(file.stream().pipeThrough(new DecompressionStream('gzip'))).json():JSON.parse(await file.text());
       const index=Array.isArray(data.jobs)?new Map(data.jobs.map(v=>[String(v.id??v.fromId),v])):new Map(Object.entries(data));
       localCache.set(name,index);
     }
     const raw=localCache.get(name).get(id);if(!raw)continue;
     const blocks=fields(raw),w=sourceText(raw.whole||raw.requirements);
     if(!blocks.length||w.startsWith('职位信息\n')||w.includes('职位名称\n职位名称'))continue;
     const score=blocks.reduce((n,[,s])=>n+s.length,0);
     if(score>bestScore){best=blocks;bestScore=score}
     if(blocks.length===2||w.length>100)break;
   }catch{continue}
 }
 if(!place.isConnected)return;
 place.replaceChildren();
 for(const [name,content] of best){
   const heading=document.createElement('h3');heading.textContent=name;
   const p=document.createElement('p');p.className='raw-text';p.textContent=content;place.append(heading,p);
 }
 if(!best.length)place.textContent=j.sourceState==='missing'?'本期只取得职位信息，招聘页未提供可读的职责或要求。':published?'本期未取得该编号的可读原文，请使用上方官网链接核对。':'本机材料未找到该编号的正文。可以打开上方官网链接，或选择项目里的原文目录。';
}
$('raw-folder').onchange=()=>{
 localFiles.clear();localCache.clear();
 for(const f of $('raw-folder').files)if(/^(?:(?:ui|list|market)-.+|(?:tencent|txc|moka)-details)\.json$|^[a-z0-9-]+\.json\.gz$/.test(f.name))localFiles.set(f.name,f);
 const v=stack.at(-1);if(v?.type!=='job')return;
 if(localFiles.size)showLocal(jobsById.get(v.id));
 else if($('local-copy'))$('local-copy').textContent='这个目录里没有招聘采集稿，请选择本项目里的原文目录。';
};
function matchingRows(list,stat){
 results=list;resultText=stat;shown=0;
 return list.length?'<div id="match-list"></div><button class="profile-search" id="more-matches">查看更多岗位 ↓</button>':'<p class="empty">当前范围没有命中。</p>';
}
function nextMatches(){
 const place=$('match-list');if(!place)return;
 const next=results.slice(shown,shown+70);
 place.insertAdjacentHTML('beforeend',next.map(j=>'<button class="match-row" data-job="'+h(j.id)+'"><strong>'+h(j.company)+' · '+h(j.title)+' ↗</strong><small>'+h(resultText(j))+'</small></button>').join(''));
 shown+=next.length;$('more-matches').hidden=shown>=results.length;$('more-matches').textContent='再看 '+Math.min(70,results.length-shown)+' 岗 · 已显示 '+shown+' / '+results.length;
}
function guideList(){
 const q=$('guide-query').value.trim().toLowerCase();
 const found=D.guide.filter(([name,aliases])=>[name,...aliases].join(' ').toLowerCase().includes(q));
 $('guide-results').innerHTML=found.map(([name,aliases])=>'<button class="match-row" data-guide="'+h(name)+'"><strong>'+h(name)+'</strong>'+(aliases.length?'<small>'+h(aliases.join(' / '))+'</small>':'')+'</button>').join('')||'<p class="empty">没有找到这个名称或缩写。</p>';
}
function lesson(g){
 const name=g[0],[mechanism,example,check]=D.notes[name];
 const sources=(D.guideSources[name]||[]).map(([label,url])=>sourceLink(url,label));
 if(D.guideJobs[name])sources.push(jobEvidence([jobsById.get(D.guideJobs[name])]));
 const companion={'Pass@k':'连续成功率','连续成功率':'Pass@k','首个词元时延':'吞吐','吞吐':'首个词元时延','基于人类反馈的强化学习':'直接偏好优化','直接偏好优化':'基于人类反馈的强化学习'}[name];
 return '<div class="term-lesson"><h3>它怎样起作用</h3><p>'+h(mechanism)+'</p><h3>用一个例子理解</h3><p>'+h(example)+'</p><h3>怎样验证，什么时候容易误判</h3><p>'+h(check)+'</p></div>'+
   '<div class="lesson-sources">'+sources.join('')+'</div>'+(companion?'<button class="jd-link" data-guide="'+h(companion)+'">对照阅读 · '+h(companion)+' ↗</button>':'');
}
function jobSummary(j){
   const body=(arr=[])=>'<ul class="job-copy">'+arr.map(t=>'<li>'+annotated(t)+'</li>').join('')+'</ul>';
   const facts=j.facts||{};
   const fact=(title,keys)=>keys?.length?'<dt>'+h(title)+'</dt><dd>'+annotated(keys.join(' · '))+'</dd>':'';
   return j.sourceState==='missing'?'':j.edition==='read'?'<p class="mini-note">以下按官网条目整理。带点线的术语可点击查看。</p><h3>岗位职责</h3>'+body(j.summaryD)+'<h3>任职要求与加分项</h3>'+body(j.summaryR):'<h3>这份职位写了什么</h3><dl class="job-facts">'+fact(j.oneField?'招聘正文涉及':'职责涉及',facts.d)+fact('要求及优先项涉及',facts.r)+fact('正文中的学历或年限表述',facts.m)+fact('带优先或加分措辞的条目涉及',facts.p)+'</dl><p class="mini-note">以上按招聘原文抽取要点。各条件的适用方向、必选关系及完整条目见官网。</p>';
}
function dialogPage(v){
 $('reader-back').hidden=stack.length<2;
 if(v.type!=='job'&&!researchReady){
   $('dialog-kind').textContent='岗位研究';
   $('dialog-body').innerHTML='<h2 id="dialog-title">正在读取研究资料…</h2><p class="mini-note" role="status"></p>';
   const note=$('dialog-body').lastElementChild;
   requestResearch(()=>{if(stack.at(-1)===v&&note.isConnected)dialogPage(v)},()=>{
     if(!note.isConnected)return;
     $('dialog-title').textContent='研究资料暂未载入';retryButton(note,()=>dialogPage(v));
   });
   return;
 }
 if(v.type==='job'){
   const j=jobsById.get(v.id);
   $('dialog-kind').textContent='岗位详情 / '+j.company;
   $('dialog-body').innerHTML='<h2 id="dialog-title">'+h(j.title)+'</h2><div class="dm-meta">'+[j.company,j.city,j.kind,D.profiles[j.topic].name].filter(Boolean).map(h).join('　/　')+'</div><p class="mini-note">'+h(j.date?(j.dateKind||'官网日期')+' '+j.date:'官网未显示可核对的日期')+'　·　官网编号 '+h(j.officialId||j.id)+(j.officialId&&j.id!==j.officialId?'　·　本站编号 '+h(j.id):'')+'</p><p class="mini-note">'+h(statusLabel(j))+(j.state==='closed'&&j.checked?'　·　核验于 '+h(j.checked):'')+'　·　最近在官网见到 '+h(j.observed)+(j.firstAdded?'　·　本站收录 '+h(j.firstAdded):'')+(j.evidence?'　·　'+h(j.evidence):'')+'</p>'+(j.meta?'<p class="mini-note">'+h(j.meta)+'</p>':'')+sourceLink(j.url,j.state==='closed'?'查看原官网链接':j.sourceState==='missing'?'查看官网职位页面':'打开招聘官网','source-cta')+'<div id="job-summary"></div><button class="jd-link" data-glossary>查术语 ↗</button>';
   $('dialog-body').querySelector('.source-cta').insertAdjacentHTML('afterend','<details class="local-read"><summary>招聘官网采集原文 · '+h(j.rawDate||D.research.date)+'</summary>'+(hosted||published?'':'<p class="mini-note">首次选择项目里的 docs/data/originals 文件夹。此后可以逐岗阅读本机留存的职责、要求和加分项。</p><button id="choose-raw" class="jd-link">选择原文目录 ↗</button>')+'<div id="local-copy" aria-live="polite"></div></details>');
   const summary=$('job-summary');
   const renderSummary=()=>{if(summary.isConnected)summary.innerHTML=jobSummary({...j,...jobText?.[j.id]})};
   function readSummary(){
     summary.textContent='';
     loadJobText().then(renderSummary).catch(()=>{
       if(!summary.isConnected)return;
       summary.textContent='岗位要点暂未载入。';retryButton(summary,readSummary);
     });
   }
   if(jobText)renderSummary();else readSummary();
   const originalJob=j.previous;
   if(originalJob && originalJob.board!==j.board && (hosted||published)){
     const historyView=document.createElement('details');historyView.className='local-read previous-raw';
     historyView.innerHTML='<summary>对照 '+h(D.research.date)+' 研究版原文</summary><div></div>';
     historyView.ontoggle=()=>{if(historyView.open)showLocal(originalJob,historyView.lastElementChild)};
     $('dialog-body').querySelector('.local-read').after(historyView);
   }
   const local=$('dialog-body').querySelector('.local-read');
   local.ontoggle=()=>{if(local.open&&(localFiles.size||hosted||published))showLocal(j)};local.open=Boolean(localFiles.size)||hosted||published;
   if($('choose-raw'))$('choose-raw').onclick=()=>$('raw-folder').click();
 }else if(v.type==='deep-read'){
   deepReadPage();
 }else if(v.type==='glossary'){
   $('dialog-kind').textContent='术语速查 · '+guide.size+' 个概念';$('dialog-body').innerHTML='<h2 id="dialog-title">查一个 AI 术语</h2><input id="guide-query" type="search" aria-label="搜索术语" placeholder="输入中文或缩写，如 MaaS、GRPO"><div id="guide-results"></div>';
   guideList();$('guide-query').addEventListener('input',guideList);
 }else if(v.type==='guide'){
   const g=guide.get(v.id);
   const counted=D.terms.filter(t=>guideFor(t.label)===g);
   $('dialog-kind').textContent='术语解释';
   $('dialog-body').innerHTML='<h2 id="dialog-title">'+h(g[0])+'</h2>'+(g[1].length?'<p class="dm-meta">'+h(g[1].join(' / '))+'</p>':'')+
     '<p class="dialog-copy">'+h(g[2])+'</p>'+lesson(g)+counted.map(t=>'<p><button class="profile-search" data-term="'+h(t.label)+'" data-scope="'+h(v.scope)+'">查看“'+h(t.label)+'”的词频和岗位 →</button></p>').join('');
 }else if(v.type==='term'){
   const t=termsByLabel.get(v.id),st=summaryStats(t,v.scope),scope=v.scope==='all'?'全部方向':D.profiles[v.scope].name;
   const g=guideFor(t.label);
   const variants=new Map();
   for(const j of st.matches)for(const [form,count] of Object.entries(t.forms[j.id]||{}))variants.set(form,(variants.get(form)||0)+count);
   const spellings=Array.from(variants).sort((a,b)=>b[1]-a[1]).map(([word,count])=>h(word)+' '+count+' 次').join('　·　');
   $('dialog-kind').textContent=(t.kind==='word'?'高频原词':'实践概念')+' / '+scope;
   $('dialog-body').innerHTML='<h2 id="dialog-title">'+h(t.label)+'</h2><p class="dialog-copy">'+h(t.desc)+'</p>'+
     '<div class="counts">'+[[st.tf,'正文出现次数'],[st.df,'覆盖岗位 / '+corpus[v.scope].length],[st.companies,'覆盖公司']].map(([n,s])=>'<div><b>'+n+'</b><span>'+h(s)+'</span></div>').join('')+'</div>'+
     (g?lesson(g):'<h3>在招聘要求里怎么读</h3><p>'+h(D.wordNotes[t.label])+'</p>')+
     '<h3>出现在哪些岗位</h3><p class="mini-note">词条写法　'+h(t.aliases)+(spellings?'<br>本范围实际命中　'+spellings:'')+'<br>职责中有 '+st.dut+' 岗，任职要求或加分项中有 '+st.req+' 岗。同一岗位可同时出现。</p>'+
     matchingRows(st.matches.slice().sort((a,b)=>t.hits[b.id].reduce((x,y)=>x+y)-t.hits[a.id].reduce((x,y)=>x+y)),j=>'职责 '+t.hits[j.id][0]+' 次 · 要求 '+t.hits[j.id][1]+' 次');
 }else if(v.type==='req'){
   const company=v.scope.startsWith('company/')?v.scope.slice(8):'';
   const entry=D.requirements[Number(v.id)],docs=company?showCompany(company).filter(j=>j.corpus):corpus[v.scope],list=docs.filter(j=>entry.hits[j.id]);
   $('dialog-kind').textContent='共性要求 / '+(company||(v.scope==='all'?'全部方向':D.profiles[v.scope].name));
   $('dialog-body').innerHTML='<h2 id="dialog-title">'+h(entry.label)+'</h2><p class="dialog-copy">'+list.length+' / '+docs.length+' 份正文在要求或加分项中提到这组能力，来自 '+companiesOf(list)+' 家公司。每行显示该岗位首先命中的词，打开可核对条件强度。</p>'+matchingRows(list,j=>'要求或加分项提及　'+entry.hits[j.id]);
 }else if(v.type==='dictionary'){
   const all=ranked(v.id,v.scope);$('dialog-kind').textContent='词典 / '+(v.scope==='all'?'全部方向':D.profiles[v.scope].name);
   $('dialog-body').innerHTML='<h2 id="dialog-title">'+(v.id==='word'?'高频词汇':'前沿实践与概念')+'</h2><p class="dialog-copy">按岗位覆盖数排序。点词条看定义、匹配口径和所有命中岗位。</p>'+all.map(o=>'<button class="match-row" data-term="'+h(o.t.label)+'" data-scope="'+v.scope+'"><strong>'+h(o.t.label)+'</strong><small>'+o.df+' 岗　·　'+o.tf+' 次　·　'+o.companies+' 家公司</small></button>').join('');
 }else{
   const s=D.signals[Number(v.id)],docs=corpus[v.scope],list=docs.filter(j=>s.hits[j.id]);
   const counts=new Map();
   for(const j of docs){
     if(!counts.has(j.company))counts.set(j.company,[0,0]);
     const row=counts.get(j.company);row[1]++;if(s.hits[j.id])row[0]++;
   }
   const companyTable='<details class="requirement-panel"><summary>按公司核对样本</summary><table><thead><tr><th>公司</th><th>共同命中</th><th>可统计正文</th></tr></thead><tbody>'+[...counts].sort((a,b)=>b[1][0]-a[1][0]).map(([name,[n,total]])=>'<tr><td>'+h(name)+'</td><td>'+n+'</td><td>'+total+'</td></tr>').join('')+'</tbody></table></details>';
   $('dialog-kind').textContent='文本共现 / '+(v.scope==='all'?'全部方向':D.profiles[v.scope].name);
   $('dialog-body').innerHTML='<h2 id="dialog-title">'+h(s.title)+'</h2><p class="dialog-copy">'+h(s.desc)+'</p><p><b>'+h(s.a)+' × '+h(s.b)+'</b></p><p class="mini-note">'+list.length+' / '+docs.length+' 岗同时命中两组词，涉及 '+companiesOf(list)+' 家公司。两组词可出现在同一岗位的不同栏目。下列岗位可核对实际用词。</p>'+companyTable+'<h3>共同命中的岗位</h3>'+matchingRows(list.slice().sort((a,b)=>Number(s.preferred.includes(b.id))-Number(s.preferred.includes(a.id))),j=>[s.a,s.b].map((n,i)=>s.examples[j.id][i].join('、')+'（'+['职责','要求'].filter((_,k)=>s.hits[j.id][i][k]).join('、')+'）').join('　/　'));
 }
 if($('match-list')){nextMatches();$('more-matches').onclick=nextMatches}
 reader.scrollTop=0;if(reader.open)$('close-reader').focus({preventScroll:true});
}
const filterNames=['company','topic','kind','status'];
function route(section,params){
 const query=params.toString();
 return '#'+section+(query?'?'+query:'');
}
function sectionRoute(section){
 const params=new URLSearchParams();
 if(section==='jobs'){
   for(const name of filterNames){const val=$(name+'-filter').value;if(val!==(name==='status'?'open':'all'))params.set(name,val)}
   if($('query').value.trim())params.set('q',$('query').value.trim());
   if(page)params.set('page',String(page+1));
 }else if(section==='people')params.set(lens==='topic'?'profile':'company',profile);
 else if(section==='lexicon'&&$('lex-scope').value!=='all')params.set('scope',$('lex-scope').value);
 return route(section,params);
}
function saveSection(section){history.replaceState(null,'',sectionRoute(section))}
for(const button of document.querySelectorAll('[data-share]')){
 if(!published)continue;
 button.hidden=false;
 const label=button.textContent;
 let timer;
 button.onclick=async()=>{
   const url=new URL(location.href);
   if(button.dataset.share==='jobs')url.hash=sectionRoute('jobs');
   try{
     await navigator.clipboard.writeText(url.href);button.textContent='已复制';
     clearTimeout(timer);timer=setTimeout(()=>{button.textContent=label},1600);
   }catch{window.prompt('复制这个链接',url.href)}
 };
}
let background='#jobs';
function readerRoute(v){
 const [section,query]=background.slice(1).split('?');
 const params=new URLSearchParams(query);
 if(v.type==='job')params.set('job',v.id);
 else{
   params.set('read',v.type);
   if(v.id!=='')params.set('id',v.id);
   if(v.scope!=='all')params.set('range',v.scope);
 }
 return route(section,params);
}
function pushReader(type,id,scope='all',fromURL=false){
 const first=!reader.open;
 if(first){
   opener=document.activeElement;stack=[];
   if(!fromURL)background=opener?.closest('#deepseek-update')?'#deepseek-update':sectionRoute(opener?.closest('section')?.id||'jobs');
 }
 const v={type,id,scope};stack.push(v);dialogPage(v);
 if(!fromURL){
   if(first){history.replaceState(null,'',background);history.pushState({reader:true},'',readerRoute(v))}
   else history.replaceState(history.state,'',readerRoute(v));
 }
 if(first){reader.showModal();$('close-reader').focus({preventScroll:true})}
}
function closeReader(){
 if(history.state?.reader){history.back();return}
 history.replaceState(null,'',background);reader.close();
}
function restoreRoute(){
 const [section,query]=location.hash.slice(1).split('?');
 const params=new URLSearchParams(query),value=key=>params.get(key)||'';
 if(!researchReady&&(value('read')||['people','lexicon','sources'].includes(section))){
   const hash=location.hash;
   $(section)?.scrollIntoView();requestResearch(()=>{if(location.hash===hash)restoreRoute()});return;
 }
 if(section==='jobs'){
   resetJobs();
   for(const key of filterNames){
     const select=$(key+'-filter');
     if(Array.from(select.options).some(o=>o.value===value(key)))select.value=value(key);
   }
   $('query').value=value('q');page=Math.max(0,(Number.parseInt(value('page'),10)||1)-1);jobList();
 }else if(section==='people'){
   lens=companyNames.includes(value('company'))?'company':'topic';
   profile=lens==='company'?value('company'):topicIds.includes(value('profile'))?value('profile'):'base';profiles();
 }else if(section==='lexicon'){
   $('lex-scope').value=topicIds.includes(value('scope'))?value('scope'):'all';clouds();signals();
 }else if(section==='sources')$('method-details').open=true;
 const target=$(section);
 if(section==='deepseek-update'){target.open=true;target.scrollIntoView()}
 if(query&&target?.matches('section'))target.scrollIntoView();
 const job=value('job'),kind=value('read'),id=value('id'),range=value('range');
 const scope=topicIds.includes(range)||(kind==='req'&&range.startsWith('company/')&&companyNames.includes(range.slice(8)))?range:'all';
 const valid=kind==='deep-read'||kind==='glossary'||(kind==='guide'&&guide.has(id))||(kind==='term'&&termsByLabel.has(id))||(kind==='dictionary'&&['word','concept'].includes(id))||(['signal','req'].includes(kind)&&/^\d+$/.test(id)&&Number(id)<(kind==='signal'?D.signals:D.requirements).length);
 if((job&&jobsById.has(job))||valid){
   for(const k of ['read','id','job','range'])params.delete(k);
   background=route(target?.matches('section,#deepseek-update')?section:'jobs',params);stack=[];
   pushReader(job&&jobsById.has(job)?'job':kind,job&&jobsById.has(job)?job:id,scope,true);
 }else if(reader.open)reader.close();
}
$('reader-back').onclick=()=>{if(stack.length>1){stack.pop();const v=stack.at(-1);dialogPage(v);history.replaceState(history.state,'',readerRoute(v))}};
$('close-reader').onclick=closeReader;
reader.addEventListener('cancel',e=>{e.preventDefault();closeReader()});
reader.addEventListener('close',()=>{stack=[];if(opener instanceof HTMLElement&&opener.isConnected)opener.focus({preventScroll:true})});
reader.addEventListener('click',e=>{if(e.target===reader){const r=reader.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)closeReader()}});
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;const x=b.dataset,scope=x.scope||$('lex-scope').value;
 if(x.job)pushReader('job',x.job,scope);
 else if(x.deepRead!==undefined)pushReader('deep-read','',scope);
 else if(x.glossary!==undefined)pushReader('glossary','',scope);
 else if(x.guide)pushReader('guide',x.guide,scope);
 else if(x.term)pushReader('term',x.term,scope);
 else if(x.dictionary)pushReader('dictionary',x.dictionary,scope);
 else if(x.signal!==undefined)pushReader('signal',x.signal,scope);
 else if(x.req!==undefined)pushReader('req',x.req,scope);
 else if(x.filterTopic)filterJobs('topic',x.filterTopic);
 else if(x.filterCompany)filterJobs('company',x.filterCompany);
});
function initializeResearch(edition){
 D=edition;
 termsByLabel=new Map(D.terms.map(t=>[t.label,t]));
 guide=new Map(D.guide.map(g=>[g[0],g]));
 members=Object.fromEntries(topicIds.map(k=>[k,D.jobs.filter(j=>j.topic===k)]));
 members.all=D.jobs;
 corpus=Object.fromEntries(Object.entries(members).map(([k,list])=>[k,list.filter(j=>j.corpus)]));
 $('seg-rows').innerHTML=D.ranks.map(r=>'<tr><td>'+h(r.word)+'</td><td>'+r.jobs+'</td><td>'+r.times+'</td></tr>').join('');
 $('lex-scope').innerHTML=option('all','全部方向 · '+corpus.all.length)+topicIds.map(k=>option(k,D.profiles[k].name+' · '+corpus[k].length)).join('');
 renderTrends();
 $('market-studies').innerHTML=D.market.map(story=>{
   const signal=D.signals[story.signal],matches=corpus.all.filter(j=>signal.hits[j.id]);
   const facts=story.facts.map(([date,label,url,observation])=>'<p class="study-fact"><small>'+h(date)+'</small>'+annotated(observation)+' '+sourceLink(url,label)+'</p>').join('');
   return '<details class="market-study"><summary><h3>'+h(story.title)+'</h3><span class="study-lead">'+h(story.lead)+'</span></summary>'+
     '<div class="study-content"><div class="study-evidence"><div><h4>团队公开做了什么</h4>'+facts+'</div><div><h4>落到哪些岗位</h4>'+jobCases(story.jobs)+'</div></div>'+
     '<div class="study-reading"><h4>这些岗位共同指向什么</h4><p>'+annotated(story.interpretation)+'</p>'+
     '<button class="evidence-link" data-signal="'+story.signal+'" data-scope="all">“'+h(signal.a)+'”与“'+h(signal.b)+'”共同出现于 '+matches.length+' / '+corpus.all.length+' 份正文 · '+companiesOf(matches)+' 家公司 ↗</button>'+
     '<h4>实际怎样做决定</h4><p>'+annotated(story.decision)+'</p><p class="study-limit">'+h(story.limit)+'</p></div></div></details>';
 }).join('');
 const coverage=D.coverage,seen=Object.values(coverage).reduce((n,c)=>n+c.seen,0);
 const legacy=Object.values(coverage).reduce((n,c)=>n+c.legacy,0);
 const coverageNotes={
  '字节跳动':'社招总列表显示上限为 10,000 条。另将官网列出的九个职业类别逐类翻到末页，再与总列表合并。校园入口覆盖当日默认批次，翻页期间有职位增删。',
  '阿里巴巴':'对照集团导航检查 19 个社招入口，并读取集团校园目录的默认批次。阿里云无筛选列表在第 51 页返回空页，按职位类别、城市和关键词补查。多轮检索期间官网首屏总量发生变化。',
  '腾讯':'社会招聘目录含海外岗位。国内校园入口包括按独立编号开放申请的青云研究课题，职责及要求取自各课题页。综合投递入口不计入 AI 岗位。',
  '美团':'校园岗位按当日公开目录默认项目读取；另设的专场和内推职位可能有差异。',
  '京东':'分别读取社会招聘和校园招聘官网的职位列表，校园目录包含应届和实习项目。编号对应职位发布，部分发布含多个城市或细分方向。',
  '携程':'综合社招与校园入口，没有限制工作地点。多职责合并发布时仍按一个编号。',
  '小红书':'官网分页过程中总量可能变化，同一职位编号只保留一次。',
  '快手':'社会招聘与日常实习采用国内入口。各招聘项目用公开的职位编号核对。',
  'DeepSeek':'官方招聘首页与其链接的招聘系统交叉核对。部分团队把多个工种放进同一条招聘，部分同时接受实习和全职申请。',
  'Kimi（月之暗面）':'由 Kimi 招聘官网进入社会和校园两套目录，移除技术类别的预选筛选，包含公开实习岗位。',
  '智谱（GLM）':'智谱招聘官网链接到社会与校园两套目录。不同城市或不同编号可出现同名职位。'
 };
 $('method-intro').textContent='截至 2026 年 11 月 20 日，按公司和职位编号去重，共筛查 '+seen+' 条官网目录记录。研究样本收录 '+D.jobs.length+' 个，其中 '+legacy+' 个来自先前逐岗核验的材料，本轮未再次检出。另有 '+D.jobs.filter(j=>j.sourceState==='missing').length+' 岗只有职位信息、未取得可读正文。标题明确涉及 AI，或职责直接涉及模型、算法系统、AI 产品及其客户交付，均可纳入。部分入口含海外职位。';
 $('source-list').innerHTML=companyNames.map(name=>{
  const c=coverage[name],js=showCompany(name);
  const lines=c.boards.map(b=>'<li>'+sourceLink(b.url,b.label)+'　'+(b.pages?b.pages+' 页'+(b.extra?'（主列表）':'')+' · 目录 '+b.read+' 条 · 相关 '+b.ai+' 条'+(b.total!=null?' · 首屏标示 '+b.total+' 条':'')+(b.complete?'':' · 仅取得部分列表')+(b.extra?'。无筛选 '+b.initial+' 条，分组补回 '+(b.read-b.initial)+' 条':''):'此入口未取得可核验的职位列表')+'</li>').join('');
  const n=state=>js.filter(j=>j.sourceState===state).length;
  return '<details class="source-entry"><summary><b>'+h(name)+'</b><span>筛查 '+c.seen+' · 收录 '+js.length+' · 统计正文 '+js.filter(j=>j.corpus).length+'</span></summary><p>'+h(coverageNotes[name])+'</p><p>可识别职责和要求 '+n('both')+' 岗；官网合并发布、两栏未能同时识别 '+n('merged')+' 岗；仅返回一栏 '+n('partial')+' 岗；无可读正文 '+n('missing')+' 岗。</p><ul>'+lines+'</ul></details>';
 }).join('');
 signals();profiles();clouds();
 new ResizeObserver(es=>{const w=Math.round(es[0].contentRect.width);if(w!==cloudWidth){cloudWidth=w;requestAnimationFrame(clouds)}}).observe($('cloud-words'));
 researchReady=true;
}
function requestResearch(done,failed){
 if(researchReady){done?.();return}
 if(!researchTask){
   for(const id of ['lexicon','people','sources','market']){
     const node=$(id).querySelector('.research-status')||document.createElement('p');
     node.className='mini-note research-status';node.setAttribute('role','status');node.textContent='正在读取岗位研究资料…';
     ($(id).querySelector('.section-heading, summary')||$(id).firstElementChild).after(node);
   }
   researchTask=(catalogLink?readEdition():Promise.resolve(D)).then(edition=>{
     initializeResearch(edition);
     document.querySelectorAll('.research-status').forEach(node=>node.remove());
   }).catch(error=>{
     researchTask=null;
     for(const node of document.querySelectorAll('.research-status')){
       node.textContent='研究资料暂未载入。';retryButton(node,()=>requestResearch(()=>restoreRoute()));
     }
     throw error;
   });
 }
 researchTask.then(done,failed||(()=>{}));
}
if('IntersectionObserver' in window){
 const observer=new IntersectionObserver(entries=>{
   if(entries.some(e=>e.isIntersecting)){observer.disconnect();requestResearch()}
 });
 for(const id of ['lexicon','people','method-details'])observer.observe($(id));
}else requestResearch();
for(const id of ['market-more','market-archive','method-details'])$(id).addEventListener('toggle',()=>{if($(id).open&&!researchReady)requestResearch()});
for(const id of ['query','company-filter','topic-filter','kind-filter','status-filter','clear'])$(id).disabled=false;
jobList();
window.addEventListener('hashchange',restoreRoute);
if(location.hash)restoreRoute();
}
function retryButton(node,retry){
 const b=document.createElement('button');b.type='button';b.className='jd-link';b.textContent='重试';b.onclick=retry;node.append(' ',b);
}
function statusMessage(text,retry){
 const node=document.getElementById('catalog-loading');
 if(!node)return;
 node.textContent=text;node.hidden=!text;
 if(retry)retryButton(node,retry);
}
function openCatalog(retry=false){
 statusMessage('正在载入岗位筛选。');
 startCatalog(retry).catch(error=>{
   console.error(error);
   statusMessage('岗位筛选暂未载入，可重试或下载岗位 CSV。',()=>openCatalog(true));
   const link=document.createElement('a');link.href='#jobs';link.textContent='查看首批岗位';
   document.getElementById('catalog-loading')?.append(' ',link);
 });
}
if(location.hash.startsWith('#jobs?'))document.getElementById('jobs')?.scrollIntoView();
openCatalog();
