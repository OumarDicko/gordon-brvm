"""Portefeuille avec marge (section 5). Chaque mois : vente quand le cours a rejoint la valeur, achat des nouveaux titres à plus de 10 % de potentiel
avec les espèces disponibles. Chaque trimestre : ces titres sont remis à parts égales. 10 % au plus par titre à l'achat, reste en espèces.
Trois tranches, rééquilibrées à des mois différents. Lancer depuis la racine."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
MARGE, PLAFOND, FRAIS = .10, .10, .0126
N = list(names); FA = pd.Series(fam, index=N)
# Crown Siem (SEMC) n'est plus cotée de juillet 2024 à décembre 2025 : dernier cours connu maintenu, puis reprise à 1 590 F
rm = R.loc[dates + 1].copy(); g = (rm.index >= pd.Period('2024-07', 'M')) & (rm.index <= pd.Period('2026-01', 'M'))
assert rm.loc[g, 'SEMC'].isna().all(); rm.loc[g, 'SEMC'] = 0.; rm.loc[pd.Period('2026-01', 'M'), 'SEMC'] = 1590 / 700 - 1
RM = rm.to_numpy()

def signaux(s=S, sans=()):
    """potentiel de chaque titre et liste des titres éligibles, à chaque fin de mois"""
    s = s.reindex(index=dates, columns=N).copy(); s[[t for t in sans]] = np.nan
    return s.to_numpy(), (s.notna() & (sessions.loc[dates] >= 5)).to_numpy()

def marge(sig=None, rr=None, frais=FRAIS, seuil=MARGE, plafond=PLAFOND, cals=(0, 1, 2), cout=None, dispo=None, mois=dates):
    """richesse, poids agrégés de chaque mois (avant rendement), échanges de chaque tranche"""
    v, el = signaux() if sig is None else sig; rr = RM if rr is None else rr
    W, P, T = [], [], []
    for cal in cals:
        w = np.zeros(len(N)); x = 1.; a, b, c = [], [], []
        for i, m in enumerate(mois):
            revision = i == 0 or m.month % 3 == cal   # chaque trimestre, les titres au-dessus de la marge sont remis à parts égales
            libre = np.ones(len(N), bool) if dispo is None else dispo[i]
            vente = (w > 0) & (v[i] <= 0) & libre; cible = np.where(vente, 0., w)
            achat = el[i] & (v[i] > seuil) & libre
            if not revision: achat &= cible <= 1e-12   # entre deux révisions : seulement les nouveaux titres, avec les espèces disponibles
            cible[achat] = 0.
            if achat.any():
                q = min(plafond, (1 - cible.sum()) / achat.sum()); cible[achat] = q if q > 1e-9 else 0.
            tr = np.abs(cible - w); w = cible
            k = frais * tr.sum() + (0 if cout is None else cout(tr, m, x))
            b.append(w * x); c.append(tr); z = np.nan_to_num(rr[i]); g = w @ z
            x *= (1 - k) * (1 + g); a.append(x); w = w * (1 + z) / (1 + g)
        W.append(a); P.append(b); T.append(c)
    return np.array(W), np.array(P), np.array(T)

def bilan(x):
    s = stats(x); r_ = returns(x); return dict(valeur=100 * x[-1], rendement=100 * s[0], volatilite=100 * s[1], perte=100 * s[2])

def achats(P_, sig):
    """un achat par passage dans le portefeuille, toutes tranches réunies ; cours ajustés des opérations sur le capital"""
    v = sig[0]; q = P_.sum(0) > 1e-12; px = PX; L_ = []
    for j, t in enumerate(N):
        d = None
        for i in range(len(dates) + 1):
            la = i < len(dates) and q[i, j]
            if la and d is None: d = i
            if not la and d is not None:
                fin = i if i < len(dates) else len(dates)
                L_.append(dict(titre=t, famille=FA[t], achat=str(dates[d]), fin=str(dates[0] + fin), mois=fin - d, en_cours=i == len(dates),
                               cours_achat=px[d, j], valeur_achat=px[d, j] * (1 + v[d, j]), cours_fin=px[fin, j], valeur_fin=px[fin, j] * (1 + SX[fin, j]),
                               rendement=np.prod(1 + RM[d:fin, j]) - 1)); d = None
    return pd.DataFrame(L_)
_g = G.pivot(index='m', columns='ticker', values='cours').reindex(index=[*dates, dates[-1] + 1], columns=N)
for f_ in pd.read_csv(rep / 'hf_div/frac/ajustements.csv').itertuples():
    if f_.ticker in _g: _g.loc[_g.index < pd.Period(f_.date_effet[:7], 'M'), f_.ticker] /= f_.facteur
PX = _g.to_numpy(); SX = S.reindex(index=[*dates, dates[-1] + 1], columns=N).to_numpy()

if __name__ == '__main__':
    sig = signaux(); w3, p3, t3 = marge(sig); x = w3.mean(0); u = simulate('univers'); d10 = simulate('principal'); A = achats(p3, sig)
    print('marge', {k: round(a, 2) for k, a in bilan(x).items()}); print('univers', bilan(u)); print('dix premiers', bilan(d10))
    A.to_csv(out.parent / 'verification/achats_marge.csv', index=False)
    tot = p3.sum(0) / p3.sum(0).sum(1, keepdims=True) if False else p3.sum(0) / (np.r_[3., w3.sum(0)[:-1]][:, None])
    h = pd.DataFrame({'marge': x, 'univers': u, 'dix_premiers': d10, 'investi': tot.sum(1), 'titres': (tot > 1e-12).sum(1), 'poids_max': tot.max(1)}, index=dates + 1); h.index.name = 'mois'
    h.to_csv(out.parent / 'verification/marge_mensuel.csv'); print(h.tail(2)); print('écart', [round(a, 4) for a in pair(x, u)])
    print(len(A), 'achats', (A.rendement > 0).sum(), 'en gain, médiane', round(100 * A.rendement.median(), 2), '|', (~A.en_cours).sum(), 'ventes, durée médiane', A[~A.en_cours].mois.median())
