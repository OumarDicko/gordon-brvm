from cohorte import *
for months in [6,12,24,36,48,60]:
 res=[]
 for x in a.itertuples():
  v=perf(x.achat,str(pd.Period(x.achat)+months))
  ctl=v[list(set(e[x.achat])-held(x.achat))].dropna()
  res.append([v[x.titre],ctl.median(),(ctl>0).mean(),(v[x.titre]>ctl).mean()])
 h=pd.DataFrame(res,columns=['ret','med','pos','pct'])
 print(months,h.ret.count(),(h.ret>0).sum(),(h.ret>h.med).sum(),h.ret.median(),h.med.median(),h.pos.mean(),h.pct.mean())
for m in ['2020-12','2021-12','2022-12','2023-12','2024-12','2025-12']:
 v=perf(end,m)
 ctl=v[list(set(e[end])-held(end))].dropna()
 print(m,ctl.median(),[(len(h),v[h.t].median(),(v[h.t]>ctl.median()).sum()) for h in [op,neg]])
