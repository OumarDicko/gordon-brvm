"""Test du mois suivant sans une société (retirée du classement et de la cote) ou sans une année, t sans correction, et achats des dix premiers titres (annexes B.2, B.3 et C.2). Lancer depuis la racine."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portefeuille_marge import *
co = pd.read_csv(rep / 'moteur/rendements_mensuels.csv', index_col=0)
def ecart(sans=None):
    o = []
    for m in dates:
        r_ = co.loc[str(m + 1)].dropna().drop(sans or [], errors='ignore')
        e = [t for t in S.loc[m].dropna().sort_values(ascending=False).index if sessions.at[m, t] >= 5 and t != sans][:10]
        lo = r_.rank(method='min') <= len(r_) / 3; o.append(lo[[t for t in e if t in r_.index]].mean() - lo.mean())
    return pd.Series(o, index=dates)
q = {t: ecart(t) for t in N}; q = pd.DataFrame({t: (100 * x.mean(), nw(x, 3)) for t, x in q.items()}, index=['ecart', 't']).T.sort_values('t')
print(q.iloc[[0, 1, -2, -1]].round(2)); print(q.sort_values('ecart').iloc[[0, -1]].round(2)); q.round(4).to_csv('verification/mois_suivant_retraits.csv')
x = ecart(); a = {y: round(float(nw(x[x.index.year != y], 3)), 2) for y in range(2015, 2027)}; print('sans une année', a)
ic = []
for m in dates:
    if m + 12 > pd.Period('2026-11', 'M'): continue
    f = co.loc[str(m + 1):str(m + 12)]; ok = [t for t in S.loc[m].dropna().index if f[t].notna().all()]
    if len(ok) > 10: ic.append(S.loc[m, ok].rank().corr(((1 + f[ok]).prod() - 1).rank()))
print('corrélation à douze mois', len(ic), round(np.mean(ic), 4), 't sans correction', round(nw(np.array(ic), 0), 2), 'avec onze retards', round(nw(np.array(ic), 11), 2))
w, p, f = simulate('principal', detail=True); A = achats(p, signaux()); pot = np.array([S.at[pd.Period(b.achat, 'M'), b.titre] for b in A.itertuples()])
print('dix premiers :', len(A), 'achats, trop chers', (pot <= 0).sum(), 'dont avant octobre 2017', ((pot <= 0) & (A.achat < '2017-10').to_numpy()).sum())
