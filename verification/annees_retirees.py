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
def t(x, mois):
    """t de Newey et West à 11 retards, les retards comptés en mois du calendrier : après le retrait d'une année,
    les mois de part et d'autre du trou ne sont pas traités comme voisins (22/12/2026, audit 4)"""
    e = x - x.mean(); T = len(x); k = np.array([p.year * 12 + p.month for p in mois]); d = k[None, :] - k[:, None]
    g = lambda j: (e[:, None] * e[None, :])[d == j].sum() / T
    v = g(0) + 2 * sum((1 - j / 12) * g(j) for j in range(1, 12))
    return x.mean() / np.sqrt(v / T)
rows = []
for lab, ex in [('tous', []), ('sans 2016', [2016]), ('sans 2022', [2022]), ('sans 2016 ni 2022', [2016, 2022])]:
    k = ~np.isin(an, ex); x = P.values[k]; rows.append(dict(mois_gardes=lab, n=len(x), correlation=x.mean(), t=t(x, P.index[k])))
T = pd.DataFrame(rows).round(4); print(T.to_string(index=False)); T.to_csv('verification/annees_retirees.csv', index=False)
print('par année de départ', {int(a): round(P.values[an == a].mean(), 2) for a in sorted(set(an))})
