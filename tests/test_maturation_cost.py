from csv import DictReader
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZIP_DEFLATED, ZipFile
import json

from landscape.grazing import GROWTH_MJ_PER_KG, Grazer, GrazingTrial, Physiology
from landscape.integrated import Integrated
from landscape.maturation_cost import run


CSV = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/multiyear_trials.csv'


class MaturationCostTests(TestCase):
    def test_default_growth_cost_remains_twelve(self):
        self.assertEqual(GROWTH_MJ_PER_KG, 12.)
        self.assertEqual(Physiology().growth_mj_per_kg, 12.)

    def test_twelve_mj_baseline_matches_multiyear_census(self):
        with CSV.open() as handle:
            published = {
                (int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
                for row in DictReader(handle)
            }
        for row in run((12, 1)):
            if row['growth_mj_per_kg'] != 12.:
                continue
            expected = published[row['n'], row['weather'], row['seed'], row['reproduction']]
            self.assertEqual(row['births'], int(expected['births']))
            self.assertEqual(row['deaths'], int(expected['deaths']))
            self.assertEqual(row['matured'], int(expected['matured']))
            self.assertEqual(row['survivors'], int(expected['survivors']))
            self.assertEqual(str(row['extinction_day']), expected['extinction_day'])

    def test_checkpoint_without_growth_cost_keeps_the_default(self):
        world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
        world.configure(dict(weather='seasonal'))
        traits = Physiology(tissue_fraction=.1)
        trial = GrazingTrial(world, [Grazer('a', 5, 5, traits.capacity_mj, traits)])
        trial.run(3)
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'trial.zip'
            trial.save(path)
            with ZipFile(path) as archive:
                data = json.loads(archive.read('grazing.json'))
                world_bytes = archive.read('world.npz')
            self.assertEqual(data['animals'][0]['traits']['growth_mj_per_kg'], 12.)
            data['animals'][0]['traits'].pop('growth_mj_per_kg')
            stripped = Path(folder) / 'legacy.zip'
            with ZipFile(stripped, 'w') as archive:
                archive.writestr('world.npz', world_bytes)
                archive.writestr(
                    'grazing.json',
                    json.dumps(data, allow_nan=False, separators=(',', ':')),
                    compress_type=ZIP_DEFLATED,
                    compresslevel=1,
                )
            restored = GrazingTrial.load(stripped)
        self.assertEqual(restored.animals[0].traits.growth_mj_per_kg, 12.)
        self.assertEqual(trial.run(5).history, restored.run(5).history)
