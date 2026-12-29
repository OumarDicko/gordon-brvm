"""Liste des titres éligibles de chaque mois (valorisés et échangés au moins cinq séances dans le mois), du plus décoté au plus cher.
Écrit verification/seuils/eligible.json, lu par mois_suivant.py, poids_banques.py, parts_et_betas.py et les scripts de seuils/.
À relancer dès que les valorisations changent, avant seuils/calcul.py. Lancer depuis la racine du dépôt."""
import json
from pathlib import Path
import pandas as pd
OUT = Path(__file__).resolve().parent; ROOT = OUT.parents[1]
G = pd.read_csv(ROOT / 'reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv')
S = G.pivot(index='mois', columns='ticker', values='potentiel'); S = S.loc[:, S.notna().any()]
px = pd.read_parquet(ROOT / 'reproduction/hf_prix/data/boc_actions.parquet', columns=['date', 'symbole', 'volume'])
px['m'] = pd.to_datetime(px.date).dt.strftime('%Y-%m')
seances = px[px.volume > 0].groupby(['m', 'symbole']).size().unstack().reindex_like(S)
direct = S.where(seances >= 5)
E = {m: direct.loc[m].dropna().sort_values(ascending=False).index.tolist() for m in S.index[:-1]}
f = OUT / 'eligible.json'; avant = json.loads(f.read_text()) if f.exists() else {}
f.write_text(json.dumps(E, ensure_ascii=False))
print(len(E), 'mois,', sum(map(len, E.values())), 'titres éligibles,', sum(E[m] != avant.get(m) for m in E), 'listes différentes du fichier précédent')
