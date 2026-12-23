import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from dataclasses import replace
import numpy as np
from landscape.grazing import Grazer, Physiology, GrazingTrial, feed
from landscape.integrated import Integrated, FIELDS


class GrazerTests(unittest.TestCase):
    def setUp(self):
        self.w = Integrated(n=12,strategies=('fast','saver'),movement='both')
        self.w.configure(dict(weather='seasonal'))
        self.a = Grazer('a',5,5)

    def test_bite_and_protected_pools(self):
        before = self.w.plants.copy()
        _,[r] = feed(self.w,[self.a])
        self.assertAlmostEqual(r['intake_kg'],5.18)
        self.assertAlmostEqual(r['fast_kg'],2.59)
        self.assertAlmostEqual(r['saver_kg'],2.59)
        before[0,:,5,5] -= 2590/64
        np.testing.assert_allclose(self.w.plants,before)
        self.assertAlmostEqual(r['intake_kg'],r['digested_kg']+r['faeces_kg'])
        self.assertAlmostEqual(r['initial_mj']+r['assimilated_mj'],r['spent_mj']+r['reserve_mj'])

    def test_encounter_without_consumption(self):
        self.w.plants[0,:,5,5] = [7.,0.]
        _,[r] = feed(self.w,[self.a])
        self.assertEqual(r['fast_present'],1)
        self.assertEqual(r['saver_present'],0)
        self.assertEqual(r['fast_accessible_kg'],0.)
        self.assertEqual(r['fast_kg'],0.)

    def test_full_buffer(self):
        t = self.a.traits
        [a],[r] = feed(self.w,[replace(self.a,reserve_mj=t.capacity_mj)])
        self.assertAlmostEqual(r['intake_kg'],185*.0239)
        self.assertAlmostEqual(a.reserve_mj,t.capacity_mj)

    def test_competition_and_order(self):
        b = Grazer('b',5,5,traits=Physiology(max_fraction=.014))
        self.w.plants[0,:,5,5] = 20.
        other = self.w.branch()
        one = feed(self.w,[self.a,b])
        two = feed(other,[b,self.a])
        self.assertEqual(one,two)
        np.testing.assert_array_equal(self.w.plants,other.plants)
        self.assertAlmostEqual(self.w.plants[0,:,5,5].sum(),10.)
        self.assertAlmostEqual(one[1][0]['intake_kg'],1.28)
        self.assertAlmostEqual(one[1][1]['intake_kg'],.64)

    def test_no_food(self):
        self.w.plants[0] = 0
        [a],[r] = feed(self.w,[replace(self.a,reserve_mj=3)])
        self.assertEqual(r['intake_kg'],0)
        self.assertEqual(a.reserve_mj,0)
        self.assertAlmostEqual(r['unmet_mj'],30.35)

    def test_invalid_inputs(self):
        for animals,stub in [([self.a,self.a],0),([self.a],-1)]:
            with self.assertRaises(ValueError):
                feed(self.w,animals,stub)
        with self.assertRaises(ValueError):
            feed(self.w,[Grazer("outside",12,5)])
        with self.assertRaises(ValueError):
            Physiology(digestibility=1.1)

    def test_larger_landscape(self):
        from landscape.foraging import Movement, destinations

        world = Integrated(n=24)
        animal = Grazer('edge',23,23)
        trial = GrazingTrial(world,[animal],movement=Movement('directed')).run(2)
        self.assertEqual(len(trial.history),2)
        self.assertTrue(all(r['distance_m']<=16 for r in trial.history))
        self.assertIn((22,23,8.),destinations(23,23,16.,world.z.shape))
        self.assertTrue(all(r<24 and c<24 for r,c,_ in destinations(23,23,16.,world.z.shape)))

    def test_empty_control(self):
        reference = self.w.branch().run(180)
        trial = GrazingTrial(self.w,[]).run(180)
        self.assertEqual(trial.world.history,reference.history)
        for k in FIELDS:
            np.testing.assert_array_equal(getattr(trial.world,k),getattr(reference,k))

    def test_replay(self):
        trial = GrazingTrial(self.w,[self.a,Grazer('b',4,4)],residual=7.).run(24)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'trial.zip'
            trial.save(path)
            replay = GrazingTrial.load(path)
        trial.run(60)
        replay.run(60)
        self.assertEqual(trial.history,replay.history)
        self.assertEqual(trial.animals,replay.animals)
        self.assertEqual(trial.world.history,replay.world.history)
        np.testing.assert_array_equal(trial.world.plants,replay.world.plants)
