import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
from pathlib import Path
"""Modèle de Damodaran (damodaran_final.py) branché sur la base propre des états financiers.

Formules du modèle inchangées. Seules les sources changent :
- résultat net, capitaux propres, chiffre d'affaires / PNB : base propre (brvm-ddm, fondamentaux + dates) ;
- à chaque mois, seulement les documents déjà publiés ; consolidé part du groupe s'il est sorti, sinon social ;
  la version publiée en dernier remplace l'ancienne ;
- dernier exercice connu : le plus récent exercice qui a un document publié à la date.
Usage : python lancer_base.py NOM '{"gordon": true, ...}'  (options de damodaran_variantes.py ; sortie : variantes_base/NOM.csv)
"""
import sys, time, json, os
import pandas as pd
t0 = time.time()
print("1/4 chargement du modèle", flush=True)
exec(open(RACINE+'/moteur_papier/damodaran_variantes.py').read())
NOM = sys.argv[1]; OPT.update(json.loads(sys.argv[2])); print('variante', NOM, OPT, flush=True)
_PXm = PX.assign(k=PX.date.dt.to_period('M')).groupby(['symbole', 'k']).agg(c=('cloture', 'last'), d=('date', 'last'))
def cours(t, d):
    k = (t, pd.Timestamp(d).to_period('M'))
    return (_PXm.loc[k, 'c'], _PXm.loc[k, 'd']) if k in _PXm.index else (None, None)

print("2/4 chargement de la base propre et de la liste des sociétés", flush=True)
sys.path.insert(0, RACINE)
from brvm_ddm import references as REF
# nombre d'actions actuel (brvm.org, 27/11/2026), pays et catégorie : liste de references.py
SH26 = {t: REF.actions_actuelles(t) for t in REF.SOCIETES}
PAYS = {t: REF.pays(t).lower() for t in REF.SOCIETES}
ARCH = {t: 'BANQUE' if REF.est_banque(t) else 'AUTRE' for t in REF.SOCIETES}
# table pour le code (feuille comptes_par_document de donnees/donnees_papier.xlsx, outils/table_code.py) : une ligne par document publié
from brvm_ddm.donnees import lire as _lire
BASE = _lire('comptes_par_document', dates=['date_publication'])
BASE = BASE.rename(columns={'chiffre_affaires': 'ca', 'produit_net_bancaire': 'pnb', 'resultat_net': 'rn', 'resultat_hao': 'hao',
                            'elements_non_courants': 'non_courant', 'resultat_courant': 'rn_courant', 'capitaux_propres': 'cp',
                            'source_resultat_net': 'source_rn', 'source_capitaux_propres': 'source_cp', 'source_chiffre_affaires': 'source_ca'})
BASE['rn_hors_hao'] = BASE.rn - BASE.hao.fillna(0)
BASE = BASE[BASE.date_publication.notna()].copy()
BASE = BASE[BASE[['rn', 'cp', 'ca', 'pnb']].notna().any(axis=1)]   # jeu de comptes sans aucun montant utile (tableau des flux seul, codé dans un autre modèle)
BASE['conso'] = (BASE.perimetre == 'consolidé').astype(int)
# plusieurs documents du même jour pour le même exercice et le même périmètre : le dernier de la liste est retenu, donc on range dans cet ordre
# (24/12/2026) : un rectificatif passe avant l'original ; puis l'état qui donne le résultat HAO ou les éléments non courants ; puis le montant le
# plus précis (franc, millier, million) ; puis le nom du document, pour que l'ordre du classeur ne compte jamais
BASE['_rect'] = BASE.document.str.contains('rectificatif|annule et remplace', case=False).astype(int)
BASE['_hao'] = (BASE.hao.notna() | BASE.non_courant.fillna(0).ne(0)).astype(int)
_r = BASE.rn.fillna(0).round(); BASE['_prec'] = (_r % 1e3 != 0).astype(int) + (_r % 1e6 != 0).astype(int)
BASE = BASE.sort_values(['ticker', 'exercice', 'conso', 'date_publication', '_rect', '_hao', '_prec', 'document'], kind='stable').drop(columns=['_rect', '_hao', '_prec'])
PAR_TITRE = {t: g for t, g in BASE.groupby('ticker')}

# date de la première publication utilisable de chaque exercice (règle du dividende de ex-1 gardé 9 mois)
PREMIERE = {t: g.groupby('exercice').date_publication.min().to_dict() for t, g in BASE.groupby('ticker')}

