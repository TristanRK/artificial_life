"""Controlled daily rations, independent of regrowth and competition."""
from .grazing import CELL_M2, Grazer, Physiology, feed
from .integrated import Integrated
from .spatial_check import write


def restriction(fraction, ration, days=30, recovery=160):
    world = Integrated(n=12,strategies=('fast','saver'),movement='both')
    traits = Physiology(tissue_fraction=fraction)
    animal = Grazer('a',5,5,traits=traits)
    for day in range(1,days+recovery+1):
        offered = ration*traits.maintenance_mj/traits.yield_mj if day<=days else 6.
        world.plants[0,:,5,5] = (10.+offered*1000/CELL_M2)/2
        [animal],[record] = feed(world,[animal])
        yield dict(fraction=fraction,ration=ration,day=day,
                   **{k:record[k] for k in ('intake_kg','reserve_mj','tissue_mj',
                      'condition','body_kg','unmet_mj','rebuilt_mj','heat_mj')})


if __name__=='__main__':
    write('condition.csv',[row for f in (0.,.05,.1,.15) for r in (0.,.5,1.)
                           for row in restriction(f,r)])
