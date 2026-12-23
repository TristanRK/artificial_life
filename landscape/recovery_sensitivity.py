"""One-factor sensitivity around the Phase 3D.1 half-maintenance trial."""
from dataclasses import replace
from .grazing import CELL_M2, Grazer, Physiology, feed
from .integrated import Integrated
from .spatial_check import write


def scenario(label, intake=1., restriction_cost=1., efficiency=.7, density=26.36):
    world = Integrated(n=12, strategies=('fast','saver'), movement='both')
    reference = Physiology(tissue_fraction=.1, storage_efficiency=efficiency,
                           tissue_mj_per_kg=density)
    animal = Grazer('a',5,5,traits=reference)
    for day in range(1,396):
        restricted = day <= 30
        traits = replace(reference,
                         max_fraction=reference.max_fraction*(1 if restricted else intake),
                         maintenance_mj=reference.maintenance_mj*(restriction_cost if restricted else 1))
        animal = replace(animal,traits=traits)
        offered = .5*reference.maintenance_mj/reference.yield_mj if restricted else 10.
        world.plants[0,:,5,5] = (10.+offered*1000/CELL_M2)/2
        [animal],_ = feed(world,[animal])
        if day == 30:
            mass_loss = reference.body_kg-animal.mass_kg
        if day > 30 and animal.tissue_loss_mj < 1e-8 and animal.reserve_mj >= traits.capacity_mj-1e-8:
            break
    return dict(scenario=label,loss_kg=mass_loss,
                recovery_days=day-30 if animal.tissue_loss_mj<1e-8 and animal.reserve_mj>=traits.capacity_mj-1e-8 else None)


if __name__=='__main__':
    cases = {'baseline':{},'intake_plus_10':dict(intake=1.1),'intake_plus_20':dict(intake=1.2),
             'restriction_cost_minus_10':dict(restriction_cost=.9),
             'storage_60':dict(efficiency=.6),'storage_80':dict(efficiency=.8),
             'tissue_22':dict(density=22.),'tissue_30':dict(density=30.)}
    write('recovery_sensitivity.csv',[scenario(label,**params) for label,params in cases.items()])
