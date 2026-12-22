import unittest
from landscape.turnover import Rules, run, read


class TurnoverTests(unittest.TestCase):
    def test_mass_and_matched_windows(self):
        days,windows,score = run((2020,'baseline'))
        full,early,late = windows
        self.assertEqual(early['end'],score['peak_date'])
        self.assertEqual(early['days']+late['days'],len(days))
        for k in ('growth','uptake','et','gain','stress'):
            self.assertAlmostEqual(full[k],early[k]+late[k])
        for d in days:
            self.assertAlmostEqual(d['growth'],d['bank']+d['buds']+d['new_shoot'])
            self.assertAlmostEqual(d['shoots']-d['opening'],
                d['new_shoot']+d['restart']-d['routine']-d['stress'])
        old = next(r for r in read('plant_demand_scores.csv') if
                   (r['year'],r['mode'],r['treatment'])==('2020','baseline','live'))
        self.assertAlmostEqual(score['peak'],float(old['peak_shoot']))
        self.assertAlmostEqual(full['et'],float(old['et']))

    def test_interventions(self):
        for r in read('turnover_windows.csv'):
            if r['case']=='stress_off':
                self.assertAlmostEqual(float(r['stress']),0)
            if r['case']=='capacity_off':
                self.assertAlmostEqual(float(r['uncapped']),float(r['growth']))
            if r['case']=='maintenance_off':
                self.assertEqual(float(r['maintenance']),0)
        with self.assertRaises(ValueError):
            Rules(stress_loss=-1)
