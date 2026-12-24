import pandas as pd,numpy as np
exec(open('suivi.py').read().split('print(b.round')[0])
g=G.set_index(['mois','ticker'])
z=[]
for r in b.itertuples():
 t=r.titre
 for m in P.loc[r.entree:].index[1:]:
  end=g.loc[m,t];p=P.at[m,t];v=p*(1+S.at[m,t])
  if p>=r.cible-1e-8:break
  if not p>v:continue
  x=g.loc[r.entree,t]
  for y in (x,end):
   assert np.isclose(y.ke,y.rf+y.beta*y.rp) and np.isclose(y.g_stable,y.rf) and np.isclose(y.eps*y.payout*(1+y.rf)/(y.beta*y.rp),y.valeur)
  f=(end.eps*p/end.cours)/(x.eps*r.cours/x.cours);d=end.payout/x.payout;g1=(1+end.rf)/(1+x.rf);beta=x.beta/end.beta;pr=x.rp/end.rp
  h=f*d;k=g1*beta*pr
  assert np.isclose(h*k*r.cible,v)
  a=h*r.cible<p;c=k*r.cible<p
  typ='Les deux' if a and c else 'Fondamentaux' if a else 'Risque' if c else 'Combinés'
  z.append(dict(titre=t,achat=r.entree,vente=m,cours0=r.cours,cours1=p,val0=r.cible,val1=v,eps=f-1,distrib=d-1,beta=1/beta-1,prime=1/pr-1,taux=g1-1,fond=h-1,mult=k-1,si_fond=h*r.cible,si_risque=k*r.cible,suffit=typ,dom='Fond' if h<k else 'Mult',ex0=x.exercice,ex1=end.exercice,pub0=x.date_document,pub1=end.date_document))
  break
df=pd.DataFrame(z);print(df.iloc[:,:18].round(3).to_string(index=False));print(df.iloc[:,[0,1,2,18,19,20,21]].to_string(index=False));print(df.suffit.value_counts(),df.dom.value_counts())
for a in df.itertuples():
 x,y=[g.loc[m,a.titre] for m in [a.achat,a.vente]]
 print(a.titre,a.achat,*(round(i,4) for i in [x.payout,y.payout,x.beta,y.beta,x.rp,y.rp,x.rf,y.rf]),'effet principal',np.argmin([a.eps,a.distrib,a.mult]))
