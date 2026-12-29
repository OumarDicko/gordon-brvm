"""Corrige les dates de publication de donnees/donnees_papier.xlsx à partir du tableau vérifié, puis refait les dates de comptes_par_document
avec la règle du dépôt (brvm_ddm/dates.py, inchangée). Usage : python outils/appliquer_dates_verifiees.py . donnees/dates_verifiees.csv tout
SCENARIO : tout (corrections + dates ajoutées) ; corrections (les dates corrigées seulement).
À lancer une seule fois, sur le classeur d'avant la correction (commit 838247e) : c'est déjà fait dans ce dépôt."""
import sys, os
R, TAB, SC = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]; sys.path.insert(0, R)
import pandas as pd
from brvm_ddm.donnees import lire, ecrire
from brvm_ddm.dates import dater, charger_dates
F = pd.read_csv(TAB, parse_dates=['ancienne_date', 'date_finale']); assert F.document.is_unique
D, E = charger_dates(); C = lire('comptes_par_document', dates=['date_publication'])
A = F[F.statut.isin({'tout': ['corrigée', 'ajoutée'], 'corrections': ['corrigée']}[SC])]
A = A.rename(columns={'date_finale': 'date_verifiee', 'annee': 'exercice'}); print(SC, ':', A.statut.value_counts().to_dict()); assert A.date_verifiee.notna().all()
D = D.set_index('document'); n = {'corrigée': 0, 'ajoutée': 0}
infos = C.drop_duplicates('document').set_index('document')
for r in A.itertuples():
    src = f"vérifiée le 29/12/2026 ({r.source})"
    if r.document in D.index:
        av = D.at[r.document, 'date_publication']; m = str(D.at[r.document, 'methode_date'])
        D.at[r.document, 'date_publication'] = r.date_verifiee
        D.at[r.document, 'methode_date'] = f"{src} ; avant : {'' if pd.isna(av) else av.date()} ({m})"; n['corrigée'] += 1
    else:
        i = infos.loc[r.document] if r.document in infos.index else None
        D.loc[r.document, ['ticker', 'exercice', 'version', 'date_publication', 'methode_date']] = [r.societe, r.exercice, None if i is None else i.version, r.date_verifiee, src]; n['ajoutée'] += 1
D = D.reset_index().sort_values(['ticker', 'exercice', 'document']); D['exercice'] = D.exercice.astype(int); D['date_publication'] = pd.to_datetime(D.date_publication)
# dates prises sur un titre seulement proche, mais confirmées par une deuxième lecture : elles redeviennent utilisables (la règle « titre proche » les écartait)
if SC == 'tout':
    ok = set(F[F.statut.eq('inchangée, confirmée')].document)
    for d_ in D.index[D.methode_date.fillna('').str.startswith('titre proche') & D.document.isin(ok)]:
        assert D.at[d_, 'date_publication'] == F.set_index('document').ancienne_date[D.at[d_, 'document']]
        D.at[d_, 'methode_date'] = 'vérifiée le 29/12/2026 (deuxième lecture) ; avant : ' + str(D.at[d_, 'methode_date']); print('confirmée, réadmise :', D.at[d_, 'document'])
print(n)
colonnes = list(C.columns); X = dater(C.drop(columns=['date_publication', 'source_date']), D, E)[colonnes]
ch = C[['ticker', 'exercice', 'document', 'perimetre', 'norme', 'date_publication', 'source_date', 'resultat_courant']].copy()
ch['date_apres'] = X.date_publication; ch['source_apres'] = X.source_date
ch = ch[(ch.date_publication.fillna(pd.Timestamp(0)) != ch.date_apres.fillna(pd.Timestamp(0))) | (ch.source_date.fillna('') != ch.source_apres.fillna(''))]
print('lignes de comptes changées', len(ch))
X = X.sort_values(['ticker', 'exercice', 'perimetre', 'date_publication'], kind='stable').reset_index(drop=True)
ecrire('dates_documents', D); ecrire('comptes_par_document', X)
ch.to_csv(os.path.join(R, f'lignes_changees_{SC}.csv'), index=False)
