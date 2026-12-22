"""Recovery probabilities in matched wet and dry-start trials."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .viability_grid import PATTERNS, SIZES, POLICIES
from .field_weather import OUT, read


def plot():
    values = {(int(r['dry']),r['policy'],r['pattern'],float(r['size'])):
              int(r['reached'])/int(r['trials']) for r in read('viability_grid.csv')
              if float(r['threshold'])==.01}
    fig,axes = plt.subplots(2,4,figsize=(12,5.8),sharex=True,sharey=True,layout='constrained')
    for i,dry in enumerate((0,28)):
        for j,mode in enumerate(POLICIES):
            ax = axes[i,j]
            im = ax.imshow([[values[dry,mode,p,s] for s in SIZES] for p in PATTERNS],
                           vmin=0,vmax=1,cmap='viridis',aspect='auto')
            if i==0:
                ax.set_title(['Current','Total mass','Bud + reserve','Random loss'][j])
            if j==0:
                ax.set_ylabel(('Wet start','28 dry days')[i])
            ax.set_xticks(range(7),['1e−12','1e−8','1e−5','.001','.01','.1','1'],rotation=45)
            ax.set_yticks(range(8),['Balanced','Shoot only','Buds only','Reserves only',
                                    'Dormant','Low reserves','Tiny bud','High reserves'])
    fig.colorbar(im,ax=axes,label='Fraction reaching 1 g/m²')
    fig.suptitle('Recovery within 365 wet days  /  experimental scale 0.01 g/m²')
    fig.supxlabel('Initial mass multiplier (g/m²)')
    fig.savefig(OUT/'viability.png',dpi=150)


if __name__=='__main__':
    plot()
