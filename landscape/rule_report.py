"""Validate the mixed-valley replay and summarise restart decisions."""
from collections import defaultdict
from statistics import mean
from .regrowth_rules import WINDOWS, write
from .recruit_report import read


def verify(rows):
    archive = defaultdict(list)
    for r in read('niches.csv'):
        if r['trial']=='mixed' and int(r['year'])<=5:
            archive[r['climate'],r['soil'],r['seed'],r['year']].append(r)
    assert len(rows)==1920 and len(archive)==90
    for r in rows:
        assert float(r['days'])<=float(r['allowed'])
        if r['day']!='365':
            continue
        if r['case'] in WINDOWS:
            assert float(r['allowed'])==len(WINDOWS[r['case']])
        if r['case']=='native' and r['area']=='all':
            ref = archive.pop((r['climate'],r['soil'],r['seed'],r['year']))
            assert len(ref)==3
            for k,m in [('occupied','shallow_cells'),('deep','deep_cells'),('shared','shared')]:
                assert int(r[k])==sum(int(a[m]) for a in ref)
            assert abs(float(r['living'])-mean(float(a['shallow']) for a in ref))<1e-9
    assert not archive


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['climate'],r['case'],r['year'],r['area'],r['day']].append(r)
    for (climate,case,year,area,day),part in groups.items():
        assert len(part)==len({(r['soil'],r['seed']) for r in part})==6
        out = dict(climate=climate,case=case,year=year,area=area,day=day)
        for k in ('occupied','active','positive','shared','deep','restarted'):
            out[k] = sum(int(r[k]) for r in part)
        n = out['restarted']
        out['first'] = sum(int(r['first_sum']) for r in part)/n if n else ''
        for k in ('living','reserve','allowed','days','growth','bank','restart',
                  'maintenance','discard','loss'):
            out[k] = mean(float(r[k]) for r in part)
        yield out


if __name__=='__main__':
    rows = read('regrowth_rules.csv')
    verify(rows)
    write('rule_summary.csv',list(summarize(rows)))
