"""Phase 3D.1. One daily feeding bout before the plant update."""
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from .integrated import Integrated
from .foraging import CELL_M, Movement, move, food_values, diet

CELL_M2 = CELL_M**2
REVISION = 'grazing-7'
GROWTH_MJ_PER_KG = 12.
MAX_GROWTH_KG = .5
NEWBORN_SCALE = .2
JUVENILE_APPETITE = 1.4
BREEDING_DAYS = 60


@dataclass(frozen=True)
class Physiology:
    body_kg: float = 185.
    maintenance_mj: float = 33.35
    max_fraction: float = .028
    digestibility: float = .51
    # Reference ME per kg ingested, divided by the digestible fraction.
    mj_per_kg_digested: float = 33.35/(185*.0239*.51)
    capacity_mj: float = 3*33.35

    tissue_fraction: float = 0.  # zero preserves the short-reserve control
    tissue_mj_per_kg: float = 26.36
    storage_efficiency: float = .7
    growth_mj_per_kg: float = GROWTH_MJ_PER_KG
    juvenile_appetite: float = JUVENILE_APPETITE
    max_growth_kg: float = MAX_GROWTH_KG

    @property
    def tissue_capacity_mj(self):
        return self.body_kg*self.tissue_fraction*self.tissue_mj_per_kg

    def __post_init__(self):
        if (not 0 <= self.tissue_fraction < 1 or self.storage_efficiency > 1
                or not all(math.isfinite(v) and v>0 for k,v in asdict(self).items()
                           if k!='tissue_fraction')
                or self.digestibility>1 or self.max_fraction>1):
            raise ValueError('Invalid grazer physiology')

    @property
    def yield_mj(self):
        return self.digestibility*self.mj_per_kg_digested


@dataclass(frozen=True)
class Grazer:
    name: str
    row: int
    col: int
    reserve_mj: float = 1.5*33.35
    traits: Physiology = Physiology()
    failures: int = 0
    tissue_loss_mj: float = 0.
    juvenile: bool = False
    adult_body_kg: float | None = None

    @property
    def tissue_mj(self):
        return self.traits.tissue_capacity_mj-self.tissue_loss_mj

    @property
    def mass_kg(self):
        return self.traits.body_kg-self.tissue_loss_mj/self.traits.tissue_mj_per_kg

    def __post_init__(self):
        if (type(self.failures) is not int or self.failures<0 or not isinstance(self.name,str) or not self.name or
                any(type(i) is not int or i<0 for i in (self.row,self.col))
                or (self.adult_body_kg is not None and
                    (not math.isfinite(self.adult_body_kg) or self.adult_body_kg<=self.traits.body_kg
                     or not self.juvenile))
                or not 0<=self.tissue_loss_mj<=self.traits.tissue_capacity_mj
                or not 0<=self.reserve_mj<=self.traits.capacity_mj):
            raise ValueError('Invalid grazer identity, location or reserve')

    def request(self, quality=1.):
        t = self.traits
        need = t.maintenance_mj + t.capacity_mj - self.reserve_mj
        need += self.tissue_loss_mj/t.storage_efficiency
        growth = self.growth_limit
        return min(t.body_kg*t.max_fraction*(t.juvenile_appetite if growth else 1.),
                   (need+growth*t.growth_mj_per_kg)/(t.yield_mj*quality))

    @property
    def growth_limit(self):
        if self.adult_body_kg is None:
            return 0.
        return min(self.traits.max_growth_kg,self.adult_body_kg-self.traits.body_kg)


