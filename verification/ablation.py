"""Ablation complète : les 7 combinaisons de bénéfice/cours (E), part distribuée (d) et risque (R), même échantillon."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from outils_calcul import charger, ic
import itertools, pandas as pd
part = {"E": lambda G: G.eps / G.cours, "d": lambda G: G.payout, "R": lambda G: (1 + G.rf) / (G.ke - G.rf)}
rows = []
for k in range(1, 4):
    for combo in itertools.combinations("EdR", k):
        f = lambda G, c=combo: __import__('functools').reduce(lambda a, b: a * b, [part[x](G) for x in c])
        e = charger(potentiel=f); p, u = e["simulate"]("principal"), e["simulate"]("univers"); st = e["stats"]
        x = e["returns"](p) - e["returns"](u); m, t, n = ic(e)
        rows.append(dict(parties="".join(combo), rendement=100*st(p)[0], ecart=100*(st(p)[0]-st(u)[0]), t_ecart=e['nw'](x, 3), correlation=m, t_corr=t))
        print(rows[-1])
pd.DataFrame(rows).round(4).to_csv("verification/ablation.csv", index=False)
