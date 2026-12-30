from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase

import numpy as np

from landscape.foraging import Movement
from landscape.grazing import Grazer, GrazingTrial
from landscape.scenario import build, scenario


class TwoBoutTests(TestCase):
    def test_default_one_bout_matches_published_fixture_path(self):
        trial, _, _ = build(scenario())
        self.assertEqual(trial.bouts, 1)
        trial.run(4)
        self.assertEqual(len(trial.history), 16)
        self.assertTrue(all(record['distance_m'] <= 16 for record in trial.history))

    def test_two_bouts_keep_one_row_and_one_allowance(self):
        trial, _, _ = build(scenario())
        trial.bouts = 2
        allowances = {animal.name: animal.request() for animal in trial.animals}
        trial.run(1)
        self.assertEqual(len(trial.history), 4)
        for record in trial.history:
            self.assertLessEqual(record['intake_kg'], allowances[record['name']] + 1e-9)
            self.assertLessEqual(record['distance_m'], 16 + 1e-9)
            self.assertAlmostEqual(
                record['intake_kg'],
                record['bout_intake_kg'] + record['second_intake_kg'])

    def test_two_bout_replay_and_zero_energy(self):
        trial, _, _ = build(scenario())
        trial.bouts = 2
        trial.animals = [
            Grazer(animal.name, animal.row, animal.col, 0., animal.traits,
                   tissue_loss_mj=animal.traits.tissue_capacity_mj)
            for animal in trial.animals
        ]
        trial.run(1)
        self.assertTrue(all(record['distance_m'] == 0 for record in trial.history))
        trial, _, _ = build(scenario())
        trial.bouts = 2
        trial.run(6)
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'trial.zip'
            trial.save(path)
            loaded = GrazingTrial.load(path)
        self.assertEqual(loaded.bouts, 2)
        trial.run(4)
        loaded.run(4)
        self.assertEqual(trial.history, loaded.history)
        np.testing.assert_array_equal(trial.world.plants, loaded.world.plants)
        self.assertEqual(trial.rng.bit_generator.state, loaded.rng.bit_generator.state)

    def test_travel_buffer_cross_runs(self):
        for buffer in (0., .05):
            trial, _, _ = build(scenario())
            trial.bouts = 2
            trial.movement = Movement('directed', travel_buffer_mj=buffer)
            trial.run(3)
            self.assertEqual(len(trial.history), 12)
