"""Fondamentaux par document, lus dans la table propre des états financiers (aucun retraitement).

Pour chaque document : résultat net (total et part du groupe), capitaux propres (total et part du groupe),
chiffre d'affaires ou produit net bancaire. Chaque valeur est un montant imprimé, repéré par son code harmonisé.
Un total non imprimé est reconstitué à partir des postes imprimés (par_document), jamais estimé.
"""
import re
import pandas as pd

# code harmonisé (sans variante .n ni regroupement _Gnn) -> grandeur, par modèle de codes
CODES = {
    'rn_total': ['XI', 'UZ', 'PRR02', 'I_RN', 'SG_RN', 'T83'],     # T83 = bénéfice (PCB 1996) ; X83 = perte, en négatif
    'rn_groupe': ['I_RN_GRP', 'KGRP', 'KRNPG', 'T83G'],   # KRNPG : consolidé SYSCOHADA 1998 ; T83G : consolidé PCB 1996 (20/12/2026)
    'rn_minoritaires': ['KMINR'],
    'cp_total': ['CP', 'PRP11', 'I_CP'],
    'cp_groupe': ['I_CP_GRP', 'KCPG', 'I_B_CPHM'],
    'ca': ['XB', 'TI'],   # TI = chiffre d'affaires en SYSCOHADA 1998 seulement (en révisé, TI = transferts de charges)
    'pnb': ['PRR01', 'SG_PNB'],
    'hao': ['XH', 'UP'],          # résultat hors activités ordinaires (SYSCOHADA révisé XH, 1998 UP), solde avant impôt
    'exc_charges': ['T80'],       # PCB 1996 : charges exceptionnelles
    'exc_produits': ['X80'],      # PCB 1996 : produits exceptionnels
}
# clé d'un jeu de comptes : un PDF peut contenir plusieurs sociétés (groupe BOA) ou les comptes sociaux et consolidés (CIE, SITAB)
K = ['document', 'ticker', 'perimetre', 'norme']
# lignes de regroupement (_Gnn) qui sont le total de leur code d'origine, décidé par les codes harmonisés et leurs
# couvertures seuls (outils/regroupements_totaux.py) : ni libellé, ni code imprimé
from pathlib import Path as _P
_RT = 'regroupements_totaux'   # feuille de donnees/donnees_papier.xlsx
# un code ne vaut pour une grandeur que dans ces modèles (même code, autre sens ailleurs)
SEULEMENT = {('ca', 'TI'): {'SYSCOHADA 1998'}}
ETAT = {'rn_total': 'resultat', 'rn_groupe': 'resultat', 'rn_minoritaires': 'resultat', 'cp_total': 'bilan',
        'cp_groupe': 'bilan', 'ca': 'resultat', 'pnb': 'resultat', 'hao': 'resultat', 'exc_charges': 'resultat', 'exc_produits': 'resultat'}


def code_base(c):
    """Code sans variante (.2) ni regroupement (_G01)."""
    return re.sub(r'_G\d+$', '', str(c).split('.')[0])


