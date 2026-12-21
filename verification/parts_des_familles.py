import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from base import *
for k in ['principal', 'strict', 'univers']:
    _, s, _ = simulate(k, detail=True); w = s.sum(0); w = w / w.sum(1, keepdims=True)
    print(k, {f: f"{100*w[:, fam == f].sum(1).mean():.2f}" for f in np.unique(fam)})
i = list(dates).index(pd.Period('2025-12', 'M')); el = L[i]; t = list(names[el]).index('ETIT') + 1
g = G[(G.ticker == 'ETIT') & (G.mois == '2025-12')].iloc[0]
print('ETIT déc. 2025 : rang', t, 'sur', len(el), '| part distribuée', round(100 * g.payout, 2), '| bénéfice/cours', round(100 * g.eps / g.cours, 2))
print('hausse ETIT 2026', round(100 * ((1 + R.loc[pd.Period('2026-01', 'M'):, 'ETIT']).prod() - 1), 2))
