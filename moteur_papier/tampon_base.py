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
exec(open('outils.py').read())
A,B=np.exp(-3.589),0.390; CAP=0.30
print("1/3 liquidité historique",flush=True)
p=pd.read_parquet(RACINE+'/reproduction/hf_prix/data/boc_actions.parquet'); p['date']=pd.to_datetime(p.date)
v=p.pivot_table(index='date',columns='symbole',values='valeur',aggfunc='sum').fillna(0)
adv=v.rolling(63,min_periods=20).mean(); adv=adv.groupby(adv.index.to_period('M')).last()
def strat(regle,cal,K,tampon=10,pv=None,croit=False):   # croit : la taille des ordres suit la richesse du portefeuille
    W=K/3; rot=[]; w=pd.Series(dtype=float); nets=[]; idx=[]; imp=[]; gros=0; n=0
    for m in MOIS:
        if m+1 not in R.index: continue
        c=0
        if (m.month in CAL[cal] or len(idx)==0) and m in pv.index:
            el=eligibles(pv,m)
            if regle=='top 10':
                rang=pd.Series(range(1,len(el)+1),index=el.index); garde=[t for t in w.index if t in rang.index and rang[t]<=tampon]
                garde=sorted(garde,key=lambda t:rang[t])[:10]; aj=[t for t in el.index if t not in garde][:10-len(garde)]
                L=garde+aj; tgt=pd.Series(1/len(L),index=L)
            else: tgt=cible(el,regle)
            k=tgt.index.union(w.index)
            d=(tgt.reindex(k).fillna(0)-w.reindex(k).fillna(0)).abs()
            liq=adv.loc[m].reindex(k) if m in adv.index else pd.Series(np.nan,index=k)
            x=(d*W)/liq; ci=np.minimum(A*x**B,CAP).where(liq>0,CAP).fillna(CAP); ci[d==0]=0
            rot.append(d.sum()/2); c=(FRAIS*d+ci*d).sum(); imp.append((ci*d).sum()); gros+=int(((x>1)&(d>0)).sum()); n+=int((d>0).sum()); w=tgt
        r=R.loc[m+1].reindex(w.index).fillna(0); g=(w*r).sum(); nets.append((1-c)*(1+g)-1); W=W*(1+nets[-1]) if croit else W; idx.append(m+1)
        val=w*(1+r); tot=val.sum()+(1-w.sum()); w=val/tot if tot else val
    return pd.Series(nets,idx), np.mean(imp), np.sum(rot)/(len(nets)/12)
def nw(x,L):
    x=pd.Series(x).dropna(); n=len(x); e=x-x.mean(); s=(e@e)/n
    for l in range(1,L+1): s+=2*(1-l/(L+1))*(e[l:].values@e[:-l].values)/n
    return x.mean(), np.sqrt(s/n)

ann=lambda w: w.iloc[-1]**(12/len(w))-1
def nw(x,L):
    x=pd.Series(x).dropna(); n=len(x); e=x-x.mean(); s=(e@e)/n
    for l in range(1,L+1): s+=2*(1-l/(L+1))*(e[l:].values@e[:-l].values)/n
    return x.mean(), np.sqrt(s/n)

# --- base propre (13/12/2026) : mêmes règles que tampon.py, deux modèles, deux bases ; univers = celui du Gordon lissé de la même base
_cible=cible
def cible(p,regle):
    try: return _cible(p,regle)
    except ZeroDivisionError: return pd.Series(dtype=float)
def courbe(regle,pv,tp=10): S={c:strat(regle,c,1,tp,pv) for c in CAL}; return pd.DataFrame({c:(1+S[c][0]).cumprod() for c in CAL}).dropna().mean(axis=1), np.mean([S[c][2] for c in CAL])
rows=[]
for base,d in [('ancienne','variantes/'),('propre','variantes_base/')]:
    pvL=pivot(charge(d+'gordon.csv')); U,_=courbe('univers',pvL)
    for modele,f in [('Gordon lissé','gordon.csv'),('Gordon dernier dividende','dernier_div_tous.csv')]:
        pv=pivot(charge(d+f))
        for tp in [10,15]:
            w,rot=courbe('top 10',pv,tp); x=(w.pct_change()-U.pct_change()).dropna(); mu,se=nw(x,3)
            rows.append(dict(base=base,modele=modele,sortie_hors_top=tp,top10=round(ann(w)*100,2),univers=round(ann(U)*100,2),ecart=round((ann(w)-ann(U))*100,2),t=round(mu/se,2),rotation=round(rot*100,1)))
            print(rows[-1],flush=True)
    # écart entre les deux modèles, sortie hors top 15
    wl,_=courbe('top 10',pivot(charge(d+'gordon.csv')),15); wd,_=courbe('top 10',pivot(charge(d+'dernier_div_tous.csv')),15)
    x=(wl.pct_change()-wd.pct_change()).dropna(); mu,se=nw(x,3)
    print(f'{base} : lissé - dernier dividende, sortie hors top 15 : {(ann(wl)-ann(wd))*100:.2f} points, t={mu/se:.2f}',flush=True)
pd.DataFrame(rows).to_csv('tampon_base.csv',index=False)

# --- écart annuel top 10 (sortie hors top 15) - univers, par base (Gordon lissé)
an={}
for base,d in [('ancienne','variantes/'),('propre','variantes_base/')]:
    pvL=pivot(charge(d+'gordon.csv')); U,_=courbe('univers',pvL); w,_=courbe('top 10',pvL,15)
    t=w.pct_change().fillna(w.iloc[0]-1); u=U.pct_change().fillna(U.iloc[0]-1)
    yt=(1+t).groupby(t.index.year).prod()-1; yu=(1+u).groupby(u.index.year).prod()-1
    an[base+' top10']=yt*100; an[base+' univers']=yu*100; an[base+' écart']=(yt-yu)*100
print(pd.DataFrame(an).round(2).to_string())
