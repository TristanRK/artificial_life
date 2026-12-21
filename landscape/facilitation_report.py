"""Check H04b.5e replay and summarise the six matched landscapes."""
from statistics import mean
from .facilitation import CASES
from .recruit_report import read
from .spatial_check import write

COUNTS = ('occupied','active','positive','shared','original_shared')
WATER = ('evap','upper_s','upper_d','lower_s','lower_d')


def key(r):
    return r['soil'],r['seed'],r['year'],r['texture']


def verify(rows,sharing):
    assert len(rows)==1710 and len(sharing)==360
    old = {(r['trial'],*key(r)):r for r in read('niches.csv')
           if r['climate']=='standard' and r['trial'] in ('shallow','mixed')}
    flux = {(r['group'],*key(r)):r for r in sharing}
    for r in rows:
        if r['case'] not in ('solo','mixed') or int(r['year'])>10:
            continue
        trial = 'mixed' if r['case']=='mixed' else 'shallow'
        ref = old.pop((trial,*key(r)))
        assert abs(float(ref['shallow'])-float(r['shallow']))<1e-10
        assert ref['shallow_cells']==r['occupied'] and ref['shared']==r['shared']
        assert ref['shallow_active']==r['active']
        if trial=='mixed':
            for g in ('shallow','deep'):
                water = flux.pop((g,*key(r)))
                calculated = float(r['upper_'+g[0]])+float(r['lower_'+g[0]])
                assert abs(float(water['uptake'])-calculated)<1e-9
    assert not old and not flux


def summary(rows):
    for case in CASES:
        for year in range(1,26 if case=='mixed' else 11):
            group = [r for r in rows if r['case']==case and int(r['year'])==year]
            assert len(set(map(key,group)))==len(group)==18
            counts = {k:sum(int(r[k]) for r in group) if group[0][k] else '' for k in COUNTS}
            means = {k:mean(float(r[k]) for r in group) for k in ('shallow',*WATER)}
            yield dict(case=case,year=year,**counts,**means)


if __name__=='__main__':
    rows = read('facilitation.csv')
    verify(rows,read('water_sharing.csv'))
    write('facilitation_summary.csv',list(summary(rows)))
