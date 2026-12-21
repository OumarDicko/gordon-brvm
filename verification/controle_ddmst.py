"""Contrôle du calcul de la valeur contre le fichier ddmst.xls de Damodaran (modèle de Gordon, téléchargé le 20/12/2026 sur
pages.stern.nyu.edu/~adamodar, copie dans reproduction/damo/ddmst.xls). Pour 15 valorisations du modèle principal (la première
valorisation de 15 sociétés tirées au hasard, graine 2026), on saisit dans le fichier le bénéfice par action, la part distribuée,
le bêta, le taux sans risque, la prime de risque (ERP + CRP) et la croissance (= taux sans risque), LibreOffice recalcule le fichier,
et on compare sa valeur à la nôtre. Demande LibreOffice (soffice) et openpyxl."""
import os, shutil, subprocess, tempfile, pandas as pd, numpy as np, openpyxl
R = os.environ.get('BRVM_DDM') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
G = pd.read_csv(os.path.join(R, 'reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv')).dropna(subset=['potentiel'])
soc = pd.Series(sorted(G.ticker.unique())).sample(15, random_state=2026).sort_values()
E = G[G.ticker.isin(soc)].sort_values('mois').groupby('ticker').head(1).sort_values('ticker')
tmp = tempfile.mkdtemp(); src = os.path.join(R, 'reproduction/damo/ddmst.xls')
subprocess.run(['soffice', '--headless', '--convert-to', 'xlsx', '--outdir', tmp, src], check=True, capture_output=True)
base = os.path.join(tmp, 'ddmst.xlsx'); rows = []
for i, r in enumerate(E.itertuples(), 1):
    wb = openpyxl.load_workbook(base); ws = wb.active
    prime = (r.ke - r.rf) / r.beta
    ws['D18'] = float(r.eps); ws['D19'] = float(r.payout); ws['F21'] = 'No'; ws['D24'] = float(r.beta)
    ws['D25'] = float(r.rf); ws['D26'] = float(prime); ws['D28'] = float(r.rf)
    d = os.path.join(tmp, f'e{i}'); os.makedirs(d); f = os.path.join(d, 'saisie.xlsx'); wb.save(f)
    subprocess.run(['soffice', '--headless', '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', os.path.join(d, 'calc'), f], check=True, capture_output=True)
    v = openpyxl.load_workbook(os.path.join(d, 'calc', 'saisie.xlsx'), data_only=True).active['F44'].value
    rows.append(dict(ticker=r.ticker, mois=r.mois, eps=r.eps, payout=r.payout, beta=r.beta, rf=r.rf, prime=prime, valeur_modele=r.valeur, valeur_ddmst=v, ecart=abs(v - r.valeur)))
    print(f'{i}/15 {r.ticker} {r.mois} : modèle {r.valeur:,.6f} | ddmst {v:,.6f}', flush=True)
T = pd.DataFrame(rows); T.to_csv(os.path.join(R, 'verification/controle_ddmst.csv'), index=False); shutil.rmtree(tmp)
print(f'écart maximal {T.ecart.max():.2e} FCFA | identiques au milliardième près : {(T.ecart < 1e-9).sum()} / {len(T)}')
