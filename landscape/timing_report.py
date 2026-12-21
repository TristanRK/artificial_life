"""Check the schedule swap and previous baselines before summarising."""
from collections import defaultdict
from statistics import mean
from .regrowth_timing import CASES
from .recruit_report import read
from .spatial_check import write


def verify(rows,trace):
    old = defaultdict(list)
    for r in read('facilitation.csv'):
        if r['case'] in ('mixed','shade_only') and int(r['year'])<=5:
            old[r['soil'],r['seed'],r['year'],int(r['case']=='mixed')].append(r)
    keys = ('soil','seed','year','day','area','case','roots')
    index = {tuple(r[k] for k in keys):r for r in rows}
    assert len(index)==len(rows)==1440
    for key,r in index.items():
        soil,seed,year,day,area,case,roots = key
        if case=='swap':
            source = index[soil,seed,year,day,area,'native',str(1-int(roots))]
            assert source['permitted']==r['permitted']
        if case=='native' and day=='365':
            ref = old[soil,seed,year,int(roots)]
            assert len(ref)==3
            if area=='silt':
                ref = [item for item in ref if item['texture']=='1']
            for metric in ('occupied','positive'):
                assert sum(int(item[metric]) for item in ref)==int(r[metric])
            assert abs(mean(float(item['shallow']) for item in ref)-float(r['living']))<1e-10
    assert len(trace)==3504
    native = {(r['soil'],r['seed'],r['year'],r['day'],r['roots']):r['wet']
              for r in trace if r['case']=='native'}
    for r in trace:
        if r['case']=='swap':
            assert native[r['soil'],r['seed'],r['year'],r['day'],str(1-int(r['roots']))]==r['wet']


def summary(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['case'],r['roots'],r['area'],r['year'],r['day']].append(r)
    for (case,roots,area,year,day),group in groups.items():
        assert len(group)==6 and case in CASES
        out = dict(case=case,roots=roots,area=area,year=year,day=day)
        for name in ('occupied','positive','loose','strict'):
            out[name] = sum(int(r[name]) for r in group)
        for name in ('living','reserve','dry_upper','dry_lower','permitted',
                     'restart_days','growth','bank','restart','maintenance','discard','loss'):
            out[name] = mean(float(r[name]) for r in group)
        yield out


if __name__=='__main__':
    raw = read('regrowth_timing.csv')
    verify(raw,read('regrowth_trace.csv'))
    write('regrowth_summary.csv',list(summary(raw)))
