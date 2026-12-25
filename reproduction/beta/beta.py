"""Bêtas mensuels du papier Gordon, refaits sur la base propre (règles d'Oumar du 16/12/2026, registre « Bêtas recalculés sur la base propre ») :
- banques : bêta endetté du secteur de Damodaran, tel quel ;
- autres sociétés : bêta désendetté du secteur (corrigé de la trésorerie), réendetté au taux légal d'IS du pays :
  bêta = bêta_u × (1 + (1 − IS) × D / E), D = dernière dette financière publiée à la date (base propre), E = capitalisation à la date ;
- régression sur 5 ans contre le BRVM Composite (au moins 24 mois) quand le secteur ne s'applique pas (Servair, SMB, Sicor) ou sans dette connue ;
- plus de médiane des autres titres : sans secteur ni 24 mois de cours, pas de bêta (donc pas de valorisation).
Dette : SYSCOHADA = emprunts DA + location DB + trésorerie passif DT (sinon DQ + DR + DS) ; bilan résumé sans détail : total des dettes
financières imprimé, moins les provisions (imprimées, sinon dernier montant publié) ; IFRS = DA + DB + I_EMP_C + I_LOC_C + DR. Un document détaillé du même exercice
passe avant un résumé ; consolidé avant social ; à défaut, le dernier publié."""
import sys, re, numpy as np, pandas as pd
from pathlib import Path as _P; R = str(_P(__file__).resolve().parent.parent.parent); sys.path.insert(0, R + '/reproduction/beta'); sys.path.insert(0, R)
import os; os.environ['BRVM_DDM'] = R
import commun as C
from brvm_ddm import references as REF
P = pd.read_excel(R + '/donnees/donnees_papier.xlsx', sheet_name='dettes_bilan')   # lignes de dettes de la base propre b427 (outils/dettes_et_credits.py), 23/12/2026
P = P[P.etat == 'bilan'].copy(); P['code'] = P.code_harmonise.astype(str); P['base'] = P.code.str.replace(r'\.\d+$', '', regex=True)
CPD = pd.read_excel(R + '/donnees/donnees_papier.xlsx', sheet_name='comptes_par_document'); CPD['date_publication'] = pd.to_datetime(CPD.date_publication)
SANS_SECTEUR = {'ABJC', 'SMBC', 'SICC'}
IS = {'ci': 0.25, 'sn': 0.30, 'bf': 0.275, 'bj': 0.30}
def taux_is(t): return 0.30 if t == 'ORAC' else IS[REF.pays(t).lower()]
print('1/4 dette par document', flush=True)
def somme(g, codes):
    x = g[g.base.isin(codes) & ~g.copie_dans_document.fillna(False).astype(bool)].drop_duplicates(['code', 'couverture'])   # deux lignes d'emprunts d'un même bilan portent le même code (DA et DA.2) : on les additionne ; un montant imprimé deux fois a la même couverture (23/12/2026)
    return x.valeur_fcfa.abs().sum() if len(x) else None
def etat_complet(g):
    """Le bilan complet passe avant un tableau résumé du même document (même règle que brvm_ddm/fondamentaux.py) : tableau numéro 20 et plus,
    ou « résumé du rapport ». Rend les lignes à lire et True si le document n'a qu'un résumé (23/12/2026)."""
    r = (pd.to_numeric(g.tableau, errors='coerce').fillna(0) >= 20) | g.type_tableau.eq('résumé du rapport')
    g, seul = (g, True) if r.all() else (g[~r], False)
    # un seul bilan : si le document en imprime deux (Tractafric 2013, détaillé puis résumé), celui qui détaille le plus la dette (24/12/2026)
    x = g[g.base.isin(['DA', 'DB', 'DT', 'DQ', 'DR', 'DS', 'I_EMP_C', 'I_LOC_C', 'I_LOC']) & ~g.copie_dans_document.fillna(False).astype(bool)]
    n = pd.to_numeric(x.tableau, errors='coerce').fillna(0).value_counts()
    if len(n): g = g[(g.base != 'DC') | (pd.to_numeric(g.tableau, errors='coerce').fillna(0) == min(n[n == n.max()].index))]
    if len(n) > 1: g = g[pd.to_numeric(g.tableau, errors='coerce').fillna(0) == min(n[n == n.max()].index)]
    return g, seul
