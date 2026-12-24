import pandas as pd,numpy as np
d=pd.read_csv('baisse12.csv');u=d.query('potentiel>.2')
print('first',u.drop_duplicates('titre').cible_touchee.sum())
for yr in [2016,2017,2018,2019]:
 b=d[d.depart==str(yr-1)+'-12'];print(yr,len(b),len(b[b.potentiel>.2]),b.potentiel.max(),b.potentiel.corr(b.variation_cours,method='spearman'))
for b in [d[d.potentiel>0],u,u[u.titre!='ETIT'],u[~u.titre.isin(['SCRC','BOABF'])]]:
 print('sample',len(b),b.variation_cours.mean(),b.autres_cours.mean(),b.cible_touchee.sum(),b.cible_tenue.sum(),sum(b.variation_cours>b.autres_cours))
print('12 months percent')
z=u.groupby('depart').agg(n=('titre','size'),p=('variation_cours','mean'),c=('autres_cours','mean'),h=('cible_touchee','sum'));print(z.round(3))
print('median gaps',(u.variation_cours-u.autres_cours).median())
print('control adjusted',u.autres_meme_cible.sum(),u.autres_pic20.sum())
