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
M=RACINE+'/reproduction/moteur/'
R=pd.read_pickle(M+'rendements_mensuels.pkl')
px=pd.read_parquet(RACINE+'/reproduction/hf_prix/data/boc_actions.parquet',columns=['date','symbole','volume'])
px['m']=pd.to_datetime(px.date).dt.to_period('M')
SEANCES=px[px.volume.fillna(0)>0].groupby(['m','symbole']).size().unstack().fillna(0)
MOIS=pd.period_range('2015-01','2026-10',freq='M')   # 21/12/2026 : premier portefeuille fin janvier 2015 (avant : décembre 2014)
FRAIS=0.0126
CAL={'mars':[3,6,9,12],'janv':[1,4,7,10],'févr':[2,5,8,11]}
def charge(f):
    d=pd.read_csv(M+f); d=d[d.potentiel.notna()].copy()
    if 'variante' in d: d=d[d.variante=='fidèle']
    d['m']=pd.PeriodIndex(d.mois,freq='M'); return d
def pivot(d,col='potentiel'): return d.pivot_table(index='m',columns='ticker',values=col)
def eligibles(v,m):
    p=v.loc[m].dropna(); return p[SEANCES.reindex(index=[m],columns=p.index).fillna(0).iloc[0]>=5].sort_values(ascending=False)
def cible(p,regle):
    n=len(p)
    if regle=='top 10': s=p.index[:10]; return pd.Series(1/len(s),index=s)
    if regle=='30 %': s=p.index[:max(1,int(round(n*.3)))]; return pd.Series(1/len(s),index=s)
    if regle=='50 %': s=p.index[:max(1,int(round(n*.5)))]; return pd.Series(1/len(s),index=s)
    if regle=='positifs': s=p[p>0]; return pd.Series(1/len(s),index=s.index) if len(s) else pd.Series(dtype=float)
    if regle=='top 20 à 5 %': return pd.Series(0.05,index=p.index[:20])
    if regle=='top 20 à 5 %, positifs': return pd.Series(0.05,index=p[p>0].index[:20])
    if regle=='univers': return pd.Series(1/n,index=p.index)
    if regle.startswith('tiers '):
        k=int(regle[-1])-1; s=np.array_split(p.index,3)[k]; return pd.Series(1/len(s),index=s)
def strategie(v,regle='top 10',cal='mars',debut=None,fin=None,frais=FRAIS,Rr=None):
    global CONTRIB; CONTRIB={}
    Rr=R if Rr is None else Rr; w=pd.Series(dtype=float); nets=[]; br=[]; idx=[]; rot=0; nb=[]; inv=[]
    for m in MOIS:
        if debut and (m<pd.Period(debut,'M') or m>pd.Period(fin,'M')): continue
        if m+1 not in Rr.index: continue
        c=0
        if (m.month in CAL[cal] or len(idx)==0) and m in v.index:
            el=eligibles(v,m)
            if regle=='neutre familles s15':   # mêmes parts de familles que l'univers ; un titre reste tant qu'il est dans les q+ceil(q/2) premiers de sa famille
                gfam=pd.Series([FAM_F(t) for t in el.index],index=el.index); part=gfam.value_counts()/len(el); q=part*10; nq=np.floor(q).astype(int)
                for k_ in (q-nq).sort_values(ascending=False).index[:10-nq.sum()]: nq[k_]+=1
                L=[]
                for k_,c_ in nq.items():
                    if c_==0: continue
                    fl=[t for t in el.index if gfam[t]==k_]; rk={t:i+1 for i,t in enumerate(fl)}
                    g=sorted([t for t in w.index if t in rk and rk[t]<=c_+int(np.ceil(c_/2))],key=lambda t:rk[t])[:c_]
                    L+=g+[t for t in fl if t not in g][:c_-len(g)]
                tgt=pd.Series(1/len(L),index=L) if L else pd.Series(dtype=float)
            elif regle=='top 10 s15':   # 13/12 : top 10, un titre n'est vendu que s'il sort des quinze premiers
                rang=pd.Series(range(1,len(el)+1),index=el.index)
                g=sorted([t for t in w.index if t in rang.index and rang[t]<=15],key=lambda t:rang[t])[:10]
                L=g+[t for t in el.index if t not in g][:10-len(g)]; tgt=pd.Series(1/len(L),index=L) if L else pd.Series(dtype=float)
            else:
                try: tgt=cible(el,regle)
                except ZeroDivisionError: tgt=pd.Series(dtype=float)
            allk=tgt.index.union(w.index)
            T=(tgt.reindex(allk).fillna(0)-w.reindex(allk).fillna(0)).abs().sum(); c=frais*T; rot+=T/2; w=tgt; nb.append(len(tgt)); inv.append(tgt.sum())
        r=Rr.loc[m+1].reindex(w.index).fillna(0); CONTRIB[(m+1)]=(w*r); g=(w*r).sum(); br.append(g); nets.append((1-c)*(1+g)-1); idx.append(m+1)
        val=w*(1+r); tot=val.sum()+(1-w.sum()); w=val/tot if tot else val
    s=pd.Series(nets,idx); b=pd.Series(br,idx); y=len(s)/12
    dd=((1+s).cumprod()/(1+s).cumprod().cummax()-1).min()
    return dict(net=(1+s).prod()**(1/y)-1,brut=(1+b).prod()**(1/y)-1,perte_max=dd,rotation=rot/y,titres=np.mean(nb),investi=np.mean(inv),serie=s,contrib=pd.DataFrame(CONTRIB).T)
def univers_ponderes_egaux(debut=None,fin=None):
    s=[]; idx=[]
    for m in MOIS:
        if debut and (m<pd.Period(debut,'M') or m>pd.Period(fin,'M')): continue
        if m+1 in R.index: s.append(R.loc[m+1].mean()); idx.append(m+1)
    s=pd.Series(s,idx); return (1+s).prod()**(12/len(s))-1, s
def ic_mensuels(d,col='potentiel',h=12,cond=None,min_n=8):
    if cond is not None: d=d[d.ticker.map(cond)]
    out={}
    for m,g in d.groupby('m'):
        w=R.loc[m+1:m+h]
        if len(w)<h: continue
        g=g.set_index('ticker'); r=((1+w).prod(min_count=h)-1).reindex(g.index); ok=r.notna()&g[col].notna()
        if ok.sum()>=min_n: out[m]=g.loc[ok,col].rank().corr(r[ok].rank())
    return pd.Series(out)
def resume_ic(s): return dict(moyenne=s.mean(),positifs=(s>0).mean(),n=len(s))
def par_mois_de_depart(s):
    rows=[]
    for k in range(1,13):
        x=s[s.index.month==k]; t=x.mean()/(x.std(ddof=1)/np.sqrt(len(x)))
        rows.append(dict(depart=k,annees=len(x),moyenne=x.mean(),t=t,positives=int((x>0).sum())))
    return pd.DataFrame(rows)
