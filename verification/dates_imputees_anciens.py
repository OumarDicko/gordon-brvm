"""Annexe A.7, test élargi : valorisations dont la part distribuée (médiane sur cinq exercices) utilise au moins un ancien
exercice dont le résultat vient d'un document sans date propre, en plus des 112 valorisations dont le dernier exercice est dans ce cas.
Que devient le résultat sans toutes ces valorisations ? Même moteur que le modèle principal (moteur_papier/lancer_base.py)."""
import os, sys, time, json
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); os.environ['BRVM_DDM'] = RACINE
sys.argv = ['lancer_base.py', '_test', json.dumps({"gordon": True, "benef": "dernier", "rn_courant": True, "sans_cp_nb": True, "sans_croissance": True})]
src = open(os.path.join(RACINE, 'moteur_papier/lancer_base.py')).read(); src = src[: src.index('titres = sorted(ARCH)')]
exec(compile(src, 'moteur_papier/lancer_base.py', 'exec'))
import numpy as np, pandas as pd
F = "document non daté, date de l'exercice"
G = pd.read_csv(os.path.join(RACINE, 'reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv')).dropna(subset=['potentiel'])
def docs_du_resultat(t, m):
    """pour chaque exercice connu à la date, la source de date du dernier document qui donne le résultat courant (même filtre que _connus)"""
    g = PAR_TITRE[t]; g = g[g.date_publication <= m]
    g = g[g.conso == g.groupby('exercice').conso.transform('max')]
    loc = g.groupby('exercice').norme.transform(lambda s: (s != 'IFRS').any())
    g = g[~((g.conso == 0) & (g.norme == 'IFRS') & loc)]
    return g[g.rn_courant.notna()].groupby('exercice').source_date.last()
dernier, ancien = [], []
print(f'{len(G)} valorisations à examiner', flush=True); t0 = time.time()
for i, r in enumerate(G.itertuples(), 1):
    m = pd.Period(r.mois, 'M').to_timestamp('M'); valoriser_base(r.ticker, m)
    sd = docs_du_resultat(r.ticker, m); ex = int(r.exercice)
    ys = [y for y in range(ex - 4, ex + 1) if payout_an(r.ticker, y, m) is not None]
    dernier.append(sd.get(ex) == F); ancien.append(any(sd.get(y) == F for y in ys if y != ex))
    if i % 500 == 0: print(f'   {i}/{len(G)} ({time.time() - t0:.0f} s)', flush=True)
G['dernier_impute'] = dernier; G['ancien_impute'] = ancien
G[['ticker', 'mois', 'exercice', 'dernier_impute', 'ancien_impute']].to_csv(os.path.join(RACINE, 'verification/dates_imputees_anciens.csv'), index=False)
tout = G.dernier_impute | G.ancien_impute
print(f"dernier exercice imputé {int(G.dernier_impute.sum())} | ancien exercice imputé dans la part distribuée {int(G.ancien_impute.sum())} "
      f"| en plus des premières {int((G.ancien_impute & ~G.dernier_impute).sum())} | total {int(tout.sum())}")
print('en plus, par société :', G[G.ancien_impute & ~G.dernier_impute].ticker.value_counts().to_dict())
sys.path.insert(0, os.path.join(RACINE, 'verification')); from outils_calcul import charger, ic
sans = set(zip(G.ticker[tout], G.mois[tout].astype(str)))
e = charger(potentiel=lambda g: g.potentiel.where(np.array([(t, str(mm)) not in sans for t, mm in zip(g.ticker, g.m)])))
c = ic(e); a = e['pair'](e['simulate']('principal'), e['simulate']('univers'))
print(f"sans toutes ces valorisations : corrélation {c[0]:.4f} (t {c[1]:.3f}) | principal {100*a[0]:.2f} univers {100*a[1]:.2f} écart {100*a[2]:.2f} t {a[3]:.2f}")
