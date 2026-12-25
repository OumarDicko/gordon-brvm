"""Table pour le code (décision d'Oumar, 14/12/2026) : une ligne par document publié, les postes du DDM,
et pour chaque poste les lignes de la table propre d'où il vient, avec la page et le cadre du chiffre.
Sortie : donnees/comptes_par_document.csv. Coordonnées du cadre en points PDF, dans le repère de la page
telle qu'affichée (origine en haut à gauche, rotation appliquée) : x0, y0, x1, y1."""
import sys, pandas as pd, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R))
from brvm_ddm.fondamentaux import fondamentaux, par_document
from brvm_ddm.dates import dater
print('1/4 lecture de la table propre', flush=True)
P = pd.read_parquet(__import__('os').environ.get('BRVM_PROPRE', '/tmp/propre') + '/etats_financiers_brvm.parquet')
F = fondamentaux(P)
print('2/4 postes par document', flush=True)
D = dater(par_document(F.drop(columns=[c for c in F if c.startswith('id_')])))
K = ['document', 'ticker', 'perimetre', 'norme']
F = F.set_index(K); D = D.set_index(K)
ids = lambda *x: [int(v) for v in x if pd.notna(v)]
cpr = pd.read_csv(R/'donnees/capitaux_propres_reconstitues.csv').set_index(['document','ticker','perimetre','modele_codes']).membres
car = pd.read_csv(R/'donnees/chiffre_affaires_reconstitue.csv').set_index(['document','ticker','perimetre','modele_codes']).membres
nc = pd.read_csv(R/'donnees/non_courants.csv').groupby(K).id_ligne.apply(list)
print('3/4 lignes sources de chaque poste', flush=True)
L = {}
for k, d in D.iterrows():
    f = F.loc[k]; m = (k[0], k[1], k[2], d.modele_codes)
    if k[2] != 'consolidé': rn = ids(f.id_rn_total)
    elif pd.notna(f.rn_groupe): rn = ids(f.id_rn_groupe)
    elif pd.notna(f.rn_minoritaires) and pd.notna(f.rn_total): rn = ids(f.id_rn_total, f.id_rn_minoritaires)
    else: rn = ids(f.id_rn_total)
    if str(d.source_cp).startswith('reconstitué'): cp = [int(x) for x in str(cpr.get(m, '')).split()]
    elif k[2] == 'consolidé' and pd.notna(f.cp_groupe): cp = ids(f.id_cp_groupe)
    else: cp = ids(f.id_cp_total)
    ca = [int(x) for x in str(car.get(m, '')).split()] if d.source_ca == 'reconstitué à partir des postes imprimés (formule du modèle)' else ids(f.id_ca)
    hao = ids(f.id_hao) if pd.notna(f.hao) else ids(f.id_exc_produits, f.id_exc_charges)
    ncl = [int(x) for x in nc.get(k, [])]
    L[k] = dict(chiffre_affaires=ca, produit_net_bancaire=ids(f.id_pnb), resultat_net=rn, resultat_hao=hao,
                elements_non_courants=ncl, resultat_courant=rn + hao + ncl, capitaux_propres=cp)
print('4/4 pages et cadres', flush=True)
B = P.set_index('id_ligne')[['page', 'boite_x0', 'boite_y0', 'boite_x1', 'boite_y1']]
f2 = lambda v: f'{v:.2f}'
def lieu(lst):
    out = []
    for i in lst:
        if i in B.index:
            b = B.loc[i]; out.append(f'ligne {i}, p. {int(b.page)} ({f2(b.boite_x0)} ; {f2(b.boite_y0)} ; {f2(b.boite_x1)} ; {f2(b.boite_y1)})')
    return ' | '.join(out) if out else None
NOMS = {'ca': 'chiffre_affaires', 'pnb': 'produit_net_bancaire', 'rn': 'resultat_net', 'hao': 'resultat_hao',
        'non_courant': 'elements_non_courants', 'rn_courant': 'resultat_courant', 'cp': 'capitaux_propres'}
T = D.reset_index()[K + ['exercice', 'version', 'date_publication', 'source_date']].copy()
for c, n in NOMS.items():
    T[n] = D[c].values
    T[n + '_emplacement'] = [lieu(L[k][n]) for k in D.index]
T['source_resultat_net'] = D.source_rn.values; T['source_capitaux_propres'] = D.source_cp.values; T['source_chiffre_affaires'] = D.source_ca.values
T = T.sort_values(['ticker', 'exercice', 'perimetre', 'date_publication']).reset_index(drop=True)
T.to_csv(R/'donnees/comptes_par_document.csv', index=False)
print(f'{len(T)} documents, {T.shape[1]} colonnes -> donnees/comptes_par_document.csv')
for n in NOMS.values():
    a = T[n].notna() & (T[n] != 0); b = T[n + '_emplacement'].notna()
    print(f'   {n} : {a.sum()} montants non nuls, {(a & ~b).sum()} sans emplacement')
