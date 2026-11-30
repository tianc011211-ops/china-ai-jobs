"""Reconcile public career directories into the live catalog, keeping the research edition immutable."""
import argparse
import csv
import datetime as dt
import gzip
import html
import json
import re
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from sources.fields import pull
from sources.facts import cities,fact_fields
from sources.scope import classify,decide,empty_field,names,special,split_fields

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'docs/data'
CONFIG=json.loads((ROOT/'scripts/sources/feeds.json').read_text())
BASE_FIELDS=('id','officialId','company','title','city','kind','url','meta','topic','board','sourceState','date','dateKind')
STATE={'open':'官网在列','pending':'待复核','unlisted':'连续未再列出','closed':'官网已关闭','unverified':'待复核'}
EMAIL=re.compile(r'[\w.+%-]+@[a-z\d.-]+\.[a-z]{2,}',re.I|re.ASCII)
PHONE=re.compile(r'(?<![\w/])(?:\+?86[ -]?)?1[3-9]\d{9}(?![\w/])',re.ASCII)
HANDLE=re.compile(r'((?:微信号|个人微信|加微信|WeChat\s*ID)\s*[:：]\s*)[a-z\d_-]{5,}',re.I)
HOSTS={'字节跳动':('bytedance.com',),'阿里巴巴':('alibaba.com','taotian.com','aliyun.com','quark.cn','fliggy.com','cainiao.com','amap.com','uc.cn','alibabagroup.com','dingtalk.com','lingyang.com','aliyun-inc.com','ele.me','1688.com','aliexpress.com','daraz.com','lazada.com','aliyun-inc.com','damai.cn','youku.com','hujing.com','alibabacloud.com','alimama.com'), '腾讯':('tencent.com','qq.com'),'美团':('meituan.com',),'京东':('jd.com',),'小红书':('xiaohongshu.com',),'快手':('kuaishou.cn',),'携程':('ctrip.com',),'DeepSeek':('mokahr.com',),'Kimi（月之暗面）':('mokahr.com',),'智谱（GLM）':('mokahr.com',)}
HOSTS['阿里巴巴']+=tuple(urlsplit(url).hostname for _,url in json.loads((ROOT/'scripts/sources/alibaba.json').read_text()) if url.startswith('http'))
FRESH_DAYS=10


def clean(text):
    text=re.sub(r'<\s*br\b[^>]*>|</(?:p|div|li|ol|ul)>','\n',text,flags=re.I)
    text=html.unescape(re.sub(r'</?(?:p|div|br|li|ol|ul|span|b|strong|a|font|em)\b[^>]*>','',text,flags=re.I)).strip()
    return '' if empty_field.fullmatch(text) else HANDLE.sub(r'\1〔联系方式略〕',PHONE.sub('〔联系电话略〕',EMAIL.sub('〔邮箱略〕',text)))


def read(p):
    return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())


def put(p,data):
    encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    content=gzip.compress(encoded,mtime=0) if p.suffix=='.gz' else encoded
    tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_bytes(content);tmp.replace(p)


def kinds(label,title=''):
    if re.search('全职.{0,3}实习|实习.{0,3}全职',label+' '+title):return ['社招','实习']
    if '实习' in label or '实习' in title:return ['实习']
    return ['校招'] if re.search('校招|校园|应届|毕业生',label) else ['社招']


def transition(job, day, present=False, closure='', full_absence=False, detail_open=False, reason_code=''):
    if closure:
        if job['state']!='closed':job['closedOn']=day
        job.update(state='closed',checked=day,evidence=closure)
        if reason_code=='not_found':job['reasonCode']=reason_code
        else:job.pop('reasonCode',None)
        return
    if present:
        if job['state']=='closed' and not detail_open:return
        if job['state'] in ('closed','unlisted'):job['reopenedOn']=day
        job.update(state='open',observed=day,checked=day)
        for k in ('misses','evidence','reasonCode'):job.pop(k,None)
    elif full_absence and job['state']!='closed':
        dates=sorted(set(job.get('misses',[]))|{day})[-2:]
        job.update(state='unlisted' if len(dates)==2 else 'pending',misses=dates,checked=day)


