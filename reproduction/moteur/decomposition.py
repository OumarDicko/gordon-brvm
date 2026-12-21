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
t0=time.time(); print("1/4 chargement", flush=True)
exec(open(RACINE+'/reproduction/moteur/moteur.py').read())
src=open('verif_gemini.py').read().split("def run")[0]; exec(src)   # v, seances, mois, R
PXa=PX.copy(); PXa['adj']=PXa.cloture.astype(float)
f=pd.read_csv(RACINE+'/reproduction/hf_div/frac/ajustements.csv'); f['date_effet']=pd.to_datetime(f.date_effet)
for _,x in f.iterrows():
    msk=(PXa.symbole==x.ticker)&(PXa.date<x.date_effet); PXa.loc[msk,'adj']=PXa.loc[msk,'adj']/x.facteur
P=PXa.assign(m=PXa.date.dt.to_period('M')).sort_values('date').groupby(['m','symbole']).adj.last().unstack().ffill(limit=6)
D=pd.read_csv(RACINE+'/reproduction/hf_div_corr/dividendes.csv',parse_dates=['ex']); D['m']=D.ex.dt.to_period('M')
FIN=pd.Timestamp('2026-11-30')
_eps={}
def eps(t,m):   # bénéfice part du groupe par action, base d'actions actuelle (comme les cours ajustés)
    k=(t,m)
    if k not in _eps:
        try: ex,_=dernier_exercice(t,m.to_timestamp(how='end'))
        except Exception: ex=None
        _eps[k]=RN[(t,int(ex))]*1e6/actions(t,FIN) if ex and (t,int(ex)) in RN else np.nan
    return _eps[k]
print("2/4 portefeuilles trimestriels", flush=True)
Q=[3,6,9,12]; rebs=[m for m in mois if m.month in Q]
def periode(m0,m1,titres):
    t=[x for x in titres if pd.notna(P.loc[m0].get(x)) and pd.notna(P.loc[m1].get(x)) and pd.notna(eps(x,m0)) and pd.notna(eps(x,m1))]
    if len(t)<2: return None
    w=1/len(t); q={x:w/P.loc[m0,x] for x in t}          # nombre d'actions achetées pour 1 FCFA
    V1=sum(q[x]*P.loc[m1,x] for x in t)
    dv=sum(q[x]*D[(D.ticker==x)&(D.m>m0)&(D.m<=m1)].div_aj.sum() for x in t)
    E0=sum(q[x]*eps(x,m0) for x in t); E1=sum(q[x]*eps(x,m1) for x in t)
    if E0<=0 or E1<=0: return None
    return dict(m=m1,n=len(t),total=V1+dv-1,div=dv,prix=V1-1,g=E1/E0-1,mult=(V1/E1)/(1/E0)-1)
if False:
  pass
rows={'30-30':[],'univers':[]}
for m0,m1 in zip(rebs[:-1],rebs[1:]):
    if m1 not in P.index: continue
    p=v.loc[m0].dropna() if m0 in v.index else pd.Series(dtype=float)
    p=p[seances.reindex(index=[m0],columns=p.index).fillna(0).iloc[0]>=5].sort_values(ascending=False)
    if len(p):
        r=periode(m0,m1,list(p.index[:max(1,int(round(len(p)*0.3)))]))
        if r: rows['30-30'].append(r)
    u=[x for x in P.columns if pd.notna(P.loc[m0].get(x))]
    r=periode(m0,m1,u)
    if r: rows['univers'].append(r)
print(f"   fait ({round(time.time()-t0)} s)", flush=True)
print("3/4 décomposition annualisée (brut, avant frais)", flush=True)
for k,L in rows.items():
    d=pd.DataFrame(L).set_index('m'); n=len(d)/4
    tot=(1+d.total).prod()**(1/n)-1; prix=(1+d.prix).prod()**(1/n)-1; g=(1+d.g).prod()**(1/n)-1; mult=(1+d.mult).prod()**(1/n)-1
    print(f"{k:8s} ({len(d)} trimestres, {d.n.mean():.0f} titres) | total {tot:.1%} | dont dividendes ≈ {tot-prix:.1%} | cours {prix:.1%} = bénéfice {g:+.1%} × ratio cours/bénéfice {mult:+.1%}")
    pd.DataFrame(L).to_csv(f'decomposition_{k}.csv',index=False)
print("4/4 fini", flush=True)

def detail(m0,m1):
    p=v.loc[m0].dropna(); p=p[seances.reindex(index=[m0],columns=p.index).fillna(0).iloc[0]>=5].sort_values(ascending=False)
    t=list(p.index[:max(1,int(round(len(p)*0.3)))])
    print(f"\n{m0} → {m1}")
    for x in t:
        e0,e1=eps(x,m0),eps(x,m1); ex0=dernier_exercice(x,m0.to_timestamp(how='end'))[0]; ex1=dernier_exercice(x,m1.to_timestamp(how='end'))[0]
        print(f"  {x:6s} pot {p[x]:+.0%} | ex {ex0}→{ex1} | BPA {e0:,.0f} → {e1:,.0f} ({(e1/e0-1) if e0 else float('nan'):+.0%}) | cours {P.loc[m0,x]:,.0f} → {P.loc[m1,x]:,.0f} | PER {P.loc[m0,x]/e0 if e0 else float('nan'):.1f} → {P.loc[m1,x]/e1 if e1 else float('nan'):.1f}")
for a,b in [('2019-03','2019-06'),('2020-03','2020-06') if False else ('2019-12','2020-03'),('2021-03','2021-06')]:
    detail(pd.Period(a,'M'),pd.Period(b,'M'))
