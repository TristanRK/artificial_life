"""Verify the earlier blocked-seed replay and summarise seasonal budgets."""
from statistics import mean
import numpy as np
from .plant_budget import CASES, FLUX, write
from .recruit_report import read

PERIODS = [(3,180),(3,365),(4,119),(4,180),(4,365)]
POOLS = ('shoot','reserve','buds')


def key(row):
    return row['weather'], row['pattern'], row['cell']


def summary(rows):
    assert len(rows)==37*len(CASES)*len(PERIODS)
    out = []
    for year,end in PERIODS:
        archive = read('dormancy.csv' if year==3 else 'regeneration.csv')
        ref = {key(r):r for r in archive if r['treatment']=='base' and
               r.get('blocked','1')=='1' and int(r['day'])==end}
        assert len(ref)==37
        for case in CASES:
            group = [r for r in rows if r['case']==case and
                     int(r['year'])==year and int(r['end'])==end]
            assert len(group)==37 and {key(r) for r in group}==ref.keys()
            if case=='base':
                np.testing.assert_allclose([[float(r[k]) for k in POOLS] for r in group],
                    [[float(ref[key(r)][k]) for k in POOLS] for r in group],rtol=1e-12,atol=1e-15)
            mass = np.array([sum(float(r[k]) for k in POOLS) for r in group])
            out.append(dict(case=case,year=year,start=group[0]['start'],end=end,
                            **{k:mean(float(r[k]) for r in group)
                               for k in ('initial','opening',*FLUX,*POOLS)},
                            living=mass.mean(),nonzero=int((mass>0).sum()),
                            above=int((mass>.01).sum()),
                            shared=int(((mass>.01)&np.array([float(r['deep'])>.01 for r in group])).sum()),
                            ever=sum(int(r['ever']) for r in group)))
    return out


def decade(rows):
    assert len(rows)==37*6*len(CASES)
    out = []
    for case in CASES:
        for year in range(5,11):
            group = [r for r in rows if r['case']==case and int(r['year'])==year]
            assert len(group)==len({key(r) for r in group})==37
            a,b,peak = (np.array([float(r[k]) for r in group]) for k in ('shallow','deep','peak'))
            out.append(dict(case=case,year=year,nonzero=int((a>0).sum()),
                            active=int((peak>=.01).sum()), above=int((a>.01).sum()),
                            shared=int(((a>.01)&(b>.01)).sum()),
                            mean_peak=peak.mean(),mean_mass=a.mean()))
    return out


if __name__=='__main__':
    write('plant_budget_summary.csv',summary(read('plant_budget.csv')))
    write('strategy_summary.csv',decade(read('strategy_decade.csv')))
