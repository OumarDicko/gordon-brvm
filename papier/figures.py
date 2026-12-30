"""Toutes les figures de l'article. Lancer depuis la racine après verification/portefeuille_marge.py, mois_suivant.py, ventes_sans_gain.py et contre_cote_liquide.py."""
import pickle,textwrap,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Z=pickle.load(open('verification/mois_suivant.pkl','rb')); G=Z['D']['G']; L=7.6
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9.6,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'text.color':'.07'})
fr=lambda x,n=2:f"{x:,.{n}f}".replace(',',' ').replace('.',',').replace('-','−')
def cadre(t,s,l,h=3.5,g=.09,d=.985):
    l=textwrap.wrap('Lecture : '+l,118); b=.12+.155*len(l); f=plt.figure(figsize=(L,h)); f.text(.004,1-.13/h,t,weight='bold',size=11.6,va='center'); f.text(.004,1-.35/h,s,color='.38',size=8.9,va='center'); f.text(.004,.03/h,'\n'.join(l),size=8.7,va='bottom',linespacing=1.25)
    return f,f.add_axes([g,(b+.45)/h,d-g,1-(b+1.0)/h])
def fin(f,n): f.savefig(f'papier/fig/{n}.pdf',metadata={'CreationDate':None}); plt.close(f)
def hb(a,y,q,x0,t,c='white',**k): a.text(x0+q/2,y,t,ha='center',va='center',color=c,weight='bold',**k)
# --- section 4
g=[100*G.mal.mean(),100*(1-G.mal-G.bon).mean(),100*G.bon.mean()]; c=[100*G.hmal.mean(),100*(1-G.hmal-G.hbon).mean(),100*G.hbon.mean()]; assert (1-G.mal-G.bon>-1e-9).all()
f,a=cadre('Autant de bons titres que la cote, mais beaucoup moins de mauvais','Où finissent les titres le mois suivant, toute la cote étant rangée du moins bon au meilleur rendement',f'{fr(g[0])} % des dix premiers titres de Gordon font partie du tiers le moins rentable de la cote, contre {fr(c[0])} % pour l’ensemble des titres.',2.75,.175)
for y,v in ((0,g),(1,c)):
    x=0
    for q,col,tc in zip(v,('.12','.6','.88'),('white','white','.1')): a.barh(y,q,left=x,color=col,height=.6,edgecolor='white',lw=1.5); hb(a,y,q,x,fr(q)+' %',tc,size=10); x+=q
