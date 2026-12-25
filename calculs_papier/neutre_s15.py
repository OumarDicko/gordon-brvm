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
exec(open(RACINE+'/calculs_papier/outils.py').read())
fam=pd.read_csv('familles_v8.csv',index_col=0).iloc[:,0]; FAM_F=lambda t: fam.get(t,'industrie, distribution, services')
def nw(x,L):
    x=pd.Series(x).dropna(); n=len(x); e=x-x.mean(); s=(e@e)/n
    for l in range(1,L+1): s+=2*(1-l/(L+1))*(e[l:].values@e[:-l].values)/n
    return x.mean(), np.sqrt(s/n)
ann=lambda w: w.iloc[-1]**(12/len(w))-1
v=pivot(charge('variantes_base/gordon_dernier_benef_courant.csv')); W={}
for nom,r in [('principal','top 10 s15'),('principal, mêmes parts par famille','neutre familles s15'),('univers','univers')]:
    S={c:strategie(v,r,c) for c in CAL}; W[nom]=pd.DataFrame({c:(1+S[c]['serie']).cumprod() for c in CAL}).dropna().mean(axis=1); print(nom,round(ann(W[nom])*100,2),flush=True)
R_=pd.DataFrame(W).pct_change().dropna()
for k in ['principal','principal, mêmes parts par famille']:
    mu,se=nw(R_[k]-R_['univers'],3); print(k,'écart',round((ann(W[k])-ann(W['univers']))*100,2),'t',round(mu/se,2))
pd.DataFrame([dict(portefeuille=k,rendement=round(ann(W[k])*100,2),ecart=round((ann(W[k])-ann(W['univers']))*100,2)) for k in W]).to_csv('neutre_s15.csv',index=False)
