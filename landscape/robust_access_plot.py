"""Visual summary for Phase 2C.5i. Run after robust_access_report."""
import numpy as np
import matplotlib.pyplot as plt
from .access_robustness import MAIN
from .recruit_report import read
from .spatial_check import OUT


def plot():
    data = {(r['case'],int(r['year'])):r for r in read('access_summary.csv')
            if r['climate']=='standard'}
    fig, axes = plt.subplots(2,2,figsize=(11,8.4),gridspec_kw={'width_ratios':[1,1.6]})
    fig.subplots_adjust(left=.09,right=.96,top=.81,bottom=.12,wspace=.37,hspace=.53)
    fig.text(.06,.936,'How much water should trigger regrowth?',size=19,weight='bold',color='#153d36')
    fig.text(.06,.89,'Shallow plants across six valleys   /   500 mm in 180 days   /   No seed arrivals')
    for ax,metric,title in zip(axes[:,0],['occupied','growth'],
            ['Occupied cells · year 10','New biomass · year 10 (g/m²)']):
        values = np.array([[float(data[f'q{q}_f{f}',10][metric]) for f in (60,80,95)] for q in (1,2,4)])
        ax.imshow(values,aspect='auto',cmap='BuGn',vmin=0)
        for (i,j),v in np.ndenumerate(values):
            label = f'{v:.0f}' if metric=='occupied' else f'{v:.3g}'
            ax.text(j,i,label,ha='center',va='center',weight='bold' if i==j==1 else 'normal',
                    color='white' if v>values.max()*.65 else '#132f28')
        ax.set_xticks([0,1,2],['60%','80%','95%'])
        ax.set_yticks([0,1,2],['1 mm','2 mm','4 mm'])
        ax.set_xlabel('Fraction required')
        ax.set_ylabel('Test request')
        ax.set_title(title,loc='left',weight='bold')
        for spine in ax.spines.values():
            spine.set_visible(False)
    for ax,metric,title in zip(axes[:,1],['occupied','growth'],
            ['Occupied cells · out of 864','Annual new biomass · g/m²']):
        for i,(case,name) in enumerate(zip(MAIN,['Current rule','Two layers','Upper ≥ 1.3 mm','Upper ≥ 1.6 mm'])):
            years = range(1,21)
            ax.plot(years,[float(data[case,y][metric]) for y in years],
                    color=['#465466','#0a7661','#be5517','#82509b'][i],
                    ls=['-','-','--',':'][i],lw=2.3,marker='os^x'[i],markersize=3.5,
                    markevery=(i,4),label=name)
        ax.set_xticks([1,5,10,15,20])
        ax.set_xlabel('Year')
        ax.set_title(title,loc='left',weight='bold')
        ax.grid(axis='y',alpha=.25)
        ax.spines[['top','right']].set_visible(False)
    axes[0,1].legend(ncol=2,frameon=False,fontsize=9,loc='upper right')
    fig.text(.06,.035,'Bold cells use the two-layer reference. Biomass is annual production averaged across all cells, including empty cells.',fontsize=10)
    fig.savefig(OUT/'access_robustness.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    plot()
