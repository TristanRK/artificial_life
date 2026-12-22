"""2D.1 single fast strategy. Pools in g/m², water in mm (= litres/m²)."""
import numpy as np
from .plants import allocate


def establish(shape):
    return np.broadcast_to(np.array([150., 50., 5., 0.])[:, None, None, None],
                           (4, 1, *shape)).copy()


def advance(state, upper, lower, demand, canopy):
    """Return new pools and source debits. The catchment applies debits once."""
    shoot, reserve, tissue, litter = state
    if shoot.shape != (1, *upper.shape):
        raise ValueError('Expected a single density strategy')
    total = shoot.sum(axis=0)
    request = .8*demand*canopy
    evap = np.minimum(upper, demand-request)
    requests = request[None]
    top, shallow = allocate(upper-evap, .85*requests)
    bottom, deep = allocate(lower, .15*requests)
    uptake = shallow+deep
    wet = .85*(upper-evap-top)+.15*(lower-bottom)>2
    stress = np.clip(1-uptake/np.maximum(requests,1e-30),0,1)
    growth = 3.*uptake*np.maximum(0,1-total/400)
    loss = shoot*(.008+.06*stress)

    # Match the 2C.6e fractional tissue control. Old tissue pays before growth.
    supported = np.minimum(tissue, reserve/.012)
    respiration = .012*supported
    reserve = np.maximum(0., reserve-respiration)
    surviving = supported*(1-.002)
    activation = np.minimum(reserve, surviving*.12)*((shoot<15)&wet)
    reserve -= activation
    support = shoot/np.maximum(150.,total)
    bank = np.minimum(.12*growth,np.maximum(0.,50*support-reserve))
    remaining = surviving-activation
    invest = np.minimum(.05*growth,np.maximum(0.,5*support-remaining))
    reserve += bank
    shoots = shoot+growth-bank-invest+2*activation-loss
    dormant = remaining+invest
    residual = shoots<=1e-12
    empty = residual & (dormant==0)
    mortality = loss+tissue-surviving+np.where(residual,shoots,0.)+np.where(empty,reserve,0.)
    result = np.stack((np.where(residual,0.,shoots), np.where(empty,0.,reserve),
                       dormant, litter+mortality))
    error = abs(result.sum(axis=0)-state.sum(axis=0)-growth+respiration).max()
    water_error = abs(uptake.sum(axis=0)-top-bottom).max()
    if not (result.min()>=0 and error<1e-8 and water_error<1e-10
            and np.all(evap+top+bottom<=demand+1e-10)):
        raise ArithmeticError('Density exchange failed')
    metrics = dict(shoots=result[0].mean(), growth=growth.mean(), mortality=mortality.mean(),
                   respiration=respiration.mean(), regrowth=2*activation.mean(), mass_error=error,
                   shallow_uptake=top.mean(), deep_uptake=bottom.mean(),
                   reserves=result[1].mean(), dormant=dormant.mean(), litter=result[3].mean())
    return result, evap, top, bottom, metrics
