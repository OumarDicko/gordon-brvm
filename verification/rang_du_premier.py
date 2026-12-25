"""Que veut dire une corrélation de 0,13 ? Rang réel du titre classé premier (et des dix premiers) par Gordon."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from base import *
rows = []
for m in S.index:
    if m > pd.Period('2025-11', 'M'): continue
    f = R.loc[m + 1:m + 12]
    if len(f) < 12: continue
    # 21/12/2026 : classement sur toutes les sociétés valorisées à la date ; un titre classé sans douze rendements connus
    # n'a pas de rang réel et sort de la mesure, sans changer le rang des autres
    val = S.loc[m].dropna(); ok = f[val.index].notna().all(); N = int(ok.sum())
    if N <= 10: continue
    fut = (1 + f.loc[:, ok[ok].index]).prod() - 1
    rg = fut.rank(ascending=False)                       # 1 = meilleur rendement
    ordre = val.sort_values(ascending=False).index[:10]
    tous = (rg - 1) / (N - 1)   # hasard exact du mois, même règle (rangs moyens en cas d'ex aequo)
    for k, t in enumerate(ordre, 1):
        if t not in rg.index: continue
        rows.append(dict(m=m, N=N, rang_gordon=k, rang_reel=rg[t], pct=(rg[t] - 1) / (N - 1), h_moitie=(tous <= 0.5).mean(), h_quart=(tous >= 0.75).mean()))
D = pd.DataFrame(rows); p1 = D[D.rang_gordon == 1]
print('mois', p1.m.nunique(), 'N moyen', round(p1.N.mean(), 1))
f = lambda c: f"{100*c.mean():.2f} %"
print('classé 1er par Gordon :  vraiment 1er', f(p1.rang_reel == 1), '| hasard', f(1 / p1.N),
      '| dans les 5 premiers', f(p1.rang_reel <= 5), '| hasard', f(5 / p1.N),
      '| dans les 10 premiers', f(p1.rang_reel <= 10), '| hasard', f(10 / p1.N),
      '| dans la meilleure moitié', f(p1.pct <= 0.5), '| dans le dernier quart', f(p1.pct >= 0.75))
t10 = D
print('dix premiers : dans la meilleure moitié', f(t10.pct <= 0.5), '| dans les 10 meilleurs', f(t10.rang_reel <= 10), '| hasard', f(10 / t10.N),
      '| dernier quart', f(t10.pct >= 0.75))
# par rang Gordon : part dans la meilleure moitié
print((D.groupby('rang_gordon').pct.apply(lambda x: (x <= 0.5).mean()) * 100).round(1).to_dict())
D.to_csv('verification/rang_reel.csv', index=False)
print('hasard exact, même règle : meilleure moitié', f(D.drop_duplicates('m').h_moitie), '| dernier quart', f(D.drop_duplicates('m').h_quart))
