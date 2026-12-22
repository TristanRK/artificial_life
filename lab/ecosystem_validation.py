"""Check paired checkpoint replay, archived censuses and multi-year budgets."""
from concurrent.futures import ProcessPoolExecutor
import csv
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
from landscape.spatial_check import OUT, write
from .ecosystem import EcosystemLab


def same_pair(a,b):
    if a.fork != b.fork:
        raise AssertionError('Checkpoint changed branch date')
    for w,v in ((a.world,b.world),(a.control,b.control)):
        if vars(w).keys()!=vars(v).keys():
            raise AssertionError('State fields differ')
        for key,value in vars(w).items():
            other = getattr(v,key)
            if isinstance(value,np.ndarray):
                np.testing.assert_array_equal(value,other,err_msg=key)
            elif value!=other:
                raise AssertionError('Replay diverged in '+key)


def archived(seed):
    with (OUT/'recolonisation.csv').open() as src:
        return {(r['event'],int(r['year']),r['season'],r['strategy']):r
                for r in csv.DictReader(src) if int(r['seed'])==seed and
                r['event'] in ('combined','intact') and r['treatment']=='both'}


def census(w,mask,event,year,season,reference):
    daily = w.history[-(180 if season=='wet' else 185):]
    for i,tag in enumerate(w.strategies):
        shoot = w.plants[0,i]
        local = shoot[mask]
        if reference is not None:
            old = reference[event,year,season,tag]
            np.testing.assert_allclose([local.mean(),shoot.mean()],
                                       [float(old['shoots']),float(old['valley'])],
                                       rtol=1e-12,atol=1e-12)
            if np.count_nonzero(local>.01)!=int(old['active']):
                raise AssertionError('Archived occupancy changed')
        expected = 102.5+sum(d[tag+'_growth']-d[tag+'_respiration'] for d in w.history)
        mass_error = abs(w.plants[:,i].sum(axis=0).mean()-expected)
        cost_error = max(abs(d.get(tag+'_invested',0)-d.get(tag+'_failed',0)
                             -d.get(tag+'_established',0)) for d in daily)
        if not (mass_error<1e-7 and abs(w.residual())<1e-7 and cost_error<1e-9
                and w.plants[:,i].min()>=0):
            raise ArithmeticError('Invalid integrated budget')
        yield dict(n=len(mask),seed=w.settings['climate_seed'],event=event,year=year,
                   season=season,strategy=tag,shoots=shoot.mean(),gap=local.mean(),
                   gap_active=(local>.01).mean(),active=(shoot>.01).mean(),
                   mass_error=mass_error,water_error=abs(w.residual()),cost_error=cost_error,
                   archived=int(reference is not None))


def trial(job):
    n,seed = job
    reference = archived(seed) if n==12 else None
    lab = EcosystemLab()
    lab.reset(seed,n,365)
    mask = np.zeros((n,n),bool)
    mask[n//3:2*n//3,n//3:2*n//3] = True
    lab.handle(dict(op='clear',cells=np.flatnonzero(mask).tolist()))
    lab.handle(dict(op='drought',days=730))
    rows = []
    with TemporaryDirectory() as tmp, patch('lab.ecosystem.SAVES',Path(tmp)):
        for year,season in product(range(2,7),('wet','dry')):
            days = 180 if season=='wet' else 185
            if year==3 and season=='dry':
                # Save during the exclusion. Replay through the first rain and recruitment.
                lab.handle(dict(op='advance', days=days-1))
                replay = EcosystemLab()
                replay.load(lab.save())
                same_pair(lab,replay)
                for model in (lab,replay):
                    model.handle(dict(op='advance',days=1))
            elif year==4 and season=='wet':
                lab.handle(dict(op='advance',days=days))
                for step in (1,28,1,60,90):
                    replay.handle(dict(op='advance',days=step))
                same_pair(lab,replay)
            else:
                lab.handle(dict(op='advance',days=days))
            for w,event in ((lab.world,'combined'),(lab.control,'intact')):
                rows.extend(census(w,mask,event,year,season,reference))
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        results = pool.map(trial,product((12,24,48),range(3)))
        write('ecosystem_validation.csv',[r for group in results for r in group])
