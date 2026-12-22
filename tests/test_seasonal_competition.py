import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
from landscape import density, plants
from landscape.integrated import FIELDS, Integrated
from landscape.seasonal_competition import COMMUNITIES


class SeasonalCompetitionTests(unittest.TestCase):
    def test_fixed_initial_pools(self):
        reference = density.establish((3,3)).sum(axis=1)
        for names in COMMUNITIES.values():
            np.testing.assert_array_equal(density.establish((3,3),names).sum(axis=1),reference)
        for names in ((), ('unknown',), ('fast','fast')):
            with self.assertRaises(ValueError):
                Integrated(n=4,strategies=names)

    def test_proportional_rationing(self):
        names = ('fast','saver')
        state = density.establish((2,2),names)
        old = state.copy()
        upper = np.full((2,2),2.)
        lower = np.full((2,2),.1)
        _, e, t, b, metrics = density.advance(state,upper,lower,4.,plants.cover(state),names)
        np.testing.assert_array_equal(state,old)
        np.testing.assert_allclose(e+t,upper)
        np.testing.assert_allclose(b,lower)
        for layer, fast, saver, total in [('shallow',.8*.85,.6*.35,t),('deep',.8*.15,.6*.65,b)]:
            self.assertAlmostEqual(metrics['fast_'+layer],total.mean()*fast/(fast+saver))
            self.assertAlmostEqual(metrics['saver_'+layer],total.mean()*saver/(fast+saver))

    def test_order_and_budgets(self):
        names = ('fast','saver')
        a,b = [Integrated(n=5,strategies=s) for s in (names,names[::-1])]
        for w in (a,b):
            w.configure(dict(weather='seasonal'))
            w.run(365)
            self.assertLess(abs(w.residual()),1e-7)
            for d in w.history:
                for key in ('shoots','growth','respiration','regrowth','dormant'):
                    self.assertAlmostEqual(d[key],d['fast_'+key]+d['saver_'+key])
                for layer in ('shallow','deep'):
                    self.assertAlmostEqual(d[layer+'_uptake'],d['fast_'+layer]+d['saver_'+layer])
        np.testing.assert_array_equal(a.plants,b.plants[:,::-1])
        np.testing.assert_array_equal(a.lower,b.lower)

    def test_missing_competitor(self):
        solo = Integrated(n=4)
        pair = Integrated(n=4,strategies=('fast','saver'))
        pair.plants[:,0] = solo.plants[:,0]
        pair.plants[:,1] = 0.
        for w in (solo,pair):
            w.configure(dict(weather='seasonal'))
            w.run(100)
        np.testing.assert_array_equal(pair.plants[:,0],solo.plants[:,0])
        self.assertFalse(pair.plants[:,1].any())

    def test_independent_uptake_and_activation(self):
        results = {}
        for name in ('fast','fast_deep_uptake','fast_deep_signal','fast_deep'):
            state = density.establish((1,1),(name,))
            state[0] = 10.
            _,_,_,deep,metrics = density.advance(
                state,np.zeros((1,1)),np.full((1,1),8.),4.,plants.cover(state),(name,))
            results[name] = (deep.item(), metrics['regrowth'])
        self.assertEqual(results['fast'][0],results['fast_deep_signal'][0])
        self.assertEqual(results['fast_deep'][0],results['fast_deep_uptake'][0])
        self.assertGreater(results['fast_deep'][0],results['fast'][0])
        self.assertEqual(results['fast_deep_uptake'][1],0.)
        self.assertGreater(results['fast_deep_signal'][1],0.)

    def test_replay_and_old_checkpoint(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'pair.npz'
            w = Integrated(n=4,strategies=('saver','fast'))
            w.configure(dict(weather='seasonal'))
            w.run(45).save(path)
            replay = Integrated.load(path)
            self.assertEqual(replay.strategies,w.strategies)
            np.testing.assert_array_equal(w.run(90).plants,replay.run(90).plants)
            self.assertEqual(w.history,replay.history)
            old = Integrated(n=4).run(8)
            meta = {k:v for k,v in vars(old).items() if k not in FIELDS and k!='strategies'}
            np.savez(path,revision='density-catchment-1',metadata=json.dumps(meta),
                     **{k:getattr(old,k) for k in FIELDS})
            restored = Integrated.load(path)
            np.testing.assert_array_equal(old.run(8).plants,restored.run(8).plants)