def fondamentaux(propre):
    global TOTAUX_GRP
    from brvm_ddm.donnees import lire as _lire
    rt = _lire('regroupements_totaux'); TOTAUX_GRP = set(rt[rt.est_total].id_ligne)
    p = propre[propre.type_ligne.isna() & propre.code_harmonise.notna()].copy()
    p['c'] = p.code_harmonise.map(code_base)
    # un code exact passe avant un regroupement _Gnn (ex. « TOTAL DES CHARGES » d'un compte en liste est un regroupement de XI)
    p['regroupement'] = p.code_harmonise.astype(str).str.split('.').str[0].str.contains(r'_G\d+$')
    lignes = []
    for g, codes in CODES.items():
        # un regroupement (_Gnn) n'est pris que s'il est le total de son code d'origine (règle des codes, _RT)
        # part du groupe et minoritaires : postes simples de la grille, leur regroupement X_Gnn en est le détail, c'est X (règle de outils/regroupements_totaux.py)
        simple = g in ('rn_groupe', 'cp_groupe', 'rn_minoritaires')
        s = p[p.c.isin(codes) & (p.etat == ETAT[g]) & (~p.regroupement | simple | p.id_ligne.isin(TOTAUX_GRP))]
        for (g_, c_), mods in SEULEMENT.items():
            if g_ == g: s = s[(s.c != c_) | s.modele_codes.isin(mods)]
        # une valeur par document : la première ligne imprimée (ordre de la page)
        # un tableau résumé ajouté à côté de l'état complet du même document (numéro 20 et plus) passe après lui
        s = s.assign(resume=pd.to_numeric(s.tableau, errors='coerce').fillna(0) >= 20).sort_values(['document', 'resume', 'regroupement', 'page', 'ordre']).drop_duplicates(K)   # le code exact d'abord
        lignes.append(s[K + ['valeur_fcfa', 'id_ligne']].assign(grandeur=g))
        if g == 'rn_total':   # PCB 1996 : perte imprimée sur la ligne X83
            x = p[(p.c == 'X83') & (p.etat == 'resultat') & (p.valeur_fcfa != 0)].drop_duplicates(K)
            lignes.append(x[K + ['valeur_fcfa', 'id_ligne']].assign(valeur_fcfa=-x.valeur_fcfa.abs(), grandeur=g))
    L = pd.concat(lignes).drop_duplicates(K + ['grandeur'], keep='last')
    F = L.pivot_table(index=K, columns='grandeur', values='valeur_fcfa', aggfunc='first')
    I = L.pivot_table(index=K, columns='grandeur', values='id_ligne', aggfunc='first').add_prefix('id_')   # ligne de la table propre de chaque montant
    F = F.join(I)
    meta = p.drop_duplicates(K).set_index(K)[['exercice', 'modele_codes', 'version']]
    return meta.join(F).reset_index()


# Règle du périmètre (décision d'Oumar, 13/12/2026) : comptes consolidés part du groupe quand la société
# en publie, sinon comptes sociaux. Le comptage se fait par société et exercice, document par document
# (chaque document garde sa propre date de publication).
def part_du_groupe(row):
    """Résultat et capitaux propres revenant aux actionnaires de la société, avec leur source."""
    if row.perimetre != 'consolidé':
        return pd.Series({'rn': row.rn_total, 'cp': row.cp_total, 'source_rn': 'social', 'source_cp': 'social'})
    if pd.notna(row.rn_groupe):
        rn, srn = row.rn_groupe, 'part du groupe imprimée'
    elif pd.notna(row.rn_minoritaires) and pd.notna(row.rn_total):
        rn, srn = row.rn_total - row.rn_minoritaires, 'total moins minoritaires imprimés'
    else:
        rn, srn = row.rn_total, 'total seul (part du groupe non imprimée)'
    if pd.notna(row.cp_groupe):
        cp, scp = row.cp_groupe, 'part du groupe imprimée'
    else:
        cp, scp = row.cp_total, 'total seul (part du groupe non imprimée)'
    return pd.Series({'rn': rn, 'cp': cp, 'source_rn': srn, 'source_cp': scp})


