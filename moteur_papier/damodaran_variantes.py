import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
import pandas as pd, numpy as np, json
exec(open(RACINE+'/reproduction/moteur/moteur.py').read())
CA={}; PNB={}   # remplis par moteur_papier/lancer_base.py depuis la base propre (donnees/donnees_papier.xlsx) ; l'ancienne base brvm-donnees n'est plus lue (20/12/2026)
def produit(t,y):   # chiffre d'affaires, ou produit net bancaire pour une banque
    v=PNB.get((t,y)) if ARCH.get(t)=='BANQUE' else CA.get((t,y))
    return v if v is not None and v>0 else None
GR=pd.read_csv(RACINE+'/reproduction/pond_pays/croissance_pib_fcfa.csv',index_col=0)
POIDS=pd.read_csv(RACINE+'/reproduction/pond_pays/crp_holdings_pib_mensuel.csv').set_index(['ticker','mois']).poids
def croissance_economie(t,m):
    an=m.year-1 if m.month>=7 else m.year-2; k=m.strftime('%Y-%m')
    w=json.loads(POIDS[(t,k)]) if (t,k) in POIDS.index else {PAYS[t]:1.0}
    tot=0; sw=0
    for p,x in w.items():
        s=GR[p].loc[:an].dropna().tail(5) if p in GR else pd.Series(dtype=float)
        if len(s): tot+=x*s.mean(); sw+=x
    return tot/sw if sw else None
