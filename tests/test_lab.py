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