x=0
for q,n in zip(g,('Tiers le moins rentable','Tiers du milieu','Tiers le plus rentable')): a.text(x+q/2,-.45,n,ha='center',size=8.8,color='.25'); x+=q
a.set(yticks=[0,1],yticklabels=['Dix premiers titres\nde Gordon','Ensemble\nde la cote'],xlabel='% des titres',xlim=(0,100),ylim=(1.4,-.62)); a.tick_params(axis='y',length=0); a.spines['left'].set_visible(False); fin(f,'tiers_mois_suivant')
an=100*Z['an']; assert (an.mal<an.hmal).all() and len(an)==12
f,a=cadre('12 années sur 12, Gordon choisit moins de mauvais titres que la cote','Part des dix premiers titres de Gordon qui font partie du tiers le moins rentable de la cote le mois suivant',f'en 2016, {fr(an.mal["2016"])} % des titres choisis font partie du tiers le moins rentable, contre {fr(an.hmal["2016"])} % pour l’ensemble de la cote.',3.3)
a.bar(range(12),an.mal,color='.15',width=.66,label='Dix premiers titres de Gordon'); a.plot(range(12),an.hmal,'s--',color='.5',mfc='white',mec='.1',ms=4.5,lw=1.1,label='Ensemble de la cote')
for i,v in enumerate(an.mal): a.text(i,v-1.2,fr(v),ha='center',va='top',color='white',size=7.6,weight='bold')
a.set(xticks=range(12),xticklabels=an.index,xlabel='Année du classement',ylabel='% des titres choisis',ylim=(0,44)); a.legend(frameon=False,ncol=2,loc='upper right',fontsize=8.8); fin(f,'annees_mois_suivant')
q=pd.read_csv('verification/cinquiemes_mois_suivant.csv'); v=100*q.groupby('g').mal.mean(); h0=100*q.cote.mean(); assert v.idxmin()==1 and v.idxmax()==5  # dates vérifiées : 3e et 4e cinquièmes à 0,3 point l’un de l’autre, dans l’ordre inverse
f,a=cadre('Les titres les plus décotés finissent moins souvent parmi les mauvais','Part des titres qui font partie du tiers le moins rentable de la cote le mois suivant, selon le rang de Gordon',f'dans le cinquième des titres que Gordon juge les plus chers, {fr(v[5])} % font partie du tiers le moins rentable, contre {fr(v[1])} % dans le cinquième le plus décoté.',3.05)
a.bar(range(5),v,color=['.1','.32','.5','.64','.78'],width=.62); a.axhline(h0,color='.3',ls='--',lw=1); a.text(-.5,h0+.8,'Ensemble de la cote '+fr(h0)+' %',ha='left',size=8.6)
for i,y in enumerate(v): a.text(i,y-(1.2 if i<4 else -.6),fr(y)+' %',ha='center',va='top' if i<4 else 'bottom',color='white' if i<4 else '.05',weight='bold',size=9.4)
a.set(xticks=range(5),xticklabels=['Les plus décotés','2e cinquième','3e cinquième','4e cinquième','Les plus chers'],ylabel='% des titres',ylim=(0,42),xlim=(-.55,4.65)); a.tick_params(axis='x',length=0); fin(f,'cinquiemes')
H=Z['H']; x=list(H); assert x==[1,3,6,9,12] and all(t[1]>2 for t in H.values())
f,a=cadre('Le classement informe jusqu’aux comptes suivants','Corrélation entre le classement de Gordon et le classement des rendements, selon la durée',f'la corrélation passe de {fr(H[1][0])} après un mois à {fr(H[12][0])} après douze mois.',3.05)
v=[H[h][0] for h in x]; a.plot(x,v,'o-',color='.1',lw=1.7,ms=5)
for h,y in zip(x,v): a.text(h,y+.008,fr(y),ha='center',weight='bold',size=9.2)
for y,n in ((.05,'Bon'),(.10,'Très bon'),(.15,'Parmi les meilleurs')): a.axhline(y,color='.75',lw=.8,ls='--',zorder=0); a.text(14.9,y+.002,n,ha='right',size=8.2,color='.4')
a.set(xticks=x,xlabel='Mois après le classement',ylabel='Corrélation de Spearman',ylim=(0,.178),xlim=(0,15),yticks=[0,.05,.1,.15],yticklabels=['0','0,05','0,10','0,15']); fin(f,'correlation_duree')
# --- section 5
h=pd.read_csv('verification/marge_mensuel.csv',index_col=0); hc=pd.read_csv('verification/contre_cote_mensuel.csv',index_col=0); assert (abs(h.marge-hc.marge)<1e-9).all(); h['cote']=hc.cote; A=pd.read_csv('verification/achats_marge.csv'); D=['2015-01',*h.index]; n=len(D); jan=[D.index(f'{y}-01') for y in range(2015,2027,2)]; ans=list(range(2015,2027,2))
s={k:100*np.r_[1,h[k]] for k in ('marge','cote','dix_premiers')}
f,a=cadre(f'100 F placés en janvier 2015 deviennent {fr(s["marge"][-1])} F','Valeur des portefeuilles, dividendes réinvestis et commissions déduites',f'en novembre 2026, le portefeuille avec marge vaut {fr(s["marge"][-1])} F, contre {fr(s["cote"][-1])} F pour la cote liquide.',3.5,.095,.765)
for k,col,ls,t,p in (('cote','.64','-','Cote liquide',800),('dix_premiers','.42',(0,(4,2)),'Dix premiers',1000),('marge','.05','-','Avec marge',610)):
    a.plot(s[k],color=col,ls=ls,lw=1.9 if k=='marge' else 1.2); a.text(n+1.5,p,f'{t}\n{fr(s[k][-1])} F',va='center',size=8.8,weight='bold' if k=='marge' else 'normal')
