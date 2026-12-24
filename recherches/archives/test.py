import numpy as np,pandas as pd,json,itertools as it
from pathlib import Path
root=Path('.')
E=json.load(open('eligible.json'))
G=pd.read_csv('v.csv').set_index(['mois','ticker'])
S=G.potentiel.unstack()
F=pd.read_csv('split.csv');F.date_effet=F.date_effet.str[:7]
R=pd.read_csv('r.csv',index_col=0)[S.columns]
W=pd.read_csv('richesse.csv',index_col=0)
months=list(W.index);fee=.0126
def ret(t,i,h):
 if i+h>=len(months):return np.nan
 a=R.loc[months[i+1:i+h+1],t]
 if a.isna().any():return np.nan
 return (1+a).prod()-1
def target(s):
 w=pd.Series(0.,index=S.columns);w.loc[list(s)]=1/len(s);return w
def move(w,new,i,h,rate=fee):
 v=target(new);turn=abs(v-w).sum()
 for m in months[i+1:i+h+1]:v*=1+R.loc[m].fillna(0)
 return v/v.sum(),(1-rate*turn)*v.sum(),turn
def select(m,old):
 a=E[m];keep=[t for t in a[:15] if t in old];return (keep+[t for t in a if t not in keep])[:10]
def rankeffects(t,m0,m):
 x,y=G.loc[(m0,t)],G.loc[(m,t)]
 factor=F.loc[(F.ticker==t)&(F.date_effet>m0)&(F.date_effet<=m),'facteur'].prod()
 p=[x.cours/factor,y.cours];v=[x.valeur/factor,y.valeur]
 row=dict(cours_entree_aj=p[0],cours_sortie=p[1],valeur_entree_aj=v[0],valeur_sortie=v[1],potentiel_entree=x.potentiel,potentiel_sortie=y.potentiel,rang_entree=E[m0].index(t)+1)
 if t not in E[m]:
  row['motif']='Non valorisé' if pd.isna(y.potentiel) else 'Moins de 5 séances'
  return row
 ranks=[]
 for a,b,c in it.product([0,1],repeat=3):
  u=(m0,m)[c];ranks.append(1+sum(S.at[u,j]>v[b]/p[a]-1+1e-12 for j in E[u] if j!=t))
 assert ranks[0]==row['rang_entree'] and ranks[-1]==E[m].index(t)+1
 effects=np.zeros(3)
 for order in it.permutations(range(3)):
  a=0
  for k in order:
   b=a+2**(2-k);effects[k]+=(ranks[b]-ranks[a])/6;a=b
 assert abs(effects.sum()-(ranks[-1]-ranks[0]))<1e-7
 tags=['Cours','Valeur estimée','Autres titres']
 row.update(rang_sortie=ranks[-1],effet_cours=effects[0],effet_valeur=effects[1],effet_autres=effects[2],motif=tags[effects.argmax()] if np.isclose(effects.max(),effects).sum()==1 else 'Égalité')
 return row
def portfolio(cal,lag=False,rate=fee):
 prev=[];w=pd.Series(0.,index=S.columns);wealth=1.;path=[];blocks={};entry={};cases=[];prior=None
 for i,m in enumerate(months[:-1]):
  if i==0 or int(m[-2:])%3==cal:
   normal=select(m,prev)
   if lag and i:
    keep=[t for t in prev if t in E[m] and (t in E[m][:15] or t not in prior)]
    prior=set(prev)-set(E[m][:15])
    normal=(keep+[t for t in E[m] if t not in keep])[:10]
   elif lag:prior=set()
   new=normal
   out=[t for t in prev if t not in new];inc=[t for t in new if t not in prev]
   blocks[i]=(w.copy(),prev,new,wealth)
   if out and not lag:
    for t in out:
     j=entry[t]
     z=dict(mois=m,tranche=cal,titre=t,entree=months[j],duree=i-j,avant=ret(t,j,i-j),entrants=' '.join(inc),n=len(inc),**rankeffects(t,months[j],m))
     for h in [1,3,6,12]:
      a=ret(t,i,h);b=np.mean([ret(k,i,h) for k in inc])
      z.update({f'vendu_{h}':a,f'achete_{h}':b,f'brut_{h}':b-a,f'net_{h}':(1+b)*(1-rate*2)-(1+a)})
     cases.append(z)
   for k in inc:entry[k]=i
   prev=new;v=target(prev);wealth*=1-rate*abs(v-w).sum();w=v
  rr=R.loc[months[i+1]]
  if rr.loc[prev].isna().any():print("missing",lag,m,rr.loc[prev].dropna().size)
  w*=1+rr.fillna(0);wealth*=w.sum();w/=w.sum();path.append(wealth)
 return np.array(path),blocks,cases
