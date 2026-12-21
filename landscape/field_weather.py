"""Prepare field weather and soil observations. See Environment.md for sources."""
import csv
import json
import math
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean
from .spatial_check import OUT, write

POWER = ('PRECTOTCORR','T2M','T2M_MIN','T2M_MAX','RH2M','WS2M','ALLSKY_SFC_SW_DWN')
DEPTHS = (5,10,20,50,100)


def wind2(speed,height):
    return speed*4.87/math.log(67.8*height-5.42)


def demand(day,lat,elevation,low,high,rh,wind,solar):
    """FAO-56 daily ET0 (mm), using mean RH per equation 19."""
    if not (-70<=low<=high<=65 and 0<=rh<=100 and 0<=wind<100 and 0<=solar<60):
        raise ValueError('Missing or invalid meteorology')
    def saturation(t):
        return .6108*math.exp(17.27*t/(t+237.3))
    t = (low+high)/2
    es = (saturation(low)+saturation(high))/2
    ea = es*rh/100
    delta = 4098*saturation(t)/(t+237.3)**2
    gamma = .000665*101.3*((293-.0065*elevation)/293)**5.26
    angle = 2*math.pi*day.timetuple().tm_yday/365
    phi = math.radians(lat)
    dec = .409*math.sin(angle-1.39)
    sunset = math.acos(-math.tan(phi)*math.tan(dec))
    ra = 1440/math.pi*.082*(1+.033*math.cos(angle))*(
        sunset*math.sin(phi)*math.sin(dec)+math.cos(phi)*math.cos(dec)*math.sin(sunset))
    clear = (.75+2e-5*elevation)*ra
    longwave = 4.903e-9*((high+273.16)**4+(low+273.16)**4)/2*(
        .34-.14*math.sqrt(ea))*(1.35*min(1,solar/clear)-.35)
    net = .77*solar-longwave
    return max(0.,(.408*delta*net+gamma*900/(t+273)*wind*(es-ea))/(delta+gamma*(1+.34*wind)))


def weather(day,lat,z,rain,temp,low,high,rh,wind,solar):
    if not (0<=rain<1000 and low<=temp<=high):
        raise ValueError(f'Invalid weather on {day}')
    return dict(date=day.isoformat(),rain_mm=rain,temp_c=temp,tmin=low,tmax=high,rh=rh,
                wind2=round(wind,5),solar=solar,
                demand_mm=round(demand(day,lat,z,low,high,rh,wind,solar),5))


def hatfield(path):
    params = json.loads(Path(path).read_text())['properties']['parameter']
    for i in range(730):
        day = date(2016,9,1)+timedelta(days=i)
        yield weather(day,-25.75,1372,*(params[k][day.strftime('%Y%m%d')] for k in POWER))


def stillwater(daily,sub,year=2022,*,lead=0):
    wind = defaultdict(dict)
    with open(sub) as f:
        for line in f:
            r = line.split()
            if r[0]!='53926':
                raise ValueError('Unexpected station')
            if r[22]=='0' and float(r[21])>=0:
                # Midnight ends the final interval of the preceding local day.
                day = date.fromisoformat(r[3])-timedelta(days=int(r[4]=='0000'))
                wind[day][r[4]] = float(r[21])
    with open(daily) as f:
        index = {r[1]:r for r in map(str.split,f)}
    for i in range(153+lead):
        day = date(year,5,1)+timedelta(days=i-lead)
        r = index[day.strftime('%Y%m%d')]
        if i<lead and day in (date(2022,4,21),date(2023,3,4)) and r[0]=='53926' and float(r[9])==0:
            yield dict(date=day.isoformat(),rain_mm=0.,demand_mm=None)
            continue
        if r[0]!='53926' or len(wind[day])!=288:
            raise ValueError(f'Incomplete station day {day}')
        row = weather(day,36.12,890*.3048,float(r[9]),float(r[7] if float(r[8])==-9999 else r[8]),float(r[6]),float(r[5]),
                      float(r[17]),wind2(mean(wind[day].values()),1.5),float(r[10]))
        for depth,value in zip(DEPTHS,r[18:23]):
            if float(value)!=-99 and not 0<=float(value)<=1:
                raise ValueError('Invalid soil moisture')
            row[f'vwc{depth}'] = '' if float(value)==-99 else float(value)
        yield row


def read(name):
    with (OUT/name).open() as f:
        return list(csv.DictReader(f))


def export_lab(rows):
    season = [r for r in rows if '2016-10-01'<=r['date']<='2017-09-30']
    if len(season)!=365:
        raise ValueError('Expected a complete model year')
    write('hatfield_lab.csv',[dict(day=i,rain_mm=r['rain_mm'],demand_mm=r['demand_mm'],
                                    temp_c=r['temp_c']) for i,r in enumerate(season,1)])


if __name__=='__main__':
    if len(sys.argv)>1:
        power,daily,sub = sys.argv[1:]
        write('hatfield_weather.csv',list(hatfield(power)))
        write('stillwater.csv',list(stillwater(daily,sub)))
    export_lab(read('hatfield_weather.csv'))
