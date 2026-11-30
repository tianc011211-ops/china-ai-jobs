"""Read the public directories. A failed or truncated source can confirm presence only."""
import argparse
import datetime as dt
import json
import os
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from fields import args, clean, pull, row
from scope import decide

HERE = Path(__file__).resolve().parent
FEEDS = json.loads((HERE / 'feeds.json').read_text())
BROWSER = ['byte','bycamp','ali','ac','qc','tc','alicampus','ks','kst','trip','tripc',
           *('ag'+str(n) for n in (2,3,4,6,7,9,10,11,12,13,14,15,16,17,18)),
           'byte~评测','byte~vLLM','byte~端侧','bycamp~智能体']
MOKA = ['dm','km','kc','zm','zc']


def save(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    tmp.replace(path)


def campus(k, data):
    tx, jd = k == 'txc', k == 'jdc'
    values = data['data' if tx else 'body' if jd else 'result']
    jobs = []
    for x in values['positionList' if tx else 'items' if jd else 'list']:
        if tx:
            ident = str(x.get('postId') or x['id'])
            places = x.get('workCities') or []
            if isinstance(places,list):
                places = ' / '.join(str(y.get('name') or y.get('cityName') or '') if isinstance(y,dict) else str(y) for y in places)
            j = row(ident, x['positionTitle'] or x['position'], 'https://join.qq.com/post_detail.html?postid='+ident,places,kind='实习' if '实习' in str(x.get('projectName'))+str(x.get('recruitLabelName')) else '校招')
        elif jd:
            ident = str(x['publishId'])
            places = ' / '.join(dict.fromkeys(y['workCity'] for y in x.get('requirementVoList',[]) if y.get('workCity')))
            j = row(ident,x['positionName'],'https://campus.jd.com/#/details?id='+ident,places,x['workContent'],x['qualification'],'实习' if '实习' in str(x.get('positionTypeName')) or x.get('planId')==45 else '校招',x.get('publishTime'),'发布')
        else:
            ident = str(x['id'])
            places = ' / '.join(y.get('name','') for y in x.get('workLocationDicts',[]) or [])
            j = row(ident,x['name'],'https://campus.kuaishou.cn/#/campus/job-info/'+ident,places,x['description'],x['positionDemand'],'实习' if k=='ksci' else '校招',x.get('updateTime'),'更新')
        jobs.append(j)
    return jobs,int(values['count' if tx else 'totalNumber' if jd else 'total'])


def directory(key, dest, day):
    cfg=FEEDS[key]; k=cfg['group']; jobs={}
    report=dict(board=key,url=cfg['url'],checked=day,pages=0,complete=False,total=None)
    size=20 if k in ('txc','jdc','ksc','ksci') else 40
    try:
        with requests.Session() as session:
            session.headers.update(Referer=cfg['url'],Accept='application/json')
            for page in range(1,1801):
                params,body=args(k,cfg,page,size)
                if k in ('txc','jdc','ksc','ksci'):
                    body.update(pageSize=size)
                    body['pageIndex' if k in ('txc','jdc') else 'pageNum']=page-int(k=='jdc')
                response=session.request(cfg['method'],cfg['endpoint'],params=params or None,
                    json=body if cfg['method']=='POST' and k!='jd' else None,data=body if k=='jd' else None,timeout=(9,25))
                response.raise_for_status(); data=response.json()
                if k in ('txc','jdc','ksc','ksci'):
                    batch,total=campus(k,data)
                else:
                    batch,total=pull(k,{'path':cfg['endpoint']},data)
                if k=='mtc':
                    for j,x in zip(batch,data['data']['list']):
                        if str(x.get('jobType')) in ('2','4') or key=='entry-mt1':
                            j['kind']='实习'
                if key in ('entry-red-madang_trainee-other_project','entry-red-top_intern_program'):
                    for j in batch:j['kind']='实习'
                if page==1 and batch and total and len(batch)<min(size,int(total)):size=len(batch)
                before=len(jobs);jobs.update((j['id'],j) for j in batch)
                if page==1:report['total']=total
                report.update(pages=page,latestTotal=total)
                if not batch or total is not None and page*size>=int(total) or total is None and len(batch)<size:
                    report['complete']=total is None or len(jobs)==int(total)
                    break
                if before==len(jobs):break
                time.sleep(.35)
    except (requests.RequestException,ValueError,KeyError,TypeError) as e:
        report['error']=type(e).__name__
    save(dest/('list-'+key+'.json'),dict(report=report,jobs=list(jobs.values())))
    print(key,len(jobs),report['complete'],flush=True)


def tencent_details(dest, known):
    local=threading.local()
    def one(item):
        k,j=item
        if not hasattr(local,'session'):local.session=requests.Session()
        ident=j['id'];s=local.session
        try:
            if k=='tx':
                url='https://careers.tencent.com/tencentcareer/api/post/ByPostId'
                res=s.get(url,params=dict(postId=ident,language='zh-cn'),headers={'Referer':'https://careers.tencent.com/'},timeout=(7,15))
                res.raise_for_status(); d=res.json()['Data']
                if str(d.get('PostId'))!=ident:return
                return ident,dict(d=clean(d.get('Responsibility')),r=clean(d.get('Requirement')))
            res=s.get('https://join.qq.com/api/v1/jobDetails/getJobDetailsByPostId',params={'postId':ident},headers={'Referer':'https://join.qq.com/post.html'},timeout=(7,15))
            res.raise_for_status();d=res.json()['data']
            if str(d.get('postId'))!=ident:return
            intern='实习' in str(d.get('projectName'))+str(d.get('recruitLabelName'))
            bonus=d.get('internBonus' if intern else 'graduateBonus')
            return ident,dict(d=clean(d.get('desc') or d.get('topicDetail')),r=clean(d.get('request') or d.get('topicRequirement'))+('\n招聘补充说明\n'+clean(bonus) if isinstance(bonus,str) and bonus else ''),kind=('实习' if intern else '校招')+('·青云课题' if d.get('topicDetail') else ''))
        except (requests.RequestException,TypeError,AttributeError,KeyError,ValueError):
            return
        finally:time.sleep(.24)
    queue=[]
    for key in ('tx','txc'):
        f=dest/('list-'+key+'.json')
        if f.exists():
            for j in json.loads(f.read_text())['jobs']:
                if j['id'] not in known and (key=='txc' or decide(j,key)):queue.append((key,j))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=dict(x for x in pool.map(one,queue) if x)
    save(dest/'tencent-detail.json',results)


def main():
    cli=argparse.ArgumentParser();cli.add_argument('output',type=Path)
    cli.add_argument('--date',default=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date().isoformat())
    cli.add_argument('--sources',nargs='+',help='仅检查指定入口');options=cli.parse_args()
    dest=options.output.resolve();dest.mkdir(parents=True,exist_ok=True)
    keys=options.sources or list(FEEDS)+BROWSER+MOKA
    if set(keys)-set(FEEDS)-set(BROWSER)-set(MOKA):cli.error('未知入口')
    env=dict(os.environ,SCAN_DIR=str(dest),SCAN_DATE=options.date)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda name:directory(name,dest,options.date),[k for k in keys if k in FEEDS]))
    for script,group in [('moka.cjs',MOKA),('browser.cjs',BROWSER)]:
        batch=[k for k in keys if k in group]
        for i in range(0,len(batch),3):
            subprocess.run(['node',str(HERE/script),*batch[i:i+3]],env=env,check=True)
    if set(keys)&{'tx','txc'}:
        tencent_details(dest,set())


if __name__=='__main__':
    main()
