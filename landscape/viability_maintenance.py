"""Compare maintenance costs and external introduction for a dormant group."""
from itertools import product
import numpy as np
from .plants import advance, cover, Rules
from .field_weather import write


def run():
    cases = list(product((0.,.012,.024),(0.,.1,.5,1.,2.),(0,7,28,56,112)))
    p = np.zeros((4,2,len(cases),1))
    rates,ratios,drought = np.array(cases).T
    p[1,0,:,0] = ratios
    p[2,0,:,0] = 1.
    p[3,1] = 1.
    recovered = np.zeros(len(cases),int)
    for day in range(1,233):
        wet = (day>drought)[:,None]
        # The independent second group remains empty until a late pulse.
        if day==220:
            p[1:3,1] = .5
        for rate in (0.,.012,.024):
            mask = rates==rate
            sub = p[:,:,mask,:]
            supply = 8.*wet[mask]
            p[:,:,mask,:] = advance(sub,supply,supply,4.,cover(sub),rules=Rules(maintenance=rate))[0]
        if day<220 and np.any(p[:3,1]):
            raise ArithmeticError('Unassisted reappearance')
        hit = (p[0,0,:,0]>=1)&(day>drought)&(day<=drought+90)&(recovered==0)
        recovered[hit] = day-drought[hit]
    for i,(rate,ratio,dry) in enumerate(cases):
        yield dict(maintenance=rate,reserve=ratio,dry=dry,day_to_one=recovered[i] or '',
                   introduced_shoot=p[0,1,i,0])


if __name__=='__main__':
    write('viability_maintenance.csv',list(run()))
