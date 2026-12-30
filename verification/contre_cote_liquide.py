"""Portefeuille avec marge contre la cote liquide (référence de la section 5, 30/12/2026) : tous les titres échangés au moins cinq séances
dans le mois, valorisés ou non, à parts égales, mêmes frais et mêmes calendriers. Rendement, risque, années, société retirée, coût d'impact,
exécution le lendemain, autres bénéfices et dates imputées. Le même calcul est d'abord refait sur l'univers éligible et doit retrouver
les chiffres déjà publiés. Lancer depuis la racine, après toute_la_cote.py, portefeuille_marge.py et controles_marge.py."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portefeuille_marge import *
CH = {}; f2 = lambda x: round(float(x), 2)
def note(k, v): CH[k] = v; print(k, v, flush=True)
def cmp(w, u): p_ = pair(w, u); return [f2(100 * p_[0]), f2(100 * p_[1]), f2(100 * p_[2]), f2(p_[3])]   # rendement, référence, écart, t (trois retards)

# --- la cote : tous les titres qui ont un rendement
Ra = monthly(rep / 'moteur/rendements_mensuels.csv'); T_ = Ra.columns; IX = T_.get_indexer(N); assert (IX >= 0).all()
Y = pd.read_parquet(rep / 'hf_prix/data/boc_actions.parquet', columns=['date', 'symbole', 'cloture', 'volume', 'valeur']); Y['date'] = pd.to_datetime(Y.date)
va = Y.pivot_table(index='date', columns='symbole', values='valeur', aggfunc='sum').fillna(0).rolling(63, min_periods=20).mean()   # valeur échangée moyenne par jour, trois mois
adv = va.groupby(va.index.to_period('M')).last().reindex(columns=T_)
Y = Y[Y.date <= '2026-11-27'].copy(); Y['m'] = Y.date.dt.to_period('M')
ses = Y[Y.volume.fillna(0) > 0].groupby(['m', 'symbole']).size().unstack().reindex(index=S.index, columns=T_).fillna(0)
COTE = [np.flatnonzero((ses.loc[m] >= 5).to_numpy()) for m in dates]; UNIV = [IX[l] for l in L]; rc = Ra.loc[dates + 1].to_numpy()

def egal(ordres, rr=rc, frais=FRAIS, cout=None, dispo=None, detail=False):
    """parts égales, trois tranches rééquilibrées chaque trimestre ; cout : coût d'impact ; dispo : titres échangés le jour de l'ordre"""
    W_, rot = [], 0.
    for cal in range(3):
        w = np.zeros(len(T_)); x = 1.; a = []
        for i, m in enumerate(dates):
            k = 0.
            if i == 0 or m.month % 3 == cal:
                libre = np.ones(len(T_), bool) if dispo is None else dispo[i]
                cible = np.where(libre, 0., w); o = ordres[i][libre[ordres[i]]]
                if len(o): cible[o] = (1 - cible.sum()) / len(o)
                tr = np.abs(cible - w); w = cible; rot += tr.sum() / 2; k = frais * tr.sum() + (0 if cout is None else cout(tr, m, x))
            z = rr[i]; assert np.isfinite(z[w > 0]).all() or rr is rc
            z = np.nan_to_num(z); g = w @ z; x *= (1 - k) * (1 + g); a.append(x); w = w * (1 + z) / (1 + g)
        W_.append(a)
    W_ = np.mean(W_, axis=0); return (W_, 100 * rot / 3 / (len(dates) / 12)) if detail else W_

# contrôles : mêmes chiffres que toute_la_cote.py et que l'univers du papier
C, rotC = egal(COTE, detail=True); U, rotU = egal(UNIV, detail=True); SIG = signaux(); XM = marge(SIG)[0].mean(0); D10 = simulate('principal')
np.testing.assert_allclose(stats(C), pd.read_csv('verification/cote_liquide.csv').iloc[0], atol=1e-9); np.testing.assert_allclose(U, simulate('univers'), atol=1e-12)
note('titres par mois', {'cote liquide': f2(np.mean([len(o) for o in COTE])), 'univers éligible': f2(np.mean([len(o) for o in UNIV]))})

# --- rendement et risque
note('100 F', {k: f2(100 * w[-1]) for k, w in (('marge', XM), ('cote', C), ('univers', U), ('dix premiers', D10))})
note('marge contre cote', cmp(XM, C)); note('dix premiers contre cote', cmp(D10, C)); note('univers contre cote', cmp(U, C))
rf = G.groupby('m').rf.first().reindex(dates).to_numpy()
def sharpe(w): r_ = returns(w); return f2((r_ - rf / 12).mean() * 12 / (r_.std(ddof=1) * 12 ** .5))
for k, w in (('marge', XM), ('cote', C), ('univers', U)): note('risque ' + k, dict(volatilite=f2(100 * stats(w)[1]), perte=f2(100 * stats(w)[2]), sharpe=sharpe(w)))
i0 = next(i for i in range(len(dates)) if marge(SIG)[1][:, i].sum() > 0); dd = lambda w: f2(100 * (w[i0 - 1:] / np.maximum.accumulate(w[i0 - 1:]) - 1).min())   # à partir du premier achat
note('perte maximale depuis le premier achat, ' + str(dates[i0]), {'marge': dd(XM), 'cote': dd(C), 'univers': dd(U)})
note('rotation %', {'cote': f2(rotC), 'univers': f2(rotU)})
note('sans frais', cmp(marge(SIG, frais=0)[0].mean(0), egal(COTE, frais=0)))
h = pd.DataFrame({'marge': XM, 'cote': C, 'univers': U, 'dix_premiers': D10}, index=dates + 1); h.index.name = 'mois'; h.to_csv('verification/contre_cote_mensuel.csv', float_format='%.12g')
an = pd.DataFrame({k: returns(h[k].to_numpy()) for k in h}, index=[m.year for m in dates + 1]); an = 100 * ((1 + an).groupby(level=0).prod() - 1); an['ecart'] = an.marge - an.cote
an.index.name = 'annee'; an.round(4).to_csv('verification/contre_cote_annees.csv'); print(an.round(2).to_string()); note('années devant la cote', int((an.ecart > 0).sum()))

# --- une société retirée à la fois, du portefeuille et de la cote
rt = {}
for j, t in enumerate(T_):
    w = marge(signaux(sans=[t]))[0].mean(0) if t in N else XM; rt[t] = cmp(w, egal([o[o != j] for o in COTE])) + [t in N]
rt = pd.DataFrame(rt, index=['marge', 'cote', 'ecart', 't', 'valorisee']).T; rt.to_csv('verification/contre_cote_retraits.csv'); v_ = rt[rt.valorisee.astype(bool)]
note('retraits, sociétés valorisées', dict(n=len(v_), devant=int((v_.ecart > 0).sum()), marge=[v_.marge.min(), v_.marge.max()], cote=[v_.cote.min(), v_.cote.max()], ecart=[v_.ecart.min(), v_.ecart.astype(float).idxmin(), v_.ecart.max(), v_.ecart.astype(float).idxmax()], t=[v_.t.min(), v_.t.max()]))
note('retraits, sociétés jamais valorisées', rt[~rt.valorisee.astype(bool)][['cote', 'ecart', 't']].T.to_dict())
C3 = ['SPHC', 'SOGC', 'PALC']; j3 = T_.get_indexer(C3); note('sans SAPH SOGB PALM', cmp(marge(signaux(sans=C3))[0].mean(0), egal([o[~np.isin(o, j3)] for o in COTE])))

# --- autres bénéfices et dates imputées : la cote liquide ne dépend pas des valorisations
for n_, f_ in (('résultat net complet', 'gordon_dernier_benef.csv'), ('sans HAO', 'gordon_dernier_benef_sans_hao.csv')):
    q = pd.read_csv(V / f_).dropna(subset=['potentiel']); q['m'] = pd.PeriodIndex(q.mois, freq='M'); s_ = q.pivot(index='m', columns='ticker', values='potentiel')
    note(n_, cmp(marge(signaux(s_[[t for t in s_ if t in N]]))[0].mean(0), C))
im = pd.read_csv('verification/dates_imputees_anciens.csv'); im['m'] = pd.PeriodIndex(im.mois, freq='M')
for n_, c in (('sans les dates imputées du dernier exercice', im.dernier_impute), ('sans toutes les dates imputées', im.dernier_impute | im.ancien_impute)):
    s_ = S.copy()
    for a in im[c].itertuples(): s_.at[a.m, a.ticker] = np.nan
    note(n_, [int(c.sum()), *cmp(marge(signaux(s_))[0].mean(0), C)])

# --- coût d'impact, même formule que l'annexe C.6
def impact(K, croit, liq):
    def c(tr, m, x):
        l = liq.loc[m].to_numpy(); q = tr * K / 3 * (x if croit else 1)
        with np.errstate(divide='ignore', invalid='ignore'): z = np.minimum(np.exp(-3.589) * (q / l) ** .390, .30)
        return float((np.where((l > 0) & np.isfinite(z), z, .30) * tr).sum())
    return c
iv = pd.read_csv('calculs_papier/impact_v8.csv'); lg = []
for a in iv[iv.capital > 1].itertuples():
    k = a.ordres == 'capital accumulé'; u_ = egal(UNIV, cout=impact(a.capital, k, adv)); np.testing.assert_allclose(stats(u_)[0], a.univers, atol=5e-5)   # même univers que calc_v8b.py
    w = marge(SIG, cout=impact(a.capital, k, adv[N]))[0].mean(0); lg.append((a.capital, a.ordres, *cmp(w, egal(COTE, cout=impact(a.capital, k, adv))), f2(100 * a.univers)))
lg = pd.DataFrame(lg, columns=['capital', 'ordres', 'marge', 'cote', 'ecart', 't', 'univers']); lg.to_csv('verification/contre_cote_impact.csv', index=False); print(lg.to_string())

# --- exécution à la clôture de la séance suivante, puis sans les ordres tombant un jour sans échange
exec(text[text.index('# J+1'):text.index('flow = {}')], globals())   # late, volume et boundary du contre-calcul, sociétés valorisées
Y['adj'] = Y.cloture.astype(float)
for a in pd.read_csv(rep / 'hf_div/frac/ajustements.csv').itertuples(): Y.loc[(Y.symbole == a.ticker) & (Y.date < a.date_effet), 'adj'] /= a.facteur
Ja = Y.pivot_table(index='date', columns='symbole', values='adj', aggfunc='last').reindex(index=J.index, columns=T_); Va = Y.pivot_table(index='date', columns='symbole', values='volume', aggfunc='sum').reindex_like(Ja).fillna(0)
hp = Ja.ffill().loc[boundary].to_numpy(); dvs = np.array([dv[(dv.ex > a) & (dv.ex <= b)].groupby('ticker').div_aj.sum().reindex(T_, fill_value=0) for a, b in zip(boundary, boundary[1:])])
lt = (hp[1:] + dvs) / hp[:-1] - 1; np.testing.assert_allclose(lt[:, IX], late, atol=1e-12)
np.testing.assert_allclose(egal(UNIV, rr=lt), simulate('univers', rr=late), atol=1e-12); note('séance suivante', cmp(marge(SIG, rr=late)[0].mean(0), egal(COTE, rr=lt)))
da = Va.loc[boundary[:-1]].to_numpy() > 0; np.testing.assert_allclose(egal(UNIV, rr=lt, dispo=da), pd.read_csv('contre_calcul/j1_gel.csv', index_col=0).univers, atol=1e-10)
note('séance suivante, jours sans échange', cmp(marge(SIG, rr=late, dispo=da[:, IX])[0].mean(0), egal(COTE, rr=lt, dispo=da)))
json.dump(CH, open('verification/contre_cote_liquide.json', 'w'), ensure_ascii=False, indent=1, default=str)
