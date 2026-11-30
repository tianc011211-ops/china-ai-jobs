import re
from urllib.parse import urlsplit
from datetime import datetime,timezone,timedelta
from bs4 import BeautifulSoup

def clean(s):
 s=str(s or '').strip()
 return BeautifulSoup(s,'html.parser').get_text('\n',strip=True) if re.search(r'</?(?:p|div|br|span|strong|ol|li)\b',s,re.I) else s
def date(v):
 if not v:return ''
 if isinstance(v,(int,float)) or str(v).isdigit():
  return datetime.fromtimestamp(int(v)/(1000 if int(v)>10**11 else 1),timezone(timedelta(hours=8))).date().isoformat()
 m=re.match(r'(\d{4})[年/-](\d\d?)[月/-](\d\d?)',str(v))
 return '-'.join(x.zfill(2) for x in m.groups()) if m else ''
def row(i,title,url,city='',d='',r='',kind='社招',dt='',who='',whole='',group=''):
 return dict(id=str(i),title=title.strip(),url=url,city=city or '',d=clean(d),r=clean(r),kind=kind,date=date(dt),dateKind=who,whole=clean(whole),group=group or '')
def pull(k, t, response):
 v=response
 if k.startswith('by'):
  deck='campus' if k=='bycamp' else 'experienced';a=v['data'];rows=[row(x['id'],x['title'],f"https://jobs.bytedance.com/{deck}/position/{x['id']}/detail",' / '.join(y['name'] for y in (x.get('city_list') or [x.get('city_info') or {}]) if y.get('name')),x['description'],x['requirement'],(x.get('recruit_type') or {}).get('name') or ('校招' if k=='bycamp' else '社招'),x['publish_time'],'发布',group=(x.get('job_category') or {}).get('name')) for x in a['job_post_list']]
  return rows,a['count']
 if k in ('ali','ac','qc','tc','alicampus') or k.startswith('ag'):
  a=v['content'];host='https://'+urlsplit(t['path']).netloc
  rows=[]
  for x in a['datas']:
   job=row(x['id'],x['name'],host+'/off-campus/position-detail?positionId='+str(x['id']),' / '.join(x.get('workLocations') or []),x['description'],x['requirement'],dt=x.get('modifyTime'),who='更新',group=x.get('categoryName'))
   degree={'bachelor':'本科','master':'硕士','doctorate':'博士','college':'大专','other':'其他'}.get(x.get('degree'))
   exp=x.get('experience') or {};lo,hi=exp.get('from'),exp.get('to')
   years=(f'{lo}–{hi} 年' if hi is not None else f'{lo} 年') if lo is not None else (f'上限 {hi} 年' if hi is not None else '')
   fields=[val for val in ('学历 '+degree if degree else '', '工作年限 '+years if years else '') if val]
   if fields:job['meta']='官网基础信息　'+' · '.join(fields)
   rows.append(job)
  return rows,a['totalCount']
 if k in ('mt','mtc'):
  a=v['data'];deck='social' if k=='mt' else 'campus'
  return [row(x['jobUnionId'],x['name'],f"https://zhaopin.meituan.com/web/position/detail?highlightType={deck}&jobUnionId={x['jobUnionId']}",' / '.join(y['name'] for y in (x.get('cityList') or []) if y.get('name')),x['jobDuty'],(x['jobRequirement'] or '')+('\n具备以下条件优先\n'+x['precedence'] if x.get('precedence') else ''),'社招' if k=='mt' else '校招',x.get('refreshTime'),'更新',group=x.get('jobFamilyGroup')) for x in a['list']],a['page']['totalCount']
 if k in ('trip','tripc'):
  a=v['retValue'];deck='experienced' if k=='trip' else 'campus'
  return [row(x['fromId'],re.sub(r'\(MJ\d+\)\s*$','',x['jobTitle']),f"https://careers.ctrip.com/#/{deck}/job-detail/{x['fromId']}",x.get('cityName'),kind='社招' if k=='trip' else '校招',dt=x.get('publishDate'),who='发布',whole=x.get('requirements'),group=x.get('jobFamilyGroupName')) for x in a['recruitJobAdList']],a['total']
 if k in ('red','redc'):
  a=v['data'];g='social' if k=='red' else 'campus'
  return [row(x['positionId'],x['positionName'],f"https://job.xiaohongshu.com/{g}/position/{x['positionId']}",x.get('workplace'),x.get('duty'),x.get('qualification'),'社招' if k=='red' else '校招',x.get('publishTime'),'发布',group=x.get('jobType')) for x in a['list']],a['total']
 if k in ('ks','kst'):
  a=v['result'];deck='social' if k=='ks' else 'trainee'
  return [row(x['id'],x['name'],f"https://zhaopin.kuaishou.cn/#/official/{deck}/job-info/{x['id']}",' / '.join(x.get('workLocationsCode') or []),x.get('description'),x.get('positionDemand'),'社招' if k=='ks' else '实习',x.get('updateTime'),'更新',group=x.get('departmentName')) for x in a['list']],a['total']
 if k=='tx':
  a=v['Data'];return [row(x['PostId'],x['RecruitPostName'],x['PostURL'],x['LocationName'],x['Responsibility'],dt=x['LastUpdateTime'],who='更新',group=x.get('CategoryName')) for x in a['Posts']],a['Count']
 if k=='jd':
  return [row(x['requirementId'],x['positionNameOpen'],'https://zhaopin.jd.com/web/job-info-detail?requementId='+str(x['requirementId']),x.get('workCity'),x.get('workContent'),x.get('qualification'),dt=x.get('formatPublishTime') or x.get('publishTime'),who='发布',group=x.get('jobType')) for x in v],None
def args(k,t,p,n):
 b=dict(t.get('body') or {});q=dict(t.get('params') or {})
 if k.startswith('by'):
  b.update(keyword='',limit=n,offset=(p-1)*n);q.update(keyword='',limit=n,offset=(p-1)*n)
 elif k in ['ali','qc','ac','tc']:b.update(key='',pageSize=n,pageIndex=p)
 elif k in ['mt','mtc']:
  b={x:y for x,y in b.items() if 'query_id' not in x};b['page']={'pageNo':p,'pageSize':n}
 elif k in ['trip','tripc']:b['pager']={'index':str(p),'size':str(n)}
 elif k in ['red','redc']:b.update(pageNum=p,pageSize=n)
 elif k in ['ks','kst']:q.update(pageNum=p,pageSize=n)
 elif k=='tx':q.update(keyword='',pageIndex=p,pageSize=n)
 elif k=='jd':b=dict(pageIndex=p,pageSize=n,workCityJson='[]',jobTypeJson='[]',depTypeJson='[]',jobSearch='')
 return q,b
