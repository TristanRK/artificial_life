"""Two synchronized integrated catchments per local browser session."""
from dataclasses import asdict
from datetime import datetime
import json
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, BadZipFile
import numpy as np
from landscape.integrated import Integrated
from landscape.foraging import Movement
from landscape.grazing import Grazer, GrazingTrial, Physiology
from landscape.scenario import PRESET, build, scenario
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


def snapshot(w, animals=(), grazer_history=(), deaths=(), shortfalls=None, births=(), population=()):
    shoots, reserve, buds, litter = w.plants
    total = shoots.sum(axis=0)
    layers = dict(total=total, fast=shoots[0], saver=shoots[1],
                  composition=np.divide(shoots[1],total,out=np.full_like(total,-1.),where=total>.01),
                  reserve=reserve.sum(axis=0), buds=buds.sum(axis=0), litter=litter.sum(axis=0),
                  elevation=w.z, soil=w.soil, upper=w.upper, lower=w.lower,
                  water=w.upper+w.lower)
    last = w.history[-1] if w.history else {}
    recent = w.history[-730:]
    histories = {a.name: [] for a in animals}
    if animals:
        for record in grazer_history[-896:]:
            fields = ('day','condition','reserve_mj','intake_kg','unmet_mj')
            if record['name'] in histories:
                histories[record['name']].append({key: record[key] for key in fields})
    return dict(births=list(births), population=[list(sample) for sample in population[-730:]],
                deaths=list(deaths), grazers=[dict(asdict(a), mass_kg=a.mass_kg, tissue_mj=a.tissue_mj,
                              history=histories[a.name][-14:], starvation_streak=(shortfalls or {}).get(a.name,0)) for a in animals],
                layers={k:v.ravel().tolist() for k,v in layers.items()},
                movement=w.movement, barrier=w.barrier, dry=max(0,w.dry_until-w.day),
                biomass=float(total.mean()), coverage=float(100*(total>.01).mean()),
                moisture=float(layers['water'].mean()), uptake=last.get('uptake',0.),
                rain=last.get('rain',0.), residual=w.residual(),
                series=[[d['day'],d['fast_shoots'],d['saver_shoots'],d['uptake'],d['storage']]
                        for d in recent])


