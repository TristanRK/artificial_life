"""Timed daily rainfall and surface infiltration on the H04b.4 grid."""
from dataclasses import dataclass, replace
import numpy as np
from .hydrology import Sheet, route

DAY = 86400


@dataclass(frozen=True)
class Storm:
    """Distribute the day's rain uniformly over a specified window in seconds."""
    duration: int
    start: int = 0
    interval: int = 60
    entry_scale: float = 1.

    def __post_init__(self):
        if not np.isfinite(self.entry_scale) or self.entry_scale < 0:
            raise ValueError('Invalid entry multiplier')
        if (any(type(x) is not int for x in (self.start, self.duration, self.interval))
                or self.start < 0 or self.duration <= 0 or self.start+self.duration > DAY
                or not 1 <= self.interval <= DAY):
            raise ValueError('Storm and coupling interval must fit one day')

    def depth(self, mm_per_hour):
        if not np.isfinite(mm_per_hour) or mm_per_hour < 0:
            raise ValueError('Invalid rainfall intensity')
        return mm_per_hour * self.duration / 3600


def infiltrate(z, initial, rain, limit, boundary, stage, sheet, storm, record=None, *, columns=None):
    """Return end surface, infiltration, outgoing flow and mean export in mm.

    Rain may be a spatial field for isolated run-on tests. The daily model
    supplies a scalar. The soil entry capacity is a daily rate in mm/day.
    """
    if sheet.seconds != DAY or sheet.relaxation:
        raise ValueError('Timed storms require a full day of strict sheet routing')
    if not (np.isfinite(rain).all() and np.min(rain) >= 0 and
            np.isfinite(limit).all() and np.min(limit) >= 0):
        raise ValueError('Rain and entry capacity must be finite and nonnegative')
    limit = np.asarray(limit)*storm.entry_scale
    surface = np.array(initial, dtype=float, copy=True)
    entry = np.zeros_like(initial, dtype=float)
    flow = entry.copy()
    export = peak = 0.
    end = storm.start + storm.duration
    rain_rate = np.asarray(rain)/storm.duration
    if columns is not None and storm.entry_scale != 1:
        raise ValueError('Choose soil conductivity instead of a daily entry multiplier')
    can_absorb = columns is None and np.all(rain_rate <= limit/DAY)
    dry = not np.any(rain_rate)
    t = 0
    while t < DAY:
        raining = storm.start <= t < end
        stop = storm.start if t < storm.start else end if raining else DAY
        dt = min(stop-t, storm.interval)
        # With no standing water, rain at or below local entry capacity
        # can be integrated exactly until the next forcing change.
        if not surface.any() and (not raining or can_absorb or dry):
            dt = stop-t
            if columns is not None and columns.mobile():
                dt = min(dt, 900)
        supply = rain_rate*dt if raining else 0.
        wet = surface + supply
        if columns is None:
            budget = limit*(dt/DAY)
        else:
            columns.redistribute(dt/DAY)
            budget = columns.budget(dt/DAY)
        absorbed = np.minimum(wet, budget)
        surface = wet-absorbed
        out = 0.
        if surface.any():
            surface, moved, out = route(z, surface, boundary, stage,
                                        sheet=replace(sheet, seconds=dt))
            flow += moved
            # Incoming water can use only unspent capacity in this interval.
            runon = np.minimum(surface, budget-absorbed)
            surface -= runon
            absorbed += runon
        if columns is not None:
            columns.upper += absorbed
        entry += absorbed
        export += out
        peak = max(peak, out*3600/dt)
        t += dt
        if record is not None:
            record.append(dict(second=t, export=export, rate=out*3600/dt,
                               infiltration=entry.mean(), ponded=surface.mean()))
    return surface, entry, flow, export, peak
