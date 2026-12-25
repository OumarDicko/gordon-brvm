"""Compléments de la section 8 : stabilité du seuil, mois liquides, poids maximal, comparaison au classement mensuel (24/12/2026).
À placer dans verification/seuils/ et à lancer depuis la racine du dépôt. Calcul écrit séparément de calcul.py."""
import pandas as pd,numpy as np,json
R0='./'
G=pd.read_csv(R0+'reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv')
pot=G.pivot(index='mois',columns='ticker',values='potentiel')
b=pd.read_parquet(R0+'reproduction/hf_prix/data/boc_actions.parquet'); print(b.columns.tolist(), b.date.min(), b.date.max())
b['m']=pd.to_datetime(b.date).dt.strftime('%Y-%m')
ses=b[b.volume>0].groupby(['m','symbole']).date.nunique().unstack()
ret=pd.read_csv(R0+'reproduction/moteur/rendements_mensuels.csv',index_col=0)
M=[m for m in sorted(pot.index) if '2015-01'<=m<='2026-11']; print(len(M),M[0],M[-1])
elig={m:[t for t in pot.columns if pot.at[m,t]==pot.at[m,t] and ses.at[m,t]>=5] if True else 0 for m in M}
E=json.load(open(R0+'verification/seuils/eligible.json')); print('listes différentes',sum(set(elig[m])!=set(E[m]) for m in M[:-1]),'ordre',sum(sorted(elig[m],key=lambda t:-pot.at[m,t])!=E[m] for m in M[:-1]))
s=b[b.symbole=='SEMC'].sort_values('date'); c=[k for k in b.columns if 'cours' in k or 'cl' in k][:4]; print(s[s.date.astype(str)>'2023-11'].groupby('m').agg(n=('date','size'),v=('volume',lambda x:(x>0).sum()),**{k:(k,'last') for k in c}).to_string())
print(ret['SEMC'].loc['2023-10':].to_string()); print(pot['SEMC'].loc['2023-10':].to_string())
def sim(seuil,sans=(),frais=.0126,semc='maintien',plaf=None):
    w={};cash=1.;W=[];H=[];mw=[];nb=0
    for a,z in zip(M[:-1],M[1:]):
        tot=cash+sum(w.values()); p={t:v/tot for t,v in w.items()}
        ach=[t for t in elig[a] if pot.at[a,t]>seuil and t not in sans]
        garde={t:p[t] for t in p if t not in ach and not pot.at[a,t]<=0}
        cible=dict(garde); r=1-sum(garde.values())
        for t in ach: cible[t]=r/len(ach) if plaf is None else min(plaf,r/len(ach))
        T=sum(abs(cible.get(t,0)-p.get(t,0)) for t in set(cible)|set(p)); tot*=1-frais*T
        w={}
        for t,x in cible.items():
            g=ret.at[z,t] if t in ret else np.nan
            if g!=g:
                assert t=='SEMC',(t,z)
                g=1590/700-1 if z=='2026-01' and semc=='maintien' else 0
            w[t]=x*tot*(1+g)
        cash=tot*(1-sum(cible.values())); W.append(cash+sum(w.values())); mw.append(max(cible.values(),default=0)); nb+=not cible; H.append(cible)
    W=pd.Series(W,index=M[1:]); return W,H,nb,max(mw)
def st(W,a=None,b=None):
    x=pd.concat([pd.Series({M[0]:1.}),W]); r=x.pct_change().dropna(); r=r.loc[a:b]; q=(1+r).cumprod(); q=pd.concat([pd.Series({'0':1.}),q]); return q.iloc[-1]-1,q.iloc[-1]**(12/len(r))-1,r.std()*12**.5,(q/q.cummax()-1).min()

def nw(d,L=3):
    n=len(d); u=(d-d.mean()).values; v=(u**2).sum()/n+sum(2*(1-l/(L+1))*(u[l:]*u[:-l]).sum()/n for l in range(1,L+1)); return d.mean()/np.sqrt(v/n)
f=lambda W:pd.concat([pd.Series({M[0]:1.}),W]).pct_change().dropna()
an=lambda r:(1+r).prod()**(12/len(r))-1
P=pd.read_csv(R0+'contre_calcul/richesse.csv',index_col=0)['principal'].pct_change().dropna()
def rang():
    w={};T=1;W=[]
    for a,z in zip(M[:-1],M[1:]):
        o=sorted(elig[a],key=lambda t:-pot.at[a,t]); k=[t for t in o[:15] if t in w]; c={t:.1 for t in (k+[t for t in o if t not in k])[:10]}
        T*=1-.0126*sum(abs(c.get(t,0)-w.get(t,0)) for t in set(c)|set(w)); r={t:(ret.at[z,t] if ret.at[z,t]==ret.at[z,t] else 0) for t in c}; g=1+sum(c[t]*r[t] for t in c); w={t:c[t]*(1+r[t])/g for t in c}; T*=g; W.append(T)
    return pd.Series(W,index=M[1:])
W,H,nb,mw=sim(.2); x=f(W); y=f(rang()); print('#20 %.4f mensuel %.4f t contre principal %.2f contre mensuel %.2f max %.4f'%(an(x),an(y),nw(x-P),nw(x-y),mw))
l=[m for m,h in zip(M,H) if not h]; print('#liquide',len(l),l[0],l[-1],M[:33]==l)
n=[m for m in M[:-1] if not any(pot.at[m,t]>0 for t in elig[m])]; print('#aucun sous-évalué',len(n),n[-1],M.index(n[-1])+1)
print('#grille',[(s,round(100*an(f(sim(s)[0])),2)) for s in (.05,.1,.15,.2,.25,.3,.35,.4)])
print('#poids',[(m,max(h,key=h.get),round(100*max(h.values()),2)) for m,h in zip(M,H) if h and max(h.values())>.25])
print('#SEMC sans',round(100*an(f(sim(.2,('SEMC',))[0])),2)); print('#2015',round(100*((1+P.loc[:'2015-12']).prod()-1),2))
p=pd.read_csv(R0+'verification/seuils/parcours.csv',sep=';',decimal=',',encoding='utf-8-sig'); r=p[p.regle=='Rang']; s=r[r.cours_achat>r.valeur_achat]; print('#entrées',len(r),len(s),sorted(s.achat))
