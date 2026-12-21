import unittest
import numpy as np
from landscape.regrowth_rules import Permission, WINDOWS, accessible
from landscape.plants import Strategy, advance, establish, cover


class RegrowthRuleTests(unittest.TestCase):
    def test_water_probe(self):
        top = np.array([0.,1.,1.4,2.])
        bottom = np.array([100.,100.,1.,0.])
        np.testing.assert_array_equal(accessible(top,bottom),[False,False,True,True])
        np.testing.assert_array_equal(top,[0.,1.,1.4,2.])

    def test_schedule_counts_and_reset(self):
        water = np.zeros((1,1))
        wet = np.zeros((2,1,1),bool)
        for case,window in WINDOWS.items():
            gate = Permission(case)
            for _ in range(2):
                seen = [d for d in range(1,366) if gate(water,water,wet)[0,0,0]]
                self.assertEqual(seen,list(window))
        self.assertEqual([len(WINDOWS[k]) for k in ('early','middle','late','sparse')],
                         [30,30,30,10])
        self.assertEqual(np.mean(WINDOWS['sparse']),np.mean(WINDOWS['middle']))

    def test_streak_and_interruption(self):
        gate = Permission('access5')
        wet = np.ones((2,1,1),bool)
        for value,expected in zip([2]*4+[0]+[2]*6,[False]*9+[True]*2):
            layer = np.full((1,1),value)
            result = gate(layer,layer,wet)
            self.assertEqual(result[0,0,0],expected)
            self.assertTrue(result[1,0,0])

    def test_strategy_guards(self):
        mask = np.ones((2,1,1),bool)
        rule = Permission('native')
        with self.assertRaises(ValueError):
            Strategy(mask,wet_override=mask,wet_rule=rule)
        p = establish((1,1))
        layer = np.ones((1,1))
        with self.assertRaises(ValueError):
            advance(p,layer,layer,1.,cover(p),strategy=Strategy(mask,wet_rule=rule),dt=.5)
        self.assertEqual(rule.day,0)
