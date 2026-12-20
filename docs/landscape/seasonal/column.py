"""H01 design check. Isolated daily water column, no vegetation growth."""
from dataclasses import dataclass
from pathlib import Path
import csv
import math


@dataclass(frozen=True)
class Soil:
    name: str
    field_capacity: float
    wilting_point: float
    infiltration: float  # synthetic daily limit in mm

    def storage(self, depth):
        return 1000 * depth * (self.field_capacity - self.wilting_point)


SOILS = (Soil('loamy sand', .15, .06, 25), Soil('silt', .32, .15, 15),
         Soil('silty clay', .35, .23, 10))


def forcing(year, events, failed):
    rain = [0.] * 365
    if not (failed and year in (11,12)):
        for j in range(events):
            rain[180*j//events] = 500/events
    return rain


def step(soil, stores, rain, demand, shallow_share=.8):
    """All stores and daily flux amounts in mm, depths in m."""
    u, v = stores
    cap_u, cap_v = soil.storage(.2), soil.storage(.8)
    if not (0 <= u <= cap_u and 0 <= v <= cap_v and rain >= 0 and
            demand >= 0 and 0 <= shallow_share <= 1):
        raise ValueError('Invalid forcing, profile or uptake allocation')
    infiltration = min(rain, soil.infiltration)
    runoff = rain-infiltration
    u += infiltration
    percolation = max(0., u-cap_u)
    u = min(u,cap_u)
    v += percolation
    drainage = max(0.,v-cap_v)
    v = min(v,cap_v)
    evaporation = min(u, .3*demand)
    u -= evaporation
    upper = min(u, .7*demand*shallow_share)
    lower = min(v, .7*demand*(1-shallow_share))
    after = (u-upper,v-lower)
    residual = sum(after)-sum(stores)-rain+runoff+drainage+evaporation+upper+lower
    if abs(residual) > 1e-10:
        raise ArithmeticError(residual)
    return after, dict(rain=rain,infiltration=infiltration,runoff=runoff,
                       percolation=percolation,drainage=drainage,
                       evaporation=evaporation,shallow_use=upper,deep_use=lower)


def experiment():
    for soil in SOILS:
        for events in (50,25):
            for share in (.8,.6):
                for failed in (False,True):
                    stores = (soil.storage(.2)/2,soil.storage(.8)/2)
                    for year in range(1,18):
                        start = sum(stores)
                        totals = {}
                        for day,rain in enumerate(forcing(year,events,failed)):
                            demand = 3+math.cos(2*math.pi*(day-90)/365)
                            stores, flux = step(soil,stores,rain,demand,share)
                            for key,value in flux.items():
                                totals[key] = totals.get(key,0.) + value
                        external = sum(totals[k] for k in ('runoff','drainage','evaporation',
                                                            'shallow_use','deep_use'))
                        residual = sum(stores)-start-totals['rain']+external
                        if abs(residual)>1e-8:
                            raise ArithmeticError(residual)
                        yield dict(soil=soil.name,events=events,share=share,
                                   failed=int(failed),year=year,**totals,
                                   upper=stores[0],lower=stores[1],residual=residual)


if __name__=='__main__':
    rows = list(experiment())
    with Path(__file__).with_name('annual.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
