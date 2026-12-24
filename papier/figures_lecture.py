"""Figures de lecture du papier, à lancer depuis papier/ après figures_v27.py."""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib.lines import Line2D
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.major.size':0,'ytick.major.size':0,'pdf.fonttype':42,'text.color':'.07'})
def fmt(n,k=2):return f'{n:.{k}f}'.replace('.',',').replace('-','−')
def sign(n,k=2):return ('+' if n>0 else '')+fmt(n,k)
def text(x,y,s,size=10,b=False,c='.07',h='left'):
 f.text(x/1200,1-y/600,s,fontsize=size,weight='bold' if b else 'normal',color=c,va='center',ha=h,linespacing=1.4)
def read(n):
    folder={'richesse':'contre_calcul','risque':'contre_calcul','correlations':'contre_calcul'}.get(n,'verification')
    return pd.read_csv('../'+folder+'/'+n+'.csv',index_col=0)
def start(key,sub):
    global f,path
    path=Path('figA' if key.startswith('a_') else 'fig')/(key+'.pdf')
    f=plt.figure(figsize=(1200/72,600/72))
    text(625,151,sub,12,True)
def save():
    f.savefig(path,format='pdf',bbox_inches='tight',pad_inches=.055,metadata={'CreationDate':None})
    plt.close(f)
def ax(x=670,y=196,w=480,h=215):
 a=f.add_axes([x/1200,(600-y-h)/600,w/1200,h/600]);a.set_axisbelow(True);return a
def grid(a):a.grid(axis='y',color='.87',lw=.6)
start('a_glissante','Corrélation des rangs à douze mois, moyenne sur 36 classements')
q=read('correlations').moyenne36.dropna();a=ax(676,204,475,190);grid(a);a.axhline(0,color='.1',lw=1);a.plot(range(len(q)),q,color='.1',lw=1.7)
a.set(ylim=(-.065,.36),xlim=(-2,len(q)+1),yticks=[-.05,0,.1,.2,.3],yticklabels=['−0,05','0','+0,10','+0,20','+0,30'])
idx=[0,24,48,72,95];a.set_xticks(idx,['déc. 2017','déc. 2019','déc. 2021','déc. 2023','nov. 2025'])
for k,s,dx,dy in [('2020-10','Oct. 2020',-92,-17),('2024-06','Juin 2024',-74,11),('2025-11','Nov. 2025',-88,-21)]:
 i=q.index.get_loc(k);a.plot(i,q[k],'ko',ms=4);a.annotate(s+'   '+sign(q[k]),(i,q[k]),xytext=(dx,dy),textcoords='offset points',size=9,weight='bold')
text(625,178,'+  Rangs concordants                     0  Aucun lien de rang                     −  Rangs inversés',9.5)
text(914,430,'Dernier mois du classement sur 36 mois',9.5,h='center');save()
start('a_titres','Parmi les dix choix de Gordon, combien finissent dans les dix premiers à douze mois ?')
u=pd.read_csv('../verification/titres_retrouves.csv').groupby('an')[['communs','hasard']].mean();a=ax(660,206,502,193);grid(a)
a.bar(range(11),u.communs,color='.11',width=.62,label='Gordon');a.plot(range(11),u.hasard,'s--',color='.5',mfc='white',mec='black',ms=5,label='Tirage au hasard')
a.set(ylim=(0,10),yticks=range(0,11,2),xticks=range(11),xticklabels=[str(i) for i in range(2015,2025)]+['2025*'],xlim=(-.6,10.6));a.tick_params(labelsize=9)
for i,r in enumerate(u.itertuples()):a.text(i,max(r.communs,r.hasard)+.43,fmt(r.communs),ha='center',weight='bold',size=9)
a.legend(frameon=False,ncol=2,loc='upper left',bbox_to_anchor=(0,1.24));text(910,433,'Année du classement initial  •  * Janvier à novembre 2025',9.5,h='center');save()
D=read('comparaisons_v27')
def comparison(data,labels,pc):
 for x,h in zip([625,870,962,1050,1140],['Critère' if pc else 'Gagnants / tirage','Gordon','Hasard','Écart','t']):
  text(x,209,h,10,True,h='left' if x==625 else 'center')
 for i,(_,r) in enumerate(data.iterrows()):
  y=251+i*65
  f.add_artist(Line2D([625/1200,1160/1200],[1-(y-32)/600]*2,color='.8',lw=.5,transform=f.transFigure))
  text(625,y,labels[i],10.2)
  for j,(x,v) in enumerate(zip([870,962,1050,1140],[r.gordon,r.hasard,r.ecart,r.t])):
   text(x,y,(sign(v) if j>=2 else fmt(v))+(' %' if pc and j<2 else ' pts' if pc and j==2 else ''),10.5,j==0,h='center')
 text(625,428,'t = statistique du test de l’écart moyen entre Gordon et le hasard.',9,c='.35')
