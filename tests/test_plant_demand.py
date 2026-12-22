import unittest
import numpy as np
from landscape.plant_demand import Feedback, deficit, soil_fraction, replay, read


class DemandTests(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(deficit(dict(tmin=10,tmax=20,rh=100)),0)
        self.assertAlmostEqual(soil_fraction(24,2,800),.5)
        self.assertEqual(soil_fraction(0,1,200),0)
        self.assertEqual(soil_fraction(100,2,800),1)

    def test_prescribed_replay(self):
        data = read('stillwater_2020.csv')[:12]
        states = {}
        live = Feedback('baseline','live',states)
        replay((2020,2,4,'restricted',False,150),data=data,experiment=live)
        fixed = Feedback('skin_stage','prescribed',states)
        replay((2020,2,4,'restricted',False,150),data=data,experiment=fixed)
        for a,b in zip(live.days,fixed.days):
            for k in ('shoot_open','cover','requested'):
                self.assertAlmostEqual(a[k],b[k])

    def test_matched_controls(self):
        old = read('drying_scores.csv')
        rows = read('plant_demand_scores.csv')
        self.assertEqual(len(rows),28)
        for r in rows:
            if r['treatment'] in ('live','prescribed'):
                mode = r['mode']
                if r['treatment']=='prescribed' and mode!='baseline':
                    continue
                ref = next(a for a in old if a['year']==r['year'] and a['mode']==mode)
                for k in ('upper','lower','evaporation','uptake'):
                    self.assertAlmostEqual(float(r[k]),float(ref[k]))
        for d in read('plant_demand_daily.csv'):
            self.assertLessEqual(float(d['uptake']),float(d['requested'])+1e-9)
            self.assertLessEqual(float(d['requested']),float(d['unregulated'])+1e-9)
            self.assertAlmostEqual(float(d['unregulated']),.8*float(d['demand'])*float(d['cover']))
            self.assertAlmostEqual(float(d['cover']),1-np.exp(-float(d['shoot_open'])/100))
