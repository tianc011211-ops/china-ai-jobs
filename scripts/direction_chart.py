"""Render the homepage from jobs that were on an official board on the catalog date."""
from collections import defaultdict
from datetime import date, timedelta
from html import escape


def direction_chart(profiles, live):
    cutoff = (date.fromisoformat(live['date']) - timedelta(days=live['freshDays'])).isoformat()
    groups = defaultdict(list)
    for job in live['jobs']:
        if job['state'] == 'open' and job['observed'] >= cutoff:
            groups[job['topic']].append(job)
    rows = []
    maximum = max(map(len, groups.values()), default=1)
    for topic, jobs in sorted(groups.items(), key=lambda pair: -len(pair[1])):
        profile = profiles[topic]
        ordered = sorted(jobs, key=lambda j: j['id'] not in profile['specific'])
        examples = {}
        for job in ordered:
            examples.setdefault(job['company'], job['title'])
            if len(examples) == 2:
                break
        titles = ''.join(f'<li>{escape(company)} · {escape(title)}</li>' for company, title in examples.items())
        rows.append(
            f'<details class="chart-item" name="chart-direction" data-topic="{escape(topic)}">'
            f'<summary class="bar-row"><span>{escape(profile["short"])}</span>'
            f'<span class="bar-track"><i class="bar-ink" style="width:{len(jobs)/maximum:.2%}"></i></span>'
            f'<span class="bar-num">{len(jobs)}</span></summary><div class="chart-preview">'
            f'<p>{escape(profile["focus"])}</p><ul>{titles}</ul>'
            f'<a href="#jobs?topic={escape(topic)}">在岗位库查看这个方向 →</a></div></details>')
    return (''.join(rows[:7]) + ('<details class="chart-more"><summary id="chart-toggle">'
            f'<span>查看全部 {len(rows)} 个方向 ↓</span><span>收起 ↑</span></summary>'
            + ''.join(rows[7:]) + '</details>' if len(rows) > 7 else ''))
