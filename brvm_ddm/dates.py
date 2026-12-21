"""Date de publication de chaque document, et valeurs connues à une date donnée.

Règles (décisions d'Oumar, 13/12/2026) :
- une valeur n'est utilisée qu'à partir de la date de publication de son document ;
- un document non daté n'est pas utilisé si une autre version du même exercice est datée ;
- un exercice sans aucun document daté prend la date de première publication de l'exercice
  (feuille dates_exercices de donnees/donnees_papier.xlsx), notée « document non daté, date de l'exercice » ;
- une date de document est écartée si elle est antérieure à la clôture de l'exercice, ou si elle vient d'un
  rapprochement par titre seulement proche (il a pris des pages d'autres sociétés : CIE pour Crown Siem 2017…) ;
- périmètre : à la date donnée, consolidé part du groupe s'il est déjà publié, sinon social.
"""
from pathlib import Path
import pandas as pd

DON = Path(__file__).resolve().parent.parent / 'donnees'


def charger_dates():
    from brvm_ddm.donnees import lire
    d = lire('dates_documents', dates=['date_publication'])
    e = lire('dates_exercices', dates=['date_retenue'])
    return d, e.set_index(['ticker', 'exercice']).date_retenue


def dater(R, dates_doc=None, dates_ex=None):
    """Ajoute date_publication et source_date à chaque document de R (sortie de fondamentaux.retenus ou équivalent)."""
    if dates_doc is None:
        dates_doc, dates_ex = charger_dates()
    R = R.copy()
    R['exercice'] = R.exercice.astype(int)
    dd = dates_doc.drop_duplicates('document').set_index('document')
    proche = dd.methode_date.fillna('').str.startswith('titre proche')
    dd = dd.date_publication.where(~proche)
    R['date_publication'] = R.document.map(dd)
    avant = R.date_publication <= pd.to_datetime(R.exercice.astype(str) + '-12-31')
    R.loc[avant, 'date_publication'] = pd.NaT
    R['source_date'] = R.date_publication.notna().map({True: 'date du document', False: None})
    datee = R[R.date_publication.notna()].groupby(['ticker', 'exercice']).size()
    for i in R.index[R.date_publication.isna()]:
        cle = (R.at[i, 'ticker'], R.at[i, 'exercice'])
        if cle in datee.index:
            R.at[i, 'source_date'] = 'non utilisé : autre version du même exercice datée'
        elif cle in dates_ex.index and pd.notna(dates_ex[cle]):
            R.at[i, 'date_publication'] = dates_ex[cle]
            R.at[i, 'source_date'] = "document non daté, date de l'exercice"
        else:
            R.at[i, 'source_date'] = 'non utilisé : aucune date'
    return R


def connu(D, ticker, exercice, date):
    """Ligne du document retenu pour (ticker, exercice) à la date donnée, ou None.

    Parmi les documents déjà publiés : les consolidés s'il y en a, sinon les sociaux ;
    puis, pour chaque montant, la dernière version publiée qui le contient (une version plus récente remplace
    l'ancienne ; un document qui n'imprime pas un montant ne l'efface pas).
    """
    s = D[(D.ticker == ticker) & (D.exercice == exercice) & (D.date_publication <= pd.Timestamp(date))]
    if s.empty:
        return None
    if (s.perimetre == 'consolidé').any():
        s = s[s.perimetre == 'consolidé']
    s = s.sort_values('date_publication')
    r = s.ffill().iloc[-1].copy()
    for c in ['document', 'version', 'date_publication', 'source_date']:
        if c in s: r[c] = s[c].iloc[-1]
    return r
