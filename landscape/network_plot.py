"""Habitat and population maps for seed zero."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from .patch_network import CUT, RESTORE, END, SHAPE
from .field_weather import OUT, read


def plot():
    rows = read('network_maps.csv')
    modes = [('reference','Retreat + arrivals'),('closed','Retreat, no arrivals'),
             ('retained_closed','No forced retreat\nNo arrivals'),('averaged','50 cm water grid')]
    colors = ['#f2eadc','#b4dbe4','#cf6c2c','#228163']
    fig,axes = plt.subplots(len(modes),3,figsize=(10,7.6))
    for i,(mode,name) in enumerate(modes):
        for j,day in enumerate((CUT,RESTORE,END)):
            ax = axes[i,j]
            cells = [r for r in rows if r['mode']==mode and int(r['day'])==day]
            values = [3 if float(r['shoot'])>0 else 2 if int(r['buds']) else
                      1 if float(r['water']) else 0 for r in cells]
            ax.imshow(np.array(values).reshape(SHAPE),vmin=0,vmax=3,
                      cmap=matplotlib.colors.ListedColormap(colors),interpolation='nearest')
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(False)
            if not i:
                ax.set_title(['Before drying','After 180 dry days','3,000 days after restoration'][j],fontsize=11)
            if not j:
                ax.set_ylabel(name,rotation=0,ha='right',va='center',labelpad=10)
    fig.subplots_adjust(left=.18,right=.99,top=.92,bottom=.11,wspace=.05,hspace=.1)
    fig.legend(handles=[Patch(color=c,label=k) for c,k in zip(colors,
               ['Dry, empty','Water available, empty','Dormant','Active shoots'])],
               loc='lower center',ncol=4,frameon=False)
    fig.savefig(OUT/'patch_network.png',dpi=160)


if __name__=='__main__':
    plot()
