"""Print the Thursday navigation shortlist and source-level exceptions from published reports."""
import argparse
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from sources.directories import DIRECTORIES, FEEDS
from sources.scope import names as employer_names

RUNS = Path(__file__).resolve().parents[1] / 'updates' / 'runs'
FIRST_THURSDAY = date(2026, 12, 3)


def rotation(companies, day):
    names = sorted(companies)
    if not names:
        raise ValueError('核查报告没有公司名单')
    weeks = (day - FIRST_THURSDAY).days // 7
    first = 2 * (weeks % ((len(names) + 1) // 2))
    return names[first:first + 2]


def exceptions(current, directories):
    for key in sorted(directories):
        if key not in current:
            group = FEEDS[key]['group'] if key in FEEDS else key.split('~')[0]
            yield employer_names.get(group, group), key, '例行更新已配置，本轮没有入口记录'
            continue
        row = current[key]
        seen, total, reference = row['seen'], row['total'], row['reference']
        if reference and seen * 10 < reference * 7:
            reason = f'上次可靠目录 {reference} 个，本轮 {seen} 个'
        elif not seen and (total != 0 or not row['pages']):
            reason = '未取得职位，官网未确认目录为空'
        elif row.get('endTotal', total) != total:
            reason = f"翻页时官网总数从 {total} 变为 {row['endTotal']}，取得 {seen} 个"
        elif total is not None and total != seen:
            reason = f'官网报 {total} 个，取得 {seen} 个'
        else:
            continue
        yield row['company'], key, reason


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--date', type=date.fromisoformat,
                        default=datetime.now(timezone(timedelta(hours=8))).date())
    day = parser.parse_args().date
    files = sorted(p for p in RUNS.glob('????-??-??.json') if p.stem <= day.isoformat())
    if not files:
        parser.exit(1, '该日期之前没有已发布的核查报告，请先查看 GitHub Actions。\n')
    latest = json.loads(files[-1].read_text(encoding='utf-8'))
    print('轮查官网导航', '、'.join(rotation(latest['companies'], day)))
    issues = list(exceptions(latest['sources'], DIRECTORIES))
    print(f"核查记录 {latest['date']}，例行入口 {len(DIRECTORIES)} 个，需查看 {len(issues)} 个")
    for company, key, reason in issues:
        print(f'{company} | {key} | {reason}')


if __name__ == '__main__':
    main()
