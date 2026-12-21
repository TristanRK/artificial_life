"""Synthetic two-storm stress tests. No field parameters transferred."""
import numpy as np
from .transient import MODELS, column, green_ampt

K = 10.
PSI = 60.
SAT = .39


def repeat(model, initial, gap, minutes=1):
    """Two 40 mm one-hour bursts. Any unaccepted water exits immediately."""
    if model not in MODELS or minutes <= 0 or 60%minutes or gap<0:
        raise ValueError('Invalid cycle')
    c = column(initial, SAT, np.array([K]))
    start = (c.upper+c.lower).item()
    dt = minutes/60
    evaporated = 0.
    storms = []
    for event in range(2):
        if event:
            for _ in range(round(gap/dt)):
                c.redistribute(dt/24)
                evap = min(c.upper.item(), 3*dt/24)
                c.upper -= evap
                evaporated += evap
        theta = .06+c.upper.item()/200
        head = PSI*max(0, SAT-theta)
        total = 0.
        for i in range(60//minutes):
            c.redistribute(dt/24)
            space = max(0,c.max_u-c.upper.item())
            if model=='columns':
                cap = c.budget(dt/24).item()
            elif model=='green_ampt':
                # Equivalent ponding time at the accepted front depth.
                elapsed = (total-head*np.log1p(total/head))/K if head else total/K
                cap = green_ampt(elapsed+dt,K,head)-total
            else:
                # Synthetic matched steady rate with a power-law transient.
                cap = 10*(((i+1)*dt)**.4-(i*dt)**.4)+K*dt
            accepted = min(40*dt, space, max(0,float(cap)))
            c.upper += accepted
            total += accepted
        storms.append(total)
    residual = start+sum(storms)-evaporated-(c.upper+c.lower+c.drain).item()
    if abs(residual)>1e-8:
        raise ArithmeticError('Column imbalance')
    return dict(model=model, initial=initial, gap_hours=gap, minutes=minutes,
                first=storms[0], second=storms[1], export=80-sum(storms),
                drainage=c.drain.item(), evaporation=evaporated, residual=residual)


if __name__=='__main__':
    from .spatial_check import write
    write('transient_cycles.csv',[repeat(m,i,g,d) for m in MODELS
          for i in (.06,.15,.30) for g in (1,24,72) for d in (1,5)])
