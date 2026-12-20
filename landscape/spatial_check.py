"""H04b.4 matched-area sheet routing experiments."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import csv
from pathlib import Path
import numpy as np
from .hydrology import Catchment, PROFILES, Sheet, route
from .plants import establish

OUT = Path(__file__).resolve().parents[1]/'docs/landscape/seasonal'
WIDTH = 96.


def valley(n, seed=0):
    """Sample the same continuous terrain and equal-area soil strips at cell centres."""
    w = Catchment(n=n)
    y, x = (np.indices((n, n))+.5)*WIDTH/n
    w.z = .025*(WIDTH-y) + .0004*(x-WIDTH/2)**2
    w.soil = (3*x/WIDTH).astype(np.uint8)
    w.upper, w.lower = np.moveaxis(PROFILES[w.soil]/2,-1,0)[:2].copy()
    w.ledger['initial'] = w.storage()
    w.configure(dict(weather='seasonal', climate_seed=seed))
    w.plants = establish(w.soil.shape)
    return w


def seasons(job):
    n, seed, mode = job
    w = valley(n, seed)
    sheet = None if mode=='legacy' else Sheet(cell_m=WIDTH/n)
    rows = []
    for year in range(1, 4):
        for day in range(365):
            w.step(sheet=sheet)
            if day==179:
                wet = w.plants[0].sum(axis=0).mean()
            if not abs(w.residual()) < 1e-7:
                raise ArithmeticError('Cumulative balance failed')
        a, b = w.plants[:3].sum(axis=0)
        rows.append(dict(mode=mode, seed=seed, n=n, dx=WIDTH/n, year=year,
                         rain=w.ledger['rain'], export=w.ledger['export'],
                         storage=w.storage(), day180=wet, shallow=a.mean(), deep=b.mean(),
                         residual=w.residual()))
    return rows


def pulse(n, config):
    w = valley(n)
    water = np.full_like(w.z, 25.)
    depth, flow, export = route(w.z, water, 'south', sheet=config)
    if not abs(depth.mean()+export-25)<1e-8:
        raise ArithmeticError('Pulse balance failed')
    return depth, export


def events():
    for duration in (60, 300):
        refs = {}
        reference, ref_out = pulse(192, Sheet(cell_m=.5, seconds=duration, relaxation=0))
        for n in (12, 24, 48, 96):
            base = Sheet(cell_m=WIDTH/n, seconds=duration, relaxation=0)
            target = reference.reshape(n,192//n,n,192//n).mean(axis=(1,3))
            for mode, cfg in [('strict', base), ('adaptive', replace(base, relaxation=.0001)),
                              ('half_step', replace(base, safety=.2)),
                              ('smooth', replace(base, roughness=.05)),
                              ('rough', replace(base, roughness=.2))]:
                depth, export = pulse(n, cfg)
                # Compare roughness treatments to their own reference.
                if mode in ('smooth','rough'):
                    ref, out = pulse(192, replace(cfg, cell_m=.5)) if n==12 else refs[mode]
                    refs[mode] = ref, out
                    compare = ref.reshape(n,192//n,n,192//n).mean(axis=(1,3))
                else:
                    compare, out = target, ref_out
                yield dict(seconds=duration, mode=mode, n=n, dx=WIDTH/n,
                           roughness=cfg.roughness, export=export, ref_export=out,
                           mae=np.abs(depth-compare).mean())


def pools():
    """Compare strict and relaxed integration over naturally ponded terrain."""
    for n, duration in ((12,86400), (24,120), (48,30)):
        w = Catchment(n=n)
        base = Sheet(cell_m=48/n, seconds=duration, relaxation=0)
        # Reproduce the 40 mm pulse after one infiltration pass, bare soil.
        water = 40 - PROFILES[w.soil, 2]
        reference, _, ref_out = route(w.z, water, 'south', sheet=base)
        for setting in (0., .0001, .001):
            cfg = replace(base, relaxation=setting)
            depth, _, out = route(w.z, water, 'south', sheet=cfg)
            yield dict(n=n, seconds=duration, relaxation=setting, export=out,
                       outlet_error=abs(out-ref_out), mae=np.abs(reference-depth).mean(),
                       maximum=np.abs(reference-depth).max(),
                       residual=depth.mean()+out-water.mean())


def basins():
    # Closed paraboloid. Solve the discrete equilibrium independently by volume.
    for n in (12,24,48):
        dx = WIDTH/n
        y,x = (np.indices((n,n))+.5)*dx-WIDTH/2
        z = .00008*(x*x+y*y)
        lo, hi = 0., z.max()+.025
        for _ in range(60):
            mid = (lo+hi)/2
            if np.maximum(mid-z,0).mean() < .025:
                lo = mid
            else:
                hi = mid
        equilibrium = np.maximum(hi-z,0)*1000
        for setting in (.001,.0001):
            depth, _, _ = route(z, np.full_like(z,25), sheet=Sheet(
                cell_m=dx, relaxation=setting))
            yield dict(n=n, dx=dx, relaxation=setting, ponded=(depth>1).mean(),
                       equilibrium=(equilibrium>1).mean(), mae=np.abs(depth-equilibrium).mean(),
                       maximum=np.abs(depth-equilibrium).max(), residual=depth.mean()-25)


def write(name, rows):
    with (OUT/name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    write('sheet_pools.csv', list(pools()))
    write('sheet_basins.csv', list(basins()))
    jobs = [(n,s,m) for n in (48,24,12) for s in range(3) for m in ('sheet','legacy')]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = pool.map(seasons, jobs)
        write('sheet_events.csv', list(events()))
        write('sheet_seasons.csv', [r for result in results for r in result])


if __name__ == '__main__':
    main()
