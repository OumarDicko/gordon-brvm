"""Combien de sociétés faut-il retirer pour que la corrélation de rang ne soit plus significative ?
1. Chaque société retirée seule. 2. Retrait glouton : à chaque étape on retire la société dont l'absence fait le plus baisser le t.
t de Newey et West à 11 retards. Seul le classement est refait (les rendements ne changent pas)."""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
from outils_calcul import charger, _nwvar
import numpy as np, pandas as pd
t0 = time.time(); print('chargement…', flush=True); e = charger(); S, R = e["S"], e["R"]
print(f'chargé en {time.time() - t0:.0f} s', flush=True)
# rendements à douze mois, une fois pour toutes
Y = {}
for m in S.index:
    w = R.loc[m + 1: m + 12]
    if len(w) == 12: Y[m] = (1 + w).prod(min_count=12) - 1
from scipy.stats import rankdata
COL = {c: i for i, c in enumerate(S.columns)}; P = []
for m, y in Y.items():
    s_ = S.loc[m]; v = (y.reindex(S.columns).notna() & s_.notna()).values
    P.append((np.where(v)[0], s_.values[v], y.reindex(S.columns).values[v]))
def mesure(exclus=()):
    ex = np.array([COL[c] for c in exclus], dtype=int); out = []
    for idx, s_, y_ in P:
        k = ~np.isin(idx, ex)
        if k.sum() > 2: out.append(np.corrcoef(rankdata(s_[k]), rankdata(y_[k]))[0, 1])
    x = np.array(out); x = x[~np.isnan(x)]; return x.mean(), x.mean() / np.sqrt(_nwvar(x, 11) / len(x))
t1 = time.time(); m0, t_0 = mesure(); print(f'tous : corrélation {m0:.4f}, t {t_0:.2f} ({time.time() - t1:.1f} s par calcul)', flush=True)
socs = [c for c in S.columns if S[c].notna().any()]
print(f'1. {len(socs)} sociétés retirées une à une', flush=True)
rows = []
for i, c in enumerate(socs, 1):
    m, t = mesure([c]); rows.append(dict(societe=c, correlation=m, t=t))
    if i % 10 == 0: print(f'   {i}/{len(socs)}', flush=True)
U = pd.DataFrame(rows).sort_values('t'); U.round(4).to_csv('verification/societes_retirees_une.csv', index=False)
print(U.head(8).round(3).to_string(index=False)); print('...'); print(U.tail(3).round(3).to_string(index=False))
print('2. retrait glouton', flush=True)
exclus = []; G = []
while True:
    best = min(((c, *mesure(exclus + [c])) for c in socs if c not in exclus), key=lambda z: z[2])
    exclus.append(best[0]); G.append(dict(etape=len(exclus), retiree=best[0], correlation=best[1], t=best[2]))
    print(f'   étape {len(exclus)} : sans {best[0]}, corrélation {best[1]:.3f}, t {best[2]:.2f}', flush=True)
    if best[1] <= 0 or len(exclus) >= 10: break
pd.DataFrame(G).round(4).to_csv('verification/societes_retirees_glouton.csv', index=False)
print(f'fini en {time.time() - t0:.0f} s')
print('3. repère : 1 000 tirages au hasard de 1 à 9 sociétés retirées', flush=True)
rng = np.random.default_rng(2026); H = []
for k in range(1, 10):
    z = np.array([mesure(list(rng.choice(socs, k, replace=False))) for _ in range(1000)])
    H.append(dict(retirees=k, correlation_mediane=np.median(z[:, 0]), t_median=np.median(z[:, 1]), t_decile_bas=np.quantile(z[:, 1], 0.1),
                  part_t_sous_2=np.mean(z[:, 1] < 2), part_correlation_negative=np.mean(z[:, 0] <= 0)))
    print(f"   {k} au hasard : t médian {H[-1]['t_median']:.2f}, t sous 2 dans {100 * H[-1]['part_t_sous_2']:.1f} % des tirages, "
          f"corrélation nulle ou négative dans {100 * H[-1]['part_correlation_negative']:.1f} %", flush=True)
pd.DataFrame(H).round(4).to_csv('verification/societes_retirees_hasard.csv', index=False)
