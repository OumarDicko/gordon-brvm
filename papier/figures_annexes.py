import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, textwrap
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
import pathlib, os; os.chdir(pathlib.Path(__file__).resolve().parent)
D=str(pathlib.Path(__file__).resolve().parent.parent)+'/'   # racine du dépôt

import matplotlib.ticker as _mt
def virg(fig):
    for ax in fig.axes:
        for axis,sc in ((ax.xaxis,ax.get_xscale()),(ax.yaxis,ax.get_yscale())):
            if sc=='linear' and isinstance(axis.get_major_formatter(),_mt.ScalarFormatter):
                axis.set_major_formatter(_mt.FuncFormatter(lambda x,p: ('%g'%round(x,6)).replace('.',',').replace('-','−')))
N='#1A1A1A'; G='#8C8C8C'; GL='#E6E6E6'
def cadre(fig,titre,sous,lecture):
    fig.text(0.01,0.985,'\n'.join(textwrap.wrap(titre,80)),fontsize=11,fontweight='bold',va='top')
    fig.text(0.01,0.905,'\n'.join(textwrap.wrap(sous,115)),fontsize=8,color='#555555',va='top')
    fig.text(0.01,0.015,'\n'.join(textwrap.wrap('Lecture : '+lecture,112)),fontsize=8,color='#333333',va='bottom')
def fr(x,d=2): return f'{x:.{d}f}'.replace('.',',').replace('-','−')
pts=lambda x,d=2: fr(x,d)+(' point' if abs(round(x,d))<2 else ' points')   # accord : moins de 2, singulier
def grille(ax): ax.grid(axis='y',color=GL,lw=0.8); ax.set_axisbelow(True)

# banques selon leurs fonds propres (annexe E.2)
_B=pd.read_excel(D+'moteur_papier/dividende_eco.xlsx',sheet_name='banques_fonds_propres')   # moteur_papier/dividende_eco.py
ex=list(_B.exercice); hi=list(100*_B.payout_fp_eleves); lo=list(100*_B.payout_fp_faibles)
fig,ax=plt.subplots(figsize=(7.2,3.6)); fig.subplots_adjust(top=0.77,bottom=0.18,left=0.08,right=0.95)
ax.plot(ex,hi,color=N,lw=1.8,marker='o',ms=3); ax.plot(ex,lo,color=G,lw=1.8,marker='o',ms=3)
for xx,a,b in zip(ex,hi,lo):
    ax.text(xx,a+2.5,fr(a,1),ha='center',fontsize=6.5); ax.text(xx,b-5,fr(b,1),ha='center',fontsize=6.5,color='#555555')
ax.text(2025.3,hi[-1],'Plus de\nfonds propres',fontsize=7.5,va='center'); ax.text(2025.3,lo[-1],'Moins de\nfonds propres',fontsize=7.5,va='center',color='#555555')
ax.set_ylim(0,85); ax.set_xlim(2012.5,2026.6); grille(ax); ax.set_ylabel('Part distribuée médiane, %')
cadre(fig,'Les banques les mieux capitalisées distribuent davantage chaque année','Part distribuée médiane des banques, au-dessus ou au-dessous de la médiane de leurs fonds propres rapportés aux crédits à la clientèle',"en 2021, les banques les mieux capitalisées distribuent "+fr(hi[ex.index(2021)])+" % de leur bénéfice, les autres "+fr(lo[ex.index(2021)])+" % ; les mieux capitalisées distribuent plus "+str(int(_B.plus_eleve.sum()))+" années sur "+str(len(_B))+".")
virg(fig); fig.savefig('figA/a_banques.pdf'); plt.close(fig)

