"""Ponded infiltration diagnostic for FAO field measurements, table 4."""
import numpy as np
from .hydrology import Catchment
from .soil import Columns, SoilPhysics

# Cumulative minutes and mm, https://www.fao.org/4/T0231E/T0231E05.htm
MINUTES = np.array([1,2,4,6,10,20,30,60,120,180,240,360,480,600,960,1140,1320,1480])
OBSERVED = np.array([4,5,6,7,8,10,11,14,18,21,24,29,34,38,50,56,61,65])
TRAIN = MINUTES <= 480


def fit():
    # Run all candidate rates and texture assumptions in parallel columns.
    rates = np.geomspace(.1, 100, 301)
    w = Catchment(n=3)
    w.soil = np.broadcast_to(np.arange(3)[:,None], (3, len(rates)))
    w.upper = np.zeros_like(w.soil, dtype=float)
    w.lower = w.upper.copy()
    cols = Columns(w, SoilPhysics())
    cols.upper = .5*cols.fc
    cols.lower = 2*cols.fc
    cols.ks = 24*rates
    cumulative = np.zeros_like(w.upper)
    records = []
    for minute in range(1, MINUTES[-1]+1):
        cols.redistribute(1/1440)
        flux = cols.budget(1/1440)
        cols.upper += flux
        cumulative += flux
        if minute in MINUTES:
            records.append(cumulative.copy())
    curves = np.array(records)
    errors = curves[TRAIN]-OBSERVED[TRAIN,None,None]
    best = (errors**2).mean(axis=0).argmin(axis=1)
    return rates[best], curves[:,np.arange(3),best]


def empirical():
    # Modified Kostiakov curve as an independent shape comparison.
    t = MINUTES/60
    candidates = []
    for power in np.arange(.01,1,.001):
        design = np.column_stack((t**power,t))
        a, b = np.linalg.lstsq(design[TRAIN], OBSERVED[TRAIN], rcond=None)[0]
        if min(a,b) >= 0:
            prediction = a*t**power+b*t
            candidates.append((((prediction-OBSERVED)[TRAIN]**2).mean(), a,b,power,prediction))
    return min(candidates, key=lambda row: row[0])


def rmse(prediction, mask):
    return np.sqrt(np.mean((prediction[mask]-OBSERVED[mask])**2))


if __name__ == '__main__':
    rates, curves = fit()
    for rate, prediction in zip(rates, curves.T):
        print(rate, rmse(prediction, TRAIN), rmse(prediction, ~TRAIN), prediction[-1])
    _,a,b,p,curve = empirical()
    print('empirical', a,b,p,rmse(curve, TRAIN),rmse(curve, ~TRAIN),curve[-1])
