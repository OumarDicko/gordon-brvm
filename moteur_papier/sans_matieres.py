import pandas as pd, numpy as np
s=open('tampon_base.py').read(); exec(s[:s.index('rows=[]\nfor base,d')])
MATIERES={'SPHC','SOGC','PALC'}   # SAPH, SOGB, PALM : résultat lié au cours mondial du caoutchouc / de l'huile de palme (décision d'Oumar, 13/12, 18 h 12-18 h 15)
fich=[('Lissé 5 ans (papier)','gordon.csv'),('Lissé 5 ans courant','gordon_lisse_courant.csv'),('Dernier bénéfice courant','gordon_dernier_benef_courant.csv')]
def pv_(f,sans): d=charge('variantes_base/'+f); d=d[~d.ticker.isin(MATIERES)] if sans else d; return pivot(d)
rows=[]
for debut in ['2014-12','2016-06']:
    MOIS=pd.period_range(debut,'2026-10',freq='M')
    for sans in [False,True]:
        U,_=courbe('univers',pv_('gordon.csv',sans))
        for nom,f in fich:
            r=dict(debut=debut,version=nom,societes='sans SAPH, SOGB, PALM' if sans else 'toutes',univers=round(ann(U)*100,2))
            for tp in [10,15]:
                w,_=courbe('top 10',pv_(f,sans),tp); x=(w.pct_change()-U.pct_change()).dropna(); mu,se=nw(x,3)
                r[f'top10_s{tp}']=round(ann(w)*100,2); r[f'ecart_s{tp}']=round((ann(w)-ann(U))*100,2); r[f't_s{tp}']=round(mu/se,2)
            rows.append(r)
T=pd.DataFrame(rows); T.to_csv('sans_matieres.csv',index=False); print(T.to_string(index=False))
