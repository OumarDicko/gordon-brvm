"""Calculs de lecture et figures monochromes de RECHERCHES_SEUILS.md.
Lancer à la racine avec Python, numpy, pandas et matplotlib.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from cohorte import a, g, e, r, b, op, neg, held, perf, end, pd, np

dest = Path(__file__).resolve().parent
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'seuils', 'font.family':'DejaVu Sans',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
                     'font.size':11,'axes.axisbelow':True,'ytick.major.size':0})
def fmt(x):
    return f'{100*x:.2f} %'.replace('.',',').replace('-','−')
def save(fig,name):
    fig.savefig(dest/(name+'.svg'),bbox_inches='tight',metadata={'Date':None})
    plt.close(fig)
def read(key):
    return pd.read_csv('verification/seuils/'+key+'.csv',sep=';',decimal=',')
z=read('synthese')
z=z[(z.frais>0)&((z['style'].eq('strict') & z.tranches.eq(1)) | z.regle.eq('Rang'))]
h=read('mensuel')
tab=z[z.periode=='Total']
print(tab.to_string(index=False))
print(pd.crosstab(read('parcours').regle,read('parcours').comparaison_achat))
print(pd.crosstab(read('parcours').regle,read('parcours').motif))
print('Nombre de titres distincts',a.titre.nunique())
print('Perdants, par exercice et BPA',neg[['t','ex1','ex2','eps','prix','val','ret']].round(3))
print('Rebond jusqu’à la sortie',sum(neg.post>neg.postdec),sum(neg.post>neg.postmed))
print('Ouverts par année de sortie',op.n.str[:4].value_counts())
fig,axes=plt.subplots(1,2,figsize=(11,3.55))
for i,(ax,period,title) in enumerate(zip(axes,['Total','2016–2019'],['Par an de 2015 à 2026','Cumul de 2016 à 2019'])):
    u=z[z.periode==period]
    assert list(u.regle)==['Rang','Rang','0','0.1','0.2']
    vals=u.cumule if i else u.annualise
    ax.set_title(title,loc='left',pad=16,fontweight='bold')
    ax.barh(range(5),vals,height=.49,color=['.53','.53','.25','.25','.08'])
    ax.set_yticks(range(5),['Classement, trois tranches','Classement mensuel','Seuil de 0 %','Seuil de 10 %','Seuil de 20 %'] if i==0 else [])
    ax.set_xlim((-.41,.46) if i else (0,.31))
    ax.invert_yaxis()
    ax.axvline(0,color='black',lw=.7)
    ax.spines['bottom'].set_visible(False)
    ax.set_xticks([])
    for j,v in enumerate(vals):
        ax.text(v+np.sign(v)*(.017 if i else .006),j,fmt(v),ha='left' if v>=0 else 'right',va='center')
save(fig,'comparaison')
fig,ax=plt.subplots(figsize=(10,4.2))
for key,name,style in [('Rang','Classement principal',':'),('0.1','Seuil de 10 %','--'),('0.2','Seuil de 20 %','-')]:
    x=h[h.regle==key].set_index('mois')
    v=100*x.richesse.loc[:'2019-12']
    v=pd.concat([pd.Series({'2015-01':100.}),v])
    print(key,'fins années',v[v.index.str.endswith('-12')].round(3).tolist())
    ax.plot(range(len(v)),v,style,color='black',lw=1.8,label=name)
    ax.text(59.6,v.iloc[-1],f'{v.iloc[-1]:.2f}'.replace('.',','),va='center',weight='bold')
ax.set_xticks([0,11,23,35,47,59],['Janv. 2015']+['Déc. '+str(k) for k in range(2015,2020)])
ax.set_xlim(0,65)
ax.set_ylabel('Valeur de 100 F CFA après commissions')
ax.grid(axis='y',color='.86')
ax.legend(frameon=False,ncol=3,loc='lower left',bbox_to_anchor=(0,1))
ax.axvspan(0,33,color='.93',zorder=-2)
ax.text(16.5,ax.get_ylim()[0]+3,'Seuil de 20 % entièrement liquide',ha='center',size=10)
save(fig,'baisse')
fixed=sorted(set(e[end])-held(end))
assert len(fixed)==17
v=perf(end,'2021-12')
assert v[fixed+list(neg.t)].notna().all()
med=v[fixed].median()
w=v[neg.t].sort_values()
print('13 perdants, témoins',w.median(),med,(w>med).sum())
fig,ax=plt.subplots(figsize=(10,5))
ax.barh(w.index,w,color='.26',height=.57)
ax.axvline(med,color='black',linestyle='--')
ax.text(4.6,10.9,'Médiane des 17 non-détenus   '+fmt(med),bbox=dict(fc='white',ec='none'),fontsize=10)
for j,q in enumerate(w):
    ax.text(q+.09,j,fmt(q),va='center',fontsize=10,bbox=dict(fc='white',ec='none',pad=.4))
ax.set_xlim(0,w.max()*1.15)
ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{100*x:.0f} %'))
ax.grid(axis='x',color='.90')
ax.set_title('Si les 13 titres en perte fin 2019 avaient été conservés deux ans',loc='left',weight='bold',pad=14)
ax.set_xlabel('Rendement cumulé de janvier 2020 à décembre 2021, dividendes réinvestis, hors frais')
save(fig,'rebond')
fig,ax=plt.subplots(figsize=(10,3.7))
for grp,name,style in [(neg,'13 titres en perte fin 2019','-'),(op,'17 titres détenus fin 2019','--')]:
    ds=[str(k)+'-12' for k in range(2020,2026)]
    counts=[(perf(end,d)[grp.t]>perf(end,d)[fixed].median()).sum() for d in ds]
    print(name,counts)
    ax.plot(range(6),counts,style,marker='o',color='black',label=name)
ax.set_xticks(range(6),[str(k) for k in range(2020,2026)])
ax.set_yticks(range(8,15))
ax.set_xlabel('Fin de la période de détention simulée, à partir de fin 2019')
ax.set_ylabel('Nombre de titres au-dessus de la médiane')
ax.grid(axis='y',color='.9')
ax.legend(frameon=False,ncol=2,loc='lower left',bbox_to_anchor=(0,1))
save(fig,'horizons')