RESUME = {}
DIVERSES = True   # False : bilans détaillés sans les dettes financières diverses (essai du 24/12/2026)
EMP = {}   # part « dettes financières » de la dette, hors trésorerie passif
DET = {}   # une dette par document, périmètre et norme : un document peut imprimer un bilan SYSCOHADA et un bilan IFRS (Sodeci 2024), qu'on n'additionne pas (23/12/2026)
for (d, per, nor), g in P.groupby(['document', 'perimetre', 'norme']):
    g, RESUME[(d, per, nor)] = etat_complet(g)
    if str(g.norme.iloc[0]).startswith('PCB') or REF.est_banque(g.ticker.iloc[0]) if g.ticker.iloc[0] in REF.SOCIETES else True: continue
    if g.norme.iloc[0] == 'IFRS':
        v = somme(g, ['DA', 'DB', 'I_EMP_C', 'I_LOC_C', 'I_LOC', 'DR']); DET[(d, per, nor)] = (v, 'détaillé' if v is not None else None); continue
    # plan SYSCOHADA de 1998 : « dettes financières diverses » (DC) est une dette financière, comptée dans les totaux des bilans résumés et réunie
    # aux emprunts (DA) par le plan révisé ; on la compte aussi dans les bilans détaillés, jamais une ligne de provisions (24/12/2026)
    div = g[(g.base == 'DC') & ~g.libelle_imprime.fillna('').str.contains('provis', case=False)] if str(g.norme.iloc[0]) == 'SYSCOHADA 1998' and DIVERSES else g.iloc[:0]
    g = pd.concat([g[g.base != 'DC'], div.assign(base='DA'), g[(g.base == 'DC') & ~g.index.isin(div.index)]])
    emp = somme(g, ['DA', 'DB', 'I_EMP_C', 'I_LOC_C', 'I_LOC']); tre = somme(g, ['DT']) if (g.base == 'DT').any() else somme(g, ['DQ', 'DR', 'DS']); src = 'détaillé'
    if emp is None:
        # total des dettes financières d'un bilan résumé : DD en SYSCOHADA révisé (DD = DA + DB + DC, DF = ressources stables) ;
        # DF en SYSCOHADA 1998 (DD y est la ligne des provisions financières pour risques et charges) — 20/12/2026, contrôle des libellés
        v98 = str(g.norme.iloc[0]) == 'SYSCOHADA 1998'
        TOT, PROV = (['DF', 'DF_G01', 'DA_G01', 'DA_G02'], 'DD') if v98 else (['DD', 'DD_G01', 'DD_G03', 'DA_G01', 'DA_G02'], 'DC')
        tot = g[g.base.isin(TOT)]
        tot = tot.assign(_k=tot.base.map(TOT.index)).sort_values('_k')
        if len(tot):
            r = tot.iloc[0]; emp = abs(r.valeur_fcfa); cov = [x.split('.')[0] for x in str(r.couverture).split('+')]
            prov = somme(g, [PROV]) if PROV in cov else None
            if prov: emp -= prov
            src = 'résumé (dettes financières imprimées' + (', provisions retirées)' if prov else ')')
    if emp is None and tre is None: DET[(d, per, nor)] = (None, None); continue
    EMP[(d, per, nor)] = emp or 0
    DET[(d, per, nor)] = ((emp or 0) + (tre or 0), src)
# Provisions comprises dans un total imprimé (24/12/2026) : un bilan résumé réunit les emprunts et les provisions pour risques et charges sous « dettes financières ».
# On retire le dernier montant de provisions déjà publié par la société (comptes sociaux SYSCOHADA), sans dépasser le total. Un rapport sans date propre
# est utilisable à la première publication d'un exercice suivant : il est alors forcément paru.
def _provisions():
    q = P[P.norme.astype(str).str.startswith('SYSCOHADA') & P.perimetre.eq('social') & ~P.copie_dans_document.fillna(False).astype(bool)]
    ligne = np.where(q.norme.eq('SYSCOHADA 1998'), 'DD', 'DC'); q = q[(q.base == ligne) & q.libelle_imprime.fillna('').str.contains('rovis', case=False)]
    q = q.assign(prov=q.valeur_fcfa.abs()).groupby(['ticker', 'exercice', 'document', 'norme']).prov.max().reset_index()
    d = CPD[CPD.perimetre == 'social'].drop_duplicates(['document', 'norme']).set_index(['document', 'norme']).date_publication
    lues = pd.read_csv(R + '/reproduction/beta/provisions_lues.csv'); q = pd.concat([q, lues[['ticker', 'exercice', 'document', 'norme', 'prov']]], ignore_index=True)   # montants lus dans le texte d'un rapport
    q['connu'] = [d.get((r.document, r.norme), pd.NaT) for r in q.itertuples()]
    for i in q.index[q.connu.isna()]:
        x = CPD[(CPD.ticker == q.ticker[i]) & (CPD.exercice > q.exercice[i])].date_publication.dropna()
        q.loc[i, 'connu'] = x.min() if len(x) else pd.NaT
    return q.dropna(subset=['connu']).sort_values(['exercice', 'connu'])
PROV = _provisions()
def provisions(t, m):
    q = PROV[(PROV.ticker == t) & (PROV.connu <= m)]
    if not len(q): q = PROV[PROV.ticker == t].iloc[:1]   # avant le premier montant publié : ce premier montant de la société
    return float(q.prov.iloc[-1]) if len(q) else None
