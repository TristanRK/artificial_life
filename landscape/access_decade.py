"""Check if gains under the immediate access probe last to year ten."""
from concurrent.futures import ProcessPoolExecutor
from .regrowth_rules import run, CLIMATES, write
from .recruit_report import read


def compare(results):
    early = {(r['climate'],r['soil'],int(r['seed']),int(r['year'])):r
             for r in read('regrowth_rules.csv') if r['area']=='all'
             and r['case']=='access' and r['day']=='365'}
    baseline = {}
    for r in read('niches.csv'):
        if r['trial']=='mixed':
            key = r['climate'],r['soil'],int(r['seed']),int(r['year'])
            baseline.setdefault(key,[]).append(r)
    rows = []
    for group in results:
        for r in group:
            if r['area']!='all' or r['day']!=365:
                continue
            key = r['climate'],r['soil'],r['seed'],r['year']
            if r['year']<=5:
                prior = early.pop(key)
                assert all(str(v)==prior[k] for k,v in r.items())
            ref = baseline.pop(key)
            assert len(ref)==3
            row = dict(zip(('climate','soil','seed','year'),key))
            for k,m in [('occupied','shallow_cells'),('deep','deep_cells'),('shared','shared')]:
                row[k] = r[k]
                row['default_'+k] = sum(int(a[m]) for a in ref)
            rows.append(row)
    assert not early and not baseline and len(rows)==180
    return rows


if __name__=='__main__':
    jobs = [(c,s,i,'access') for c in CLIMATES for i in range(3) for s in ('flat','patch')]
    with ProcessPoolExecutor(max_workers=3) as pool:
        write('access_decade.csv',compare(pool.map(run,jobs,[10]*len(jobs))))
