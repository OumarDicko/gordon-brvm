"""Courbes des tiers et écarts annuels du papier."""
import pandas as pd, numpy as np, json, matplotlib, textwrap
matplotlib.use('Agg'); import matplotlib.pyplot as plt
import pathlib
D=str(pathlib.Path(__file__).resolve().parent.parent)+'/'   # racine du dépôt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})

import matplotlib.ticker as _mt
def virg(fig):
    for ax in fig.axes:
        for axis,sc in ((ax.xaxis,ax.get_xscale()),(ax.yaxis,ax.get_yscale())):
            if sc=='linear' and isinstance(axis.get_major_formatter(),_mt.ScalarFormatter):
                axis.set_major_formatter(_mt.FuncFormatter(lambda x,p: ('%g'%round(x,6)).replace('.',',').replace('-','−')))
N='#1A1A1A'; G='#8C8C8C'; G2='#C8C8C8'; GL='#E6E6E6'
def cadre(fig,titre,sous,lecture):
    lt=textwrap.wrap(titre,80); ls=textwrap.wrap(sous,115)
    fig.text(0.01,0.985,'\n'.join(lt),fontsize=11,fontweight='bold',va='top')
    ys=0.985-0.062*len(lt); fig.text(0.01,ys,'\n'.join(ls),fontsize=8,color='#555555',va='top')
    fig.subplots_adjust(top=ys-0.048*len(ls)-0.03)
    fig.text(0.01,0.015,'\n'.join(textwrap.wrap('Lecture : '+lecture,125)),fontsize=8,color='#333333',va='bottom')
fr=lambda x,d=2: f'{x:.{d}f}'.replace('.',',').replace('-','−')
pts=lambda x,d=2: fr(x,d)+(' point' if abs(round(x,d))<2 else ' points')   # accord : moins de 2, singulier
grille=lambda ax: (ax.grid(axis='y',color=GL,lw=0.8), ax.set_axisbelow(True))
J=json.load(open(D+'calculs_papier/chiffres_v8.json')); RS=pd.read_csv(D+'contre_calcul/risque.csv',index_col=0)
# f1 : trois tiers
W=pd.read_csv(D+'contre_calcul/richesse.csv',index_col=0); W.index=pd.PeriodIndex(W.index,freq='M').to_timestamp()
fig,ax=plt.subplots(figsize=(7.2,3.9)); fig.subplots_adjust(top=0.79,bottom=0.17,left=0.08,right=0.78)
ks=[('tiers1',N,2,'-'),('tiers2',G,1.6,'-'),('tiers3',G2,1.6,'-'),('univers',G,1,'--')]
fin=sorted([(W[k].iloc[-1],k) for k,*_ in ks]); pos={}; last=None
for v,k in fin:
    y=v if last is None else max(v,last*1.32); pos[k]=y; last=y
for k,c,lw,ls in ks:
    ax.plot(W.index,W[k],color=c,lw=lw,ls=ls); nm={'tiers1':'Tiers 1 (sous-évalué)','tiers2':'Tiers 2','tiers3':'Tiers 3 (surévalué)','univers':'Univers'}[k]
    ax.text(W.index[-1],pos[k],f"  {nm} : {fr(100*RS.at[k,'net'])} %",fontsize=7.5,va='center',color=c if c!=G2 else '#777777')
ax.set_yscale('log'); ax.set_yticks([0.5,1,2,4,8]); ax.set_yticklabels(['0,5','1','2','4','8']); ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); grille(ax); ax.set_ylabel('Richesse (1 en janvier 2015)')
cadre(fig,'Le tiers le plus sous-évalué se détache, les deux autres restent ensemble',"Richesse des trois tiers du classement et de l'univers, poids égaux, trois tranches, après frais, échelle logarithmique",
 f"le tiers le plus sous-évalué rapporte {fr(100*RS.at['tiers1','net'])} % par an, le tiers du milieu {fr(100*RS.at['tiers2','net'])} % et le tiers le plus surévalué {fr(100*RS.at['tiers3','net'])} %.")
virg(fig); fig.savefig('fig/f1.pdf'); plt.close(fig)
# f5 : écart année par année
A=pd.read_csv(D+'calculs_papier/annuel_v8.csv',index_col=0); e=A.ecart
fig,ax=plt.subplots(figsize=(7.2,3.6)); fig.subplots_adjust(top=0.78,bottom=0.17,left=0.08,right=0.97)
b=ax.bar([str(y)+('*' if y in (2015,2026) else '') for y in e.index],e.values,color=[N if v>0 else G for v in e.values],width=0.6)
for bb,v in zip(b,e.values): ax.text(bb.get_x()+bb.get_width()/2,v+(0.5 if v>=0 else -1.6),fr(v),ha='center',fontsize=7.5)
ax.axhline(0,color=G,lw=0.8); grille(ax); ax.set_ylabel('Points de pourcentage'); ax.set_ylim(e.min()-4,e.max()+3)
cadre(fig,f"Le portefeuille principal fait mieux que l'univers {int((e>0).sum())} années sur {len(e)}","Écart de rendement annuel entre le portefeuille principal et l'univers éligible, trois tranches, après frais ; * années incomplètes : février – décembre 2015, janvier – novembre 2026",
 f"en {int(e.idxmax())}, le portefeuille principal devance l'univers de {fr(e.max())} points, sa plus forte avance ; son plus fort retard, en {int(e.idxmin())}, atteint {fr(-e.min())} points ; l'écart médian est de {fr(e.median())} points.")
virg(fig); fig.savefig('fig/f5.pdf'); plt.close(fig)
