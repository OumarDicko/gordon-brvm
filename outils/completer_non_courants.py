"""Complète la feuille non_courants_ifrs_candidats pour les documents IFRS entrés dans la base après le premier tri.

Règles déjà en vigueur (en-tête de outils/non_courants.py), appliquées ici par programme :
  - une ligne « autres produits / charges » imprimée entre le résultat opérationnel courant et le résultat opérationnel
    est non courante (décision 3) ;
  - une ligne dont le libellé dit « non courant », « restructuration » ou « cession de titres et d'activités » l'est aussi (décision 2) ;
  - « autres produits / charges d'exploitation », imprimés avant le résultat opérationnel courant, sont gardés (décision 5).
Une décision existante n'est changée que si la même ligne est imprimée dans l'intervalle (une ligne : SODECI 2023, comptes individuels).
À lancer avant outils/regenerer_donnees.py. Usage : BRVM_PROPRE=... python3 outils/completer_non_courants.py
"""
import os, sys
from pathlib import Path
import pandas as pd
RACINE = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(RACINE)); os.chdir(RACINE)
from brvm_ddm.donnees import lire, ecrire
D3 = '3 imprimé entre le résultat opérationnel courant et le résultat opérationnel'
D2, D5 = '2 non courant par nature', '5 autres produits / charges sans distinction'

C = lire('non_courants_ifrs_candidats')
P = pd.read_parquet(Path(os.environ.get('BRVM_PROPRE', '/tmp/propre')) / 'etats_financiers_brvm.parquet')
I = P[P.norme.astype(str).str.contains('IFRS') & (P.etat == 'resultat') & P.type_ligne.isna()
      & P.perimetre.isin(['social', 'consolidé']) & (P.valeur_fcfa.fillna(0) != 0)].copy()
I['c'] = I.code_harmonise.fillna('').astype(str).str.split('.').str[0].fillna('')
# comptes_par_document range un document par exercice : un document qui en imprime plusieurs (Tractafric, 2018 à 2023) mélangerait les années
I = I[I.groupby('document').exercice.transform('nunique') == 1]
AUTRES = ['I_PAUT', 'I_ROP_AUT']
nature = I.libelle_imprime.fillna('').str.contains(r"non courant|restructuration|cession de titres et d[’']activit", case=False)
trouve = {}
for _, t in I.sort_values(['page', 'ordre']).groupby(['document', 'exercice', 'perimetre', 'tableau'], dropna=False):
    roc = [i for i, x in enumerate(t.c) if x.startswith('I_ROC_G')]
    rop = [i for i, x in enumerate(t.c) if x.startswith('I_ROP_G')]
    for i, r in enumerate(t.itertuples()):
        if r.c not in AUTRES: continue
        apres = [x for x in rop if x > i]
        avant = [x for x in roc if x < i]
        if nature[r.Index]: trouve[r.id_ligne] = D2
        elif avant and apres and apres[0] - avant[-1] <= 3: trouve[r.id_ligne] = D3   # au plus deux lignes entre les deux totaux
        elif 'exploitation' in str(r.libelle_imprime).lower(): trouve[r.id_ligne] = D5
connu = C.set_index('id_ligne').decision
change = [i for i, d in trouve.items() if i in connu.index and d == D3 and connu[i].startswith('5')]
C.loc[C.id_ligne.isin(change), 'decision'] = D3
neuf = I[I.id_ligne.isin([i for i in trouve if i not in connu.index])]
neuf = neuf.assign(decision=neuf.id_ligne.map(trouve))[C.columns]
print('décisions changées :', C[C.id_ligne.isin(change)][['ticker', 'exercice', 'libelle_imprime', 'valeur_fcfa']].to_string(index=False, header=False))
print('lignes ajoutées :', len(neuf)); print(neuf.groupby(['decision', 'ticker', 'exercice']).size().to_string())
autres = I[I.id_ligne.isin(set(I[I.c.isin(AUTRES)].id_ligne) - set(connu.index) - set(trouve))]
print('laissées sans décision (gardées dans le résultat) :', autres.groupby(['ticker', 'libelle_imprime']).size().to_dict())
ecrire('non_courants_ifrs_candidats', pd.concat([C, neuf], ignore_index=True).sort_values(['ticker', 'exercice', 'document', 'page', 'ordre'], kind='stable'))
