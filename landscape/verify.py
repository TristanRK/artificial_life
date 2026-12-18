"""Long-running verification gates for L01."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile
import numpy as np
from . import World, Config


def mode(pair):
    h,steps = pair
    n = 400//h
    y,x = (np.indices((n,n))+.5)*h
    wave = np.cos(2*np.pi*(5*x+7*y)/400)
    fields = np.array([np.full_like(x,9.9),np.full_like(x,5.),4+.0004*wave])
    w = World(Config(n=n,h=h,steps=steps),fields=fields)
    amplitudes = []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'day30.npz'
        for day in range(1,101):
            w.run(1)
            if day==30 and pair==(2,128):
                w.save(path)
            if day>=40:
                amplitudes.append(abs(np.mean((w.fields[2]-4)*wave))*2)
        if path.exists():
            resumed = World.load(path).run(70)
            np.testing.assert_array_equal(w.fields,resumed.fields)
            assert w.history==resumed.history
    rate = np.polyfit(np.arange(40,101),np.log(amplitudes),1)[0]
    expected = steps*np.log1p(.026401/steps)
    print(pair,rate,expected,flush=True)
    if abs(rate/expected-1)>.02:
        raise ArithmeticError('Mode slope outside tolerance')
    return dict(h=h,steps=steps,rate=rate,expected=expected)


if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        print(json.dumps(list(pool.map(mode,[(2,128),(2,256),(1,512)])),indent=2))
