import csv
import unittest
import numpy as np
from lab.valley import ValleyLab, MODES
from landscape.spatial_check import OUT


class TestValley(unittest.TestCase):
    def test_decade(self):
        lab = ValleyLab()
        with (OUT/'variation_runs.csv').open() as f:
            rows = list(csv.DictReader(f))
        for year in range(1,11):
            for days in [30]*12+[5]:
                frame = lab.handle(dict(days=days))
            for mode,plot in zip(('patch','flat'),frame['plots']):
                expected, = [r for r in rows if r['mode']==mode and r['weather']=='0'
                             and r['pattern'] in ('0','-1') and int(r['year'])==year]
                self.assertEqual(plot['annual'][-1],plot['metrics'])
                for k,v in plot['metrics'].items():
                    self.assertAlmostEqual(v,float(expected[k]),places=9)
                for k,m in [('entry','entry'),('drain','drainage')]:
                    self.assertAlmostEqual(np.mean(plot['layers'][k]),float(expected[m]))
        self.assertEqual(lab.handle(dict(days=1))['day'],3650)

    def test_controls(self):
        lab = ValleyLab()
        for mode in MODES:
            f = lab.handle(dict(action='reset',mode=mode,pattern=1,weather=2))
            self.assertEqual(f['day'],0)
            self.assertEqual(f['plots'][0]['annual'],[])
            self.assertEqual(len(f['plots'][0]['layers']['flow']),144)
        self.assertEqual(set(f['plots'][0]['layers']['conductivity']),{.5})
        for msg in [dict(days=31),dict(days=True),dict(days=-1),
                    dict(action='reset',mode='patch',weather=3,pattern=0)]:
            with self.assertRaises(ValueError):
                lab.handle(msg)
