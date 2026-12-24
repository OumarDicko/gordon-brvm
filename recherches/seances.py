"""Relecture J+1 des entrées du seuil 10 %. Depuis la racine du dépôt.
Le lecteur du parquet restitue la convention documentée. Les premiers
scripts de recherche des dates de franchissement n'ont pas été retrouvés.
"""
from cohorte import a, r, f, g, p, end, neg, pd, np
ix = pd.read_csv(p+'beta/brvm_composite_mensuel.csv').set_index('m').date
dv = pd.read_csv(p+'hf_div_corr/dividendes.csv')
def adj(t,day):
    return f[(f.ticker==t)&(f.date_effet>day)].facteur.prod()

def cash(t,m,d):
    return dv[(dv.ticker==t)&(dv.ex.str[:7]==m)&(dv.ex<=d)].div_aj.sum()

def cible(t,jour):
    mois = jour[:7]
    vals = [g.loc[t, str(pd.Period(mois)-1)].valeur]
    if jour == ix[mois]:
        vals.append(g.loc[t,mois].valeur)
    return min((v for v in vals if pd.notna(v)), default=np.inf)*adj(t,jour)

def montant(x,day,opn):
    t=x.titre
    prev=str(pd.Period(day[:7])-1)
    pr=x.cours_achat
    z=1
    for mo in pd.period_range(x.achat,prev,freq='M')[1:]:
        m=str(mo)
        v=r.at[m,t]
        assert pd.notna(v)
        z*=1+v
        pr=pr*(1+v)-cash(t,m,m+'-31')
        if pd.notna(g.loc[t,m].cours):
            assert np.isclose(pr,g.loc[t,m].cours)
    return z*(opn/adj(t,day)+cash(t,day[:7],day))/pr-1

def lire(x,quotes):
    t=x.titre
    d=quotes[(quotes.symbole==t)&(quotes.date>ix[x.achat])].sort_values('date')
    assert d.date.is_unique
    for v in d.itertuples():
        if v.date>ix[x.fin]:
            raise ValueError((t,x.achat,'aucun signal quotidien avant la sortie mensuelle'))
        if v.cloture >= cible(t,v.date)-1e-6:
            break
    else:
        raise ValueError(t)
    def sell(jour):
        line=d[(d.date>jour)&(d.volume>0)&(d.ouverture>0)].iloc[0]
        return line.date,montant(x,line.date,line.ouverture),line.ouverture
    m,rm,_=sell(ix[x.fin])
    j,rj,price=sell(v.date)
    return [t,x.achat,x.fin,x.rendement_brut_titre,m,rm,v.date,j,rj,price<cible(t,v.date)]

def bilan(df):
    df.columns='titre achat fin original vente_m mensuel signal vente_j quotidien sous_cible'.split()
    print(df.to_string(index=False))
    for z in [df,df[df.fin>end],df[(df.titre+df.achat).isin(neg.t+neg.m)]]:
        print(len(z),'positions, ventes avancées',sum(z.vente_j<z.vente_m),
              'meilleures',sum(z.quotidien>z.mensuel+1e-8),
              'pires',sum(z.quotidien<z.mensuel-1e-8),'sous cible',z.sous_cible.sum())
        print(z[['original','mensuel','quotidien']].median())
        print((z[['original','mensuel','quotidien']]>0).sum())

if __name__=='__main__':
    q=pd.read_parquet(p+'hf_prix/data/boc_actions.parquet',
                      columns=['date','symbole','ouverture','cloture','volume'])
    q.date=pd.to_datetime(q.date).dt.strftime('%Y-%m-%d')
    bilan(pd.DataFrame([lire(x,q) for x in a.itertuples()]))
