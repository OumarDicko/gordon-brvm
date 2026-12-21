"""Figures du texte de la v15, refaites depuis les fichiers de calcul du dépôt brvm-ddm (base b308)."""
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
# f2 : tirages
T=pd.read_csv(D+'contre_calcul/tirages.csv',index_col=0); h=T.iloc[:1000].astype(float); p=T.loc['principal'].astype(float); s=T.loc['strict'].astype(float)
fig,ax=plt.subplots(figsize=(7.2,3.7)); fig.subplots_adjust(top=0.78,bottom=0.2,left=0.08,right=0.97)
ax.hist(100*h.rendement,bins=40,color=G2,edgecolor='white'); grille(ax)
for v,c,t,y in [(p.rendement,N,'Principal',0.95),(s.rendement,G,'Variante stricte',0.62),(h.rendement.median(),G,'Médiane des tirages',0.95)]:
    ax.axvline(100*v,color=c,lw=1.6 if c==N else 1.2,ls='-' if t!='Médiane des tirages' else '--')
    ax.text(100*v,ax.get_ylim()[1]*y,f' {t}\n {fr(100*v)} %',fontsize=7.5,va='top',ha='left' if t=='Principal' else 'right',color=c)
ax.set_xlabel('Rendement annuel avant frais (%)'); ax.set_ylabel('Nombre de tirages')
pb=(h.rendement<p.rendement).mean(); sb=(h.rendement<s.rendement).mean()
cadre(fig,f'Les deux portefeuilles font mieux que {round(1000*min(pb,sb))} tirages au hasard sur 1 000','Rendement annuel de 1 000 portefeuilles de dix titres tirés au hasard, avant frais, rééquilibrage en mars, juin, septembre et décembre',
 f"le portefeuille principal rapporte {fr(100*p.rendement)} % par an et dépasse {fr(100*pb)} % des tirages ; la médiane des tirages est de {fr(100*h.rendement.median())} %.")
virg(fig); fig.savefig('fig/f2.pdf'); plt.close(fig)
# f3 : effet des frais (risque.csv : rendements avant et après frais)
lab=[('Principal avant frais',RS.at['principal','brut'],N),('Principal après frais',RS.at['principal','net'],N),('Univers avant frais',RS.at['univers','brut'],G),('Univers après frais',RS.at['univers','net'],G)]
fig,ax=plt.subplots(figsize=(7.2,3.2)); fig.subplots_adjust(top=0.78,bottom=0.2,left=0.27,right=0.93)
y=np.arange(4)[::-1]; ax.barh(y,[100*v for _,v,_ in lab],color=[c for *_,c in lab],height=0.55)
for yy,(_,v,_c) in zip(y,lab): ax.text(100*v+0.3,yy,fr(100*v)+' %',va='center',fontsize=8)
ax.set_yticks(y,[l for l,*_ in lab]); ax.set_xlim(0,28); ax.grid(axis='x',color=GL,lw=0.8); ax.set_axisbelow(True); ax.set_xlabel('Rendement annuel (%)')
ga=100*(RS.at['principal','brut']-RS.at['univers','brut']); na=100*(RS.at['principal','net']-RS.at['univers','net'])
cadre(fig,f"Les frais réduisent l'avance de {fr(ga)} à {fr(na)} points",'Rendements annuels avant et après frais, trois tranches, janvier 2015 – novembre 2026',
 f"les frais réduisent le rendement du portefeuille principal de {pts(100*(RS.at['principal','brut']-RS.at['principal','net']))} et celui de l'univers de {pts(100*(RS.at['univers','brut']-RS.at['univers','net']))}.")
virg(fig); fig.savefig('fig/f3.pdf'); plt.close(fig)
# f4 : risque
fig,axs=plt.subplots(1,3,figsize=(7.2,3.3)); fig.subplots_adjust(top=0.74,bottom=0.2,left=0.06,right=0.98,wspace=0.45)
for ax,(col,nom,f) in zip(axs,[('volatilite','Volatilité (%)',100),('perte_max','Perte maximale (%)',100),('sharpe','Ratio de Sharpe',1)]):
    v=[RS.at['principal',col]*f,RS.at['univers',col]*f]; b=ax.bar(['Principal','Univers'],v,color=[N,G],width=0.55); ax.set_title(nom,fontsize=9); grille(ax)
    for bb,x in zip(b,v): ax.text(bb.get_x()+bb.get_width()/2,x*1.02 if x>=0 else x*0.5,fr(x),ha='center',fontsize=8,color='black' if x>=0 else 'white')
cadre(fig,'Aussi volatil que l\'univers, avec une perte maximale plus faible et un meilleur ratio de Sharpe','Trois tranches, après frais, janvier 2015 – novembre 2026',
 f"la volatilité du portefeuille principal atteint {fr(100*RS.at['principal','volatilite'])} % contre {fr(100*RS.at['univers','volatilite'])} %, sa perte maximale {fr(-100*RS.at['principal','perte_max'])} % contre {fr(-100*RS.at['univers','perte_max'])} %.")