a.set(xticks=jan,xticklabels=ans,xlim=(0,n-1),ylim=(0,1200),ylabel='Valeur, en F CFA',xlabel='Année'); a.grid(axis='y',color='.88',lw=.7); a.set_axisbelow(True); fin(f,'valeur_100f')
y=100*h.investi; m18=y['2018-01':'2018-12'].mean()
f,a=cadre('Le portefeuille attend septembre 2017 pour acheter','Part du portefeuille placée en actions, le reste étant gardé en espèces',f'en 2018, {fr(m18)} % du portefeuille est placé en actions en moyenne, faute de titres assez décotés.',2.75)
a.fill_between(range(1,n),y,color='.35',step='mid',lw=0,zorder=2); a.set(xticks=jan,xticklabels=ans,xlim=(0,n-1),ylim=(0,103),yticks=[0,50,100],ylabel='% en actions',xlabel='Année'); a.grid(axis='y',color='.88',lw=.7); fin(f,'part_investie')
v=A[~A.en_cours]; cat=[('Vendu à la valeur estimée à l’achat ou au-dessus',(v.cours_fin>=v.valeur_achat).sum()),('Vendu en hausse, sous cette valeur',((v.cours_fin<v.valeur_achat)&(v.cours_fin>v.cours_achat)).sum()),('Vendu à un cours stable ou en baisse',(v.cours_fin<=v.cours_achat).sum()),('Encore détenu',len(A)-len(v))]
f,a=cadre(f'{cat[0][1]+cat[1][1]} ventes sur {len(v)} se font au-dessus du cours d’achat',f'Devenir des {len(A)} achats du portefeuille avec marge',f'dans {cat[1][1]} cas, le titre est vendu plus cher qu’à l’achat, mais sous la valeur estimée au départ, car Gordon a baissé son estimation entre-temps.',2.75,.455)
a.barh([k for k,_ in cat],[k for _,k in cat],color=['.1','.4','.62','.82'],height=.62); a.invert_yaxis(); a.set_xlabel('Nombre d’achats'); a.set_xlim(0,46)
for i,(_,k) in enumerate(cat): a.text(k+.4,i,str(k),va='center',weight='bold')
a.spines['left'].set_visible(False); a.tick_params(axis='y',length=0); fin(f,'devenir_achats')
e=pd.read_csv('verification/contre_cote_annees.csv',index_col=0)
f,a=cadre(f'Le portefeuille avec marge devance la cote liquide {(e.ecart>0).sum()} années sur 12','Rendement du portefeuille moins celui de la cote liquide',f'en 2017, le portefeuille gagne {fr(e.marge[2017])} % et la cote liquide perd {fr(-e.cote[2017])} %, soit {fr(e.ecart[2017])} points d’avance (* année incomplète).',3.2,.095)
a.bar(range(12),e.ecart,color=['.12' if k>0 else '.7' for k in e.ecart],width=.66); a.axhline(0,color='.2',lw=.8); a.set(xticks=range(12),xticklabels=[f'{k}*' if k in(2015,2026) else k for k in e.index],ylabel='Écart, en points',xlabel='Année',ylim=(-54,34))
for i,k in enumerate(e.ecart): a.text(i,k+(1.3 if k>0 else -1.3),('+' if k>0 else '')+fr(k),ha='center',va='bottom' if k>0 else 'top',size=8.1)
fin(f,'ecart_annuel')
# --- section 6
S=Z['S'].sort_values('mal'); N={'E':'Bénéfice / cours','ER':'Bénéfice / cours + risque','G':'Gordon complet','Ed':'Bénéfice / cours + distribution','R':'Risque seul','dR':'Distribution + risque','d':'Distribution seule'}; h0=100*G.hmal.mean()
f,a=cadre('Gordon complet évite mieux les mauvais titres que le bénéfice seul','Part des dix premiers titres qui font partie du tiers le moins rentable le mois suivant, selon ce qui sert à classer',f'avec le bénéfice sur cours seul, {fr(S.mal["E"])} % des titres choisis font partie du tiers le moins rentable, contre {fr(S.mal["G"])} % avec Gordon complet.',3.35,.29)
a.barh([N[k] for k in S.index],S.mal,color=['.08' if k=='G' else '.55' for k in S.index],height=.64); a.invert_yaxis(); a.axvline(h0,color='.3',ls='--',lw=1); a.text(h0+.3,6.72,'Cote '+fr(h0)+' %',size=8.3,va='center')
for i,k in enumerate(S.index): a.text(S.mal[k]-.4,i,fr(S.mal[k])+' %',va='center',ha='right',color='white',weight='bold',size=8.6)
a.set(xlabel='% des titres choisis',xlim=(0,38),ylim=(7.05,-.55)); a.tick_params(axis='y',length=0); a.get_yticklabels()[list(S.index).index('G')].set_weight('bold'); fin(f,'parties')
P=Z['PF'].loc[['énergie, télécoms, eau','agro-industrie','industrie, distribution, services','banques et finance']]
f,a=cadre('La distribution et le risque ouvrent à l’énergie, aux télécoms et à l’eau','Part moyenne de chaque famille parmi les dix premiers titres du classement',f'l’énergie, les télécoms et l’eau pèsent {fr(P.E.iloc[0])} % quand on classe par le bénéfice sur cours seul, et {fr(P.G.iloc[0])} % avec Gordon complet.',3.35)
for j,(k,t,col) in enumerate((('E','Bénéfice / cours seul','.6'),('G','Gordon complet','.1'),('univers','Univers éligible','.86'))):
    x=np.arange(4)+(j-1)*.28; a.bar(x,P[k],.26,color=col,label=t)
    for q,w in zip(x,P[k]): a.text(q,w+.9,fr(w),ha='center',size=7.9,weight='bold' if k=='G' else 'normal')