def feed(world, animals, residual=10., *, movement=Movement(), resting=()):
    """Debit live shoots only, returning updated grazers and individual records."""
    if (world.plants is None or
            not math.isfinite(residual) or residual<0):
        raise ValueError('Expected a planted landscape and nonnegative stubble')
    validate_locations(world,animals)
    if len(set(a.name for a in animals))!=len(animals):
        raise ValueError('Grazer names must be unique')
    values = food_values(world,movement)
    best_quality = float(values.max())
    groups = {}
    for a in animals:
        groups.setdefault((a.row,a.col),[]).append(a)
    updated,records,changes = [],[],[]
    for (y,x), group in sorted(groups.items()):
        group.sort(key=lambda a:a.name)
        shoots = world.plants[0,:,y,x]
        total = shoots.sum()
        available = max(0.,total-residual)*CELL_M2/1000
        requests = [0. if a.name in resting else a.request(best_quality) for a in group]
        demand = math.fsum(requests)
        taken = min(available,demand)
        fractions = shoots/total if total else np.zeros_like(shoots)
        mix = diet(fractions*available,taken,values,True) if (
            movement.policy=='adaptive' and movement.quality) else fractions
        remaining = np.maximum(0., shoots-mix*taken*1000/CELL_M2)
        if not abs((shoots-remaining).sum()*CELL_M2/1000-taken)<1e-10:
            raise ArithmeticError('Plant debit mismatch')
        changes.append((y,x,remaining))
        for a,request in zip(group,requests):
            t = a.traits
            intake = taken*(request/demand) if demand else 0.
            digested = intake*t.digestibility
            energy = digested*t.mj_per_kg_digested
            if movement.quality:
                energy *= float(mix@values)
            protected = min(a.reserve_mj+energy,movement.travel_buffer_mj)
            spent = min(t.maintenance_mj,a.reserve_mj+energy-protected)
            # Liquid energy pays first. Only overflow can rebuild tissue.
            liquid = a.reserve_mj+energy-spent
            end = min(t.capacity_mj,liquid)
            surplus = liquid-end
            rebuilt = min(a.tissue_loss_mj,surplus*t.storage_efficiency)
            heat = surplus-rebuilt
            draw = min(a.tissue_mj,t.maintenance_mj-spent)
            spent += draw
            loss = min(t.tissue_capacity_mj,a.tissue_loss_mj+draw-rebuilt)
            error = a.reserve_mj+energy+loss-a.tissue_loss_mj-spent-end-heat
            if not abs(error)<1e-10:
                raise ArithmeticError('Grazer energy mismatch')
            failures = a.failures+1 if request>0 and energy<t.maintenance_mj else 0
            growth = min(a.growth_limit,max(0.,surplus-rebuilt/t.storage_efficiency)/t.growth_mj_per_kg)
            growth_energy = growth*t.growth_mj_per_kg
            heat -= growth_energy
            target = a.adult_body_kg
            juvenile = a.juvenile
            if growth:
                body_kg = t.body_kg+growth
                scale = body_kg/t.body_kg
                grown = replace(t,body_kg=body_kg,maintenance_mj=t.maintenance_mj*scale,
                                capacity_mj=t.capacity_mj*scale)
                loss += grown.tissue_capacity_mj-t.tissue_capacity_mj
                t = grown
                if body_kg >= target:
                    target,juvenile = None,False
            updated.append(Grazer(a.name,y,x,end,t,failures,loss,juvenile,target))
            record = dict(day=world.day+1,name=a.name,row=y,col=x,body_kg=updated[-1].mass_kg,
                          tissue_mj=updated[-1].tissue_mj,mobilised_mj=draw,
                          rebuilt_mj=rebuilt,heat_mj=heat,
                          condition=(updated[-1].tissue_mj/t.tissue_capacity_mj
                                     if t.tissue_capacity_mj else None),
                          accessible_kg=available,request_kg=request,intake_kg=intake,
                          digested_kg=digested,faeces_kg=intake-digested,
                          initial_mj=a.reserve_mj,assimilated_mj=energy,spent_mj=spent,
                          unmet_mj=a.traits.maintenance_mj-spent,reserve_mj=end)
            if a.adult_body_kg is not None:
                record.update(growth_kg=growth,growth_mj=growth_energy,matured=not juvenile)
            for tag,fraction,share in zip(world.strategies,fractions,mix):
                record[tag+'_present'] = int(fraction>0)
                record[tag+'_accessible_kg'] = available*fraction
                record[tag+'_kg'] = intake*share
            records.append(record)
    for y,x,remaining in changes:
        world.plants[0,:,y,x] = remaining
    return updated, records


def validate_locations(world, animals):
    rows,cols = world.z.shape
    if any(a.row>=rows or a.col>=cols for a in animals):
        raise ValueError('Grazer location is outside the landscape')


