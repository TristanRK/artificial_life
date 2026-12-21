"""Validate the matched valley and extract individual histories."""
from collections import defaultdict
from statistics import mean
from .refuges import BRANCHES, write
from .recruit_report import read


def key(r):
    return tuple(int(r[k]) for k in ('pattern','seed','row','col'))


def verify(counts,cells,history):
    index = {(int(r['pattern']),int(r['seed']),int(r['year'])):r for r in counts}
    assert len(index)==len(counts)==240
    assert len({key(r) for r in cells})==len(cells)==1728
    prior = [r for r in read('access_robustness.csv') if r['case']=='q2_f80'
             and r['climate']=='standard' and r['soil']=='patch']
    assert len(prior)==60
    for r in prior:
        new = index[0,int(r['seed']),int(r['year'])]
        for k in ('occupied','shared','deep','living'):
            assert abs(float(new[k])-float(r[k]))<1e-10
    focal = {key(r):r for r in cells if float(r['shallow'])>.01}
    assert sum(p==0 and s<3 for p,s,y,x in focal)==7
    series = defaultdict(dict)
    for r in history:
        series[key(r),r['branch']][int(r['year'])] = r
    assert len(history)==100*len(focal)
    for k,r in focal.items():
        for branch in ('original','deep_alone',*BRANCHES):
            start = 21 if branch in BRANCHES else 1
            assert set(series[k,branch])==set(range(start,start+20))
        assert r['shallow']==series[k,'original'][20]['shallow']
        assert r['deep_alone']==series[k,'deep_alone'][20]['deep']
    return focal,series


def profiles(focal,series):
    for k,r in focal.items():
        row = {name:r[name] for name in ('pattern','seed','row','col','texture','elevation',
                'ratio','shallow','deep','deep_alone','around_s','around_d','upper','lower','entry')}
        first = series[k,'original']
        row['last_deep'] = max(y for y,item in first.items() if float(item['deep'])>.01) if any(
            float(item['deep'])>.01 for item in first.values()) else 0
        row['occupied_years'] = sum(float(v['shallow'])>.01 for v in first.values())
        for branch in BRANCHES:
            values = series[k,branch]
            row[branch+'_22'] = values[22]['shallow']
            row[branch+'_40'] = values[40]['shallow']
            row[branch+'_years'] = sum(float(v['shallow'])>.01 for v in values.values())
            row[branch+'_active'] = sum(float(v['peak'])>=.01 for v in values.values())
            row[branch+'_late_mean'] = mean(float(values[y]['shallow']) for y in range(36,41))
        yield row


def summary(focal,series):
    for group in ('original_seven','all'):
        keys = [k for k in focal if group=='all' or (k[0]==0 and k[1]<3)]
        for branch in ('original',*BRANCHES):
            start = 1 if branch=='original' else 21
            for y in range(start,start+20):
                items = [series[k,branch][y] for k in keys]
                a = [float(v['shallow']) for v in items]
                yield dict(group=group,branch=branch,year=y,cells=len(keys),
                           occupied=sum(x>.01 for x in a),above_one=sum(x>1 for x in a),
                           active=sum(float(v['peak'])>=.01 for v in items),
                           shared=sum(x>.01 and float(v['deep'])>.01 for x,v in zip(a,items)),
                           mean_mass=mean(a))


if __name__=='__main__':
    focal,series = verify(read('refuge_counts.csv'),read('refuge_map.csv'),read('refuge_history.csv'))
    write('refuge_profiles.csv',list(profiles(focal,series)))
    write('refuge_summary.csv',list(summary(focal,series)))
