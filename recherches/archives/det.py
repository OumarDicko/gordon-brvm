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
T=list(P.loc['2015-12':'2019-12'].index)
def book(step,lim):
 w=np.zeros((step,len(S.columns)));wealth=np.ones(step)/step;f=.0126
 rows=[];active={}
 for i,m in enumerate(T):
  prev=w.copy()
  j=int(m[-2:])%step
  el=S.columns.get_indexer(E[m]);s=S.loc[m].values
  pick=el[(s[el]>.2)|((w[j,el]>0)&(s[el]>0))]
  w[j]=0
  if len(pick):w[j,pick]=min(lim,1/len(pick))
  change=abs(w-prev)*wealth[:,None]*f
  for k in range(len(S.columns)):
   t=S.columns[k]
   if (w[:,k]>0).any() and t not in active and i<len(T)-1:
    active[t]=[i,0.,0.]
   if t not in active:continue
   a=active[t];a[2]+=change[:,k].sum() if i<len(T)-1 or not w[:,k].any() else 0
   if not w[:,k].any() or i==len(T)-1:
    start=T[a[0]];p=P.at[start,t];v=p*(1+S.at[start,t]);path=P.loc[T[a[0]+1]:m,t]
    assert path.notna().all()
    hit=path[path>=v-1e-7]
    end='Ouverte' if w[:,k].any() else ('Sans valeur' if pd.isna(s[k]) else ('Liquidité' if k not in el else 'Vente'))
    rows.append([step,lim,t,start,m,end,len(path),p,v,path.max(),hit.index[0] if len(hit) else '',path.iloc[-1],path.iloc[-1]*(1+s[k]),path.iloc[-1]>=v-1e-7,(1+R.loc[T[a[0]+1]:m,t]).prod()-1,a[1],a[2],a[1]-a[2]])
    del active[t]
  if i==len(T)-1:break
  wealth-=change.sum(axis=1);z=R.loc[T[i+1]].fillna(0).values
  for t,a in active.items():
   k=S.columns.get_loc(t);a[1]+=wealth@w[:,k]*z[k]
  growth=1+w@z;wealth*=growth;w=w*(1+z)/growth[:,None]
 print('verification',step,lim,wealth.sum()-1,sum(r[-1] for r in rows))
 return pd.DataFrame(rows,columns='tranches plafond titre entree fin statut mois cours_entree cible_initiale cours_max date_cible cours_fin valeur_fin au_dessus rendement_titre contribution_brute frais contribution_nette'.split())
allb=[]
for step in [1,3]:
 for lim in [1,.1,.15,.2]:
  b=book(step,lim);allb.append(b)
  if lim!=1:continue
  b['hit']=b.date_cible!='';b['gain']=b.rendement_titre>0;b['contrib']=b.contribution_nette>0
  print(b.groupby('statut')[['hit','au_dessus','gain','contrib']].sum().assign(n=b.groupby('statut').size()),len(b),b.titre.nunique())
  if step==1:print(b.iloc[:,2:18].round(3).to_string(index=False))
pd.concat(allb).to_csv('Gordon_Detentions_2016_2019.csv',index=False)
