"""Plot annual cell counts after running facilitation_report."""
import matplotlib.pyplot as plt
from .recruit_report import read
from .spatial_check import OUT


def plot():
    rows = read('facilitation_summary.csv')
    fig,axes = plt.subplots(1,3,figsize=(13,5.6))
    fig.subplots_adjust(top=.74,bottom=.3,wspace=.33,left=.07,right=.98)
    panels = [
        ('Starting biomass', [('mixed','Mixed 65 + 65'),('solo','Shallow 65'),
                              ('split','Mixed 32.5 + 32.5'),('half_solo','Shallow 32.5')]),
        ('Deep shoot replay', [('mixed','Shade and uptake'),('shade_only','Shade only'),
                               ('roots_only','Uptake only'),('neither','Neither')]),
        ('Original mixed valley', [('shared','Both groups'),('active','Shallow shoots active'),
                                   ('positive','Any shallow tissue')])]
    for i,(title,series) in enumerate(panels):
        ax = axes[i]
        for j,(key,label) in enumerate(series):
            part = [r for r in rows if r['case']==('mixed' if i==2 else key)
                    and int(r['year'])<=(25 if i==2 else 10)]
            ax.plot([int(r['year']) for r in part],
                    [int(r[key if i==2 else 'occupied']) for r in part],
                    ['-','--','-.',':'][j],color=['#11675c','#bd551a','#4651a2','#623558'][j],
                    lw=2.3,marker='o',markersize=3,label=label)
        ax.set_title(title,loc='left',weight='bold')
        ax.set_ylim(-15,900)
        ax.set_xticks([1,5,10,15,20,25] if i==2 else [1,3,5,7,10])
        ax.set_xlabel('Year')
        ax.spines[['right','top']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
        ax.legend(loc='upper left',bbox_to_anchor=(0,-.22),fontsize=9,frameon=False)
    axes[0].set_ylabel('Cells out of 864')
    fig.text(.055,.91,'Shallow plant persistence across six valleys',size=18,weight='bold',color='#173c31')
    fig.text(.055,.84,'First two panels show year-end shallow occupancy. Starting masses are in g/m². Active shoots are counted at any point during the year.')
    fig.savefig(OUT/'facilitation.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    plot()