fig.subplots_adjust(top=fig.subplotpars.top-0.07)
virg(fig); fig.savefig('fig/f4.pdf'); plt.close(fig)
# f6 : contributions
C=pd.read_csv(D+'calculs_papier/contributions_v8.csv',index_col=0); v=100*C.contribution/C.contribution.sum()
_MOTS=['aucun','un','deux','trois','quatre','cinq','six','sept','huit']
_NOMS={'PALC':'PALM CI','CIEC':'CIE','BOAM':'BOA Mali','BOAC':'BOA Côte d\'Ivoire','SIBC':'SIB','STBC':'Sitab','BOAB':'BOA Bénin','BOABF':'BOA Burkina Faso'}   # nom du premier contributeur (21/12/2026 : il était écrit en dur)
fig,ax=plt.subplots(figsize=(7.2,3.9)); fig.subplots_adjust(top=0.79,bottom=0.22,left=0.07,right=0.99)
b=ax.bar(range(len(v)),v,color=[N if x else G for x in C.banque],width=0.7)
for i,x in enumerate(v): ax.text(i,x+(0.4 if x>=0 else -1.6),fr(x,1) if abs(x)>=0.05 else fr(x,2),ha='center',fontsize=5.5,rotation=90 if abs(x)<10 else 0)
ax.set_xticks(range(len(v)),C.index,rotation=90,fontsize=6.5); grille(ax); ax.set_ylabel('Part du gain (%)'); ax.axhline(0,color=G,lw=0.8)
ax.text(0.99,0.95,'Noir : banques    Gris : autres sociétés',transform=ax.transAxes,ha='right',va='top',fontsize=8)
cadre(fig,f"Cinq titres apportent {fr(100*J['part_5'])} % du gain du portefeuille principal","Contribution de chaque titre au gain du portefeuille principal, trois tranches, janvier 2015 – novembre 2026",
 f"{_NOMS.get(v.idxmax(), v.idxmax())} apporte {fr(v.max())} % du gain ; {_MOTS[int((v<0).sum())]} titres font perdre de l'argent et retirent ensemble {fr(-100*J['part_perdants'])} % du gain, dont {_NOMS.get(v.idxmin(), v.idxmin())} {fr(-v.min())} %.")
virg(fig); fig.savefig('fig/f6.pdf'); plt.close(fig)
# f7 : décomposition
A=pd.read_csv(D+'contre_calcul/decomposition.csv',index_col=0); A=A.loc[['principal','strict','tiers1','tiers2','tiers3','univers']]
lab=['Principal','Stricte','Tiers 1','Tiers 2','Tiers 3','Univers']; parts=[('dividendes','Dividendes',N),('variation_valeur','Valeur calculée',G),('residu_ratio','Reste du cours',G2),('prix_non_decompose','Non décomposé','#E0E0E0')]
fig,ax=plt.subplots(figsize=(7.2,3.9)); fig.subplots_adjust(top=0.79,bottom=0.17,left=0.08,right=0.8)
x=np.arange(len(A)); pos=np.zeros(len(A)); neg=np.zeros(len(A))
for c,nm,col in parts:
    v=100*A[c].values; bot=np.where(v>=0,pos,neg); ax.bar(x,v,0.6,bottom=bot,color=col,label=nm,edgecolor='white',lw=0.5)
    for i,(vv,bb) in enumerate(zip(v,bot)):
        if abs(vv)>=2.5: ax.text(i,bb+vv/2,fr(vv),ha='center',va='center',fontsize=6.5,color='white' if col in (N,G) else '#222222')
    pos=np.where(v>=0,pos+v,pos); neg=np.where(v<0,neg+v,neg)
for i,t in enumerate(100*A.brut.values): ax.plot(i,t,'D',color='#000000',ms=4); ax.text(i+0.33,t,fr(t),fontsize=7,va='center')
ax.set_xticks(x,lab); ax.axhline(0,color=G,lw=0.8); grille(ax); ax.set_ylabel('Points de rendement par an')
ax.legend(frameon=False,fontsize=7.5,loc='center left',bbox_to_anchor=(1.0,0.5))
cadre(fig,'La valeur calculée bouge peu pour le portefeuille principal, beaucoup pour le tiers surévalué','Contributions au rendement brut annuel, en points, trois tranches ; le losange donne le rendement brut',
 f"pour le portefeuille principal, {fr(100*A.at['principal','dividendes'])} points viennent des dividendes, {fr(100*A.at['principal','variation_valeur'])} de la valeur calculée et {fr(100*A.at['principal','residu_ratio'])} du reste du cours.")
