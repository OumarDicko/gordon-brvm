"""Capitaux propres part du groupe reconstitués, comptes consolidés au plan comptable bancaire de 1996 (décision d'Oumar, 20/12/2026 :
« si on a les détails pour calculer, on n'invente pas »).

Le modèle PCB 1996 consolidé imprime le total du passif mais pas le total des capitaux propres ; il imprime la part du groupe
des réserves consolidées (KRCOG) et du résultat (KRESG). Part du groupe = capital (L66) + primes (L50) + réserves part du
groupe (KRCOG) + écarts de réévaluation (L59) + report à nouveau (L70) + provisions réglementées (L35) + résultat part du
groupe (KRESG), comme le total PCB 1996 des comptes sociaux (outils/reconstituer_totaux.py), sans le FRBG.
Pris seulement si le capital, KRCOG et KRESG sont imprimés et si la part du groupe n'est pas imprimée.
Sortie : lignes ajoutées à la feuille capitaux_propres_reconstitues (périmètre consolidé, code KCPG).
"""
import sys, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R))
from brvm_ddm.donnees import lire, ecrire
POSTES = ['L66', 'L50', 'KRCOG', 'L59', 'L70', 'L35', 'KRESG']
P = pd.read_parquet(__import__('os').environ.get('BRVM_PROPRE', '/tmp/propre') + '/etats_financiers_brvm.parquet')
c = P[(P.perimetre == 'consolidé') & (P.modele_codes == 'PCB UMOA 1996') & (P.etat == 'bilan') & P.type_ligne.isna()].copy()
c['cb'] = c.code_harmonise.astype(str).str.split('.').str[0]
rows = []
for (d, t), g in c.groupby(['document', 'ticker']):
    if g.cb.isin(['KCPG', 'I_CP_GRP']).any() or not {'L66', 'KRCOG', 'KRESG'} <= set(g.cb): continue
    m = g[g.cb.isin(POSTES)].drop_duplicates('cb')
    rows.append(dict(document=d, ticker=t, exercice=int(g.exercice.iloc[0]), perimetre='consolidé', modele_codes='PCB UMOA 1996',
                     tableau=0, code='KCPG', cp=float(m.valeur_fcfa.sum()), formule=' + '.join(m.cb), membres=' '.join(m.id_ligne.astype(str))))
N = pd.DataFrame(rows); print(N[['document', 'cp', 'formule']].to_string())
cpr = lire('capitaux_propres_reconstitues'); cpr = cpr[~((cpr.perimetre == 'consolidé') & (cpr.code == 'KCPG'))]
ecrire('capitaux_propres_reconstitues', pd.concat([cpr, N], ignore_index=True))
