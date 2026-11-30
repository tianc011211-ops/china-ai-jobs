"""Build a balanced detail-page queue from directories actually reached this run."""
import argparse
from collections import defaultdict
from pathlib import Path
from refresh import DATA,read,put,parse,names,job_key

def main(folder):
    seen=set();companies=set()
    for file in [*folder.glob('list-*.json'),*folder.glob('ui-*.json'),*folder.glob('special-entry-*.json')]:
        _,k,report,rows=parse(file)
        if rows:
            company=names[k];companies.add(company);seen.update(job_key(dict(j,company=company)) for j in rows)
    queue=defaultdict(list);listed=defaultdict(list)
    for j in read(DATA/'live.json.gz')['jobs']:
        if j['company'] not in companies:continue
        present=job_key(j) in seen
        if (present and j['state']=='closed') or (not present and j['state'] in ('open','pending','unverified','unlisted')):
            queue[j['company']].append(j)
        elif present:listed[j['company']].append(j)
    out=[]
    for company in sorted(companies):
        rows=queue[company]
        rows.sort(key=lambda j:(j.get('detailAttempt',''),j['state']!='closed',j['id']))
        listed[company].sort(key=lambda j:(j.get('detailAttempt',''),j['id']))
        out.extend({k:j[k] for k in ('id','officialId','title','company','url') if k in j} for j in rows[:25]+listed[company][:5])
    put(folder/'detail-candidates.json',out)
    print('待检查官网详情',len(out))

if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('directory',type=Path);main(c.parse_args().directory)
