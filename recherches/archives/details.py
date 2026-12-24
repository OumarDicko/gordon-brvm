import pandas as pd,numpy as np
a=pd.read_csv('sorties.csv');t=pd.read_csv('decisions.csv')
print(a.loc[a.net_3.isna(),['mois','titre','entrants']])
print(a.groupby('motif').agg(d=('duree','median'),pos=('avant',lambda x:(x>0).sum()),med=('avant','median'),med3=('net_3','median'),n3=('net_3',lambda x:(x>0).sum()),cross=('potentiel_sortie',lambda x:(x<=0).sum())))
print(a[a.rang_sortie.notna()].groupby('motif').apply(lambda g:((g.potentiel_entree>0)&(g.potentiel_sortie<=0)).sum()))
for q in ['Cours','Valeur estimée','Autres titres']:
 u=a[(a.motif==q)&(a.n==1)].copy()
 print(u.sort_values('rang_entree')[['mois','titre','entree','rang_entree','rang_sortie','cours_entree_aj','cours_sortie','valeur_entree_aj','valeur_sortie','entrants','avant','net_3','effet_cours','effet_valeur','effet_autres']].head(4).round(3).to_string(index=False))
print(a.groupby('tranches_restantes').net_3.agg(['size','mean','median']))
print(a.nlargest(4,'net_3')[['mois','titre','entrants','net_3','motif']]);print(t.nlargest(3,'ecart'))
print(a.avant.isna().sum(),a.avant.median(),(a.avant>0).sum(),a[a.net_12.isna()][['mois','titre','entrants']])
