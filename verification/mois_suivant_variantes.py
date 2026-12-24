"""Test du mois suivant (dix premiers titres, dernier tiers et médiane de la cote) avec d'autres valorisations : dates imputées, autre bénéfice, sans cycliques ; et face au seul univers éligible."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portefeuille_marge import *
co = pd.read_csv(rep / 'moteur/rendements_mensuels.csv', index_col=0)
def test(s, univers=None):
    a, b = [], []
    for m in dates:
        r_ = co.loc[str(m + 1)].dropna(); e = [t for t in s.loc[m].dropna().sort_values(ascending=False).index if sessions.at[m, t] >= 5 and t in r_.index]
        if univers: r_ = r_[e]
        lo = r_.rank(method='min') <= len(r_) / 3; ba = r_ > r_.median(); t = e[:10]; a.append((lo[t].mean(), lo.mean())); b.append((ba[t].mean(), ba.mean()))
    a, b = np.array(a), np.array(b); return [round(x, 2) for x in (100 * a[:, 0].mean(), 100 * a[:, 1].mean(), nw(a[:, 0] - a[:, 1], 3), 100 * b[:, 0].mean(), 100 * b[:, 1].mean(), nw(b[:, 0] - b[:, 1], 3))]
print('dernier tiers, référence, t | médiane, référence, t'); print('modèle principal', test(S)); print('face à l’univers éligible', test(S, True))
im = pd.read_csv('verification/dates_imputees_anciens.csv'); im['m'] = pd.PeriodIndex(im.mois, freq='M')
for n_, c in (('sans 112', im.dernier_impute), ('sans 346', im.dernier_impute | im.ancien_impute)):
    s_ = S.copy()
    for a in im[c].itertuples(): s_.at[a.m, a.ticker] = np.nan
    print(n_, test(s_))
s_ = S.copy(); s_[['SPHC', 'SOGC', 'PALC']] = np.nan; print('sans SAPH, SOGB, PALM', test(s_))
for n_, f_ in (('résultat net complet', 'gordon_dernier_benef.csv'), ('sans HAO', 'gordon_dernier_benef_sans_hao.csv')):
    q = pd.read_csv(V / f_).dropna(subset=['potentiel']); q['m'] = pd.PeriodIndex(q.mois, freq='M'); s_ = q.pivot(index='m', columns='ticker', values='potentiel'); print(n_, test(s_[[t for t in s_ if t in N]]))
