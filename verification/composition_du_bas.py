"""De quoi est fait chaque groupe du classement, et le bas rapporte-t-il moins que le hasard dans certaines sous-parties ?
Rang futur = rang centile du rendement à douze mois parmi les titres classés du mois (100 = meilleur). Au hasard, ce rang vaut en moyenne 50 x (N+1)/N le mois où N titres sont classés, et non 50 (audit 3)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from outils_calcul import charger, _nwvar
import numpy as np, pandas as pd
print('chargement…', flush=True); e = charger(); S, R, G = e["S"], e["R"], e["G"]
fam = pd.Series(e["fam"], index=e["names"])
Gi = G.set_index(['m', 'ticker'])
rows = []
for m, s in S.iterrows():
    w = R.loc[m + 1: m + 12]
    if len(w) < 12: continue
    y = (1 + w).prod(min_count=12) - 1; v = y.notna() & s.notna()
    if v.sum() < 10: continue
    rp = 100 * y[v].rank(pct=True); grp = pd.qcut(s[v].rank(method='first'), 5, labels=False)
    for t in rp.index:
        g = Gi.loc[(m, t)]
        rows.append(dict(m=str(m), ticker=t, groupe=5 - int(grp[t]), rang_futur=rp[t], famille=fam[t],
                         part_distribuee=g.payout, benefice_sur_cours=g.eps / g.cours, risque=(1 + g.rf) / (g.ke - g.rf), potentiel=g.potentiel))
D = pd.DataFrame(rows)
# terciles du mois pour chaque partie
for c in ['part_distribuee', 'benefice_sur_cours', 'risque']:
    D[c + '_tiers'] = D.groupby('m')[c].transform(lambda x: pd.qcut(x.rank(method='first'), 3, labels=['bas', 'moyen', 'haut']))
D.to_csv('verification/composition_du_bas.csv', index=False)
_n = D.groupby('m').size(); HASARD = 50 * (_n + 1) / _n; print('rang moyen au hasard', round(HASARD.mean(), 2))
print('\n1. Composition de chaque groupe (moyenne des observations)')
C = D.groupby('groupe').agg(part_distribuee=('part_distribuee', 'median'), benefice_sur_cours=('benefice_sur_cours', 'median'), potentiel=('potentiel', 'median'))
C['banques_%'] = 100 * D.groupby('groupe').famille.apply(lambda f: (f == 'banques et finance').mean())
for c in ['part_distribuee', 'benefice_sur_cours']:
    C[c + '_tiers_bas_%'] = 100 * D.groupby('groupe')[c + '_tiers'].apply(lambda x: (x == 'bas').mean())
print(C.round(3).to_string())
print('\n2. Rang futur moyen du groupe 5 selon la sous-partie (nombre de cas)')
B = D[D.groupe == 5]
for c in ['famille', 'part_distribuee_tiers', 'benefice_sur_cours_tiers']:
    print(B.groupby(c, observed=True).rang_futur.agg(['mean', 'size']).round(1).to_string(), '\n')
print('3. Même lecture pour tout le classement : rang futur selon le tiers de chaque partie, tous groupes')
for c in ['part_distribuee_tiers', 'benefice_sur_cours_tiers', 'risque_tiers']:
    x = D.groupby(['m', c], observed=True).rang_futur.mean().unstack()
    d = (x['haut'] - x['bas']).dropna().values
    print(c, x.mean().round(1).to_dict(), f'haut - bas {d.mean():.2f} (t = {d.mean() / np.sqrt(_nwvar(d, 11) / len(d)):.2f})')
print('\n4. Rang futur par groupe en retirant l\'agro-industrie et les titres à part distribuée basse (groupes du classement complet)')
def ligne(X, lab):
    q = X.groupby('groupe').rang_futur.mean().round(1).tolist()
    x = (X[X.groupe == 5].groupby('m').rang_futur.mean() - HASARD).dropna().values
    print(f'{lab:<32}', q, f'| groupe 5 - hasard : {x.mean():.2f} (t = {x.mean() / np.sqrt(_nwvar(x, 11) / len(x)):.2f})')
ligne(D, 'tous'); ligne(D[D.famille != 'agro-industrie'], 'sans agro-industrie')
ligne(D[D.part_distribuee_tiers != 'bas'], 'sans part distribuée basse')
ligne(D[(D.famille != 'agro-industrie') & (D.part_distribuee_tiers != 'bas')], 'sans les deux')
