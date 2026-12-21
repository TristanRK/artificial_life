import unittest
import numpy as np
from landscape.dispersal import pulse
from landscape.dormancy import states
from landscape.plants import establish
from lab.valley import ValleyLab


class DormancyTests(unittest.TestCase):
    def test_state_boundaries(self):
        pools = np.array([[0,.003,0,.01,0],[0,0,.001,0,1],[0,0,.002,0,0]])
        np.testing.assert_array_equal(states(pools),[0,1,2,3,1])

    def test_rejection_keeps_tissue_and_donor_cost(self):
        p = establish((4,4))
        q = p.copy()
        reject = np.zeros((2,4,4),bool)
        reject[0,1,1] = True
        water = np.full((4,4),10.)
        _, accepted = pulse(p,water,True)
        _, restricted = pulse(q,water,True,reject=reject)
        self.assertEqual(restricted[0,1,1],0)
        self.assertGreater(accepted[0,1,1],0)
        np.testing.assert_array_equal(p[:,~reject],q[:,~reject])
        np.testing.assert_allclose(p.sum(axis=0),q.sum(axis=0))
        self.assertEqual(q[0,0,1,1],24.5)

    def test_map_values(self):
        plot = ValleyLab().plots[0]
        plot.world.plants[:3,0,0,0] = [0,.0002,.001]
        layers = plot.frame()['layers']
        self.assertEqual(layers['shallowState'][0],2)
        self.assertEqual(layers['shallowReserve'][0],.0002)
        self.assertEqual(layers['deepState'][0],3)
        self.assertEqual(layers['occupancy'][0],2)
