"""Select ring tests and interpolate fixed-duration targets from SWIG."""
import csv
from collections import Counter
import io
import sys
from zipfile import ZipFile
import numpy as np
from .swig import DATA

OUT = DATA.parent


def write(name, rows):
    with (OUT/name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def target(t, y, hour):
    if len(t)<4 or len(t)!=len(y) or not np.isfinite([t,y]).all():
        return None
    if t[0]!=0 or y[0]!=0 or np.any(np.diff(t)<=0) or np.any(np.diff(y)<0):
        return None
    if t[-1]<hour:
        return None
    depth = np.interp(hour,t,y)
    return round(depth,6) if depth>0 else None


def extract(path):
    with ZipFile(path) as z:
        def read(name):
            text = z.read('SWIG-database/'+name+'.csv').decode('latin1')
            return list(csv.reader(io.StringIO(text),delimiter=';'))
        meta, loc = read('Metadata'), read('Locations')
        times, depths = read('T_hour'), read('I_cm')
    sites = {}
    for r in loc[2:]:
        if r[1].isdigit():
            for code in range(int(r[1]),int(r[2] if r[2].isdigit() else r[1])+1):
                sites.setdefault(code, set()).add(r[0])
    countries = {r[0]:r[5].strip() for r in loc[2:]}
    rows = []
    audit = []
    exclusions = Counter()
    for r in meta[2:]:
        if len(r)<32 or r[28] not in ('1','2'):
            continue
        code = int(r[0])
        if not r[5].isdigit() or not 1<=int(r[5])<=12:
            exclusions['unknown texture'] += 1
            continue
        if len(sites.get(code,()))!=1:
            exclusions['ambiguous location'] += 1
            continue
        j = code-1
        if times[0][j]!=f'T{code:04}' or depths[0][j]!=f'I{code:04}':
            raise ValueError(code)
        pairs = [(a[j],b[j]) for a,b in zip(times[1:],depths[1:],strict=True) if a[j] or b[j]]
        try:
            t,y = np.array([[float(x.replace(',','.')) for x in pair] for pair in pairs]).T
        except ValueError:
            exclusions['missing or malformed'] += 1
            continue
        values = [target(t,y*10,h) for h in (.5,1.)]
        if not any(values):
            exclusions['duration or quality'] += 1
            continue
        def number(index, low, high):
            try:
                x = float(r[index].replace(',','.'))
                return x if low<=x<=high else ''
            except ValueError:
                return ''
        original = next(iter(sites[code]))
        if original=='68':
            rate = 10*y[-1]/t[-1]
            audit.append(dict(code=code, hours=t[-1], depth_mm=10*y[-1],
                              mean_mm_h=rate, hypothetical_cfs=rate*np.pi/304.8/3600))
        # Audited SWIG release: same coordinates and locality. The Manaus
        # pair also has identical measurements and matching soil metadata.
        if code==3645:
            exclusions['duplicate of 2356'] += 1
            continue
        site = {'69':'60', '116':'91'}.get(original,original)
        rows.append(dict(code=code, source_site=original, site=site, country={'telangana':'india','moracoo':'morocco','brasil':'brazil'}.get(countries[site].lower(),countries[site].lower()), ring=r[28], texture=r[5],
                         density=number(10,.1,2.65), carbon=number(9,0,100),
                         initial=number(14,0,1), saturation=number(13,.01,1),
                         land=r[31].strip(), ksat=number(12,.000001,10000),
                         mm30=values[0],mm60=values[1]))
    print(exclusions)
    write('ring_sites.csv', rows)
    write('california_audit.csv',audit)


if __name__=='__main__':
    extract(sys.argv[1])
