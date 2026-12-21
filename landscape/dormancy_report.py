"""Check archived cohort and report year-four recovery by cell."""
import numpy as np
from .recruit_report import read
from .dormancy import states


def pools(rows):
    return np.array([[float(r[k]) for r in rows] for k in ('shoot','reserve','buds')])


def subset(rows, **filters):
    return [r for r in rows if all(r[k]==str(v) for k,v in filters.items())]


def report():
    start, end = read('dormancy.csv'), read('regeneration.csv')
    assert len(start)==740 and len(end)==1480
    assert max(abs(float(r['residual'])) for r in end)<1e-7
    for r in read('recruit_fate.csv'):
        if int(r['day']) not in (120,180,240,365):
            continue
        treatment = ('base','rain','remove','both')[2*int(r['remove'])+int(r['irrigate'])]
        rows = subset(start,treatment=treatment,day=r['day'],weather=r['weather'],pattern=r['pattern'])
        assert len(rows)==int(r['cells'])
        np.testing.assert_allclose(pools(rows).sum(axis=1),
                                   [float(r[k]) for k in ('shoot','reserve','buds')],atol=1e-12)
    for t in ('base','remove','rain','both','reserve'):
        rows = subset(start,treatment=t,day=365)
        p = pools(rows)
        print(t,'states',np.bincount(states(p),minlength=4),'above',sum(p.sum(axis=0)>.01),
              'mean reserve',p[1].mean())
        for day in (119,120,180,365):
            branches = [subset(end,treatment=t,day=day,blocked=b) for b in (1,0)]
            keys = [[(r['weather'],r['pattern'],r['cell']) for r in branch]
                    for branch in [rows,*branches]]
            assert len(set(keys[0]))==37 and keys[0]==keys[1]==keys[2]
            assert all(float(r['seed'])==0 for r in branches[0])
            if day==119:
                np.testing.assert_array_equal(*map(pools,branches))
            local,normal = [pools(b).sum(axis=0) for b in branches]
            print(day,'above',sum(local>.01),sum(normal>.01),'seed only',
                  sum((normal>.01)&(local<=.01)),'local zeros',sum(local==0),
                  'local ever recovered',sum(int(r['first_above'])>0 and m<=.01
                                             for r,m in zip(branches[0],p.sum(axis=0))))


if __name__=='__main__':
    report()