def trustworthy(report, count, previous):
    total=report.get('total')
    return bool(report.get('complete') and count and total is not None and int(total)==count
                and report.get('latestTotal',total)==total
                and (not previous or count >= .7*previous))


def job_key(j):
    number=str(j.get('officialId') or j['id'])
    if j['company']=='快手' and urlsplit(j['url']).hostname=='campus.kuaishou.cn':return '快手/campus/'+number
    return j['company']+'/'+number


def own_feeds(j,feeds):
    if j['company']!='快手':return feeds
    campus=urlsplit(j['url']).hostname=='campus.kuaishou.cn'
    return [f for f in feeds if (re.split('[~@]',f)[0] in ('ksc','ksci'))==campus]


def state_label(j,day):
    if j['state']=='closed' and j.get('reasonCode')=='not_found':return '官网 404 已作废'
    age=(dt.date.fromisoformat(day)-dt.date.fromisoformat(j['observed'])).days
    return STATE['pending'] if j['state']=='open' and age>FRESH_DAYS else STATE[j['state']]


def parse(path):
    data=read(path);report=data['report'];items=data['jobs']
    file=path.stem.removeprefix('special-')
    key=re.sub('^(?:ui-|list-)','',file)
    k=CONFIG.get(key,{}).get('group',key.split('~')[0].split('@')[0])
    if file.startswith('ui-'):
        n=len(items)
        if k.startswith('by'):payload={'data':{'job_post_list':items,'count':n}}
        elif k.startswith('ag') or k in ('ali','ac','qc','tc','alicampus'):payload={'content':{'datas':items,'totalCount':n}}
        elif k.startswith('trip'):payload={'retValue':{'recruitJobAdList':items,'total':n}}
        else:payload={'result':{'list':items,'total':n}}
        items,_=pull(k,{'path':report['url']},payload)
    return key,k,report,items


def prepare(j,k,feed,detail):
    j=dict(j)
    if k in ('tx','txc'):j.update(detail.get(str(j['id']),{}))
    if k=='tx':j['url']='https://careers.tencent.com/jobdesc.html?postId='+j['id']
    if k=='alicampus':j.update(kind='校招',url='https://campus-talent.alibaba.com/campus/position/'+j['id'])
    if k=='mtc' and (feed=='entry-mt1' or j.get('kindEvidence','').strip() in ('2','4')):j['kind']='实习'
    if k in special and re.search(r'(?:实习\s*[/／、或&]\s*全职|全职\s*[/／、或&]\s*实习)',j['whole'][:850]):j['kind']='全职或实习'
    if feed in ('entry-red-madang_trainee-other_project','entry-red-top_intern_program'):j['kind']='实习'
    if '实习' in j['title'] and len(kinds(j['kind'],j['title']))==1:j['kind']='实习'
    j['company']=names[k];j['id']=str(j['id']);j['title']=clean(j['title']);j['city']=' / '.join(cities.get(x,x) for x in (j.get('city') or '').split(' / '))
    parsed=urlsplit(j['url'])
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',j['id']) or parsed.scheme!='https' or not any(parsed.hostname==h or (parsed.hostname or '').endswith('.'+h) for h in HOSTS[j['company']]):raise ValueError('官网链接或编号异常 '+k+' '+j['id'])
    raw={key:s for key in ('whole','d','r') if (s:=clean(j.get(key) or ''))}
    if raw.get('whole'):raw={'whole':raw['whole']}
    j.update({key:raw.get(key,'') for key in ('whole','d','r')})
    j['d'],j['r']=split_fields(j)
    return j,raw


def fingerprint(raw):
    return re.sub(r'\s+','',''.join(raw.get(k,'') for k in ('whole','d','r')))


