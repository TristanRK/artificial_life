"""Same-day allocation diagnostics for the default, uncompensated uptake rule."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .plants import ROOTS, cover
from .variability import scenario, association, field_groups, write


def denied(remaining, actual, requests):
    """Unclaimed supply plus both withdrawals reconstructs pre-allocation water."""
    supply = remaining + actual.sum(axis=0)
    return np.maximum(0, np.minimum(supply,requests)-actual)


def run(job):
    soil,seed = job
    w,settings = scenario(soil,seed,0,association(field_groups()))
    rows = []
    for year in range(1,11):
        totals = np.zeros((3,2,12,12))
        for _ in range(365):
            prior = w.plants
            observed = []
            w.step(**settings,water_observer=lambda *args:observed.extend(args))
            evap,top,bottom = observed
            demand = w.history[-1]['demand']
            shoot = prior[0]
            requests = .8*demand*cover(prior)*shoot/np.maximum(shoot.sum(axis=0),1e-30)
            totals[0] += top+bottom
            totals[1] += denied(w.upper,top,requests*ROOTS)+denied(w.lower,bottom,requests*(1-ROOTS))
            # For each beneficiary, omit only the other group's evaporation shield.
            solo_potential = demand*(1-.8*(1-np.exp(-shoot/100)))
            available = w.upper+top.sum(axis=0)+evap
            totals[2] += np.maximum(0,np.minimum(available,solo_potential)-evap)
        for texture in range(3):
            for group,label in enumerate(('shallow','deep')):
                uptake,shortfall,saved = totals[:,group,w.soil==texture].mean(axis=1)
                rows.append(dict(soil=soil,seed=seed,year=year,texture=texture,group=label,
                                 uptake=uptake,denied=shortfall,evap_saved=saved))
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = [(soil,seed) for seed in range(3) for soil in ('flat','patch')]
        write('water_sharing.csv',[r for rows in pool.map(run,jobs) for r in rows])
