"""Prepare March 2 to April 30 weather from two annual NOAA file pairs."""
import sys
from .field_weather import stillwater, write


def prepare(paths):
    rows = []
    for year,daily,sub in [(2022,*paths[:2]),(2023,*paths[2:])]:
        data = list(stillwater(daily,sub,year,lead=60))
        for i,r in enumerate(data[:60]):
            missing = r['demand_mm'] is None
            demand = (data[i-1]['demand_mm']+data[i+1]['demand_mm'])/2 if missing else r['demand_mm']
            rows.append(dict(date=r['date'],rain_mm=r['rain_mm'],demand_mm=demand,
                             interpolated=int(missing)))
    write('antecedent.csv',rows)


if __name__=='__main__':
    prepare(sys.argv[1:])
