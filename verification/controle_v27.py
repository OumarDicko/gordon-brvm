"""Contrôles de non-régression sur la version publiée, depuis la racine du dépôt."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path('reproduction/moteur/variantes_base')
documents = pd.read_excel('donnees/donnees_papier.xlsx',sheet_name='comptes_par_document')
documents = documents.dropna(subset=['date_publication']).dropna(how='all',subset=[
    'resultat_net','capitaux_propres','chiffre_affaires','produit_net_bancaire']).copy()
documents['date'] = pd.to_datetime(documents.date_publication).dt.strftime('%Y-%m-%d')
documents['ordre'] = np.select([documents.perimetre.eq('consolidé'),documents.norme.ne('IFRS')],[2,1],0)
docs = {}
for r in documents.sort_values(['ordre','date'],kind='stable').itertuples():
    docs.setdefault((r.ticker,r.exercice),[]).append(r)

def check_sources(name, field):
    frame = pd.read_csv(root / (name+'.csv')).dropna(subset=['potentiel'])
    for row in frame.itertuples():
        known = [d for d in docs[row.ticker,row.exercice] if d.date[:7]<=row.mois]
        source = next(d for d in reversed(known) if d.ordre==known[-1].ordre and pd.notna(getattr(d,field)))
        if (source.document,source.date)!=(row.document,row.date_document):
            raise ValueError((name,row.ticker,row.mois,source.document,row.document))
    print(name,len(frame),'sources contrôlées')
    return frame

g=check_sources('gordon_dernier_benef_courant','resultat_courant')
for name in ['gordon_payout_un','gordon_payout_un_tous','_benef_cours','_div_cours','_payout_un_meme']:
    check_sources(name,'resultat_courant')
for name in ['gordon_dernier_benef','gordon_dernier_benef_sans_hao']:
    check_sources(name,'resultat_net')
assert len(g)==4684 and g.ticker.nunique()==44
np.testing.assert_allclose(g.eps*g.payout*(1+g.rf)/(g.ke-g.rf)/g.cours-1,g.potentiel,atol=1e-12,rtol=0)
s = g.pivot(index='mois',columns='ticker',values='potentiel')
r = pd.read_csv('reproduction/moteur/rendements_mensuels.csv',index_col=0)
y = (1+r).rolling(12).apply(np.prod,raw=True).shift(-12).reindex_like(s)-1
x = s.where(y.notna())
rho = x.rank(axis=1).corrwith(y.where(x.notna()).rank(axis=1),axis=1).dropna()
assert x.count().sum()==4237 and len(rho)==131 and (rho>0).sum()==92
np.testing.assert_allclose(rho,pd.read_csv('contre_calcul/correlations.csv').rho,rtol=0,atol=1e-10)
v=Path('verification')
f=pd.read_csv(v/'dates_imputees_anciens.csv')
assert (f.ancien_impute|f.dernier_impute).sum()==346 and f.dernier_impute.sum()==112
d=pd.read_csv(v/'bas_du_classement.csv')
b=d[d.groupe==5]
assert len(b)==905 and b.sens_du_saut.value_counts().to_dict()=={'baisse':260,'hausse':225}
assert (~b.comparable).sum()==59
a=pd.read_csv(v/'bas_sensibilite.csv')
np.testing.assert_allclose(a.iloc[1:3][['observations','mois','rang','ecart_mensuel','t']],
                           [[420,126,42.15,-8.25,-2.06],[361,121,41.39,-8.03,-1.95]],atol=.005)
p=pd.read_csv(v/'comparaisons_v27.csv')
np.testing.assert_allclose(p.t,[1.63,3.12,-4.80,2.44,1.19,2.14],atol=.005)
np.testing.assert_allclose(pd.read_csv(v/'sans_les_meilleurs.csv').rendement,
                           [18.95,13.37,14.18,9.38,12.11,6.64,9.19],atol=.005)
assert pd.read_csv(v/'societes_retirees_hasard.csv').part_correlation_negative.eq(0).all()
assert pd.read_csv(v/'societes_retirees_une.csv').t.lt(2).sum()==5

# Couverture géographique des groupes, avant renormalisation des poids.
pays = pd.read_csv('reproduction/pond_pays/crp_holdings_pib_mensuel.csv')
val = pd.read_csv(root / 'gordon_dernier_benef_courant.csv').dropna(subset=['potentiel'])
groupes = val.merge(pays, on=['ticker','mois'],validate='1:1')
assert groupes[groupes.couverture_pib < 1-1e-12].ticker.value_counts().to_dict() == {'ETIT':100, 'ORGT':58}
np.testing.assert_allclose([pays.couverture_pib.min(),groupes.couverture_pib.min()],[.8539,.8888],atol=.00005)
print('Contrôles v27 réussis.')
