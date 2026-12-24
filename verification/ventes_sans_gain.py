"""Pourquoi certaines ventes se font sans gain (sections 5 et 8) : ce qui a fait changer la valeur entre l'achat et la vente,
bénéfice, part distribuée ou risque ; et ce que devient le mois suivant le cinquième des titres jugés les plus chers."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portefeuille_marge import *
A = pd.read_csv('verification/achats_marge.csv'); g_ = G.assign(mm=G.mois.astype(str)).set_index(['mm', 'ticker'])
for f_ in pd.read_csv(rep / 'hf_div/frac/ajustements.csv').itertuples():
    k = (g_.index.get_level_values(1) == f_.ticker) & (g_.index.get_level_values(0) < f_.date_effet[:7]); g_.loc[k, 'eps'] /= f_.facteur
v = A[~A.en_cours].copy(); L_ = []
for a in v.itertuples():
    x, y = g_.loc[(a.achat, a.titre)], g_.loc[(a.fin, a.titre)]
    L_.append(dict(benefice=np.log(y.eps / x.eps), distribution=np.log(y.payout / x.payout), risque=-np.log((y.ke - y.rf) / (x.ke - x.rf)) + np.log((1 + y.rf) / (1 + x.rf))))
d = pd.concat([v.reset_index(drop=True), pd.DataFrame(L_)], axis=1); d['dv'] = np.log(d.valeur_fin / d.valeur_achat); assert np.allclose(d[['benefice', 'distribution', 'risque']].sum(axis=1), d.dv, atol=1e-6)
d['cause'] = d[['benefice', 'distribution', 'risque']].idxmin(axis=1); d['sort'] = np.select([d.cours_fin >= d.valeur_achat, d.cours_fin > d.cours_achat], ['valeur atteinte', 'hausse sous la valeur'], 'stable ou baisse')
print('valeur baissée', (d.dv < 0).sum(), 'sur', len(d)); print(d.groupby('sort').apply(lambda z: pd.Series(dict(n=len(z), valeur_baisse=(z.dv < 0).sum(), benefice_baisse=(z.benefice < 0).sum(), dv_median=100 * (np.exp(z.dv.median()) - 1), ben_median=100 * (np.exp(z.benefice.median()) - 1))), include_groups=False).round(2))
k = d[d.sort == 'stable ou baisse']; print('causes, stable ou baisse', k.cause.value_counts().to_dict()); print(k[['titre', 'achat', 'fin', 'rendement', 'dv', 'benefice', 'distribution', 'risque', 'cause']].round(2).to_string())
d.to_csv('verification/ventes_marge.csv', index=False)
# le mois suivant, par cinquième du classement
b = pd.read_csv('verification/bas_du_classement_groupes.csv') if os.path.exists('verification/bas_du_classement_groupes.csv') else None; print(None if b is None else b.head(3))
co = pd.read_csv(rep / 'moteur/rendements_mensuels.csv', index_col=0); rows = []
for m in dates:
    r_ = co.loc[str(m + 1)].dropna(); lo = r_.rank(method='min') <= len(r_) / 3; hi = r_.rank(ascending=False, method='min') <= len(r_) / 3
    e = pd.Series([t for t in S.loc[m].where(sessions.loc[m] >= 5).dropna().sort_values(ascending=False).index if t in r_.index]); q = np.floor(np.arange(len(e)) * 5 / len(e)).astype(int)
    for i in range(5): t = e[q == i]; rows.append(dict(m=m, g=i + 1, mal=lo[t].mean(), bon=hi[t].mean(), cote=lo.mean(), coteb=hi.mean(), r=r_[t].mean()))
z = pd.DataFrame(rows); print((100 * z.groupby('g')[['mal', 'bon', 'cote', 'coteb', 'r']].mean()).round(2)); print({i: (round(nw((x.mal - x.cote).to_numpy(), 3), 2), round(nw((x.bon - x.coteb).to_numpy(), 3), 2)) for i, x in z.groupby('g')}); z.to_csv('verification/cinquiemes_mois_suivant.csv', index=False)
# test du mois suivant sans une société, puis sans une année
def test(sans=(), annee=None):
    o = []
    for m in dates:
        if str(m.year) == annee: continue
        r_ = co.loc[str(m + 1)].dropna(); lo = r_.rank(method='min') <= len(r_) / 3; t = [t for t in S.loc[m].where(sessions.loc[m] >= 5).dropna().sort_values(ascending=False).index if t not in sans][:10]; t = [x for x in t if x in r_.index]; o.append(lo[t].mean() - lo.mean())
    return 100 * np.mean(o), nw(np.array(o), 3)
print('tous', test()); R1 = pd.DataFrame({t: test([t]) for t in N}, index=['ecart', 't']).T.sort_values('t'); print(R1.iloc[[0, -2, -1]]); print({y: tuple(np.round(test(annee=str(y)), 2)) for y in range(2015, 2027)})
