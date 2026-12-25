import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
"""Le modèle classe-t-il bien à l'intérieur de chaque famille de secteurs ? Et un top 10 qui garde les mêmes parts que l'univers ?"""
import pandas as pd, numpy as np, time
t0=time.time(); etape=lambda s: print(f"[{round(time.time()-t0)} s] {s}",flush=True)
exec(open(RACINE+'/calculs_papier/outils.py').read()); exec(open(RACINE+'/calculs_papier/arch_v8.py').read())
SEC=pd.read_csv('secteurs_damodaran.csv',index_col=0).iloc[:,0]
FAM={'Banks (Regional)':'banques et finance','Financial Svcs. (Non-bank & Insurance)':'banques et finance',
     'Farming/Agriculture':'agro-industrie','Food Processing':'agro-industrie','Beverage (Alcoholic)':'agro-industrie','Tobacco':'agro-industrie',
     'Oil/Gas Distribution':'énergie, télécoms, eau','Power':'énergie, télécoms, eau','Utility (Water)':'énergie, télécoms, eau','Telecom. Services':'énergie, télécoms, eau'}
fam=lambda t: FAM.get(SEC.get(t),'industrie, distribution, services')
def nw(x,L):
    x=pd.Series(x).dropna(); n=len(x); e=x-x.mean(); s=(e@e)/n
    for l in range(1,L+1): s+=2*(1-l/(L+1))*(e[l:].values@e[:-l].values)/n
    return x.mean(), np.sqrt(s/n)
ann=lambda w: w.iloc[-1]**(12/len(w))-1
F='variantes_base/gordon_dernier_benef_courant.csv'; G=charge(F); v=pivot(G)
pd.Series({t:fam(t) for t in sorted(G.ticker.unique())}).to_csv('familles_v8.csv')
etape("1/3 classement à l'intérieur de chaque famille (corrélation de rang à 12 mois)")
rows=[]
for nom,f in [('modèle principal',F),('bénéfice courant / cours','variantes_base/_benef_cours.csv'),('dividende / cours','variantes_base/_div_cours.csv')]:
    D=charge(f); D['fam']=D.ticker.map(fam)
    allic=[]
    for fa in sorted(D.fam.unique()):
        ic=ic_mensuels(D,h=12,cond=lambda t,fa=fa: fam(t)==fa,min_n=4); m,s=nw(ic,11)
        n=D[D.fam==fa].groupby('m').size().median()
        rows.append(dict(signal=nom,famille=fa,societes=D[D.fam==fa].ticker.nunique(),titres_par_mois=n,IC=round(m,3),t=round(m/s,2),positifs=round((ic>0).mean()*100,1),mois=len(ic)))
        allic.append(ic.rename(fa))
    A=pd.concat(allic,axis=1); N=pd.DataFrame({fa:D[D.fam==fa].groupby('m').size() for fa in A.columns}).reindex(A.index)
    pooled=(A*N).sum(axis=1)/N.where(A.notna()).sum(axis=1); m,s=nw(pooled,11)
    rows.append(dict(signal=nom,famille='moyenne intra-famille (pondérée par le nombre de titres)',IC=round(m,3),t=round(m/s,2),positifs=round((pooled>0).mean()*100,1),mois=len(pooled)))
T=pd.DataFrame(rows); T.to_csv('secteurs_ic_v8.csv',index=False); print(T.to_string(index=False),flush=True)
etape("2/3 top 10 aux mêmes parts que l'univers (banques ; familles)")
def neutre(el,groupe):
    g=el.index.map(groupe); part=pd.Series(g).value_counts()/len(el)
    q=(part*10); n=np.floor(q).astype(int); reste=10-n.sum()
    for k in (q-n).sort_values(ascending=False).index[:reste]: n[k]+=1
    L=[]
    for k,c in n.items(): L+= [t for t,gg in zip(el.index,g) if gg==k][:c]
    return pd.Series(1/len(L),index=L)
_cible=cible
def cible(p,regle):
    if regle=='neutre banques': return neutre(p,lambda t:'b' if banque(t) else 'a')
    if regle=='neutre familles': return neutre(p,fam)
    return _cible(p,regle)
W={}
for nom,regle in [('top 10','top 10'),('top 10 mêmes parts de banques','neutre banques'),('top 10 mêmes parts par famille','neutre familles'),('univers','univers')]:
    S={c:strategie(v,regle,c) for c in CAL}; W[nom]=pd.DataFrame({c:(1+S[c]['serie']).cumprod() for c in CAL}).dropna().mean(axis=1)
    print(f'   {nom} : {ann(W[nom])*100:.2f} % après frais',flush=True)
R_=pd.DataFrame(W).pct_change().dropna(); out=[]
for k in W:
    if k=='univers': continue
    mu,se=nw(R_[k]-R_['univers'],3); out.append(dict(portefeuille=k,rendement=round(ann(W[k])*100,2),ecart_univers=round((ann(W[k])-ann(W['univers']))*100,2),t=round(mu/se,2)))
P=pd.DataFrame(out); P.to_csv('neutre_v8.csv',index=False); print(P.to_string(index=False))
etape("3/3 fin")
