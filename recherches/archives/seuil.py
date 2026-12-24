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
out={}
for v in ['principal','univers',0,.05,.1,.15,.2]:
 x,r,stats=run(v);out[v]=r
 print(v,np.round(stats,5),'brut',run(v,fee=0)[2][0],x[-1])
print('mensuel',run(.1,1)[2])
n=np.array([sum(s[i,a]>.1) for i,a in enumerate(L)])
print('n',np.mean(n),np.median(n),np.unique(n,return_counts=True),sum(n>10),sum(n<=2))
print('none',W.index[:-1][n==0].tolist());print('max',W.index[:-1][n==max(n)].tolist())
df=pd.DataFrame(out,index=W.index[1:]);print(((1+df).groupby(df.index.str[:4]).prod()-1).round(4))
for k in ['principal','univers']:print(k,nw(out[.1]-out[k],3),nw(out[.1]-out[k],12))
w=pd.Series(0.,index=S.columns);v=1;z=[]
for i,m in enumerate(W.index[:-1]):
 a=S.loc[m,E[m]];a=a[a>.1];t=pd.Series(0.,index=S.columns)
 if len(a):t.loc[a.index]=1/len(a)
 v*=1-.0126*abs(t-w).sum();w=t*(1+pd.Series(R[i],index=t.index).fillna(0))
 if len(a):v*=w.sum();w/=w.sum()
 z.append(v)
assert np.allclose(z,run(.1,1)[0][1:])
print('1mois',v,run(.1,1,0)[2][0],nw(run(.1,1)[1]-out['principal'],3))
for a in [out['principal'],out[.1],run(.1,1)[1]]:
 print(np.prod(1+a[35:])**(12/len(a[35:]))-1)
