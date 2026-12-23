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

    def test_juvenile_growth_budget_and_second_generation(self):
        trial = rich_control(60)
        child = next(a for a in trial.animals if a.juvenile)
        trial.animals = [child]
        trial.world.plants.fill(0)
        trial.run(1)
        self.assertEqual(trial.animals[0].traits.body_kg,child.traits.body_kg)
        for _ in range(500):
            trial.world.plants[0,0,5,5] = 500.
            trial.run(1)
            if len(trial.births)>1:
                break
        matured = [r for r in trial.history if r.get('matured')]
        self.assertEqual(len(matured),1)
        self.assertEqual(trial.births[-1]['parent'],child.name)
        self.assertGreaterEqual(trial.births[-1]['day']-matured[0]['day'],60)
        growth = [r for r in trial.history if r.get('growth_kg',0)>0]
        self.assertAlmostEqual(sum(r['growth_kg'] for r in growth),148.)
        self.assertAlmostEqual(sum(r['growth_mj'] for r in growth),148.*12.)
