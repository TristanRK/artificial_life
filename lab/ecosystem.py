"""Two synchronized integrated catchments per local browser session."""
from datetime import datetime
import json
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, BadZipFile
import numpy as np
from landscape.integrated import Integrated
from landscape.weather import calendar

SAVES = Path(__file__).parent/'saves'/'ecosystem'


def pack_frame(frame):
    """Little-endian float64 maps and histories following an aligned JSON header."""
    header = frame.copy()
    chunks = []
    for side in ('active','control'):
        plot = header[side] = frame[side].copy()
        layers = plot.pop('layers')
        series = plot.pop('series')
        plot['keys'] = list(layers)
        plot['samples'] = len(series)
        chunks.append(np.asarray(list(layers.values()),dtype='<f8').tobytes())
        chunks.append(np.asarray(series,dtype='<f8').tobytes())
    raw = json.dumps(header,allow_nan=False,separators=(',',':')).encode()
    pad = b' '*(-(4+len(raw))%8)
    return b''.join([struct.pack('<I',len(raw)+len(pad)),raw,pad,*chunks])


def snapshot(w):
    shoots, reserve, buds, litter = w.plants
    total = shoots.sum(axis=0)
    layers = dict(total=total, fast=shoots[0], saver=shoots[1],
                  composition=np.divide(shoots[1],total,out=np.full_like(total,-1.),where=total>.01),
                  reserve=reserve.sum(axis=0), buds=buds.sum(axis=0), litter=litter.sum(axis=0),
                  elevation=w.z, soil=w.soil, upper=w.upper, lower=w.lower,
                  water=w.upper+w.lower)
    last = w.history[-1] if w.history else {}
    recent = w.history[-730:]
    return dict(layers={k:v.ravel().tolist() for k,v in layers.items()},
                movement=w.movement, barrier=w.barrier, dry=max(0,w.dry_until-w.day),
                biomass=float(total.mean()), coverage=float(100*(total>.01).mean()),
                moisture=float(layers['water'].mean()), uptake=last.get('uptake',0.),
                rain=last.get('rain',0.), residual=w.residual(),
                series=[[d['day'],d['fast_shoots'],d['saver_shoots'],d['uptake'],d['storage']]
                        for d in recent])


class EcosystemLab:
    def __init__(self):
        self.reset(0,12,120)

    def reset(self,seed,n,day):
        if (type(seed) is not int or not 0<=seed<=999999 or type(n) is not int
                or n not in (12,24,48) or type(day) is not int or day not in (0,120,365)):
            raise ValueError('Choose a supported grid, starting day and whole-number seed')
        w = Integrated(n=n,strategies=('fast','saver'))
        w.configure(dict(weather='seasonal',climate_seed=seed))
        w.run(day)
        w.set_movement('both')
        self.world, self.control, self.fork = w, w.branch(), day

    def saves(self):
        return sorted((p.stem for p in SAVES.glob('Day *.zip')),reverse=True)

    def save(self):
        SAVES.mkdir(parents=True,exist_ok=True)
        name = datetime.now().strftime(f'Day {self.world.day} - %Y%m%d-%H%M%S-%f')
        with TemporaryDirectory(dir=SAVES) as folder:
            root = Path(folder)
            with ZipFile(root/'pair.zip','w') as archive:
                archive.writestr('fork',str(self.fork))
                for key,w in [('active',self.world),('control',self.control)]:
                    w.save(root/key)
                    archive.write(root/key,key)
            (root/'pair.zip').rename(SAVES/(name+'.zip'))
        return name

    def load(self,name):
        if name not in self.saves():
            raise ValueError('Unknown ecosystem checkpoint')
        with TemporaryDirectory() as folder, ZipFile(SAVES/(name+'.zip')) as archive:
            fork = int(archive.read('fork'))
            worlds = []
            for key in ('active','control'):
                path = Path(folder)/key
                path.write_bytes(archive.read(key))
                worlds.append(Integrated.load(path))
        w,c = worlds
        if (w.day!=c.day or not 0<=fork<=w.day or w.z.shape!=c.z.shape
                or w.strategies!=('fast','saver') or c.strategies!=w.strategies):
            raise ValueError('Incompatible ecosystem pair')
        self.world,self.control,self.fork = w,c,fork

    def handle(self,msg):
        w,op = self.world,msg['op']
        note = ''
        if op=='advance':
            days = msg['days']
            if type(days) is not int or not 1<=days<=365:
                raise ValueError('Advance by 1–365 days')
            for _ in range(days):
                w.step()
                self.control.step()
        elif op=='reset':
            self.reset(msg['seed'],msg['n'],msg['day'])
        elif op=='branch':
            self.control,self.fork = w.branch(),w.day
            note = 'Control copied from the experiment'
        elif op=='drought':
            days = msg['days']
            if type(days) is not int or not 0<=days<=730:
                raise ValueError('Invalid exclusion period')
            w.dry_until = w.day+days
        elif op=='clear':
            cells = msg['cells']
            if (not isinstance(cells,list) or not 1<=len(cells)<=w.z.size
                    or any(type(i) is not int or not 0<=i<w.z.size for i in cells)):
                raise ValueError('Invalid clearance')
            mask = np.zeros_like(w.z,dtype=bool)
            mask.flat[cells] = True
            w.plants[3][:,mask] += w.plants[:3][:,:,mask].sum(axis=0)
            w.plants[:3][:,:,mask] = 0.
            note = f'Cleared {mask.sum()} cells into litter'
        elif op=='barrier':
            w.set_movement(w.movement,msg['box'])
        elif op=='movement':
            w.set_movement(msg['mode'],w.barrier)
        elif op=='save':
            note = 'Saved '+self.save()
        elif op=='load':
            try:
                self.load(msg['name'])
            except BadZipFile as exc:
                raise ValueError('Invalid checkpoint') from exc
            note = 'Restored both landscapes'
        else:
            raise ValueError('Unknown ecosystem action')
        return self.frame(note)

    def frame(self,note=''):
        w = self.world
        return dict(n=len(w.z),day=w.day,date=calendar(w.day),fork=self.fork,
                    seed=w.settings['climate_seed'],saves=self.saves(),note=note,
                    active=snapshot(w),control=snapshot(self.control))
