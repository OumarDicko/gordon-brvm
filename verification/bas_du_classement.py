"""Le bas du classement : les titres classés en dernier rapportent-ils moins que le hasard une fois retirés les cas que la comptabilité n'explique pas ?
Cinq groupes selon le potentiel ; rang futur = rang centile du rendement à douze mois (100 = meilleur) ; au hasard, le rang moyen vaut 50 × (N+1)/N.
Cas retirés (résultat courant par exercice, celui du dernier exercice publié à la date) :
  saut : le résultat a plus que doublé, ou a été divisé par deux ou plus, ou a changé de signe par rapport à l'exercice précédent ;
  instable : écart-type de la croissance annuelle du résultat sur les cinq derniers exercices (trois au moins) dans le tiers le plus haut des titres du mois ;
  cours sans explication : rendement à douze mois dans le quart le plus haut alors que le résultat de l'exercice suivant n'a pas augmenté (diagnostic : utilise l'avenir)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'reproduction', 'moteur'))
from outils_calcul import charger, _nwvar
import numpy as np, pandas as pd
# 22/12/2026 (audit 4) : résultats courants de chaque exercice lus dans la base propre (le dictionnaire RN du moteur n'est rempli
# que pendant une valorisation). Dernier document publié de l'exercice, comptes consolidés quand il y en a.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from brvm_ddm.donnees import lire
B = lire('comptes_par_document', dates=['date_publication'])
B = B[B.date_publication.notna()].dropna(how='all',subset=['resultat_net','capitaux_propres','chiffre_affaires','produit_net_bancaire']).copy()
# À date, même hiérarchie que le moteur. Un document sans résultat ne remplace pas celui qui le donne.
B['priorite'] = np.select([B.perimetre.eq('consolidé'), B.norme.ne('IFRS')], [2,1], 0)
B['mois'] = B.date_publication.dt.to_period('M')
pieces = {}
for r in B.sort_values(['priorite','date_publication'],kind='stable').itertuples():
    pieces.setdefault((r.ticker, int(r.exercice)), []).append(r)
def connu(t, y, date):
    rows = [r for r in pieces.get((t,int(y)), []) if r.mois <= date]
    return next((float(r.resultat_courant) for r in reversed(rows)
                 if r.priorite == rows[-1].priorite and pd.notna(r.resultat_courant)), None)
print('chargement des valorisations…', flush=True); e = charger(); S, R, G = e["S"], e["R"], e["G"]
EX = G.set_index(['m', 'ticker']).exercice
def rn(t, y): return connu(t, y, m)
def saut(t, y):
    a, b = rn(t, y), rn(t, y - 1)
    if a is None or b is None or b == 0: return False
    return (a * b < 0) or (b > 0 and (a > 2*b or 2*a <= b))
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
        a, b = (connu(t, ex + 1, S.index.max()), rn(t, ex)) if pd.notna(ex) else (None, None)
        cs = bool(rp[t] >= 75 and a is not None and b is not None and a <= b)
        a0, b0 = (rn(t, ex), rn(t, ex - 1)) if pd.notna(ex) else (None, None)
        sens = ('baisse' if a0 < b0 else 'hausse') if sa and a0 is not None and b0 is not None else ''
        rows.append(dict(m=str(m), ticker=t, groupe=5 - int(grp[t]), rang_futur=rp[t], saut=sa, comparable=b0 not in (None,0), sens_du_saut=sens, instable=ins, cours_sans_explication=cs))
D = pd.DataFrame(rows); D.to_csv('verification/bas_du_classement.csv', index=False)
_n = D.groupby('m').size(); HASARD = 50 * (_n + 1) / _n; print('rang moyen au hasard', round(HASARD.mean(), 2))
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
stats = []
for lab, X in [('tous', D), ('sans saut détecté', D[~D.saut]), ('sans saut, deux exercices connus', D[~D.saut & D.comparable]), ('sans saut ni instable', D[~D.saut & ~D.instable])]:
    g = X[X.groupe == 5]
    # Les mois vides ne contribuent ni à la moyenne ni à la covariance.
    x = g.groupby('m').rang_futur.mean() - HASARD
    e0 = (x-x.mean()).fillna(0).to_numpy()
    v = e0@e0 + 2*sum((1-h/12)*(e0[h:]@e0[:-h]) for h in range(1,12))
    stats.append(dict(filtre=lab, observations=len(g), mois=x.count(), rang=g.rang_futur.mean(),
                      ecart_mensuel=x.mean(), t=x.sum()/np.sqrt(v)))
test = pd.DataFrame(stats)
print(test.to_string(index=False))
test.to_csv('verification/bas_sensibilite.csv', index=False)
print('\nbénéfice qui saute, par sens :'); print(D[D.saut].groupby(['groupe', 'sens_du_saut']).rang_futur.agg(['mean', 'size']).round(1).unstack().to_string())
# fichier lu par la figure de l'annexe B.6 (papier/figures_annexes.py)
pd.DataFrame({'tous': D.groupby('groupe').rang_futur.mean(), 'sans_saut': D[~D.saut].groupby('groupe').rang_futur.mean(),
              'sans_saut_ni_instable': D[~D.saut & ~D.instable].groupby('groupe').rang_futur.mean(),
              'part_saut': 100 * D.groupby('groupe').saut.mean()}).assign(hasard=HASARD.mean()).round(4).to_csv('verification/bas_du_classement_groupes.csv')
