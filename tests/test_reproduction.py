from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from landscape.reproduction_trials import rich_control


class ReproductionTests(TestCase):
    def test_birth_energy_and_checkpoint(self):
        trial = rich_control(60)
        self.assertEqual([birth['day'] for birth in trial.births],[60])
        parent = next(a for a in trial.animals if a.name=='adult')
        child = next(a for a in trial.animals if a.name=='birth-1')
        before_birth = next(r['reserve_mj'] for r in trial.history
                            if r['day']==60 and r['name']=='adult')
        self.assertAlmostEqual(before_birth-parent.reserve_mj,child.reserve_mj+child.tissue_mj)
        self.assertAlmostEqual(trial.births[-1]['energy_mj'],child.reserve_mj+child.tissue_mj)
        self.assertTrue(child.juvenile)
        self.assertLess(child.mass_kg,parent.mass_kg)
        self.assertEqual(trial.population[-1],(60,2))
        with TemporaryDirectory() as folder:
            path = Path(folder)/'births.zip'
            trial.save(path)
            restored = trial.load(path)
        for branch in (trial,restored):
            for _ in range(85):
                branch.world.plants[0,0,5,5] = 500.
                branch.run(1)
        self.assertEqual(trial.animals,restored.animals)
        self.assertEqual(trial.births,restored.births)
        self.assertEqual(trial.population,restored.population)
        self.assertEqual(len(trial.births),2)
