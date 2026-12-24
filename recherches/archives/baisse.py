import numpy as np,pandas as pd,json
E=json.load(open('eligible.json'))
G=pd.read_csv('v.csv');S=G.pivot(index='mois',columns='ticker',values='potentiel')
P=G.pivot(index='mois',columns='ticker',values='cours')
F=pd.read_csv('split.csv')
for x in F.itertuples():
 if x.ticker in P:P.loc[P.index<x.date_effet[:7],x.ticker]/=x.facteur
D=pd.read_csv('div.csv');D=D.groupby([D.ex.str[:7],D.ticker]).div_aj.sum().unstack().reindex_like(P).fillna(0)
R=pd.read_csv('r.csv',index_col=0).reindex_like(P)
Q=(P+D)/P.shift()-1-R
print('check',Q.abs().stack().describe(),Q[Q.abs()>1e-6].stack().head(12))
# reconstituer les cours manquants à partir du rendement total et du dividende ajusté
for i in range(1,len(P)):P.iloc[i]=P.iloc[i].fillna(P.iloc[i-1]*(1+R.iloc[i])-D.iloc[i])
print('dates',P.index[[0,-1]])
I=pd.read_csv('index.csv',index_col=0).brvm_composite
print('indice',I['2019-12']/I['2015-12']-1)
for year in range(2016,2020):
 ms=[m for m in E if str(year-1)+'-12'<=m<str(year)+'-12']
 print(year,I[str(year)+'-12']/I[str(year-1)+'-12']-1,[int((S.loc[m,E[m]]>.2).sum()) for m in ms])
def study(h,lo,hi,tag):
 rows=[]
 for i,m in enumerate(P.index[:-h]):
  if m<lo or P.index[i+h]>hi or m not in E:continue
  ticks=E[m];p=P.loc[m,ticks];pot=S.loc[m,ticks];prices=P.iloc[i+1:i+h+1][ticks]/p-1
  val=(1+prices.iloc[-1])*(1+S.iloc[i+h][ticks])-1
  assert prices.notna().all().all()
  for t in ticks:
   x=prices[t];other=prices.loc[:,pot<=.2];peak=x.max();f=x.iloc[-1];b=pot[t];a=val[t]
   rows.append(dict(depart=m,fin=P.index[i+h],titre=t,potentiel=b,cours_initial=p[t],cible=p[t]*(1+b),pic=peak,variation_cours=f,cible_touchee=peak+1e-9>=b,cible_tenue=f+1e-9>=b,hausse20=f>=.2-1e-9,pic20=peak>=.2-1e-9,variation_valeur=(1+a)/(1+b)-1,potentiel_final=S.iloc[i+h][t],autres_pic20=(other.max()>=.2-1e-9).mean(),autres_hausse20=(other.iloc[-1]>=.2-1e-9).mean(),autres_meme_cible=(other.max()>=b-1e-9).mean(),autres_cours=other.iloc[-1].mean(),indice=I.iloc[I.index.get_loc(m)+h]/I[m]-1))
 z=pd.DataFrame(rows);z.to_csv(tag+'.csv',index=False);d=z[z.potentiel>.2].copy()
 print(tag,len(d),d.depart.nunique(),d.titre.nunique(),d.depart.min(),d.depart.max())
 print(d[['potentiel','pic20','autres_pic20','hausse20','autres_hausse20','cible_touchee','autres_meme_cible','cible_tenue','variation_cours','autres_cours','indice']].mean().round(4).to_dict())
 print('counts',d[['pic20','hausse20','cible_touchee','cible_tenue']].sum().values,'up',(d.variation_cours>0).sum(),'med',d.variation_cours.median())
 print('rev',d.potentiel_final.notna().sum(),(d.potentiel_final<=0).sum(),((d.potentiel_final<=0)&~d.cible_tenue).sum(),((d.potentiel_final<=0)&~d.cible_touchee).sum())
 print('month',d.groupby('depart')[['pic20','autres_pic20','hausse20','autres_hausse20','cible_touchee','autres_meme_cible','cible_tenue','variation_cours','autres_cours']].mean().mean().round(4).to_dict())
 if tag=='baisse12':print(d.groupby('titre')[['cible_touchee','cible_tenue','pic20','hausse20']].sum().assign(n=d.groupby('titre').size()).to_string())
for h in [12,3,6]:study(h,'2015-12','2019-12','baisse'+str(h))
for yr in range(2016,2020):
 ms=[m for m in E if str(yr)+'-01'<=m<=str(yr)+'-12']
 print(yr, [(lim,sum((S.loc[m,E[m]]>lim).sum() for m in ms)) for lim in [0,.1,.2]])
year=[]
for m in E:
 if not '2019-01'<=m<='2019-11':continue
 for k in E[m]:
  b=S.at[m,k]
  if b<=.2:continue
  p0=P.at[m,k];z=P.loc[m:'2019-12',k].iloc[1:]/p0-1
  assert z.notna().all()
  year.append([m,k,b,z.max(),z.iloc[-1],z.max()>=b-1e-9,z.iloc[-1]>=b-1e-9,len(z)])
y=pd.DataFrame(year,columns='depart titre potentiel pic variation cible_touchee cible_tenue suivi_mois'.split())
y.to_csv('signaux2019.csv',index=False)
print(len(y),y.titre.nunique(),y.cible_touchee.sum(),y.cible_tenue.sum())
z=pd.read_csv('baisse12.csv')
for lo,hi in [(-100,0),(0,.2),(.2,100),(0,100)]:
 d=z[(z.potentiel>lo)&(z.potentiel<=hi)]
 print(lo,hi,len(d),d.cible_touchee.sum(),d.cible_tenue.sum(),d.variation_cours.mean(),d.titre.nunique())
d=z[z.potentiel>.2];print(d.drop_duplicates('titre')[['titre','depart','potentiel','cible_touchee','variation_cours','autres_cours']].round(3))
print(d[d.cible_touchee][['depart','titre','potentiel','variation_cours','cours_initial','cible','pic']])
print('medianpot',d.potentiel.median(),'value',d.variation_valeur.median(),sum(d.variation_valeur<0),'months beat',sum(d.groupby('depart').variation_cours.mean()>d.groupby('depart').autres_cours.mean()))
print('cash',d[d.potentiel_final<=0][['titre','depart','variation_cours','variation_valeur','potentiel','potentiel_final']].round(3).to_string(index=False))
