import unittest
from datetime import timedelta

from weekly_audit import FIRST_THURSDAY, exceptions, rotation


class WeeklyAuditTests(unittest.TestCase):
    def test_rotation_covers_eleven_companies_once_and_repeats(self):
        companies = list('ABCDEFGHIJK')
        weeks = [rotation(reversed(companies), FIRST_THURSDAY + timedelta(weeks=n)) for n in range(7)]
        self.assertEqual([len(w) for w in weeks[:6]], [2, 2, 2, 2, 2, 1])
        self.assertEqual(sum(weeks[:6], []), companies)
        self.assertEqual(weeks[6], weeks[0])

    def test_only_affected_sources_appear(self):
        healthy = dict(company='甲', seen=10, total=10, reference=10, pages=1)
        current = {
            'ok': healthy, 'known-empty': dict(healthy, seen=0, total=0, reference=0),
            'no-total': dict(healthy, total=None), 'exact-threshold': dict(healthy, seen=7, total=7),
            'drop': dict(healthy, seen=6, total=6), 'zero': dict(healthy, seen=0, total=None, reference=0),
            'short': dict(healthy, seen=9), 'changing': dict(healthy, endTotal=11),
        }
        directories = [*current, 'absent', 'configured~query']
        current['former~query'] = dict(healthy, seen=0)
        self.assertEqual({k for _, k, _ in exceptions(current, directories)},
                         {'drop', 'zero', 'short', 'changing', 'absent', 'configured~query'})
