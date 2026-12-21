import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
"""Chiffres du papier v8 (13/12/2026) : modèle principal = Gordon au dernier résultat courant, base propre."""
import pandas as pd, numpy as np, time, json
t0=time.time(); etape=lambda s: print(f"[{round(time.time()-t0)} s] {s}",flush=True)
exec(open(RACINE+'/calculs_papier/outils.py').read()); exec(open(RACINE+'/calculs_papier/arch_v8.py').read())
F_PRINC='variantes_base/gordon_dernier_benef_courant.csv'
def nw(x,L):
    x=pd.Series(x).dropna(); n=len(x); e=x-x.mean(); s=(e@e)/n
    for l in range(1,L+1): s+=2*(1-l/(L+1))*(e[l:].values@e[:-l].values)/n
    return x.mean(), np.sqrt(s/n)
ann=lambda w: w.iloc[-1]**(12/len(w))-1
def tr(v,regle,frais=FRAIS):
    S={c:strategie(v,regle,c,frais=frais) for c in CAL}; W=pd.DataFrame({c:(1+S[c]['serie']).cumprod() for c in CAL}).dropna().mean(axis=1)
    return W,S
def risque(w, rf):
    # La richesse initiale vaut 1 avant le premier rendement mensuel.
    x = w / w.shift(1, fill_value=1.0) - 1
    vol = x.std() * np.sqrt(12)
    exces = x - rf.loc[x.index] / 12
    perte = (w / w.cummax().clip(lower=1.0) - 1).min()
    return vol, exces.mean() * 12 / vol, perte

OUT={}
G=charge(F_PRINC); v=pivot(G); rf=G.groupby('m').rf.median()
etape("1/7 corrélation de rang à 12 mois")
ic=ic_mensuels(G,h=12); m_,s_=nw(ic,11)
OUT.update(valorisations=len(G),societes=int(G.ticker.nunique()),titres_mois_median=float(G.groupby('m').size().median()),
           eligibles_median=float(np.median([len(eligibles(v,m)) for m in v.index])),
           IC=ic.mean(),IC_bas=m_-2*s_,IC_haut=m_+2*s_,IC_t=m_/s_,IC_positifs=(ic>0).mean(),IC_mois=len(ic),
           premier_mois=str(G.m.min()),dernier_mois=str(G.m.max()))
etape("2/7 portefeuilles après frais (trois tranches)")
W={}; S={}
for nom,regle in [('top10_s15','top 10 s15'),('top10','top 10'),('tiers1','tiers 1'),('tiers2','tiers 2'),('tiers3','tiers 3'),('univers','univers')]:
    W[nom],S[nom]=tr(v,regle)
    vol, sharpe, perte = risque(W[nom], rf)
    OUT.update({f'{nom}_rendement':ann(W[nom]),f'{nom}_vol':vol,f'{nom}_sharpe':sharpe,f'{nom}_perte_max':perte,
                f'{nom}_rotation':np.mean([S[nom][c]['rotation'] for c in CAL])})
    print('   ',nom,round(ann(W[nom])*100,2),flush=True)
for c in CAL: OUT[f'top10_s15_cal_{c}']=S['top10_s15'][c]['net']
R_=pd.concat([pd.DataFrame({k:[1.0] for k in W},index=pd.PeriodIndex([str(MOIS[0])],freq='M')),pd.DataFrame(W)]).pct_change().dropna()   # 21/12/2026 : le premier mois compte (142 rendements)
for a,b in [('top10_s15','univers'),('top10','univers'),('tiers1','tiers3'),('top10_s15','top10')]:
    mu,se=nw(R_[a]-R_[b],3); OUT[f'{a}-{b}']=ann(W[a])-ann(W[b]); OUT[f't {a}-{b}']=mu/se
pd.to_pickle(pd.DataFrame(W),'richesse_v8.pkl')
etape("3/7 avant frais (sélection et frais)")
for nom,regle in [('top10_s15','top 10 s15'),('univers','univers'),('top10','top 10')]:
    w,_=tr(v,regle,0); OUT[f'{nom}_brut']=ann(w)
etape("4/7 années civiles")
Wp=pd.DataFrame(W); Wp=pd.concat([pd.DataFrame({k:[1.0] for k in W},index=pd.PeriodIndex([str(MOIS[0])],freq='M')),Wp])
# 21/12/2026 : 2015 mesurée depuis le premier mois (février à décembre)
y=Wp.groupby(Wp.index.year).last(); _p=y.shift(1); _p.iloc[0]=Wp.iloc[0]; Y=(y/_p-1)*100; Y['ecart']=Y.top10_s15-Y.univers; Y.to_csv('annuel_v8.csv')
OUT.update(annees_positives=int((Y.ecart>0).sum()),annees=len(Y),ecart_annuel_median=float(Y.ecart.median()))
etape("5/7 contributions par titre (top 10 s15, moyenne des 3 calendriers)")
C=sum(S['top10_s15'][c]['contrib'].fillna(0) for c in CAL)/3; tot=C.sum().sort_values(ascending=False); tot=tot[tot!=0]
cum=tot.cumsum()/tot.sum()
pd.DataFrame({'contribution':tot,'cumul':cum,'banque':[banque(t) for t in tot.index]}).to_csv('contributions_v8.csv')
OUT.update(titres_passes=len(tot),titres_positifs=int((tot>0).sum()),part_5=cum.iloc[4],part_10=cum.iloc[9],
           part_banques=tot[[banque(t) for t in tot.index]].sum()/tot.sum(),banques_passees=int(sum(banque(t) for t in tot.index)),
           part_perdants=tot[tot<0].sum()/tot.sum(),top5=list(tot.index[:5]),top10_banques=int(sum(banque(t) for t in tot.index[:10])),
           plus_mauvais=list(tot.index[-3:]))
# sensibilité : sans les deux meilleurs / deux pires de l'univers
etape("6/7 part des banques")
part=[]
for c in CAL:
    for m in v.index:
        if m.month in CAL[c]:
            el=eligibles(v,m)
            if len(el)>=10: part.append(np.mean([banque(t) for t in el.index[:10]]))
OUT['part_banques_top10']=float(np.mean(part)); OUT['part_banques_titres']=float(np.mean([banque(t) for t in v.columns]))
json.dump({k:(float(x) if isinstance(x,(np.floating,float,int,np.integer)) else x) for k,x in OUT.items()},open('chiffres_v8.json','w'),indent=1,ensure_ascii=False)
for k,x in OUT.items(): print(f'{k}: {round(x*100,2) if isinstance(x,float) and abs(x)<5 and not k.startswith(("t ","IC","titres_mois","eligibles")) and "sharpe" not in k else x}')
etape("7/7 contributions par titre de l'univers éligible (même calcul)")
C=sum(S['univers'][c]['contrib'].fillna(0) for c in CAL)/3; tu=C.sum().sort_values(ascending=False); tu=tu[tu!=0]; cu=tu.cumsum()/tu.sum()
OUT.update(univers_titres=len(tu),univers_perdants=int((tu<0).sum()),univers_part_5=cu.iloc[4],univers_part_10=cu.iloc[9])
json.dump({k:(float(x) if isinstance(x,(np.floating,float,int,np.integer)) else x) for k,x in OUT.items()},open('chiffres_v8.json','w'),indent=1,ensure_ascii=False)
print({k:OUT[k] for k in ['univers_titres','univers_perdants','univers_part_5','univers_part_10']})
