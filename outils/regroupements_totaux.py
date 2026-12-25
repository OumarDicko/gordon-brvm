import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
"""Lignes de regroupement (_Gnn) qui sont le total de leur code d'origine, décidé par les codes seuls (13/12/2026, demande d'Oumar).

Une ligne X_Gnn (code d'origine X, couverture = ses postes) est le total X d'un tableau si :
1. sa couverture ne contient aucun poste hors de X (« Total » XB_G05 = TA+TB+TC+TD+TH+TI contient TI : pas le chiffre d'affaires) ;
2. elle contient tous les postes non nuls de X imprimés dans le tableau (hors les totaux qui la contiennent) (« Total des produits » XI_G01 laisse de côté
   les charges imprimées : pas le résultat net).
Pour le résultat net (XI, UZ, PRR02, I_RN, SG_RN, T83), la condition 2 est remplacée (décision d'Oumar, 13/12, 16 h 47 :
« si c'est ça qu'ils ont publié comme résultat net, c'est ça qu'on prend ») : la ligne est un solde, c'est-à-dire que sa
couverture contient au moins un produit et au moins une charge, quel que soit le compte omis (Servair : résultat imprimé
sans les droits d'accises). « Total des produits » (XI_G01, que des produits) n'est pas un résultat net.
Si X est un poste simple de la grille (part du groupe I_RN_GRP, minoritaires KMINR), X_Gnn donne son détail : c'est X.
Seuls les codes harmonisés et leurs couvertures sont lus : ni libellé, ni code imprimé.
Usage : python3 regroupements_totaux.py  -> brvm-ddm/donnees/regroupements_totaux.csv
"""
import sys, re
import pandas as pd
sys.path.insert(0, '/tmp/appl'); sys.path.insert(0, __import__('os').environ.get('BRVM_PROPRE', '/tmp/propre'))
import arbre as A
import verifier_code as vc

CODES = {'XI', 'UZ', 'PRR02', 'I_RN', 'SG_RN', 'T83', 'I_RN_GRP', 'KGRP', 'KMINR', 'CP', 'PRP11', 'I_CP', 'I_CP_GRP', 'KCPG',
         'I_B_CPHM', 'XB', 'TI', 'PRR01', 'SG_PNB'}
RESULTAT_NET = {'XI', 'UZ', 'PRR02', 'I_RN', 'SG_RN', 'T83'}
BILAN = {'CP', 'PRP11', 'I_CP', 'I_CP_GRP', 'KCPG', 'I_B_CPHM'}   # les autres totaux sont au compte de résultat
base = lambda c: re.sub(r'\.\d+$', '', str(c))


def main():
    D = pd.read_parquet(__import__('os').environ.get('BRVM_PROPRE', '/tmp/propre') + '/etats_financiers_brvm.parquet')
    D = D[D.type_ligne.isna() & D.code_harmonise.notna() & D.couverture.notna() & D.etat.isin(['resultat', 'bilan'])].copy()
    D['cx'] = D.couverture.astype(str).map(lambda s: frozenset(base(p) for p in s.split('+')))
    D['c0'] = D.code_harmonise.astype(str).map(lambda s: base(s.split('.')[0]))
    D['parent'] = D.c0.str.replace(r'_G\d+$', '', regex=True)
    D['grp'] = D.c0.str.contains(r'_G\d+$')
    out = []
    G = ['document', 'ticker', 'etat', 'perimetre', 'tableau']
    for k, g in D[D.document.isin(D[D.grp & D.parent.isin(CODES)].document)].groupby(G, dropna=False):
        cand = g[g.grp & g.parent.isin(CODES) & (g.parent.isin(BILAN) == (k[2] == 'bilan'))]
        if cand.empty: continue
        mods = A.module(g.modele_codes.iloc[0], k[2], k[3])
        if not mods: continue
        M = A.grille(mods)
        for r in cand.itertuples():
            if r.parent not in M.CODES: continue
            cov = M.cov(r.parent)
            if cov == frozenset([r.parent]):   # poste simple : le regroupement est son détail
                out.append(dict(id_ligne=r.id_ligne, document=k[0], ticker=k[1], etat=k[2], perimetre=k[3], tableau=k[4],
                                code=r.code_harmonise, total_de=r.parent, est_total=True, postes_hors='', postes_imprimes_absents='',
                                raison='poste simple de la grille'))
                continue
            hors = r.cx - cov
            page = g[g.valeur_fcfa.fillna(0) != 0]   # tout le tableau ; un poste imprimé « - » ou 0 ne compte pas
            imprimes = set().union(*[x for x in page.cx if x <= cov and not x >= r.cx])   # postes imprimés, sans les totaux qui contiennent la ligne
            manque = imprimes - r.cx
            if r.parent in RESULTAT_NET:   # un résultat net publié : un solde (produits et charges), compte omis ou non
                ch = [vc.charge(g.modele_codes.iloc[0], k[2], k[3], p) for p in r.cx]
                solde = any(ch) and not all(ch)
                out.append(dict(id_ligne=r.id_ligne, document=k[0], ticker=k[1], etat=k[2], perimetre=k[3], tableau=k[4],
                                code=r.code_harmonise, total_de=r.parent, est_total=solde and not hors,
                                postes_hors=' '.join(sorted(hors)), postes_imprimes_absents=' '.join(sorted(manque)),
                                raison='résultat net publié (solde de produits et de charges)' if solde and not hors else
                                ('postes hors de X' if hors else 'pas un solde : que des produits ou que des charges')))
                continue
            out.append(dict(id_ligne=r.id_ligne, document=k[0], ticker=k[1], etat=k[2], perimetre=k[3], tableau=k[4],
                            code=r.code_harmonise, total_de=r.parent, est_total=not hors and not manque,
                            postes_hors=' '.join(sorted(hors)), postes_imprimes_absents=' '.join(sorted(manque)),
                            raison='couverture dans X et tous les postes de X imprimés dans le tableau' if not hors and not manque else
                            ('postes hors de X' if hors else 'postes de X imprimés dans le tableau mais absents')))
    R = pd.DataFrame(out)
    R.to_csv(RACINE+'/donnees/regroupements_totaux.csv', index=False)
    print(f"{len(R)} lignes de regroupement candidates ; {R.est_total.sum()} sont le total de leur code d'origine", flush=True)
    print(R.groupby(['total_de', 'est_total']).size().unstack(fill_value=0).to_string())


if __name__ == '__main__':
    main()
