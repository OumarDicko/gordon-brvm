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
exec(open(RACINE+'/calculs_papier/etage3b.py').read().split('print(f"2/3')[0])
exec(open(RACINE+'/calculs_papier/etage3b.py').read().split('def sel15')[1].join(['def sel15','']) if False else 'def sel15'+open(RACINE+'/calculs_papier/etage3b.py').read().split('def sel15')[1].split('print(f"2/3')[0])
exec(open(RACINE+'/calculs_papier/arch_v8.py').read())
def nw(x,L=2):
    x=pd.Series(x).dropna(); n=len(x); e=x-x.mean(); s=(e@e)/n
    for l in range(1,L+1): s+=2*(1-l/(L+1))*(e[l:].values@e[:-l].values)/n
    return x.mean()/np.sqrt(s/n)
print(f"2/3 trimestres, banques et autres ({round(time.time()-t0)} s)", flush=True)
res=[]
for cal,mo in CAL.items():
    rebs=[m for m in v.index if m.month in mo]; held=[]
    for m0,m1 in zip(rebs[:-1],rebs[1:]):
        if m1 not in P.index: continue
        p=eligibles(v,m0)
        if len(p)<6: continue
        held=sel15(p,held); t=list(held); u=list(p.index)   # portefeuille principal (sortie hors des quinze premiers)
        row=dict(cal=cal,m=m0,part_banques=np.mean([banque(x) for x in t]))
        for nom,L in [('top10',t),('top10_banques',[x for x in t if banque(x)]),('top10_autres',[x for x in t if not banque(x)]),('univ_banques',[x for x in u if banque(x)]),('univ_autres',[x for x in u if not banque(x)]),('univers',u)]:
            r=trimestre(m0,m1,L) if len(L)>=2 else None
            if r: row.update({f'{nom}_{k}':r[k] for k in ['total','prix','valeur','ecart','pv0']})
        res.append(row)
    print(f"   calendrier {cal} fait ({round(time.time()-t0)} s)", flush=True)
d=pd.DataFrame(res).sort_values('m'); d.to_csv(RACINE+'/calculs_papier/etage4_trimestres.csv',index=False)
print("3/3 résultats (brut avant frais, %/an ; t sur les trimestres empilés des 3 calendriers, corrigé du chevauchement)", flush=True)
ann=lambda c: np.mean([(1+y[c].dropna()).prod()**(4/y[c].notna().sum())-1 for _,y in d.groupby('cal')])
print(f"part moyenne des banques dans le top 10 : {d.part_banques.mean():.0%} (univers : {np.mean([banque(x) for x in v.columns]):.0%} des titres)")
for g in ['top10','top10_banques','top10_autres','univers','univ_banques','univ_autres']:
    lg=np.log1p(d[f'{g}_ecart']); print(f"{g:14s} total {ann(g+'_total')*100:6.2f} | valeur {ann(g+'_valeur')*100:+6.2f} | écart qui se referme {ann(g+'_ecart')*100:+6.2f} (t={nw(lg):+.2f}) | cours/valeur à l'achat {d[g+'_pv0'].median():.2f} | {d[g+'_total'].notna().sum()} trimestres")
for a,b in [('top10_banques','univ_banques'),('top10_autres','univ_autres'),('top10','univers')]:
    x=d[f'{a}_total']-d[f'{b}_total']; y=np.log1p(d[f'{a}_ecart'])-np.log1p(d[f'{b}_ecart'])
    print(f"{a} - {b} : rendement {x.mean()*400:+.2f} pts/an (t={nw(x):+.2f}) | rattrapage {y.mean()*400:+.2f} pts/an (t={nw(y):+.2f})")
