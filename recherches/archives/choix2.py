exec(open('asym.py').read().split('def nw')[0])
print(run('principal')[2])
hold=[set() for i in range(3)];rows=[]
new=[];last=set()
for i,m in enumerate(W.index[:-1]):
 j=int(m[-2:])%3
 a=E[m]; keep=[t for t in a[:15] if t in hold[j]];pick=(keep+[t for t in a if t not in keep])[:10]
 for t in pick:rows.append((m,t,t in keep,S.at[m,t]))
 if i==0:hold=[set(pick) for j in range(3)]
 else:hold[j]=set(pick)
 book=set.union(*hold);new.extend([(m,t,S.at[m,t]) for t in book-last]);last=book
print(len(new),sum(p<0 for m,t,p in new),sum(p<0 for m,t,p in new if "2016"<=m<"2020"),sum("2016"<=m<"2020" for m,t,p in new))
d=pd.DataFrame(rows,columns=['mois','t','keep','pot'])
for b in [d,d[d.mois.between('2016','2019-12')]]:
 print(b.groupby('keep').pot.agg(['count',lambda x:(x<0).sum(),lambda x:(x>.1).sum(),lambda x:(x>.2).sum()]))
 print(b[b.pot<0].mois.nunique(),b.mois.nunique())
for seuil in [0,.1,.2]:
 active=set();n=[];k=0
 for i,m in enumerate(W.index[:-1]):
  active={t for t in active if not S.at[m,t]<=0}
  add={t for t in E[m] if S.at[m,t]>seuil}-active;k+=len(add);active.update(add);n.append(len(active))
 print(sum(x==0 for x,m in zip(n,W.index) if "2016"<=m<"2020"))
 print(seuil,k,min(n),np.median(n),max(n),sum(x==0 for x in n),sum(x<5 for x in n))
