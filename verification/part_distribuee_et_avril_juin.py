"""Variations de la part distribuée d'une année à l'autre (section 7) ; avril contre juin (annexe F)."""
import pandas as pd, numpy as np
G = pd.read_csv('reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv')
G['m'] = pd.PeriodIndex(G.mois, freq='M')
fam = pd.read_csv('calculs_papier/familles_v8.csv', index_col=0).iloc[:, 0]
dv = pd.read_csv('reproduction/hf_div_corr/dividendes.csv').groupby(['ticker', 'exercice'])['div'].sum()
# bénéfice courant par action de chaque exercice : première valorisation qui utilise cet exercice
e = G.dropna(subset=['eps', 'exercice']).sort_values('m').groupby(['ticker', 'exercice']).first()
e['div'] = dv.reindex(e.index).fillna(0.0)
e = e[e.eps > 0]; e['d'] = (e['div'] / e.eps).clip(0, 1)
rows = []
for t, x in e.reset_index().groupby('ticker'):
    x = x.sort_values('exercice')
    for a, b in zip(x.itertuples(), x.iloc[1:].itertuples()):
        if b.exercice == a.exercice + 1: rows.append(dict(ticker=t, banque=fam.get(t) == 'banques et finance', saut=abs(b.d - a.d) > 0.20))
V = pd.DataFrame(rows)
print('variations > 20 points :', {('banques' if k else 'autres'): f"{100*v.saut.mean():.2f} % sur {len(v)}" for k, v in V.groupby('banque')})
# --- avril contre juin ---------------------------------------------------------------------------------------------
R = pd.read_csv('reproduction/moteur/rendements_mensuels.csv', index_col=0); R.index = pd.PeriodIndex(R.index, freq='M')
S = G.dropna(subset=['potentiel']).pivot(index='m', columns='ticker', values='potentiel')
EX = G.dropna(subset=['potentiel']).pivot(index='m', columns='ticker', values='exercice')
dd = pd.read_excel('donnees/donnees_papier.xlsx', sheet_name='comptes_par_document', parse_dates=['date_publication']).groupby(['ticker', 'exercice']).date_publication.min()   # première date connue, tous périmètres
fwd = lambda m: (1 + R.loc[m + 1:m + 12]).prod(min_count=12) - 1 if len(R.loc[m + 1:m + 12]) == 12 else None
out = {k: [] for k in ['avril_tot_tot', 'avril_tot_tard', 'avril_tot', 'juin_tot', 'avril_tard', 'juin_tard']}; n = {'tot': 0, 'tard': 0, 'tot_c': 0, 'tard_c': 0, 'neuf': 0}
for Y in range(2015, 2026):
    a, j = pd.Period(f'{Y}-04', 'M'), pd.Period(f'{Y}-06', 'M'); fa, fj = fwd(a), fwd(j)
    if fa is None or fj is None: continue
    grp = {}
    for t in S.columns:
        d = dd.get((t, Y - 1))
        if pd.isna(d): continue
        grp[t] = 'tot' if d <= pd.Timestamp(f'{Y}-04-30') else 'tard'
    for g in ['tot', 'tard']:
        ta = [t for t, x in grp.items() if x == g and np.isfinite(S.at[a, t]) and np.isfinite(fa.get(t, np.nan))]
        n[g] += len(ta)
        if len(ta) > 2: out['avril_tot_' + g].append(pd.Series(S.loc[a, ta]).rank().corr(fa[ta].rank()))
        tc = [t for t in ta if np.isfinite(S.at[j, t]) and np.isfinite(fj.get(t, np.nan))]
        n[g + '_c'] += len(tc)
        if g == 'tard': n['neuf'] += sum(EX.at[j, t] == Y - 1 for t in tc)
        if len(tc) > 2:
            out['avril_' + g].append(S.loc[a, tc].rank().corr(fa[tc].rank())); out['juin_' + g].append(S.loc[j, tc].rank().corr(fj[tc].rank()))
print('avril, tous les valorisés : publié', f"{np.mean(out['avril_tot_tot']):.2f}", 'après avril', f"{np.mean(out['avril_tot_tard']):.2f}", '| observations', n['tot'], n['tard'])
print('mêmes sociétés : publié avril', f"{np.mean(out['avril_tot']):.2f}", '-> juin', f"{np.mean(out['juin_tot']):.2f}", '| après avril : avril', f"{np.mean(out['avril_tard']):.2f}", '-> juin', f"{np.mean(out['juin_tard']):.2f}",
      '| observations', n['tot_c'], n['tard_c'], '| nouveaux comptes fin juin', n['neuf'], 'années', len(out['avril_tard']))
