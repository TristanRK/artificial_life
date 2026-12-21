import unittest
import numpy as np
from landscape.plants import advance, allocate, establish, cover
from landscape.water_sharing import denied
from landscape.variability import scenario


class FacilitationTests(unittest.TestCase):
    def test_switches_are_independent(self):
        p = establish((2,2))
        water = np.full((2,2),20.)
        def flux(**kwargs):
            seen = []
            advance(p,water,water,3.,cover(p),water_observer=lambda *a:seen.extend(a),**kwargs)
            return seen
        evap,top,bottom = flux()
        exposed,u,v = flux(deep_shade=False)
        self.assertTrue(np.all(exposed>evap))
        np.testing.assert_allclose(u,top)
        np.testing.assert_allclose(v,bottom)
        shaded,u,v = flux(deep_uptake=False)
        np.testing.assert_allclose(shaded,evap)
        np.testing.assert_allclose(u[0],top[0])
        np.testing.assert_allclose(v[0],bottom[0])
        np.testing.assert_array_equal(u[1]+v[1],0)

    def test_denied_is_rationing_only(self):
        store = np.array([1.,10.,0.])
        requests = np.array([[2.,2.,2.],[1.,1.,1.]])
        used, actual = allocate(store,requests)
        np.testing.assert_allclose(denied(store-used,actual,requests),
                                   [[1/3,0,0],[2/3,0,0]])

    def test_replayed_shoots_reproduce_feedback(self):
        live,settings = scenario('flat',0,0,{})
        replay,_ = scenario('flat',0,0,{})
        for _ in range(60):
            replay.plants[:,1] = 0
            replay.plants[0,1] = live.plants[0,1]
            live.step(**settings)
            replay.step(**settings)
        np.testing.assert_array_equal(live.plants[:,0],replay.plants[:,0])
        np.testing.assert_array_equal(live.upper,replay.upper)
        np.testing.assert_array_equal(live.lower,replay.lower)
