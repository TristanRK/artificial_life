import unittest
import numpy as np
from landscape.repeated_stress import simulate, summarize, invasion, Mixed, DRY
from landscape.plants import Rules, Strategy
from landscape.stress_recovery import Response


class RepeatedTests(unittest.TestCase):
    def test_allocation_limits(self):
        mask = np.ones((2,1,1),bool)
        for invalid in (np.zeros((2,1)),np.full(mask.shape,1.1),float('nan')):
            with self.assertRaises(ValueError):
                Strategy(mask=mask,storage=invalid)

    def test_buffer_matches_previous(self):
        mixed = Mixed(np.array(['buffer','combined','half']))
        base = Response('buffer')
        for level in [1.]*12+[0.]*5:
            requests = np.ones(3)
            stress = requests*level
            self.assertAlmostEqual(mixed.regulate(requests,1)[0],base.regulate(requests,1)[0])
            args = (requests,stress,requests*100,requests*3,Rules())
            severity,cost = mixed.respond(*args)
            original,spent = base.respond(*args)
            self.assertAlmostEqual(severity[0],original[0])
            self.assertAlmostEqual(cost[0],spent[0])
            self.assertEqual(cost[1],0)
            self.assertEqual(severity[2],.5*level)

    def test_matched_supply_and_symmetry(self):
        self.assertEqual(sum(DRY['variable']),3*DRY['regular'][0])
        scores = list(summarize(simulate(('regular',7,'full'))))
        controls = [r for r in scores if r['roots']=='equal' and r['a']==r['b'] and r['start']==.5]
        self.assertEqual(len(controls),10)
        for a,b in zip(controls[::2],controls[1::2]):
            self.assertAlmostEqual(a['final'],b['final'])
        for r in invasion(scores):
            for label in ('a','b'):
                self.assertTrue(0<=r[label+'_final']<=1)
