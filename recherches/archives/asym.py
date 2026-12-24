import pandas as pd,numpy as np,json
E=json.load(open('eligible.json'))
W=pd.read_csv('../contre_calcul/richesse.csv',index_col=0)
S=pd.read_csv('v.csv').pivot(index='mois',columns='ticker',values='potentiel')
R=pd.read_csv('r.csv',index_col=0)[S.columns].loc[W.index[1:]].to_numpy()
L=[S.columns.get_indexer(E[m]) for m in W.index[:-1]]
s=S.loc[W.index[:-1]].values
def run(rule,step=3,fee=.0126):
 w=np.zeros((step,len(S.columns)));cap=np.ones(step);path=[1];cash=[];num=[];mx=[];miss=[];turn=[]
 for i,m in enumerate(W.index[:-1]):
  tr=np.zeros(step)
  for j in range(step):
   if not i or int(m[-2:])%step==j:
    a=L[i]
    if rule=='principal':
     keep=[t for t in a[:15] if w[j,t]>0];a=np.array((keep+[t for t in a if t not in keep])[:10])
    elif rule=='asym':a=a[(s[i,a]>.2)|((w[j,a]>0)&(s[i,a]>0))]
    elif rule!='univers':a=a[s[i,a]>rule]
    t=np.zeros(len(S.columns))
    if len(a):t[a]=1/len(a)
    tr[j]=abs(t-w[j]).sum()
    w[j]=t
  turn.append(cap@tr/cap.sum()/2)
  cap*=1-fee*tr
  pos=cap@w/cap.sum()
  cash.append(1-pos.sum());num.append(sum(pos>0));mx.append(pos.max())
  if np.any(np.isnan(R[i])&(pos>0)):miss.append(m)
  z=np.nan_to_num(R[i]);g=1+w@z;cap*=g;w=w*(1+z)/g[:,None];path.append(cap.mean())
 x=np.array(path);r=x[1:]/x[:-1]-1
 if rule in ['principal','univers'] and fee:assert np.allclose(W[rule],x,atol=1e-10,rtol=0)
 return x,r,[x[-1]**(12/len(r))-1,np.std(r,ddof=1)*np.sqrt(12),min(x/np.maximum.accumulate(x)-1),np.mean(cash),np.mean(num),min(num),max(num),max(mx),np.mean(turn)*12,len(miss)]
def nw(z,k):
 e=z-z.mean();return z.sum()/np.sqrt(e@e+2*sum((1-j/(k+1))*e[j:]@e[:-j] for j in range(1,k+1)))
p=run('principal')[1]
def ann(r):return np.prod(1+r)**(12/len(r))-1
d={'v27':p}
for step in (3,1):
 for rule in (.1,.2,'asym'):
  x,r,st=run(rule,step);d[str(rule)+'_'+str(step)]=r
  print(step,rule,np.round(st,7),'brut',ann(run(rule,step,0)[1]),'cap',x[-1],'t',nw(r-p,3),'2018',ann(r[35:]))
  if rule!='asym':continue
  print('t20',nw(r-run(.2,step)[1],3))
  # Independent accounting in currency units
  paths=[];trades=[];counts=[]
  for j in range(step):
   cash=1;hold={};vals=[1];positions=[];ops=[]
   for i,m in enumerate(W.index[:-1]):
    if i==0 or int(m[-2:])%step==j:
     new=[k for k in E[m] if S.at[m,k]>(0 if k in hold else .2)]
     val=cash+sum(hold.values());target=val/len(new) if new else 0
     trade=sum(abs(hold.get(k,0)-(target if k in new else 0)) for k in set(new)|hold.keys())
     ops.append((len(set(new)-hold.keys()),len(hold.keys()-set(new)),sum(S.at[m,k]<=.2 for k in new)))
     val-=.0126*trade;cash=0 if new else val;hold={k:val/len(new) for k in new}
    positions.append({k:v for k,v in hold.items()})
    hold={k:v*(1+R[i,S.columns.get_loc(k)]) for k,v in hold.items()}
    vals.append(cash+sum(hold.values()))
   paths.append(vals);trades+=ops;counts.append(positions)
  assert np.allclose(np.mean(paths,axis=0),x,atol=1e-11,rtol=0)
  weights=pd.DataFrame([pd.DataFrame([ct[i] for ct in counts]).sum()/step for i in range(len(r))]).fillna(0)
  weights=weights.div(x[:-1],axis=0)
  print('empty',sum(weights.sum(axis=1)==0),'max',weights.max().idxmax(),W.index[weights.max(axis=1).idxmax()],'trades',np.sum(trades,axis=0))
df=pd.DataFrame(d,index=W.index[1:]);print(((1+df).groupby(df.index.str[:4]).prod()-1).round(4).to_string())