runs=[portfolio(k) for k in range(3)]
base=np.mean([x[0] for x in runs],axis=0)
assert abs(base-W.principal.values[1:]).max()<1e-10
A=pd.DataFrame(sum([x[2] for x in runs],[])).sort_values(['mois','titre'])
def held(c,i):return runs[c][1][max(k for k in runs[c][1] if k<=i)][2]
A['tranches_restantes']=[sum(t in held(c,months.index(m)) for c in range(3)) for t,m in zip(A.titre,A.mois)]
events=[]
for c,(_,blocks,_) in enumerate(runs):
 for i,(w,old,new,wealth) in blocks.items():
  if not old or set(old)==set(new) or i+3>=len(months):continue
  nxt=blocks[i+3][2] if i+3 in blocks else None
  z=dict(mois=months[i],tranche=c,sortants=' '.join(sorted(set(old)-set(new))),entrants=' '.join(sorted(set(new)-set(old))),capital=wealth)
  for name,sel in [('vente',new),('conservation',old)]:
   v,g,turn=move(w,sel,i,3)
   z[name]=g-1;z['rotation_'+name]=turn
   if nxt:z['retour_'+name]=g*(1-fee*abs(target(nxt)-v).sum())-1
  events.append(z)
T=pd.DataFrame(events).sort_values('mois');T['ecart']=T.vente-T.conservation;T['ecart_retour']=T.retour_vente-T.retour_conservation
A.to_csv('sorties.csv',index=False);T.to_csv('decisions.csv',index=False)
print('sorties',len(A),'complètes',sum(A.tranches_restantes==0),'mois',A.mois.nunique(),A.duree.describe())
print(A.groupby('motif').agg(n=('titre','size'),avant=('avant','mean'),apres=('vendu_3','mean'),achat=('achete_3','mean'),net=('net_3','mean'),n3=('net_3','count')))
for h in [1,3,6,12]:
 b=A.dropna(subset=['net_'+str(h)])
 print(h,len(b),b[['vendu_'+str(h),'achete_'+str(h),'brut_'+str(h),'net_'+str(h)]].mean().values,b['net_'+str(h)].median(),(b['net_'+str(h)]>0).sum())
for k in ['ecart','ecart_retour']:
 z=T[k].dropna();print(k,len(z),z.mean(),z.median(),sum(z>0))
q=A.dropna(subset=['rang_sortie']);print('cours >= V',sum(q.potentiel_sortie<=0),len(q),'croise',sum((q.potentiel_entree>0)&(q.potentiel_sortie<=0)),'hausse propre',sum(q.potentiel_sortie>q.potentiel_entree))
for rate in [fee,0.]:
 for lag in [False,True]:
  w=np.mean([portfolio(k,lag,rate)[0] for k in range(3)],axis=0) if rate!=fee or lag else base
  print('lag',lag,rate,w[-1],w[-1]**(12/len(w))-1)
def alt(exception=False):
 paths=[]
 for c in range(3):
  w=pd.Series(0.,index=S.columns);wealth=1.;path=[];prior=set();prev=[]
  for i,m in enumerate(months[:-1]):
   if not i or int(m[-2:])%3==c:
    keep=[t for t in prev if t in E[m] and (t in E[m][:15] or (t not in prior and not (exception and m=='2021-04')))]
    prior=set(prev)-set(E[m][:15])
    prev=(keep+[t for t in E[m] if t not in keep])[:10]
    v=target(prev);wealth*=1-fee*abs(v-w).sum();w=v
   w*=1+R.loc[months[i+1]].fillna(0);wealth*=w.sum();w/=w.sum();path.append(wealth)
  paths.append(path)
 return np.mean(paths,axis=0)
lag=alt();assert np.allclose(lag,np.mean([portfolio(k,True)[0] for k in range(3)],axis=0))
p=pd.DataFrame(dict(v27=np.r_[1,base],delai=np.r_[1,lag],delai_sauf_avril_2021=np.r_[1,alt(True)]),index=months)
p.to_csv('trajectoires.csv',index_label='mois')
print('annualise',p.iloc[-1]**(12/142)-1)
z=p.pct_change().iloc[1:]
for sel in [z,z.loc[z.index!='2021-05'],z.loc[~z.index.str.startswith('2021')]]:
 print('par periode', (1+sel).prod()**(12/len(sel))-1)
x=(z.v27-z.delai).values;e=x-x.mean()
for L in [3,12]:
 print('t',L,x.sum()/np.sqrt(e@e+2*sum((1-j/(L+1))*e[j:]@e[:-j] for j in range(1,L+1))))
print(z.loc['2021-05'])
print('ecarts hors avril',T[T.mois!='2021-04'][['ecart','ecart_retour']].mean())
print('cas autres',A.query('motif=="Autres titres" and mois!="2021-04"').net_3.mean())
print('suffit',sum((A.cours_sortie>=A.valeur_entree_aj)&(A.potentiel_entree>0)&(A.potentiel_sortie<=0)))
print(A.groupby('motif').apply(lambda d: (d.potentiel_sortie>d.potentiel_entree).sum()))
