import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, textwrap
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
import pathlib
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
    fig.text(0.01,0.015,'\n'.join(textwrap.wrap('Lecture : '+lecture,125)),fontsize=8,color='#333333',va='bottom')
def fr(x,d=2): return f'{x:.{d}f}'.replace('.',',').replace('-','−')
pts=lambda x,d=2: fr(x,d)+(' point' if abs(round(x,d))<2 else ' points')   # accord : moins de 2, singulier
def grille(ax): ax.grid(axis='y',color=GL,lw=0.8); ax.set_axisbelow(True)

# 1. titres retrouvés par année
_H=pd.read_csv(D+'verification/titres_retrouves.csv'); _y=_H.groupby('an').agg(obs=('communs','mean'),has=('hasard','mean'))   # verification/titres_retrouves.py
an=list(_y.index); obs=list(_y.obs.round(2)); has=list(_y.has.round(2))
fig,ax=plt.subplots(figsize=(7.2,3.6)); fig.subplots_adjust(top=0.77,bottom=0.2,left=0.07,right=0.99)
x=np.arange(len(an)); w=0.38
b1=ax.bar(x-w/2,obs,w,color=N); b2=ax.bar(x+w/2,has,w,color=G)
for b,v in zip(b1,obs): ax.text(b.get_x()+b.get_width()/2,v+0.08,fr(v),ha='center',fontsize=6.5)
for b,v in zip(b2,has): ax.text(b.get_x()+b.get_width()/2,v+0.08,fr(v),ha='center',fontsize=6.5,color='#555555')
ax.set_xticks(x,[str(a) for a in an]); ax.set_ylim(0,7.2); grille(ax)
ax.text(0.99,0.97,'Noir : Gordon    Gris : hasard',transform=ax.transAxes,ha='right',va='top',fontsize=8)
cadre(fig,f'Gordon retrouve plus de futurs gagnants que le hasard {int((_y.obs>_y.has).sum())} années sur {len(_y)}','Nombre moyen de titres communs entre les dix premiers de Gordon et les dix meilleurs rendements à douze mois, par année de départ',f"en 2016, les dix premiers de Gordon comprennent en moyenne {fr(_y.obs[2016])} des dix meilleurs rendements, contre {fr(_y.has[2016])} attendus au hasard ; années sous la référence : {', '.join(str(a) for a in _y.index[_y.obs<=_y.has])}.")
virg(fig); fig.savefig('figA/a_titres.pdf'); plt.close(fig)

# 2. corrélation glissante 36 mois
c=pd.read_csv(D+'contre_calcul/correlations.csv',index_col=0); _ic=c.iloc[:,0].dropna(); s=c.moyenne36.dropna(); s.index=pd.PeriodIndex(s.index,freq='M').to_timestamp()
fig,ax=plt.subplots(figsize=(7.2,3.4)); fig.subplots_adjust(top=0.77,bottom=0.2,left=0.08,right=0.97)
ax.plot(s.index,s.values,color=N,lw=1.8); ax.axhline(0,color=G,lw=1); grille(ax)
for d in [s.idxmin(),s.idxmax(),s.index[-1]]:
    ax.plot(d,s[d],'o',color=N,ms=4); ax.annotate(fr(s[d]),(d,s[d]),xytext=(4,6),textcoords='offset points',fontsize=8)
ax.set_ylabel('Corrélation moyenne')
cadre(fig,'La corrélation reste positive presque tout le temps',"Moyenne de la corrélation de rang à douze mois sur les 36 derniers mois de départ ; la date est celle du dernier départ","la moyenne glissante va de "+fr(s.min())+" à "+fr(s.max())+" et finit à "+fr(s.iloc[-1])+" ; sur 2015-2020 la moyenne est de "+fr(_ic.loc[:"2019-12"].mean())+", sur 2021-2026 de "+fr(_ic.loc["2020-12":"2025-11"].mean())+".")
virg(fig); fig.savefig('figA/a_glissante.pdf'); plt.close(fig)

