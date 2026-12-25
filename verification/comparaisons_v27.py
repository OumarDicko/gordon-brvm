"""Compléments de lecture du classement. Lancer depuis la racine."""
from pathlib import Path
import numpy as np
import pandas as pd

V = Path('verification')
def table(name):
    return pd.read_csv(V / (name+'.csv'), index_col='m')

def nw(series):
    """Statistique de la moyenne. Indice mensuel complet même si une valeur manque."""
    z = (series - series.mean()).fillna(0).to_numpy()
    var = z @ z + 2*sum((1-i/12)*(z[i:] @ z[:-i]) for i in range(1,12))
    return series.sum()/np.sqrt(var)

u = table('titres_retrouves')
c = table('titres_retrouves_cote')
t = table('top10_contre_cote')
assert c.index.equals(u.index) and t.index.equals(u.index)
assert pd.period_range('2015-01','2025-11',freq='M').astype(str).equals(u.index)
# Le tirage se fait parmi les N titres valorisés au départ, y compris ceux dont
# le rendement futur sera incomplet. Parmi eux, 10 - hors_ddm sont gagnants.
restricted = 10*(10-c.hors_ddm)/u.N
rows = []
def add(test,a,b):
    rows.append(dict(test=test,gordon=a.mean(),hasard=b.mean(),ecart=(a-b).mean(),t=nw(a-b)))
for k in ('bons','bat','mauvais'):
    add(k,100*t['haut_'+k],100*t['h_'+k])
add('valorisées',u.communs,u.hasard)
add('cote',c.communs,c.hasard)
add('restreint',c.communs,restricted)
df = pd.DataFrame(rows)
print(df.round(5).to_string(index=False))
df.to_csv(V/'comparaisons_v27.csv',index=False,float_format='%.10f')

g = pd.read_csv('reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv').dropna(subset=['potentiel'])
families = pd.read_csv('calculs_papier/familles_v8.csv',index_col=0).iloc[:,0]
r = pd.read_csv('reproduction/moteur/rendements_mensuels.csv', index_col=0)
forward = (1+r).rolling(12).apply(np.prod,raw=True).shift(-12)-1
g['bp'] = g.eps/g.cours
g['famille'] = g.ticker.map(families)
q = {}
for (m,f), group in g.groupby(['mois','famille']):
    d = group.set_index('ticker')[['potentiel','bp']].assign(y=forward.loc[m]).dropna()
    if len(d)>=4:
        q[m,f] = d.rank().corr().y[['potentiel','bp']]
ic = pd.DataFrame(q).T.unstack().reindex(u.index)
ind,fin,en = 'industrie, distribution, services','banques et finance','énergie, télécoms, eau'
for label, diff in [('Industrie moins banques', ic.potentiel[ind]-ic.potentiel[fin]),
                    ('Énergie, télécoms, eau, Gordon moins bénéfice/cours',ic.potentiel[en]-ic.bp[en])]:
    print(label, diff.mean(), nw(diff))
