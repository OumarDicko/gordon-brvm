import pandas as pd,numpy as np,json
s='verification/seuils/';p='reproduction/'
a=pd.read_csv(s+'parcours.csv',sep=';',decimal=',')
a=a[(a.regle=='0.1')&(a.achat<'2020')].sort_values('achat')
g=pd.read_csv(p+'moteur/variantes_base/gordon_dernier_benef_courant.csv')
r=pd.read_csv(p+'moteur/rendements_mensuels.csv',index_col=0)
e=json.load(open(s+'eligible.json'))
f=pd.read_csv(p+'hf_div/frac/ajustements.csv')
for x in f.itertuples():
 g.loc[(g.mois<x.date_effet[:7])&(g.ticker==x.ticker),['cours','valeur','eps']]/=x.facteur
g=g.set_index(['ticker','mois'])
end='2019-12'
def held(m):return set(a[(a.achat<=m)&(a.fin>m)].titre)
def perf(m,n):return (r.loc[m:n].iloc[1:]+1).prod(min_count=len(r.loc[m:n])-1)-1
def test(x):
 t=x.titre;m=x.achat;n=x.fin
 aa=g.loc[t,m];bb=g.loc[t,end];y=perf(m,n);q=perf(m,min(n,end))
 assert np.isclose(y[t],x.rendement_brut_titre)
 peers=list(set(e[m])-held(m))
 oth=y[peers].dropna()
 ix=perf(end,n) if n>end else None
 return [t,m,n,aa.exercice,bb.exercice,q[t],bb.cours/aa.cours-1,bb.eps/aa.eps-1,bb.valeur/aa.valeur-1,y[t],len(oth),oth.median(),(oth>0).mean(),(oth<y[t]).mean(),ix[t] if n>end else None,ix[peers].median() if n>end else None,ix[list(set(e[end])-held(end))].median() if n>end else None, q[peers].median()]
b=pd.DataFrame([test(x) for x in a.itertuples()],columns='t m n ex1 ex2 ret19 prix eps val ret N med pos pct post postmed postdec med19'.split())
op=b[b.n>end];neg=op[op.ret19<0]
if __name__=='__main__':
 print(neg.round(3).to_string(index=False))
 for h in [b,op,neg,neg[neg.eps>=0],neg[(neg.eps<0)&(neg.eps>neg.prix)],neg[neg.eps<=neg.prix],neg[neg.eps.isna()]]:
  print('n',len(h),'win',sum(h.ret>0),'beat',sum(h.ret>h.med),'beat19',sum(h.ret19>h.med19),'post',sum(h.post>h.postdec),sum(h.post>h.postmed),'median',h.ret.median(),h.med.median(),h.pos.mean(),h.pct.mean())
 print(b[['t','m','n','N','ret','med']].round(3))
