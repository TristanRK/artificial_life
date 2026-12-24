from csv import DictReader
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
import json

from landscape.grazing import Grazer, GrazingTrial, Physiology
from landscape.integrated import Integrated
from landscape.residual_biomass import run


CSV = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/multiyear_trials.csv'


class ResidualBiomassTests(TestCase):
    def test_default_residual_remains_ten_grams(self):
        world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
        world.configure(dict(weather='seasonal'))
        trial = GrazingTrial(world, [])
        self.assertEqual(trial.residual, 10.)

    def test_default_floor_baseline_matches_multiyear_census(self):
        with CSV.open() as handle:
            published = {
                (int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
                for row in DictReader(handle)
            }
        for row in run((12, 1)):
            if row['residual'] != 10.:
                continue
            expected = published[row['n'], row['weather'], row['seed'], row['reproduction']]
            self.assertEqual(row['births'], int(expected['births']))
            self.assertEqual(row['deaths'], int(expected['deaths']))
            self.assertEqual(row['matured'], int(expected['matured']))
            self.assertEqual(row['survivors'], int(expected['survivors']))
            self.assertEqual(str(row['extinction_day']), expected['extinction_day'])

    def test_checkpoint_keeps_the_saved_residual(self):
        world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
        world.configure(dict(weather='seasonal'))
        traits = Physiology(tissue_fraction=.1)
        trial = GrazingTrial(world, [Grazer('a', 5, 5, traits.capacity_mj, traits)], residual=10.)
        trial.run(3)
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'trial.zip'
            trial.save(path)
            with ZipFile(path) as archive:
                data = json.loads(archive.read('grazing.json'))
            self.assertEqual(data['residual'], 10.)
            restored = GrazingTrial.load(path)
        self.assertEqual(restored.residual, 10.)
        self.assertEqual(trial.run(5).history, restored.run(5).history)
