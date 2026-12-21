"""Ponded infiltration models. Time in hours, water depths in mm."""
import csv
from types import SimpleNamespace
import numpy as np
from .soil import Columns, SoilPhysics
from .swig import DATA
from .validation import Curve, folds, scores

MODELS = ('columns','green_ampt','kostiakov')


def observations():
    with DATA.open() as f:
        rows = list(csv.DictReader(f))
    curves = []
    for code in dict.fromkeys(r['code'] for r in rows):
        subset = [r for r in rows if r['code']==code]
        r = subset[0]
        if r['texture']!='2' or float(r['hours'])!=0 or float(r['mm'])!=0:
            raise ValueError(f'Unexpected profile or origin {code}')
        t, y = np.array([(float(p['hours']),float(p['mm'])) for p in subset[1:]]).T
        curves.append(Curve(code,r['site'],t,y,float(r['initial']),float(r['saturation'] or .39)))
    return curves


def green_ampt(hours, k, head):
    """Solve F - A log(1+F/A) = Kt under continuous ponding, A = psi * delta theta."""
    kt = np.asarray(hours)*k
    if np.any(kt<0) or np.any(np.asarray(head)<0):
        raise ValueError('Negative infiltration input')
    f = kt + np.sqrt(2*head*kt)
    for _ in range(10):
        ratio = f/np.maximum(head,1e-30)
        residual = f-head*np.log1p(ratio)-kt
        f -= residual*(f+head)/np.maximum(f,1e-30)
    return f


def column(initial, saturation, k):
    # Signed water relative to wilting permits drier measured initial states.
    # This is a plant-free column. No negative plant water reaches Catchment.
    shape = np.shape(k)
    world = SimpleNamespace(soil=np.zeros(shape,dtype=int), plants=None,
                            upper=np.full(shape,200*(initial-.06)),
                            lower=np.full(shape,800*(initial-.06)))
    c = Columns(world, SoilPhysics())
    c.max_u = 200*(saturation-.06)
    c.max_v = 4*c.max_u
    c.ks = 24*np.asarray(k)
    return c


def column_curve(curve, rates):
    c = column(curve.initial, curve.saturation, rates)
    result = []
    elapsed = 0.
    total = np.zeros_like(rates,dtype=float)
    for hour in curve.hours:
        while elapsed < hour:
            stop = min(hour,elapsed+1/60)
            dt = (stop-elapsed)/24
            c.redistribute(dt)
            accepted = c.budget(dt)
            c.upper += accepted
            total += accepted
            elapsed = stop
        result.append(total.copy())
    return np.array(result)


def fit(curves, train, bank):
    # Equal weight per curve in the mean squared calibration loss.
    t, y, deficit, weight = np.concatenate([
        np.column_stack((c.hours[ix], c.mm[ix], np.full(len(c.mm[ix]),c.saturation-c.initial),
                         np.full(len(c.mm[ix]),1/len(c.mm[ix]))))
        for i,ix in train for c in [curves[i]]]).T
    rates, tables = bank
    loss = sum(((tables[i][ix]-curves[i].mm[ix,None])**2).mean(axis=0) for i,ix in train)
    best = int(loss.argmin())
    # Profile the ratio psi/K. Green-Ampt is linear in K at fixed ratio.
    ratio = np.r_[0.,np.geomspace(.001,1000,601)]
    shape = green_ampt(t[:,None],1.,ratio*deficit[:,None])
    k = ((weight*y)@shape)/(weight@(shape**2))
    idx = (weight@((shape*k-y[:,None])**2)).argmin()
    # Nonnegative least squares for the two linear coefficients at each power.
    candidates = []
    for p in np.arange(.01,1,.005):
        x = np.column_stack((t**p,t))*np.sqrt(weight[:,None])
        target = y*np.sqrt(weight)
        params = np.linalg.lstsq(x,target,rcond=None)[0]
        if min(params)<0:
            params = np.array([(v@target)/(v@v) for v in x.T])
            params[np.argmin(params*np.linalg.norm(x,axis=0))] = 0
        candidates.append((np.sum((x@params-target)**2),*params,p))
    _,a,b,p = min(candidates)
    return dict(columns=(rates[best],),green_ampt=(k[idx],ratio[idx]*k[idx]),kostiakov=(a,b,p))


def predict(c, model, params):
    if model=='columns':
        return column_curve(c, np.asarray(params[0]))
    if model=='green_ampt':
        return green_ampt(c.hours,params[0],params[1]*(c.saturation-c.initial))
    if model=='kostiakov':
        a,b,p = params
        return a*c.hours**p+b*c.hours
    raise ValueError(model)


def evaluate(curves):
    rates = np.geomspace(.05,3000,501)
    bank = rates, [column_curve(c,rates) for c in curves]
    for strategy in ('later','location'):
        for train,test in folds(curves,strategy):
            parameters = fit(curves,train,bank)
            for i,ix in test:
                c = curves[i]
                for model, params in parameters.items():
                    pred = predict(c,model,params)
                    metrics = scores(c.mm[ix],pred[ix])
                    yield dict(strategy=strategy,code=c.code,site=c.site,model=model,
                               observations=len(c.mm[ix]),params=' '.join(map(str,params)),
                               relative_rmse=metrics["rmse"]/c.mm[-1], **metrics)


if __name__=='__main__':
    from .spatial_check import write
    rows = list(evaluate(observations()))
    write('transient_scores.csv',rows)
    for strategy in ('later','location'):
        for model in MODELS:
            selected = [r for r in rows if r['strategy']==strategy and r['model']==model]
            print(strategy,model,np.median([r['rmse'] for r in selected]),
                  [round(float(r['rmse']),1) for r in selected])
