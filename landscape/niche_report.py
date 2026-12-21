"""Validate whole-valley replay and tabulate paired introduction outcomes."""
from collections import defaultdict
from .niches import GROUPS, CLIMATES, DOSE
from .recruit_report import read
from .spatial_check import write


def index(rows):
    data = defaultdict(list)
    for row in rows:
        data[row['climate'],row['soil'],int(row['seed']),row['trial'],int(row['year'])].append(row)
    if len(data)!=900 or any(sorted(r['texture'] for r in group)!=['0','1','2']
                             for group in data.values()):
        raise ValueError('Incomplete valley records')
    return dict(data)


def total(rows, key):
    return sum(int(r[key]) for r in rows)


def verify(data):
    matches = 0
    for r in read('variation_runs.csv'):
        if r['mode'] not in ('flat','patch') or r['pattern'] not in ('-1','0'):
            continue
        mixed = data['standard',r['mode'],int(r['weather']),'mixed',int(r['year'])]
        for g in GROUPS:
            assert abs(sum(float(m[g]) for m in mixed)/3-float(r[g]))<1e-9
            assert abs(total(mixed,g+'_cells')/144-float(r[g+'_area']))<1e-12
        assert abs(total(mixed,'shared')/144-float(r['shared']))<1e-12
        matches += 1
    assert matches==60
    for (c,s,i,t,y),rows in data.items():
        if t in GROUPS:
            absent = GROUPS[1-GROUPS.index(t)]
            assert all(float(r[absent])==0 for r in rows)


def fraction(n,d):
    return n/d if d else ''


def contrasts(data):
    for climate in CLIMATES:
        for soil in ('flat','patch'):
            for seed in range(3):
                for year in range(6,11):
                    for g in GROUPS:
                        resident = GROUPS[1-GROUPS.index(g)]
                        def get(trial, y=year):
                            return data[climate,soil,seed,trial,y]
                        for texture in ('all','0','1','2'):
                            def select(rows):
                                return [r for r in rows if texture=='all' or r['texture']==texture]
                            alone = select(get(g))
                            mixed = select(get('mixed'))
                            inv = select(get(g+'_invades'))
                            removed = select(get(g+'_removed'))
                            n = total(select(get(resident,5)),resident+'_cells')
                            assert n==total(inv,'resident')==total(removed,'resident')
                            def multiplier(rows):
                                return fraction(sum(float(r['invader_mass']) for r in rows),n*DOSE)
                            yield dict(climate=climate,soil=soil,seed=seed,year=year,
                                       entrant=g,texture=texture,cells=len(mixed)*48,
                                       alone=total(alone,g+'_cells'),mixed=total(mixed,g+'_cells'),
                                       shared=total(mixed,'shared'),eligible=n,
                                       gained=total(inv,'gained'),retained=total(inv,'retained'),
                                       gained_removed=total(removed,'gained'),
                                       multiplier=multiplier(inv),removed_multiplier=multiplier(removed))


if __name__=='__main__':
    data = index(read('niches.csv'))
    verify(data)
    write('niche_contrasts.csv',list(contrasts(data)))
