from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import json

import numpy as np

from lab.ecosystem import EcosystemLab
from landscape.grazing import GrazingTrial
from landscape.multiyear_trials import census, run
from landscape.scenario import PRESET, build, scenario


FIXTURE = Path(__file__).resolve().parents[1] / 'tests/fixtures/lab_0_1.json'


def plant_digest(world):
    return sha256(np.ascontiguousarray(world.plants).tobytes()).hexdigest()


class ScenarioTests(TestCase):
    def test_constructor_records_lifecycle_configuration(self):
        spec = scenario()
        trial, control, config = build(spec)
        self.assertEqual(config['version'], 'lifecycle-0.2-a1')
        self.assertEqual(config['entry_day'], 60)
        self.assertEqual(config['terrain_seed'], 0)
        self.assertEqual(config['decision_rng'], 100)
        self.assertEqual(config['placement_rng'], 200)
        self.assertTrue(config['dispersal_during_warmup'])
        self.assertEqual(config['cell_m2'], 64.)
        self.assertEqual(trial.world.day, 60)
        self.assertEqual(len(trial.animals), 4)
        self.assertEqual(trial.world.movement, 'both')
        self.assertEqual(control.day, 60)
        np.testing.assert_array_equal(trial.world.plants, control.plants)

    def test_baseline_census_block_matches_published_file(self):
        published = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/multiyear_trials.csv'
        import csv
        with published.open() as handle:
            rows = {(int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
                    for row in csv.DictReader(handle)}
        for row in run((12, 0)):
            expected = rows[row['n'], row['weather'], row['seed'], row['reproduction']]
            for key in ('births', 'deaths', 'matured', 'peak', 'survivors', 'juveniles',
                        'second_generation_births'):
                self.assertEqual(row[key], int(expected[key]))
            self.assertEqual(str(row['extinction_day']), expected['extinction_day'])

    def test_save_branch_and_rng_continuation(self):
        trial, _, _ = build(scenario(reproduction=False))
        trial.record_ledger = True
        trial.run(8)
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'trial.zip'
            trial.save(path)
            loaded = GrazingTrial.load(path)
        branched = trial.branch()
        trial.run(5)
        loaded.run(5)
        branched.run(5)
        self.assertEqual(plant_digest(trial.world), plant_digest(loaded.world))
        self.assertEqual(plant_digest(trial.world), plant_digest(branched.world))
        self.assertEqual([asdict_animal(animal) for animal in trial.animals],
                         [asdict_animal(animal) for animal in loaded.animals])
        self.assertEqual(trial.rng.bit_generator.state, loaded.rng.bit_generator.state)
        self.assertEqual(trial.rng.bit_generator.state, branched.rng.bit_generator.state)
        self.assertEqual(census(trial, ['0', '1', '2', '3']), census(loaded, ['0', '1', '2', '3']))

    def test_ledger_closes_removals(self):
        trial, _, _ = build(scenario())
        trial.record_ledger = True
        trial.run(31)
        self.assertEqual(len(trial.ledger), 31)
        self.assertTrue(any(abs(row['dispersal_kg']) > 1e-9 for row in trial.ledger))
        for row in trial.ledger:
            self.assertAlmostEqual(row['removal_closure_kg'], 0., places=8)
            self.assertAlmostEqual(row['mass_closure_kg'], 0., places=8)
            self.assertAlmostEqual(row['shoot_closure_kg'], 0., places=8)
            self.assertAlmostEqual(row['net_edible_change_kg'],
                                   row['next_dawn_edible_kg'] - row['dawn_edible_kg'])
            self.assertIn('gross_production_kg', row)
            self.assertIn('allocation_kg', row)
            self.assertIn('senescence_kg', row)

    def test_lab_preset_matches_constructor_and_replays(self):
        lab = EcosystemLab()
        expected, _, config = build(scenario())
        frame = lab.handle(dict(op='preset', name=PRESET, seed=0, n=12, placement=0))
        self.assertEqual(frame['scenario'], config)
        self.assertEqual(frame['day'], 60)
        self.assertEqual(len(frame['active']['grazers']), 4)
        self.assertEqual(frame['control']['grazers'], [])
        np.testing.assert_array_equal(lab.world.plants, expected.world.plants)
        self.assertEqual([animal.name for animal in lab.active_trial.animals],
                         [animal.name for animal in expected.animals])
        with TemporaryDirectory() as folder:
            patcher = mock.patch('lab.ecosystem.SAVES', Path(folder))
            patcher.start()
            self.addCleanup(patcher.stop)
            saved = lab.handle(dict(op='save'))['saves'][0]
            later = lab.handle(dict(op='advance', days=6))
            lab.handle(dict(op='reset', seed=0, n=12, day=120))
            lab.handle(dict(op='load', name=saved))
            self.assertEqual(later, lab.handle(dict(op='advance', days=6)))

    def test_default_lab_reset_matches_0_1_fixture(self):
        expected = json.loads(FIXTURE.read_text())
        lab = EcosystemLab()
        frame = lab.frame()
        self.assertEqual(frame['day'], expected['day'])
        self.assertEqual(frame['n'], expected['n'])
        self.assertEqual(frame['seed'], expected['seed'])
        self.assertNotIn('scenario', frame)
        self.assertEqual(plant_digest(lab.world), expected['plants'])
        self.assertAlmostEqual(frame['active']['biomass'], expected['biomass'])
        self.assertEqual(lab.world.movement, expected['movement'])
        released = lab.handle(dict(op='release_grazers', count=4))
        self.assertEqual(
            [(grazer['name'], grazer['row'], grazer['col']) for grazer in released['active']['grazers']],
            [tuple(item) for item in expected['release']])
        later = lab.handle(dict(op='advance', days=3))
        self.assertEqual(plant_digest(lab.world), expected['plants_after_3'])
        self.assertEqual(
            [(grazer['name'], grazer['row'], grazer['col'], round(grazer['reserve_mj'], 10))
             for grazer in later['active']['grazers']],
            [tuple(item) for item in expected['after_3']])


def asdict_animal(animal):
    return (animal.name, animal.row, animal.col, animal.reserve_mj, animal.tissue_loss_mj)
