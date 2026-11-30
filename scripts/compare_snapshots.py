"""比较两版 docs/data，以公司和官网职位编号匹配，逐行输出变化。"""
import argparse
import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path


def load(path):
    with gzip.open(path / 'research.json.gz', 'rt', encoding='utf-8') as file:
        jobs = json.load(file)['jobs']
    by_board = defaultdict(list)
    for job in jobs:
        by_board[job['board']].append(job)
    records = {}
    for board, group in by_board.items():
        with gzip.open(path / 'originals' / (board + '.json.gz'), 'rt', encoding='utf-8') as file:
            originals = json.load(file)
        for job in group:
            ident = job.get('officialId') or job['id']
            key = job['company'], ident
            if key in records:
                raise ValueError(f'重复岗位编号 {key}')
            raw = originals.get(ident) or {}
            fields = [raw.get('whole', '')] if raw.get('whole') else [raw.get('d', ''), raw.get('r', '')]
            text = ''.join(''.join(fields).split())
            digest = hashlib.sha256(text.encode()).hexdigest() if text else None
            records[key] = (job['title'], job['city'], job['kind'], job['url'], digest)
    return records


def compare(before, after):
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        if old is None:
            changes = ['本期首次见到']
        elif new is None:
            changes = ['本期未检出']
        else:
            changes = [label for label, a, b in zip(('名称','地点','招聘类型','官网链接'),old[:4],new[:4]) if a != b]
            if old[4] != new[4]:
                changes.append('本期取得正文' if old[4] is None else '本期缺少正文' if new[4] is None else '正文改写')
        if changes:
            record = new or old
            yield dict(公司=key[0], 官网编号=key[1], 岗位=record[0], 变化=changes, 官网=record[3])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path, help='前一版 docs/data')
    parser.add_argument('after', type=Path, help='后一版 docs/data')
    args = parser.parse_args()
    for row in compare(load(args.before), load(args.after)):
        print(json.dumps(row, ensure_ascii=False))