a.set(xticks=range(4),xticklabels=['Énergie, télécoms,\neau','Agro-industrie','Industrie, distribution,\nservices','Banques et finance'],ylabel='% du portefeuille',ylim=(0,68)); a.tick_params(axis='x',length=0); a.legend(frameon=False,loc='upper left',fontsize=8.8); fin(f,'poids_familles')
# --- section 7
FA=Z['FA']; o=['banques et finance','industrie, distribution, services','énergie, télécoms, eau','agro-industrie']; v=[FA[(k,'G')][0] for k in o]; t=[FA[(k,'G')][1] for k in o]
f,a=cadre('Un lien significatif dans les banques et l’industrie, pas dans les autres familles','Corrélation entre le classement de Gordon et le rendement du mois suivant, à l’intérieur de chaque famille',f'dans les banques et la finance, la corrélation atteint {fr(v[0])} et elle est significative (t = {fr(t[0])}).',2.6,.29)
a.barh([k[0].upper()+k[1:] for k in o],v,color=['.1' if abs(q)>=2 else '.72' for q in t],height=.6); a.invert_yaxis(); a.axvline(0,color='.2',lw=.8)
for i,(q,w) in enumerate(zip(v,t)): a.text(max(q,0)+.002,i,f'{fr(q)}   (t = {fr(w)})',va='center',size=8.8,weight='bold' if abs(w)>=2 else 'normal')
a.set(xlabel='Corrélation de Spearman (en noir, significative)',xlim=(-.025,.152),xticks=[0,.05,.1],xticklabels=['0','0,05','0,10']); a.tick_params(axis='y',length=0); fin(f,'correlation_familles')
B=Z['A'].loc[['banques et finance','énergie, télécoms, eau','industrie, distribution, services','agro-industrie']]; assert (B.gain/B.achats>=.70).all()
f,a=cadre('Dans chaque famille, au moins sept achats sur dix sont en gain',f'Les {B.achats.sum()} achats du portefeuille avec marge, dividendes compris, avant commissions',f'dans l’énergie, les télécoms et l’eau, {B.gain.iloc[1]} achats sur {B.achats.iloc[1]} sont en gain, avec un gain médian de {fr(100*B["median"].iloc[1])} % par achat.',2.6,.29)
l=[k[0].upper()+k[1:] for k in B.index]; a.barh(l,B.gain,color='.15',height=.6,label='En gain'); a.barh(l,B.achats-B.gain,left=B.gain,color='.75',height=.6,label='En perte'); a.invert_yaxis()
for i,(g,k) in enumerate(zip(B.gain,B.achats)): a.text(g/2,i,str(g),color='white',weight='bold',ha='center',va='center'); a.text(g+(k-g)/2,i,str(k-g),ha='center',va='center')
a.set(xlabel='Nombre d’achats',xlim=(0,45)); a.tick_params(axis='y',length=0); a.legend(frameon=False,loc='lower right',fontsize=8.8); fin(f,'achats_familles')
