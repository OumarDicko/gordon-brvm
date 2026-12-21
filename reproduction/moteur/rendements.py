import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
import pandas as pd, numpy as np
PX=pd.read_parquet(RACINE+'/reproduction/hf_prix/data/boc_actions.parquet',columns=['date','symbole','cloture'])
PX['date']=pd.to_datetime(PX.date); PX=PX.dropna(subset=['cloture'])
f=pd.read_csv(RACINE+'/reproduction/hf_div/frac/ajustements.csv'); f['date_effet']=pd.to_datetime(f.date_effet)
PX['adj']=PX.cloture.astype(float)
for _,x in f.iterrows():
    msk=(PX.symbole==x.ticker)&(PX.date<x.date_effet); PX.loc[msk,'adj']=PX.loc[msk,'adj']/x.facteur
P=PX.assign(m=PX.date.dt.to_period('M')).sort_values('date').groupby(['m','symbole']).adj.last().unstack()
DV=pd.read_csv(RACINE+'/reproduction/hf_div_corr/dividendes.csv',parse_dates=['ex']); DV['m']=DV.ex.dt.to_period('M')
D=DV.groupby(['m','ticker']).div_aj.sum().unstack().reindex(index=P.index,columns=P.columns).fillna(0)
P=P.ffill(limit=6)
R=(P+D)/P.shift(1)-1   # rendement total du mois m (cours ajusté + dividende net détaché dans le mois)
R.to_pickle('rendements_mensuels.pkl'); print(R.shape, 'rendement extrême :',R.stack().abs().max())
