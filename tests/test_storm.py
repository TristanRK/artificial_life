import unittest
import numpy as np

from landscape.hydrology import Catchment, Sheet
from landscape.spatial_check import valley
from landscape.storm import DAY, Storm, infiltrate
from landscape.storm_check import runon


class StormTests(unittest.TestCase):
    def test_calendar_and_rate(self):
        for args in [(0,), (DAY+1,), (1, -1), (3600, DAY-1), (1, 0, 0)]:
            with self.assertRaises(ValueError):
                Storm(*args)
        self.assertEqual(Storm(1800).depth(40), 20)
        w = valley(12)
        for sheet in (None, Sheet(seconds=1), Sheet(relaxation=.001)):
            with self.assertRaises(ValueError):
                w.step(20, sheet=sheet, storm=Storm(3600))
        self.assertEqual(w.day, 0)

    def test_delayed_pulse_and_carryover(self):
        w = Catchment('flat', n=4, soil=2)
        w.configure(dict(boundary='closed', demand=0))
        trace = []
        storm = Storm(123, start=DAY-123, interval=37)
        w.step(20, storm=storm, sheet=Sheet(), record=trace)
        self.assertEqual(trace[0]['second'], DAY-123)
        self.assertEqual(trace[0]['ponded'], 0)
        self.assertEqual(trace[-1]['second'], DAY)
        np.testing.assert_allclose(w.entry, 10*123/DAY)
        np.testing.assert_allclose(w.surface, 20-w.entry)
        w.step(storm=Storm(60, interval=600), sheet=Sheet())
        np.testing.assert_allclose(w.entry, 10)
        np.testing.assert_allclose(w.surface, 10-10*123/DAY)
        self.assertAlmostEqual(w.residual(), 0)

    def test_routing_receives_unused_capacity(self):
        coarse, fine = runon(60), runon(15)
        self.assertGreater(fine['downstream'], .1)
        self.assertLess(abs(fine['downstream']-coarse['downstream']), .01)
        self.assertAlmostEqual(fine['residual'], 0)

    def test_capacity_is_never_double_counted(self):
        z = np.zeros((5,5))
        initial = z.copy()
        initial[2,2] = 100
        remaining, entry, _, export, _ = infiltrate(
            z, initial, 2., np.full_like(z, 3.), 'closed', 0., Sheet(), Storm(300, interval=300))
        self.assertTrue((entry <= 3+1e-10).all())
        self.assertAlmostEqual((remaining+entry).mean(), 6.)
        self.assertEqual(export, 0)

    def test_paired_vegetation(self):
        cases = []
        for hours in (1, 12):
            w = valley(12)
            w.configure(dict(weather='manual'))
            w.step(20, storm=Storm(hours*3600), sheet=Sheet(cell_m=8))
            self.assertEqual(w.ledger['rain'], 20)
            self.assertAlmostEqual(w.residual(), 0)
            self.assertLess(w.history[-1]['mass_error'], 1e-8)
            cases.append(w)
        self.assertGreater(cases[0].ledger['export'], cases[1].ledger['export'])
        self.assertGreater(cases[0].history[-1]['peak_mm_h'], cases[1].history[-1]['peak_mm_h'])

    def test_entry_multiplier_and_drought(self):
        w = Catchment('flat', n=4, soil=2)
        w.configure(dict(weather='manual', rain=10, boundary='closed'))
        w.dry_until = 1
        w.step(20, storm=Storm(3600, entry_scale=0), sheet=Sheet())
        np.testing.assert_allclose(w.entry, 0)
        np.testing.assert_allclose(w.surface, 20)
        self.assertEqual(w.history[-1]['withheld'], 10)
        w.step(storm=Storm(3600, entry_scale=4), sheet=Sheet())
        np.testing.assert_allclose(w.entry, 30)
        self.assertAlmostEqual(w.residual(), 0)
        with self.assertRaises(ValueError):
            Storm(60, entry_scale=-1)

    def test_all_infiltrates(self):
        w = Catchment(n=6)
        w.step(1, storm=Storm(DAY), sheet=Sheet())
        np.testing.assert_allclose(w.entry, 1)
        self.assertEqual(w.ledger['export'], 0)
        self.assertAlmostEqual(w.residual(), 0)
