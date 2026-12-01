"""Build the offline public skill from the same live catalog the website reads."""
import gzip
import json
import re
import runpy
import tempfile
import zipfile
from pathlib import Path
from direction_chart import direction_chart
from browser_catalog import browser_catalog

ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'docs'
SKILL=ROOT/'skills/ai-job-fit'

def main():
    index=runpy.run_path(str(SKILL/'scripts/find_jobs.py'))['index_data']()
    dest=SITE/'downloads/ai-job-fit.zip';dest.parent.mkdir(exist_ok=True)
    entries={str(p.relative_to(SKILL)):p for p in (SKILL/'SKILL.md',SKILL/'agents/openai.yaml',*sorted((SKILL/'scripts').glob('*.py')))}
    for board in {j['board'] for j in index['jobs']}:
        name='originals/'+board+'.json.gz';entries['assets/'+name]=SITE/'data'/name
    for f in sorted((SITE/'data/rechecks').rglob('*.txt')):entries['assets/'+str(f.relative_to(SITE/'data'))]=f
    entries['assets/jobs.json.gz']=gzip.compress(json.dumps(index,ensure_ascii=False,separators=(',',':')).encode(),mtime=0)
    with tempfile.TemporaryDirectory(dir=dest.parent) as scratch:
        tmp=Path(scratch)/'skill.zip'
        with zipfile.ZipFile(tmp,'w') as z:
            for name,source in sorted(entries.items()):
                info=zipfile.ZipInfo('ai-job-fit/'+name);info.external_attr=0o100644<<16
                info.compress_type=zipfile.ZIP_STORED if name.endswith('.gz') else zipfile.ZIP_DEFLATED
                z.writestr(info,source if isinstance(source,bytes) else source.read_bytes())
        with zipfile.ZipFile(tmp) as z:assert z.testzip() is None
        tmp.replace(dest)
    # Also keep the first, JavaScript-free render up to date after a scheduled refresh.
    page=SITE/'index.html';s=page.read_text();s=re.sub(r'(id="hero-n">)[\d,，]*',lambda m:m[1]+format(len(index['jobs']),','),s,count=1)
    s=re.sub(r'(<time id="catalog-date" datetime=")[^"]+">[^<]+',lambda m:m[1]+index['updated']+'">'+index['updated'].replace('-','.'),s,count=1)
    live=json.loads(gzip.decompress((SITE/'data/live.json.gz').read_bytes()))
    research=json.loads(gzip.decompress((SITE/'data/research.json.gz').read_bytes()))
    profiles=research['profiles']
    catalog_url,preview=browser_catalog(SITE/'assets',live,research)
    s,n=re.subn(r'(?<=id="catalog-index" href=")[^"]+',catalog_url,s,count=1)
    if n!=1:raise ValueError('首页缺少岗位筛选索引')
    s,n=re.subn(r'<!--jobs-start-->.*?<!--jobs-end-->',lambda _: '<!--jobs-start-->'+preview+'<!--jobs-end-->',s,count=1,flags=re.S)
    if n!=1:raise ValueError('首页缺少首批岗位')
    s=re.sub(r'(<time id="chart-date">)[^<]+',lambda m:m[1]+live['date'][5:].replace('-','.'),s,count=1)
    s,n=re.subn(r'<!--chart-start-->.*?<!--chart-end-->',lambda _: '<!--chart-start-->'+direction_chart(profiles,live)+'<!--chart-end-->',s,count=1,flags=re.S)
    if n!=1:raise ValueError('首页缺少岗位方向分布')
    page.write_text(s)
    print(index['updated'],len(index['jobs']),'岗位',dest.stat().st_size,'bytes')

if __name__=='__main__':main()
