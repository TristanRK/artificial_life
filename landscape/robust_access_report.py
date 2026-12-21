"""Verify historical controls and summarise water-access trials."""
from collections import defaultdict
from statistics import mean
import numpy as np
from .access_robustness import REFERENCE, TOP, jobs, write
from .recruit_report import read


def key(r):
    return r['climate'],r['soil'],int(r['seed']),r['case'],int(r['year'])


def verify(rows):
    index = {key(r):r for r in rows}
    expected = {(*job,year) for *job,length in jobs() for year in range(1,length+1)}
    assert len(index)==len(rows) and set(index)==expected
    for r in rows:
        climate,soil,seed,case,year = key(r)
        prior = index[climate,soil,seed,case,year-1] if year>1 else None
        opening = float(prior['living']) if prior else 65.
        change = float(r['growth'])-float(r['loss'])-float(r['maintenance'])
        assert abs(float(r['living'])-opening-change)<1e-8
        assert abs(float(r['residual']))<1e-7
        assert 0<=int(r['substantial'])<=int(r['occupied'])<=144
        if case==REFERENCE:
            for k in TOP:
                assert 0<=int(r['ready_'+k])<=int(r['diff_'+k])<=365*144
    archived = read('access_decade.csv')
    assert len(archived)==180
    for old in archived:
        for case,prefix in [(REFERENCE,''),('native','default_')]:
            r = index[old['climate'],old['soil'],int(old['seed']),case,int(old['year'])]
            for metric in ('occupied','shared','deep'):
                assert r[metric]==old[prefix+metric]
    for old in read('regrowth_rules.csv'):
        if old['area']=='all' and old['day']=='365' and old['case'] in ('access','native'):
            case = REFERENCE if old['case']=='access' else 'native'
            r = index[old['climate'],old['soil'],int(old['seed']),case,int(old['year'])]
            for metric in ('living','reserve'):
                np.testing.assert_allclose(float(r[metric]),float(old[metric]),rtol=1e-12,atol=1e-15)
    return index


def summarize(index):
    groups = defaultdict(list)
    for (climate,soil,seed,case,year),row in index.items():
        groups[climate,case,year].append(row)
    for (climate,case,year),rows in groups.items():
        assert len(rows)==6
        result = dict(climate=climate,case=case,year=year)
        for metric in ('occupied','active','substantial','shared','deep'):
            result[metric] = sum(int(r[metric]) for r in rows)
        for metric in ('living','reserve','peak','growth','loss','maintenance','restart'):
            result[metric] = mean(float(r[metric]) for r in rows)
        result['valleys'] = sum(int(r['occupied'])>0 for r in rows)
        reference = [index[climate,r['soil'],int(r['seed']),REFERENCE,year] for r in rows]
        for metric in ('occupied','living','growth'):
            diff = [float(a[metric])-float(b[metric]) for a,b in zip(rows,reference)]
            result[metric+'_higher'] = sum(d>1e-10 for d in diff)
            result[metric+'_lower'] = sum(d< -1e-10 for d in diff)
            result[metric+'_max_abs_delta'] = max(map(abs,diff))
        if case==REFERENCE:
            for k in TOP:
                for prefix in ('diff_','ready_'):
                    result[prefix+k] = sum(int(r[prefix+k]) for r in rows)
        else:
            for k in TOP:
                result['diff_'+k] = result['ready_'+k] = ''
        yield result


if __name__=='__main__':
    write('access_summary.csv',list(summarize(verify(read('access_robustness.csv')))))
