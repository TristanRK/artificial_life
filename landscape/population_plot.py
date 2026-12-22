"""Visualise bud survival, grid response and event costs."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .field_weather import read, OUT


def plot():
    fig,axes = plt.subplots(1,3,figsize=(13,4.5),layout='constrained')
    a,b,c = axes
    colors = {'continuous':'#c66528','individual':'#293f5e','hybrid':'#098673'}
    summaries = read('population_scale.csv')
    for mode,color in colors.items():
        rows = [r for r in summaries if r['mode']==mode and r['footprint']=='1.0']
        points = [1,4,16,64]
        a.plot(range(4),[100*sum(float(r['extinct']) for r in rows if int(r['area'])==x)/4
                         for x in points],color=color,marker='o',label=mode.title(),
               ls='--' if mode=='hybrid' else '-')
        costs = [r for r in read('population_cost.csv') if r['mode']==mode and r['cells']=='16384']
        c.bar([x+.25*(list(colors).index(mode)-1) for x in (0,1)],
              [float(r['median_ms']) for r in costs],.24,color=color)
    a.set_xticks(range(4),points)
    a.set_xlabel('Initial buds')
    a.set_ylabel('Extinction (%)')
    a.legend(frameon=False)
    a.set_title('Three survival events')
    for support,label,color in [('cell','Cell area','#c66528'),('fixed_patch','Fixed 0.25 m²','#098673')]:
        rows = [r for r in read('population_growth.csv') if r['support']==support and float(r['initial_g'])==.01]
        b.plot(range(5),[float(r['final_g']) for r in rows],marker='o',label=label,color=color)
    b.set_xticks(range(5),['1','4','16','64','256'])
    b.set_xlabel('Cells in 64 m²')
    b.set_ylabel('Shoot mass after 180 days (g)')
    b.set_title('One 0.01 g founder')
    b.legend(frameon=False)
    c.set_xticks([0,1],['1','128'])
    c.set_yscale('log')
    c.set_xlabel('Initial buds per cell')
    c.set_ylabel('Milliseconds (log scale)')
    c.set_title('Event cost in 16,384 cells')
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
        ax.set_axisbelow(True)
    fig.savefig(OUT/'population_scale.png',dpi=150)


if __name__=='__main__':
    plot()
