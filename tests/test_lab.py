from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from lab.server import Lab


class LaboratoryTests(unittest.TestCase):
    def test_intervention_and_replay(self):
        lab = Lab()
        lab.handle(dict(op='branch'))
        initial = lab.world.fields.copy()
        for tool in ('water','clear','plant'):
            lab.handle(dict(op='brush',tool=tool,points=[[0,0],[0,0]],radius=1))
        self.assertEqual(lab.world.fields[2,-1,0],4)
        self.assertAlmostEqual(lab.world.fields[0,-1,0]-initial[0,-1,0],5)
        np.testing.assert_array_equal(lab.control.fields,initial)
        lab.handle(dict(op='settings',values={'rain':0}))
        lab.handle(dict(op='step',days=2))
        with tempfile.TemporaryDirectory() as folder, patch('lab.server.SAVES',Path(folder)):
            name = lab.save()
            restored = Lab()
            restored.load(name)
        self.assertEqual(restored.events,lab.events)
        for item in (lab,restored):
            item.handle(dict(op='step',days=1))
            self.assertEqual(item.control.day,368)
            self.assertEqual(item.world.day,368)
            self.assertEqual(item.world.history[-1]['rain'],0)
            self.assertAlmostEqual(item.control.history[-1]['rain'],1.1)
            self.assertLess(abs(item.world.history[-1]['water_error']),1e-9)
            self.assertLess(abs(item.world.history[-1]['plant_error']),1e-9)
        np.testing.assert_array_equal(restored.world.fields,lab.world.fields)
        np.testing.assert_array_equal(restored.control.fields,lab.control.fields)

    def test_limits(self):
        lab = Lab()
        for command in (dict(op='settings',values={'n':8}),dict(op='step',days=-1),
                        dict(op='load',name='../archive'),dict(op='reset',seed=-1)):
            with self.assertRaises(ValueError):
                lab.handle(command)

    def test_diagnostics_checkpoint_and_disturbance(self):
        lab = Lab()
        lab.handle(dict(op='step',days=1))
        lab.handle(dict(op='pin'))
        ref = lab.world.fields[2].copy()
        lab.handle(dict(op='settings',values={'variation':.8}))
        lab.handle(dict(op='drought',days=2))
        lab.handle(dict(op='step',days=1))
        np.testing.assert_array_equal(lab.delta,lab.world.fields[2]-ref)
        with tempfile.TemporaryDirectory() as folder, patch('lab.server.SAVES',Path(folder)):
            saved = lab.save()
            clone = Lab()
            clone.load(saved)
        for session in (lab,clone):
            np.testing.assert_array_equal(session.reference,ref)
            self.assertEqual(session.ref_day,366)
            np.testing.assert_array_equal(session.delta,lab.delta)
        for session in (lab,clone):
            session.handle(dict(op='disturb',radius=5,count=4,fraction=.7))
            self.assertLess(session.world.external[1],0)
            session.handle(dict(op='step',days=2))
            self.assertEqual(session.world.history[-2]['rain'],0)
            self.assertAlmostEqual(session.world.history[-1]['rain'],1.1)
            self.assertLess(abs(session.world.history[-1]['water_error']),1e-9)
        np.testing.assert_array_equal(lab.world.fields,clone.world.fields)

    def test_variable_rain(self):
        from landscape import World, Config
        cfg = Config(n=20,rain=1.,alpha=0,surface=0)
        uniform = World(cfg)
        patchy = uniform.branch(variation=.9)
        uniform.run(1)
        patchy.run(1)
        self.assertGreater(patchy.fields[0].std(),.1)
        self.assertAlmostEqual(patchy.fields[0].mean(),uniform.fields[0].mean())
