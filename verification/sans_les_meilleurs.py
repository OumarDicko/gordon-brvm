"""Rendement du portefeuille principal si l'on retire, chaque année, ses 1, 2 ou 3 meilleurs titres de l'année.
Meilleurs titres de l'année : parmi les titres détenus au moins un mois de l'année civile (une des trois tranches),
ceux dont le rendement total de l'année civile (dividendes compris) est le plus élevé.
Deux façons de les retirer, mêmes frais (1,26 %) :
  « argent dormant » : le titre reste dans le portefeuille mais rapporte 0 % pendant l'année (hypothèse la plus dure) ;
  « titre absent » : le titre est retiré du classement pendant toute l'année, le portefeuille prend le suivant ;
                     s'il était déjà détenu en début d'année, il rapporte 0 % jusqu'au rééquilibrage."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from outils_calcul import charger
import numpy as np, pandas as pd
print('chargement…', flush=True); e = charger()
L, r, dates, names, simulate, stats = e["L"], e["r"], e["dates"], e["names"], e["simulate"], e["stats"]
an_ret = np.array([(d + 1).year for d in dates[: len(r)]])          # année du mois de rendement
paths, W, _ = simulate("principal", detail=True)
z = np.nan_to_num(r)
def meilleurs(k):
    out = {}
    for y in sorted(set(an_ret)):
        i = an_ret == y
        tenus = (W[:, i, :] > 0).any(axis=(0, 1))
        ry = np.prod(1 + z[i], axis=0) - 1
        cand = np.where(tenus)[0]; out[y] = cand[np.argsort(-ry[cand])][:k]
    return out
def annuel(w):
    s = pd.Series(np.r_[1, w], index=pd.PeriodIndex([dates[0]] + [d + 1 for d in dates[: len(r)]], freq='M'))
    y = s.groupby(s.index.year).last(); p = y.shift(1); p.iloc[0] = 1.0
    return 100 * (y / p - 1)
rows = []; A = {'tous les titres': annuel(simulate("principal"))}
base = stats(simulate("principal")); rows.append(dict(retires=0, facon='-', rendement=100 * base[0], volatilite=100 * base[1], perte_max=100 * base[2], titres_retires=''))
print(f"tous les titres : {100 * base[0]:.2f} % par an", flush=True)
for k in (1, 2, 3):
    B = meilleurs(k)
    rr = r.copy()
    for y, j in B.items(): rr[np.ix_(an_ret == y, j)] = 0.0
    w = simulate("principal", rr=rr); st = stats(w)
    rows.append(dict(retires=k, facon='argent dormant', rendement=100 * st[0], volatilite=100 * st[1], perte_max=100 * st[2],
                     titres_retires='; '.join(f"{y}: {', '.join(names[j])}" for y, j in B.items())))
    A[f'sans {k}, argent dormant'] = annuel(w)
    Lk = [np.array([x for x in el if x not in set(B[an_ret[i]])]) for i, el in enumerate(L)]
    w2 = simulate("principal", orders=Lk, rr=rr); st2 = stats(w2)
    rows.append(dict(retires=k, facon='titre absent', rendement=100 * st2[0], volatilite=100 * st2[1], perte_max=100 * st2[2], titres_retires=''))
    A[f'sans {k}, titre absent'] = annuel(w2)
    print(f"sans les {k} meilleurs de chaque année : argent dormant {100 * st[0]:.2f} %, titre absent {100 * st2[0]:.2f} % par an", flush=True)
T = pd.DataFrame(rows); T.round(4).to_csv('verification/sans_les_meilleurs.csv', index=False)
print(T.drop(columns='titres_retires').round(2).to_string(index=False))
print('\nmeilleurs titres retirés (3 par an) :'); print(rows[-2]['titres_retires'].replace('; ', '\n'))
Y = pd.DataFrame(A).round(2); Y.to_csv('verification/sans_les_meilleurs_annuel.csv'); print('\nrendement par année (%) :'); print(Y.to_string())
