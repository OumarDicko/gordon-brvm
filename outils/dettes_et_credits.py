"""Extrait de la base propre des états financiers (b427) les lignes de bilan dont le papier a besoin, et les range dans
donnees/donnees_papier.xlsx, pour que les scripts du papier ne lisent rien hors du dépôt (20/12/2026) :
- feuille dettes_bilan : lignes de dettes financières, trésorerie passif et provisions des sociétés non bancaires,
  lues par reproduction/beta/beta.py (bêta réendetté) ;
- feuille credits_clientele : crédits à la clientèle des banques (PRA06, B02), lus par moteur_papier/dividende_eco.py (annexe E.4).
Usage : BRVM_PROPRE=<dossier de la base propre> python3 outils/dettes_et_credits.py"""
import os, sys, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R))
from brvm_ddm.donnees import ecrire
SRC = Path(os.environ.get('BRVM_PROPRE', '/tmp/propre')) / 'etats_financiers_brvm.parquet'
print('1/3 lecture de la base propre', SRC, flush=True)
P = pd.read_parquet(SRC, columns=['id_ligne', 'document', 'ticker', 'exercice', 'perimetre', 'norme', 'etat', 'code_harmonise', 'couverture',
                                  'valeur_fcfa', 'copie_dans_document', 'tableau', 'type_tableau', 'colonne', 'libelle_imprime'])
P['base'] = P.code_harmonise.astype(str).str.replace(r'\.\d+$', '', regex=True)
DETTES = ['DA', 'DB', 'DC', 'DD', 'DF', 'DT', 'DQ', 'DR', 'DS', 'I_EMP_C', 'I_LOC_C', 'I_LOC', 'DF_G01', 'DD_G01', 'DD_G03', 'DA_G01', 'DA_G02']
d = P[(P.etat == 'bilan') & P.base.isin(DETTES)].drop(columns=['colonne'])   # ordre des lignes de la base gardé : beta.py prend la première ligne d'un code
print(f'2/3 dettes_bilan : {len(d)} lignes, {d.document.nunique()} documents', flush=True); ecrire('dettes_bilan', d)
c = P[P.code_harmonise.isin(['PRA06', 'B02'])].drop(columns=['base'])
print(f'3/3 credits_clientele : {len(c)} lignes, {c.ticker.nunique()} banques', flush=True); ecrire('credits_clientele', c)