class GrazingTrial:
    def __init__(self, world, animals, residual=10., *, movement=Movement(), seed=0, starvation_days=None, reproduction=False, newborn_scale=NEWBORN_SCALE, breeding_days=BREEDING_DAYS, record_ledger=False):
        if world.plants is None:
            raise ValueError('Grazing requires a planted landscape')
        self.world = world
        self.animals = list(animals)
        validate_locations(world,self.animals)
        self.residual = residual
        if starvation_days is not None and (type(starvation_days) is not int or starvation_days < 1):
            raise ValueError('Starvation threshold must be a positive number of days')
        if not math.isfinite(newborn_scale) or not 0 < newborn_scale < 1:
            raise ValueError('Newborn scale must be between 0 and 1')
        if type(breeding_days) is not int or breeding_days < 1:
            raise ValueError('Breeding window must be a positive number of days')
        self.starvation_days = starvation_days
        self.reproduction = reproduction
        self.newborn_scale = newborn_scale
        self.breeding_days = breeding_days
        self.good_condition_days = {}
        self.births = []
        self.population = []
        self.shortfalls = {}
        self.deaths = []
        self.history = []
        self.movement = movement
        self.rng = np.random.default_rng(seed)
        self.record_ledger = record_ledger
        self.ledger = []
        self.scenario = None

    def branch(self):
        return deepcopy(self)

    def run(self, days):
        w = self.world
        for _ in range(days):
            before = w.plants.sum(axis=(0,2,3))*CELL_M2/1000
            dawn_plants = w.plants.copy() if self.record_ledger else None
            dawn_animals = list(self.animals) if self.record_ledger else None
            arrivals,trips = move(w,self.animals,self.residual,self.movement,self.rng)
            resting = {name for name,trip in trips.items() if trip['resting']}
            self.animals, records = feed(w,arrivals,self.residual,
                                         movement=self.movement,resting=resting)
            grazed_plants = w.plants.copy() if self.record_ledger else None
            for r in records:
                r.update(trips[r['name']])
                error = r['dawn_mj']+r['assimilated_mj']-r['travel_mj']-r['spent_mj']-r['reserve_mj']
                error += r['dawn_tissue_mj']-r['tissue_mj']-r['heat_mj']-r.get('growth_mj',0.)
                if not abs(error)<1e-10:
                    raise ArithmeticError('Travel and feeding budget failed')
            w.step()
            d = w.history[-1]
            for i,tag in enumerate(w.strategies):
                key = '' if w.strategies==('fast',) else tag+'_'
                net = (d[key+'growth']-d[key+'respiration'])*w.z.size*CELL_M2/1000
                debit = math.fsum(r[tag+'_kg'] for r in records)
                after = w.plants[:,i].sum()*CELL_M2/1000
                if not abs(after-before[i]-net+debit)<1e-8:
                    raise ArithmeticError('Integrated grazing budget failed')
            self.history.extend(records)
            if self.starvation_days is not None:
                self.apply_starvation(records)
            if self.reproduction:
                self.apply_births(records)
            if self.animals or self.births or self.deaths:
                self.population.append((w.day,len(self.animals)))
            if self.record_ledger:
                self.ledger.append(self._ledger_row(
                    dawn_plants, grazed_plants, dawn_animals, records, w.history[-1]))
        return self

    def _ledger_row(self, dawn_plants, grazed_plants, dawn_animals, records, day):
        area = self.world.z.size * CELL_M2
        def pool_kg(plants, index):
            return float(plants[index].sum() * CELL_M2 / 1000)
        def edible_map(plants):
            return np.maximum(0., plants[0].sum(axis=0) - self.residual) * CELL_M2 / 1000
        dawn_edible = edible_map(dawn_plants)
        grazed_edible = edible_map(grazed_plants)
        next_edible = edible_map(self.world.plants)
        removals = math.fsum(record['intake_kg'] for record in records)
        growth = float(day.get('growth', 0.) * area / 1000)
        regrowth = float(day.get('regrowth', 0.) * area / 1000)
        respiration = float(day.get('respiration', 0.) * area / 1000)
        mortality = float(day.get('mortality', 0.) * area / 1000)
        grazed_shoot = pool_kg(grazed_plants, 0)
        next_shoot = pool_kg(self.world.plants, 0)
        reserve_change = pool_kg(self.world.plants, 1) - pool_kg(grazed_plants, 1)
        dormant_change = pool_kg(self.world.plants, 2) - pool_kg(grazed_plants, 2)
        litter_change = pool_kg(self.world.plants, 3) - pool_kg(grazed_plants, 3)
        allocation = reserve_change + dormant_change
        senescence = mortality
        dispersal = litter_change - mortality
        grazed_mass = float(grazed_plants.sum() * CELL_M2 / 1000)
        next_mass = float(self.world.plants.sum() * CELL_M2 / 1000)
        mass_closure = next_mass - grazed_mass - growth + respiration
        shoot_closure = (next_shoot - grazed_shoot - growth + respiration
                         + allocation + litter_change)
        meal = Physiology(tissue_fraction=.1)
        meal_kg = meal.maintenance_mj / meal.yield_mj
        removal_closure = float(dawn_edible.sum() - grazed_edible.sum() - removals)
        adults = [animal for animal in dawn_animals if not animal.juvenile]
        juveniles = [animal for animal in dawn_animals if animal.juvenile]
        zero_energy = sum(animal.reserve_mj + animal.tissue_mj <= 1e-8 for animal in dawn_animals)
        if abs(removal_closure) > 1e-6 or abs(mass_closure) > 1e-6 or abs(shoot_closure) > 1e-6:
            raise ArithmeticError('Forage ledger failed')
        return dict(
            day=self.world.day,
            dawn_shoot_kg=pool_kg(dawn_plants, 0),
            dawn_edible_kg=float(dawn_edible.sum()),
            removals_kg=removals,
            grazed_edible_kg=float(grazed_edible.sum()),
            next_dawn_shoot_kg=next_shoot,
            next_dawn_edible_kg=float(next_edible.sum()),
            growth_kg=growth,
            allocation_kg=allocation,
            senescence_kg=senescence,
            dispersal_kg=dispersal,
            litter_change_kg=litter_change,
            mortality_kg=mortality,
            regrowth_kg=regrowth,
            respiration_kg=respiration,
            reserve_change_kg=reserve_change,
            dormant_change_kg=dormant_change,
            net_edible_change_kg=float(next_edible.sum() - dawn_edible.sum()),
            gross_production_kg=growth,
            removal_closure_kg=removal_closure,
            mass_closure_kg=mass_closure,
            shoot_closure_kg=shoot_closure,
            meal_cells_dawn=int(np.count_nonzero(dawn_edible >= meal_kg)),
            meal_cells_next=int(np.count_nonzero(next_edible >= meal_kg)),
            meal_crossings=int(np.count_nonzero(
                (dawn_edible >= meal_kg) != (next_edible >= meal_kg))),
            residual_crossings=int(np.count_nonzero(
                (dawn_plants[0].sum(axis=0) > self.residual)
                != (self.world.plants[0].sum(axis=0) > self.residual))),
            adult_demand_mj=math.fsum(animal.traits.maintenance_mj for animal in adults),
            juvenile_demand_mj=math.fsum(animal.traits.maintenance_mj for animal in juveniles),
            reserve_change_mj=math.fsum(
                (record['reserve_mj'] + record['tissue_mj'])
                - (record['dawn_mj'] + record['dawn_tissue_mj'])
                for record in records),
            zero_movement_energy_days=zero_energy,
            deaths=sum(death['day'] == self.world.day for death in self.deaths),
        )

    def apply_births(self, records):
        """Transfer reserve energy to a smaller, nonbreeding juvenile."""
        paid = {r['name'] for r in records if r['unmet_mj'] <= 1e-8}
        matured = {r['name'] for r in records if r.get('matured')}
        streaks = {}
        herd, newborns = [], []
        for parent in self.animals:
            if not parent.juvenile and parent.name not in matured:
                t = parent.traits
                healthy = (t.tissue_capacity_mj > 0 and parent.tissue_mj >= .9*t.tissue_capacity_mj
                           and parent.name in paid and parent.reserve_mj >= .75*t.capacity_mj)
                streak = self.good_condition_days.get(parent.name,0)+1 if healthy else 0
                if streak >= self.breeding_days and len(self.animals)+len(newborns) < 64:
                    scale = self.newborn_scale
                    traits = replace(t,body_kg=t.body_kg*scale,
                                     maintenance_mj=t.maintenance_mj*scale,
                                     capacity_mj=t.capacity_mj*scale)
                    tissue = .25*traits.tissue_capacity_mj
                    liquid = .5*traits.capacity_mj
                    cost = tissue+liquid
                    if parent.reserve_mj >= cost:
                        child = Grazer(f'birth-{len(self.births)+1}',parent.row,parent.col,liquid,traits,
                                       tissue_loss_mj=traits.tissue_capacity_mj-tissue,juvenile=True,
                                       adult_body_kg=t.body_kg)
                        parent = replace(parent,reserve_mj=parent.reserve_mj-cost)
                        newborns.append(child)
                        self.births.append(dict(day=self.world.day,name=child.name,parent=parent.name,
                                                energy_mj=cost,body_kg=child.mass_kg))
                        streak = 0
                streaks[parent.name] = streak
            herd.append(parent)
        self.good_condition_days = streaks
        self.animals = herd+newborns

    def apply_starvation(self, records):
        survivors = []
        for animal,record in zip(self.animals,records):
            depleted = animal.tissue_mj <= 1e-10 and record['unmet_mj'] > 1e-8
            streak = self.shortfalls.get(animal.name,0)+1 if depleted else 0
            if streak >= self.starvation_days:
                self.shortfalls.pop(animal.name,None)
                self.deaths.append(dict(day=record['day'],name=animal.name,cause='starvation',
                                        row=animal.row,col=animal.col,body_kg=animal.mass_kg,
                                        reserve_mj=animal.reserve_mj,tissue_mj=animal.tissue_mj))
            else:
                self.shortfalls[animal.name] = streak
                survivors.append(animal)
        self.animals = survivors

    def save(self,path):
        data = dict(version=REVISION,animals=[asdict(a) for a in self.animals],
                    residual=self.residual,history=self.history,starvation_days=self.starvation_days,
                    shortfalls=self.shortfalls,deaths=self.deaths,reproduction=self.reproduction,
                    births=self.births,good_condition_days=self.good_condition_days,population=self.population,
                    newborn_scale=self.newborn_scale,
                    breeding_days=self.breeding_days,
                    movement=asdict(self.movement),rng=self.rng.bit_generator.state)
        if self.scenario is not None:
            data['scenario'] = self.scenario
        with TemporaryDirectory() as tmp:
            file = Path(tmp)/'world.npz'
            self.world.save(file)
            with ZipFile(path,'w') as z:
                z.write(file,'world.npz')
                z.writestr('grazing.json',json.dumps(data,allow_nan=False,separators=(',',':')),
                           compress_type=ZIP_DEFLATED,compresslevel=1)

    @classmethod
    def load(cls,path):
        with ZipFile(path) as z, TemporaryDirectory() as tmp:
            data = json.loads(z.read('grazing.json'))
            if data['version'] not in (REVISION,'grazing-6','grazing-5','grazing-4','grazing-3','grazing-2','stationary-grazing-1'):
                raise ValueError('Unknown grazing checkpoint')
            file = Path(tmp)/'world.npz'
            file.write_bytes(z.read('world.npz'))
            animals = []
            for values in data['animals']:
                traits = Physiology(**dict(values['traits'],
                                           growth_mj_per_kg=values['traits'].get(
                                               'growth_mj_per_kg', GROWTH_MJ_PER_KG),
                                           juvenile_appetite=values['traits'].get(
                                               'juvenile_appetite', JUVENILE_APPETITE),
                                           max_growth_kg=values['traits'].get(
                                               'max_growth_kg', MAX_GROWTH_KG)))
                values = dict(values,traits=traits)
                if data['version']=='grazing-6' and values.get('juvenile'):
                    values.setdefault('adult_body_kg',traits.body_kg/NEWBORN_SCALE)
                animals.append(Grazer(**values))
            trial = cls(Integrated.load(file),animals,data['residual'],
                        starvation_days=data.get('starvation_days'),
                        reproduction=data.get('reproduction',False),
                        newborn_scale=data.get('newborn_scale', NEWBORN_SCALE),
                        breeding_days=data.get('breeding_days', BREEDING_DAYS))
            trial.births = data.get('births',[])
            trial.good_condition_days = data.get('good_condition_days',{})
            trial.population = [tuple(sample) for sample in data.get('population',[])]
            trial.shortfalls = data.get('shortfalls',{})
            trial.deaths = data.get('deaths',[])
            if data['version']!='stationary-grazing-1':
                trial.movement = Movement(**data['movement'])
                trial.rng.bit_generator.state = data['rng']
            trial.history = data['history']
            trial.scenario = data.get('scenario')
            return trial
