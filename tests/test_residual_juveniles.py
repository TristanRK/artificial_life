from unittest import TestCase

from landscape.grazing import GrazingTrial
from landscape.integrated import Integrated
from landscape.residual_juveniles import FLOOR, run


class ResidualJuvenileTests(TestCase):
    def test_default_residual_remains_ten_grams(self):
        world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
        world.configure(dict(weather='seasonal'))
        trial = GrazingTrial(world, [])
        self.assertEqual(trial.residual, 10.)
        self.assertEqual(FLOOR, 20.)

    def test_three_juveniles_starve_after_unreachable_meals(self):
        rows = run()
        self.assertEqual(len(rows), 3)
        self.assertEqual([row['death_day'] for row in rows], [681, 704, 691])
        for row in rows:
            self.assertEqual(row['born'], 1)
            self.assertEqual(row['herd_425'], 1)
            self.assertEqual(row['death_cause'], 'starvation')
            self.assertEqual(row['matured'], 0)
            self.assertGreater(row['lifespan_days'], 347)
            self.assertLess(row['peak_ref_kg'], 185.)
            self.assertEqual(row['dry1_unmet_days'], 0)
            self.assertGreater(row['first_floor_day'], 425)
            self.assertGreater(row['floor_nearest_m'], 16.)
            self.assertEqual(row['window_meals_within_16m'], 0)
            self.assertEqual(row['recovered_90'], 0)
            self.assertEqual(row['end_tissue_mj'], 0.)
            self.assertEqual(row['end_reserve_mj'], 0.)
        self.assertEqual(rows[0]['matched_10_death_day'], 310)
        self.assertEqual(rows[1]['matched_10_death_day'], 308)
        self.assertEqual(rows[2]['matched_10_born'], 0)
