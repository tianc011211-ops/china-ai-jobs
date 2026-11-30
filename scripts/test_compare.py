import unittest

from compare_snapshots import compare


class SnapshotChangeTest(unittest.TestCase):
    def test_changed_body_and_coverage(self):
        record = ('数据分析师', '北京', '社招', 'https://example.com/job', '旧正文')
        revised = (*record[:4], '新版正文')
        blank = (*record[:4], None)
        old = {('公司',k):v for k,v in [('1',record),('2',record),('3',blank),('4',record),('5',record)]}
        new = {('公司',k):v for k,v in [('1',revised),('3',record),('4',blank),('5',record),('6',record)]}
        changes = {row['官网编号']:row['变化'] for row in compare(old,new)}
        self.assertEqual(changes, {'1':['正文改写'], '2':['本期未检出'], '3':['本期取得正文'],
                                   '4':['本期缺少正文'], '6':['本期首次见到']})


if __name__ == '__main__':
    unittest.main()
