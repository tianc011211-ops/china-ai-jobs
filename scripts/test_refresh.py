import unittest
from refresh import kinds,state_label,transition,trustworthy

from sources.scope import decide

class RecruitmentState(unittest.TestCase):
    def test_absence_outage_replay_and_return(self):
        j=dict(state='open',observed='2026-11-20')
        for day in ('2026-11-21','2026-11-23'):
            transition(j,day)
        self.assertEqual(j['state'],'open')
        for day in ('2026-11-24','2026-11-24'):
            transition(j,day,full_absence=True)
        self.assertEqual(j['state'],'pending')
        transition(j,'2026-11-28',full_absence=True)
        self.assertEqual(j['state'],'unlisted')
        transition(j,'2026-11-30',present=True)
        self.assertEqual(j['reopenedOn'],'2026-11-30')
        self.assertEqual(state_label(j,'2026-12-11'),'待复核')
        self.assertNotIn('misses',j)

    def test_explicit_closure_and_verified_return(self):
        j=dict(state='open',observed='2026-11-20')
        transition(j,'2026-11-21',closure='该职位已关闭')
        transition(j,'2026-11-24',present=True)
        self.assertEqual(j['state'],'closed')
        transition(j,'2026-11-27',present=True,detail_open=True)
        self.assertEqual(j['state'],'open')
        self.assertNotIn('evidence',j)

    def test_ai_responsibility_in_an_ordinary_title(self):
        row=dict(id='example',title='策略产品经理',d='负责优化内容召回模型，改善排序质量。',whole='')
        self.assertTrue(decide(row,'byte'))
        row['d']='鼓励同事使用 AI 工具提升办公效率。'
        self.assertFalse(decide(row,'byte'))

    def test_directory_and_recruitment_types(self):
        self.assertTrue(trustworthy({'complete':True,'total':100},100,110))
        for report,count in [({'complete':False},100),({'complete':True},100),({'complete':True,'total':100,'latestTotal':99},100),({'complete':True,'total':102},100),({'complete':True,'total':50},50),({'complete':True,'total':0},0)]:
            self.assertFalse(trustworthy(report,count,100))
        self.assertEqual(kinds('全职或实习'),['社招','实习'])
        self.assertEqual(kinds('校招','推荐算法实习生'),['实习'])
        self.assertEqual(kinds('应届'),['校招'])

if __name__=='__main__':unittest.main()
