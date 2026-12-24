exec(open('cent.py').read().split('a=run')[0])
for s in [T,S]:
 v=P*(s+1); active={};l=[]
 for m in P.loc['2015-12':].index:
  sold=set()
  for t,o in list(active.items()):
   p=P.at[m,t];y=v.at[m,t];x=v.at[o,t];p0=P.at[o,t]
   assert np.isfinite(p)
   if p>=y:mode='Vente'
   elif m==P.index[-1]:mode='Ouverte'
   else:continue
   q=s.loc[o:m,t]
   assert not (q.iloc[:-1]<=0).any()
   cause='ouverte' if mode=='Ouverte' else 'hausse seule' if y>=x else 'baisse seule' if p<=p0 else 'mixte'
   old=P.loc[o:m,t]>=x
   l.append([t,o,m,mode,p0,x,p,y,cause,len(q)-1,q.isna().sum(),old.idxmax() if old.any() else '-',(p-p0)/(x-p0)])
   sold.add(t);del active[t]
  if m>='2019-12':continue
  for t in E[m]:
   if t not in sold and t not in active and s.at[m,t]>.2:active[t]=m
 d=pd.DataFrame(l,columns='titre achat fin statut p0 v0 p1 v1 cause mois lacunes ancien part'.split())
 if s is T:print(d.round(2).to_string(index=False))
 print(len(d),d.titre.nunique(),pd.crosstab(d.fin<'2020',d.cause),d.groupby('statut').mois.median())
 print('initiale',sum(d.ancien!='-'),sum((d.ancien!='-')&(d.ancien<d.fin)), 'sans', sum(d.lacunes>0))
