"""Contrôle : chaque valorisation s'appuie sur un seul compte de résultat et chaque bêta réendetté sur un seul bilan (24/12/2026).

Un jeu de comptes = document + société + périmètre + norme. Lit seulement le dépôt (et la base propre si BRVM_PROPRE existe).
A. une seule ligne par société et par mois ;                 B. bénéfice : toutes ses lignes sources dans un seul état imprimé ;
C. dette : recalculée ici, lignes d'un seul bilan imprimé ;  D. le bilan et le compte de résultat viennent du même jeu de comptes ;
E. aucun montant du bénéfice ou de la dette compté deux fois.
A, B, C et E arrêtent le programme. D est listé dans un_seul_etat.csv : un écart peut être normal (rapport sans bilan détaillé)."""
import os, re, sys
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parent.parent; os.chdir(R)
K = ['document', 'ticker', 'perimetre', 'norme']
X = pd.read_excel('donnees/donnees_papier.xlsx', sheet_name=['comptes_par_document', 'dettes_bilan'])
C, D = X['comptes_par_document'], X['dettes_bilan']
G = pd.read_csv('reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv').dropna(subset=['potentiel'])
B = pd.read_csv('reproduction/beta/beta_final_mensuel.csv')
err = []
def etape(nom, mauvais, n):
    print(f'{nom} : {n} contrôlés, {len(mauvais)} en défaut', flush=True)
    for x in list(mauvais)[:12]: print('     ', x)
    if len(mauvais): err.append(nom)

# A
etape('A1. une valorisation par société et par mois', G[G.duplicated(['ticker', 'mois'])][['ticker', 'mois']].values.tolist(), len(G))
etape('A2. un bêta par société et par mois', B[B.duplicated(['ticker', 'mois'])][['ticker', 'mois']].values.tolist(), len(B))
etape('A3. une ligne par jeu de comptes', C[C.duplicated(K)][K].values.tolist(), len(C))

# plusieurs comptes de résultat du même jour : la règle du moteur (rectificatif, HAO, précision, nom) doit désigner celui utilisé
j = C[C.resultat_courant.notna() & C.date_publication.notna() & ~(C.norme.eq('IFRS') & C.perimetre.eq('social'))].copy()
rn = j.resultat_net.fillna(0).round()
j = j.assign(a=j.document.str.contains('rectificatif|annule et remplace', case=False), b=j.resultat_hao.notna() | j.elements_non_courants.fillna(0).ne(0), c=(rn % 1e3 != 0).astype(int) + (rn % 1e6 != 0).astype(int))
j = j.sort_values(['a', 'b', 'c', 'document']); J = ['ticker', 'exercice', 'perimetre', 'date_publication']; memes = j[j.duplicated(J, keep=False)]
ecartes = set(map(tuple, memes[memes.duplicated(J, keep='last')][['document', 'ticker', 'perimetre']].values))
mal = [x for x in G[['document', 'ticker', 'perimetre']].drop_duplicates().itertuples(index=False, name=None) if x in ecartes]
etape('A5. comptes publiés le même jour : le bon document est retenu', mal, memes.groupby(J).ngroups)

# jeu de comptes du bénéfice : comptes sociaux en deux normes, SYSCOHADA (règle du moteur)
c = C[C.resultat_courant.notna()].assign(ifrs=lambda d: d.norme.eq('IFRS') & d.perimetre.eq('social')).sort_values('ifrs').drop_duplicates(['document', 'ticker', 'perimetre'])
V = G.merge(c[K + ['exercice', 'resultat_net', 'resultat_courant', 'resultat_courant_emplacement']], on=['document', 'ticker', 'perimetre'], how='left', suffixes=('', '_c'))
etape('A4. jeu de comptes retrouvé', V[V.norme.isna()][['ticker', 'mois', 'document']].values.tolist(), len(V))
U = V.drop_duplicates(K)

# B et E : lignes sources du bénéfice
pr = Path(os.environ.get('BRVM_PROPRE', '/tmp/propre')) / 'etats_financiers_brvm.parquet'
P = pd.read_parquet(pr).set_index('id_ligne') if pr.exists() else None
plusieurs, normal, autre, double = [], [], [], []
for r in U.itertuples():
    ids = [int(x) for x in re.findall(r'ligne (\d+)', str(r.resultat_courant_emplacement))]
    if len(ids) != len(set(ids)): double.append((r.ticker, r.document[:70], ids))
    if P is None: continue
    q = P.loc[ids]
    if len(q[K].drop_duplicates()) > 1 or q.document.ne(r.document).any(): autre.append((r.ticker, r.document[:70]))
    e = q.assign(tableau=q.tableau.fillna(0))[['etat', 'tableau']].drop_duplicates()
    if len(e) > 1:
        # deux cas normaux : charges et produits sur deux pages (banques, plan de 1996) ; ou le même résultat net imprimé dans les deux tableaux
        moitie = r.norme == 'PCB UMOA 1996' and {x[0] for x in q.code_harmonise.astype(str)} <= {'T', 'X'}
        s_ = P[(P.document == r.document) & (P.ticker == r.ticker) & (P.perimetre == r.perimetre) & (P.norme == r.norme) & (P.etat == 'resultat')]
        s_ = s_.assign(t=s_.tableau.fillna(0)); rn = abs(r.resultat_net)
        partout = all(((s_[s_.t == t].valeur_fcfa.abs() - rn).abs() <= max(1e6, rn * 1e-3)).any() for t in e.tableau)
        normal.append((r.ticker, int(r.exercice), 'charges et produits sur deux pages' if moitie else 'même résultat net dans les deux tableaux')) if moitie or partout else plusieurs.append((r.ticker, int(r.exercice), r.norme, r.document[:60], e.values.tolist()))
