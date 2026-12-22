"""Phase 2D.5 paired backend timing including snapshots and JSON encoding."""
import json
from time import perf_counter
from statistics import median
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from .ecosystem import EcosystemLab, pack_frame
from landscape.spatial_check import write


def measure(lab, days):
    start = perf_counter()
    frame = lab.handle(dict(op='advance', days=days))
    built = perf_counter()
    payload = json.dumps(frame, separators=(',',':'), ensure_ascii=False, allow_nan=False).encode()
    encoded = perf_counter()
    packed = pack_frame(frame)
    end = perf_counter()
    return ((built-start)*1000, (encoded-built)*1000, (end-encoded)*1000,
            (encoded-start)*1000, (built-start+end-encoded)*1000, len(payload), len(packed))


def benchmark():
    rows = []
    with TemporaryDirectory() as tmp, patch('lab.ecosystem.SAVES', Path(tmp)):
        lab = EcosystemLab()
        for n in (12,24,48):
            lab.reset(0,n,365)
            measure(lab,365)
            for days in (1,5,30,365):
                samples = [measure(lab,days) for _ in range(3 if days==365 else 10)]
                build,encode,pack,total,fast,size,packed = map(median,zip(*samples))
                rows.append(dict(n=n,days=days,batches=len(samples),step_frame_ms=build,
                                 json_ms=encode,pack_ms=pack,json_total_ms=total,packed_total_ms=fast,
                                 slowest_packed_ms=max(v[4] for v in samples),
                                 json_bytes=size,packed_bytes=packed))
    return rows


if __name__=='__main__':
    write('ecosystem_benchmark.csv',benchmark())
