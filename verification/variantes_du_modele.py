import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from outils_calcul import charger, ic
import numpy as np, pandas as pd
fr = lambda x: f"{100*x:.2f}"
base = charger(); U = base["simulate"]("univers")
def ligne(nom, env):
    i = ic(env); p = env["simulate"]("principal"); s = env["simulate"]("strict")
    a = base["pair"](p, U) if len(p) == len(U) else None; b = base["pair"](s, U)
    print(f"{nom:45s} valorisations {int(env['S'].notna().sum().sum()):5d} | corrélation {i[0]:.4f} t {i[1]:.2f} ({i[2]} mois) | principal {fr(a[0])} écart {fr(a[2])} t {a[3]:.2f} | stricte {fr(b[0])} écart {fr(b[2])} t {b[3]:.2f}")
ligne('modèle principal', base)
ligne('Gordon, 100 % distribuable (même échantillon)', charger(potentiel=None, fichier='gordon_payout_un.csv'))
ligne('bénéfice courant / cours', charger(potentiel=lambda G: G.eps / G.cours))
ligne('dividende du modèle / cours', charger(potentiel=lambda G: G.dps / G.cours))
ligne('100 %, sans dividende compris', charger(fichier='gordon_payout_un_tous.csv'))
ligne('résultat net complet', charger(fichier='gordon_dernier_benef.csv'))
ligne('sans HAO seulement', charger(fichier='gordon_dernier_benef_sans_hao.csv'))
e = charger(exclure=('SPHC', 'SOGC', 'PALC')); p = e["simulate"]("principal"); u = e["simulate"]("univers"); a = e["pair"](p, u)
print('sans SAPH, SOGB, PALM : principal', fr(a[0]), 'univers', fr(a[1]), 'écart', fr(a[2]), 't', round(a[3], 2))