start('gagnants','Combien des dix meilleurs rendements Gordon retrouve-t-il ?')
text(625,176,'Moyenne de 131 classements mensuels, selon l’endroit où l’on cherche les gagnants.',9.5)
for x,h in zip([625,748,895,975,1058,1140],['Gagnants pris dans','Hasard tiré dans','Gordon','Hasard','Écart','t']):
    text(x,209,h,10,True,h='left' if x<800 else 'center')
for i,((_,r),a,b) in enumerate(zip(D.iloc[3:].iterrows(),['Titres valorisés','Toute la cote','Toute la cote'],['Titres valorisés','Toute la cote','Titres valorisés'])):
    y=251+i*52
    f.add_artist(Line2D([625/1200,1160/1200],[1-(y-26)/600]*2,color='.8',lw=.5,transform=f.transFigure))
    text(625,y,a,10.2);text(748,y,b,10.2)
    for j,(x,v) in enumerate(zip([895,975,1058,1140],[r.gordon,r.hasard,r.ecart,r.t])):
        text(x,y,sign(v) if j>=2 else fmt(v),10.5,j==0,h='center')
text(625,392,'t = statistique du test de l’écart moyen entre Gordon et le hasard.',9,c='.35')
q=pd.read_csv('../verification/titres_retrouves_cote.csv')
counts=[q.communs.sum(),(10-q.communs-q.hors_ddm).sum(),q.hors_ddm.sum()]
assert counts==[366,556,388]
text(625,428,'Où étaient les 1 310 gagnants de toute la cote (10 par mois, 131 mois) ?',10,True)
for i,(n,label) in enumerate(zip(counts,['dans le top 10 de Gordon','valorisés, hors du top 10','non valorisés par Gordon'])):
    text(625+i*186,456,f'{n}',10.2,True);text(652+i*186,456,label,9.4)
save()
start('selection','Part moyenne des dix choix de Gordon par catégorie de rendement')
text(625,176,'Rendements à douze mois sur toute la cote. Les trois critères se recoupent.',9.5)
comparison(D.iloc[:3],['Dans le meilleur tiers','Au-dessus de la médiane','Dans le dernier tiers'],True);save()
start('f1','Valeur de 100 F CFA investis en janvier 2015, après commissions')
w=read('richesse')*100;a=ax(666,192,351,209);grid(a);a.set(ylim=(0,1000),xlim=(0,142),yticks=range(0,1001,100),xticks=[0,36,72,108,142],xticklabels=['2015','2018','2021','2024','2026'])
for k,c,ls,n,y in [('tiers1','.05','-','Premier tiers',775),('univers','.35','--','Univers',584),('tiers3','.33',':','Dernier tiers',260),('tiers2','.63','-','Deuxième tiers',410)]:
 a.plot(np.arange(len(w)),w[k],color=c,ls=ls,lw=1.65);v=w[k].iloc[-1]
 a.plot([142,149],[v,y],color=c,lw=.85,clip_on=False);a.text(151,y,n+'   '+fmt(v,0),size=9,weight='bold',va='center')
text(625,430,'Les trois tiers sont formés selon la sous-évaluation estimée par Gordon.',9.5);save()
start('f4','Trois portefeuilles après commissions, de février 2015 à novembre 2026')
r=read('risque');risk=pd.concat([r.loc[['principal','univers']],pd.read_csv('../verification/cote_liquide.csv')])
a=ax(657,219,506,182);a.axhline(0,color='.2',lw=.8);a.set(xticks=[],yticks=[],ylim=(-71,36),xlim=(-.56,2.56))
for i,(k,n) in enumerate(zip(['net','volatilite','perte_max'],['Rendement annuel','Volatilité annuelle','Baisse maximale'])):
 text(657+506*(i+.56)/3.12,421,n,9.8,True,h='center')
 for j,v in enumerate(risk[k]*100):
  x=i+(j-1)*.292;a.bar(x,v,width=.24,color=['.08','.44','.79'][j],label=['Gordon','Univers éligible','Cote liquide'][j] if not i else None)
  a.text(x,v+np.sign(v)*2.5,fmt(v)+' %',size=8.25,ha='center',va='bottom' if v>0 else 'top')
