"""Trois classements simples sur l'échantillon du modèle principal (mêmes titres-mois), lus par calc_v8b.py et secteurs_v8.py :
_benef_cours (bénéfice courant / cours), _div_cours (dividende du modèle / cours), _payout_un_meme (Gordon avec 100 % distribué,
réduit aux titres-mois du modèle principal). Mêmes définitions que verification/variantes_du_modele.py. Ajouté le 20/12/2026 (les anciens fichiers
venaient d'une base antérieure)."""
import os, pandas as pd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reproduction', 'moteur', 'variantes_base')
P = pd.read_csv(os.path.join(D, 'gordon_dernier_benef_courant.csv'))
ok = P.potentiel.notna()
b = P.copy(); b['potentiel'] = (b.eps / b.cours).where(ok); b.to_csv(os.path.join(D, '_benef_cours.csv'), index=False)
d = P.copy(); d['potentiel'] = (d.dps / d.cours).where(ok); d.to_csv(os.path.join(D, '_div_cours.csv'), index=False)
U = pd.read_csv(os.path.join(D, 'gordon_payout_un.csv')); cle = set(zip(P.ticker[ok], P.mois[ok]))
U.loc[[k not in cle for k in zip(U.ticker, U.mois)], 'potentiel'] = float('nan'); U.to_csv(os.path.join(D, '_payout_un_meme.csv'), index=False)
print('fichiers écrits :', int(b.potentiel.notna().sum()), int(d.potentiel.notna().sum()), int(U.potentiel.notna().sum()))
