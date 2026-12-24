exec(open('mobile.py').read().replace('[T,S]','[T]').split(' if s is T:print')[0])
fam=pd.read_csv('../calculs_papier/familles_v8.csv',index_col=0)['0']
d['fam']=d.titre.map(fam)
print(pd.crosstab(d.fam,d.cause))
for r in d.itertuples():
 t=r.titre
 if r.cause!='baisse seule' and r.fam!='agro-industrie': continue
 h=G[G.ticker==t].set_index('mois')
 x=h.loc[r.achat];y=h.loc[r.fin]
 u=h[(h.index<=r.achat)&h.eps.notna()&(h.date_document.str[:7]<=h.index)].drop_duplicates('exercice',keep='last').tail(4)
 e=[i.eps*P.at[i.Index,t]/i.cours for i in u.itertuples()]
 f=y.eps*r.p1/y.cours/(x.eps*r.p0/x.cours)
 print(t,r.achat,r.fin,'cours,BPA,mult',np.round(np.array([r.p1/r.p0,f,r.v1/r.v0/f])*100-100,1),'BPA',dict(zip(u.exercice.astype(int),np.round(e,1))),y.exercice,round(f*e[-1],1),'pot med',round((np.median(e[-3:])/e[-1]*r.v0/r.p0-1)*100,1),x.document[:45])
print(d[d.achat.str.startswith('2018')][['titre','achat','cause']])