a.legend(loc='upper center',bbox_to_anchor=(.5,1.25),ncol=3,frameon=False);save()
start('f5','Rendement de Gordon moins celui de l’univers éligible')
z=pd.read_csv('../calculs_papier/annuel_v8.csv',index_col=0);text(625,180,'Avance (+) ou retard (−) en points  •  * 2015 et 2026 sont incomplètes',9.5)
a=ax(626,197,538,201);a.set(ylim=(-25,26),xlim=(-.55,11.55),yticks=[],xticks=range(12),xticklabels=[str(q)+('*' if q in [2015,2026] else '') for q in z.index])
a.axhline(0,color='.1',lw=.65);a.bar(range(12),z.ecart,width=.63,color=['.1' if b>0 else '.65' for b in z.ecart])
for i,b in enumerate(z.ecart):a.text(i,b+np.sign(b)*1.1,sign(b),ha='center',va='bottom' if b>0 else 'top',size=8.8,weight='bold' if i==z.ecart.argmax() else 'normal')
a.tick_params(labelsize=9);save()
start('composantes','Corrélation à douze mois et avance annuelle sur l’univers éligible')
data=read('ablation').sort_values('correlation',ascending=False)
names={'E':'Bénéfice / cours','ER':'Bénéfice / cours + risque','EdR':'Gordon complet','Ed':'Bénéfice / cours + distribution','R':'Risque seul','dR':'Distribution + risque','d':'Distribution seule'}
for x,s in [(625,'Classement'),(862,'Corrélation\ndes rangs'),(979,'Rendement\nannuel'),(1101,'Écart annuel\nen points')]:text(x,191,s,9.6,True,h='left' if x==625 else 'center')
for i,(k,row) in enumerate(data.iterrows()):
 y=232+30*i
 if k=='EdR':f.add_artist(plt.Rectangle((619/1200,(600-y-14)/600),547/1200,28/600,transform=f.transFigure,color='.91',zorder=-1))
 text(625,y,names[k],10,k=='EdR')
 for x,s in [(862,sign(row.correlation)),(979,fmt(row.rendement)+' %'),(1101,sign(row.ecart))]:text(x,y,s,10.6,k=='EdR',h='center')
save()
start('f10','Corrélation des rangs à douze mois, par famille de sociétés')
se=pd.read_csv('../calculs_papier/secteurs_ic_v8.csv')
for i,(name,(_,v)) in enumerate(zip(['Gordon','Bénéfice / cours','Sans facteur de risque'],se.groupby('signal',sort=False))):
 x=780+i*130;a=ax(x,208,119,200);a.set(xlim=(-.18,.235),ylim=(3.5,-.5),xticks=[],yticks=[]);a.axvline(0,color='.45',lw=.75)
 text(x+59,185,name,9,True,h='center')
 for j,b in enumerate(v.IC.values[[2,1,0,3]]):
  if i==0:text(625,233+50*j,['Industrie, distribution,\nservices','Banques et finance','Agro-industrie','Énergie, télécoms, eau'][j],9.4)
  a.plot([0,b],[j,j],lw=2,color='.55');a.plot(b,j,'ko',ms=5)
  a.text(.20 if b<0 else -.166,j,sign(b),size=9,ha='right' if b<0 else 'left',va='center',bbox=dict(facecolor='white',edgecolor='none',pad=.2))
 text(x+119*.18/.415,420,'0',9,h='center')
save()

data=pd.read_csv('../verification/seuils/synthese.csv',sep=';',decimal=',',dtype={'regle':str})
d=data[(data.frais==.0126)&(((data.tranches==1)&(data['style']=='strict'))|((data['style']=='égal')&(data.regle=='Rang')))]
start('seuils','Le classement et les trois seuils d’achat, après commissions')
for i,(period,label) in enumerate([('Total','Rendement annuel 2015–2026'),('2016–2019','Rendement cumulé 2016–2019')]):
    vals=d[d.periode==period]
    assert list(vals.regle)==['Rang','Rang','0','0.1','0.2']
    text(836+i*220,185,label,10,True,h='center')
    a=ax(730+i*220,200,218,180)
    a.set(xlim=(-47,56),ylim=(4.5,-.5),xticks=[],yticks=[])
    a.axvline(0,color='.45',lw=.65)
    for j,v in enumerate(100*(vals.cumule if i else vals.annualise)):
        if not i:text(625,218+36*j,['Principal','Rang mensuel','Seuil 0 %','Seuil 10 %','Seuil 20 %'][j],10)
        a.barh(j,v,color='.1' if j==4 else '.48',height=.47)
        a.text(v+np.sign(v)*1.4,j,sign(v)+' %',ha='left' if v>0 else 'right',va='center',size=9.4)
save()

start('premier','Rang à douze mois du premier choix de Gordon parmi les titres valorisés')
u=pd.read_csv('../verification/rang_reel.csv').query('rang_gordon==1')
v=pd.cut(u.rang_reel,[0,1,5,10,np.inf]).value_counts(sort=False)
assert sum(v)==131 and v.iloc[-1]==74
a=ax(630,177,520,55)
a.set(xlim=(0,131),ylim=(0,1),xticks=[],yticks=[])
left=0
for j,(n,label) in enumerate(zip(v,['1er','2e au 5e','6e au 10e','Après le 10e'])):
    x=left+n/2
    a.barh(.5,n,left=left,height=1,color=['.08','.3','.48','.85'][j],edgecolor='white')
    a.text(x,.5,str(n),color='white' if j<3 else 'black',ha='center',va='center',weight='bold',size=12)
    a.text(x,-.28,label,ha='center',va='center',size=9)
    left+=n
save()
