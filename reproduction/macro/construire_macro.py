"""Construit macro_mensuel.csv (taux sans risque, prime mature, prime de chaque pays de l'UEMOA et voisins, fin de chaque mois)
et la prime des groupes multi-pays (../pond_pays/crp_holdings_pib_mensuel.csv), à partir :
- des primes lues dans chaque fichier de Damodaran : crp_par_pays_edition.csv (12 pays) et ../pond_pays/crp_extraction_brute.csv ;
- de la date de mise à jour écrite dans chaque fichier : ../damo/dates_editions.csv (dates_editions.py).
Pour la fin de chaque mois, l'édition retenue est la dernière mise à jour au plus tard ce jour-là (21/12/2026 ;
avant : déduite du nom du fichier, ce qui donnait les primes un an trop tôt).
Le test commence en janvier 2015 : avant, Damodaran ne donne pas de prime pour la Côte d'Ivoire, le Mali, le Niger,
le Togo, la Guinée-Bissau, la Guinée et la Sierra Leone (choix d'Oumar, 21/12/2026)."""
import os, json, pandas as pd, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '..', 'pond_pays')
DEBUT, FIN = '2015-01', '2026-11'
ED = pd.read_csv(os.path.join(D, '..', 'damo', 'dates_editions.csv')); ED = ED[ED.type == 'primes'].copy()
ED['sert'] = pd.to_datetime(ED.sert_des_fin); ED = ED.sort_values('sert')
T = pd.read_csv(os.path.join(D, 'crp_par_pays_edition.csv')); B = pd.read_csv(os.path.join(P, 'crp_extraction_brute.csv'))
R = pd.read_csv(os.path.join(D, 'rf_bce_aaa_10y_journalier.csv'), parse_dates=['date']).set_index('date').rf_effectif
fins = pd.period_range(DEBUT, FIN, freq='M').to_timestamp(how='end').normalize()
def edition(fm):
    e = ED[ED.sert <= fm]
    if not len(e): raise ValueError(f'aucune édition de Damodaran publiée avant fin {fm:%Y-%m}')
    return e.iloc[-1].fichier
PAYS = ['bj', 'bf', 'ci', 'gw', 'ml', 'ne', 'sn', 'tg', 'gh', 'ng', 'gn', 'sl']
rows = []
for fm in fins:
    f = edition(fm); t = T[T.fichier == f].set_index('pays'); r = R[:fm]
    assert len(t) == 12 and t.crp.notna().all(), f
    rows.append(dict(mois=fm.strftime('%Y-%m-%d'), rf_bce=r.iloc[-1], fichier_damodaran=f,
                     edition_damodaran=ED.set_index('fichier').date_maj[f], erp_mature=t.erp_mature.iloc[0],
                     **{'crp_' + p: t.crp[p] for p in PAYS}))
M = pd.DataFrame(rows); M.to_csv(os.path.join(D, 'macro_mensuel.csv'), index=False)
print('macro_mensuel.csv :', len(M), 'mois,', M.fichier_damodaran.nunique(), 'éditions', flush=True)
# groupes multi-pays : moyenne des primes pondérée par le PIB (pays et année de PIB inchangés)
G = pd.read_csv(os.path.join(P, 'pib_banque_mondiale.csv')).pivot_table(index='annee', columns='pays', values='pib_usd')
H = pd.read_csv(os.path.join(P, 'crp_holdings_pib_mensuel.csv'))
H = H[H.mois >= DEBUT].copy(); Mi = M.assign(m=M.mois.str[:7]).set_index('m')
for i, r in H.iterrows():
    w = list(json.loads(r.poids)); mm = Mi.loc[r.mois]; b = B[B.fichier == mm.fichier_damodaran].set_index('pays').crp
    v = pd.Series({c: mm['crp_' + c] if 'crp_' + c in mm.index else b.get(c, np.nan) for c in w})
    g = G.loc[r.annee_pib, w]; we = g / g.sum(); ok = v.notna()
    H.at[i, 'crp'] = (we[ok] * v[ok]).sum() / we[ok].sum()
    H.at[i, 'couverture'] = we[ok].sum()   # part du PIB des pays du groupe qui ont une prime ; les poids connus sont ramenés à 100 %
H.to_csv(os.path.join(P, 'crp_holdings_pib_mensuel.csv'), index=False)
print('crp_holdings_pib_mensuel.csv :', len(H), 'lignes', flush=True)
print(f"couverture incomplète : {(H.couverture < 1 - 1e-12).sum()} lignes groupe-mois, couverture minimale {100 * H.couverture.min():.2f} %", flush=True)
# contrôle : aucune édition utilisée avant sa mise à jour
assert (pd.to_datetime(M.edition_damodaran) <= pd.to_datetime(M.mois)).all()
print('contrôle des dates : aucune édition utilisée avant sa mise à jour')
