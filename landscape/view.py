"""Export a portable HTML viewer from the paired pilot checkpoints."""
import base64
import json
from pathlib import Path
import struct
import sys
import zlib
import numpy as np
from . import World
from .pilot import spectrum

NAMES = ['full','fixed','local','neither']
DAYS = [0,30,60,100,150,200,250,300,365]
COLORS = [['f7e7be','d4b779','86a35d','367252','103f39'],
          ['f7e7be','d5c7a2','8bc6bd','398996','14395e']]


def png(field, low, high, palette):
    def chunk(tag, data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    rgb = np.array([list(bytes.fromhex(c)) for c in palette])
    lut = np.array([np.interp(np.linspace(0,4,256),range(5),channel)
                    for channel in rgb.T],dtype='uint8').T
    scale = (field-low)/(high-low) if high>low else np.zeros_like(field)
    pixels = np.rint(scale*255).astype('uint8')
    raw = b''.join(b'\0'+row.tobytes() for row in pixels)
    header = struct.pack('>IIBBBBB',len(field),len(field),8,3,0,0,0)
    data = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'PLTE',lut.tobytes())
            +chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
    return base64.b64encode(data).decode()


def export(folder, output):
    worlds = [[World.load(folder/f'{name}-{day}.npz') for name in NAMES] for day in DAYS]
    data = []
    for i in [2,1,0]:
        palette = COLORS[int(i!=2)]
        low = min(w.fields[i].min() for row in worlds for w in row)
        high = max(w.fields[i].max() for row in worlds for w in row)
        frames = []
        for row in worlds:
            maps = []
            for w in row:
                f = w.fields[i]
                maps.append(dict(img=png(f,low,high,palette),sd=f.std(),mean=f.mean()))
            frames.append(maps)
        data.append(dict(low=low,high=high,frames=frames,colors=palette))
    html = Path(__file__).with_name('viewer.html').read_text()
    output.write_text(html.replace('/*DATA*/null',json.dumps(data)))
    for name,w in zip(NAMES,worlds[-1]):
        print(name, 'mean, SD, spacing, band fraction',w.fields[2].mean(),
              w.fields[2].std(),*spectrum(w.fields[2],w.cfg.h))
        print({key:max(abs(r[key]) for r in w.history) for key in
               ('step_water_error','step_plant_error','water_error','plant_error')})


if __name__=='__main__':
    export(Path(sys.argv[1]),Path(sys.argv[2]))
