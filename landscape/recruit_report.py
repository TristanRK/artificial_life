"""Validate the recovery replay and summarise paired outcomes."""
import csv
from statistics import median
from .spatial_check import OUT


def read(name):
    with (OUT/name).open() as f:
        return list(csv.DictReader(f))


def check(gaps, fate):
    assert len(gaps)==405 and len(fate)==288
    assert max(abs(float(r['residual'])) for r in gaps+fate)<1e-7
    ref = {(r['weather'],r['pattern'],r['year']):r for r in read('recovery.csv')
           if r['treatment']=='mobile' and r['day']=='365'}
    for r in gaps:
        if r['isolated']=='0' and r['side']=='4':
            old = ref.pop((r['weather'],r['pattern'],r['year']))
            for key in ('occupied','deep','shallow','shared','living'):
                assert abs(float(old[key])-float(r[key]))<1e-9
    assert not ref
    for r in fate:
        if r['day']=='120':
            assert r['cells']==r['present']


def summary(rows):
    for side in (2,4,6):
        subset = [r for r in rows if int(r['side'])==side]
        for isolated in (0,1):
            cases = [r for r in subset if int(r['isolated'])==isolated]
            if not isolated:
                times = []
                for w in range(3):
                    for p in range(3):
                        years = [int(r['year']) for r in cases
                                 if int(r['weather'])==w and int(r['pattern'])==p
                                 and int(r['occupied'])==side**2]
                        times.append(min(years,default=None))
                print('First full year',side,times)
            for year in ([5,10] if isolated else [2,3,4,5,10]):
                group = [r for r in cases if int(r['year'])==year]
                assert len(group)==9
                print(side,isolated,year,end=' ')
                for key in ('occupied','deep','shallow','living'):
                    a = [float(r[key]) for r in group]
                    print(f'{min(a):g}/{median(a):.2f}/{max(a):g}',end=' ')
                print()


def recruits(rows):
    for remove in ('0','1'):
        for irrigation in ('0','1'):
            for day in (120,180,210,240,270,300,330,365):
                group = [r for r in rows if r['remove']==remove and r['irrigate']==irrigation
                         and int(r['day'])==day]
                assert len(group)==9
                n = sum(int(r['cells']) for r in group)
                print(remove,irrigation,day,sum(int(r['present']) for r in group),n,
                      *[round(sum(float(r[k]) for r in group)/n,4)
                        for k in ('shoot','reserve','buds','upper')])


if __name__=='__main__':
    gaps, fate = read('gap_size.csv'),read('recruit_fate.csv')
    check(gaps,fate)
    print('Side, isolation, year and min/median/max for occupied, deep, shallow and mass')
    summary(gaps)
    print('Removal, irrigation, day, present, cohort, mean shoots, reserves, buds and upper water')
    recruits(fate)
