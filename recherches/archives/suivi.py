import numpy as np,pandas as pd,json
E=json.load(open('eligible.json'))
G=pd.read_csv('v.csv');S=G.pivot(index='mois',columns='ticker',values='potentiel')
P=G.pivot(index='mois',columns='ticker',values='cours')
F=pd.read_csv('split.csv')
for x in F.itertuples():
 if x.ticker in P:P.loc[P.index<x.date_effet[:7],x.ticker]/=x.facteur
D=pd.read_csv('div.csv');D=D.groupby([D.ex.str[:7],D.ticker]).div_aj.sum().unstack().reindex_like(P).fillna(0)
R=pd.read_csv('r.csv',index_col=0).reindex_like(P)
Q=(P+D)/P.shift()-1-R
print('check',Q.abs().stack().describe(),Q[Q.abs()>1e-6].stack().head(12))
# reconstituer les cours manquants à partir du rendement total et du dividende ajusté
for i in range(1,len(P)):P.iloc[i]=P.iloc[i].fillna(P.iloc[i-1]*(1+R.iloc[i])-D.iloc[i])
rows=[];audit=[]
active={}
for m in P.loc['2015-12':'2019-12'].index:
 sold=set()
 for t in list(active):
  a=active[t]; p=P.loc[m,t];v=(1+S.loc[m,t])*p
  assert np.isfinite(p)
  fixed=p>=a['cible']-1e-8; revised=p>v
  stop=fixed or revised
  cause=('Les deux' if fixed and revised else 'Cible initiale' if fixed else 'Révision seule' if revised else 'Ouverte')
  a['mois']+=1;a['sans_valeur']+=int(pd.isna(v));a['total']*=1+R.at[m,t]
  a.update(fin=m,cours_fin=p,valeur_fin=v,statut=cause,variation=p/a['cours']-1)
  audit.append([t,a['entree'],m,p,a['cible'],v,cause])
  if stop:sold.add(t);rows.append(active.pop(t))
 if m=='2019-12':break
 for t in E[m]:
  if t not in active and t not in sold and S.at[m,t]>.2:
   p=P.at[m,t];active[t]=dict(titre=t,entree=m,cours=p,cible=p*(1+S.at[m,t]),mois=0,sans_valeur=0,total=1.)
rows+=list(active.values())
b=pd.DataFrame(rows).sort_values(['entree','titre']);b.total-=1
print(b.round(3).to_string(index=False));print(b.statut.value_counts(),b.titre.nunique())
print('new dec',[(k,S.at['2019-12',k]) for k in E['2019-12'] if S.at['2019-12',k]>.2 and k not in active])
print('reentry',b[b.duplicated('titre')])
for t,a in active.items():
 for m in P.loc['2020-01':].index:
  p=P.at[m,t];v=(1+S.at[m,t])*p
  if not np.isfinite(p):print('manquant',t,m);break
  if p>=a['cible'] or p>v:
   print('suivi',t,m,'initiale' if p>=a['cible'] else 'revision',round(p,2),round(v,2),round(a['cible'],2));break
 else:print('reste',t)