etape('B1. bénéfice pris dans un seul document, périmètre et norme', autre, len(U))
etape('B2. bénéfice pris dans un seul tableau imprimé', plusieurs, len(U))
print('     normaux :', normal)
etape('E1. aucune ligne du bénéfice comptée deux fois', double, len(U))

# C : dette recalculée à part
b = B[B.document_dette.notna()].copy()   # tous les bêtas réendettés, même les mois sans valorisation
b[['document', 'perimetre', 'norme', 'lecture']] = b.document_dette.str.extract(r'^(.*) \((social|consolidé), ([^,]+), (.*)\)$').values
u = b.drop_duplicates(K)
D['base'] = D.code_harmonise.astype(str).str.replace(r'\.\d+$', '', regex=True); D['tableau'] = pd.to_numeric(D.tableau, errors='coerce').fillna(0)
D = D[(D.etat == 'bilan') & ~D.copie_dans_document.fillna(False).astype(bool) & (D.valeur_fcfa.fillna(0) != 0)]
tab, dd, deux = [], [], []
CODES = {'IFRS': ['DA', 'DB', 'I_EMP_C', 'I_LOC_C', 'I_LOC', 'DR']}
TOUS = ['DA', 'DB', 'DT', 'DQ', 'DR', 'DS', 'I_EMP_C', 'I_LOC_C', 'I_LOC']
for r in u.itertuples():
    g = D[(D.document == r.document) & (D.ticker == r.ticker) & (D.perimetre == r.perimetre) & (D.norme == r.norme) & D.base.isin(TOUS)]
    rs = (g.tableau >= 20) | g.type_tableau.eq('résumé du rapport'); g = g if rs.all() else g[~rs]
    # le bilan qui détaille le plus la dette, un seul par document ; puis la somme doit être exactement la dette utilisée
    div = D[(D.document == r.document) & (D.ticker == r.ticker) & (D.perimetre == r.perimetre) & (D.norme == r.norme) & (D.base == 'DC') & ~D.libelle_imprime.fillna('').str.contains('provis', case=False)] if r.norme == 'SYSCOHADA 1998' else D.iloc[:0]   # dettes financières diverses du plan de 1998
    n = g.tableau.value_counts()
    if len(n): div = div[div.tableau == min(n[n == n.max()].index)]
    if len(n) > 1: deux.append((r.ticker, int(r.exercice_dette), r.norme)); g = g[g.tableau == min(n[n == n.max()].index)]
    if r.norme == 'IFRS': g = g[g.base.isin(CODES['IFRS'])]
    elif (g.base == 'DT').any(): g = g[~g.base.isin(['DQ', 'DR', 'DS'])]   # le total de la trésorerie, pas son détail
    g = pd.concat([g, div])
    if r.lecture == 'détaillé':
        s_ = g.drop_duplicates(['code_harmonise', 'couverture']).valeur_fcfa.abs().sum()
        if abs(s_ - r.dette) > 1: tab.append((r.ticker, int(r.exercice_dette), r.norme, r.document[:60], 'un seul bilan', round(s_ / 1e6), 'utilisée', round(r.dette / 1e6)))
    x = g[g.duplicated('valeur_fcfa', keep=False)]
    if len(x): dd.append((r.ticker, int(r.exercice_dette), r.norme, r.document[:60], [(a, b_, l[:35], round(v / 1e6)) for a, b_, l, v in zip(x.code_harmonise, x.couverture, x.libelle_imprime.fillna(''), x.valeur_fcfa)]))
    if len(g[K].drop_duplicates()) > 1: tab.append((r.ticker, 'plusieurs jeux', r.document))
print('     dettes recalculées :', int((u.lecture == 'détaillé').sum()), '| lues sur un total résumé :', int((u.lecture != 'détaillé').sum()))
etape('C1. dette prise dans un seul bilan imprimé', tab, len(u))
print('     documents qui impriment deux bilans :', deux)
etape('E2. aucun montant de dette présent deux fois', dd, len(u))

# D
m = b.merge(V[['ticker', 'mois', 'exercice', 'document', 'perimetre', 'norme']], on=['ticker', 'mois'], suffixes=('_bilan', '_resultat'))
m['cause'] = ''
for k, n in [('document', 'autre document'), ('norme', 'autre norme'), ('perimetre', 'autre périmètre')]: m.loc[m[k + '_bilan'] != m[k + '_resultat'], 'cause'] += n + ' ; '
m.loc[m.exercice_dette != m.exercice, 'cause'] += 'autre exercice ; '
q = m[m.cause != '']
q = q.groupby(['ticker', 'exercice', 'exercice_dette', 'cause', 'document_resultat', 'norme_resultat', 'perimetre_resultat', 'document_bilan', 'norme_bilan', 'perimetre_bilan']).agg(mois=('mois', 'size'), de=('mois', 'min'), a=('mois', 'max'), dette=('dette', 'first')).reset_index()
q.to_csv('verification/un_seul_etat.csv', index=False)
print(f"D. même jeu de comptes pour le bilan et le résultat : {len(m)} mois contrôlés, {int(q.mois.sum())} mois à expliquer ({len(q)} cas)")
print(q.groupby('cause').mois.agg(['size', 'sum']).to_string())
if err: sys.exit('EN DÉFAUT : ' + ' | '.join(err))
print('Contrôle réussi.')
