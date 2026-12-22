"""Show reserve exposure and contrasting multi-cycle outcomes."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .field_weather import read, OUT


def plot():
    rows = [r for r in read('repeated_cycles.csv') if float(r['start'])==1
            and r['supply']=='full' and r['wet']=='56']
    fig,axes = plt.subplots(2,2,figsize=(10,6),layout='constrained',sharex=True,sharey='row')
    for j,regime in enumerate(('regular','long')):
        for mode,label,color in [('combined','No reserve spending','#263952'),
                                 ('buffer','20% allocation','#c16323'),('saver','35% allocation','#147e85')]:
            a = [r for r in rows if r['regime']==regime and r['a']==mode]
            x = list(range(1,len(a)+1))
            for i,k in enumerate(('shoots','reserve')):
                ax = axes[i,j]
                ax.plot(x,[float(r[k]) for r in a],color=color,label=label,lw=2)
                ax.axvline(6.5,color='#888888',ls=':',lw=1)
                ax.spines[['top','right']].set_visible(False)
                ax.grid(axis='y',alpha=.15)
            axes[1,j].scatter([t for t,r in zip(x,a) if int(r['depleted'])],
                              [{'combined':-2,'buffer':-5,'saver':-8}[mode]]*sum(int(r['depleted']) for r in a),
                              marker='|',color=color)
        axes[0,j].set_title(('28' if j==0 else '56')+' dry days, 56 recovery days')
        axes[1,j].set_xlabel('Cycle including six initial cycles')
    axes[0,0].set_ylabel('Closing shoots (g/m²)')
    axes[1,0].set_ylabel('Closing reserves (g/m²)')
    axes[1,0].set_yticks([0,10,20,30,40,50])
    axes[0,0].legend(frameon=False,fontsize=8,loc='lower right')
    fig.suptitle('Full recovery supply  /  ticks below zero mark reserve depletion within a cycle')
    fig.savefig(OUT/'repeated.png',dpi=150)


if __name__=='__main__':
    plot()