virg(fig); fig.savefig('fig/f7.pdf'); plt.close(fig)
# f8 : distance à la valeur initiale (verification/titres_retrouves.py)
_dv=pd.read_csv(D+'verification/distance_valeur.csv').set_index(['portefeuille','horizon']).part*100   # verification/titres_retrouves.py
dist={'Principal':[_dv['principal',h] for h in (3,6,12)],'Univers':[_dv['univers',h] for h in (3,6,12)]}
fig,ax=plt.subplots(figsize=(7.2,3.4)); fig.subplots_adjust(top=0.77,bottom=0.17,left=0.08,right=0.97)
xx=np.arange(3); w=0.36
for k,(nm,vals) in enumerate(dist.items()):
    b=ax.bar(xx+(k-0.5)*w,vals,w,color=[N,G][k],label=nm)
    for bb,vv in zip(b,vals): ax.text(bb.get_x()+bb.get_width()/2,vv+0.6,fr(vv)+' %',ha='center',fontsize=7.5)
ax.axhline(50,color=G,ls='--',lw=0.8); ax.set_xticks(xx,['3 mois','6 mois','12 mois']); ax.set_ylim(40,62); grille(ax); ax.set_ylabel('Part des cas (%)'); ax.legend(frameon=False,fontsize=8,loc='upper left')
cadre(fig,'Le cours se rapproche plus souvent de sa valeur de départ dans le portefeuille principal','Part des titres dont le cours est plus proche de la valeur calculée au départ, après 3, 6 et 12 mois, valeur initiale gardée fixe',
 f"à douze mois, le cours s'est rapproché de sa valeur de départ dans {fr(dist['Principal'][2])} % des cas du portefeuille principal, contre {fr(dist['Univers'][2])} % dans l'univers.")
virg(fig); fig.savefig('fig/f8.pdf'); plt.close(fig)
# f10 : familles
F=pd.read_csv(D+'calculs_papier/secteurs_ic_v8.csv'); fams=['industrie, distribution, services','banques et finance','agro-industrie','énergie, télécoms, eau']
sig=[('modèle principal','Modèle principal',N),('bénéfice courant / cours','Bénéfice / cours seul',G),('dividende / cours','Sans le risque',G2)]
fig,ax=plt.subplots(figsize=(7.2,3.8)); fig.subplots_adjust(top=0.78,bottom=0.2,left=0.08,right=0.97)
xx=np.arange(len(fams)); w=0.26
for k,(s_,nm,col) in enumerate(sig):
    v=[F[(F.signal==s_)&(F.famille==f)].IC.iloc[0] for f in fams]; b=ax.bar(xx+(k-1)*w,v,w,color=col,label=nm)
    for bb,vv in zip(b,v): ax.text(bb.get_x()+bb.get_width()/2,vv+(0.005 if vv>=0 else -0.018),fr(vv),ha='center',fontsize=6.8)
ax.axhline(0,color=G,lw=0.8); ax.set_xticks(xx,['Industrie, distribution,\nservices','Banques et finance','Agro-industrie','Énergie, télécoms,\neau']); grille(ax); ax.set_ylabel('Corrélation de rang moyenne'); ax.legend(frameon=False,fontsize=8,ncol=3,loc='lower left')
mi=F[(F.signal=='modèle principal')&F.famille.str.startswith('moyenne')].IC.iloc[0]
cadre(fig,"Le modèle classe bien l'industrie, la distribution et les services, peu les autres familles",'Corrélation de rang à douze mois calculée à l\'intérieur de chaque famille de secteurs, chaque mois où la famille compte au moins quatre titres',
 f"dans l'industrie, la distribution et les services, la corrélation du modèle atteint {fr(F[(F.signal=='modèle principal')&(F.famille==fams[0])].IC.iloc[0])} ; en moyenne à l'intérieur des familles, {fr(mi)}.")
virg(fig); fig.savefig('fig/f10.pdf'); plt.close(fig)
print('ok')
# f5 : écart année par année
A=pd.read_csv(D+'calculs_papier/annuel_v8.csv',index_col=0); e=A.ecart
fig,ax=plt.subplots(figsize=(7.2,3.6)); fig.subplots_adjust(top=0.78,bottom=0.17,left=0.08,right=0.97)
b=ax.bar([str(y)+('*' if y in (2015,2026) else '') for y in e.index],e.values,color=[N if v>0 else G for v in e.values],width=0.6)
for bb,v in zip(b,e.values): ax.text(bb.get_x()+bb.get_width()/2,v+(0.5 if v>=0 else -1.6),fr(v),ha='center',fontsize=7.5)
ax.axhline(0,color=G,lw=0.8); grille(ax); ax.set_ylabel('Points de pourcentage'); ax.set_ylim(e.min()-4,e.max()+3)
cadre(fig,f"Le portefeuille principal fait mieux que l'univers {int((e>0).sum())} années sur {len(e)}","Écart de rendement annuel entre le portefeuille principal et l'univers éligible, trois tranches, après frais ; * années incomplètes : février – décembre 2015, janvier – novembre 2026",
 f"en {int(e.idxmax())}, le portefeuille principal devance l'univers de {fr(e.max())} points, sa plus forte avance ; son plus fort retard, en {int(e.idxmin())}, atteint {fr(-e.min())} points ; l'écart médian est de {fr(e.median())} points.")
virg(fig); fig.savefig('fig/f5.pdf'); plt.close(fig)
