"""Valorisations dont le document n'a pas de date propre (date de l'exercice) : combien, et que devient le résultat sans elles (annexe A)."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from outils_calcul import charger, ic
import pandas as pd, numpy as np
c = pd.read_excel('donnees/donnees_papier.xlsx', sheet_name='comptes_par_document'); 
F = "document non daté, date de l'exercice"
# 21/12/2026 (audit 3) : un même PDF peut servir à plusieurs sociétés (rapports du groupe BOA), le document seul ne suffit pas
cle = set(zip(*[c.loc[c.source_date.eq(F), k] for k in ['ticker', 'exercice', 'document']]))
G = pd.read_csv('reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv').dropna(subset=['potentiel'])
flag = pd.Series([k in cle for k in zip(G.ticker, G.exercice, G.document)], index=G.index)
print('valorisations', len(G), '| date de l\'exercice', int(flag.sum()), '| datées directement', int((~flag).sum()))
sans = set(zip(G.ticker[flag], G.mois[flag].astype(str)))
base = charger(); U0 = base['simulate']('univers')
e = charger(potentiel=lambda g: g.potentiel.where(np.array([(t, str(m)) not in sans for t, m in zip(g.ticker, g.m)])))
i = ic(e); p = e['simulate']('principal'); u = e['simulate']('univers'); a = e['pair'](p, u)
print(f"sans elles : corrélation {i[0]:.4f} (t {i[1]:.3f}) | principal {100*a[0]:.2f} univers {100*a[1]:.2f} écart {100*a[2]:.2f} t {a[3]:.2f}")
