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
    fig.text(0.01,0.015,'\n'.join(textwrap.wrap('Lecture : '+lecture,112)),fontsize=8,color='#333333',va='bottom')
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
cadre(fig,'Les quatre règles testées font mieux que l\'univers','Rendement net annuel du portefeuille de dix titres selon le rang au-delà duquel un titre est vendu, trois tranches, après frais',"vendre au-delà du 15e rang rapporte "+fr(rv[2])+" % par an, au-delà du 12e "+fr(rv[1])+" % ; le rang 15 a été fixé avant le calcul des rendements.")
virg(fig); fig.savefig('figA/a_seuils.pdf'); plt.close(fig)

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

# 7. sociétés retirées (annexe B.7) : verification/societes_retirees.py
_g=pd.read_csv(D+'verification/societes_retirees_glouton.csv'); _h=pd.read_csv(D+'verification/societes_retirees_hasard.csv')
_t0=pd.read_csv(D+'verification/annees_retirees.csv').query("mois_gardes=='tous'").t.iloc[0]
k=[0]+list(_g.etape); tg=[_t0]+list(_g.t); kh=[0]+list(_h.retirees); th=[_t0]+list(_h.t_median); tb=[_t0]+list(_h.t_decile_bas)
fig,ax=plt.subplots(figsize=(7.2,3.8)); fig.subplots_adjust(top=0.79,bottom=0.24,left=0.08,right=0.99)
ax.plot(kh,th,color=G,lw=1.6,marker='o',ms=3.5,label='Sociétés tirées au hasard, valeur médiane')
ax.plot(kh,tb,color=G,lw=1,ls=':',marker='o',ms=2.5,label='Sociétés tirées au hasard, un tirage sur dix fait moins bien')
ax.plot(k,tg,color=N,lw=1.6,marker='o',ms=3.5,label='Chaque fois la société dont le retrait fait le plus baisser le t')
ax.axhline(2,color=N,lw=0.8,ls='--'); ax.text(9.3,1.9,'seuil de 2',ha='right',va='top',fontsize=7)
for x_,y_ in zip(k[1:],tg[1:]): ax.text(x_,y_-0.22,fr(y_),ha='center',fontsize=6)
for x_,y_ in zip(kh,th): ax.text(x_,y_+0.1,fr(y_),ha='center',fontsize=6,color='#555555')
ax.set_xticks(range(10)); ax.set_xlabel('Nombre de sociétés retirées'); ax.set_ylabel('t de la corrélation'); ax.set_ylim(-0.6,2.9); grille(ax); ax.legend(frameon=False,fontsize=7,loc='lower left')
cadre(fig,'Les retraits ciblés réduisent davantage le t que les retraits aléatoires','Statistique t de la corrélation de rang à douze mois après retrait de 1 à 9 sociétés ; 1 000 tirages au hasard pour chaque nombre',
      f"avec trois sociétés retirées au hasard, le t médian vaut {fr(_h.t_median[2])} ; en retirant chaque fois la société qui aide le plus, il tombe à {fr(_g.t[2])}, et la corrélation devient légèrement négative à la {int(_g.etape.iloc[-1])}e.")
virg(fig); fig.savefig('figA/a_societes_retirees.pdf'); plt.close(fig)

# 8. sans les meilleurs titres de chaque année (annexe C.8) : verification/sans_les_meilleurs.py
_s=pd.read_csv(D+'verification/sans_les_meilleurs.csv'); base=_s.rendement[0]
dor=[base]+list(_s[_s.facon=='argent dormant'].rendement); abs_=[base]+list(_s[_s.facon=='titre absent'].rendement)
fig,ax=plt.subplots(figsize=(7.2,3.8)); fig.subplots_adjust(top=0.79,bottom=0.24,left=0.07,right=0.99)
x=np.arange(4); w=0.38
b1=ax.bar(x-w/2,abs_,w,color=N,label='Le titre est remplacé par le suivant du classement'); b2=ax.bar(x+w/2,dor,w,color=G,label='Le titre reste en portefeuille mais rapporte 0 %')
for b,v_ in zip(b1,abs_): ax.text(b.get_x()+b.get_width()/2,v_+0.3,fr(v_),ha='center',fontsize=7)
for b,v_ in zip(b2,dor): ax.text(b.get_x()+b.get_width()/2,v_+0.3,fr(v_),ha='center',fontsize=7,color='#555555')
ax.set_xticks(x,['Aucun','Le meilleur','Les deux meilleurs','Les trois meilleurs']); ax.set_xlabel("Titres retirés chaque année civile"); ax.set_ylabel('% par an, après frais'); ax.set_ylim(0,23); grille(ax); ax.legend(frameon=False,fontsize=7,loc='upper right')
cadre(fig,'Sans ses trois meilleurs titres par an, il rapporte encore '+fr(dor[3])+' à '+fr(abs_[3])+' %','Rendement net annuel du portefeuille principal quand on retire chaque année les titres détenus qui ont le plus monté sur l\'année civile',
      f"sans son meilleur titre de chaque année, le portefeuille rapporte {fr(abs_[1])} % par an si ce titre est remplacé par le suivant du classement.")
virg(fig); fig.savefig('figA/a_sans_meilleurs.pdf'); plt.close(fig)

# 9. bas du classement sans les résultats qui sautent (annexe B.6) : verification/bas_du_classement.py
_b=pd.read_csv(D+'verification/bas_du_classement_groupes.csv',index_col=0)
fig,ax=plt.subplots(figsize=(7.2,3.8)); fig.subplots_adjust(top=0.79,bottom=0.24,left=0.07,right=0.99)
x=np.arange(5); w=0.38
b1=ax.bar(x-w/2,_b.tous,w,color=G,label='Tous les titres'); b2=ax.bar(x+w/2,_b.sans_saut,w,color=N,label='Sans saut détecté')
for b,v_ in zip(b1,_b.tous): ax.text(b.get_x()+b.get_width()/2,v_-3.5,fr(v_),ha='center',fontsize=7,color='white')
for b,v_ in zip(b2,_b.sans_saut): ax.text(b.get_x()+b.get_width()/2,v_-3.5,fr(v_),ha='center',fontsize=7,color='white')
ax.axhline(_b.hasard.iloc[0],color=N,lw=0.8,ls='--',label='Hasard ('+fr(_b.hasard.iloc[0])+')')
ax.set_xticks(x,[f'Groupe {g}\n({fr(p,1)} % de sauts)' for g,p in zip(_b.index,_b.part_saut)]); ax.set_ylim(0,72); ax.set_ylabel('Rang futur moyen'); grille(ax); ax.legend(frameon=False,fontsize=7,loc='upper right')
cadre(fig,'Le rang moyen du dernier groupe baisse après exclusion des sauts','Rang centile moyen du rendement à douze mois (100 pour le meilleur), du groupe le plus sous-évalué (1) au plus surévalué (5)',
      f"dans le groupe 5, {fr(_b.part_saut[5])} % des titres présentent un saut du résultat courant ; sans eux, son rang futur passe de {fr(_b.tous[5])} à {fr(_b.sans_saut[5])}.")
virg(fig); fig.savefig('figA/a_bas_sauts.pdf'); plt.close(fig)
