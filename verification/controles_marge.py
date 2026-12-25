"""Contrôles du portefeuille avec marge : frais, calendriers, règles voisines, risque, sociétés retirées, bénéfice, dates, exécution, impact,
origine du gain, familles. Lancer depuis la racine, après portefeuille_marge.py."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portefeuille_marge import *
CH = {}; f2 = lambda x: round(float(x), 2)
def note(k, v): CH[k] = v; print(k, v, flush=True)
SIG = signaux(); W3, P3, T3 = marge(SIG); XM = W3.mean(0); U = simulate('univers'); D10 = simulate('principal'); A = achats(P3, SIG)
def cmp(w, u): p_ = pair(w, u); return [f2(100 * p_[0]), f2(100 * p_[1]), f2(100 * p_[2]), f2(p_[3])]
note('principal contre univers', cmp(XM, U)); note('principal contre dix premiers', cmp(XM, D10))
rf = G.groupby('m').rf.first().reindex(dates).to_numpy()
for n_, w in (("marge", XM), ('univers', U), ('dix premiers', D10)): r_ = returns(w); note('sharpe ' + n_, f2((r_ - (rf / 12)).mean() * 12 / (r_.std(ddof=1) * 12 ** .5)))
note('rotation %', f2(100 * T3.sum((0, 2)).sum() / 3 / 2 / (len(dates) / 12)))
note('sans frais', cmp(marge(SIG, frais=0)[0].mean(0), simulate('univers', fee=0)))
note('calendriers', {c: f2(100 * stats(marge(SIG, cals=(c,))[0].mean(0))[0]) for c in (0, 1, 2)})
for n_, kw in (('sans plafond', dict(plafond=1.)), ('marge 0', dict(seuil=0.)), ('marge 20', dict(seuil=.2))):
    w, q, _ = marge(SIG, **kw); b = bilan(w.mean(0)); note(n_, {**{k: f2(v) for k, v in b.items()}, 'poids_max': f2(100 * (q.sum(0) / np.r_[3., w.sum(0)[:-1]][:, None]).max()), 'achats': len(achats(q, SIG))})
# années
an = pd.DataFrame({'marge': returns(XM), 'univers': returns(U), 'dix': returns(D10)}, index=[str(m.year) for m in dates + 1]); an = 100 * ((1 + an).groupby(level=0).prod() - 1); an['ecart'] = an.marge - an.univers; print(an.round(2).to_string()); an.round(4).to_csv('verification/marge_annees.csv')
# concentration : contribution de chaque titre au gain (F gagnés, trois tranches)
gain = (P3 * np.nan_to_num(RM)[None]).sum((0, 1)); c_ = pd.Series(100 * gain / gain.sum(), index=N); c_ = c_[P3.sum((0, 1)) > 0].sort_values(ascending=False)
note('titres', len(c_)); note('cinq premiers %', [f2(c_.iloc[:5].sum()), c_.iloc[:5].round(2).to_dict()]); note('négatifs', c_[c_ < 0].round(2).to_dict()); note('dix premiers contributeurs %', f2(c_.iloc[:10].sum())); c_.round(4).to_csv('verification/marge_contributions.csv')
note('contribution par famille %', c_.groupby(FA).sum().round(2).to_dict())
# une société retirée à la fois, du portefeuille et de l'univers
rt = {}
for t in N:
    s_ = S.copy(); s_[t] = np.nan; w = marge(signaux(sans=[t]))[0].mean(0); rt[t] = cmp(w, simulate('univers', orders=rankings(s_)))
rt = pd.DataFrame(rt, index=['marge', 'univers', 'ecart', 't']).T.sort_values('ecart'); print(rt.iloc[[0, 1, 2, -3, -2, -1]]); note('retraits : écart positif', int((rt.ecart > 0).sum())); note('retraits : rendement min/max', [rt.marge.min(), rt.marge.idxmin(), rt.marge.max(), rt.marge.idxmax()]); rt.to_csv('verification/marge_retraits.csv')
C3 = ['SPHC', 'SOGC', 'PALC']; s_ = S.copy(); s_[C3] = np.nan; note('sans SAPH SOGB PALM', cmp(marge(signaux(sans=C3))[0].mean(0), simulate('univers', orders=rankings(s_)))); note('sans SEMC', cmp(marge(signaux(sans=['SEMC']))[0].mean(0), U))
# autre bénéfice, dates imputées (écart avec l'univers du même jeu de valorisations)
def autre(s_): return marge(signaux(s_)), simulate('univers', orders=rankings(s_.reindex(columns=S.columns)))
for n_, f_ in (('résultat net complet', 'gordon_dernier_benef.csv'), ('sans HAO', 'gordon_dernier_benef_sans_hao.csv')):
    q = pd.read_csv(V / f_).dropna(subset=['potentiel']); q['m'] = pd.PeriodIndex(q.mois, freq='M'); s_ = q.pivot(index='m', columns='ticker', values='potentiel'); s_ = s_[[t for t in s_ if t in N]]; m_, u_ = autre(s_); note(n_, [len(q), *cmp(m_[0].mean(0), U)])
im = pd.read_csv('verification/dates_imputees_anciens.csv'); im['m'] = pd.PeriodIndex(im.mois, freq='M')
for n_, c in (('sans 112 dates', im.dernier_impute), ('sans 346 dates', im.dernier_impute | im.ancien_impute)):
    s_ = S.copy()
    for a in im[c].itertuples(): s_.at[a.m, a.ticker] = np.nan
    m_, u_ = autre(s_); note(n_, [int(c.sum()), *cmp(m_[0].mean(0), u_)])
# exécution à la clôture de la séance suivante, puis sans les ordres tombant un jour sans échange
src = text[text.index('# J+1'):text.index('flow = {}')]; exec(src, globals())
note('séance suivante', cmp(marge(SIG, rr=late)[0].mean(0), simulate('univers', rr=late)))
dispo = volume.loc[boundary[:-1]].to_numpy() > 0; j1 = pd.read_csv('contre_calcul/j1_gel.csv', index_col=0)
note('séance suivante, jours sans échange', cmp(marge(SIG, rr=late, dispo=dispo)[0].mean(0), j1.univers.to_numpy()))
q = marge(SIG, rr=late)[2]; mk = np.array([(m.month % 3 == c) or i == 0 for c in range(3) for i, m in enumerate(dates)]).reshape(3, -1)[:, :, None] & (q > 1e-10); note('ordres sans échange', [int((mk & ~dispo[None]).sum()), int(mk.sum())])
# coût d'impact, même formule que l'annexe C.5
Y = pd.read_parquet(rep / 'hf_prix/data/boc_actions.parquet', columns=['date', 'symbole', 'valeur']); Y['date'] = pd.to_datetime(Y.date); vv = Y.pivot_table(index='date', columns='symbole', values='valeur', aggfunc='sum').fillna(0); adv = vv.rolling(63, min_periods=20).mean(); adv = adv.groupby(adv.index.to_period('M')).last().reindex(columns=N)
def impact(K, croit):
    def c(tr, m, x):
        l = adv.loc[m].to_numpy(); t_ = tr * K / 3 * (x if croit else 1)
        with np.errstate(divide='ignore', invalid='ignore'): z = np.minimum(np.exp(-3.589) * (t_ / l) ** .390, .30)
        return float((np.where((l > 0) & np.isfinite(z), z, .30) * tr).sum())
    return c
iv = pd.read_csv('calculs_papier/impact_v8.csv')
for a in iv.itertuples():
    if a.capital > 1: w = marge(SIG, cout=impact(a.capital, a.ordres == 'capital accumulé'))[0].mean(0); note(f'impact {a.capital / 1e6:.0f} M {a.ordres}', [f2(100 * stats(w)[0]), f2(100 * a.univers), f2(100 * (stats(w)[0] - a.univers))])
# d'où vient le gain de chaque vente : dividendes, valeur révisée, cours qui rejoint la valeur (en logarithme)
v_ = A[~A.en_cours].copy(); lg = np.log; v_['cours'] = lg(v_.cours_fin / v_.cours_achat); v_['div'] = lg(1 + v_.rendement) - v_.cours; v_['valeur'] = lg(v_.valeur_fin / v_.valeur_achat); v_['rapproche'] = v_.cours - v_.valeur
note('ventes sans valeur finale', int(v_.valeur.isna().sum())); d_ = v_.dropna(subset=['valeur'])
note('origine du gain, moyenne log %', {k: f2(100 * d_[k].mean()) for k in ('div', 'valeur', 'rapproche')}); note('total log', f2(100 * lg(1 + d_.rendement).mean())); gp = d_.rendement > 0
note('origine, ventes en gain', [int(gp.sum()), {k: f2(100 * d_[gp][k].mean()) for k in ('div', 'valeur', 'rapproche')}]); note('origine, ventes en perte', [int((~gp).sum()), {k: f2(100 * d_[~gp][k].mean()) for k in ('div', 'valeur', 'rapproche')}])
note('part des ventes où la valeur a baissé', f2(100 * (d_.valeur < 0).mean()))
# sort des achats
F_ = A[~A.en_cours]; note('sort', [int((F_.cours_fin >= F_.valeur_achat).sum()), int(((F_.cours_fin < F_.valeur_achat) & (F_.cours_fin > F_.cours_achat)).sum()), int((F_.cours_fin <= F_.cours_achat).sum()), int(A.en_cours.sum())])
b = pd.cut(A.mois, [0, 12, 24, 200]); med = [np.median((1 + R.loc[pd.Period(a, 'M') + 1:pd.Period(z, 'M')].dropna(axis=1)).prod() - 1) for a, z in zip(A.achat, A.fin)]; A['mediane'] = med
note('bat le titre médian %', f2(100 * (A.rendement > A.mediane).mean())); print(A.groupby(b, observed=True).agg(n=('rendement', 'size'), gain=('rendement', lambda s: (s > 0).sum()), median=('rendement', 'median'), cote=('mediane', 'median')).round(4)); print(A.groupby('famille').agg(n=('rendement', 'size'), gain=('rendement', lambda s: (s > 0).sum()), median=('rendement', 'median')).round(4))
note('ETI achetée', A[A.titre == 'ETIT'][['achat', 'fin', 'rendement']].values.tolist()); note('NTLC', A[A.titre == 'NTLC'][['achat', 'fin', 'rendement']].values.tolist()); print(A.sort_values('rendement')[['titre', 'achat', 'fin', 'mois', 'rendement']].iloc[[0, 1, 2, 3, -4, -3, -2, -1]])
# familles : poids et partage de l'avance, avant frais, depuis le premier achat
i0 = next(i for i in range(len(dates)) if P3[:, i].sum() > 0); wg, pg, _ = marge(SIG, frais=0); ug, sg, _ = simulate('univers', fee=0, detail=True)
wp = pg.sum(0) / np.r_[3., wg.sum(0)[:-1]][:, None]; wu = sg.sum(0); wu = wu / wu.sum(1, keepdims=True); note('premier achat', str(dates[i0])); note('poids moyens depuis le premier achat', {f: [f2(100 * wp[i0:, FA == f].sum(1).mean()), f2(100 * wu[i0:, FA == f].sum(1).mean())] for f in FA.unique()}); note('espèces', f2(100 * (1 - wp[i0:].sum(1)).mean()))
z = np.nan_to_num(RM); z0 = np.nan_to_num(r); a = pd.DataFrame({'p': (wp * z).sum(1), 'u': (wu * z0).sum(1)}); eff = {}
for f in FA.unique():
    m = (FA == f).to_numpy(); a1, a2 = wp[:, m].sum(1), wu[:, m].sum(1); r1 = np.divide((wp[:, m] * z[:, m]).sum(1), a1, out=np.zeros(len(a1)), where=a1 > 0); r2 = np.divide((wu[:, m] * z0[:, m]).sum(1), a2, out=np.zeros(len(a1)), where=a2 > 0); eff[f] = ((a1 - a2) * r2, a1 * (r1 - r2))
po = sum(e[0] for e in eff.values()); ti = sum(e[1] for e in eff.values()); assert np.allclose(po + ti, a.p - a.u); L1 = lambda x: 100 * 12 * x[i0:].mean()
note('écart mensuel moyen annualisé depuis le premier achat, avant frais', dict(total=f2(L1((a.p - a.u).to_numpy())), poids_et_especes=f2(L1(po)), titres=f2(L1(ti)), t_titres=f2(nw(ti[i0:], 3)), par_famille={f: f2(L1(e[1])) for f, e in eff.items()}))
# les dix meilleurs rendements de chaque mois
co = pd.read_csv(rep / 'moteur/rendements_mensuels.csv', index_col=0); et = dict.fromkeys(('détenu', 'valorisé non détenu', 'non valorisé'), 0.)
for i, m in enumerate(dates):
    o = co.loc[str(m + 1)].dropna(); l = o.nlargest(10).min(); pt = (10 - (o > l).sum()) / (o == l).sum()
    for t, y in o[o >= l].items(): et['non valorisé' if t not in N or np.isnan(SIG[0][i, N.index(t)]) else 'détenu' if P3[:, i, N.index(t)].sum() > 0 else 'valorisé non détenu'] += 1 if y > l else pt
note('dix meilleurs du mois', {k: f2(v) for k, v in et.items()}); json.dump(CH, open('verification/controles_marge.json', 'w'), ensure_ascii=False, indent=1, default=str)
