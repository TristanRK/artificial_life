from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase

import numpy as np

from landscape.foraging import Movement
from landscape.grazing import Grazer, GrazingTrial, Physiology, feed
from landscape.integrated import Integrated
from landscape.scenario import build, scenario


TRAITS = Physiology(tissue_fraction=.1)


def planted(quality=0., policy='directed', vision=16., travel=16., exploration=0.):
    world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal'))
    world.plants[0] = 0.
    movement = Movement(policy, vision_m=vision, travel_m=travel,
                        exploration=exploration, quality=quality)
    return world, movement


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

    def test_full_first_meal_skips_richer_neighbour(self):
        world, movement = planted()
        animal = Grazer('0', 5, 5, TRAITS.capacity_mj, TRAITS)
        world.plants[0, 0, 5, 5] = 200.
        world.plants[0, 0, 5, 6] = 400.
        trial = GrazingTrial(world, [animal], movement=movement, bouts=2)
        trial.run(1)
        record = trial.history[0]
        self.assertGreater(record['bout_intake_kg'], record['request_kg'] - 1e-9)
        self.assertEqual(record['second_distance_m'], 0.)
        self.assertEqual(record['second_intake_kg'], 0.)
        self.assertEqual((record['row'], record['col']), (5, 5))

    def test_equal_second_cells_choose_the_nearer(self):
        world, movement = planted(vision=16.)
        animal = Grazer('0', 5, 5, TRAITS.capacity_mj, TRAITS)
        world.plants[0, 0, 5, 5] = 10. + 4.0 * 1000 / 64
        world.plants[0, 0, 5, 6] = 10. + 1.2 * 1000 / 64
        world.plants[0, 0, 5, 7] = 10. + 1.2 * 1000 / 64
        trial = GrazingTrial(world, [animal], movement=movement, bouts=2)
        trial.run(1)
        record = trial.history[0]
        self.assertAlmostEqual(record['bout_intake_kg'], 4.0, places=6)
        self.assertEqual((record['row'], record['col']), (5, 6))
        self.assertGreater(record['second_distance_m'], 0.)

    def test_directed_search_respects_vision(self):
        world, movement = planted(vision=8., travel=16.)
        animal = Grazer('0', 5, 5, TRAITS.capacity_mj, TRAITS)
        world.plants[0, 0, 5, 7] = 400.
        trial = GrazingTrial(world, [animal], movement=movement, bouts=2)
        trial.run(1)
        record = trial.history[0]
        self.assertEqual(record['intake_kg'], 0.)
        self.assertEqual(record['distance_m'], 0.)

    def test_quality_matches_one_bout_on_a_stationary_meal(self):
        def meal(bouts):
            world, movement = planted(quality=.1, policy='stationary')
            world.plants[0, 0, 5, 5] = 10. + 5.18 * 1000 / 64
            animal = Grazer('a', 5, 5)
            if bouts == 1:
                _, records = feed(world, [animal], movement=movement)
                return records[0]['assimilated_mj']
            trial = GrazingTrial(world, [animal], movement=movement, bouts=2)
            trial.run(1)
            return trial.history[0]['assimilated_mj']
        one = meal(1)
        two = meal(2)
        self.assertAlmostEqual(one, 42.978, places=3)
        self.assertAlmostEqual(two, one, places=6)

    def test_second_leg_tissue_and_exploration_are_recorded(self):
        world, movement = planted(exploration=0.)
        animal = Grazer('0', 5, 5, 0.001, TRAITS)
        world.plants[0, 0, 5, 5] = 10. + 4.0 * 1000 / 64
        world.plants[0, 0, 5, 6] = 10. + 1.2 * 1000 / 64
        trial = GrazingTrial(world, [animal], movement=movement, bouts=2)
        trial.run(1)
        record = trial.history[0]
        self.assertGreater(record['second_distance_m'], 0.)
        self.assertGreater(record['travel_tissue_mj'], 0.)
        self.assertGreaterEqual(record['travel_tissue_mj'], record.get('travel_tissue_mj', 0.))

        world, movement = planted(exploration=1.)
        animal = Grazer('0', 5, 5, TRAITS.capacity_mj, TRAITS)
        world.plants[0, 0, 5, 5] = 10. + 4.0 * 1000 / 64
        world.plants[0, 0, 5, 6] = 10. + 1.2 * 1000 / 64
        trial = GrazingTrial(world, [animal], movement=movement, seed=1, bouts=2)
        trial.run(1)
        self.assertTrue(trial.history[0]['explored'])

    def test_rationing_is_independent_of_input_order(self):
        def bout(order):
            world, movement = planted()
            world.plants[0, :, 4, 4] = 20.
            animals = [Grazer('0', 4, 4, TRAITS.capacity_mj, TRAITS),
                       Grazer('1', 4, 4, TRAITS.capacity_mj, TRAITS)]
            trial = GrazingTrial(world, [animals[i] for i in order], movement=movement, bouts=2)
            trial.run(1)
            return [(record['name'], round(record['intake_kg'], 10)) for record in
                    sorted(trial.history, key=lambda item: item['name'])], world.plants.copy()
        first, plants = bout((0, 1))
        second, other = bout((1, 0))
        self.assertEqual(first, second)
        np.testing.assert_array_equal(plants, other)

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
