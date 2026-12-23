import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
from landscape.foraging import Movement, move, destinations
from landscape.grazing import Grazer, GrazingTrial
from landscape.integrated import Integrated


class ForagingTests(unittest.TestCase):
    def setUp(self):
        self.w = Integrated(n=12,strategies=('fast','saver'),movement='both')
        self.w.configure(dict(weather='seasonal'))
        self.a = Grazer('a',0,0)
        self.w.plants[0] = 0
        self.w.plants[0,0,0,1] = 30.
        self.w.plants[0,0,0,2] = 80.
        self.w.plants[0,0,0,3] = 150.

    def choose(self, a, **kwargs):
        return move(self.w,[a],10,Movement('directed',**kwargs),np.random.default_rng(10))

    def test_perception_and_range(self):
        self.assertEqual(destinations(0,0,7),((0,0,0.),))
        for vision,travel,target in [(16,16,2),(8,16,1),(16,8,1),(0,16,0)]:
            [a],trips = self.choose(self.a,vision_m=vision,travel_m=travel,exploration=0)
            self.assertEqual((a.row,a.col),(0,target))
            self.assertAlmostEqual(a.reserve_mj+trips['a']['travel_mj'],self.a.reserve_mj)

    def test_search_and_exhaustion(self):
        [a],trip = self.choose(self.a,vision_m=0,exploration=1)
        self.assertTrue(trip['a']['explored'])
        self.assertLessEqual(math.hypot(a.row,a.col)*8,16)
        [a],_ = self.choose(Grazer('tired',0,0,0.),exploration=1)
        self.assertEqual((a.row,a.col),(0,0))

    def test_simultaneous_choices(self):
        group = [self.a,Grazer('b',0,0)]
        trials = [GrazingTrial(self.w.branch(),g,movement=Movement('directed',exploration=0))
                  for g in (group,group[::-1])]
        for t in trials:
            t.run(1)
            for r in t.history:
                self.assertEqual(r['col'],2)
                self.assertAlmostEqual(r['intake_kg'],2.24)
                self.assertAlmostEqual(r['dawn_mj']+r['assimilated_mj'],
                                       r['travel_mj']+r['spent_mj']+r['reserve_mj'])
        self.assertEqual(trials[0].history,trials[1].history)

    def test_replay(self):
        for policy in ('random','directed'):
            t = GrazingTrial(self.w.branch(),[self.a,Grazer('b',6,6)],
                             movement=Movement(policy,exploration=.6),seed=82).run(2)
            with TemporaryDirectory() as tmp:
                path = Path(tmp)/'walk.zip'
                t.save(path)
                other = GrazingTrial.load(path)
            t.run(30)
            other.run(30)
            self.assertEqual(t.history,other.history)
            self.assertEqual(t.rng.bit_generator.state,other.rng.bit_generator.state)
            np.testing.assert_array_equal(t.world.plants,other.world.plants)

    def test_invalid_options(self):
        for kwargs in [dict(policy='invalid'),dict(exploration=2),dict(vision_m=-1),
                       dict(cost_per_kg_m=-.1),dict(travel_m=math.inf)]:
            with self.assertRaises(ValueError):
                Movement(**kwargs)