print('   documents avec dette :', sum(v[0] is not None for v in DET.values()), flush=True)
def dette(t, m):
    c = CPD[(CPD.ticker == t) & (CPD.date_publication <= m)]
    if not len(c): return None, None, None
    # un résultat publié sans bilan ne donne pas de dette : on garde celle du dernier exercice où elle est connue (24/12/2026 ; avant : régression sur 5 ans)
    connus = [e for e in sorted(c.exercice.unique(), reverse=True) if any(DET.get((r.document, r.perimetre, r.norme), (None, None))[0] is not None for r in c[c.exercice == e].itertuples())]
    if not connus: return None, None, None
    ex = connus[0]; c = c[c.exercice == ex].copy()
    c['dette'] = [DET.get((r.document, r.perimetre, r.norme), (None, None))[0] for r in c.itertuples()]
    c['src'] = [DET.get((r.document, r.perimetre, r.norme), (None, None))[1] for r in c.itertuples()]
    c = c[c.dette.notna()]
    if not len(c): return None, ex, None
    c['k'] = [(r.perimetre == 'consolidé', not RESUME.get((r.document, r.perimetre, r.norme), True), r.src == 'détaillé', r.date_publication, r.norme != 'IFRS', r.document) for r in c.itertuples()]
    r = c.sort_values('k').iloc[-1]; montant = float(r.dette)
    if r.src == 'résumé (dettes financières imprimées)':
        pv = provisions(t, m); emp = EMP.get((r.document, r.perimetre, r.norme), 0)
        if pv is not None: return montant - min(pv, emp), ex, f"{r.document} ({r.perimetre}, {r.norme}, résumé, {min(pv, emp) / 1e6:.0f} M de provisions retirés)"
    return montant, ex, f"{r.document} ({r.perimetre}, {r.norme}, {r.src})"
print('2/4 cours mensuels et régressions', flush=True)
IX = pd.read_csv(R + '/reproduction/beta/brvm_composite_mensuel.csv'); IX['m'] = pd.PeriodIndex(IX.m, freq='M'); IX = IX.set_index('m').brvm_composite
RIX = IX.pct_change()
def rendements(t):
    s = C.PX[C.PX.symbole == t].set_index('date').cloture
    if not len(s): return pd.Series(dtype=float)
    mm = s.groupby(s.index.to_period('M')).last(); cap = pd.Series({p: mm[p] * (C.actions(t, p.to_timestamp(how='end')) if t in C.SH26 else 1.0) for p in mm.index})   # Movis : pas de nombre d'actions, cours seul
    return cap.sort_index().pct_change()
RT = {}
def regression(t, mois):
    if t not in RT: RT[t] = rendements(t)
    r = RT[t]; per = pd.Period(mois, 'M'); w = [p for p in r.index if per - 60 <= p < per]
    x = pd.concat([r.reindex(w), RIX.reindex(w)], axis=1).dropna()
    if len(x) < 24: return None, len(x)
    a, b = x.iloc[:, 0].values, x.iloc[:, 1].values; return float(np.cov(a, b)[0, 1] / np.var(b, ddof=1)), len(x)
# 20/12/2026 : toutes les régressions sont recalculées ; la grille est chaque société des références, chaque mois de mai 2014 à novembre 2026
MOIS = [str(p) for p in pd.period_range('2015-01', '2026-11', freq='M')]   # 21/12/2026 : le test commence en janvier 2015 (primes pays)
print('3/4 bêtas mensuels', flush=True)
out = []; tick = sorted(REF.SOCIETES)
for i, t in enumerate(tick):
    for mois in MOIS:
        d = pd.Period(mois, 'M').end_time.normalize()   # fin du mois, comme la valorisation : comptes publiés, cours, actions et édition Damodaran connus à cette date (20/12/2026 ; avant : début du mois)
        ind, mode = C.MAP.get(t, (None, None)); rec = dict(ticker=t, mois=mois)   # Movis (SVOC) : hors des références, régression
        if mode == 'FINANCIAL_LEVERED_DIRECT':
            bb, y = C.beta_sect(ind, d)
            if bb: rec.update(beta_final=bb[0], source_beta='sectoriel Damodaran (banque, endetté)', edition=y)
        elif mode and t not in SANS_SECTEUR and (D := dette(t, d))[0] is not None:
            bb, y = C.beta_sect(ind, d); px, _ = C.cours(t, d)
            E = px * C.actions(t, d) if px and bb else None
            if E:
                bl, bu = bb
                tau = taux_is(t); b = bu * (1 + (1 - tau) * D[0] / E)
                rec.update(beta_final=b, source_beta='sectoriel Damodaran réendetté', edition=y, beta_u=bu, dette=D[0], capitalisation=E, taux_is=tau, exercice_dette=D[1], document_dette=D[2])
        if 'beta_final' not in rec:
            b, n = regression(t, mois)
            rec.update(beta_final=b, source_beta='mensuel 5 ans' if b is not None else 'pas de bêta (moins de 24 mois de cours)', n_mois=n)
        rec['beta_final_borne'] = None if rec['beta_final'] is None else max(0.2, rec['beta_final'])
        out.append(rec)
    if (i + 1) % 8 == 0: print(f'   {i + 1}/{len(tick)} titres', flush=True)
N = pd.DataFrame(out); N.to_csv(R + '/reproduction/beta/beta_final_mensuel.csv', index=False)
print('4/4 sources des bêtas', flush=True)
print(N.source_beta.value_counts().to_string())
