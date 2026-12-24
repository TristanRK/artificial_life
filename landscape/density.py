"""2D.2 shared canopy and local water. Pools in g/m², water in mm (= litres/m²)."""
import numpy as np
from .plants import allocate


# Demand coefficient, shallow and deep fractions, growth per litre,
# maximum stress loss and reserve allocation. Keep explicit layer weights
# to reproduce the original fast strategy down to floating-point rounding.
TRAITS = {
    'fast':          (.8, .85, .15, 3., .060, .12),
    'saver':         (.6, .35, .65, 2.5, .009, .32),
    'fast_deep':     (.8, .35, .65, 3., .060, .12),
    'saver_shallow': (.6, .85, .15, 2.5, .009, .32),
    'fast_deep_uptake': (.8, .35, .65, 3., .060, .12),
    'fast_deep_signal': (.8, .85, .15, 3., .060, .12),
}


# Only the two diagnostic controls decouple uptake and dormancy cues.
CUES = {'fast_deep_uptake': (.85, .15), 'fast_deep_signal': (.35, .65)}


def establish(shape, strategies=('fast',)):
    if (not strategies or len(set(strategies)) != len(strategies)
            or any(name not in TRAITS for name in strategies)):
        raise ValueError('Expected distinct known density strategies')
    return np.broadcast_to(np.array([150., 50., 5., 0.])[:, None, None, None],
                           (4, len(strategies), *shape)).copy()/len(strategies)


def advance(state, upper, lower, demand, canopy, strategies=('fast',), growth_scale=1.,
            demand_scale=1., stress_scale=1., storage_scale=1.):
    """Return new pools and source debits. The catchment applies debits once."""
    shoot, reserve, tissue, litter = state
    if shoot.shape != (len(strategies), *upper.shape):
        raise ValueError('Strategy count does not match plant pools')
    if any(not np.isfinite(scale) or scale <= 0
           for scale in (growth_scale, demand_scale, stress_scale, storage_scale)):
        raise ValueError('Plant-rate scales must be positive')
    rate, root_u, root_v, efficiency, stress_loss, storage = np.array(
        [TRAITS[name] for name in strategies]).T[:,:,None,None]
    rate = rate * demand_scale
    efficiency = efficiency * growth_scale
    stress_loss = stress_loss * stress_scale
    storage = storage * storage_scale
    total = shoot.sum(axis=0)
    fraction = np.divide(shoot,total,out=np.zeros_like(shoot),where=total>0)
    requests = rate*demand*canopy*fraction
    evap = np.minimum(upper, demand-requests.sum(axis=0))
    top, shallow = allocate(upper-evap, root_u*requests)
    bottom, deep = allocate(lower, root_v*requests)
    uptake = shallow+deep
    cue_u, cue_v = np.array([CUES.get(name, TRAITS[name][1:3])
                             for name in strategies]).T[:,:,None,None]
    wet = cue_u*(upper-evap-top)+cue_v*(lower-bottom)>2
    stress = np.clip(1-uptake/np.maximum(requests,1e-30),0,1)
    growth = efficiency*uptake*np.maximum(0,1-total/400)
    loss = shoot*(.008+stress_loss*stress)

    # Match the 2C.6e fractional tissue control. Old tissue pays before growth.
    supported = np.minimum(tissue, reserve/.012)
    respiration = .012*supported
    reserve = np.maximum(0., reserve-respiration)
    surviving = supported*(1-.002)
    activation = np.minimum(reserve, surviving*.12)*((shoot<15)&wet)
    reserve -= activation
    support = shoot/np.maximum(150.,total)
    bank = np.minimum(storage*growth,np.maximum(0.,50*support-reserve))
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
    def spatial_mean(x):
        return x.sum(axis=0).mean()

    metrics = dict(shoots=spatial_mean(result[0]), growth=spatial_mean(growth),
                   mortality=spatial_mean(mortality), respiration=spatial_mean(respiration),
                   regrowth=2*spatial_mean(activation), mass_error=error,
                   shallow_uptake=top.mean(), deep_uptake=bottom.mean(),
                   reserves=spatial_mean(result[1]), dormant=spatial_mean(dormant),
                   litter=spatial_mean(result[3]))
    if strategies != ('fast',):
        for i, name in enumerate(strategies):
            for key, values in (('shoots',result[0]), ('shallow',shallow), ('deep',deep),
                                ('growth',growth), ('respiration',respiration),
                                ('regrowth',2*activation), ('dormant',dormant)):
                metrics[name+'_'+key] = values[i].mean()
    return result, evap, top, bottom, metrics
