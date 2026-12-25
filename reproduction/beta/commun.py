import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
import pandas as pd, re, json, numpy as np
from openpyxl import load_workbook
B=RACINE+'/reproduction/'
NOM={'SIVC':'AIR LIQUIDE','BNBC':'BERNABE','BICC':'BICI','BICB':'BIIC','BOAB':'BOA BENIN','BOABF':'BOA BURKINA','BOAC':'BOA CI','BOAM':'BOA MALI','BOAN':'BOA NIGER','BOAS':'BOA SENEGAL','SDSC':'BOLLORE','BBGC':'BRIDGE BANK','CFAC':'CFAO MOTORS','CIEC':'CIE','CBIBF':'CORIS BANK','SEMC':'CROWN SIEM','ECOC':'ECOBANK CI','ETIT':'ECOBANK TOGO','FTSC':'FILTISAC','LNBB':'LNB','SVOC':'MOVIS','NEIC':'NEI-CEDA','NTLC':'NESTLE','NSBC':'NSIA BANQUE','ONTBF':'ONATEL','ORGT':'ORAGROUP','ORAC':'ORANGE CI','PALC':'PALM CI','SAFC':'SAFCA','SPHC':'SAPH','ABJC':'SERVAIR','STAC':'SETAO','SGBC':'SGB','SIBC':'SIB','CABC':'SICABLE','SICC':'SICOR','STBC':'SITAB','SMBC':'SMB','SDCC':'SODE CI','SOGC':'SOGB','SLBC':'SOLIBRA','SNTS':'SONATEL','SCRC':'SUCRIVOIRE','TTLC':'TOTAL CI','TTLS':'TOTAL SN','PRSC':'TRACTAFRIC MOTORS','UNLC':'UNILEVER','UNXC':'UNIWAX','SHEC':'VIVO ENERGY'}
dp=pd.read_excel(B+'pubdates/Dates_publication_BRVM_v18.xlsx',sheet_name='Dates certaines')
dp=dp[dp.type=='Annuel'].dropna(subset=['societe']); dp['date_certaine']=pd.to_datetime(dp.date_certaine)
PUB={(r.societe,int(r.exercice)):r.date_certaine for r in dp.itertuples()}
# v19 : compléments sourcés (remplacent le tableau 2016-2021 d'origine inconnue) ; les dates v18 restent prioritaires
COMP=pd.read_csv(RACINE+'/reproduction/pubdates/dates_publication_complements_v19.csv',parse_dates=['date'])
for r in COMP.itertuples(): PUB.setdefault((r.societe,int(r.exercice)),r.date)
_lag={}
for (s_,ex),d in PUB.items():
    if d is not None and not pd.isna(d): _lag.setdefault(s_,[]).append((d-pd.Timestamp(ex,12,31)).days)
LAG={s_:float(np.median(v)) for s_,v in _lag.items()}; LAG_ALL=float(np.median([x for v in _lag.values() for x in v]))
def date_pub(t,ex):
    d=PUB.get((NOM.get(t),ex))
    if d is not None and not pd.isna(d): return d,'date relevée'
    l=LAG.get(NOM.get(t),LAG_ALL); return pd.Timestamp(ex,12,31)+pd.Timedelta(days=round(l)),'retard médian de la société' if NOM.get(t) in LAG else 'retard médian global'
def dernier_exercice(t,m):
    for ex in range(m.year,m.year-4,-1):
        d,src=date_pub(t,ex)
        if d<=m: return ex,src
    return None,None
# actions
f=pd.read_csv(B+'hf_div/frac/ajustements.csv')
def ratio(x):
    if x.type!='augmentation de capital en numéraire': return x.facteur
    a,b=map(int,re.findall(r'(\d+) nouvelles? pour (\d+)',x.parite)[0]); return (a+b)/b
