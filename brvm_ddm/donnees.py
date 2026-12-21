"""Lecture et écriture des tables de donnees/donnees_papier.xlsx (une feuille par table, feuille lisez_moi)."""
from pathlib import Path
import pandas as pd

CLASSEUR = Path(__file__).resolve().parent.parent / 'donnees' / 'donnees_papier.xlsx'


def lire(feuille, dates=()):
    """Une feuille du classeur ; les colonnes de `dates` sont converties en dates."""
    d = pd.read_excel(CLASSEUR, sheet_name=feuille)
    for c in dates:
        d[c] = pd.to_datetime(d[c])
    return d


def ecrire(feuille, table):
    """Remplace une feuille du classeur, sans toucher aux autres."""
    with pd.ExcelWriter(CLASSEUR, engine='openpyxl', mode='a', if_sheet_exists='replace') as w:
        table.to_excel(w, sheet_name=feuille, index=False)
