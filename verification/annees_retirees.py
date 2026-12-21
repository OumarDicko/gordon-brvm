"""Corrélation de rang du modèle principal quand on retire les mois de départ de 2016, de 2022 ou des deux ; corrélation par année de départ.
t de Newey et West à 11 retards (rendements à douze mois qui se chevauchent)."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from outils_calcul import charger, _nwvar
import numpy as np, pandas as pd
env = charger(); S, R = env["S"], env["R"]; out = {}
for m, s in S.iterrows():
    w = R.loc[m + 1: m + 12]
    if len(w) < 12: continue
    y = (1 + w).prod(min_count=12) - 1; v = y.notna() & s.notna()
    if v.sum() > 2: out[m] = s[v].rank().corr(y[v].rank())
P = pd.Series(out).dropna(); an = np.array([p.year for p in P.index])
t = lambda x: x.mean() / np.sqrt(_nwvar(x, 11) / len(x))
rows = []
for lab, ex in [('tous', []), ('sans 2016', [2016]), ('sans 2022', [2022]), ('sans 2016 ni 2022', [2016, 2022])]:
    x = P.values[~np.isin(an, ex)]; rows.append(dict(mois_gardes=lab, n=len(x), correlation=x.mean(), t=t(x)))
T = pd.DataFrame(rows).round(4); print(T.to_string(index=False)); T.to_csv('verification/annees_retirees.csv', index=False)
print('par année de départ', {int(a): round(P.values[an == a].mean(), 2) for a in sorted(set(an))})
