"""Print warm medians after checking completeness of the saved runs."""
import json
from pathlib import Path
from statistics import median

root = Path(__file__).parent
data = json.loads((root/'timings.json').read_text())
rows = {}
checks = {}
for r in data:
    key = r['animals'], r['n'], r['threads']
    assert checks.setdefault(key[:2],r['checksum']) == r['checksum']
    assert len(r['milliseconds']) == 6
    rows.setdefault(key,{})[r['name']] = median(r['milliseconds'][1:])
assert len(data)==56 and len(rows)==14
for key,row in sorted(rows.items()):
    print(*key, *(round(row[k],3) for k in ['cpp','rust','julia','numba']))
for key,row in json.loads((root/'spatial.json').read_text()).items():
    print(key, {k:round(median(v),3) for k,v in row['milliseconds'].items()})
