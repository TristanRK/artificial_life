import unittest
from dataclasses import replace
import numpy as np
from landscape.transient import observations, evaluate, green_ampt, MODELS
from landscape.validation import folds
from landscape.soil_cycles import repeat


class ValidationTests(unittest.TestCase):
    def test_curve_integrity(self):
        curves = observations()
        self.assertEqual(len(curves),10)
        self.assertEqual(sum(len(c.mm) for c in curves),137)
        self.assertEqual(curves[0].mm[-1],96.)
        for bad in (np.zeros_like(curves[0].hours),curves[0].hours[::-1]):
            with self.assertRaises(ValueError):
                replace(curves[0],hours=bad)

    def test_site_partition(self):
        curves = observations()
        seen = []
        for train,test in folds(curves,'location'):
            self.assertFalse({curves[i].site for i,_ in train} &
                             {curves[i].site for i,_ in test})
            seen.extend(i for i,_ in test)
        self.assertEqual(sorted(seen),list(range(10)))

    def test_no_target_leakage(self):
        curves = observations()
        changed = list(curves)
        y = curves[0].mm.copy()
        y[-1] *= 2
        changed[0] = replace(curves[0],mm=y)
        def params(data):
            return [r['params'] for r in evaluate(data) if r['code']==curves[0].code]
        self.assertEqual(params(curves),params(changed))

    def test_green_ampt(self):
        t = np.array([0,.01,.5,1,12])
        f = green_ampt(t,6,20)
        np.testing.assert_allclose(f-20*np.log1p(f/20),6*t,atol=1e-10)
        np.testing.assert_allclose(green_ampt(t,6,0),6*t)
        self.assertTrue((np.diff(f)>0).all())

    def test_cycles(self):
        for m in MODELS:
            wet = repeat(m,.15,1)
            dry = repeat(m,.15,72)
            self.assertLess(abs(dry['residual']),1e-8)
            self.assertGreaterEqual(wet['export'],0)
            self.assertEqual(wet['first'],dry['first'])
            if m!='kostiakov':
                self.assertGreater(dry['second'],wet['second'])
