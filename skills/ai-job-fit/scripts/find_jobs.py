"""Offline shortlist and original advert lookup. Python 3.9+."""
import argparse
import datetime as dt
import gzip
import json
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
DATA = SKILL / 'assets' if (SKILL / 'assets/jobs.json.gz').is_file() else SKILL.parents[1] / 'docs/data'


def read(path):
    with gzip.open(path, 'rt', encoding='utf-8') as stream:
        return json.load(stream)


def norm(text):
    return unicodedata.normalize('NFKC', text).casefold()


def phrase(value):
    if not value.strip():
        raise argparse.ArgumentTypeError('查询用词或城市不能为空')
    return value.strip()


def index_data():
    if (DATA / 'jobs.json.gz').exists():
        return read(DATA / 'jobs.json.gz')
    research = read(DATA / 'research.json.gz')
    live = read(DATA / 'live.json.gz')
    return {'baseline': research['research']['date'], 'updated': live['date'],'fresh_days':live['freshDays'],
            'directions': {k: v['name'] for k, v in research['profiles'].items()},
            'jobs': [{k: j[k] for k in ('id','officialId','company','title','city','kind','kinds','topic','board','url','meta','observed','checked','sourceState','state','reasonCode','evidence','rawDate') if k in j}
                     for j in live['jobs']]}


@lru_cache(maxsize=None)
def originals(board):
    return read(DATA / 'originals' / (board + '.json.gz'))


def original(job):
    return originals(job['board']).get(job.get('officialId') or job['id'], {})


def recheck(job):
    if job['id'] == 'c5b9f825-a09f-4e18-a149-e9fca44ffcfd' and job.get('rawDate','') <= '2026-11-30':
        path = DATA / 'rechecks/2026-11-30/deepseek-analyst.txt'
        if path.is_file():
            return {'date': '2026-11-30', 'whole': path.read_text(encoding='utf-8')}


def matcher(term):
    aliases = next((group for group in [('rag','检索增强','retrieval augmented generation'),('agent','智能体'),('评测','评估','evaluation'),('量化','quantization'),('推理服务','model serving','inference serving')] if norm(term) in group), (norm(term),))
    variants = []
    for value in aliases:
        item = re.escape(value)
        if re.match('[a-z]', value):
            item = '(?<![a-z])' + item
        if re.search('[a-z]$', value):
            item += '(?![a-z])'
        variants.append(item)
    return re.compile('|'.join(variants))


def task_matches(patterns, title, raw):
    if not patterns:
        return []
    fields = [('职位名', title), ('职责', norm(raw.get('d', ''))),
              ('任职要求', norm(raw.get('r', ''))), ('合并正文', norm(raw.get('whole', '')))]
    hits = []
    for pattern in patterns:
        for field, text in fields:
            match = pattern.search(text)
            if match:
                hits.append({'term': match.group(), 'field': field})
                break
    return hits


def available(j,data):
    day=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
    return j.get('state')=='open' and (day-dt.date.fromisoformat(j['observed'])).days<=data['fresh_days']


def describe(j, data):
    status = '近期官网在列' if available(j,data) else {'closed':'官网已关闭','unlisted':'连续未再列出'}.get(j.get('state'),'待复核')
    if j.get('state')=='closed' and j.get('reasonCode')=='not_found':status='官网 404 已作废'
    return dict(id=j['id'], official_id=j.get('officialId') or j['id'], company=j['company'], title=j['title'], city=j['city'],
                direction=data['directions'][j['topic']], kind=j['kind'], filters=j['kinds'],
                observed=j.get('observed', data['baseline']), checked=j.get('checked',''), status=status,
                status_evidence=j.get('evidence',''), original_date=j.get('rawDate',data['baseline']),url=j['url'])


