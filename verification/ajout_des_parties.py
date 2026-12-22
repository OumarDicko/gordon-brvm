"""Ce que change la corrélation quand on ajoute une partie (bénéfice/cours E, part distribuée d, risque R) à une autre.
Même échantillon que ablation.py ; écart mois par mois, t de Newey et West à 11 retards (rendements à douze mois qui se chevauchent)."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from outils_calcul import charger, _nwvar
import itertools, functools, numpy as np, pandas as pd
part = {"E": lambda G: G.eps / G.cours, "d": lambda G: G.payout, "R": lambda G: (1 + G.rf) / (G.ke - G.rf)}

NOBS = [0]
def serie(env):
    S, R = env["S"], env["R"]; out = {}
    for m, s in S.iterrows():
        w = R.loc[m + 1: m + 12]
        if len(w) == 12:
            y = (1 + w).prod(min_count=12) - 1; v = y.notna() & s.notna()
            if v.sum() > 2: out[m] = s[v].rank().corr(y[v].rank()); NOBS[0] += int(v.sum())
    return pd.Series(out).dropna()

IC = {}
for k in range(1, 4):
    for combo in itertools.combinations("EdR", k):
        f = lambda G, c=combo: functools.reduce(lambda a, b: a * b, [part[x](G) for x in c])
        NOBS[0] = 0; IC["".join(combo)] = serie(charger(potentiel=f)); print('corrélation calculée pour', "".join(combo), ':', NOBS[0], 'observations sur', len(IC["".join(combo)]), 'mois', flush=True)
cle = lambda c: "".join(x for x in "EdR" if x in c)
rows = []
for ajout in "EdR":
    for base in ["".join(c) for k in (1, 2) for c in itertools.combinations("EdR", k)]:
        if ajout in base: continue
        a, b = IC[cle(base + ajout)], IC[base]; x = (a - b).dropna().values
        rows.append(dict(partie_ajoutee=ajout, a=base, n_mois=len(x), changement=x.mean(), t=x.mean() / np.sqrt(_nwvar(x, 11) / len(x))))
T = pd.DataFrame(rows).round(4); print(T.to_string(index=False))
T.to_csv("verification/ajout_des_parties.csv", index=False)
