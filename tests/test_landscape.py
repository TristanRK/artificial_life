import tempfile
import unittest
from pathlib import Path
import numpy as np
from landscape import Config, World, integrate


class LandscapeTests(unittest.TestCase):
    def test_equilibrium(self):
        fields = np.broadcast_to(np.array([9.9,5.,4.])[:,None,None], (3,200,200))
        world = World(fields=fields).run(30)
        np.testing.assert_allclose(world.fields, fields, atol=1e-10, rtol=0)

    def test_corner_and_conservation(self):
        fields = np.zeros((3,6,6))
        fields[0,0,0] = 1
        cfg = Config(n=6,rain=0,alpha=0)
        after,stats = integrate(fields,cfg,0,1)
        expected = fields.copy()
        expected[0,0,0] = .21875
        expected[0,[0,0,1,-1],[1,-1,0,0]] = .1953125
        np.testing.assert_array_equal(after,expected)
        self.assertEqual(stats[8],1)
        self.assertEqual(after.sum(),1)

    def test_dry_and_bare(self):
        fields = np.zeros((3,6,6))
        cfg = Config(n=6,rain=0)
        fields[2] = 4.
        world = World(cfg,fields=fields).run(1)
        np.testing.assert_allclose(world.fields[2],4*(1-.25/128)**128)
        fields[2] = 0
        fields[0] = 10
        bare = World(Config(n=6,rain=0,loss=0),fields=fields).run(3)
        self.assertEqual(bare.fields[2].max(),0)
        self.assertAlmostEqual(bare.fields.sum(),360.)

    def test_subdivision(self):
        coarse = World(Config(n=12,steps=1)).run(1)
        fine = World(Config(n=12)).run(1)
        self.assertEqual(coarse.history[0]['steps'],128)
        np.testing.assert_array_equal(coarse.fields,fine.fields)

    def test_branch_and_resume(self):
        world = World(Config(n=15),seed=1).run(3)
        world.schedule[4] = .6
        clone = world.branch()
        clone.schedule[3] = 0
        self.assertNotIn(3,world.schedule)
        with tempfile.TemporaryDirectory() as d:
            file = Path(d)/'checkpoint'
            world.save(file)
            other = World.load(file)
        world.run(5)
        other.run(5)
        clone.run(5)
        np.testing.assert_array_equal(world.fields,other.fields)
        self.assertEqual(world.history,other.history)
        self.assertEqual(world.rng.random(),other.rng.random())
        self.assertFalse(np.array_equal(world.fields,clone.fields))
        self.assertLess(max(abs(r['water_error']) for r in world.history),1e-10)

    def test_reject(self):
        for bad in (dict(h=0),dict(k1=0),dict(n=2),dict(rain=-1),dict(alpha=np.nan)):
            with self.assertRaises(ValueError):
                Config(**bad)
        with self.assertRaises(ValueError):
            World(Config(n=8)).branch(n=7)
        with self.assertRaises(ValueError):
            integrate(np.zeros((3,2,2)),Config(),0.,1)

    def test_render_is_observational(self):
        from landscape.view import png, COLORS
        a = World(Config(n=12)).run(2)
        b = a.branch()
        png(a.fields[2],0,8,COLORS[0])
        np.testing.assert_array_equal(a.run(3).fields,b.run(3).fields)
        self.assertEqual(a.history,b.history)
