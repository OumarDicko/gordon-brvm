import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
"""Rôle économique du dividende, base propre (13/12/2026) :
1. stabilité de la part distribuée, banques contre autres sociétés ;
2. banques : fonds propres / crédits à la clientèle et part distribuée ;
3. prévision du dividende suivant : modèle principal (dernier résultat courant x part distribuée médiane) contre dernier dividende."""
import sys, numpy as np, pandas as pd, time
t0=time.time(); sys.argv=['x','analyse','{}']
src=open(RACINE+'/moteur_papier/lancer_base.py').read().split('titres = sorted')[0]
exec(src)
FIN=pd.Timestamp('2026-11-30')
print("5/8 montants par société-exercice (périmètre et dernière version connus fin novembre 2026)",flush=True)
rows=[]
for t in sorted(ARCH):
    g=_connus(t,FIN)
    if g is None: continue
    for r in g.itertuples():
        y=int(r.exercice); d=DV[(DV.ticker==t)&(DV.exercice==y)&(DV.connu<=FIN)]
        D=sum(x.div*actions(t,x.ex) for x in d.itertuples()) if len(d) else 0.0
        rows.append(dict(ticker=t,exercice=y,banque=ARCH[t]=='BANQUE',perimetre=r.perimetre,rn=r.rn_courant,cp=r.cp,div=D,
                         dps=D/SH26[t] if SH26.get(t) else np.nan))
A=pd.DataFrame(rows); A=A[(A.exercice>=2013)&(A.exercice<=2025)]
A['payout']=np.where(A.rn>0,(A['div']/A.rn).clip(0,1),np.nan)
print(f"   {len(A)} société-exercices, {A.ticker.nunique()} sociétés ({round(time.time()-t0)} s)",flush=True)

print("6/8 stabilité de la part distribuée",flush=True)
A=A.sort_values(['ticker','exercice']); A['dp']=A.groupby('ticker').payout.diff().abs()
A.loc[A.groupby('ticker').exercice.diff()!=1,'dp']=np.nan
st=[]
for b,g in A.groupby('banque'):
    soc=g.groupby('ticker').dp.median().dropna()
    st.append(dict(groupe='banques' if b else 'autres sociétés',societes=len(soc),
        variation_mediane_points=round(g.dp.median()*100,2),mediane_par_societe=round(soc.median()*100,2),
        part_variations_sup_20pts=round((g.dp.dropna()>0.20).mean()*100,1),paires=int(g.dp.notna().sum()),
        part_distribuee_mediane=round(g.payout.median()*100,2)))
S1=pd.DataFrame(st); print(S1.to_string(index=False),flush=True)

print("7/8 banques : fonds propres / crédits à la clientèle",flush=True)
P=pd.read_excel(RACINE+'/donnees/donnees_papier.xlsx',sheet_name='credits_clientele')   # crédits à la clientèle de la base propre b419 (outils/dettes_et_credits.py), 20/12/2026
c=P[P.code_harmonise.isin(['PRA06','B02'])].copy()
c=c.merge(BASE[['document','date_publication']].drop_duplicates('document'),on='document',how='inner')
c=c[c.date_publication<=FIN].sort_values('date_publication')
cr=c.groupby(['ticker','exercice','perimetre']).valeur_fcfa.last().rename('credits').reset_index()
B=A[A.banque].merge(cr,on=['ticker','exercice','perimetre'],how='left')
B['fp_credits']=B.cp/B.credits
B=B[B.fp_credits.notna()&B.payout.notna()&(B.credits>0)]
an=[]
for y,g in B.groupby('exercice'):
    if len(g)<6: continue
    h=g.fp_credits>=g.fp_credits.median()
    an.append(dict(exercice=y,banques=len(g),payout_fp_eleves=g[h].payout.median(),payout_fp_faibles=g[~h].payout.median()))
S2=pd.DataFrame(an); S2['plus_eleve']=S2.payout_fp_eleves>S2.payout_fp_faibles
print(S2.round(3).to_string(index=False))
print(f"   fonds propres élevés : {B[B.fp_credits>=B.groupby('exercice').fp_credits.transform('median')].payout.median()*100:.2f} % ; "
      f"faibles : {B[B.fp_credits<B.groupby('exercice').fp_credits.transform('median')].payout.median()*100:.2f} % ; "
      f"années où les élevés distribuent plus : {S2.plus_eleve.sum()}/{len(S2)}",flush=True)

print("8/8 prévision du dividende suivant",flush=True)
pr=[]
for t,g in A.groupby('ticker'):
    g=g.set_index('exercice')
    for y in g.index:
        if y+1 not in g.index or g.loc[y,'div']<=0 or g.loc[y+1,'div']<=0 or not g.loc[y,'rn']>0: continue
        pays=g.loc[y-4:y,'payout'].dropna()
        if not len(pays): continue
        mod=g.loc[y,'rn']*pays.median(); der=g.loc[y,'div']; vrai=g.loc[y+1,'div']
        pr.append(dict(ticker=t,exercice=y,banque=g.loc[y,'banque'],err_modele=abs(mod/vrai-1),err_dernier=abs(der/vrai-1)))
Q=pd.DataFrame(pr); S3=[]
for b,g in Q.groupby('banque'):
    w=g.groupby('exercice').apply(lambda x:(x.err_dernier.median()<x.err_modele.median())); 
    S3.append(dict(groupe='banques' if b else 'autres sociétés',paires=len(g),ecart_median_modele=round(g.err_modele.median()*100,2),
        ecart_median_dernier_div=round(g.err_dernier.median()*100,2),annees_dernier_meilleur=f'{int(w.sum())}/{len(w)}'))
S3=pd.DataFrame(S3); print(S3.to_string(index=False))
with pd.ExcelWriter('dividende_eco.xlsx') as x:
    S1.to_excel(x,'stabilite',index=False); S2.to_excel(x,'banques_fonds_propres',index=False); S3.to_excel(x,'prevision',index=False)
A.to_csv('dividende_eco_donnees.csv',index=False); Q.to_csv('dividende_eco_prevision.csv',index=False)