def main():
    parser = argparse.ArgumentParser(description='查中国 AI 岗位的招聘原文，关键词用于初筛。')
    parser.add_argument('--id', help='查看一份职位的原文，用检索结果返回的 id')
    parser.add_argument('--terms', nargs='+', default=[], type=phrase, help='职责或经验关键词，可用空格分隔')
    parser.add_argument('--task', action='append', nargs='+', default=[], type=phrase, metavar='用词',
                        help='一项具体工作在招聘中的几种说法，不同工作可重复传 --task')
    parser.add_argument('--direction', help='方向代码或中文名称')
    parser.add_argument('--company', help='公司名，可填简称，如 Kimi')
    parser.add_argument('--city', action='append', default=[], type=phrase, help='按官网工作地点筛选，可重复指定多个可接受的城市')
    parser.add_argument('--kind', choices=['社招','校招','实习'])
    parser.add_argument('--limit', type=int, default=8)
    args = parser.parse_args()
    if not 1 <= args.limit <= 50:
        parser.error('--limit 应在 1 到 50 之间')
    data = index_data()
    direction = next((k for k,v in data['directions'].items() if args.direction in (k,v)), None)
    if args.direction and not direction:
        parser.error('有效方向：' + '、'.join(k+' '+v for k,v in data['directions'].items()))
    if args.id:
        job = next((j for j in data['jobs'] if j['id'] == args.id), None)
        if not job:
            parser.error('当前岗位库没有这个编号')
        result = dict(describe(job, data), metadata=job.get('meta',''), original=original(job))
        revised = recheck(job)
        if revised:
            result['recheck'] = revised
    else:
        if not any([args.terms,args.task,direction,args.company,args.city,args.kind]):
            parser.error('请至少给一个方向、关键词或筛选条件')
        terms = {t: matcher(t) for t in dict.fromkeys(args.terms)}
        alternatives = ['|'.join(sorted({matcher(word).pattern for word in group})) for group in args.task]
        tasks = [re.compile(pattern) for pattern in dict.fromkeys(alternatives)]
        cities = [norm(city) for city in args.city]
        groups = defaultdict(list)
        for j in data['jobs']:
            if not available(j,data):
                continue
            if direction and direction != j['topic'] or args.kind and args.kind not in j['kinds']:
                continue
            if cities and not any(city in norm(j['city']) for city in cities):
                continue
            if args.company and norm(args.company) not in norm(j['company']):
                continue
            raw = original(j)
            revised = recheck(j)
            if revised:
                raw = {'whole': revised['whole']}
            if not any(raw.values()):
                continue
            title = norm(j['title'])
            work = task_matches(tasks, title, raw)
            if tasks and not work:
                continue
            text = norm(' '.join(raw.values()))
            hits = [t for t,rx in terms.items() if rx.search(text) or rx.search(title)]
            if not tasks and terms and not hits:
                continue
            score = (len(work), sum(h['field'] in ('职位名','职责') for h in work),
                     len(hits), sum(bool(terms[t].search(title)) for t in hits))
            groups[score].append((j,hits,work))
        out, seen = [], set()
        for score in sorted(groups, reverse=True):
            employers = defaultdict(list)
            for j,hits,work in groups[score]:
                employers[j['company']].append((j,hits,work))
            # Alternate employers among ties so identical titles at a large company cannot fill every slot.
            for i in range(max(map(len, employers.values()))):
                for rows in employers.values():
                    if i >= len(rows):
                        continue
                    j,hits,work = rows[i]
                    key = (j['company'],j['title'],j['city'],j['kind'],tuple(original(j).values()))
                    if key in seen:
                        continue
                    seen.add(key)
                    candidate = dict(describe(j,data), matched_terms=hits)
                    if tasks:
                        candidate['matched_tasks'] = work
                    out.append(candidate)
                    if len(out) == args.limit:
                        break
                if len(out) == args.limit:
                    break
            if len(out) == args.limit:
                break
        result = {'baseline':data['baseline'],'catalog_updated':data['updated'],'validity_days':data['fresh_days'],'candidates':out}
        if not out:result['note']='这些条件下没有近期已核实的候选。若数据包已过期，请重新下载最新版本。'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