OPT=dict(fen=5,beta_garde=False,crp_hors_beta=False,gordon=False,g_src='ca',n_haut=5,stable_fond=True,transition_prog=True)
def valoriser_damodaran(t,m):
    m=pd.Timestamp(m); k=m.strftime('%Y-%m'); out=dict(ticker=t,mois=k)
    ex,_=dernier_exercice(t,m)
    if not ex: return out
    ex=int(ex); px,_=cours(t,m)
    banque=ARCH.get(t)=='BANQUE'
    # sans_cp_nb (13/12) : les capitaux propres ne servent qu'aux banques (ROE) ; ne plus les exiger pour les non-banques
    if not px or (t,ex) not in RN or ((t,ex) not in CP and (banque or not OPT.get('sans_cp_nb'))) or (t,k) not in BETA.index: return out
    sh=actions(t,m)
    # 1. bénéfice normalisé (médianes sur 5 exercices au plus, 2 au moins)
    pays=[payout_an(t,y,m) for y in range(ex-OPT['fen']+1,ex+1)]; pays=[min(1,max(0,p)) for p in pays if p is not None]
    if not pays and OPT.get('payout_un') and OPT.get('sans_dividende'): pays=[1.0]   # 13/12 : test, sociétés sans dividende connu acceptées (100 % distribuable)
    if not pays: return out
    if OPT.get('benef')=='dernier':   # 13/12 : dernier bénéfice publié (ou sans HAO, selon RN), au lieu du bénéfice normalisé sur 5 ans
        eps=RN[(t,ex)]*1e6/sh
    elif banque:
        roes=[RN[(t,y)]/CP[(t,y-1)] for y in range(ex-OPT['fen']+1,ex+1) if (t,y) in RN and (t,y-1) in CP and CP[(t,y-1)]>0]
        if len(roes)<2: return out
        eps=float(np.median(roes))*CP[(t,ex)]*1e6/sh
    elif True:
        mg=[RN[(t,y)]/produit(t,y) for y in range(ex-OPT['fen']+1,ex+1) if (t,y) in RN and produit(t,y)]
        if len(mg)<2 or not produit(t,ex): return out
        eps=produit(t,ex)*float(np.median(mg))*1e6/sh
    if eps<=0: return out
    pay=float(np.median(pays))
    if OPT.get('div_recent') and (not banque or OPT.get('div_recent_banques')):   # modèle retenu : dernier dividende connu pour les non-banques
        dd=DV[(DV.ticker==t)&(DV.connu<=m)&(DV.exercice==ex)]
        if not len(dd):   # dividende de l'exercice ex pas encore annoncé : on garde celui de ex-1 au plus 9 mois après la publication des comptes de ex
            dp_,_=date_pub(t,ex)
            if m>pd.Timestamp(dp_)+pd.DateOffset(months=9): return out
            dd=DV[(DV.ticker==t)&(DV.connu<=m)&(DV.exercice==ex-1)]
            if not len(dd): return out
        dps_l=sum(r.div*actions(t,r.ex) for r in dd.itertuples())/sh
        if dps_l<=0: return out
        pay=dps_l/eps
    if OPT.get('payout_un'): pay=1.0   # 13/12 : test, tout le bénéfice courant compté comme distribuable (pas de part distribuée)
    # 2. règle de choix du modèle (model.xls) : croissance attendue de la société vs croissance de l'économie
    gp=[produit(t,y)/produit(t,y-1)-1 for y in range(ex-OPT['fen']+1,ex+1) if produit(t,y) and produit(t,y-1)]
    # sans_croissance (13/12) : avec Gordon, la croissance du CA / PNB ne sert qu'au choix du modèle, toujours stable ; ne plus l'exiger
    if len(gp)<2 and not (OPT['gordon'] and OPT.get('sans_croissance')): return out
    g_soc=float(np.median(gp)) if gp else None; g_eco=croissance_economie(t,m)
    g_haut=g_soc
    if OPT['g_src']=='hist':   # ddm2st/ddm3st : croissance historique du BPA (EPS il y a 5 ans)
        yy=[y for y in range(ex-5,ex-1) if (t,y) in RN and RN[(t,y)]>0]
        g_haut=None if (not yy or RN.get((t,ex),0)<=0) else (RN[(t,ex)]/RN[(t,min(yy))])**(1/(ex-min(yy)))-1
    elif OPT['g_src']=='fond': # ddm2st/ddm3st : croissance fondamentale = ROE x (1 - payout)
        g_haut=None if ((t,ex-1) not in CP or CP[(t,ex-1)]<=0) else RN[(t,ex)]/CP[(t,ex-1)]*(1-float(np.median(pays)))
    if g_eco is None: return out
    if OPT['gordon'] or g_soc<g_eco+0.0101: modele='stable'
    elif g_soc<g_eco+0.06: modele='deux phases'
    else: modele='trois phases'
    if modele!='stable' and g_haut is None: return out
    # 3. coût des fonds propres : Ke = rf + bêta x (prime mature + prime pays)
    mc=MAC.loc[k]; b=BETA.loc[(t,k),'beta_final']
    crp=CPIB[(t,k)] if (t,k) in CPIB.index else mc['crp_'+PAYS[t]]
    rf=mc.rf_bce; rp=mc.erp_mature+crp; gs=rf
    KE=(lambda bb: rf+bb*mc.erp_mature+crp) if OPT['crp_hors_beta'] else (lambda bb: rf+bb*rp)
    ke=KE(b); BS=b if OPT['beta_garde'] else 1.0
    if modele=='stable':          # ddmst.xls : F44 = D39*(1+D42)/(D41-D42)
        if ke<=gs: return out
        val=eps*pay*(1+gs)/(ke-gs)
    elif modele=='deux phases':   # ddm2st.xls : F102 + F103, n = 5, bêta stable = 1, ROE stable = Ke stable
        n=OPT['n_haut']; g=g_haut; ke_s=KE(BS); pay_s=1-gs/ke_s if OPT['stable_fond'] else pay
        if abs(ke-g)<1e-9: g+=1e-6
        pv=eps*pay*(1+g)*(1-(1+g)**n/(1+ke)**n)/(ke-g)
        tv=eps*(1+g)**n*(1+gs)*pay_s/(ke_s-gs)/(1+ke)**n
        val=pv+tv
    else:                         # ddm3st.xls : F118 + F119 + F120, n = 5 ans de forte croissance, T = 5 ans de transition
        n=OPT['n_haut']; T=5; g=g_haut; b_s=BS; ke_s=KE(b_s); pay_s=1-gs/ke_s if OPT['stable_fond'] else pay
        pv=0; e=eps
        for j in range(1,n+1): e*=1+g; pv+=e*pay/(1+ke)**j
        disc=(1+ke)**n; gk=g; pk=pay; bk=b
        for k in range(1,T+1):
            gk=gk-(g-gs)/T
            if OPT['transition_prog']: pk=pk+(pay_s-pay)/T; bk=bk-(b-b_s)/T
            kek=KE(bk)
            e*=1+gk; disc*=1+kek; pv+=e*pk/disc
        tv=e*(1+gs)*pay_s/(ke_s-gs)/disc
        val=pv+tv
    out.update(exercice=ex,cours=px,modele=modele,eps=eps,dps=eps*pay,payout=pay,beta=b,rf=rf,rp=rp,ke=ke,g_soc=g_soc,g_haut=g_haut,g_eco=g_eco,g_stable=gs,valeur=val,potentiel=val/px-1)
    return out
