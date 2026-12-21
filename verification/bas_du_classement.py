"""Le bas du classement : les titres classés en dernier rapportent-ils moins que le hasard une fois retirés les cas que la comptabilité n'explique pas ?
Cinq groupes selon le potentiel ; rang futur = rang centile du rendement à douze mois (100 = meilleur, hasard = 50 × (N+1)/N pour N titres).
Diagnostic exploratoire limité aux résultats disponibles dans moteur.RN. Une donnée manquante ne déclenche pas de retrait.
Cas retirés (résultat net part du groupe par exercice, celui du dernier exercice publié à la date) :
  saut : le résultat a plus que doublé, ou a été divisé par deux ou plus, ou a changé de signe par rapport à l'exercice précédent ;
  instable : écart-type de la croissance annuelle du résultat sur les cinq derniers exercices (trois au moins) dans le tiers le plus haut des titres du mois ;
  cours sans explication : rendement à douze mois dans le quart le plus haut alors que le résultat de l'exercice suivant n'a pas augmenté (diagnostic : utilise l'avenir)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'reproduction', 'moteur'))
from outils_calcul import charger, _nwvar
import numpy as np, pandas as pd
print('chargement du moteur (résultats par exercice)…', flush=True); import moteur; RN = moteur.RN
print(f"Couverture partielle du diagnostic : {len(RN)} couples société-exercice pour {len({t for t, _ in RN})} sociétés.")
print('chargement des valorisations…', flush=True); e = charger(); S, R, G = e["S"], e["R"], e["G"]
EX = G.set_index(['m', 'ticker']).exercice
def rn(t, y): return RN.get((t, int(y)))
def saut(t, y):
    a, b = rn(t, y), rn(t, y - 1)
    if a is None or b is None or b == 0: return False
    return (a * b < 0) or (b > 0 and (a / b > 2 or a / b < 0.5)) or (b < 0)
def vol(t, y):
    g = [rn(t, k) / rn(t, k - 1) - 1 for k in range(int(y) - 4, int(y) + 1) if rn(t, k) is not None and rn(t, k - 1) not in (None, 0) and rn(t, k - 1) > 0]
    return np.std(g, ddof=1) if len(g) >= 3 else np.nan
rows = []
for m, s in S.iterrows():
    w = R.loc[m + 1: m + 12]
    if len(w) < 12: continue
    y = (1 + w).prod(min_count=12) - 1; v = y.notna() & s.notna()
    if v.sum() < 10: continue
    rp = 100 * y[v].rank(pct=True); grp = pd.qcut(s[v].rank(method='first'), 5, labels=False)
    V = pd.Series({t: vol(t, EX.get((m, t), np.nan)) if pd.notna(EX.get((m, t), np.nan)) else np.nan for t in rp.index})
    for t in rp.index:
        ex = EX.get((m, t), np.nan)
        sa = bool(pd.notna(ex) and saut(t, ex)); ins = bool(pd.notna(V[t]) and V[t] >= V.dropna().quantile(2 / 3))
        a, b = (rn(t, ex + 1), rn(t, ex)) if pd.notna(ex) else (None, None)
        cs = bool(rp[t] >= 75 and a is not None and b is not None and a <= b)
        rows.append(dict(m=str(m), ticker=t, groupe=5 - int(grp[t]), rang_futur=rp[t], saut=sa, instable=ins, cours_sans_explication=cs))
D = pd.DataFrame(rows); D.to_csv('verification/bas_du_classement.csv', index=False)
print('mois', D.m.nunique(), 'observations', len(D))
def ligne(lab, X):
    q = X.groupby('groupe').rang_futur.mean(); n = X.groupby('groupe').size()
    print(f"{lab:<38}", ' | '.join(f"{q[g]:5.1f} ({n[g]})" for g in range(1, 6)))
print('rang futur moyen, groupe 1 (le plus sous-évalué) à 5 (le plus surévalué), entre parenthèses le nombre de cas')
ligne('tous', D)
for c in ['saut', 'instable', 'cours_sans_explication']: ligne('sans ' + c, D[~D[c]])
ligne('sans saut ni instable', D[~D.saut & ~D.instable])
ligne('sans aucun des trois', D[~D.saut & ~D.instable & ~D.cours_sans_explication])
print('part des cas par groupe (%) :'); print((100 * D.groupby('groupe')[['saut', 'instable', 'cours_sans_explication']].mean()).round(1).to_string())
# La référence reste celle du classement complet du mois, même après retrait.
effectif = D.groupby('m').size()
hasard = 50 * (effectif + 1) / effectif
for lab, X in [('tous', D), ('sans saut ni instable', D[~D.saut & ~D.instable])]:
    x = X[X.groupe == 5].groupby('m').rang_futur.mean() - hasard; x = x.dropna().values
    print(f"groupe 5 moins hasard, {lab} : {x.mean():.2f} (t = {x.mean() / np.sqrt(_nwvar(x, 11) / len(x)):.2f})")
