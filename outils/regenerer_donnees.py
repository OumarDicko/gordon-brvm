"""Reconstruit les feuilles de donnees/donnees_papier.xlsx à partir de la base propre des états financiers (b427) :
dates des documents, regroupements-totaux, éléments non courants, capitaux propres et chiffres d'affaires reconstitués,
comptes_par_document. Lancé le 23/12/2026 sur la base b427. Les outils appelés ont besoin de la base propre (BRVM_PROPRE)
et des outils de la base (BRVM_APPL : arbre.py, verifier_code.py). Les scripts du papier, eux, ne lisent que le dépôt.
Usage : BRVM_PROPRE=... BRVM_APPL=... python3 outils/regenerer_donnees.py ; puis python3 outils/dettes_et_credits.py"""
import pandas as pd, sys, os, subprocess
from pathlib import Path as _P; R=str(_P(__file__).resolve().parent.parent); sys.path.insert(0,R); os.chdir(R)
PROPRE=os.environ.get('BRVM_PROPRE','/tmp/propre'); APPL=os.environ.get('BRVM_APPL','/tmp/appl')
from brvm_ddm.donnees import lire, ecrire
P=pd.read_parquet(PROPRE+'/etats_financiers_brvm.parquet'); B=pd.read_parquet(APPL+'/b427.parquet')
al={}
for doc,a in B[['document','autre_nom_fichier']].dropna().drop_duplicates().itertuples(index=False):
    for x in str(a).split(';'):
        if x.strip(): al[x.strip()]=doc
mc=P.drop_duplicates(['document','ticker','perimetre','norme']).set_index(['document','ticker','perimetre','norme']).modele_codes
subprocess.run(['python3','outils/completer_non_courants.py'],check=True)   # décisions des éléments non courants pour les documents IFRS récents (24/12/2026)
print('1/6 dates des documents (noms de b427)',flush=True)
d=lire('dates_documents',dates=['date_publication'])
m=~d.document.isin(P.document)&d.document.isin(al)
d.loc[m,'methode_date']=d.loc[m,'methode_date'].astype(str)+' ; nom du fichier changé en b391 (même empreinte SHA-256), ancien nom : '+d.loc[m,'document']
d.loc[m,'document']=d.loc[m,'document'].map(al)
d['_ok']=d.date_publication>pd.to_datetime(d.exercice.astype(int).astype(str)+'-12-31')
d=d.sort_values(['document','_ok','date_publication'],ascending=[True,False,True]).drop_duplicates('document').drop(columns='_ok').sort_values(['ticker','exercice','document'])
ecrire('dates_documents',d); print('   ',m.sum(),'noms changés ;',len(set(P.document)&set(d.document)),'documents de la base datés sur',P.document.nunique(),flush=True)
print('2/6 regroupements-totaux',flush=True)
subprocess.run(['python3','outils/regroupements_totaux.py'],check=True,capture_output=True)
ecrire('regroupements_totaux',pd.read_csv('donnees/regroupements_totaux.csv'))
print('3/6 non courants',flush=True)
c=lire('non_courants_ifrs_candidats'); c['document']=c.document.map(lambda x: al.get(x,x)); ecrire('non_courants_ifrs_candidats',c); c.to_csv('donnees/non_courants_ifrs_candidats.csv',index=False)
subprocess.run(['python3','outils/non_courants.py'],check=True,capture_output=True)
ecrire('non_courants',pd.read_csv('donnees/non_courants.csv'))
print('4/6 capitaux propres et chiffres d\'affaires reconstitués',flush=True)
for etat,f,s,col,excl in [('bilan','cp_reconstitues','capitaux_propres_reconstitues','cp',[]),('resultat','ca_pnb_reconstitues','chiffre_affaires_reconstitue','ca',['PNB96'])]:
    subprocess.run(['python3','outils/reconstituer_totaux.py'],check=True,capture_output=True,env=dict(os.environ,ETAT=etat))
    n=pd.read_csv(f'/tmp/gem/{f}.csv'); n=n[~n.code.isin(excl)].copy()
    n['modele_codes']=[mc.get(k,v) for k,v in zip(zip(n.document,n.ticker,n.perimetre,n.norme),n.norme)]
    n=n.assign(_t=pd.to_numeric(n.tableau,errors='coerce').fillna(0)).sort_values('_t',kind='stable').drop_duplicates(['document','ticker','perimetre','norme']).drop(columns='_t').sort_index()   # état complet avant tableau résumé
    n=n.rename(columns={'cp':col})[['document','ticker','exercice','perimetre','modele_codes','tableau','code',col,'formule','membres']]
    ecrire(s,n); n.to_csv(f'donnees/{s}.csv',index=False); print('   ',s,len(n),flush=True)
subprocess.run(['python3','outils/cp_groupe_pcb96.py'],check=True,capture_output=True)   # part du groupe, consolidés PCB 1996
lire('capitaux_propres_reconstitues').to_csv('donnees/capitaux_propres_reconstitues.csv',index=False)
print('5/6 table du code (comptes_par_document)',flush=True)
subprocess.run(['python3','outils/table_code.py'],check=True)
ecrire('comptes_par_document',pd.read_csv('donnees/comptes_par_document.csv'))
for f in ['regroupements_totaux','non_courants','non_courants_ifrs_candidats','capitaux_propres_reconstitues','chiffre_affaires_reconstitue','comptes_par_document']:
    if os.path.exists(f'donnees/{f}.csv'): os.remove(f'donnees/{f}.csv')
print('6/6 fini',flush=True)
