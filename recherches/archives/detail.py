exec(open('attribution.py').read().split(';print(df.iloc')[0])
out=[]
for a in df.sort_values('vente').itertuples():
 t=a.titre;m=P.index[P.index.get_loc(a.vente)-1];p=P.at[m,t];v=p*(1+S.at[m,t])
 x,y=[g.loc[j,t] for j in [a.achat,a.vente]]
 u=G[(G.ticker==t)&(G.mois<=a.achat)&G.eps.notna()&(G.date_document.str[:7]<=G.mois)].drop_duplicates('exercice',keep='last').tail(3)
 e=[i.eps*P.at[i.mois,t]/i.cours for i in u.itertuples()]
 test=np.nan if len(e)!=3 or not np.all(np.diff(u.exercice)==1) else a.val0*np.median(e)/e[-1]/a.cours0-1
 dom=['Bénéfice par action','Distribution','Risque et taux'][np.argmin([a.eps,a.distrib,a.mult])]
 print(t,a.achat,a.vente,*(round(i,2) for i in [a.cours0,a.val0,p,v,a.cours1,a.val1,a.eps,a.distrib,a.mult]),'hist',u.exercice.tolist(),np.round(e,1),round(test,3))
 out.append([t,a.achat,a.vente,a.cours0,a.val0,p,v,a.cours1,a.val1,100*a.eps,100*x.payout,100*y.payout,x.beta,y.beta,100*x.rp,100*y.rp,100*x.rf,100*y.rf,100*a.mult,dom,a.si_fond,a.si_risque,a.suffit,len(e),100*test])
pd.DataFrame(out,columns='Titre|Entrée|Sortie|Cours initial|Valeur initiale|Cours mois précédent|Valeur mois précédent|Cours de sortie|Valeur à la sortie|Variation BPA (%)|Distribution initiale (%)|Distribution finale (%)|Bêta initial|Bêta final|Prime initiale (%)|Prime finale (%)|Taux sans risque initial (%)|Taux sans risque final (%)|Variation du multiplicateur (%)|Principal facteur de baisse depuis achat|Valeur si seuls BPA et distribution changent|Valeur si seuls risque et taux changent|Changement suffisant au cours de sortie (Les deux = chacun suffit, Combinés = ensemble uniquement)|Exercices disponibles (maximum 3)|Potentiel initial avec BPA médian sur 3 exercices consécutifs (%)'.split('|')).round(5).to_csv('Gordon_BRVM_14_sorties.csv',sep=';',decimal=',',index=False,encoding='utf-8-sig')
for r in b.itertuples():
 t=r.titre
 if ((df.titre==t)&(df.achat==r.entree)).any():continue
 u=G[(G.ticker==t)&(G.mois<=r.entree)&G.eps.notna()&(G.date_document.str[:7]<=G.mois)].drop_duplicates('exercice',keep='last').tail(3)
 e=[i.eps*P.at[i.mois,t]/i.cours for i in u.itertuples()]
 print(t,r.entree,np.nan if len(e)!=3 or not np.all(np.diff(u.exercice)==1) else r.cible*np.median(e)/e[-1]/r.cours-1)
