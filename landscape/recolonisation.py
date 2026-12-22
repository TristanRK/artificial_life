"""Paid, synchronous recruitment on the equal-area seasonal grid."""
import numpy as np

MODES = ('off','runners','seeds','both')
NEAR = ((1,0),(-1,0),(0,1),(0,-1))
FAR = tuple((y,x) for y in range(-2,3) for x in range(-2,3)
            if 0 < abs(y)+abs(x) <= 2)


def transport(mass, offsets):
    """Return arrivals and failed outward transfers retained as litter at origin."""
    incoming = np.zeros_like(mass)
    failed = mass.copy()
    part = mass/len(offsets)
    for y,x in offsets:
        src = (...,slice(max(-y,0),-y if y>0 else None),
                    slice(max(-x,0),-x if x>0 else None))
        dst = (...,slice(max(y,0),y if y<0 else None),
                    slice(max(x,0),x if x<0 else None))
        incoming[dst] += part[src]
        failed[src] -= part[src]
    return incoming, np.maximum(0.,failed)


def pulse(state, upper, mode, blocked=None):
    """Spend 5% of shoots above 5 g/m². Both paths share the donor budget."""
    if mode not in MODES[1:]:
        raise ValueError('Unknown recruitment mode')
    shoot,reserve,buds,litter = state
    before = state.sum(axis=(0,2,3))
    cost = .05*np.maximum(0.,shoot-5.)
    local = {'runners':1.,'seeds':0.,'both':.5}[mode]*cost
    runners, lost_local = transport(local, NEAR)
    seeds, lost_seed = transport(cost-local, FAR)
    shoot -= cost
    # Runners need an opening in their own stand. Seeds can join residents.
    candidates = seeds + runners*(shoot<1.)
    if blocked is not None:
        candidates[:,blocked] = 0.
    space = np.maximum(0.,1-shoot.sum(axis=0)/400.)
    limit = 2*space*np.clip(upper/10.,0.,1.)
    accepted = candidates*np.minimum(1.,limit/np.maximum(candidates.sum(axis=0),1e-30))
    accepted[accepted<.02] = 0.
    shoot += .6*accepted
    reserve += .3*accepted
    buds += .1*accepted
    failed = lost_local+lost_seed+(runners+seeds-accepted)
    litter += failed
    error = abs(state.sum(axis=(0,2,3))-before)/upper.size
    if not (state.min()>=0 and error.max()<1e-9):
        raise ArithmeticError('Recruitment mass budget failed')
    return cost, accepted, failed
