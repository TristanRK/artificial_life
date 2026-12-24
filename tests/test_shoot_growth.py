from csv import DictReader
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import json

import numpy as np

from landscape.density import TRAITS
from landscape.grazing import Grazer, GrazingTrial, Physiology
from landscape.integrated import Integrated
from landscape.shoot_growth import run


CSV = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/multiyear_trials.csv'


class ShootGrowthTests(TestCase):
    def test_default_shoot_growth_rates_remain_unchanged(self):
        self.assertEqual(TRAITS['fast'][3], 3.)
        self.assertEqual(TRAITS['saver'][3], 2.5)
        world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
        self.assertEqual(world.shoot_growth, 1.)

    def test_default_rate_baseline_matches_multiyear_census(self):
        with CSV.open() as handle:
            published = {
                (int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
                for row in DictReader(handle)
            }
        for row in run((12, 1)):
            if row['shoot_growth'] != 1.:
                continue
            expected = published[row['n'], row['weather'], row['seed'], row['reproduction']]
            self.assertEqual(row['births'], int(expected['births']))
            self.assertEqual(row['deaths'], int(expected['deaths']))
            self.assertEqual(row['matured'], int(expected['matured']))
            self.assertEqual(row['survivors'], int(expected['survivors']))
            self.assertEqual(str(row['extinction_day']), expected['extinction_day'])

    def test_checkpoint_without_shoot_growth_keeps_the_default(self):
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
            self.assertEqual(meta['shoot_growth'], 1.)
            meta.pop('shoot_growth')
            stripped = Path(folder) / 'legacy.npz'
            np.savez_compressed(stripped, revision=revision,
                                metadata=json.dumps(meta, allow_nan=False), **arrays)
            restored = Integrated.load(stripped)
        self.assertEqual(restored.shoot_growth, 1.)
        self.assertEqual(trial.world.run(5).history, restored.run(5).history)
