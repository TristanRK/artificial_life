"""Show spatial recurrence and track the same locations after year 20."""
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np
from .refuges import BRANCHES
from .recruit_report import read
from .spatial_check import OUT


def plot():
    cells = read('refuge_map.csv')
    summary = read('refuge_summary.csv')
    colors = ['#eee9dc','#d76c24','#457998','#326840']
    fig = plt.figure(figsize=(13,8))
    grid = fig.add_gridspec(3,4,left=.10,right=.52,bottom=.17,top=.78,hspace=.18,wspace=.14)
    fig.text(.055,.925,'Where do shallow plants persist?',size=21,weight='bold',color='#173c31')
    fig.text(.055,.875,'Year 20   /   12 × 12 cells per valley   /   South outlet at the bottom')
    for pattern in range(3):
        for seed in range(4):
            ax = fig.add_subplot(grid[pattern,seed])
            data = np.zeros((12,12),int)
            for r in cells:
                if int(r['pattern'])==pattern and int(r['seed'])==seed:
                    data[int(r['row'])-1,int(r['col'])-1] = (float(r['shallow'])>.01)+2*(float(r['deep'])>.01)
            ax.imshow(data,cmap=ListedColormap(colors),vmin=0,vmax=3,interpolation='nearest')
            ax.set_xticks([])
            ax.set_yticks([])
            for x in (3.5,7.5):
                ax.axvline(x,color='white',lw=.8)
            for edge in ax.spines.values():
                edge.set_visible(False)
            if pattern==0:
                ax.set_title(f'Weather {seed}',size=10)
            if seed==0:
                ax.set_ylabel(f'Map {pattern}',rotation=0,labelpad=25,va='center')
    fig.legend(handles=[Patch(color=c,label=l) for c,l in zip(colors,
                ('Neither','Shallow only','Deep only','Both'))],loc='lower left',
               bbox_to_anchor=(.08,.095),frameon=False,ncol=4,fontsize=9)
    fig.text(.065,.062,'Loamy sand, silt and silty clay run from left to right.',fontsize=9)
    for i,(g,title) in enumerate([('original_seven','Original seven cells'),('all','All year-20 shallow cells')]):
        ax = fig.add_axes([.61,.56-.37*i,.345,.23])
        subset = [r for r in summary if r['group']==g]
        count = int(subset[0]['cells'])
        ax.axvspan(20.5,22.5,color='#f6ead1')
        for j,(branch,label) in enumerate(zip(BRANCHES,('Continued','Drought','Changed storms'))):
            vals = [int(r['occupied']) for r in subset if r['branch']==branch]
            ax.plot(range(20,41),[count,*vals],label=label,color=['#00695c','#b5551c','#674c9b'][j],
                    lw=2,ls=['-','--',':'][j],marker='os^'[j],ms=4,markevery=(j,3))
        ax.set_title(title,loc='left',weight='bold')
        ax.grid(axis='y',alpha=.25)
        ax.set_xlim(19.7,40.3)
        ax.set_ylim(-.05*count,1.08*count)
        ax.set_xticks([20,25,30,35,40])
        ax.set_ylabel('Occupied cells')
        ax.spines[['top','right']].set_visible(False)
        if i:
            ax.set_xlabel('Year')
            ax.legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.28),fontsize=9)
    fig.savefig(OUT/'refuges.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    plot()
