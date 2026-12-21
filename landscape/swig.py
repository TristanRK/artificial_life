"""Extract the SWIG double-ring subset from the original PANGAEA archive."""
import csv
import io
from pathlib import Path
import sys
from zipfile import ZipFile

DATA = Path(__file__).resolve().parents[1]/'docs/landscape/seasonal/swig.csv'


def extract(path):
    with ZipFile(path) as z:
        def read(name):
            raw = z.read('SWIG-database/'+name+'.csv').decode('latin1')
            return list(csv.reader(io.StringIO(raw), delimiter=';'))
        metadata, locations = read('Metadata'), read('Locations')
        times, entries = read('T_hour'), read('I_cm')
    rows = []
    for row in metadata[2:]:
        if len(row)<29 or row[28]!='1' or row[5] not in ('2','8','11') or not row[14]:
            continue
        code = int(row[0])
        site = next(r[0] for r in locations if r[1].isdigit() and r[2].isdigit()
                    and int(r[1])<=code<=int(r[2]))
        def series(table, prefix):
            index = table[0].index(f'{prefix}{code:04}')
            return [r[index].replace(',','.') for r in table[1:]]
        for t, depth in zip(series(times, 'T'),series(entries, 'I'),strict=True):
            if t or depth:
                rows.append([site,code,row[5],row[14].replace(',','.'),
                             row[13].replace(',','.'),float(t),round(float(depth)*10,6)])
    with DATA.open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['site','code','texture','initial','saturation','hours','mm'])
        writer.writerows(rows)


if __name__=='__main__':
    extract(sys.argv[1])
