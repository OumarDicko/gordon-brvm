"""Ce que deviennent les titres le mois suivant (sections 4, 6 et 7). Lancer depuis la racine, après portefeuille_marge.py."""
import sys,json,pickle; sys.path.insert(0,'verification')
import numpy as np,pandas as pd
G=pd.read_csv('reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv').set_index(['mois','ticker']); E=json.load(open('verification/seuils/eligible.json'))
R=pd.read_csv('reproduction/moteur/rendements_mensuels.csv',index_col=0); F=pd.read_csv('calculs_papier/familles_v8.csv',index_col=0).iloc[:,0]
M=[str(m) for m in pd.period_range('2015-01','2026-10',freq='M')]; nx=lambda m,h=1:str(pd.Period(m,'M')+h)
def nw(x,L=3):
    x=np.asarray(x,float);x=x[~np.isnan(x)];e=x-x.mean();n=len(e);g=[(e[l:]*e[:n-l]).sum()/n for l in range(L+1)];return x.mean()/np.sqrt((g[0]+2*sum((1-l/(L+1))*g[l] for l in range(1,L+1)))/n)
SIG={'E':lambda b:b.eps/b.cours,'Ed':lambda b:b.eps/b.cours*b.payout,'ER':lambda b:b.eps/b.cours/(b.beta*b.rp),'G':lambda b:b.potentiel,'d':lambda b:b.payout,'R':lambda b:1/(b.beta*b.rp),'dR':lambda b:b.payout/(b.beta*b.rp)}
from fortes_hausses import places
def crit(r,c):
    pts=places(r)
    n=len(r);hi=r.rank(ascending=False,method='min');lo=r.rank(method='min')
    return dict(bat=(r[c]>r.median()).mean(),hbat=(r>r.median()).mean(),bon=(hi[c]<=n/3).mean(),hbon=(hi<=n/3).mean(),mal=(lo[c]<=n/3).mean(),hmal=(lo<=n/3).mean(),top=pts[c].mean(),htop=pts.mean())
def mensuel(choix):
    q={}
    for m in M:
        r=R.loc[nx(m)].dropna();c=[t for t in choix(m) if t in r.index]
        if c:q[m]=crit(r,c)
    return pd.DataFrame(q).T
def res(d,nom):
    print(f'\n{nom} ({len(d)} mois)'); [print(f"  {a} {100*d[a].mean():.2f} contre {100*d['h'+a].mean():.2f} t={nw(d[a]-d['h'+a]):.2f}") for a in('bat','mal','bon','top')]
top=lambda s:(lambda m:SIG[s](G.loc[m].loc[E[m]]).sort_values(ascending=False,kind='stable').index[:10])
D={s:mensuel(top(s)) for s in SIG}; res(D['G'],'dix premiers'); mg=mensuel(lambda m:[t for t in E[m] if G.at[(m,t),'potentiel']>.10]); res(mg,'titres avec plus de 10 % de marge')
an=D['G'].groupby(D['G'].index.str[:4]).mean(); print((100*an[['bat','hbat','mal','hmal']]).round(2).T.to_string())
# corrélation par durée
def ic(s,h,garde=None):
    o={}
    for m in M:
        if nx(m,h)>'2026-11':continue
        f=R.loc[nx(m):nx(m,h)]; ok=f.columns[f.notna().all()]; b=G.loc[m]; x=SIG[s](b).dropna(); x=x[x.index.isin(ok)]
        if garde is not None:x=x[F.reindex(x.index)==garde]
        if len(x)<(4 if garde is not None else 11):continue
        r=(1+f[x.index]).prod()-1
        if x.nunique()>1 and r.nunique()>1:o[m]=x.rank().corr(r.rank())
    return pd.Series(o)
H={h:(lambda z:(z.mean(),nw(z,max(3,h-1)),len(z),(z>0).mean()))(ic('G',h)) for h in (1,3,6,9,12)}
print('\ncorrélation par durée',{h:tuple(np.round(v,3)) for h,v in H.items()})
S={}
for s in SIG:
    a=ic(s,1); d=D[s]; S[s]=dict(ic=a.mean(),t=nw(a),bat=100*d.bat.mean(),tbat=nw(d.bat-d.hbat),mal=100*d.mal.mean(),tmal=nw(d.mal-d.hmal))
S=pd.DataFrame(S).T;print('\n7 combinaisons, mois suivant\n',S.round(3).to_string())
g=ic('G',1)
for s in('E','Ed','ER'):
    a=ic(s,1);print('Gordon moins',s,'corr',round((g-a).mean(),3),'t',round(nw(g-a),2),'dernier tiers',round(100*(D['G'].mal-D[s].mal).mean(),2),'t',round(nw(D['G'].mal-D[s].mal),2))
FA={}
for f in F.unique():
    for s in('G','E','Ed'):
        a=ic(s,1,f);FA[(f,s)]=(a.mean(),nw(a),len(a))
print('\nfamilles, mois suivant');print(pd.Series(FA).map(lambda v:f'{v[0]:.3f} (t {v[1]:.2f}, {v[2]})').unstack().to_string())
# poids par famille (dix premiers, règle du papier) et portefeuille avec marge
import importlib.util; sp=importlib.util.spec_from_file_location('pb','verification/poids_banques.py'); txt=open('verification/poids_banques.py').read().replace('poids.append(p[finance].sum())','poids.append([p[(f==x).to_numpy()].sum()/p.sum() for x in FAM])').replace('return pd.DataFrame(resultats, index=r.index[:-1])','return {k:100*np.array(v).mean(0) for k,v in resultats.items()}').replace('Path(__file__).resolve().parents[1]','Path(".").resolve()')
FAM=list(F.unique()); ns={'FAM':FAM,'__name__':'x'};exec(txt,ns); PF=pd.DataFrame(ns['calcul'](),index=FAM);print('\npoids');print(PF.round(2).to_string())
p=pd.read_csv('verification/achats_marge.csv');p['f']=p.titre.map(F);A=p.groupby('f').rendement.agg(achats='size',gain=lambda x:(x>0).sum(),median='median');print(A)
print('titres par famille',F.value_counts().to_dict())
pickle.dump(dict(D=D,mg=mg,H=H,S=S,FA=FA,PF=PF,A=A,an=an),open('verification/mois_suivant.pkl','wb'))
