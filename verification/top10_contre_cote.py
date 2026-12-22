"""Top 10 du modèle contre la médiane de toute la cote (valorisée ou non) : part des dix premiers qui battent la médiane,
qui tombent dans le tiers des meilleurs ou des pires rendements à douze mois, comparée au hasard (50 % et 33,33 %).
Statistiques t de Newey et West (11 retards). Ajouté le 20/12/2026 (papier v22, section 4)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'calculs_papier'))
import numpy as np, pandas as pd, outils as O
v = O.pivot(O.charge('variantes_base/gordon_dernier_benef_courant.csv')); R = O.R
def fwd(m, t, h=12):
    ms = [m + i for i in range(1, h + 1)]
    if ms[-1] not in R.index: return np.nan
    r = R.reindex(ms)[t]; return (1 + r).prod() - 1 if r.notna().sum() == h else np.nan   # 22/12/2026 : douze rendements exigés, comme ailleurs dans le papier
def nw(x, L=11):
    x = x - x.mean(); n = len(x); g = [(x[l:] * x[:n - l]).sum() / n for l in range(L + 1)]
    return np.sqrt((g[0] + 2 * sum((1 - l / (L + 1)) * g[l] for l in range(1, L + 1))) / n)
rows = []
for m in O.MOIS:
    if m not in v.index: continue
    el = O.eligibles(v, m)
    if len(el) < 20: continue
    tous = pd.Series({t: fwd(m, t) for t in R.columns}).dropna()
    if len(tous) < 20: continue
    # 21/12/2026 : le top 10 et les dix derniers sont pris dans le classement complet de la date ; un titre sans rendement
    # à douze mois sort de la mesure sans changer le classement. Tiers par rang exact (et non par quantile interpolé).
    top = [t for t in el.index[:10] if t in tous.index]; bas = [t for t in el.index[-10:] if t in tous.index]
    fe = tous.reindex(el.index).dropna(); med = tous.median(); n = len(tous)
    bons = tous.rank(ascending=False, method='min') <= n / 3; mauvais = tous.rank(ascending=True, method='min') <= n / 3; bat = tous > med
    rows.append(dict(m=str(m), n_cote=n, n_classes=len(fe), haut_bat=bat[top].mean(), bas_bat=bat[bas].mean(),
                     haut_bons=bons[top].mean(), haut_mauvais=mauvais[top].mean(), non_classes_bat=bat.drop(fe.index).mean(),
                     # hasard exact du mois : part de toute la cote qui passe le même test (ex aequo compris)
                     h_bat=bat.mean(), h_bons=bons.mean(), h_mauvais=mauvais.mean()))
D = pd.DataFrame(rows); D.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'top10_contre_cote.csv'), index=False)
print('mois', len(D), D.m.iloc[0], '->', D.m.iloc[-1], '| cote médiane', int(D.n_cote.median()), '| classés médian', int(D.n_classes.median()))
for c, h in [('haut_bat', 'h_bat'), ('bas_bat', 'h_bat'), ('haut_bons', 'h_bons'), ('haut_mauvais', 'h_mauvais'), ('non_classes_bat', 'h_bat')]:
    x = (D[c] - D[h]).dropna().values; print(f'{c:16s} {100 * D[c].mean():6.2f} %  (hasard {100 * D[h].mean():.2f} %)  t={x.mean() / nw(x):5.2f}')
