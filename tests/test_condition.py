import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from landscape.condition_trials import restriction
from landscape.foraging import Movement
from landscape.grazing import Grazer, GrazingTrial, Physiology
from landscape.integrated import Integrated


class ConditionTests(unittest.TestCase):
    def test_fasting(self):
        rows = list(restriction(.1,0.,recovery=0))
        self.assertEqual(rows[0]['body_kg'],185.)
        self.assertAlmostEqual(rows[1]['body_kg'],185.-16.675/26.36)
        self.assertEqual(rows[-1]['condition'],0.)
        self.assertAlmostEqual(rows[-1]['body_kg'],166.5)
        self.assertAlmostEqual(sum(r['unmet_mj'] for r in rows),28.5*33.35-18.5*26.36)

    def test_recovery(self):
        rows = list(restriction(.1,.5))
        self.assertAlmostEqual(rows[29]['tissue_mj'],18.5*26.36-13.5*33.35)
        self.assertEqual(rows[30]['rebuilt_mj'],0.)
        for r in rows[30:]:
            self.assertAlmostEqual(r['rebuilt_mj'],.7*(r['rebuilt_mj']+r['heat_mj']))
        self.assertAlmostEqual(rows[-1]['condition'],1.)

    def test_travel_and_replay(self):
        w = Integrated(n=12,strategies=('fast','saver'),movement='both')
        w.configure(dict(weather='seasonal'))
        w.plants[0,:,5,5] = 0.
        a = Grazer('a',5,5,0.,Physiology(tissue_fraction=.1))
        t = GrazingTrial(w,[a],movement=Movement('directed',exploration=0.))
        t.run(1)
        self.assertGreater(t.history[0]['travel_tissue_mj'],0.)
        self.assertAlmostEqual(t.history[0]['travel_mj'],t.animals[0].tissue_loss_mj)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'trial.zip'
            t.save(path)
            other = GrazingTrial.load(path)
        self.assertEqual(t.run(10).history,other.run(10).history)

    def test_bounds(self):
        for kwargs in [dict(tissue_fraction=1.),dict(storage_efficiency=1.1),
                       dict(tissue_mj_per_kg=0.)]:
            with self.assertRaises(ValueError):
                Physiology(**kwargs)
        with self.assertRaises(ValueError):
            Grazer('a',5,5,tissue_loss_mj=1.)
