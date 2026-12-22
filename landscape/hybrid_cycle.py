"""Experimental single-group physical patches, vectorised over independent histories."""
from dataclasses import dataclass
import numpy as np
from .plants import Rules


@dataclass(frozen=True)
class Config:
    unit: float = .01       # g per completed dormant bud
    activation: float = .01 # g of reserves per recruited bud
    hazard: float = .002
    recruit: float = .12
    speed: float = .005    # m/day increase of square side
    extent: float = 4.     # m, enclosing square
    minimum: float = .01   # g, minimum active shoot
    rules: Rules = Rules()
    storage: float = .2
    bud_fraction: float = .05

    support_density: float | None = None  # g shoots/m² for full storage targets

    maintain_developing: bool = False

    def __post_init__(self):
        if self.support_density is not None and not 0 < self.support_density < np.inf:
            raise ValueError('Invalid storage support density')
        if not (0<self.minimum<=self.unit+self.activation and self.unit>0
                and self.activation>0 and 0<=self.hazard<=1 and 0<=self.recruit<=1
                and 0<=self.storage<=.95 and 0<=self.bud_fraction
                and self.storage+self.bud_fraction<=1 and self.speed>=0 and self.extent>0):
            raise ValueError('Invalid patch parameters')


class Patches:
    """Mass in grams per patch. A zero footprint is absorbing."""
    def __init__(self,n,seed,config=Config(),area=.25,shoot=6.25,reserve=8.75,bud_mass=1.25):
        if not (0<area<=config.extent**2 and min(shoot,reserve,bud_mass)>=0):
            raise ValueError('Invalid initial pools')
        self.cfg = config
        self.rng = np.random.default_rng(seed)
        self.area = np.full(n,area,float)
        self.shoot = np.full(n,shoot,float)
        self.reserve = np.full(n,reserve,float)
        count,remainder = self.units(np.full(n,bud_mass,float))
        self.buds = count
        self.developing = remainder
        self.litter = np.zeros(n)
        self.cleanup()

    def units(self,mass):
        count = np.floor(mass/self.cfg.unit+1e-12).astype(np.int64)
        return count,np.maximum(0.,mass-count*self.cfg.unit)

    def mass(self):
        return self.shoot+self.reserve+self.developing+self.cfg.unit*self.buds+self.litter

    def cleanup(self):
        residual = self.shoot<self.cfg.minimum
        self.litter += np.where(residual,self.shoot,0.)
        self.shoot[residual] = 0.
        empty = residual & (self.buds==0)
        self.litter[empty] += self.reserve[empty]+self.developing[empty]
        self.reserve[empty] = self.developing[empty] = self.area[empty] = 0.

    def step(self,upper,lower,demand=4.,*,root_allocator=None, community=None):
        """Daily accessible water depths (mm). No carryover of unused supply."""
        c = self.cfg
        rule = c.rules
        old = self.mass()
        old_area = self.area.copy()
        density = np.divide(self.shoot,self.area,out=np.zeros_like(self.area),where=self.area>0)
        if community is not None:
            if root_allocator is not None:
                raise ValueError('Community has already allocated water')
            request, uptake, evap, wet, canopy = community
            if np.any(uptake>request+1e-10) or np.any(uptake<0):
                raise ArithmeticError('Invalid community uptake')
        else:
            canopy = density
            request = .8*demand*(1-np.exp(-density/100))
            evap = np.minimum(upper,demand-request)
            if root_allocator is None:
                top = np.minimum(upper-evap,.85*request)
                bottom = np.minimum(lower,.15*request)
            else:
                top,bottom = root_allocator(upper-evap,lower,request)
            uptake = top+bottom
            if root_allocator is None:
                wet = .85*(upper-evap-top)+.15*(lower-bottom)>2
            else:
                wet = .85*root_allocator.upper+.15*root_allocator.lower>2
        stress = np.clip(1-uptake/np.maximum(request,1e-30),0,1)
        growth = rule.efficiency*uptake*self.area*np.maximum(0,1-canopy/rule.capacity)
        loss = self.shoot*(.008+rule.stress_loss*stress)*rule.mortality

        # Old buds must pay upkeep before new growth is credited.
        upkeep = rule.maintenance*c.unit
        supported = self.buds if upkeep==0 else np.minimum(self.buds,
                    np.floor(self.reserve/upkeep+1e-12).astype(np.int64))
        respiration = supported*upkeep
        self.reserve = np.maximum(0.,self.reserve-respiration)
        if c.maintain_developing and rule.maintenance > 0:
            # Completed buds have priority. Unsupported tissue becomes litter.
            kept = np.minimum(self.developing, self.reserve / rule.maintenance)
            cost = kept * rule.maintenance
            self.litter += self.developing - kept
            self.developing = kept
            self.reserve = np.maximum(0., self.reserve - cost)
            respiration += cost
        dead = self.buds-supported+self.rng.binomial(supported,c.hazard)
        self.buds -= dead
        willing = self.rng.binomial(self.buds,c.recruit)*((density<15)&wet)
        recruits = np.minimum(willing,np.floor(self.reserve/c.activation+1e-12).astype(np.int64))
        self.reserve = np.maximum(0.,self.reserve-recruits*c.activation)
        self.buds -= recruits
        # Only new investment depends on current support. Dormant pools survive.
        support = self.area
        if c.support_density is not None:
            support = self.shoot / np.maximum(c.support_density, canopy)
        bank = np.minimum(c.storage*growth,np.maximum(0.,50*support-self.reserve))
        investment = np.minimum(c.bud_fraction*growth,np.maximum(0.,5*support-self.buds*c.unit-self.developing))
        formed,self.developing = self.units(self.developing+investment)
        self.buds += formed
        self.reserve += bank
        self.shoot += growth-bank-investment+recruits*(c.unit+c.activation)-loss
        self.litter += loss+dead*c.unit
        self.cleanup()

        # A rooted square expands only with growth, subject to shoot support.
        target = np.minimum(self.shoot/25,c.extent**2)
        limit = (np.sqrt(self.area)+c.speed)**2
        self.area = np.where(growth>0,np.maximum(self.area,np.minimum(target,limit)),self.area)
        error = abs(self.mass()-old-growth+respiration)
        if (not np.all(error<1e-8) or np.any(self.buds<0) or np.any(self.reserve<0)
                or np.any(self.developing>=c.unit) or np.any(evap+uptake>demand+1e-9)
                or np.any((old_area==0)&(self.area!=0))):
            raise ArithmeticError('Patch accounting failed')
        return dict(growth=growth,respiration=respiration,formed=formed,dead=dead,
                    recruits=recruits,uptake=uptake*old_area,evaporation=evap*old_area,error=error)
