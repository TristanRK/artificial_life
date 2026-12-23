from unittest import TestCase

from landscape.juvenile_diagnosis import run


class JuvenileDiagnosisTests(TestCase):
    def test_long_lived_juvenile_still_misses_nearby_meals(self):
        rows = [row for row in run((24, 0)) if row['seed'] == 1]
        survivor = next(row for row in rows if row['name'] == 'birth-5')
        self.assertEqual(survivor['birth_day'], 225)
        self.assertEqual(survivor['death_day'], 713)
        self.assertGreater(survivor['lifespan_days'], 347)
        self.assertLess(survivor['growth_kg'], 148.)
        self.assertEqual(survivor['recovered_90'], 0)
        self.assertGreater(survivor['nearest_meal_m'], 16.)
        self.assertEqual(survivor['meal_within_16m'], 0)
