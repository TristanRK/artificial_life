import concurrent.futures
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

os.chdir(Path(__file__).resolve().parent)
results = {}
commands = {'python': [sys.executable, 'model.py'],
            'numpy': [sys.executable, 'model.py'],
            'julia': ['julia', '--startup-file=no', '-t1', 'model.jl']}


def measure(name, case):
    cmd = commands[name] + list(map(str, case))
    if name == 'numpy':
        cmd.append('numpy')
    start = time.perf_counter()
    # Collect each child's own peak RSS, including concurrent runs.
    with tempfile.TemporaryFile(mode='w+') as output:
        with subprocess.Popen(cmd, stdout=output) as proc:
            _, status, usage = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(status)
            if proc.returncode:
                raise subprocess.CalledProcessError(proc.returncode, cmd)
        wall = time.perf_counter()-start
        output.seek(0)
        rows = [line.split() for line in output]
    if len(rows) != 4 or any(r[1:] != rows[0][1:] for r in rows):
        raise ValueError(rows)
    rss = usage.ru_maxrss * (1 if sys.platform == 'darwin' else 1024)
    return dict(times=[float(r[0]) for r in rows], checksum=float(rows[0][1]),
                pairs=int(rows[0][2]), wall=wall, rss_bytes=rss)


def validate(row, ref):
    if row['pairs'] != ref['pairs'] or not math.isclose(
            row['checksum'], ref['checksum'], rel_tol=1e-12):
        raise ValueError((row, ref))


with tempfile.TemporaryDirectory() as tmp:
    for name, flags in [('cpp', 'clang++ -O3 -ffp-contract=off -std=c++17 model.cpp'),
                        ('rust', 'rustc -O model.rs')]:
        commands[name] = [tmp+'/'+name]
        start = time.perf_counter()
        subprocess.run(flags.split()+['-o', *commands[name]], check=True)
        results[name+'_build_s'] = time.perf_counter()-start
    for case in [(32, 2000, 12), (100, 1000, 50), (500, 0, 50), (500, 100000, 50)]:
        group = results[str(case)] = {}
        for name in commands:
            if name == 'python' and case[0] > 100:
                continue
            row = group[name] = measure(name, case)
            validate(row, next(iter(group.values())))
            print(case, name, statistics.median(row['times'][1:]), row['rss_bytes'], flush=True)
    for name in ('julia', 'cpp', 'rust'):
        for workers in (1, 2):
            start = time.perf_counter()
            with concurrent.futures.ThreadPoolExecutor(workers) as pool:
                rows = list(pool.map(lambda _: measure(name, case), range(2)))
            results[f'{name}_{workers}_workers_s'] = time.perf_counter()-start
            for row in rows:
                validate(row, group[name])
Path('results').mkdir(exist_ok=True)
Path('results/local.json').write_text(json.dumps(results, indent=2)+'\n')
