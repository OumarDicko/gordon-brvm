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
t0=time.time(); print("1/3 chargement", flush=True)
src=open(RACINE+'/reproduction/moteur/decomposition.py').read()
exec(src.split('print("2/4')[0].replace("src=open('verif_gemini.py').read().split(\"def run\")[0]; exec(src)","pass"))
exec(open(RACINE+'/calculs_papier/outils.py').read())
F=charge('variantes_base/gordon_dernier_benef_courant.csv'); v=pivot(F)
G=F.assign(pv=F.cours/F.valeur, pe=F.cours/F.eps).set_index(['m','ticker'])[['pv','pe']]   # ratios sans unité : indépendants des fractionnements
def trimestre(m0,m1,titres):
    t=[x for x in titres if (m0,x) in G.index and (m1,x) in G.index and pd.notna(P.loc[m0].get(x)) and pd.notna(P.loc[m1].get(x))]
    if len(t)<2: return None
    q={x:(1/len(t))/P.loc[m0,x] for x in t}
    S0=sum(q[x]*P.loc[m0,x] for x in t); S1=sum(q[x]*P.loc[m1,x] for x in t)
    dv=sum(q[x]*D[(D.ticker==x)&(D.m>m0)&(D.m<=m1)].div_aj.sum() for x in t)
    V0=sum(q[x]*P.loc[m0,x]/G.loc[(m0,x),'pv'] for x in t); V1=sum(q[x]*P.loc[m1,x]/G.loc[(m1,x),'pv'] for x in t)
    E0=sum(q[x]*P.loc[m0,x]/G.loc[(m0,x),'pe'] for x in t); E1=sum(q[x]*P.loc[m1,x]/G.loc[(m1,x),'pe'] for x in t)
    return dict(total=S1+dv-S0,prix=S1/S0-1,valeur=V1/V0-1,ecart=(S1/V1)/(S0/V0)-1,eps_n=E1/E0-1,mult_n=(S1/E1)/(S0/E0)-1,pv0=S0/V0,n=len(t))

def sel15(p, held):
    rang=pd.Series(range(1,len(p)+1),index=p.index)
    g=sorted([t for t in held if t in rang.index and rang[t]<=15],key=lambda t:rang[t])[:10]
    return g+[t for t in p.index if t not in g][:10-len(g)]

print(f"2/3 trimestres de détention ({round(time.time()-t0)} s)", flush=True)
res=[]
for cal,mo in CAL.items():
    rebs=[m for m in v.index if m.month in mo]; held=[]
    for m0,m1 in zip(rebs[:-1],rebs[1:]):
        if m1 not in P.index: continue
        p=eligibles(v,m0)
        if len(p)<6: continue
        held=sel15(p,held)
        for regle in ['top 10 s15','top 10','tiers 1','tiers 2','tiers 3','univers']:
            r=trimestre(m0,m1,held if regle=='top 10 s15' else list(cible(p,regle).index))
            if r: res.append(dict(cal=cal,m=m0,regle=regle,**r))
    print(f"   calendrier {cal} fait ({round(time.time()-t0)} s)", flush=True)
d=pd.DataFrame(res); d.to_csv(RACINE+'/calculs_papier/etage3b_trimestres.csv',index=False)
out=[]
for regle,x in d.groupby('regle'):
    a={k:np.mean([(1+y[k]).prod()**(4/len(y))-1 for _,y in x.groupby('cal')]) for k in ['total','prix','valeur','ecart','eps_n','mult_n']}
    a['div']=a['total']-a['prix']; a['cours_sur_valeur_achat']=x.pv0.median(); out.append(dict(regle=regle,**a))
O=pd.DataFrame(out).set_index('regle').loc[['top 10 s15','top 10','tiers 1','tiers 2','tiers 3','univers']]; O.to_csv(RACINE+'/calculs_papier/etage3b.csv')
print("3/3 résultats, brut avant frais (%/an)", flush=True)
print((O[['total','div','prix','valeur','ecart','eps_n','mult_n']]*100).round(2).to_string()); print(O.cours_sur_valeur_achat.round(2).to_string())
