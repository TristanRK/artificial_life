from csv import DictReader
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZIP_DEFLATED, ZipFile
import json

from landscape.grazing import MAX_GROWTH_KG, Grazer, GrazingTrial, Physiology
from landscape.growth_cap import run
from landscape.integrated import Integrated


CSV = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/multiyear_trials.csv'


class GrowthCapTests(TestCase):
    def test_default_growth_cap_remains_half_a_kilogram(self):
        self.assertEqual(MAX_GROWTH_KG, .5)
        self.assertEqual(Physiology().max_growth_kg, .5)

    def test_default_cap_baseline_matches_multiyear_census(self):
        with CSV.open() as handle:
            published = {
                (int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
                for row in DictReader(handle)
            }
        for row in run((12, 1)):
            if row['max_growth_kg'] != .5:
                continue
            expected = published[row['n'], row['weather'], row['seed'], row['reproduction']]
            self.assertEqual(row['births'], int(expected['births']))
            self.assertEqual(row['deaths'], int(expected['deaths']))
            self.assertEqual(row['matured'], int(expected['matured']))
            self.assertEqual(row['survivors'], int(expected['survivors']))
            self.assertEqual(str(row['extinction_day']), expected['extinction_day'])

    def test_checkpoint_without_growth_cap_keeps_the_default(self):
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
            self.assertEqual(data['animals'][0]['traits']['max_growth_kg'], .5)
            data['animals'][0]['traits'].pop('max_growth_kg')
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
        self.assertEqual(restored.animals[0].traits.max_growth_kg, .5)
        self.assertEqual(trial.run(5).history, restored.run(5).history)
