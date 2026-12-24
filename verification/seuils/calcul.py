"""Comparer le classement et les seuils depuis la racine du dépôt."""
from pathlib import Path
import sys
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
import numpy as np,pandas as pd,json
W=pd.read_csv(ROOT/'contre_calcul/richesse.csv',index_col=0)
G=pd.read_csv(ROOT/'reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv')
S=G.pivot(index='mois',columns='ticker',values='potentiel').loc[W.index]
P=G.pivot(index='mois',columns='ticker',values='cours').loc[W.index]
for r in pd.read_csv(ROOT/'reproduction/hf_div/frac/ajustements.csv').itertuples():
 if r.ticker in P:P.loc[P.index<r.date_effet[:7],r.ticker]/=r.facteur
R=pd.read_csv(ROOT/'reproduction/moteur/rendements_mensuels.csv',index_col=0).loc[W.index]
R_COTE=R.copy()   # toute la cote (SVOC et TTRC compris), pour chercher les gagnants du mois ; le moteur ne valorise que les colonnes de S
R=R.reindex_like(S).values
# SEMC, dernier cours connu maintenu pendant le trou, reprise en janvier 2026
tsem=S.columns.get_loc('SEMC')
gap=(W.index>='2024-07')&(W.index<='2026-01')
assert np.isnan(R[gap,tsem]).all() and np.isclose(P.loc['2023-12','SEMC'],700)
R[gap,tsem]=0
R[list(W.index).index('2026-01'),tsem]=1590/700-1
R_COTE['SEMC']=R[:,tsem]
E=json.load(open(OUT/'eligible.json')); dates=list(W.index); tick=S.columns; sig=S.values
if '--direct' in sys.argv:
    px=pd.read_parquet(ROOT/'reproduction/hf_prix/data/boc_actions.parquet',columns=['date','symbole','volume'])
    px['m']=pd.to_datetime(px.date).dt.strftime('%Y-%m')
    sessions=px[px.volume>0].groupby(['m','symbole']).size().unstack().reindex_like(S)
    direct=S.where(sessions>=5)
    for m in dates[:-1]:
        names=direct.loc[m].dropna().sort_values(ascending=False).index.tolist()
        if names!=E[m]: print('Liste différente',m)
        E[m]=names
    OUT=OUT/'direct'
    OUT.mkdir(exist_ok=True)
L=[tick.get_indexer(E[m]) for m in dates[:-1]]
assert all(min(a)>=0 for a in L)
idx=pd.read_csv(ROOT/'reproduction/beta/brvm_composite_mensuel.csv',index_col=0).brvm_composite.loc[dates].pct_change()
mensuel=[]; summary=[];history=[];positions=[]
def simulate(rule,k,style='égal',cost=.0126,main=False):
 w=np.zeros((k,len(tick)));c=np.ones(k)/k;live={};rows=[]
 def record(t,i,end):
  j=live.pop(t);u=sig[i,t];p=P.iat[i,t];p0=P.iat[j,t];v0=p0*(1+sig[j,t]);v=p*(1+u)
  cause='En cours' if not end else 'Classement ou admissibilité' if rule=='Rang' else 'Cours en baisse ou stable' if p<=p0 else 'Cours en hausse et cible en baisse' if v<v0 else 'Cours en hausse et cible stable ou en hausse'
  if main and end and rule!='Rang':assert u<=0 and not (sig[j:i,t]<=0).any()
  if main:positions.append([rule,tick[t],dates[j],dates[i],i-j,cause,p0,v0,p,v,np.isnan(sig[j:i+1,t]).sum(),np.prod(1+R[j+1:i+1,t])-1])
 for i,m in enumerate(dates[:-1]):
  tr=np.zeros(k)
  for j in range(k):
   if i and int(m[-2:])%k!=j:continue
   a=L[i];old=w[j]>0;target=np.zeros(len(tick))
   if rule=='Rang':
    keep=[t for t in a[:15] if old[t]]
    target[(keep+[t for t in a if t not in keep])[:10]]=.1
   else:
    buy=np.zeros(len(tick),bool);buy[a]=sig[i,a]>rule
    hold=old&~(sig[i]<=0); sel=hold|buy
    if style in ['strict','plafond','sans_SCRC','sans_SEMC']:
     if style.startswith('sans_'):buy[tick.get_loc(style[5:])]=False
     fixed=hold&~buy;target[fixed]=w[j,fixed]
     if buy.any():target[buy]=(1-target.sum())/buy.sum()
     if style=='plafond':target[buy]=np.minimum(target[buy],.1)
    elif style=="lots":
     target[hold]=w[j,hold]; entrants=buy&~old; libre=1-target.sum()
     # portefeuille déjà investi : le reste vaut environ 1e-16, pas 0 ; sans ce seuil, une ligne de poids nul est crue détenue et n'est plus jamais achetée
     if entrants.any() and libre>1e-9:target[entrants]=min(.10,libre/entrants.sum())
    elif sel.any():target[sel]=1/sel.sum()
   tr[j]=abs(target-w[j]).sum();w[j]=target
  turnover=c@tr/c.sum()/2
  c*=1-cost*tr
  weight=c@w/c.sum();now=set(np.where(weight>0)[0])
  if main and rule=='Rang':
   # Dix places par mois, partagées au prorata en cas d'égalité au dixième rang.
   obs=R_COTE.loc[dates[i+1]].dropna()
   limite=obs.nlargest(10).min()
   partage=(10-(obs>limite).sum())/(obs==limite).sum()
   for titre,v in obs[obs>=limite].items():
    t=tick.get_loc(titre) if titre in tick else -1
    etat='Détenu' if t in now else 'Non valorisé' if t<0 or np.isnan(sig[i,t]) else 'Valorisé non détenu'
    mensuel.append([m,dates[i+1],titre,v,1 if v>limite else partage,etat])
  for t in sorted(set(live)-now):record(t,i,True)
  for t in sorted(now-set(live)):live[t]=i
  assert np.isfinite(R[i+1,weight>0]).all()
  ret=np.nan_to_num(R[i+1]);growth=1+w@ret;c*=growth;w*=((1+ret)/growth[:,None])
  rows.append([dates[i+1],c.sum(),weight.sum(),len(now),weight.max(),turnover,weight[np.isnan(sig[i])].sum()])
 for t in sorted(live):record(t,len(dates)-1,False)
 h=pd.DataFrame(rows,columns='mois richesse exposition titres poids_max rotation poids_sans_valeur'.split()).set_index('mois')
 h['rendement']=h.richesse/np.r_[1,h.richesse.values[:-1]]-1
 if main and rule=='Rang':assert max(abs(h.richesse-W.principal.iloc[1:]))<1e-10
 if main:history.append(h.assign(regle=rule))
 for period,b in [('Total',h),('2015',h.loc[:'2015-12']),('2016–2019',h.loc['2016-01':'2019-12']),('2020–2026',h.loc['2020-01':])]:
  r=b.rendement;x=np.r_[1,(1+r).cumprod()]
  summary.append([rule,k,style,cost,period,x[-1]-1,x[-1]**(12/len(b))-1,r.std()*np.sqrt(12),min(x/np.maximum.accumulate(x)-1),b.exposition.mean(),b.titres.mean(),b.rotation.mean()*12,(b.titres==0).sum(),(b.titres==1).sum(),b.poids_max.max(),b.poids_sans_valeur.mean(),r[idx.loc[b.index]<0].mean(),r[idx.loc[b.index]>0].mean()])
