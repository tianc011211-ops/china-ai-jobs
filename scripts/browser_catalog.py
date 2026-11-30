"""Build the public job list independently of the historical research edition."""
import gzip
import hashlib
import json
from datetime import date, timedelta
from html import escape


def browser_catalog(assets, live, research, page_size=12):
    profiles = research['profiles']
    history = {j['id']: j for j in research['jobs']}
    terms = {}
    for term in research['terms']:
        for job_id in term['hits']:
            terms.setdefault(job_id, []).append(term['label'])
    fields = ['id', 'title', 'company', 'city', 'topic', 'kinds', 'url', 'board']
    rows, extra, preview = [], {}, []
    cutoff = (date.fromisoformat(live['date']) - timedelta(days=live['freshDays'])).isoformat()
    for job in live['jobs']:
        old = history.get(job['id'], {})
        full = {**old, **job}
        details = {k: full[k] for k in ('facts', 'summaryD', 'summaryR', 'oneField') if full.get(k)}
        if old.get('edition') == 'read' and old.get('board') == job['board']:
            details['edition'] = 'read'
        if job['id'] in terms:
            details['terms'] = terms[job['id']]
        if details:
            extra[job['id']] = details
        other = {k: job[k] for k in ('meta', 'date', 'dateKind', 'firstAdded', 'reasonCode', 'evidence') if job.get(k)}
        for key, default in [('kind', ' / '.join(job['kinds'])), ('officialId', job['id']),
                             ('state', 'open'), ('observed', live['date']), ('rawDate', live['baseline'])]:
            if job.get(key, default) != default:
                other[key] = job[key]
        if job['state'] == 'closed' and job.get('checked'):
            other['checked'] = job['checked']
        if job['sourceState'] == 'missing':
            other['sourceState'] = 'missing'
        if old and old['board'] != job['board']:
            other['previous'] = {k: old[k] for k in ('id','board','officialId','sourceState') if k in old}
        rows.append([*(job[k] for k in fields), other])
        if len(preview) < page_size and job['state'] == 'open' and job['observed'] >= cutoff:
            preview.append(
                f'<a class="job-row" data-job="{escape(job["id"])}" href="{escape(job["url"])}" target="_blank" rel="noopener noreferrer">'
                f'<span class="job-main"><b>{escape(job["title"])}</b><small>{escape(job["city"] or "官网未列地点")}</small></span>'
                f'<span>{escape(job["company"])}</span><span>{escape(profiles[job["topic"]]["name"])}</span>'
                f'<span>{escape(" / ".join(job["kinds"]))}</span><span class="arrow" aria-hidden="true">↗</span></a>')
    data = {k: live[k] for k in ('date', 'freshDays', 'baseline')}
    data.update(fields=fields, jobs=rows, topics={k: v['name'] for k, v in profiles.items()},
                companies=list(research['companies']), guide=[g[:2] for g in research['guide']], pageSize=page_size)
    def write(name, obj):
        content = json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode()
        if name.endswith('.gz'):
            content = gzip.compress(content, mtime=0)
        (assets / name).write_bytes(content)
        return 'assets/' + name + '?v=' + hashlib.sha256(content).hexdigest()[:12]
    text_url = write('job-text.json.gz', extra)
    data['textURL'] = text_url
    return write('catalog.json', data), ''.join(preview)
