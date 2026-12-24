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
for rule in [.2,'asym','principal']:
 r=run(rule,3 if rule=='principal' else 1)[1]
 for keep in [W.index[1:].str[:4]!='2018',W.index[1:]>'2018-12',W.index[1:]!='2018-01']:
  print(rule,np.prod(1+r[keep])**(12/keep.sum())-1)
 print(pd.Series(r,index=W.index[1:]).loc['2017-10':'2018-06'].round(4))
for m in W.index[32:41]:
 print(m,[(k, round(S.at[m,k],3)) for k in E[m] if S.at[m,k]>.2])
