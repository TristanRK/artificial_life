import unittest
from landscape.partition import audit, read


class PartitionTests(unittest.TestCase):
    def test_reproduces_previous_replay(self):
        days,summary,spells = audit(read('stillwater.csv'),1,0)
        self.assertEqual(len(days),152)
        for row in read('stillwater_scores.csv'):
            if row['soil']=='1' and row['mode']=='weather':
                self.assertAlmostEqual(summary[row['layer']+'_mae_pp'],100*float(row['mae']))
        self.assertTrue(spells)
        for day in days:
            self.assertAlmostEqual(day['rain']-day['export'],day['entry'])

    def test_missing_probes_do_not_interrupt_water_balance(self):
        days,summary,spells = audit(read('stillwater_2023.csv'),1,0)
        self.assertEqual(len(days),152)
        self.assertEqual((summary['upper_n'],summary['lower_n']),(104,89))
        self.assertAlmostEqual(summary['lower_initial_clip_mm'],-3.3)
        for spell in spells:
            period = [d for d in days if spell['first']<=d['date']<=spell['last']]
            self.assertGreaterEqual(len(period),5)
            self.assertTrue(all(d['rain']==0 for d in period))
