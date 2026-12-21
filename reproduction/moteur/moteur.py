import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
import pandas as pd, numpy as np, re
exec(open(RACINE+'/reproduction/beta/commun.py').read())
B=RACINE+'/reproduction/'
# --- ETIT : nombre d'actions d'après l'historique du capital audité (rapport annuel 2018 Ecobank, « Share capital history »)
#     et non le nombre de la feuille DATA_BRVM ; date = fin du mois de l'opération
_ETI_CAP=[('2012-09-30',17212152208),('2014-07-31',18050475560),('2014-10-31',22563094450),('2014-12-31',22563519450),
          ('2015-06-30',22566819450),('2015-07-31',24100028534),('2016-10-31',24730354443)]
_actions_commun=actions
def actions(t,d):
    if t!='ETIT': return _actions_commun(t,d)
    d=pd.Timestamp(d); n=_ETI_CAP[0][1]
    for dt,v in _ETI_CAP:
        if d>=pd.Timestamp(dt): n=v
    return float(n)
# --- résultats nets et fonds propres (part du groupe quand elle existe)
RN={}; CP={}   # (20/12/2026) plus de lecture de l'ancienne base : moteur_papier/lancer_base.py remplit RN et CP depuis la base propre à chaque valorisation
pg=pd.read_excel(RACINE+'/donnees/donnees_papier.xlsx',sheet_name=['part_groupe_snts_orgt','part_groupe_eti'])
for _,x in pg['part_groupe_snts_orgt'].iterrows(): RN[(x.ticker,x.exercice)]=x.rn_part_groupe_MFCFA; CP[(x.ticker,x.exercice)]=x.cp_part_groupe_MFCFA
for _,x in pg['part_groupe_eti'].iterrows(): RN[(x.ticker,x.exercice)]=x.rn_part_groupe_MFCFA; CP[(x.ticker,x.exercice)]=x.cp_part_groupe_MFCFA
# part du groupe de SNTS, ORGT et ETIT : feuilles part_groupe_* de donnees/donnees_papier.xlsx (chaque chiffre avec sa source)
for _,x in pd.read_csv(B+'payout/rn_complements.csv').iterrows(): RN.setdefault((x.ticker,x.exercice),x.rn_MFCFA)
# --- dividendes nets connus à la date (date de publication de l'annonce)
DV=pd.read_csv(B+'hf_div_corr/dividendes.csv',parse_dates=['ex','publication'])
DV['connu']=DV.publication.fillna(DV.ex)
def payout_an(t,y,m):
    d=DV[(DV.ticker==t)&(DV.exercice==y)&(DV.connu<=m)]
    if not len(d) or (t,y) not in RN or RN[(t,y)]<=0: return None
    return sum(r.div*actions(t,r.ex) for r in d.itertuples())/1e6/RN[(t,y)]
ARCH={}
ARCH={t:'BANQUE' if _REF.est_banque(t) else 'AUTRE' for t in _REF.SOCIETES}   # brvm_ddm/references.py
MAC=pd.read_csv(B+'macro/macro_mensuel.csv'); MAC['mois']=MAC.mois.str[:7]; MAC=MAC.set_index('mois')
BETA=pd.read_csv(B+'beta/beta_final_mensuel.csv').set_index(['ticker','mois'])
# prime pays des groupes multi-pays : moyenne pondérée par le PIB (Banque mondiale, année n-1 dès juillet, sinon n-2)
CPIB=pd.read_csv(B+'pond_pays/crp_holdings_pib_mensuel.csv').set_index(['ticker','mois']).crp
def ke(t,m,borne=False):
    k=m.strftime('%Y-%m'); mc=MAC.loc[k]
    if (t,k) not in BETA.index: return None,{}
    b=BETA.loc[(t,k),'beta_final_borne' if borne else 'beta_final']
    crp=CPIB[(t,k)] if (t,k) in CPIB.index else mc['crp_'+PAYS[t]]
    kk=mc.rf_bce+b*mc.erp_mature+crp
    if borne: kk=max(kk,0.08)
    return kk,dict(rf=mc.rf_bce,beta=b,erp=mc.erp_mature,crp=crp)
def valoriser(t,m,borne=False):
    m=pd.Timestamp(m); ex,src=dernier_exercice(t,m); out=dict(ticker=t,mois=m.strftime('%Y-%m'),exercice=ex,source_date=src)
    k,kd=ke(t,m,borne); out.update(ke=k,**kd)
    px,_=cours(t,m); out['cours']=px
    if k is None or ex is None or px is None: return out
    sh=actions(t,m)
    roes=[RN[(t,y)]/CP[(t,y)] for y in range(ex-4,ex+1) if (t,y) in RN and (t,y) in CP and CP[(t,y)]>0]
    roe=float(np.median(roes)) if len(roes)>=2 else None
    pays=[payout_an(t,y,m) for y in range(ex-4,ex+1)]; pays=[p for p in pays if p is not None]
    banque=ARCH.get(t)=='BANQUE'
    pay=min(1,max(0,float(np.median(pays)))) if (len(pays)>=3 or (banque and len(pays)>=2)) else None
    out.update(roe_norm=roe,payout=pay,n_payout=len(pays))
    if roe is None or pay is None: return out
    cw=roe*(1-pay); gT=min(0.03,cw,k-0.02)
    if banque:
        if (t,ex) not in CP: return out
        bv=CP[(t,ex)]*1e6/sh; h,fa=10,5; tp=max(0,min(1,1-gT/k)); acc=bv; val=bv
        for j in range(1,h+1):
            r_=roe if j<=fa else roe+(k-roe)*(j-fa)/(h-fa); pj=pay+(tp-pay)*(min(j,fa)-1)/(fa-1)
            val+=(r_-k)*acc/(1+k)**j; acc*=1+r_*(1-pj)
        out.update(methode='RIM',bv=bv,valeur=max(0,val))
    else:
        if (t,ex) not in RN: return out
        eps=RN[(t,ex)]*1e6/sh
        gs=[RN[(t,y)]/RN[(t,y-1)]-1 for y in range(ex-4,ex+1) if (t,y) in RN and (t,y-1) in RN and RN[(t,y-1)]>0]
        da=max(-0.15,min(float(np.median(gs)),min(0.15,cw+0.02))) if len(gs)>=2 else None
        g0=min(da,cw) if da is not None else cw
        h=5; tpay=max(0,min(1,1-gT/k)); e_=eps; pv=0
        for j in range(1,h+1):
            gj=g0+(gT-g0)*(j-1)/(h-1); pj=pay+(tpay-pay)*(j-1)/(h-1); e_*=1+gj; pv+=e_*pj/(1+k)**j
        tv=e_*(1+gT)*tpay/((k-gT)*(1+k)**h)
        out.update(methode='DDM',bpa=eps,g_depart=g0,g_terminal=gT,valeur=pv+tv)
    out['potentiel']=out['valeur']/px-1
    return out
