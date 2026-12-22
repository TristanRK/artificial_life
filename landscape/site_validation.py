"""Frozen Stillwater comparison. See SiteProtocol.md."""
import sys
from datetime import date, timedelta
import numpy as np
from .boundaries import replay, read, write, layers
from .field_weather import DEPTHS


def spring_data(path,year):
    with open(path) as f:
        records = {r[1]:r for r in map(str.split,f)}
    rows = []
    for r in read('antecedent.csv'):
        if not r['date'].startswith(str(year)):
            continue
        raw = records[r['date'].replace('-','')]
        if raw[0]!='53926':
            raise ValueError('Unexpected station')
        for depth,value in zip(DEPTHS,raw[18:23]):
            if float(value)!=-99 and not 0<=float(value)<=1:
                raise ValueError('Invalid moisture')
            r[f'vwc{depth}'] = '' if float(value)==-99 else float(value)
        rows.append(r)
    return rows


def compare(year,data,spring=False,*,short=False):
    start = date(year,3,2) if spring else date(year,5,1)
    if short:
        start = date(2024,6,3)
    end = date(year,4,30) if spring else date(year,9,30)
    if [r['date'] for r in data]!=[(start+timedelta(days=i)).isoformat()
                                  for i in range((end-start).days+1)]:
        raise ValueError('Incomplete dates')
    if not spring and not np.isfinite(layers(data[0])).all():
        raise ValueError('Missing initial observation')
    daily,summary = [],[]
    for boundary in ('restricted','free'):
        def trace(r,obs,sim,f):
            for i,label in enumerate(('upper','lower')):
                daily.append(dict(date=r['date'],boundary=boundary,layer=label,
                                  observed=obs[i] if np.isfinite(obs[i]) else '',
                                  predicted=sim[i],rain=f['rain'],drain=f['drainage']))
        result = replay((year,2,4,boundary,False,150),data=data,trace=trace,spring=spring)
        for i,label in enumerate(('upper','lower')):
            obs = np.array([r['observed'] for r in daily if r['boundary']==boundary
                            and r['layer']==label and r['observed']!=''])
            if not len(obs):
                raise ValueError('No valid observations')
            summary.append(dict(year=year,boundary=boundary,layer=label,n=len(obs),
                                mae=result[label+'_mae'],bias=result[label+'_bias'],
                                persistence='' if spring else 100*np.mean(abs(obs-layers(data[0])[i]))))
    return daily,summary


if __name__=='__main__':
    if len(sys.argv)==3:
        write('spring_probes.csv',spring_data(sys.argv[1],2022)+spring_data(sys.argv[2],2023))
    spring = read('spring_probes.csv')
    runs = [compare(y,[r for r in spring if r['date'].startswith(str(y))],True)
            for y in (2022,2023)]
    write('spring_trace.csv',runs[0][0]+runs[1][0])
    write('spring_scores.csv',runs[0][1]+runs[1][1])
    if len(sys.argv)==1:
        data = read('stillwater_2024.csv')
        first = next(i for i,r in enumerate(data) if np.isfinite(layers(r)).all())
        days,scores = compare(2024,data[first:],short=True)
        write('short_trace.csv',days)
        write('short_scores.csv',scores)
        days,scores = compare(2020,read('stillwater_2020.csv'))
        write('validation_trace.csv',days)
        write('validation_scores.csv',scores)
