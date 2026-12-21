import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
"""Chiffres complémentaires du papier v8 : versions comparées à l'univers du modèle principal, coût d'impact, indice."""
import pandas as pd, numpy as np, time, json
t0=time.time(); etape=lambda s: print(f"[{round(time.time()-t0)} s] {s}",flush=True)
exec(open(RACINE+'/calculs_papier/outils.py').read()); exec(open(RACINE+'/calculs_papier/arch_v8.py').read())
def nw(x,L):
    x=pd.Series(x).dropna(); n=len(x); e=x-x.mean(); s=(e@e)/n
    for l in range(1,L+1): s+=2*(1-l/(L+1))*(e[l:].values@e[:-l].values)/n
    return x.mean(), np.sqrt(s/n)
ann=lambda w: w.iloc[-1]**(12/len(w))-1
def rdt(w): x=w.pct_change(); x.iloc[0]=w.iloc[0]-1; return x   # rendements mensuels, premier mois compris (richesse de départ : 1), comme les autres t du papier (21/12/2026)
def tr(v,regle,frais=FRAIS):
    S={c:strategie(v,regle,c,frais=frais) for c in CAL}; return pd.DataFrame({c:(1+S[c]['serie']).cumprod() for c in CAL}).dropna().mean(axis=1)
P='variantes_base/gordon_dernier_benef_courant.csv'; vP=pivot(charge(P)); U=tr(vP,'univers')
etape("1/4 versions comparées à l'univers du modèle principal (15,83 %)")
V=[('principal','Modèle principal',P),('cent','Gordon, 100 % du bénéfice distribuable','variantes_base/_payout_un_meme.csv'),
   ('benef','Bénéfice courant / cours','variantes_base/_benef_cours.csv'),('div','Dividende du modèle / cours','variantes_base/_div_cours.csv'),
   ('cent_tous','100 % distribuable, avec les sociétés sans dividende','variantes_base/gordon_payout_un_tous.csv'),
   ('rn_complet','Résultat net complet (sans retraitement)','variantes_base/gordon_dernier_benef.csv'),
   ('sans_hao','Résultat sans HAO seulement','variantes_base/gordon_dernier_benef_sans_hao.csv')]
rows=[]; WW={}
for k,nom,f in V:
    G=charge(f); v=pivot(G); ic=ic_mensuels(G,h=12); m,s=nw(ic,11); r=dict(cle=k,version=nom,valorisations=len(G),IC=m,IC_t=m/s)
    for tp,regle in [(10,'top 10'),(15,'top 10 s15')]:
        w=tr(v,regle); WW[(k,tp)]=w; x=(rdt(w)-rdt(U)).dropna(); mu,se=nw(x,3)
        r[f'top10_s{tp}']=ann(w); r[f'ecart_s{tp}']=ann(w)-ann(U); r[f't_s{tp}']=mu/se
    rows.append(r); print('   ',nom,round(r['IC'],3),round(r['ecart_s15']*100,2),round(r['t_s15'],2),flush=True)
T=pd.DataFrame(rows); T.to_csv('versions_v8.csv',index=False)
for k in ['cent','benef']:
    x=(rdt(WW[('principal',15)])-rdt(WW[(k,15)])).dropna(); mu,se=nw(x,3); print(f'   principal - {k} (s15) : {(ann(WW[("principal",15)])-ann(WW[(k,15)]))*100:.2f}, t={mu/se:.2f}')
etape("2/4 sans SAPH, SOGB, PALM (retirées du choix et de l'univers)")
M3={'SPHC','SOGC','PALC'}; G=charge(P); G=G[~G.ticker.isin(M3)]; v=pivot(G); U3=tr(v,'univers'); w=tr(v,'top 10 s15'); x=(rdt(w)-rdt(U3)).dropna(); mu,se=nw(x,3)
sm=dict(top10_s15=ann(w),univers=ann(U3),ecart=ann(w)-ann(U3),t=mu/se); print('   ',{k:round(x,4) for k,x in sm.items()})
etape("3/4 coût d'impact (carnets ICF : coût = exp(-3,589) x^0,390, plafond 30 %)")
s=open(RACINE+'/moteur_papier/tampon_base.py').read(); exec(s[s.index('A,B=np.exp'):s.index('def nw(x,L)')])
imp=[]
for K,croit in [(1,False),(10e6,False),(50e6,False),(100e6,False),(10e6,True),(50e6,True),(100e6,True)]:   # croit (audit 3) : ordres calculés sur le capital accumulé et non sur le capital de départ
    Sw={c:strat('top 10',c,K,15,vP,croit) for c in CAL}; Su={c:strat('univers',c,K,15,vP,croit) for c in CAL}
    w=pd.DataFrame({c:(1+Sw[c][0]).cumprod() for c in CAL}).dropna().mean(axis=1); u=pd.DataFrame({c:(1+Su[c][0]).cumprod() for c in CAL}).dropna().mean(axis=1)
    x=(rdt(w)-rdt(u)).dropna(); mu,se=nw(x,3)
    imp.append(dict(capital=K,ordres='capital accumulé' if croit else 'capital de départ',top10_s15=ann(w),univers=ann(u),ecart=ann(w)-ann(u),t=mu/se,impact_moyen_top10=np.mean([Sw[c][1] for c in CAL])))
    print('   ',imp[-1],flush=True)
pd.DataFrame(imp).to_csv('impact_v8.csv',index=False)
etape("4/4 BRVM Composite")
c=pd.read_csv(RACINE+'/reproduction/beta/brvm_composite_mensuel.csv').set_index('m').brvm_composite
_n=(pd.Period('2026-11','M')-pd.Period(str(MOIS[0]),'M')).n; sm['brvm_composite_annuel']=float((c['2026-11']/c[str(MOIS[0])])**(12/_n)-1)   # 21/12/2026 : même période que les portefeuilles, hors dividendes
print('BRVM Composite, rendement annuel hors dividendes', round(100*sm['brvm_composite_annuel'],2), _n, 'mois')

json.dump(dict(sans_matieres=sm),open('chiffres_v8b.json','w'),indent=1)
