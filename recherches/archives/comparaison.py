import numpy as np,pandas as pd,json
W=pd.read_csv('richesse.csv',index_col=0)
G=pd.read_csv('v.csv')
S=G.pivot(index='mois',columns='ticker',values='potentiel').loc[W.index]
P=G.pivot(index='mois',columns='ticker',values='cours').loc[W.index]
for r in pd.read_csv('split.csv').itertuples():
 if r.ticker in P:P.loc[P.index<r.date_effet[:7],r.ticker]/=r.facteur
R=pd.read_csv('r.csv',index_col=0).reindex_like(S).values
# SEMC, dernier cours connu maintenu pendant le trou, reprise en janvier 2026
tsem=S.columns.get_loc('SEMC')
gap=(W.index>='2024-07')&(W.index<='2026-01')
assert np.isnan(R[gap,tsem]).all() and np.isclose(P.loc['2023-12','SEMC'],700)
R[gap,tsem]=0
R[list(W.index).index('2026-01'),tsem]=1590/700-1
E=json.load(open('eligible.json')); dates=list(W.index); tick=S.columns; sig=S.values
L=[tick.get_indexer(E[m]) for m in dates[:-1]]
assert all(min(a)>=0 for a in L)
idx=pd.read_csv('index.csv',index_col=0).brvm_composite.loc[dates].pct_change()
summary=[];history=[];positions=[]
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
     target[hold]=w[j,hold]; entrants=buy&~old
     if entrants.any():target[entrants]=min(.10,max(0.,1-target.sum())/entrants.sum())
    elif sel.any():target[sel]=1/sel.sum()
   tr[j]=abs(target-w[j]).sum();w[j]=target
  turnover=c@tr/c.sum()/2
  c*=1-cost*tr
  weight=c@w/c.sum();now=set(np.where(weight>0)[0])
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
for n,b in [('synthese',z),('parcours',p),('mensuel',pd.concat(history).reset_index())]:b.to_csv(n+'.csv',index=False,sep=';',decimal=',',encoding='utf-8-sig')
print(z[z.periode=='Total'].round(4).to_string(index=False))
print(pd.crosstab(p.motif,p.regle).to_string())
