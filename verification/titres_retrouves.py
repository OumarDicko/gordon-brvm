"""Titres retrouvés, distance à la valeur initiale, plus fortes hausses (annexes B, D, F)."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from base import *
fr = lambda x: f"{100*x:.2f}"
Rm = R.copy()  # rendements mensuels totaux, index mois, colonnes = names
# --- A. titres retrouvés -------------------------------------------------------------------------------------------
rows = []
for m in S.index:
    if m > pd.Period('2025-11', 'M'): continue
    f = Rm.loc[m + 1:m + 12]
    if len(f) < 12: continue
    # 21/12/2026 : le classement porte sur toutes les sociétés valorisées à la date (rien sur l'avenir) ;
    # les meilleurs rendements se cherchent ensuite parmi celles qui ont douze rendements connus
    val = S.loc[m].dropna(); N = len(val)
    if N <= 10: continue
    ok = f[val.index].notna().all(); fut = (1 + f.loc[:, ok[ok].index]).prod() - 1
    top = set(val.nlargest(10).index); best = list(fut.nlargest(10).index)
    rk = val.rank(ascending=False)
    rows.append(dict(m=m, N=N, communs=len(top & set(best)), hasard=100 / N,
                     r11_15=sum(1 for b in best if b not in top and rk[b] <= 15), r16=sum(1 for b in best if rk[b] > 15)))
H = pd.DataFrame(rows); H['an'] = H.m.map(lambda p: p.year)
from outils_calcul import _nwvar
from scipy.stats import hypergeom
print('   au moins quatre : attendu au hasard', round(sum(hypergeom(int(n), 10, 10).sf(3) for n in H.N), 1))
_x = (H.communs - H.hasard).values; print('   t de Newey et West (11 retards) sur communs - hasard :', round(_x.mean() / np.sqrt(_nwvar(_x, 11) / len(_x)), 2))
print('A. mois', len(H), '| moyenne', round(H.communs.mean(), 2), 'hasard', round(H.hasard.mean(), 2), '| au moins 4 :', int((H.communs >= 4).sum()),
      '| places communes', int(H.communs.sum()), '/', 10 * len(H), '| manquées 11-15', int(H.r11_15.sum()), 'au-delà', int(H.r16.sum()))
y = H.groupby('an').agg(mois=('m', 'size'), obs=('communs', 'mean'), has=('hasard', 'mean'))
dec = H[H.m.map(lambda p: p.month == 12)].set_index('an').communs
y['decembre'] = dec; print(y.round(2).to_string())
s = H[H.an != 2016]; print('   sans 2016', round(s.communs.mean(), 2), round(s.hasard.mean(), 2), '| décembres', round(dec.mean(), 2), 'années au-dessus', int((y.obs > y.has).sum()), '/', len(y))
H.to_csv('verification/titres_retrouves.csv', index=False)
# --- B. distance à la valeur initiale ------------------------------------------------------------------------------
Pm = P.copy(); Pm.index = pd.PeriodIndex(Pm.index, freq='M') if not isinstance(Pm.index, pd.PeriodIndex) else Pm.index
Pm = Pm.ffill(limit=6)
_, sp, _ = simulate('principal', detail=True)
Vv = G.pivot(index='m', columns='ticker', values='valeur').reindex(columns=names); C0 = G.pivot(index='m', columns='ticker', values='cours').reindex(columns=names)
res = {}
for h in [3, 6, 12]:
    for nom in ['principal', 'univers']:
        n = k = n_dec = k_dec = 0
        for i, m in enumerate(dates[:len(r)]):
            if m + h > Pm.index[-1]: break
            cal = m.month % 3
            if nom == 'principal': idx = np.flatnonzero(sp[cal, i] > 0) if (i == 0 or True) else []
            else: idx = L[i]
            for j in idx:
                t = names[j]; V0 = Vv.at[m, t]; c0 = C0.at[m, t]
                if not (np.isfinite(V0) and V0 > 0 and np.isfinite(c0)): continue
                p0, p1 = Pm.at[m, t], Pm.at[m + h, t]
                if not (np.isfinite(p0) and np.isfinite(p1)): continue
                c1 = c0 * p1 / p0; ok = abs(np.log(c1 / V0)) < abs(np.log(c0 / V0))
                n += 1; k += ok
                if c0 < V0: n_dec += 1; k_dec += ok
        res[(nom, h)] = (k, n, k / n, k_dec / n_dec if n_dec else np.nan)
        print('B.', nom, h, 'mois :', k, '/', n, fr(k / n), '| décotés', fr(k_dec / n_dec))
pd.DataFrame([dict(portefeuille=a, horizon=b, rapproches=v[0], observations=v[1], part=v[2], part_decotes=v[3]) for (a, b), v in res.items()]).to_csv('verification/distance_valeur.csv', index=False)   # lu par papier/figures_texte.py (20/12/2026)
