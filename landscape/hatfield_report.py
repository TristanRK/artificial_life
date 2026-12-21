"""Compare paired summer and spring harvests with the published treatment means."""
from collections import defaultdict
from statistics import mean, median
from .hatfield import YIELDS, REDUCTIONS, write
from .recruit_report import read


def summarize(rows):
    groups = defaultdict(dict)
    for r in rows:
        key = (int(r['year']),r['season'],r['rule'],r['seed'],r['events'],r['soil'],r['retain'])
        groups[key][int(r['cut']),int(r['rest'])] = float(r['harvest'])
    assert len(groups)==192 and len(rows)==1536
    for (year,season),field in YIELDS.items():
        for rule in ('native','access'):
            cases = [g for k,g in groups.items() if k[:3]==(year,season,rule)]
            assert len(cases)==24 and all(len(c)==8 for c in cases)
            def harvest(case,level):
                return mean(case[level,days] for days in (70,90))
            for cut,kg in zip(REDUCTIONS,field):
                values = [harvest(c,cut) for c in cases]
                reductions = [100*(1-v/harvest(c,0)) for v,c in zip(values,cases)]
                yield dict(year=year,season=season,rule=rule,cut=cut,field=kg/10,
                           simulated=median(values),low=min(values),high=max(values),
                           field_drop=100*(1-kg/field[0]),drop=median(reductions),
                           min_drop=min(reductions),max_drop=max(reductions))


if __name__=='__main__':
    write('hatfield_comparison.csv',list(summarize(read('hatfield_runs.csv'))))
