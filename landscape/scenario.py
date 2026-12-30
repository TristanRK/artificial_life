"""Versioned lifecycle scenario shared by the CLI and the lab preset."""
from dataclasses import asdict, dataclass

import numpy as np

from .annual_grazing import ENTRY_DAY
from .foraging import CELL_M, Movement
from .forage_access import MEAL_KG
from .grazing import BREEDING_DAYS, NEWBORN_SCALE, Grazer, GrazingTrial, Physiology
from .integrated import Integrated

SCENARIO_VERSION = 'lifecycle-0.2-a1'
PRESET = 'lifecycle-0.2'
CELL_M2 = CELL_M ** 2
WIDTH_M = 96.


@dataclass(frozen=True)
class Scenario:
    version: str = SCENARIO_VERSION
    preset: str = PRESET
    n: int = 12
    weather_seed: int = 0
    terrain_seed: int = 0
    placement_seed: int = 0
    decision_seed: int = 100
    entry_day: int = ENTRY_DAY
    founders: int = 4
    dispersal_during_warmup: bool = True
    warmup_movement: str = 'both'
    cell_m: float = CELL_M
    width_m: float = WIDTH_M
    residual_g_m2: float = 10.
    starvation_days: int = 14
    reproduction: bool = False
    tissue_fraction: float = .1
    shoot_growth: float = 1.
    travel_m: float = 16.
    vision_m: float = 16.
    breeding_days: int = BREEDING_DAYS
    newborn_scale: float = NEWBORN_SCALE

    @property
    def cell_m2(self):
        return self.cell_m ** 2

    @property
    def area_ha(self):
        return self.n * self.n * self.cell_m2 / 10000

    def config(self):
        values = asdict(self)
        values.update(
            cell_m2=self.cell_m2,
            area_ha=self.area_ha,
            placement_rng=200 + self.placement_seed,
            decision_rng=self.decision_seed + self.placement_seed,
            demand_kg=self.founders * MEAL_KG,
            density_per_ha=self.founders / self.area_ha,
            units=dict(length='m', area='m2', mass='kg', shoot_density='g/m2',
                       energy='MJ', time='day'),
            rules=dict(feeding='one bout before the plant update',
                       movement='directed', starvation='unpaid days at the tissue floor',
                       reproduction='optional experimental births'),
        )
        return values


def scenario(n=12, weather_seed=0, placement_seed=0, reproduction=False, shoot_growth=1.,
             founders=4):
    if n not in (12, 24) or placement_seed not in (0, 1) or weather_seed not in range(6):
        raise ValueError('Lifecycle scenario uses widths 12 or 24, weather 0–5 and placement seeds 0–1')
    if (n, founders) not in ((12, 1), (12, 4), (24, 1), (24, 4), (24, 16)):
        raise ValueError('Founder count must be 1 or 4, or 16 on the 192 m square')
    return Scenario(n=n, weather_seed=weather_seed, placement_seed=placement_seed,
                    decision_seed=100, reproduction=reproduction, shoot_growth=shoot_growth,
                    width_m=n * CELL_M, founders=founders)


def build(spec):
    """Return the grazed trial, an ungrazed branch and the recorded configuration."""
    world = Integrated(n=spec.n, seed=spec.terrain_seed, strategies=('fast', 'saver'),
                       movement='both' if spec.dispersal_during_warmup else 'off')
    world.configure(dict(weather='seasonal', climate_seed=spec.weather_seed))
    world.shoot_growth = spec.shoot_growth
    world.run(spec.entry_day)
    traits = Physiology(tissue_fraction=spec.tissue_fraction)
    cells = np.random.default_rng(200 + spec.placement_seed).choice(
        spec.n * spec.n, 12 if spec.n == 12 else 16, replace=False)
    founders = [str(i) for i in range(spec.founders)]
    animals = [Grazer(name, *divmod(int(cell), spec.n), traits.capacity_mj, traits)
               for name, cell in zip(founders, cells[:spec.founders])]
    trial = GrazingTrial(world.branch(), animals, residual=spec.residual_g_m2,
                         seed=spec.decision_seed + spec.placement_seed,
                         movement=Movement('directed', vision_m=spec.vision_m,
                                           travel_m=spec.travel_m),
                         starvation_days=spec.starvation_days,
                         reproduction=spec.reproduction,
                         newborn_scale=spec.newborn_scale,
                         breeding_days=spec.breeding_days)
    trial.scenario = spec.config()
    control = world.branch()
    return trial, control, spec.config()


if __name__ == '__main__':
    trial, _, config = build(scenario())
    print(config['version'], 'day', trial.world.day, 'grazers', len(trial.animals),
          'area_ha', config['area_ha'])
