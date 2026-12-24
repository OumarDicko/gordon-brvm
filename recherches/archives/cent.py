exec(open('suivi.py').read().split('rows=[]')[0])
A=G.pivot(index='mois',columns='ticker',values='payout')
T=G.assign(t=G.eps*(1+G.rf)/(G.beta*G.rp)/G.cours-1).pivot(index='mois',columns='ticker',values='t').where(S.notna())
assert np.allclose((1+T)*A,1+S,equal_nan=True)
def run(s,forced=None):
 v=P*(s+1); active={};l=[]
 for m in P.loc['2015-12':].index:
  sold=set()
  for t,(o,x) in list(active.items()):
   p=P.at[m,t];y=v.at[m,t]
   assert np.isfinite(p)
   mode='Cible' if p>=x-1e-8 else 'Révision' if p>y else 'Ouverte' if m==P.index[-1] else ''
   if not mode:continue
   h=G[G.ticker==t].set_index('mois')
   f=(h.at[m,'eps']*p/h.at[m,'cours'])/(h.at[o,'eps']*P.at[o,t]/h.at[o,'cours'])
   k=y/x/f
   cause=('BPA' if f<k else 'Risque et taux') if mode=='Révision' and s is T else ''
   l.append([t,o,m,mode,P.at[o,t],x,p,y,cause,(f-1)*100,(k-1)*100 if s is T else np.nan,v.loc[o:m,t].isna().sum()])
   sold.add(t);del active[t]
  if m>='2019-12':continue
  for t in E[m]:
   if (forced is None and t not in sold and t not in active and s.at[m,t]>.2) or (forced is not None and (m,t) in forced):
    assert t not in active
    active[t]=(m,v.at[m,t])
 assert not active
 return pd.DataFrame(l,columns='Titre Achat Fin Issue Cours_initial Cible Cours_final Valeur_finale Facteur BPA_pct Multiplicateur_pct Mois_sans_valeur'.split())
a=run(S);b=run(T)
c=pd.concat([run(T,{(r.Achat,r.Titre)}) for r in a.itertuples()],ignore_index=True)
assert len(c)==len(a)==24 and len(b)==36
print(c.iloc[:,:9].round(2).to_string(index=False));print(pd.crosstab(a.Issue,c.Issue))
print(pd.crosstab(b.Fin<'2020',b.Facteur))
print('common',len(a.merge(b,on=['Titre','Achat'])))
for d,name in [(a,'Distribution historique'),(b,'100 % avec nouvelles entrées'),(c,'100 % aux dates initiales (indépendantes)')]:
 d.insert(0,'Scénario',name)
pd.concat([a,b,c]).rename(columns={'Fin':'Dernier mois de détention','Cible':'Cible à l’achat','Issue':'Motif de vente','Facteur':'Principal facteur de baisse de la cible (variante 100 % uniquement)','BPA_pct':'Variation du BPA (%)','Multiplicateur_pct':'Variation du multiplicateur de valorisation (%)','Mois_sans_valeur':'Mois sans valorisation pendant la détention'}).round(4).to_csv('Gordon_BRVM_distribution_100.csv',index=False,sep=';',decimal=',',encoding='utf-8-sig')
for r in a.itertuples():
 if (r.Titre,r.Achat) in [('ETIT','2018-03'),('SGBC','2018-10'),('BOABF','2019-03'),('SDSC','2019-01')]:
  z=P.loc[r.Fin:,r.Titre];print(r.Titre,z[z>=r.Cible].head(1))
