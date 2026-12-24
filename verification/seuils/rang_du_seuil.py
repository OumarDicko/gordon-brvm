"""Section 8. Les titres dont le potentiel dépasse le seuil se classent-ils mieux que les autres titres éligibles ?
Chaque mois, rang centile du rendement total des douze mois suivants (100 pour le meilleur), moyenne au-dessus du seuil moins moyenne des autres.
Mois retenus : au moins trois titres dans chaque groupe. t de Newey et West à 11 retards. Lancer depuis la racine du dépôt."""
import json, numpy as np, pandas as pd
G=pd.read_csv('reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv'); M=list(pd.read_csv('contre_calcul/richesse.csv',index_col=0).index)
S=G.pivot(index='mois',columns='ticker',values='potentiel').loc[M]; R=pd.read_csv('reproduction/moteur/rendements_mensuels.csv',index_col=0).loc[M].reindex(columns=S.columns)
R.loc['2024-07':'2026-01','SEMC']=0; R.loc['2026-01','SEMC']=1590/700-1   # raccord de SEMC, comme dans calcul.py
E=json.load(open('verification/seuils/eligible.json')); y=np.log1p(R)
def t_nw(d,q=11):
    u=d-d.mean(); n=len(d); return d.mean()/np.sqrt(((u@u)+2*sum((1-l/(q+1))*(u[l:]@u[:-l]) for l in range(1,q+1)))/n/n)
for k in (0,.1,.2):
    d=[]
    for i,m in enumerate(M[:-12]):
        f=y.iloc[i+1:i+13][E[m]].sum(min_count=12).dropna(); s=S.loc[m,E[m]]; h=s[s>k].index; b=s[s<=k].index
        if len(h)<3 or len(b)<3: continue
        r=100*(f.rank()-.5)/len(f); d.append(r[r.index.intersection(h)].mean()-r[r.index.intersection(b)].mean())
    d=np.array(d); print(f'seuil {100*k:.0f} % : {len(d)} mois, écart {d.mean():+.2f} rangs centiles, t = {t_nw(d):.2f}')
