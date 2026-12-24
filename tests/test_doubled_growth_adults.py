from unittest import TestCase

from landscape.density import TRAITS
from landscape.doubled_growth_adults import DEFAULT, SCALE, run
from landscape.grazing import GrazingTrial
from landscape.integrated import Integrated


class DoubledGrowthAdultTests(TestCase):
    def test_default_shoot_growth_rates_remain_unchanged(self):
        self.assertEqual(TRAITS['fast'][3], 3.)
        self.assertEqual(TRAITS['saver'][3], 2.5)
        world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
        world.configure(dict(weather='seasonal'))
        self.assertEqual(world.shoot_growth, 1.)
        self.assertEqual(SCALE, 2.)
        self.assertEqual(DEFAULT, 1.)
        trial = GrazingTrial(world, [])
        self.assertEqual(trial.residual, 10.)

    def test_two_adults_starve_before_a_second_generation_birth(self):
        rows = run()
        self.assertEqual(len(rows), 2)
        self.assertEqual([row['name'] for row in rows], ['birth-3', 'birth-7'])
        self.assertEqual([row['maturation_day'] for row in rows], [639, 692])
        self.assertEqual([row['death_day'] for row in rows], [698, 742])
        self.assertEqual([row['max_breeding_streak'] for row in rows], [12, 10])
        self.assertEqual([row['streak_break_day'] for row in rows], [652, 703])
        self.assertEqual([row['first_floor_day'] for row in rows], [685, 729])
        for row in rows:
            self.assertEqual(row['born'], 1)
            self.assertEqual(row['matured'], 1)
            self.assertEqual(row['herd_at_maturation'], 1)
            self.assertEqual(row['death_cause'], 'starvation')
            self.assertLess(row['max_breeding_streak'], 60)
            self.assertEqual(row['healthy_adult_days'], row['max_breeding_streak'])
            self.assertEqual(row['breeding_recovered'], 0)
            self.assertGreater(row['break_condition'], .99)
            self.assertLess(row['break_reserve_mj'], 75.0375)
            self.assertEqual(row['break_unmet_mj'], 0.)
            self.assertGreater(row['break_nearest_m'], 16.)
            self.assertGreater(row['floor_nearest_m'], 16.)
            self.assertEqual(row['window_meals_within_16m'], 0)
            self.assertEqual(row['recovered_90'], 0)
            self.assertEqual(row['end_tissue_mj'], 0.)
            self.assertEqual(row['end_reserve_mj'], 0.)
            self.assertEqual(row['second_generation_births'], 0)
            self.assertEqual(row['matched_default_born'], 0)
            self.assertEqual(row['matched_default_matured'], 0)
        self.assertEqual(rows[0]['matched_default_extinction_day'], 351)
        self.assertEqual(rows[1]['matched_default_extinction_day'], 287)
