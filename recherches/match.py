from cohorte import *
for x in neg.itertuples():
 peers=sorted(set(e[x.m])-held(x.m));v=perf(x.m,end); ctl=perf(end,x.n)
 near=(v[peers]-x.ret19).abs().nsmallest(3).index
 print(x.t,near.tolist(),round(v[near].median(),2),round(ctl[near].median(),2),round(x.post,2),x.post>ctl[near].median())
print('all n',len(set(e[end])-held(end)))
print(a[['titre','achat','fin']].to_csv(index=False))
