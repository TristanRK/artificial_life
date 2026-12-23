from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from landscape.grazing import Grazer, GrazingTrial, Physiology
from landscape.integrated import Integrated


class StarvationTests(TestCase):
    def test_recovery_interrupts_streak_and_checkpoint_replays_death(self):
        world = Integrated(n=12)
        traits = Physiology(tissue_fraction=.1)
        animal = Grazer('a',5,5,0.,traits,tissue_loss_mj=traits.tissue_capacity_mj)
        trial = GrazingTrial(world,[animal],starvation_days=2)
        world.plants.fill(0)
        trial.run(1)
        self.assertEqual(trial.shortfalls,{'a':1})
        world.plants[0,0,5,5] = 150
        trial.run(1)
        self.assertEqual(trial.shortfalls,{'a':0})
        world.plants.fill(0)
        trial.run(1)
        self.assertEqual(trial.shortfalls,{'a':1})
        with TemporaryDirectory() as directory:
            path = Path(directory)/'trial.zip'
            trial.save(path)
            restored = GrazingTrial.load(path)
        for branch in (trial,restored):
            branch.run(1)
            self.assertEqual(branch.animals,[])
            self.assertEqual(branch.deaths[0]['day'],4)
            self.assertEqual(branch.deaths[0]['cause'],'starvation')
        self.assertEqual(trial.deaths,restored.deaths)

    def test_default_keeps_depleted_animal(self):
        world = Integrated(n=12)
        world.plants.fill(0)
        trial = GrazingTrial(world,[Grazer('a',5,5,0.)]).run(16)
        self.assertEqual(len(trial.animals),1)
        self.assertEqual(trial.deaths,[])