def _connus(t, m):
    g = PAR_TITRE.get(t)
    if g is None: return None
    g = g[g.date_publication <= m]
    if not len(g): return None
    # périmètre : consolidé s'il est déjà publié pour l'exercice, sinon social ; puis, pour chaque montant, le dernier
    # document publié qui le contient (un rapport d'activité sans résultat net ne l'efface pas)
    c = g.groupby('exercice').conso.transform('max')
    g = g[g.conso == c]
    # comptes sociaux publiés en IFRS et en SYSCOHADA : SYSCOHADA, où les résultats non courants (HAO) se lisent (décision d'Oumar, 20/12/2026)
    loc = g.groupby('exercice').norme.transform(lambda s: (s != 'IFRS').any())
    g = g[~((g.conso == 0) & (g.norme == 'IFRS') & loc)]
    der = g.groupby('exercice', as_index=False).last()   # dernière valeur non vide de chaque colonne
    # Rattacher la référence au résultat effectivement utilisé, sans modifier la sélection
    # des montants. Un rapport plus récent peut ne contenir que le bilan.
    col = 'rn_courant' if OPT.get('rn_courant') else ('rn_hors_hao' if OPT.get('rn_hors_hao') else 'rn')
    docs = g.drop_duplicates('exercice', keep='last').set_index('exercice')
    source = g[g[col].notna()].drop_duplicates('exercice', keep='last').set_index('exercice')
    doc = docs.loc[:, ['document', 'perimetre', 'source_rn', 'source_date', 'date_publication']].copy()
    doc.loc[source.index, :] = source[doc.columns]
    return der.drop(columns=['document', 'perimetre', 'source_rn', 'source_date', 'date_publication']).join(doc, on='exercice')

def _m(x): return None if pd.isna(x) else float(x) / 1e6

def valoriser_base(t, m):
    global RN, CP, CA, PNB, dernier_exercice, date_pub
    m = pd.Timestamp(m); g = _connus(t, m)
    if g is None: return dict(ticker=t, mois=m.strftime('%Y-%m'))
    col = 'rn_courant' if OPT.get('rn_courant') else ('rn_hors_hao' if OPT.get('rn_hors_hao') else 'rn')   # 13/12 : résultat sans les HAO
    RN = {(t, int(r.exercice)): _m(getattr(r, col)) for r in g.itertuples() if pd.notna(getattr(r, col))}
    CP = {(t, int(r.exercice)): _m(r.cp) for r in g.itertuples() if pd.notna(r.cp)}
    CA = {(t, int(r.exercice)): _m(r.ca) for r in g.itertuples() if pd.notna(r.ca)}
    PNB = {(t, int(r.exercice)): _m(r.pnb) for r in g.itertuples() if pd.notna(r.pnb)}
    ex = int(g.exercice.max()); doc = g[g.exercice == ex].iloc[0]
    dernier_exercice = lambda t_, m_: (ex, doc.source_date)
    premiere = PREMIERE.get(t, {})
    date_pub = lambda t_, e_: (premiere.get(int(e_), pd.Timestamp('2100-01-01')), 'date du document')
    out = valoriser_damodaran(t, m)
    out.update(document=doc.document, perimetre=doc.perimetre, source_rn=doc.source_rn, date_document=doc.date_publication.date())
    return out

titres = sorted(ARCH); mois = pd.date_range('2015-01-31', '2026-11-30', freq='ME'); rows = []   # 21/12/2026 : début en janvier 2015 (primes pays de Damodaran)
print(f"3/4 valorisation : {len(titres)} titres x {len(mois)} mois", flush=True)
for i, t in enumerate(titres, 1):
    for m in mois:
        try: rows.append(valoriser_base(t, m))
        except Exception as e: rows.append(dict(ticker=t, mois=m.strftime('%Y-%m'), erreur=str(e)[:80]))
    if i % 8 == 0 or i == len(titres): print(f"   {i}/{len(titres)} ({round(time.time()-t0)} s)", flush=True)
V = pd.DataFrame(rows); os.makedirs(RACINE+'/reproduction/moteur/variantes_base', exist_ok=True); V.to_csv(f'{RACINE}/reproduction/moteur/variantes_base/{NOM}.csv', index=False)
print(f"4/4 {V.potentiel.notna().sum()} potentiels | erreurs {V.get('erreur', pd.Series(dtype=str)).notna().sum()} | "
      f"modèles : {V.modele.value_counts().to_dict()}", flush=True)
