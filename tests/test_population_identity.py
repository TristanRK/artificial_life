import unittest
import numpy as np
from landscape.bud_resolution import SIZES
from landscape.population_identity import Trial, POOLS, Labels
from landscape.hybrid_cycle import Patches


class PopulationIdentityTests(unittest.TestCase):
    def test_initial_pools_match_site_by_site(self):
        for size in SIZES:
            trial = Trial(size, 1)
            a,b = trial.separate
            for name in POOLS:
                if name != 'area':
                    np.testing.assert_allclose(getattr(a,name)+getattr(b,name),
                                               getattr(trial.single,name), atol=1e-14)
            np.testing.assert_array_equal(a.buds, trial.labels.buds)
            a.buds.fill(0)
            self.assertTrue(trial.labels.buds.any())

    def test_passive_tracking_leaves_dynamics_unchanged(self):
        trial = Trial(.01, 1)
        for water,days in [(8.,10),(0.,180),(8.,30)]:
            trial.advance(days,water)
            self.assertEqual(trial.single.rng.bit_generator.state,
                             trial.pooled.rng.bit_generator.state)
            for name in POOLS:
                np.testing.assert_array_equal(getattr(trial.single,name),
                                              getattr(trial.pooled,name))
        self.assertLess(trial.residual, 1e-9)

    def test_dormant_labels_follow_recruits(self):
        p = Patches(2, 1, shoot=0, bud_mass=.02)
        labels = Labels(p,np.array([0.,1.]))
        before = p.buds.copy()
        labels.share.fill(0.)
        p.buds.fill(0)
        p.shoot.fill(.02)
        labels.update(p,before,dict(dead=np.ones(2,int), recruits=np.ones(2,int),
                                    formed=np.zeros(2,int)))
        np.testing.assert_array_equal(labels.share,[0.,1.])
        np.testing.assert_array_equal(labels.buds,[0,0])

    def test_no_share_when_dormant(self):
        trial = Trial(.02, 1)
        trial.advance(180, 0.)
        self.assertTrue(all(r['share'] is None for r in trial.census('dry')))
