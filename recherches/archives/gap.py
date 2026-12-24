exec(open('cent.py').read().split('a=run')[0])
B=G.assign(b=G.eps/G.cours).pivot(index='mois',columns='ticker',values='b')*P
M=P*(1+T)/B
d=run(T).query("Issue=='Cible'").copy()
d['avant']=d.Cible/d.Cours_initial-1
d['apres']=d.Valeur_finale/d.Cours_final-1
d['moins']=d.apres<d.avant
print(d[['Titre','Fin','avant','apres','moins']].round(3))
for r in d.itertuples():
 z=M.loc[r.Achat:r.Fin,r.Titre];w=B.loc[r.Achat:r.Fin,r.Titre]
 print(r.Titre,round(max((z/z.iloc[0]-1).abs().max(),(w/w.iloc[0]-1).abs().max()),3),z.isna().sum())