for a in ['Rang',0,.1,.2]:
 k=3 if a=='Rang' else 1
 st='égal' if a=='Rang' else 'strict'
 simulate(a,k,st,main=True);simulate(a,4-k,st);simulate(a,k,st,cost=0)
 if a!='Rang':
  for st in ['égal','plafond','sans_SCRC','sans_SEMC','lots']:simulate(a,1,st)
z=pd.DataFrame(summary,columns='regle tranches style frais periode cumule annualise volatilite repli exposition nombre rotation mois_cash mois_un max_poids sans_valeur moyenne_baisse moyenne_hausse'.split())
p=pd.DataFrame(positions,columns='regle titre achat fin duree motif cours_achat valeur_achat cours_fin valeur_fin mois_sans_valeur rendement_brut_titre'.split())
p['comparaison_achat']=np.select([p.motif.isin(['En cours','Classement ou admissibilité']),p.cours_fin>=p.valeur_achat,p.cours_fin>p.cours_achat],['Hors calcul','Cible initiale atteinte à la vente','Cours en hausse sous la cible initiale'],'Cours stable ou en baisse')
assert len(p.query("regle == 'Rang'"))==60 or '--direct' in sys.argv
if '--direct' not in sys.argv:
    classement=p[p.regle=='Rang']
    assert (classement.cours_achat>classement.valeur_achat).sum()==20
    seuil=p[p.regle==.2]
    assert len(seuil)==81 and (seuil.motif=='En cours').sum()==6
    assert (seuil.comparaison_achat=='Cible initiale atteinte à la vente').sum()==30
    assert (seuil.comparaison_achat=='Cours en hausse sous la cible initiale').sum()==30
for n,b in [('synthese' ,z),('parcours',p),('mensuel',pd.concat(history).reset_index())]:b.to_csv(OUT/(n+'.csv'),index=False,sep=';',decimal=',',encoding='utf-8-sig')
print(z[z.periode=='Total'].round(4).to_string(index=False))
print(pd.crosstab(p.motif,p.regle).to_string())

g=pd.DataFrame(mensuel,columns=['decision','mois','titre','rendement','places','etat'])
assert np.allclose(g.groupby('mois').places.sum(),10)
if '--direct' not in sys.argv: assert np.isclose(g.loc[g.etat=='Détenu','places'].sum(),370.880952,atol=1e-5)
print(g.groupby('etat').places.sum())
g.to_csv(OUT/'gagnants_mensuels.csv',sep=';',decimal=',',index=False,encoding='utf-8-sig')
