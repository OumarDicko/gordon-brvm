"""Capitaux propres reconstitués à partir des postes imprimés, quand le total n'est pas imprimé (décision d'Oumar, 13/12/2026, 15 h 57).

Méthode : celle du vérificateur des additions (arbre des formules, /tmp/appl/arbre.py), sans aucune règle nouvelle.
Pour chaque tableau de bilan, on ajoute une ligne fictive « total des capitaux propres » à 0 ; l'arbre calcule la
somme de ses postes imprimés, avec les signes de la vérification (capital non appelé, report débiteur…) et sans
compter deux fois une copie ou un regroupement. Ce calcul est la valeur reconstituée.

Code du total selon la grille : CP (SYSCOHADA révisé, 1998, consolidé), PRP11 (PCB révisé), I_CP (IFRS).
PCB 1996 : pas de total des capitaux propres dans la grille ; total défini comme au PCB révisé (PRP11) :
provisions réglementées, primes, réserves, écarts de réévaluation, capital, report à nouveau, résultat (sans le FRBG).

Contrôle : sur chaque tableau où le total est imprimé, on retire ce total (et ses copies) et on le reconstitue ;
la méthode n'est gardée pour un modèle que si elle retombe sur le total imprimé.
Usage : python3 capitaux_propres.py  -> /tmp/gem/cp_reconstitues.csv, /tmp/gem/cp_controle.csv
"""
import sys, re
import pandas as pd
sys.path.insert(0, '/tmp/appl'); sys.path.insert(0, __import__('os').environ.get('BRVM_PROPRE', '/tmp/propre'))
import arbre as A

import os
ETAT = os.environ.get('ETAT', 'bilan')   # bilan : capitaux propres ; resultat : chiffre d'affaires / PNB
if ETAT == 'bilan':
    TOTAL = {'couverture': 'CP', 'couverture98': 'CP', 'couverture_conso': 'CP', 'couverture_pcbr': 'PRP11', 'couverture_pcb96': 'CP96'}
    AJOUT = {'CP96': ('capitaux propres (PCB 1996, défini comme PRP11)', ['L35', 'L50', 'L55', 'L59', 'L60', 'L66', 'L70', 'L75', 'L80', 'L81', 'L82'])}
    CODES_IMPRIMES = {'CP', 'PRP11', 'I_CP', 'CP96', 'KCPE'}   # totaux imprimés des capitaux propres (KCPE : ensemble consolidé)
    IFRS_TOTAL = 'I_CP'; SORTIE = 'cp'
else:
    # chiffre d'affaires : XB (révisé, TA+TB+TC+TD), TI (1998) ; PNB : PRR01 (PCB révisé) ; PCB 1996 : produits − charges d'exploitation bancaire
    TOTAL = {'couverture': 'XB', 'couverture98': 'TI', 'couverture_conso': 'XB', 'couverture_pcbr': 'PRR01', 'couverture_pcb96': 'PNB96'}
    AJOUT = {'PNB96': ('produit net bancaire (PCB 1996) = produits − charges d\'exploitation bancaire', ['VTE', 'RTE'])}
    CODES_IMPRIMES = set()   # seulement le code du total lui-même (TI = transferts de charges en révisé)
    IFRS_TOTAL = 'XB'; SORTIE = 'ca_pnb'


def code_total(M, mods):
    for m in mods:
        if m in TOTAL:
            c = TOTAL[m]
            if c in AJOUT and c not in M.CODES:
                M.CODES[c] = (AJOUT[c][0], [x for x in AJOUT[c][1] if x in M.CODES]); M.memo.clear()
                print(c, '=', ' + '.join(M.CODES[c][1]), flush=True)
            return c
    if IFRS_TOTAL in M.CODES: return IFRS_TOTAL
    return None


def reconstituer(g, M, c):
    """Somme des postes imprimés sous le total c, par l'arbre, ou None."""
    if c not in M.CODES: return None
    cov = sorted(M.cov(c))
    x = g.iloc[[0]].copy()
    x['id_ligne'] = -1; x['code_harmonise'] = c; x['couverture'] = '+'.join(cov)
    x['valeur'] = 0.0; x['valeur_fcfa'] = 0.0; x['ordre'] = g.ordre.max() + 1; x['anomalie_document'] = None
    A.S.pop(-1, None)
    r = [o for o in A.evaluer_tableau(pd.concat([g, x]), M) if o['id_total'] == -1]
    if not r or not r[0]['membres']: return None
    return dict(cp=r[0]['calcul'], formule=r[0]['formule_appliquee'], postes_absents=r[0]['postes_absents'], membres=r[0]['membres'])


def main():
    D = pd.read_parquet(__import__('os').environ.get('BRVM_PROPRE', '/tmp/propre') + '/etats_financiers_brvm.parquet')
    D['norme'] = D.modele_codes
    D = D[(D.etat == ETAT) & D.valeur.notna() & D.couverture.notna() & D.type_ligne.isna()].copy()
    D['facteur'] = (D.valeur_fcfa / D.valeur).where(D.valeur_fcfa.notna() & (D.valeur != 0))   # comme arbre.py
    D['valeur'] = D.valeur_fcfa.where(D.valeur_fcfa.notna(), D.valeur)
    G = ['document', 'ticker', 'exercice', 'etat', 'perimetre', 'norme', 'tableau']
    rec, ctl = [], []
    grp = list(D.groupby(G, dropna=False)); print(f'{len(grp)} tableaux ({ETAT})', flush=True)
    for n, (k, g) in enumerate(grp, 1):
        mods = A.module(k[5], ETAT, k[4])
        if not mods: continue
        M = A.grille(mods); c = code_total(M, mods)
        if not c: continue
        base = g.code_harmonise.fillna('').astype(str).map(lambda s: s.split('.')[0])
        imprime = g[base.isin(CODES_IMPRIMES | {c})]
        if len(imprime):   # contrôle : total retiré puis reconstitué
            v = imprime.sort_values('ordre').iloc[0]
            r = reconstituer(g[~base.isin(CODES_IMPRIMES | {c})], M, c)
            if r: ctl.append(dict(zip(G, k)) | r | dict(cp_imprime=abs(v.valeur) * A.S.get(v.id_ligne, 1), id_total=v.id_ligne, code=c))
        else:
            r = reconstituer(g, M, c)
            if r: rec.append(dict(zip(G, k)) | r | dict(code=c))
        if n % 200 == 0: print(f'   {n}/{len(grp)}', flush=True)
    pd.DataFrame(rec).to_csv(f'/tmp/gem/{SORTIE}_reconstitues.csv', index=False)
    C = pd.DataFrame(ctl); C.to_csv(f'/tmp/gem/{SORTIE}_controle.csv', index=False)
    print(f'reconstitués : {len(rec)} tableaux ; contrôle : {len(C)} tableaux', flush=True)


if __name__ == '__main__':
    main()
