"""Plot paired niche outcomes from the validated contrast table."""
import matplotlib.pyplot as plt
import numpy as np
from .recruit_report import read
from .spatial_check import OUT


def plot(rows):
    fig, axes = plt.subplots(1,2,figsize=(12,7.6))
    fig.subplots_adjust(left=.20,right=.95,wspace=.25,top=.78,bottom=.18)
    measures = ['alone','mixed','gained_removed','gained','retained']
    labels = ['Alone','Mixed','Resident\nremoved','Resident\nkept','Both\nremain*']
    names = []
    for ax,group in zip(axes,('shallow','deep')):
        matrix = []
        for climate in ('standard','wetter','longer'):
            for texture,name in enumerate(('Loamy sand','Silt','Silty clay')):
                part = [r for r in rows if r['year']=='10' and r['entrant']==group and
                        r['climate']==climate and int(r['texture'])==texture]
                def percent(k):
                    den = sum(int(r['cells' if k in ('alone','mixed') else 'eligible']) for r in part)
                    return 100*sum(int(r[k]) for r in part)/den if den else np.nan
                matrix.append([percent(k) for k in measures])
                if group=='shallow':
                    names.append(name)
        m = np.array(matrix)
        ax.imshow(m,vmin=0,vmax=100,cmap='BuGn',aspect='auto')
        for (y,x),v in np.ndenumerate(m):
            label = '—' if np.isnan(v) else ('<1%' if 0<v<.5 else f'{v:.0f}%')
            ax.text(x,y,label,ha='center',va='center',color='white' if v>65 else '#123b34')
        ax.set_xticks(range(5),labels)
        ax.xaxis.tick_top()
        ax.set_yticks(range(9),names if group=='shallow' else ['']*9)
        ax.tick_params(length=0,pad=7)
        ax.set_title(group.capitalize()+'-rooted group',pad=14,weight='bold')
        for y in (2.5,5.5):
            ax.axhline(y,color='white',lw=4)
        ax.axvline(1.5,color='white',lw=4)
        for spine in ax.spines.values():
            spine.set_visible(False)
    for i,label in enumerate(('500 mm\n180 days','750 mm\n180 days','500 mm\n300 days')):
        axes[0].text(-2.45,1+3*i,label,ha='center',va='center',weight='bold',color='#194a42')
    fig.text(.04,.94,'Where do the two plant groups persist?',size=19,weight='bold',color='#173c31')
    fig.text(.04,.896,'Year 10   /   Three weather sequences × two soil layouts   /   Cells pooled within each texture')
    fig.text(.04,.115,'Alone and mixed show occupancy across all cells. The last three columns use only cells occupied by the resident at year 5.',size=10)
    fig.text(.04,.085,'Removed and kept show newcomers above their starting mass after five years. *Both remain also requires the resident above 0.01 g/m².',size=10)
    fig.text(.04,.052,'Dashes indicate no eligible cells. Rainfall labels give annual amount and wet-season length. Each year has 35 storms.',size=10)
    fig.savefig(OUT/'niches.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    plot([r for r in read('niche_contrasts.csv') if r['texture']!='all'])
