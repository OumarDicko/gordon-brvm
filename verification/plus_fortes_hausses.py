"""Plus fortes hausses (annexe F)."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from base import *
_, sp, _ = simulate('principal', detail=True)   # poids de début de mois, tranche 0 = mars, juin, septembre, décembre
held = sp[0] > 0                                  # mois i : rendement du mois dates[i]+1
mois_ret = dates[:held.shape[0]] + 1
cnt = {'toute l\'année': 0, 'une partie': 0, 'non valorisée': 0, 'non échangée': 0, 'top 15': 0, 'au-delà': 0}; det = []
for Y in range(2015, 2027):
    ms = [m for m in R.index if m.year == Y and mois_ret[0] <= m <= mois_ret[-1]]   # 2015 : à partir du premier mois détenu
    reb = [i for i, m in enumerate(dates[:held.shape[0]]) if m.month in (3, 6, 9, 12) and (m.year == Y or (m.year == Y - 1 and m.month == 12))]
    univ = set().union(*[set(names[L[i]]) for i in reb])   # titres éligibles à un rééquilibrage de l'année (ou de décembre précédent)
    tot = (1 + R.loc[ms].fillna(0)).prod() - 1
    top5 = tot[tot.index.isin(univ)].nlargest(5).index
    d0 = max([d for d in dates if d <= pd.Period(f'{Y-1}-12', 'M')], default=dates[0])   # dernier rééquilibrage avant l'année (premier mois en 2015)
    for t in top5:
        j = list(names).index(t); h = sum(held[list(mois_ret).index(m), j] for m in ms if m in list(mois_ret))
        if h == len(ms): c = "toute l'année"
        elif h > 0: c = 'une partie'
        else:
            el = L[list(dates).index(d0)] if d0 in list(dates) else None   # dernier rééquilibrage avant l'année : décembre
            if el is None or t not in set(names[el]): c = 'non échangée' if pd.notna(S.loc[d0].get(t, np.nan)) else 'non valorisée'   # valorisée mais moins de cinq séances (21/12/2026)
            else: c = 'top 15' if list(names[el]).index(t) + 1 <= 15 else 'au-delà'
        cnt[c] += 1; det.append((Y, t, round(100 * tot[t], 2), int(h), c))
print(cnt, sum(cnt.values()))
pd.DataFrame(det, columns=['annee', 'ticker', 'hausse', 'mois_detenus', 'cas']).to_csv('verification/plus_fortes_hausses.csv', index=False)
print(pd.DataFrame(det).tail(6).to_string())
