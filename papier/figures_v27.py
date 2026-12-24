"""Graphiques monochromes. Lancer dans papier après les calculs et les figures historiques."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mt

plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42,
                     'xtick.major.size':0,'ytick.major.size':0,'text.color':'.08'})
def csv(p,idx=None):
    return pd.read_csv('../'+p+'.csv',index_col=idx)
def fr(v,d=2):
    return f'{v:.{d}f}'.replace('.',',').replace('-','−')
def chart(title,h=3.25,left=.27):
    global fig
    fig=plt.figure(figsize=(7.5,h))
    fig.text(.01,1-.22/h,title,fontsize=12,weight='bold')
    return fig.add_axes([left,.34/h,.965-left,1-.87/h])
def save(p):
    fig.savefig(p+'.pdf',bbox_inches='tight',pad_inches=.075,metadata={'CreationDate':None})
    plt.close(fig)
def grid(ax):
    ax.grid(axis='x',color='.88',lw=.6)
    ax.set_axisbelow(True)

d=csv('verification/comparaisons_v27',0)
for path,title,labels,block,limits,unit in [
 ('fig/selection','Le top 10 figure moins souvent dans le dernier tiers',
 ['Meilleur tiers','Au-dessus de la médiane','Dernier tiers'],d.iloc[:3],(15,69),' %'),
 ('fig/gagnants','Combien de futurs gagnants parmi les dix premiers titres ?',
 ['Titres valorisés','Toute la cote','Toute la cote,\ntirage restreint'],d.iloc[3:],(1.85,4.24),'')]:
    ax=chart(title,3.3,.285)
    ax.set_position([.29,.115,.57,.64])
    ax.set(yticks=range(3),yticklabels=labels,ylim=(2.48,-.48),xlim=limits)
    for i,(_,r) in enumerate(block.iterrows()):
        ax.plot([r.gordon,r.hasard],[i,i],color='.68',lw=2)
        for key,m,k,dy in [('gordon','o','black',-.25),('hasard','s','.45',.27)]:
            ax.plot(r[key],i,m,color=k,ms=6)
            ax.text(r[key],i+dy,fr(r[key])+unit,ha='center',va='center',color=k,weight='bold')
        ax.text(1.18,i,fr(r.t),transform=ax.get_yaxis_transform(),ha='right',va='center')
    ax.text(1.18,-.7,'t',transform=ax.get_yaxis_transform(),ha='right',style='italic')
    fig.text(.295,.815,'●  Gordon',weight='bold')
    fig.text(.495,.815,'■  Hasard',color='.4',weight='bold')
    ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v,i:fr(v,0 if unit else 1)+unit))
    grid(ax)
    save(path)

a=csv('verification/ablation',0).sort_values('correlation',ascending=False)
names={'E':'Bénéfice seul','ER':'Bénéfice + risque','EdR':'Gordon complet','Ed':'Bénéfice + distribution',
       'R':'Risque seul','dR':'Distribution + risque','d':'Distribution seule'}
ax=chart('Les quatre premiers classements intègrent le bénéfice sur cours',3.9)
ax.remove()
risk=csv('contre_calcul/risque',0)
for i,(s,label,ref,lo,hi) in enumerate([('correlation','Corrélation',0,-.19,.235),('rendement','Rendement annuel net',100*risk.loc['univers','net'],7,30)]):
    ax=fig.add_axes([.32+i*.36,.12,.305,.68])
    ax.set(xlim=(lo,hi),ylim=(6.5,-.5),yticks=range(7),yticklabels=[] if i else [names[x] for x in a.index])
    ax.set_title(label,fontsize=10,weight='bold')
    ax.axhspan(1.5,2.5,color='.92')
    ax.axvline(ref,zorder=0,color='.55',ls='--',lw=.8)
    for j,v in enumerate(a[s]):
        k='black' if j<4 else '.42'
        ax.plot(v,j,'o' if j<4 else 's',color=k)
        ax.annotate(fr(v)+(' %' if i else ''),(v,j),xytext=(7,0),textcoords='offset points',
                    va='center',weight='bold' if j==2 else 'normal',color=k,bbox=dict(fc='.92' if j==2 else 'white',ec='none',pad=.3))
    ax.set_xticks([ref],['Univers  '+fr(ref)+' %' if i else '0'])
save('fig/composantes')

ax=chart('Les corrélations varient selon les familles et le modèle',3.05,.34)
f=csv('calculs_papier/secteurs_ic_v8')
data=np.array([u.IC.values[[2,1,0,3]] for _,u in f.groupby('signal',sort=False)]).T
ax.imshow(np.abs(data),cmap='Greys',vmin=0,vmax=.178,aspect='auto')
ax.set_yticks(range(4),['Industrie, distribution,\nservices','Banques et finance','Agro-industrie','Énergie, télécoms, eau'])
ax.set_xticks(range(3),['Gordon','Bénéfice / cours','Sans le risque'])
for i in range(4):
    for j in range(3):
        v=data[i,j]
        ax.text(j,i,fr(v),color='white' if abs(v)>=.105 else 'black',va='center',ha='center',weight='bold',size=12)
for y in [.5,1.5,2.5]:ax.axhline(y,color='white',lw=3)
for x in [.5,1.5]:ax.axvline(x,color='white',lw=3)
save('fig/f10')

c=csv('calculs_papier/contributions_v8',0).contribution
q=100*c/c.sum()
ax=chart('Les cinq premières contributions représentent '+fr(q.iloc[:5].sum())+' % du gain',3.9)
b=pd.concat([q.iloc[:5],q.iloc[-3:]])
ax.set_yticks(range(8),[{'BOAC':'BOA Côte d’Ivoire','STBC':'Sitab','SIBC':'SIB','ECOC':'Ecobank CI','CIEC':'CIE','PALC':'PALM CI','BOAM':'BOA Mali'}.get(k,k) for k in b.index])
ax.set(xlim=(-8,17),ylim=(7.6,-.6),xticks=[])
ax.axvline(0,color='black',lw=.75)
for i,v in enumerate(b):
    ax.barh(i,v,.60,color='.1' if v>0 else '.62')
    ax.text(v+np.sign(v)*.33,i,fr(v)+' %',ha='left' if v>0 else 'right',va='center')
fig.text(.01,.025,'Les 18 autres contributions positives représentent ensemble '+fr(q.iloc[5:-3].sum())+' % du gain.')
save('fig/f6')

ax=chart('L’avance diminue avec la taille des ordres',3.8,.34)
impact=csv('calculs_papier/impact_v8')
v=[100*(risk.loc['principal',col]-risk.loc['univers',col]) for col in ['brut','net']]
v+=list(impact.loc[impact.capital>=1e7,'ecart']*100)
ax.set(ylim=(8.4,-.6),xlim=(0,4.18),xticks=[])
ys=[0,1,2.5,3.5,4.5,6,7,8]
ax.set_yticks(ys,['Avant frais','Après commissions']+[str(n)+' M • '+s for s in ['capital initial','capital accumulé'] for n in [10,50,100]])
for i,(y,b) in enumerate(zip(ys,v)):
    ax.barh(y,b,.61,color=['.05','.42','.66'][0 if i<2 else 1 if i<5 else 2])
    ax.text(b+.06,y,'+'+fr(b),va='center')
fig.text(.01,.025,'Avance annuelle sur l’univers éligible, en points. M = millions de F CFA. Les six derniers cas incluent l’impact.',size=9)
save('fig/f3')

ax=chart('Gordon et la cote liquide ont des rendements proches',3.5,.275)
r=pd.concat([risk.loc[['principal','univers']],csv('verification/cote_liquide')])
ax.set(ylim=(2.5,-.5),xlim=(0,68),xticks=[])
ax.set_yticks(range(3),['Rendement annuel','Volatilité annuelle','Perte maximale¹'])
for j,(_,row) in enumerate(r.iterrows()):
    for i,v in enumerate(abs(row[['net','volatilite','perte_max']])*100):
        y=i+.26*(j-1)
        ax.barh(y,v,.215,color=['.06','.45','.76'][j],label=['Gordon','Univers éligible','Cote liquide'][j] if i==0 else None)
        ax.text(v+1,y,fr(v)+' %',va='center',size=9)
ax.legend(ncol=3,frameon=False,loc='upper right',bbox_to_anchor=(1.025,1.123),fontsize=9)
fig.text(.01,.015,'¹ Amplitude de la plus forte baisse entre un sommet et le creux suivant, après commissions.',size=9)
save('fig/f4')

ax=chart('Le cours se rapproche plus souvent de la valeur initiale dans le portefeuille',3.25,.1)
a=csv('verification/distance_valeur')
for k,(p,s) in enumerate([('principal','Gordon'),('univers','Univers éligible')]):
    q=a[a.portefeuille==p].sort_values('horizon').part.values*100
    ax.plot(range(3),q,['o-','s--'][k],color=['black','.4'][k],label=s)
    for i,v in enumerate(q):ax.text(i,v+[.55,-.95][k],fr(v)+' %',ha='center')
ax.set(xlim=(-.35,2.35),ylim=(47,57),xticks=range(3),xticklabels=['3 mois','6 mois','12 mois'])
ax.axhline(50,color='.62',lw=.75)
ax.yaxis.set_major_formatter(mt.PercentFormatter(100,0))
ax.legend(frameon=False,ncol=2,loc='upper left',fontsize=9)
save('fig/f8')

ax=chart('Les 44 retraits laissent une avance positive',3.5,.075)
x=csv('contre_calcul/retraits',0).ecart.sort_values()*100
advance=100*(risk.loc["principal","net"]-risk.loc["univers","net"])
ax.set(xlim=(-1,44),ylim=(0,5.35),xticks=[],ylabel='Points par an')
ax.axhline(advance,color='.5',ls='--',lw=1)
ax.text(0,advance+.2,'Avec toutes les sociétés   +'+fr(advance))
ax.scatter(range(44),x,c='black',s=18)
for code,label,dx,dy in [('FTSC','Filtisac',6,-12),('ETIT','Ecobank Transnational',-155,5),('STBC','Sitab',-25,-36)]:
    ax.annotate(label+'  +'+fr(x[code]),(x.index.get_loc(code),x[code]),xytext=(dx,dy),textcoords='offset points',arrowprops=dict(arrowstyle='-',color='.5'))
ax.grid(axis='y',color='.91')
ax.set_axisbelow(True)
ax.set_xlabel('Une société retirée par point, par ordre croissant d’avance')
save('figA/a_retraits')

d=csv('verification/plus_fortes_hausses').cas.value_counts()
cases=["toute l'année",'une partie','au-delà','non valorisée','top 15','non échangée']
held = d[cases[:2]].sum()
ax=chart(f'Le portefeuille a détenu {held} des {d.sum()} plus fortes hausses annuelles',3.3,.31)
ys=[0,1,2.75,3.75,4.75,5.75]
ax.set(xlim=(0,29),ylim=(6.25,-.5),xticks=[])
ax.set_yticks(ys,['Toute la période','Une partie seulement','Au-delà du rang 15','Sans valorisation','Dans les 15 premiers','Trop peu échangés'])
for i,key in enumerate(cases):
    ax.barh(ys[i],d[key],.6,color='.08' if i<2 else '.6')
    ax.text(d[key]+.5,ys[i],str(d[key]),va='center')
ax.text(0,2,f'Les {d.sum()-held} absences selon la situation au départ',weight='bold',size=9.5)
save('figA/a_hausses')

t=csv('contre_calcul/tirages',0).rendement*100
random = t.iloc[:1000]
ax=chart(f'Le principal bat {(random<t.principal).sum()} tirages sur 1 000, la variante stricte en bat {(random<t.strict).sum()}',3.45,.095)
ax.hist(t.iloc[:1000],bins=np.arange(0,32,.5),color='.79',edgecolor='white')
ax.set(ylabel='Tirages',xlabel='Rendement annuel avant frais',xlim=(3,30))
ax.xaxis.set_major_formatter(mt.PercentFormatter(100,0))
h=ax.get_ylim()[1]
ax.set_ylim(0,h*1.32)
for val,label,k,dx in [(t.iloc[:1000].median(),'Médiane',':',-1.9),(t.principal,'Principal','-',1),(t.strict,'Stricte','--',.6)]:
    ax.vlines(val,0,h,color='black',ls=k)
    ax.text(val+dx,h*1.04,label+'\n'+fr(val)+' %',ha='center',size=9)
save('fig/f2')

ax=chart('Décomposition du rendement annuel avant frais',3.55)
ax.remove()
a=csv('contre_calcul/decomposition',0)
for j,(p,title) in enumerate([('principal','Portefeuille principal'),('tiers3','Tiers le plus surévalué')]):
    ax=fig.add_axes([.01+.505*j,.19,.47,.62])
    ax.set(ylim=(-9,60),yticks=[],xticks=range(5),xticklabels=['Divid.','Valeur','Reste','N. D.','Total'])
    ax.tick_params(labelsize=9)
    ax.set_title(title,fontsize=10)
    u=0
    ax.axhline(0,color='.7',lw=.65)
    for i,z in enumerate(a.loc[p,['dividendes','variation_valeur','residu_ratio','prix_non_decompose','brut']]*100):
        if i==4:u=0
        ax.bar(i,z,.76,bottom=u,color='black' if i==4 else '.68' if z<0 else '.3',hatch='///' if z<0 else None)
        u+=z
        if i<4:ax.plot([i+.38,i+.62],[u,u],lw=.6,color='.3')
        ax.text(i,u+(1.6 if z>=0 else -5.2),('+' if z>0 and i<4 else '')+fr(z),ha='center',size=8.7)
fig.text(.01,.018,'Contributions en points. Reste = reste du cours. N. D. = part non décomposée. Total en %. ',size=9)
save('fig/f7')
