"""Cross-check the delivered site index, public CSV, original archives and offline skill."""
import csv
import gzip
import json
import zipfile
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from refresh import DATA,ROOT,read,state_label,job_key

def main():
    live=read(DATA/'live.json.gz');day=live['date'];jobs=live['jobs']
    stats=read(DATA/'coverage.json')
    assert len(jobs)==len({job_key(j) for j in jobs})==len({j['id'] for j in jobs})==stats['catalog']
    assert stats['date']==day and all(j['observed']<=day for j in jobs)
    page=(ROOT/'docs/index.html').read_text()
    chart=page.split('<!--chart-start-->',1)[1].split('<!--chart-end-->',1)[0]
    bars={topic:int(count) for topic,count in re.findall(r'<details class="chart-item"[^>]*data-topic="([a-z]+)".*?<span class="bar-num">(\d+)</span>',chart,re.S)}
    assert bars==Counter(j['topic'] for j in jobs if state_label(j,day)=='官网在列')
    catalog=json.loads((ROOT/'docs/assets/catalog.json').read_text())
    assert catalog['date']==day
    preview=page.split('<!--jobs-start-->',1)[1].split('<!--jobs-end-->',1)[0]
    assert re.findall(r'data-job="([^"]+)"',preview)==[j['id'] for j in jobs if state_label(j,day)=='官网在列'][:catalog['pageSize']]
    for job,entry in zip(jobs,catalog['jobs'],strict=True):
        assert entry[:-1]==[job[k] for k in catalog['fields']]
        assert entry[-1].get('state','open')==job['state']
    @lru_cache(maxsize=None)
    def originals(board):return read(DATA/'originals'/(board+'.json.gz'))
    with (DATA/'catalog.csv').open(encoding='utf-8-sig',newline='') as f,zipfile.ZipFile(ROOT/'docs/downloads/ai-job-fit.zip') as z:
        source=ROOT/'skills/ai-job-fit'
        for item in [source/'SKILL.md',source/'agents/openai.yaml',*sorted((source/'scripts').glob('*.py'))]:
            assert z.read('ai-job-fit/'+item.relative_to(source).as_posix())==item.read_bytes()
        skill=json.loads(gzip.decompress(z.read('ai-job-fit/assets/jobs.json.gz')))
        assert skill['updated']==day and len(skill['jobs'])==len(jobs)
        for j,row,pack in zip(jobs,csv.DictReader(f),skill['jobs'],strict=True):
            assert row['官网链接']==j['url']==pack['url']
            assert row['本站编号']==pack['id']==j['id'] and pack['state']==j['state'] and pack['board']==j['board']
            assert pack.get('reasonCode')==j.get('reasonCode') and pack.get('evidence','')==row['状态依据']==j.get('evidence','')
            assert pack.get('checked','')==row['最近核对']==j.get('checked','')
            assert row['岗位状态']==state_label(j,day) and j['kinds']==pack['kinds'] and set(j['kinds'])<=set(('社招','校招','实习'))
            if j['sourceState']!='missing':assert originals(j['board']).get(j.get('officialId') or j['id'])
        for board in {j['board'] for j in jobs}:
            file=Path('originals')/(board+'.json.gz')
            assert z.read('ai-job-fit/assets/'+file.as_posix())==(DATA/file).read_bytes()
    print(day,len(jobs),'官网编号、原文、状态、CSV、Skill 一致')

if __name__=='__main__':main()
