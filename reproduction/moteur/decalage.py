import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
import pandas as pd, numpy as np, time
t0=time.time(); print("1/3 cours journaliers ajustés", flush=True)
PX=pd.read_parquet(RACINE+'/reproduction/hf_prix/data/boc_actions.parquet',columns=['date','symbole','cloture'])
PX['date']=pd.to_datetime(PX.date); PX=PX.dropna(subset=['cloture'])
f=pd.read_csv(RACINE+'/reproduction/hf_div/frac/ajustements.csv'); f['date_effet']=pd.to_datetime(f.date_effet)
PX['adj']=PX.cloture.astype(float)
for _,x in f.iterrows():
    msk=(PX.symbole==x.ticker)&(PX.date<x.date_effet); PX.loc[msk,'adj']=PX.loc[msk,'adj']/x.facteur
J=PX.pivot_table(index='date',columns='symbole',values='adj',aggfunc='last').sort_index()
seances=J.index; Jf=J.ffill(limit=126)   # ~6 mois de séances, comme le mensuel
DV=pd.read_csv(RACINE+'/reproduction/hf_div_corr/dividendes.csv',parse_dates=['ex'])
fin_mois=pd.Series(seances,index=seances).groupby(seances.to_period('M')).last()
def rendements(k):
    ex={}
    for m,d in fin_mois.items():
        i=seances.get_loc(d)+k
        if i<len(seances): ex[m]=seances[i]
    ex=pd.Series(ex); rows={}
    for a,b in zip(ex.index[:-1],ex.index[1:]):
        p0=Jf.loc[ex[a]]; p1=Jf.loc[ex[b]]
        dv=DV[(DV.ex>ex[a])&(DV.ex<=ex[b])].groupby('ticker').div_aj.sum().reindex(p0.index).fillna(0)
        rows[b]=(p1+dv)/p0-1
    return pd.DataFrame(rows).T
print("2/3 rendements par décalage", flush=True)
RK={}
for k in [0,1,2,5,10]:
    RK[k]=rendements(k); print(f"   k={k} séances : fait ({round(time.time()-t0)} s)", flush=True)
pd.to_pickle(RK,'rendements_decales.pkl')
print("3/3 stratégies", flush=True)
src=open('verif_gemini.py').read().split("Q=[3,6,9,12]")[0]
exec(src); Q=[3,6,9,12]; R0=R
print("contrôle k=0 vs mensuel actuel : écart max", float((RK[0].reindex_like(R0)-R0).abs().max().max()))
for k,Rk in RK.items():
    R=Rk.reindex(columns=R0.columns)
    a=run('30',Q,True); b=run('q5',Q,True); c=run('top5',Q,True)
    print(f"k={k:>2} | 30-30 net {a['net']} perte max {a['perte_max']} | Q5 net {b['net']} | Top5 net {c['net']}", flush=True)
