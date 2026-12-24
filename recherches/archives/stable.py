exec(open('cent.py').read().split('a=run')[0])
B=G.assign(b=G.eps/G.cours).pivot(index='mois',columns='ticker',values='b')*P
M=P*(1+T)/B
for s in [T,S]:
 b=run(s)
 for tol in [.05,.1,.15,.2,.25,.3]:
  out=[]
  for r in b.itertuples():
   t=r.Titre
   z=pd.DataFrame({k:q.loc[r.Achat:r.Fin,t]/q.at[r.Achat,t]-1 for k,q in [('B',B),('M',M),('D',A)] if k!='D' or s is S}).iloc[1:]
   bad=z.abs().gt(tol+1e-9).any(axis=1);missing=z.isna().any(axis=1)
   first=z.index[bad|missing]
   why='stable' if not len(first) else 'inconnu' if missing[first[0]] else 'changement'
   out.append([t,r.Achat,r.Fin,len(z),r.Issue,why,first[0] if len(first) else '-',round(100*z.B.abs().max(),1),round(100*z.M.abs().max(),1),round((r.Cible/r.Cours_initial-1)*100),round(r.Cours_initial,1),round(r.Cible,1),round(r.Cours_final,1)])
  d=pd.DataFrame(out,columns='t a f n issue cause date b m pct prix cible vente'.split())
  print('100' if s is T else 'hist',tol,d.groupby(['issue','cause']).size().to_dict(),d.query('cause=="stable" and issue=="Cible"').n.tolist())
  if tol==.1 and s is T:
   print(d.to_string(index=False));print(d.groupby('issue').n.describe())
