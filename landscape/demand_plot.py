"""Matched feedback decomposition and moisture versus biomass trade-off."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .field_weather import read, OUT


def plot():
    scores = {(r['year'],r['treatment'],r['mode']):r for r in read('plant_demand_scores.csv')}
    fig,axes = plt.subplots(1,2,figsize=(10,4.5),layout='constrained')
    for i,year in enumerate(('2020','2024')):
        def score(t,key,surface='baseline'):
            return float(scores[year,t,surface][key])
        a = axes[0]
        base = score('live','uptake')
        replay = score('prescribed','uptake','skin_stage')
        live = score('live','uptake','skin_stage')
        for left,value,color,label in [(0,replay-base,'#246782','Baseline vegetation replay'),
                                       (replay-base,live-replay,'#d67d38','Additional plant feedback')]:
            a.bar(i,value,bottom=left,width=.52,color=color,label=label if i==0 else None)
            a.text(i,left+value/2,f'{value:.1f}',ha='center',va='center',color='white')
        b = axes[1]
        for t,label,color in [('live','Baseline','#263952'),('vpd','Air','#ae5721'),
                              ('soil','Soil','#3676a5'),('both','Both','#138374'),
                              ('lower_request','25% lower request','#8554a0')]:
            b.scatter(score(t,'lower'),score(t,'peak_shoot'),s=65,marker=('o','^')[i],
                      color=color,label=label if i==0 else None)
    a.set_xticks([0,1],['2020','2024 (short)'])
    a.set_ylim(0,100)
    a.set_ylabel('Increase in uptake (mm)')
    a.set_title('Effect of 10 cm two-stage drying')
    a.legend(frameon=False,loc='upper left',fontsize=9)
    b.set_title('Original surface  /  ● 2020    ▲ 2024 (short)')
    b.set_xlabel('Deep moisture MAE (percentage points)')
    b.set_ylabel('Peak shoots (g/m²)')
    b.set_ylim(110,260)
    b.legend(frameon=False,fontsize=8,loc='lower right')
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
        ax.set_axisbelow(True)
    fig.savefig(OUT/'plant_demand.png',dpi=150)


if __name__=='__main__':
    plot()
