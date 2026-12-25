"""Section 6. Part distribuée et bêta médians par famille, titres éligibles de janvier 2015 à octobre 2026. Lancer depuis la racine du dépôt."""
import json, pandas as pd
G=pd.read_csv('reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv'); E=json.load(open('verification/seuils/eligible.json'))
F=pd.read_csv('calculs_papier/familles_v8.csv',index_col=0).iloc[:,0]
G=G[[t in E.get(m,[]) for m,t in zip(G.mois,G.ticker)]]
print(G.groupby(G.ticker.map(F))[['payout','beta']].median().round(4).to_string())
