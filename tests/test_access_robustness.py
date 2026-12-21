import unittest
import numpy as np
from landscape.access_robustness import Gate, GRID, REFERENCE, jobs
from landscape.regrowth_rules import accessible


class AccessRobustnessTests(unittest.TestCase):
    def test_reference_is_bounded_by_upper_controls(self):
        u,l = np.meshgrid(np.linspace(0,3,301),np.linspace(0,2,201))
        signal = accessible(u,l)
        self.assertFalse(np.any(signal & (u<1.3)))
        self.assertFalse(np.any((u>=1.6) & ~signal))
        np.testing.assert_array_equal(signal[0],u[0]>=1.6)
        np.testing.assert_array_equal(signal[-1],u[-1]>=1.3)

    def test_fraction_and_layer_limits(self):
        u,l = np.array([5.,5.,0.]),np.array([0.,.21,5.])
        np.testing.assert_array_equal(accessible(u,l,2,.95),[False,True,False])
        np.testing.assert_array_equal(accessible(u,l,4,.95),[False,False,False])
        for q,f in [(0,.8),(2,0),(2,1.1),(np.inf,.8)]:
            with self.assertRaises(ValueError):
                accessible(u,l,q,f)

    def test_no_water_or_deep_signal_mutation(self):
        upper = np.array([[1.35,1.35]])
        lower = np.array([[0.,1.]])
        wet = np.array([[[False,False]],[[False,True]]])
        for rule in [*GRID,'upper13','upper16','native']:
            result = Gate(rule)(upper,lower,wet)
            np.testing.assert_array_equal(result[1],wet[1])
        np.testing.assert_array_equal(Gate(REFERENCE)(upper,lower,wet)[0],[[False,True]])
        np.testing.assert_array_equal(upper,[[1.35,1.35]])
        np.testing.assert_array_equal(lower,[[0.,1.]])

    def test_design_has_no_duplicate_histories(self):
        design = list(jobs())
        self.assertEqual(len(design),120)
        self.assertEqual(len({j[:4] for j in design}),120)
        self.assertEqual(sum(j[4] for j in design),1440)
