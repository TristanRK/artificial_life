from csv import DictReader
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import json

import numpy as np

from landscape.density import TRAITS
from landscape.grazing import BREEDING_DAYS, Grazer, GrazingTrial, Physiology
from landscape.integrated import Integrated
from landscape.plant_rates import run


CSV = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/multiyear_trials.csv'


class PlantRateTests(TestCase):
    def test_default_plant_rates_remain_unchanged(self):
        self.assertEqual(TRAITS['fast'], (.8, .85, .15, 3., .060, .12))
        self.assertEqual(TRAITS['saver'], (.6, .35, .65, 2.5, .009, .32))
        self.assertEqual(BREEDING_DAYS, 60)
        self.assertEqual(Physiology().tissue_mj_per_kg, 26.36)
        self.assertEqual(Physiology().storage_efficiency, .7)
        world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
        self.assertEqual(world.shoot_growth, 1.)
        self.assertEqual(world.demand_scale, 1.)
        self.assertEqual(world.stress_scale, 1.)
        self.assertEqual(world.storage_scale, 1.)

    def test_default_rate_baseline_matches_multiyear_census(self):
        with CSV.open() as handle:
            published = {
                (int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
                for row in DictReader(handle)
            }
        for row in run((12, 1)):
            if row['scale'] != 1.:
                continue
            expected = published[row['n'], row['weather'], row['seed'], row['reproduction']]
            self.assertEqual(row['births'], int(expected['births']))
            self.assertEqual(row['deaths'], int(expected['deaths']))
            self.assertEqual(row['matured'], int(expected['matured']))
            self.assertEqual(row['survivors'], int(expected['survivors']))
            self.assertEqual(str(row['extinction_day']), expected['extinction_day'])

    def test_checkpoint_without_plant_rate_scales_keeps_the_defaults(self):
        world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
        world.configure(dict(weather='seasonal'))
        traits = Physiology(tissue_fraction=.1)
        trial = GrazingTrial(world, [Grazer('a', 5, 5, traits.capacity_mj, traits)])
        trial.run(3)
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'world.npz'
            trial.world.save(path)
            with np.load(path, allow_pickle=False) as data:
                meta = json.loads(str(data['metadata']))
                arrays = {key: data[key] for key in data.files if key not in ('revision', 'metadata')}
                revision = data['revision']
            self.assertEqual(meta['demand_scale'], 1.)
            self.assertEqual(meta['stress_scale'], 1.)
            self.assertEqual(meta['storage_scale'], 1.)
            meta.pop('demand_scale')
            meta.pop('stress_scale')
            meta.pop('storage_scale')
            stripped = Path(folder) / 'legacy.npz'
            np.savez_compressed(stripped, revision=revision,
                                metadata=json.dumps(meta, allow_nan=False), **arrays)
            restored = Integrated.load(stripped)
        self.assertEqual(restored.demand_scale, 1.)
        self.assertEqual(restored.stress_scale, 1.)
        self.assertEqual(restored.storage_scale, 1.)
        self.assertEqual(trial.world.run(5).history, restored.run(5).history)

    def test_bare_world_does_not_gain_plant_rate_scales(self):
        world = Integrated(n=6, planted=False)
        self.assertFalse(hasattr(world, 'demand_scale'))
        self.assertFalse(hasattr(world, 'stress_scale'))
        self.assertFalse(hasattr(world, 'storage_scale'))
