"""Shared curve validation. Independent units are tests, grouped by location."""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Curve:
    code: str
    site: str
    hours: np.ndarray
    mm: np.ndarray
    initial: float
    saturation: float

    def __post_init__(self):
        if not (self.mm.shape==self.hours.shape and self.hours.ndim==1
                and len(self.hours)>=4 and self.hours[0]>0 and self.mm[0]>=0
                and np.isfinite(self.hours).all() and np.isfinite(self.mm).all()
                and (np.diff(self.hours)>0).all() and (np.diff(self.mm)>=0).all()
                and 0<=self.initial<self.saturation<=1):
            raise ValueError(f'Invalid observations for {self.code}')


def folds(curves, strategy):
    for i, curve in enumerate(curves):
        if strategy=='later':
            cut = int(.6*len(curve.hours))
            yield [(i,slice(0,cut))], [(i,slice(cut,None))]
        elif strategy=='location':
            if any(c.site==curve.site for c in curves[:i]):
                continue
            train = [(j,slice(None)) for j,c in enumerate(curves) if c.site!=curve.site]
            if not train:
                raise ValueError('Location validation requires multiple sites')
            yield train, [(j,slice(None)) for j,c in enumerate(curves) if c.site==curve.site]
        else:
            raise ValueError(strategy)


def scores(observed, predicted):
    errors = np.asarray(predicted)-observed
    if errors.shape != observed.shape or not np.isfinite(errors).all():
        raise ValueError('Invalid prediction')
    return dict(rmse=np.sqrt(np.mean(errors**2)), mae=np.mean(abs(errors)),
                bias=errors.mean(), final_error=errors[-1])
