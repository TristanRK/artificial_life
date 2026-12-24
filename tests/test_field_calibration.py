from csv import DictReader
from pathlib import Path
from unittest import TestCase

from landscape.density import TRAITS
from landscape.field_calibration import HATFIELD_KG_HA, SHEPSTONE, comparisons, harvest_mae
from landscape.foraging import Movement
from landscape.grazing import (
    BREEDING_DAYS, GROWTH_MJ_PER_KG, JUVENILE_APPETITE, MAX_GROWTH_KG,
    NEWBORN_SCALE, Physiology,
)
from landscape.hatfield import YIELDS


CSV = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/field_calibration.csv'


class FieldCalibrationTests(TestCase):
    def test_kept_defaults_remain_unchanged(self):
        traits = Physiology()
        self.assertEqual(traits.body_kg, 185.)
        self.assertEqual(traits.maintenance_mj, 33.35)
        self.assertEqual(traits.max_fraction, .028)
        self.assertEqual(traits.digestibility, .51)
        self.assertEqual(traits.tissue_mj_per_kg, 26.36)
        self.assertEqual(traits.storage_efficiency, .7)
        self.assertEqual(GROWTH_MJ_PER_KG, 12.)
        self.assertEqual(JUVENILE_APPETITE, 1.4)
        self.assertEqual(MAX_GROWTH_KG, .5)
        self.assertEqual(NEWBORN_SCALE, .2)
        self.assertEqual(BREEDING_DAYS, 60)
        self.assertEqual(Movement().travel_m, 16.)
        self.assertEqual(Movement().vision_m, 16.)
        self.assertEqual(TRAITS['fast'], (.8, .85, .15, 3., .060, .12))
        self.assertEqual(TRAITS['saver'], (.6, .35, .65, 2.5, .009, .32))

    def test_stocking_female_row_matches_the_reference_grazer(self):
        traits = Physiology()
        self.assertEqual(traits.body_kg, SHEPSTONE['body_kg'])
        self.assertEqual(traits.maintenance_mj, SHEPSTONE['maintenance_mj'])
        self.assertEqual(traits.digestibility, SHEPSTONE['digestibility_pct'] / 100)
        self.assertAlmostEqual(traits.body_kg * SHEPSTONE['intake_pct'] / 100, 4.4215)
        rows = {row['parameter']: row for row in comparisons()}
        self.assertEqual(rows['body_kg']['outcome'], 'match')
        self.assertEqual(rows['maintenance_mj']['outcome'], 'match')
        self.assertEqual(rows['reference_intake_pct']['outcome'], 'match')
        self.assertEqual(rows['digestibility']['outcome'], 'match')

    def test_hatfield_table_matches_the_stored_harvests(self):
        self.assertEqual(YIELDS, HATFIELD_KG_HA)
        scores = harvest_mae('hatfield_comparison.csv')
        self.assertEqual(round(scores[('native',)], 1), 58.9)
        self.assertEqual(round(scores[('access',)], 1), 56.8)
        rows = {row['parameter']: row for row in comparisons()}
        self.assertEqual(rows['hatfield_harvest_mae_current']['outcome'], 'mismatch')
        self.assertEqual(rows['newborn_kg']['outcome'], 'mismatch')
        self.assertEqual(rows['growth_cap_kg']['outcome'], 'mismatch')
        self.assertEqual(rows['starvation_days']['outcome'], 'missing_field')
        self.assertEqual(rows['tissue_mj_per_kg']['outcome'], 'missing_source')

    def test_published_calibration_table_matches_the_module(self):
        with CSV.open() as handle:
            published = list(DictReader(handle))
        generated = comparisons()
        self.assertEqual(len(published), len(generated))
        for expected, row in zip(published, generated):
            self.assertEqual(expected['parameter'], row['parameter'])
            self.assertEqual(expected['outcome'], row['outcome'])
            self.assertEqual(expected['source'], row['source'])