def run(folder,day):
    dt.date.fromisoformat(day)
    research=read(DATA/'research.json.gz'); baseline=research['research']['date']
    baseline_jobs={job_key(j):j for j in research['jobs']}
    output=DATA/'live.json.gz'; old=read(output) if output.exists() else {}
    if day<old.get('date',baseline):raise ValueError('采集时间早于已发布版本')
    membership=read(folder/'baseline-membership.json') if (folder/'baseline-membership.json').exists() else {}
    def original_feeds(j):
        number=str(j.get('officialId') or j['id'])
        return own_feeds(j,membership.get(j['company']+'/'+number,[]))
    historical_ids={j['id'] for j in baseline_jobs.values()}
    jobs={}
    for j in old.get('jobs',[]):
        feeds=own_feeds(j,j['feeds'])
        # Older catalogs merged unrelated Kuaishou campus and social postings with the same number.
        if feeds!=j['feeds'] and j['id'] in historical_ids:continue
        j['feeds']=feeds;jobs[job_key(j)]=j
    for key,j in baseline_jobs.items():
        if key not in jobs:
            jobs[key]={**{f:j[f] for f in BASE_FIELDS if f in j},'kinds':kinds(j['kind'],j['title']),'observed':baseline,'rawDate':baseline,'state':'unverified','feeds':original_feeds(j) or ([j['board']] if j['board'] in names else [])}
    historical=read(folder/'old-extra.json') if (folder/'old-extra.json').exists() else []
    raw_groups={};ids={j['id'] for j in jobs.values()};witnesses=defaultdict(set)
    reports={};accepted_kinds=defaultdict(set);full=set();last=old.get('sources',{})
    details=read(folder/'tencent-detail.json') if (folder/'tencent-detail.json').exists() else {}
    @lru_cache(maxsize=65)
    def originals(board):
        p=DATA/'originals'/(board+'.json.gz')
        return read(p) if p.exists() else {}
    def ingest(v,k,feed,archive=False):
        j,raw=prepare(v,k,feed,details if not archive else {})
        key=job_key(j);current=jobs.get(key)
        if not archive:witnesses[key].add(feed)
        readable=bool(j['d'] and j['r'] or len(j.get('whole',''))>=80)
        if not current:
            if not readable or not (archive or decide(j,k)):return
            ident=j['id'] if j['id'] not in ids else k+'-'+j['id'];ids.add(ident)
            reason='旧目录可见' if original_feeds(j) or archive else ('基线前官网已发布' if j.get('dateKind')=='发布' and j.get('date') and j['date']<=baseline else '本轮首次发现')
            current={f:j[f] for f in ('company','title','city','kind','url','date','dateKind') if f in j}
            current.update(id=ident,officialId=j['id'],kinds=kinds(j['kind'],j['title']),topic=classify(j),observed=baseline if archive else day,firstAdded=day,reason=reason,state='unverified',feeds=[],sourceState='missing',board='live-'+k,rawDate=baseline if archive else day)
            jobs[key]=current
        if feed not in current['feeds']:current['feeds'].append(feed)
        if not archive:
            accepted_kinds[key].update(kinds(j['kind'],j['title']))
            current.update(title=j['title'],url=j['url'])
            if j['city']:current['city']=j['city']
            if j.get('date'):current.update(date=j['date'],dateKind=j['dateKind'])
        if not readable:return
        board=current['board']
        prior=raw_groups.get(board,originals(board)).get(j['id'],{})
        if fingerprint(raw)!=fingerprint(prior):
            board='live-'+k
            if board not in raw_groups:raw_groups[board]=dict(originals(board))
            raw_groups[board][j['id']]=raw
            if prior and not archive and not current.get('firstAdded')==day:current['revisedOn']=day
            current.update(board=board,rawDate=baseline if archive else day,sourceState='merged' if 'whole' in raw else 'both',facts=fact_fields(j))
        if j.get('meta'):current['meta']=clean(j['meta'])
    for j in historical:
        if '服务器硬件系统工程师' not in j['title']:ingest(j,j['board'],j['board'],True)
    for f in sorted([*folder.glob('ui-*.json'),*folder.glob('list-*.json'),*folder.glob('special-entry-*.json')]):
        key,k,r,rows=parse(f)
        if r.get('checked')!=day:raise ValueError('入口采集日期不一致 '+key)
        unique={str(j['id']) for j in rows}
        old_count=last.get(key,{}).get('reference',0)
        ok=trustworthy(r,len(unique),old_count) and '~' not in key and '@' not in key
        if ok:full.add(key)
        reports[key]=dict(company=names[k],url=r['url'],seen=len(unique),pages=r.get('pages',0),total=r.get('total'),full=ok,reference=len(unique) if ok else old_count)
        if 'latestTotal' in r and r['latestTotal']!=r.get('total'):
            reports[key]['endTotal']=r['latestTotal']
        for j in rows:ingest(j,k,key)
    if not reports or not any(r['seen'] for r in reports.values()):raise ValueError('没有成功取得官网目录，保留上一版')
    direct={job_key(j):j for j in (read(folder/'status.json') if (folder/'status.json').exists() else []) if j.get('status') in ('open','closed') and j.get('evidence')}
    attempted={job_key(j) for j in read(folder/'detail-candidates.json')} if (folder/'detail-candidates.json').is_file() else set()
    for key,j in jobs.items():
        if key in attempted:j['detailAttempt']=day
        relevant={s for s in j['feeds'] if '~' not in s and '@' not in s}
        proof=direct.get(key,{})
        if proof.get('url')!=j['url']:proof={}
        transition(j,day,present=key in witnesses or proof.get('status')=='open',detail_open=proof.get('status')=='open',closure=proof.get('evidence','') if proof.get('status')=='closed' else '',full_absence=bool(relevant and relevant<=full),reason_code=proof.get('reasonCode',''))
        if accepted_kinds[key]:
            j['kinds']=[v for v in ('社招','校招','实习') if v in accepted_kinds[key]]
            if len(j['kinds'])==1 and j['kinds'][0]=='实习' and '实习' not in j['kind']:j['kind']='实习'
        j['feeds'].sort()
    for b,records in raw_groups.items():put(DATA/'originals'/(b+'.json.gz'),records)
    catalog=sorted(jobs.values(),key=lambda j:(not bool(j.get('firstAdded')),j['company'],j['title'],j['id']))
    assert len({j['id'] for j in catalog})==len(catalog)
    changes=Counter(j.get('reason') for j in catalog if j.get('firstAdded')==day)
    stats=dict(date=day,catalog=len(catalog),states=dict(Counter(state_label(j,day) for j in catalog)),added=dict(changes),
               companies={co:dict(listed=len([k for k in witnesses if k.startswith(co+'/')]),added=sum(j.get('firstAdded')==day and j['company']==co for j in catalog)) for co in research['companies']},sources=reports)
    stats['changes']={action:sum(j.get(field)==day for j in catalog) for action,field in [('补录','firstAdded'),('官网关闭','closedOn'),('恢复在招','reopenedOn'),('正文有改动','revisedOn')]}
    live=dict(date=day,baseline=baseline,freshDays=FRESH_DAYS,jobs=catalog,sources={**last,**reports})
    put(output,live);put(DATA/'coverage.json',stats)
    runs=ROOT/'updates/runs';runs.mkdir(exist_ok=True);put(runs/(day+'.json'),stats)
    cols=['公司','岗位名称','职业方向','工作地点','招聘类型','官网类别原文','岗位状态','最近官网可见','最近核对','官网编号','官网链接','状态依据','本站编号']
    with (DATA/'catalog.csv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out);writer.writerow(cols)
        for j in catalog:
            fields=[j['company'],j['title'],research['profiles'][j['topic']]['name'],j['city'],' / '.join(j['kinds']),j['kind'],state_label(j,day),j['observed'],j.get('checked',''),j.get('officialId') or j['id'],j['url'],j.get('evidence',''),j['id']]
            writer.writerow([("'"+x if x.lstrip().startswith(('=','+','-','@')) or x.startswith(('\t','\r','\n')) else x) for x in fields])
    print(stats['catalog'],stats['states'],stats['added'],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('folder',type=Path);parser.add_argument('--date',required=True)
    opts=parser.parse_args();run(opts.folder,opts.date)
