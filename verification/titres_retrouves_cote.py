"""Titres retrouvés contre toute la cote (et non seulement les sociétés valorisées par le DDM)."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from base import *
from scipy.stats import hypergeom
Ra = pd.read_csv(rep / "moteur/rendements_mensuels.csv", index_col=0); Ra.index = pd.PeriodIndex(Ra.index, freq='M')
rows = []
for m in S.index:
    if m > pd.Period('2025-11', 'M'): continue
    f = Ra.loc[m + 1:m + 12]
    if len(f) < 12: continue
    oka = f.notna().all(); A = oka[oka].index            # toute la cote : 12 rendements connus
    okv = S.loc[m].notna() & oka.reindex(names).fillna(False)
    if okv.sum() <= 10: continue
    fut = (1 + f[A]).prod() - 1; best = set(fut.nlargest(10).index)
    top = set(S.loc[m].dropna().nlargest(10).index)   # 21/12/2026 : classement sur toutes les sociétés valorisées à la date
    rows.append(dict(m=m, Na=len(A), Nv=int(okv.sum()), communs=len(top & best), hasard=100 / len(A),
                     hors_ddm=len(best - set(S.loc[m][okv].index))))
H = pd.DataFrame(rows); H['mo'] = H.m.map(lambda p: p.month)
print('mois', len(H), '| cote moyenne', round(H.Na.mean(), 1), '(', H.Na.min(), '-', H.Na.max(), ') | valorisées', round(H.Nv.mean(), 1))
print('Gordon', round(H.communs.mean(), 2), '| hasard sur toute la cote', round(H.hasard.mean(), 2),
      '| meilleurs gagnants hors DDM', round(H.hors_ddm.mean(), 2))
p4 = np.array([hypergeom(N, 10, 10).sf(3) for N in H.Na])
print('au moins 4 : Gordon', int((H.communs >= 4).sum()), '| hasard attendu', round(p4.sum(), 1), '(', round(100 * p4.mean(), 2), '% des mois)')
print('répartition', H.communs.value_counts().sort_index().to_dict())
for mo in range(1, 13):
    d = H[H.mo == mo]; dist = np.array([1.0])
    for N in d.Na: dist = np.convolve(dist, hypergeom(N, 10, 10).pmf(np.arange(11)))
    print(f"{mo:2d} {len(d)} Gordon {d.communs.mean():.2f} hasard {d.hasard.mean():.2f} P {100*dist[int(d.communs.sum()):].sum():.2f} %")
H.to_csv('verification/titres_retrouves_cote.csv', index=False)
