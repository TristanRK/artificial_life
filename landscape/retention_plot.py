"""Show layer tradeoffs for each assumed profile."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .field_weather import OUT, read
from .retention import MODES


def plot():
    rows = [r for r in read('retention.csv') if r['seconds']=='900']
    fig,axes = plt.subplots(1,2,figsize=(10,5),sharey=True,layout='constrained')
    for ax,key,title in zip(axes,('upper_mae_pp','lower_mae_pp'),('0–20 cm','20–100 cm')):
        values = []
        for mode in MODES[1:]:
            group = []
            for year in ('2022','2023'):
                for soil in ('0','1','2'):
                    errors = {r['mode']:float(r[key]) for r in rows
                              if r['year']==year and r['soil']==soil}
                    group.append(errors[mode]-errors['control'])
            values.append(group)
        im = ax.imshow(values,cmap='RdBu_r',vmin=-7,vmax=7)
        for i,row in enumerate(values):
            for j,v in enumerate(row):
                ax.text(j,i,f'{v:+.1f}',ha='center',va='center',color='white' if abs(v)>4 else 'black')
        ax.axvline(2.5,color='white',lw=3)
        ax.set_xticks(range(6),['Sand','Silt','Clay']*2)
        ax.set_yticks(range(4),['Bottom only','Gravity','Downward','Bidirectional'])
        ax.set_xlabel('2022                         2023')
        ax.set_title(title)
    fig.suptitle('Change in moisture error vs control (percentage points)\nBlue means smaller error, red means larger error')
    fig.savefig(OUT/'retention.png',dpi=150,bbox_inches='tight')


if __name__=='__main__':
    plot()
