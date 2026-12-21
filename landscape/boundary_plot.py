"""Paired Stillwater results across assumed boundaries."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from statistics import mean
from .field_weather import read, OUT


def plot():
    rows = [r for r in read('boundaries.csv') if r['seconds']=='150']
    fig,axes = plt.subplots(2,2,figsize=(9,6),layout='constrained',sharex=True,sharey='row')
    for j,year in enumerate(('2022','2023')):
        for i,layer in enumerate(('upper','lower')):
            ax = axes[i,j]
            for offset,b,color in zip((-.24,0,.24),('free','restricted','table'),
                                      ('#294361','#dc873c','#198780')):
                vals = [mean(float(r[layer+'_mae']) for r in rows if r['year']==year
                             and r['deep']==str(d) and r['boundary']==b) for d in range(3)]
                ax.bar([d+offset for d in range(3)],vals,.23,color=color,
                       label={'free':'Free','restricted':'Restricted','table':'Fixed water table'}[b])
            if not i:
                ax.set_title(year)
            if not j:
                ax.set_ylabel(('0–20 cm' if i==0 else '20–100 cm')+' MAE (pp)')
            ax.set_xticks(range(3),['Loamy sand','Silt','Silty clay'])
            ax.spines[['top','right']].set_visible(False)
            ax.set_axisbelow(True)
            ax.grid(axis='y',alpha=.2)
    axes[0,0].legend(frameon=False,fontsize=8)
    fig.suptitle('Stillwater moisture error by subsoil and lower boundary')
    fig.savefig(OUT/'boundaries.png',dpi=150)


if __name__=='__main__':
    plot()
