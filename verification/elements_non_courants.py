"""Tableau des éléments non courants (annexe A.2) : nombre de documents dont l'élément retiré n'est pas nul (SYSCOHADA :
résultat HAO ; plan bancaire de 1996 : résultat exceptionnel) et nombre de lignes retirées par groupe (IFRS, plan bancaire révisé).
Lit seulement donnees/donnees_papier.xlsx (20/12/2026)."""
import os, pandas as pd
R = os.environ.get('BRVM_DDM') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
x = pd.ExcelFile(os.path.join(R, 'donnees', 'donnees_papier.xlsx'))
c = x.parse('comptes_par_document'); nc = x.parse('non_courants')
sy = c[c.norme.isin(['SYSCOHADA 1998', 'SYSCOHADA révisé'])]; pcb = c[c.norme == 'PCB UMOA 1996']
print('SYSCOHADA, documents dont le résultat HAO n\'est pas nul :', int((sy.resultat_hao.fillna(0) != 0).sum()))
print('Plan bancaire de 1996, documents dont le résultat exceptionnel n\'est pas nul :', int((pcb.resultat_hao.fillna(0) != 0).sum()))
for (g, n), d in nc.groupby(['groupe', 'norme']): print(f'groupe {g} ({n}) : {len(d)} lignes, {d.ticker.nunique()} sociétés, {d.document.nunique()} documents')