# 3. seuils de sortie
ra=['10\n(stricte)','12','15\n(principal)','20']; _S=pd.read_csv(D+'verification/seuils_sortie.csv').set_index('rang'); rv=[100*_S.rendement[k] for k in (10,12,15,20)]   # verification/seuils_de_sortie.py
_U=100*pd.read_csv(D+'contre_calcul/risque.csv',index_col=0).net['univers']
fig,ax=plt.subplots(figsize=(7.2,3.2)); fig.subplots_adjust(top=0.76,bottom=0.30,left=0.08,right=0.97)
bb=ax.bar(ra,rv,color=[G,G,N,G],width=0.55); ax.axhline(_U,color=G,ls='--',lw=1)
ax.text(-0.45,_U+0.4,'Univers '+fr(_U)+' %',ha='left',fontsize=8,color='#333333',bbox=dict(fc='white',ec='none',pad=1))
for b,v in zip(bb,rv): ax.text(b.get_x()+b.get_width()/2,v+0.3,fr(v)+' %',ha='center',fontsize=8)
ax.set_ylim(0,25); grille(ax); ax.set_xlabel('Dernier rang conservé',fontsize=8)
cadre(fig,'Toutes les règles de sortie font mieux que l\'univers','Rendement net annuel du portefeuille de dix titres selon le rang au-delà duquel un titre est vendu, trois tranches, après frais',"vendre au-delà du 15e rang rapporte "+fr(rv[2])+" % par an, au-delà du 12e "+fr(rv[1])+" % ; le rang 15 a été fixé avant le calcul des rendements.")
virg(fig); fig.savefig('figA/a_seuils.pdf'); plt.close(fig)

# 4. retraits
r=pd.read_csv(D+'contre_calcul/retraits.csv',index_col=0).sort_values('ecart'); v=r.ecart.values*100
fig,ax=plt.subplots(figsize=(7.2,4.0)); fig.subplots_adjust(top=0.78,bottom=0.2,left=0.06,right=0.99)
bb=ax.bar(range(len(v)),v,color=N,width=0.7)
for i,(b,val) in enumerate(zip(bb,v)): ax.text(i,val+0.12,fr(val),ha='center',fontsize=5,rotation=90)
ax.set_xticks(range(len(v)),r.index,rotation=90,fontsize=5.5); ax.set_ylim(0,9); grille(ax); ax.set_ylabel('Avance, points par an')
cadre(fig,'L\'avance reste positive quelle que soit la société retirée','Avance annuelle du portefeuille principal sur l\'univers quand on retire une société avant de refaire tout le calcul, après frais',"sans Filtisac (FTSC), l'avance tombe à "+pts(v.min())+" ; sans PALM CI (PALC), elle monte à "+fr(v.max())+" ; sans Sitab, elle est de "+fr(r.loc['STBC','ecart']*100)+".")
virg(fig); fig.savefig('figA/a_retraits.pdf'); plt.close(fig)

# 5. banques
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

# 6. plus fortes hausses
cat=['Détenues toute\nl\'année','Détenues une partie\nde l\'année','Non valorisées\nen début d\'année','Trop peu\néchangées','Classées dans les\n15 premiers','Classées au-delà\ndu 15e rang']; _F=pd.read_csv(D+'verification/plus_fortes_hausses.csv').cas.value_counts()   # verification/plus_fortes_hausses.py
nb=[int(_F.get(c,0)) for c in ["toute l'année",'une partie','non valorisée','non échangée','top 15','au-delà']]
fig,ax=plt.subplots(figsize=(7.2,3.3)); fig.subplots_adjust(top=0.78,bottom=0.25,left=0.07,right=0.97)
bb=ax.bar(cat,nb,color=[N,N,G,G,G,G],width=0.55)
for b,v in zip(bb,nb): ax.text(b.get_x()+b.get_width()/2,v+0.4,str(v),ha='center',fontsize=8.5)
ax.tick_params(axis='x',labelsize=7.5); ax.set_ylim(0,27); grille(ax)
cadre(fig,f'Le portefeuille détient {nb[0]+nb[1]} des {sum(nb)} plus fortes hausses','Les cinq plus fortes hausses de chaque année, 2015-2026, selon leur détention par le portefeuille principal (calendrier mars, juin, septembre, décembre)',f"{nb[5]} des {sum(nb)} plus fortes hausses étaient classées au-delà du 15e rang en début d'année, et {nb[2]} n'étaient pas valorisables, souvent parce que la société sortait d'une perte.")
virg(fig); fig.savefig('figA/a_hausses.pdf'); plt.close(fig)
print('ok')
