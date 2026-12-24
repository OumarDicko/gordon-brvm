exec(open('cyc.py').read().split('print(pd.crosstab')[0])
OPT={'rn_courant':True}
BASE=pd.read_excel('../donnees/donnees_papier.xlsx',sheet_name='comptes_par_document')
BASE.date_publication=pd.to_datetime(BASE.date_publication)
s=open('../moteur_papier/lancer_base.py').read(); exec(s[s.index('BASE = BASE.rename'):s.index('def _m(')])
bank=set(pd.read_csv('../moteur_papier/dividende_eco_donnees.csv').query('banque').ticker)
results=[]
for r in d.itertuples():
 t=r.titre; m=pd.Period(r.achat).end_time
 h=_connus(t,m).set_index('exercice');ex=int(h.index.max())
 assert ex==G[(G.mois==r.achat)&(G.ticker==t)].exercice.item()
 f=h.reindex(range(ex-4,ex+1))
 e=f.rn_courant/1e6
 assert e.iloc[-1]>0
 if t in bank:
  den=h.cp.reindex(f.index-1).set_axis(f.index)
  size=f.cp.iloc[-1]
 else:
  den=f.ca
  size=den.iloc[-1]
 rates=f.rn_courant/den.where(den>0)
 norm=rates.median()*size/1e6 if rates.count()>=2 else np.nan
 initial=r.v0/r.p0
 pot=(initial*norm/e.iloc[-1]-1)*100
 disp=e.std(ddof=0)/e.abs().mean()*100 if e.count()>=3 else np.nan
 swings=200*e.diff().abs()/(e.abs()+e.shift().abs())
 results.append([t,r.achat,ex,r.cause=='baisse seule',*e.values,e.count(),disp,swings.mean() if swings.count()>=2 else np.nan,(initial-1)*100,pot,rates.count(),norm,f.perimetre.nunique(),r.cause])
z=pd.DataFrame(results,columns='t achat ex perte n4 n3 n2 n1 n0 n dispersion swing potentiel normalise k norm per cause'.split()).sort_values(['perte','t'],ascending=[False,True])
print(z.round(1).to_string(index=False))
print(z.groupby('perte')[['dispersion','swing','normalise']].agg(['median','count']))
print(pd.crosstab(z.cause,np.select([z.normalise.isna(),z.normalise<=20],['manque','évité'],'gardé')))
z.to_csv('normalise.csv',index=False)