def par_document(F, cp_reconstitues=None):
    """Chaque document social ou consolidé, avec le résultat et les capitaux propres revenant aux actionnaires.

    Comptes sociaux dont le total des capitaux propres n'est pas imprimé : total reconstitué à partir des postes
    imprimés, par la formule du modèle et le vérificateur des additions (outils/capitaux_propres.py ; décision
    d'Oumar, 13/12/2026, 15 h 57). Contrôle : sur les 427 bilans sociaux dont le total imprimé est vérifié juste ou
    arrondi, la reconstitution retombe sur le total imprimé dans 100 % des cas.
    """
    from pathlib import Path
    F = F[F.perimetre.isin(['social', 'consolidé'])].reset_index(drop=True)
    for c in ['hao', 'exc_charges', 'exc_produits']:
        if c not in F: F[c] = float('nan')
    D = pd.concat([F[K + ['exercice', 'version', 'modele_codes', 'ca', 'pnb']], F.apply(part_du_groupe, axis=1)], axis=1)
    # résultat sans les éléments hors activités ordinaires (avant impôt, l'impôt sur les HAO n'étant pas imprimé à part) :
    # SYSCOHADA : résultat net − résultat HAO ; PCB 1996 : − (produits − charges exceptionnels) ; PCB révisé, IFRS : résultat net
    exc = F.exc_produits.fillna(0).abs() - F.exc_charges.fillna(0).abs()
    D['hao'] = F.hao.where(F.hao.notna(), exc.where(F.exc_produits.notna() | F.exc_charges.notna()))
    D['rn_hors_hao'] = D.rn - D.hao.fillna(0)
    # résultat courant : sans les HAO ni les lignes non courantes notées au codage (feuille non_courants de donnees/donnees_papier.xlsx :
    # IFRS 5, cessions et restructurations, lignes sous le résultat opérationnel courant, PRR13 des banques)
    from pathlib import Path
    nc = __import__('brvm_ddm.donnees',fromlist=['lire']).lire('non_courants')
    nc = nc.groupby(['document', 'ticker', 'perimetre', 'norme']).contribution.sum()
    v = pd.Series([nc.get(x, 0.0) for x in zip(D.document, D.ticker, D.perimetre, D.norme)], index=D.index)
    D['non_courant'] = v
    D['rn_courant'] = D.rn_hors_hao - v
    if cp_reconstitues is None:
        cp_reconstitues = __import__('brvm_ddm.donnees',fromlist=['lire']).lire('capitaux_propres_reconstitues')
    r = cp_reconstitues.set_index(['document', 'ticker', 'perimetre', 'modele_codes']).cp
    cle = list(zip(D.document, D.ticker, D.perimetre, D.modele_codes))
    v = pd.Series([r.get(c) for c in cle], index=D.index)
    ajout = D.cp.isna() & (D.perimetre == 'social') & v.notna()
    D.loc[ajout, 'cp'] = v[ajout]
    D.loc[ajout, 'source_cp'] = 'reconstitué à partir des postes imprimés (formule du modèle)'
    # consolidés PCB 1996 : part du groupe reconstituée à partir des postes imprimés (outils/cp_groupe_pcb96.py, 20/12/2026)
    ajout = D.cp.isna() & (D.perimetre == 'consolidé') & v.notna()
    D.loc[ajout, 'cp'] = v[ajout]
    D.loc[ajout, 'source_cp'] = 'part du groupe reconstituée à partir des postes imprimés'
    # chiffre d'affaires non imprimé (comptes sociaux) : XB = TA + TB + TC + TD (révisé), TI = TA + TC + TD + TH (1998) ;
    # contrôle : 100 % des 312 totaux imprimés et vérifiés retrouvés (outils/reconstituer_totaux.py, ETAT=resultat)
    c = __import__('brvm_ddm.donnees',fromlist=['lire']).lire('chiffre_affaires_reconstitue')
    r = c.set_index(['document', 'ticker', 'perimetre', 'modele_codes']).ca
    v = pd.Series([r.get(x) for x in cle], index=D.index)
    ajout = D.ca.isna() & (D.perimetre == 'social') & v.notna()
    D.loc[ajout, 'ca'] = v[ajout]
    D['source_ca'] = None
    D.loc[D.ca.notna(), 'source_ca'] = 'imprimé'
    D.loc[ajout, 'source_ca'] = 'reconstitué à partir des postes imprimés (formule du modèle)'
    return D


def retenus(F):
    """Vue sans date : pour chaque société et exercice, les documents consolidés s'il y en a, sinon les sociaux.
    Dans le modèle, le choix se fait à la date de valorisation (dates.connu)."""
    D = par_document(F)
    a_conso = D[D.perimetre == 'consolidé'].groupby(['ticker', 'exercice']).size()
    cle = pd.MultiIndex.from_frame(D[['ticker', 'exercice']])
    return D[((D.perimetre == 'consolidé') | ~cle.isin(a_conso.index)).values].reset_index(drop=True)
