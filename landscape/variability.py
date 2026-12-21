"""H04b.9 paired soil variation experiments. Run python3 -m landscape.variability."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import numpy as np
from .soil import SoilMap, SoilPhysics
from .spatial_check import valley, write, OUT
from .storm import Storm, Sheet
from .robustness import clustering


def field_groups():
    groups = defaultdict(list)
    with (OUT/'ring_sites.csv').open() as f:
        for r in csv.DictReader(f):
            if r['ring']=='1' and all(r[k] for k in ('density','carbon','mm60')):
                groups[r['site'],r['texture']].append(
                    [float(r['density']),float(r['carbon']),np.log10(float(r['mm60']))])
    return {k:np.asarray(v) for k,v in groups.items() if len(v)>1}


def association(groups):
    x = np.concatenate([v-v.mean(axis=0) for v in groups.values()])
    beta = np.linalg.lstsq(x[:,:2],x[:,2],rcond=None)[0]
    fitted = x[:,:2]@beta
    return dict(tests=len(x), strata=len(groups), density=beta[0], carbon=beta[1],
                r2=1-np.sum((x[:,2]-fitted)**2)/np.sum(x[:,2]**2),
                fitted_sd=fitted.std(), observed_sd=x[:,2].std())


def make_map(soil, mode, seed, stats):
    """Preserve arithmetic mean K within each texture except in interventions."""
    ratio = np.ones(soil.shape)
    loss = np.zeros_like(ratio)
    if mode in ('compact','pore'):
        loss.fill(.05)
    if mode in ('compact','slow'):
        ratio.fill(.5)
    if mode in ('flat','compact','pore','slow'):
        return SoilMap(ratio,loss)
    spread = {'proxy':stats['fitted_sd'],'mild':stats['observed_sd']/2,
              'patch':stats['observed_sd'],'shuffle':stats['observed_sd'],
              'wide':stats['observed_sd']*2}[mode]
    rng = np.random.default_rng(seed)
    y,x = np.indices(soil.shape)
    # Smooth random field without wrapping the catchment boundaries.
    field = np.zeros_like(ratio)
    for cx,cy,weight in rng.normal(size=(20,3)):
        field += weight*np.exp(-((x/soil.shape[1]-.5-.4*cx)**2+
                                 (y/soil.shape[0]-.5-.4*cy)**2)/.04)
    for texture in np.unique(soil):
        mask = soil==texture
        rank = field[mask].argsort().argsort().astype(float)
        if len(rank)<2:
            continue
        if mode=='shuffle':
            rng.shuffle(rank)
        values = 10**(spread*(rank-rank.mean())/rank.std())
        ratio[mask] = values/values.mean()
    return SoilMap(ratio,loss)


def scenario(mode, weather, pattern, stats, n=12):
    w = valley(n,weather)
    grid = make_map(w.soil,mode,pattern,stats)
    physics = SoilPhysics(grid=grid)
    return w, dict(sheet=Sheet(cell_m=96/n), storm=Storm(3600), physics=physics)


def run(job):
    mode, weather, pattern, stats = job
    w, settings = scenario(*job)
    rows = []
    for year in range(1,11):
        for day in range(365):
            w.step(**settings)
            if not abs(w.residual())<1e-7:
                raise ArithmeticError('Water balance failed')
            if day==179:
                shoots = w.plants[0].sum(axis=0)
        a,b = w.plants[:3].sum(axis=0)
        daily = w.history[-365:]
        rows.append(dict(mode=mode,weather=weather,pattern=pattern,year=year,
                         shallow=a.mean(),deep=b.mean(),shared=((a>.01)&(b>.01)).mean(),
                         shallow_area=(a>.01).mean(),deep_area=(b>.01).mean(),
                         wet_sd=shoots.std(),moran=clustering(shoots),
                         peak=max(r['shoots'] for r in daily),residual=w.residual(),
                         **{k:sum(r[k] for r in daily) for k in
                            ('rain','entry','export','drainage','uptake')}))
    return rows


def main():
    groups = field_groups()
    stats = association(groups)
    exclusions = [dict(omitted=site, **association({k:v for k,v in groups.items()
                  if k[0]!=site})) for site in sorted({k[0] for k in groups})]
    write('variation_field.csv',[dict(omitted='none',**stats)]+exclusions)
    jobs = [(mode,weather,pattern,stats) for weather in range(3)
            for mode in ('flat','compact','pore','slow','proxy','mild','patch','shuffle','wide')
            for pattern in ([-1] if mode in ('flat','compact','pore','slow') else range(3))]
    with ProcessPoolExecutor(max_workers=4) as pool:
        write('variation_runs.csv',[row for result in pool.map(run,jobs) for row in result])


if __name__=='__main__':
    main()
