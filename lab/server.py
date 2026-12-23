"""Single-user loopback laboratory. Each browser connection owns a world."""
import asyncio
from dataclasses import asdict, replace
from datetime import datetime
import json
from pathlib import Path
import re
import struct
import tempfile
from zipfile import ZipFile

import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from landscape import World, Config
from .hydro import HydroLab

ROOT = Path(__file__).parent
SAVES = ROOT/'saves'
LIMITS = dict(rain=4, alpha=.5, surface=200, mortality=.5, conversion=15,
              uptake=.08, spread=1, loss=.4, variation=1)
app = FastAPI()
app.add_middleware(TrustedHostMiddleware, allowed_hosts=['localhost','127.0.0.1'])


@app.get('/lab-version')
def lab_version():
    return {'ecosystem_protocol': 6}


class Lab:
    def __init__(self):
        self.reset(None)

    def reset(self, seed):
        if seed is not None and (type(seed) is not int or not 0 <= seed <= 999999):
            raise ValueError('Enter a seed between 0 and 999999')
        self.world = World.load(ROOT/'reference.npz') if seed is None else World(seed=seed)
        self.seed = seed or 0
        self.control = self.fork = None
        self.events = []
        self.pin()
        self.delta = None

    def pin(self):
        self.reference = self.world.fields[2].copy()
        self.ref_day = self.world.day

    def brush(self, tool, points, radius, fraction=None):
        w = self.world
        if (tool not in ('water','plant','clear') and not (tool=='thin' and fraction)) or not 1 <= radius <= 25 or not 1 <= len(points) <= 500:
            raise ValueError('Invalid stroke')
        n = w.cfg.n
        mask = np.zeros((n,n),bool)
        y,x = np.mgrid[-radius:radius+1,-radius:radius+1]
        inside = x*x+y*y <= radius**2
        for a,b in points:
            mask[(b+y[inside])%n,(a+x[inside])%n] = True
        index = 0 if tool=='water' else 2
        field = w.fields[index]
        before = field[mask]
        after = 0 if tool=='clear' else before+(5 if index==0 else 4)
        if tool=="thin":
            after = before*(1-fraction)
        field[mask] = after
        w.external[index//2] += np.sum(after-before)/field.size

    def save(self):
        SAVES.mkdir(exist_ok=True)
        name = datetime.now().strftime(f'Day {self.world.day} - %Y%m%d-%H%M%S-%f')
        with tempfile.TemporaryDirectory(dir=SAVES) as temp:
            path = Path(temp)
            with ZipFile(path/'bundle','w') as z:
                for key,w in [('active',self.world),('control',self.control)]:
                    if w is not None:
                        w.save(path/key)
                        z.write(path/key,key)
                np.savez_compressed(path/'maps.npz',ref=self.reference,day=self.ref_day,
                                    delta=self.delta if self.delta is not None else np.empty(0))
                z.write(path/'maps.npz','maps')
                z.writestr('session',json.dumps([self.seed,self.fork,self.events]))
            (path/'bundle').rename(SAVES/(name+'.zip'))
        return name

    def load(self, name):
        if not re.fullmatch(r'Day \d+ - \d{8}-\d{6}-\d{6}',name):
            raise ValueError('Unknown save')
        with ZipFile(SAVES/(name+'.zip')) as z, tempfile.TemporaryDirectory() as temp:
            seed,fork,events = json.loads(z.read('session'))
            def read(key):
                file = Path(temp)/key
                file.write_bytes(z.read(key))
                return World.load(file)
            active = read('active')
            control = read('control') if fork is not None else None
            ref,day,delta = active.fields[2].copy(),active.day,None
            if 'maps' in z.namelist():
                with z.open('maps') as buf, np.load(buf,allow_pickle=False) as maps:
                    ref,day = maps['ref'],int(maps['day'])
                    if maps['delta'].size:
                        delta = maps['delta']
        self.reference,self.ref_day,self.delta = ref,day,delta
        self.world,self.control,self.seed,self.fork,self.events = active,control,seed,fork,events

    def handle(self, msg):
        op = msg['op']
        w = self.world
        note = ''
        if op=='step':
            days = msg['days']
            if type(days) is not int or not 1<=days<=4:
                raise ValueError('Invalid batch')
            for _ in range(days):
                previous = w.fields[2]
                if self.control is None:
                    w.run(1)
                else:
                    # Keep both timelines aligned even when an update fails.
                    state = w.fields,w.day,w.totals,len(w.history)
                    w.run(1)
                    try:
                        self.control.run(1)
                    except Exception:
                        w.fields,w.day,w.totals,length = state
                        del w.history[length:]
                        raise
                self.delta = w.fields[2]-previous
        elif op=='pin':
            self.pin()
            note = f'Biomass reference set at day {w.day}'
        elif op=='drought':
            duration = msg['days']
            if type(duration) is not int or not 0<=duration<=365:
                raise ValueError('Drought must last 0 to 365 days')
            w.schedule = {d:r for d,r in w.schedule.items() if d<w.day or r!=0}
            w.schedule.update(dict.fromkeys(range(w.day,w.day+duration),0.))
        elif op=='disturb':
            count, radius, fraction = msg['count'],msg['radius'],msg['fraction']
            if (type(count) is not int or not 1<=count<=50 or type(radius) is not int
                    or not 1<=radius<=25 or not 0<fraction<=1):
                raise ValueError('Invalid disturbance')
            points = w.rng.integers(0,w.cfg.n,(count,2)).tolist()
            self.brush('thin',points,radius,fraction)
            msg = dict(msg,points=points)
        elif op=='reset':
            self.reset(msg['seed'])
        elif op=='settings':
            changes = msg['values']
            for k,v in changes.items():
                if k=='feedback' and type(v) is bool:
                    continue
                if k not in LIMITS or not 0<=v<=LIMITS[k]:
                    raise ValueError('Parameter outside range')
            w.cfg = replace(w.cfg,**changes)
        elif op=='branch':
            self.control = w.branch()
            self.fork = w.day
            note = 'Control created. Both worlds advance together.'
        elif op=='brush':
            self.brush(msg['tool'],msg['points'],msg['radius'])
        elif op=='save':
            note = 'Saved '+self.save()
        elif op=='load':
            self.load(msg['name'])
            note = 'Checkpoint restored'
        elif op!='sync':
            raise ValueError('Unknown command')
        if op in ('settings','branch','brush','disturb','drought','pin'):
            self.events.append([w.day,msg])
        return self.frame(note)

    def frame(self,note='',error=False):
        w,c = self.world,self.control
        remaining = 0
        while w.schedule.get(w.day+remaining)==0:
            remaining += 1
        last = w.history[-1] if w.history else None
        info = dict(refDay=self.ref_day,hasDelta=self.delta is not None,
                    drought=remaining,last=last,day=w.day,cfg=asdict(w.cfg),seed=self.seed,fork=self.fork,
                    saves=sorted([p.stem for p in SAVES.glob('*.zip')],reverse=True),
                    note=note,error=error,external=w.external.tolist(),
                    history=[[r['day'],r['P'],r['W'],r['O']] for r in w.history[-365:]],
                    baseline=[r['P'] for r in c.history[-365:]] if c else [])
        header = json.dumps(info,allow_nan=False).encode()
        arrays = [w.fields] if c is None else [w.fields,c.fields]
        arrays.append(self.reference)
        if self.delta is not None:
            arrays.append(self.delta)
        return struct.pack('<I',len(header))+header+b''.join(a.astype('<f4').tobytes() for a in arrays)


@app.websocket('/water')
@app.websocket('/live')
async def live(ws:WebSocket):
    if ws.headers.get('origin') != 'http://'+ws.headers.get('host',''):
        return await ws.close()
    await ws.accept()
    lab = HydroLab() if ws.url.path=='/water' else Lab()
    try:
        await ws.send_bytes(lab.frame())
        while True:
            msg = await ws.receive_json()
            try:
                frame = await asyncio.to_thread(lab.handle,msg)
            except (ValueError,ArithmeticError,KeyError,TypeError,OSError,IndexError) as e:
                frame = lab.frame(str(e),True)
            await ws.send_bytes(frame)
    except WebSocketDisconnect:
        pass


@app.websocket('/ecosystem')
@app.websocket('/valley')
async def valley(ws:WebSocket):
    from .valley import ValleyLab
    from .ecosystem import EcosystemLab, pack_frame
    if ws.headers.get('origin') != 'http://'+ws.headers.get('host',''):
        return await ws.close()
    await ws.accept()
    try:
        model = await asyncio.to_thread(EcosystemLab if ws.url.path=='/ecosystem' else ValleyLab)
        async def send(frame):
            if ws.url.path=='/ecosystem' and ws.query_params.get('format')=='f64':
                await ws.send_bytes(pack_frame(frame))
            else:
                await ws.send_json(frame)
        await send(model.frame())
        while True:
            msg = await ws.receive_json()
            try:
                await send(await asyncio.to_thread(model.handle, msg))
            except (ValueError, KeyError, ArithmeticError, TypeError, OSError) as exc:
                await ws.send_json(dict(error=str(exc)))
                if ws.url.path=='/valley':
                    return
    except WebSocketDisconnect:
        pass


app.mount('/',StaticFiles(directory=ROOT/'biology',html=True,check_dir=False))
