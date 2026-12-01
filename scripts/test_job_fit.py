import datetime as dt
import gzip
import json
import runpy
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/ai-job-fit/scripts'


def write_gzip(path, data):
    path.write_bytes(gzip.compress(json.dumps(data, ensure_ascii=False).encode()))


class JobFit(unittest.TestCase):
    def test_months_overlap_gaps_and_inexact_dates(self):
        count = runpy.run_path(str(SCRIPTS/'experience_months.py'))['covered_months']
        self.assertEqual(count(['2024-01..2024-06','2024-04..2024-08','2025-01..至今'],'2025-02'), 10)
        self.assertEqual(count(['2024-01..2024-01']*2,'2025-02'), 1)
        for period in ['2024..2025','2024-02..2024-01','2025-01..2025-03','2024-00..2024-12']:
            with self.subTest(period=period), self.assertRaises(ValueError):
                count([period], '2025-02')

    def test_project_work_drives_recall_with_strict_filters(self):
        today = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
        raw = {'main': {'d':'分析问答日志并定位问题', 'r':'愿意复盘'},
               'bonus': {'d':'做实验', 'r':'参与过错误归因优先，熟悉 SQL'},
               'merged': {'whole':'承担错误归因工作'},
               'only-tool': {'d':'反爬策略', 'r':'熟悉 SQL'},
               'other-city': {'d':'分析问答日志并定位问题'},
               'closed': {'d':'分析问答日志并定位问题'},
               'stale': {'d':'分析问答日志并定位问题'},
               'empty': {}}
        with TemporaryDirectory() as folder:
            root = Path(folder)/'ai-job-fit'
            (root/'assets/originals').mkdir(parents=True)
            (root/'scripts').mkdir()
            program = root/'scripts/find_jobs.py'
            shutil.copyfile(SCRIPTS/program.name, program)
            jobs = []
            for key in raw:
                job = dict(id=key, company='某公司', title='产品实习'+key, topic='product',
                           city={'main':'上海','other-city':'广州'}.get(key,'北京'), kind='实习', kinds=['实习'],
                           url='https://example.org/'+key, board='intern', state='open', observed=today.isoformat())
                if key == 'closed': job['state'] = 'closed'
                if key == 'stale': job['observed'] = (today-dt.timedelta(days=11)).isoformat()
                jobs.append(job)
            write_gzip(root/'assets/jobs.json.gz', dict(jobs=jobs, directions={'product':'AI 产品经理'},
                       fresh_days=10, updated=today.isoformat(), baseline=today.isoformat()))
            write_gzip(root/'assets/originals/intern.json.gz', raw)

            def search(*args):
                return json.loads(subprocess.check_output([sys.executable,str(program),*args]))

            output = search('--kind','实习','--city','上海','--city','北京','--task','对话分析','问答日志',
                            '--task','错误归因','定位问题','--terms','SQL')['candidates']
            self.assertEqual(output[0]['id'], 'main')
            self.assertEqual(output[0]['matched_terms'], [])
            self.assertEqual([h['term'] for h in output[0]['matched_tasks']], ['问答日志','定位问题'])
            self.assertEqual({r['id']:r['matched_tasks'][0]['field'] for r in output},
                             {'main':'职责','bonus':'任职要求','merged':'合并正文'})
            legacy = search('--terms','SQL','--city','北京')['candidates']
            self.assertEqual({r['id'] for r in legacy}, {'bonus','only-tool'})
            self.assertEqual(search('--id','main')['original'],raw['main'])
