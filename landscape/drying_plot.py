"""Show the allocation of water and the resulting deep moisture error."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .field_weather import read, OUT

LABELS = ['Baseline','Two-stage','10 cm','10 cm + stages','Shade','Repartition',
          'Half upward rate','No upward flow','10 cm + stages + half up',
          '10 cm + stages + shade','10 cm + stages + repartition']


def plot():
    fig,axes = plt.subplots(1,2,figsize=(11,6),sharey=True,layout='constrained')
    for year,ax in zip(('2020','2024'),axes):
        rows = [r for r in read('drying_scores.csv') if r['year']==year]
        y = range(len(rows))
        left = [0.]*len(rows)
        for field,color,label in [('evaporation','#db8845','Soil evaporation'),
                                  ('shallow_uptake','#238d85','Shallow uptake'),
                                  ('deep_uptake','#284863','Deep uptake')]:
            values = [float(r[field]) for r in rows]
            ax.barh(y,values,left=left,color=color,label=label,height=.7)
            left = [a+b for a,b in zip(left,values)]
        for i,r in enumerate(rows):
            ax.text(630,i,format(float(r['lower']),'.2f'),ha='right',va='center',fontsize=9)
        ax.set_xlim(0,650)
        ax.set_xticks(range(0,601,100))
        ax.set_xlabel('Seasonal water loss (mm)')
        ax.set_title(('May 2' if year=='2020' else 'June 4')+' – September 30, '+year,loc='left')
        ax.set_title('Deep MAE\n(pp)',loc='right',fontsize=9)
        ax.set_yticks(y,LABELS)
        ax.spines[['top','right','left']].set_visible(False)
        ax.tick_params(axis='y',length=0)
    axes[0].invert_yaxis()
    axes[0].legend(loc='upper left',bbox_to_anchor=(0,-.11),ncol=3,frameon=False)
    fig.savefig(OUT/'drying.png',dpi=140)


if __name__=='__main__':
    plot()
