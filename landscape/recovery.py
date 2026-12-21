"""Run python3 -m landscape.recovery to replay the 4 × 4 clearance."""
from concurrent.futures import ProcessPoolExecutor
from .variability import scenario, field_groups, association, write
from .dispersal import step, occupied, GAP


def run(job):
    weather, pattern, treatment = job
    w, settings = scenario('patch',weather,pattern,association(field_groups()))
    rows = []
    for _ in range(3650):
        step(w,settings,treatment)
        if w.day%365 in (1,120,0) and w.day>365:
            a,b = w.plants[:3].sum(axis=0)
            rows.append(dict(weather=weather,pattern=pattern,treatment=treatment,
                             year=(w.day-1)//365+1,day=(w.day-1)%365+1,
                             occupied=occupied(w.plants),
                             shallow=int((a[GAP]>.01).sum()),deep=int((b[GAP]>.01).sum()),
                             shared=int(((a[GAP]>.01)&(b[GAP]>.01)).sum()),
                             living=(a+b)[GAP].mean(),valley=(a+b).mean(),residual=w.residual()))
    return rows


if __name__=='__main__':
    jobs = [(w,p,t) for w in range(3) for p in range(3)
            for t in ('none','local','mobile')]
    with ProcessPoolExecutor(max_workers=4) as pool:
        write('recovery.csv',[r for rows in pool.map(run,jobs) for r in rows])
