"""从已公开的职责和要求复算 Agent 验收研究。仅需 Python 3。"""
import csv
import gzip
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / 'docs' / 'data'
ROLES = ('智能体与应用工程', 'AI 产品经理')
TOOLS = re.compile(r'工具调用|执行环境|运行环境|tool calling|tool use|agent harness|沙箱', re.I)
ACCEPTANCE = re.compile(r'验收标准|任务成功率|任务完成率|端到端评测|回归测试|失败轨迹|失败归因|错误恢复|故障恢复|任务评测|end[ -]to[ -]end eval', re.I)
ALTERNATE = re.compile(r'(?<![a-z])tool\s*调用', re.I)


def main():
    with (DATA / 'jobs.csv').open(encoding='utf-8-sig', newline='') as file:
        index = {r['岗位标识（公司/官网编号）'] for r in csv.DictReader(file) if r['计入词频统计'] == '是'}
    seen = set()
    totals = defaultdict(Counter)
    with gzip.open(DATA / 'corpus.jsonl.gz', 'rt', encoding='utf-8') as file:
        for line in file:
            row = json.loads(line)
            key = row['company'] + '/' + row['official_id']
            if key in seen:
                raise ValueError('正文重复：' + key)
            seen.add(key)
            if row['direction'] not in ROLES:
                continue
            fields = (row['duties'], row['requirements'])
            accepts = any(ACCEPTANCE.search(v) for v in fields)
            hit = accepts and any(TOOLS.search(v) for v in fields)
            expanded = hit or (accepts and any(ALTERNATE.search(v) for v in fields))
            count = totals[row['company'], row['direction']]
            count.update(total=1, hit=int(hit), expanded=int(expanded))
    if seen != index:
        raise ValueError('岗位索引与统计语料的编号不一致')
    print(f'核对了 {len(seen):,} 份去重正文。以下按岗位计，同一条命中多次只计一次。\n')
    for role in ROLES:
        counts = sum((v for (company, direction), v in totals.items() if direction == role), Counter())
        print(f"{role}：{counts['hit']} / {counts['total']}（{counts['hit']/counts['total']:.1%}），"
              f"补入「Tool 调用」后 {counts['expanded']} / {counts['total']}")
    print('\n公司\t智能体与应用工程\tAI 产品经理')
    for company in sorted({company for company, _ in totals}):
        values = [totals[company, role] for role in ROLES]
        print(company, *(f"{v['hit']}/{v['total']}" for v in values), sep='\t')


if __name__ == '__main__':
    main()