f['r']=f.apply(ratio,axis=1); e=pd.read_csv(B+'evenements_capital/evenements_capital.csv'); e['r']=e.actions_apres/e.actions_avant
EV=pd.concat([f[['ticker','date_effet','r']],e[['ticker','date_effet','r']]]); EV['date_effet']=pd.to_datetime(EV.date_effet)
# nombre d'actions au 27/11/2026 (brvm.org) et pays du siège : brvm_ddm/references.py
import sys as _sys; _sys.path.insert(0,RACINE)
from brvm_ddm import references as _REF
SH26={t:_REF.actions_actuelles(t) for t in _REF.SOCIETES}; PAYS={t:_REF.pays(t).lower() for t in _REF.SOCIETES}
def actions(t,d):
    s=EV[(EV.ticker==t)&(EV.date_effet>d)]; return SH26[t]/s.r.prod()
# cours (base HF brvm-prix-historiques) : dernier cours de clôture <= date
PX=pd.read_parquet(B+'hf_prix/data/boc_actions.parquet',columns=['date','symbole','cloture'])
PX['date']=pd.to_datetime(PX.date); PX=PX.dropna(subset=['cloture']).sort_values('date')
def cours(t,d):
    s=PX[(PX.symbole==t)&(PX.date<=d)]; return (s.cloture.iloc[-1],s.date.iloc[-1]) if len(s) else (None,None)
# états financiers HF
# (20/12/2026) l'ancienne base d'états financiers (hf_ef) n'est plus lue : les comptes viennent de la base propre, donnees/donnees_papier.xlsx
# Damodaran
# secteur de Damodaran (brvm_ddm/references.py) ; bêta des banques pris tel quel, bêta des autres sociétés réendetté
MAP={t:(_REF.SOCIETES[t][3],'FINANCIAL_LEVERED_DIRECT' if _REF.est_banque(t) else 'RELEVER_UNLEVERED') for t in _REF.SOCIETES}
# édition des bêtas : date de mise à jour lue dans chaque fichier (reproduction/damo/dates_editions.py, 21/12/2026).
# Clé = fin du mois de la mise à jour ; avant, la clé était l'année du nom, ce qui donnait chaque édition un an trop tôt.
_DE=pd.read_csv(f'{RACINE}/reproduction/damo/dates_editions.csv'); _DE=_DE[_DE.type=='beta']
ED={pd.Timestamp(r.sert_des_fin):f'{RACINE}/reproduction/damo/{r.fichier}' for r in _DE.itertuples()}
ALIAS13={'Engineering/Construction':'Engineering'}
BT={}
for y,fn in ED.items():
    x=pd.ExcelFile(fn); s=[n for n in x.sheet_names if 'Industry' in n] or x.sheet_names
    d=pd.read_excel(fn,sheet_name=s[0],header=None); h=None
    for i,r in d.iterrows():
        if str(r[0]).startswith('Industry'): h=i; break
    cols=[str(c).strip() for c in d.iloc[h]]; d=d.iloc[h+1:]
    ib=[i for i,c in enumerate(cols) if c.lower()=='beta'][0]; iu=[i for i,c in enumerate(cols) if 'corrected for cash' in c.lower()][0]
    BT[y]={str(r.iloc[0]).strip():(float(r.iloc[ib]),float(r.iloc[iu])) for _,r in d.iterrows() if pd.notna(r.iloc[0]) and isinstance(r.iloc[ib],(int,float)) and isinstance(r.iloc[iu],(int,float))}
def edition_beta(m):
    ys=[y for y in ED if y<=m]
    if not ys: raise ValueError(f'aucune édition des bêtas publiée avant {m:%Y-%m-%d}')
    return max(ys)
def beta_sect(ind,m):
    y=edition_beta(m); n=ALIAS13.get(ind,ind) if ED[y].endswith('betaGlobal13.xls') else ind
    if n in BT[y]: return BT[y][n],y
    # secteur absent de l'édition : la plus récente édition antérieure qui le contient (jamais une édition postérieure, 21/12/2026)
    av=[k for k in BT if k<y and ind in BT[k]]
    return (BT[max(av)][ind],max(av)) if av else (None,None)
