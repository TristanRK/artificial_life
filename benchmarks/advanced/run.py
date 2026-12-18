import json
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys
import tempfile

os.chdir(Path(__file__).parent)
os.environ['NUMBA_NUM_THREADS'] = '8'
cases = [(n, 1, 0) for n in (100,500,1000,2000)]
cases += [(n, 1, 1) for n in (32,100,316,1000)]
cases += [(1000, threads, mode) for threads in (2,4,8) for mode in (0,1)]
rng = random.Random(42)
rng.shuffle(cases)
results = []
checks = {}
with tempfile.TemporaryDirectory() as tmp:
    cpp, rust = tmp+'/cpp', tmp+'/rust'
    subprocess.run(['clang++','-O3','-std=c++17','kernel.cpp','-o',cpp],check=True)
    subprocess.run(['rustc','-O','kernel.rs','-o',rust],check=True)
    for n, threads, mode in cases:
        cmds = {'cpp':[cpp], 'rust':[rust], 'numba':[sys.executable,'kernel.py'],
                'julia':['julia','--startup-file=no',f'-t{threads}','kernel.jl']}
        for name in rng.sample(list(cmds),4):
            args = cmds[name]+list(map(str,(n,threads,mode)))
            lines = subprocess.check_output(args,text=True).splitlines()
            times, sums = zip(*(line.split() for line in lines))
            if len(lines)!=6 or set(sums)!={checks.setdefault((n,mode),sums[0])}:
                raise ValueError((args,lines,checks))
            ms = [float(t)*1000 for t in times]
            results.append(dict(name=name,n=n,threads=threads,animals=mode,
                                checksum=int(sums[0]),milliseconds=ms))
            print(n,threads,mode,name,round(statistics.median(ms[1:]),3),flush=True)
            Path('timings.json').write_text(json.dumps(results,indent=2)+'\n')
