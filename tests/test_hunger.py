import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from landscape.foraging import Movement, move
from landscape.grazing import Grazer, GrazingTrial, feed
from landscape.integrated import Integrated


class HungerTests(unittest.TestCase):
    def setUp(self):
        self.w = Integrated(n=12, strategies=('fast','saver'), movement='both')
        self.w.configure(dict(weather='seasonal'))
        self.a = Grazer('a',5,5)
        self.rule = Movement('adaptive',quality=.1,exploration=0.)

    def test_rest(self):
        t = GrazingTrial(self.w,[replace(self.a,reserve_mj=100.)],movement=self.rule)
        t.run(1)
        r = t.history[0]
        self.assertTrue(r['resting'])
        self.assertEqual((r['distance_m'],r['intake_kg']),(0.,0.))
        self.assertAlmostEqual(r['reserve_mj'],66.65)

    def test_selective_shared_bite(self):
        self.w.plants[0,:,5,5] = [50.,150.]
        _,rows = feed(self.w,[self.a,replace(self.a,name='b')],movement=self.rule)
        for r in rows:
            self.assertAlmostEqual(r['fast_kg'],3.04/2)
            self.assertAlmostEqual(r['saver_kg'],5.18-1.52)
        self.assertAlmostEqual(self.w.plants[0,0,5,5],2.5)

    def test_choice(self):
        self.w.plants[0] = 0.
        self.w.plants[0,1,5,5] = 110.
        self.w.plants[0,0,5,6] = 110.
        [a],_ = move(self.w,[self.a],10.,self.rule,np.random.default_rng(1))
        self.assertEqual(a.col,6)

    def test_search(self):
        for n in (0,3):
            _,trips = move(self.w,[replace(self.a,failures=n)],10.,
                           Movement('adaptive'),np.random.default_rng(1))
            self.assertEqual(trips['a']['explored'],n==3)

    def test_paid_escape(self):
        self.w.plants[0] = 0.
        rule = replace(self.rule,travel_buffer_mj=.05)
        [a],[r] = feed(self.w,[replace(self.a,reserve_mj=1.)],movement=rule)
        self.assertAlmostEqual(r['spent_mj'],.95)
        self.assertEqual(a.failures,1)
        self.w.plants[0,0,5,6] = 110.
        [b],_ = move(self.w,[a],10.,rule,np.random.default_rng(1))
        self.assertEqual(b.col,6)
        self.assertAlmostEqual(b.reserve_mj,.05-8*185*2e-6)
        [c],_ = feed(self.w,[b],movement=rule)
        self.assertEqual(c.failures,0)
        [d],_ = move(self.w,[replace(a,reserve_mj=0.)],10.,rule,np.random.default_rng(1))
        self.assertEqual((d.col,d.reserve_mj),(5,0.))

    def test_replay(self):
        t = GrazingTrial(self.w,[replace(self.a,failures=2)],movement=self.rule)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'trial.zip'
            t.save(path)
            other = GrazingTrial.load(path)
        self.assertEqual(other.movement,t.movement)
        for trial in (t,other):
            trial.run(5)
        self.assertEqual(t.history,other.history)

    def test_validation(self):
        for kwargs in [dict(rest_at=0),dict(quality=1),dict(travel_buffer_mj=-1)]:
            with self.assertRaises(ValueError):
                Movement('adaptive',**kwargs)
