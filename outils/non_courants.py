import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
"""Lignes non courantes du compte de résultat à retirer du résultat net (décisions d'Oumar, 13/12/2026, 17 h 50 et 17 h 53).

SYSCOHADA : déjà dans le résultat HAO (XH, UP), cessions d'immobilisations comprises (TN, RO ; UK, SK).
PCB 1996 : résultat exceptionnel (X80 − T80).
Autres lignes, décidées une fois au codage, puis lues par leur code :
  1. IFRS 5, activités abandonnées (ETI : part du groupe I_B_RNA_GRP, le résultat retenu étant la part du groupe) ;
  2. non courant par nature (Sonatel, Orange CI : cessions de titres et d'activités, restructurations, cessions d'immobilisations) ;
  3. lignes imprimées entre le résultat opérationnel courant et le résultat opérationnel (la société les met hors du courant) ;
  4. banques, PCB révisé : gains ou pertes nets sur actifs immobilisés (PRR13), une banque ne vivant pas de la vente de ses immobilisations.
Gardés : « autres produits opérationnels courants », autres produits et charges sans distinction, plus-values des portefeuilles de titres
des banques (PRR57, I_B_INV : leur métier). Contribution = |montant| × signe de la vérification des additions.
Sortie : brvm-ddm/donnees/non_courants.csv
"""
import pandas as pd
S = pd.read_csv(__import__('os').environ.get('BRVM_PROPRE', '/tmp/propre') + '/signes_modele.csv').set_index('id_ligne').signe_calcul.to_dict()
S.update(pd.read_csv(__import__('os').environ.get('BRVM_PROPRE', '/tmp/propre') + '/signes_usage.csv').set_index('id_ligne').signe_calcul.to_dict())
P = pd.read_parquet(__import__('os').environ.get('BRVM_PROPRE', '/tmp/propre') + '/etats_financiers_brvm.parquet')
p = P[(P.etat == 'resultat') & P.type_ligne.isna() & P.perimetre.isin(['social', 'consolidé'])].copy()
p['c'] = p.code_harmonise.astype(str).str.split('.').str[0]
p['lb'] = p.libelle_imprime.fillna('').str.upper().str.normalize('NFKD').str.encode('ascii', 'ignore').str.decode('ascii')
C = pd.read_csv(RACINE+'/donnees/non_courants_ifrs_candidats.csv')
grp = {'1 activités abandonnées (IFRS 5)': 1, '2 non courant par nature': 2,
       '3 imprimé entre le résultat opérationnel courant et le résultat opérationnel': 3}
C = C[C.decision.isin(grp)].copy(); C['groupe'] = C.decision.map(grp)
# ETI : seule la part du groupe des activités abandonnées (le résultat retenu est la part du groupe)
C = C[(C.ticker != 'ETIT') | (C.code_harmonise.astype(str).str.split('.').str[0] == 'I_B_RNA_GRP')]
b = p[p.modele_codes.isin(['PCB UMOA révisé', 'PCB révisé Coris']) & (p.c == 'PRR13')]
b = b[b.tableau.fillna(0) == b.groupby(['document', 'ticker', 'perimetre', 'norme']).tableau.transform(lambda t: t.fillna(0).min())]   # un seul tableau par document : l'état complet (Coris imprime le même gain dans deux tableaux)
b = b[['id_ligne']].assign(groupe=4)
L = pd.concat([C[['id_ligne', 'groupe']], b]).drop_duplicates('id_ligne')
L = L.merge(P[['id_ligne', 'document', 'ticker', 'exercice', 'perimetre', 'norme', 'code_harmonise', 'libelle_imprime', 'valeur_fcfa']], on='id_ligne')
L['contribution'] = L.valeur_fcfa.abs() * L.id_ligne.map(S).fillna(1)
L.to_csv(RACINE+'/donnees/non_courants.csv', index=False)
print(L.groupby('groupe').agg(lignes=('id_ligne', 'size'), societes=('ticker', 'nunique'), total_Md=('contribution', lambda s: round(s.sum() / 1e9, 1))).to_string())
