"""Local H04 session and checkpoint transport."""
import copy
from datetime import datetime
import json
from pathlib import Path
import struct
import numpy as np
from landscape.hydrology import Catchment
from landscape.plants import establish
from landscape.weather import forcing, parse_csv, calendar

SAVES = Path(__file__).parent/'saves'/'catchments'
FIELDS = ('z','soil','surface','upper','lower','flow','entry','recharge','drain')


class HydroLab:
    def __init__(self):
        self.world = Catchment()
        self.world.step(40)
        self.control = None
        self.fork = None

    def save(self):
        SAVES.mkdir(parents=True,exist_ok=True)
        name = datetime.now().strftime(f'Day {self.world.day} - %Y%m%d-%H%M%S-%f')
        data = {}
        for tag,w in [('active',self.world),('control',self.control)]:
            if w is None:
                continue
            data[tag] = json.dumps({k:v for k,v in vars(w).items() if k not in FIELDS and k!='plants'})
            if w.plants is not None:
                data[tag+'plants'] = w.plants
            for k in FIELDS:
                data[tag+k] = getattr(w,k)
        np.savez_compressed(SAVES/(name+'.npz'),version='H04-1',
                            fork=-1 if self.fork is None else self.fork,**data)
        return name

    def load(self,name):
        if name not in self.saves():
            raise ValueError('Unknown checkpoint')
        with np.load(SAVES/(name+'.npz'),allow_pickle=False) as data:
            if str(data['version']) not in ('H02-1','H03-1','H04-1'):
                raise ValueError('Unknown format')
            def read(tag):
                w = Catchment()
                for key,value in json.loads(str(data[tag])).items():
                    if key in vars(w) and key not in FIELDS:
                        if key=='settings':
                            w.settings.update(value)
                        else:
                            setattr(w,key,value)
                for key in FIELDS:
                    a = data[tag+key]
                    if a.shape!=(128,128) or not np.isfinite(a).all():
                        raise ValueError('Invalid map')
                    setattr(w,key,a)
                if tag+'plants' in data:
                    a = data[tag+'plants']
                    if a.shape!=(4,2,128,128) or not np.isfinite(a).all() or a.min()<0:
                        raise ValueError('Invalid plant pools')
                    w.plants = a
                if abs(w.residual())>1e-7:
                    raise ValueError('Checkpoint balance failed')
                return w
            fork = int(data['fork'])
            self.world,self.control = read('active'),read('control') if fork>=0 else None
            self.fork = fork if fork>=0 else None

    def saves(self):
        return sorted([p.stem for p in SAVES.glob('Day *.npz')],reverse=True)

    def handle(self,msg):
        w = self.world
        op = msg['op']
        note = ''
        if op=='new':
            w = Catchment(msg['kind'],msg['seed'],soil=msg['soil'])
            w.configure({'boundary':'closed' if w.kind in ('basin','flat') else 'south'})
            self.world,self.control,self.fork = w,None,None
        elif op=='plant':
            if w.plants is not None:
                raise ValueError('Already planted')
            w.plants = establish(w.soil.shape)
            note = 'Two root groups planted. Select seasonal climate for annual rain.'
        elif op=='settings':
            w.configure(msg['values'])
        elif op=='weather_file':
            w.imported = parse_csv(msg['text'])
            w.configure({'weather':'csv'})
            note = 'Imported 365 days. The calendar repeats each model year.'
        elif op=='drought':
            days = msg['days']
            if type(days) is not int or not 0<=days<=730:
                raise ValueError('Use 0–730 days')
            w.dry_until = w.day+days
        elif op=='step':
            days = msg['days']
            if type(days) is not int or not 1<=days<=10:
                raise ValueError('Invalid batch')
            for i in range(days):
                w.step(msg.get('pulse',0) if not i else 0)
                if self.control:
                    self.control.step()
        elif op=='paint':
            w.paint(msg['tool'],msg['points'],msg['radius'],msg['strength'])
        elif op=='branch':
            self.control,self.fork = copy.deepcopy(w),w.day
            note = 'Control created. Edits and storm pulses affect the active world only.'
        elif op=='save':
            note = 'Saved '+self.save()
        elif op=='load':
            self.load(msg['name'])
            note = 'Restored '+msg['name']
        elif op!='sync':
            raise ValueError('Unknown operation')
        return self.frame(note)

    def frame(self,note='',error=False):
        w,c = self.world,self.control
        forecast = [forcing(w,w.day+i) for i in range(365)]
        info = dict(nextDate=calendar(w.day),forecast=forecast,
                    nextYearRain=sum(r[0] for r in forecast),
                    dryDays=max(0,w.dry_until-w.day),hasFile=w.imported is not None,
                    controlRain=c.rainfall() if c else None,
                    day=w.day,seed=w.seed,kind=w.kind,settings=w.settings,
                    ledger=w.ledger,residual=w.residual(),history=w.history[-365:],
                    fork=self.fork,storage=w.storage(),nextRain=w.rainfall(),
                    control=c.storage() if c else None,saves=self.saves(),note=note,error=error)

        arrays = [getattr(w,k) for k in FIELDS]
        info['planted'] = w.plants is not None
        info['controlShoots'] = None
        arrays.append(w.surface-c.surface if c else np.zeros_like(w.surface))
        if w.plants is not None:
            shoots, reserves, buds, litter = w.plants.sum(axis=1)
            arrays.extend([shoots, *w.plants[0], reserves, buds, litter])
            if c and c.plants is not None:
                other = c.plants[0].sum(axis=0)
                info['controlShoots'] = other.mean()
                arrays.append(shoots-other)
        header = json.dumps(info,allow_nan=False).encode()
        return struct.pack('<I',len(header))+header+np.array(arrays,dtype='<f4').tobytes()