class EcosystemLab:
    def __init__(self):
        self.reset(0,12,120)

    @property
    def world(self):
        return self.active_trial.world

    @property
    def control(self):
        return self.control_trial.world

    def reset(self,seed,n,day):
        if (type(seed) is not int or not 0<=seed<=999999 or type(n) is not int
                or n not in (12,24,48) or type(day) is not int or day not in (0,120,365)):
            raise ValueError('Choose a supported grid, starting day and whole-number seed')
        w = Integrated(n=n,strategies=('fast','saver'))
        w.configure(dict(weather='seasonal',climate_seed=seed))
        w.run(day)
        w.set_movement('both')
        self.active_trial = GrazingTrial(w,[],movement=Movement('directed'),seed=seed)
        self.control_trial = self.active_trial.branch()
        self.fork = day
        self.scenario = None

    def load_preset(self, name, seed=0, n=12, placement=0, reproduction=False):
        if name != PRESET:
            raise ValueError('Unknown ecosystem preset')
        spec = scenario(n, seed, placement, reproduction)
        trial, control, config = build(spec)
        self.active_trial = trial
        self.control_trial = GrazingTrial(control, [], residual=spec.residual_g_m2,
                                          movement=trial.movement,
                                          seed=spec.decision_seed + spec.placement_seed)
        self.control_trial.scenario = config
        self.fork = trial.world.day
        self.scenario = config

    def saves(self):
        return sorted((p.stem for p in SAVES.glob('Day *.zip')),reverse=True)

    def save(self):
        SAVES.mkdir(parents=True,exist_ok=True)
        name = datetime.now().strftime(f'Day {self.world.day} - %Y%m%d-%H%M%S-%f')
        with TemporaryDirectory(dir=SAVES) as folder:
            root = Path(folder)
            with ZipFile(root/'pair.zip','w') as archive:
                archive.writestr('fork',str(self.fork))
                archive.writestr('format','grazing-pair-1')
                if getattr(self, 'scenario', None) is not None:
                    archive.writestr('scenario', json.dumps(self.scenario, allow_nan=False))
                for key,trial in [('active',self.active_trial),('control',self.control_trial)]:
                    trial.save(root/key)
                    archive.write(root/key,key)
            (root/'pair.zip').rename(SAVES/(name+'.zip'))
        return name

    def load(self,name):
        if name not in self.saves():
            raise ValueError('Unknown ecosystem checkpoint')
        with TemporaryDirectory() as folder, ZipFile(SAVES/(name+'.zip')) as archive:
            fork = int(archive.read('fork'))
            revision = archive.read('format') if 'format' in archive.namelist() else None
            if revision not in (None,b'grazing-pair-1'):
                raise ValueError('Unsupported ecosystem checkpoint')
            trials = []
            for key in ('active','control'):
                path = Path(folder)/key
                path.write_bytes(archive.read(key))
                if revision:
                    trials.append(GrazingTrial.load(path))
                else:
                    world = Integrated.load(path)
                    trials.append(GrazingTrial(world,[],movement=Movement('directed'),
                                               seed=world.settings['climate_seed']))
            saved_scenario = (json.loads(archive.read('scenario'))
                              if 'scenario' in archive.namelist() else None)
        w,c = (trial.world for trial in trials)
        if (w.day!=c.day or not 0<=fork<=w.day or w.z.shape!=c.z.shape
                or w.strategies!=('fast','saver') or c.strategies!=w.strategies):
            raise ValueError('Incompatible ecosystem pair')
        self.active_trial,self.control_trial = trials
        self.fork = fork
        self.scenario = saved_scenario if saved_scenario is not None else trials[0].scenario

    def handle(self,msg):
        w,op = self.world,msg['op']
        note = ''
        if op=='advance':
            days = msg['days']
            if type(days) is not int or not 1<=days<=365:
                raise ValueError('Advance by 1–365 days')
            for _ in range(days):
                for trial in (self.active_trial,self.control_trial):
                    if trial.animals or trial.population:
                        trial.run(1)
                    else:
                        trial.world.step()
        elif op=='reset':
            self.reset(msg['seed'],msg['n'],msg['day'])
        elif op=='preset':
            self.load_preset(msg.get('name'), msg.get('seed',0), msg.get('n',12),
                             msg.get('placement',0), msg.get('reproduction',False))
        elif op=='branch':
            self.control_trial,self.fork = self.active_trial.branch(),w.day
            note = 'Control copied from the experiment'
        elif op=='release_grazers':
            count = msg['count']
            if type(count) is not int or not 1<=count<=16 or self.active_trial.animals:
                raise ValueError('Release 1–16 grazers into an empty experiment')
            starvation = msg.get('starvation',False)
            protect_travel = msg.get('protect_travel',False)
            reproduction = msg.get('reproduction',False)
            if any(type(option) is not bool for option in (starvation,protect_travel,reproduction)):
                raise ValueError('Choose on or off for each grazer option')
            self.active_trial.reproduction = reproduction
            self.active_trial.good_condition_days = {}
            self.active_trial.starvation_days = 14 if starvation else None
            self.active_trial.movement = Movement('directed',travel_buffer_mj=.05 if protect_travel else 0.)
            traits = Physiology(tissue_fraction=.1)
            rng = np.random.default_rng([w.settings['climate_seed'],w.day])
            cells = rng.choice(w.z.size,count,replace=False)
            self.active_trial.animals = [
                Grazer(str(len(self.active_trial.deaths)+i+1),*divmod(int(cell),len(w.z)),
                       reserve_mj=traits.capacity_mj,traits=traits)
                for i,cell in enumerate(cells)
            ]
            self.active_trial.population.append((w.day,count))
            note = f'Released {count} grazers'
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
        frame = dict(reproduction_enabled=self.active_trial.reproduction,
                    starvation_enabled=self.active_trial.starvation_days is not None,
                    travel_protected=self.active_trial.movement.travel_buffer_mj>0,
                    n=len(w.z),day=w.day,date=calendar(w.day),fork=self.fork,
                    seed=w.settings['climate_seed'],saves=self.saves(),note=note,
                    active=snapshot(w,self.active_trial.animals,self.active_trial.history,
                                    self.active_trial.deaths,self.active_trial.shortfalls,
                                    self.active_trial.births,self.active_trial.population),
                    control=snapshot(self.control,self.control_trial.animals,self.control_trial.history,
                                     self.control_trial.deaths,self.control_trial.shortfalls,
                                     self.control_trial.births,self.control_trial.population))
        if getattr(self, 'scenario', None) is not None:
            frame['scenario'] = self.scenario
        return frame
