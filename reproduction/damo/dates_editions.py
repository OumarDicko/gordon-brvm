"""Date de mise à jour écrite dans chaque fichier de Damodaran (bêtas betaGlobal, primes ctryprem), lue dans le fichier
lui-même et non déduite de son nom (21/12/2026). Le chiffre du nom d'un fichier de janvier est l'année des données :
betaGlobal24.xls est mis à jour le 5 janvier 2025. Une édition ne sert qu'à partir de la fin du mois de sa mise à jour.
Sources : https://pages.stern.nyu.edu/~adamodar/New_Home_Page/dataarchived.html (archives/ et datasets/), téléchargées le 21/12/2026.
Écrit dates_editions.csv, lu par reproduction/beta/commun.py et reproduction/macro/construire_macro.py."""
import os, re, glob, datetime, warnings, pandas as pd
warnings.filterwarnings('ignore')
D = os.path.dirname(os.path.abspath(__file__))
MOIS = {m: i for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august',
                                     'september', 'october', 'november', 'december'], 1)}
def date_maj(f):
    x = pd.ExcelFile(f)
    feuille = ([n for n in x.sheet_names if ('Industry' in n if 'betaGlobal' in f else n == 'ERPs by country')] or x.sheet_names)[0]
    d = pd.read_excel(f, sheet_name=feuille, header=None, nrows=25); v = list(d.values.ravel())
    for i, x in enumerate(v):
        if not isinstance(x, str): continue
        s = x.lower()
        m = re.search(r'updat\w*[^a-z0-9]*(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2}),?\s*(\d{4})', s)
        if m: return datetime.date(int(m.group(3)), MOIS[m.group(1)], int(m.group(2)))
        if re.search(r'date updated|date of update', s):
            for y in v[i + 1:i + 4]:
                if isinstance(y, (datetime.datetime, pd.Timestamp)): return y.date()
    raise ValueError(f'date de mise à jour introuvable : {f}')
rows = []
for f in sorted(glob.glob(os.path.join(D, 'betaGlobal*.xls')) + glob.glob(os.path.join(D, 'ctryprem*.xls*'))):
    n = os.path.basename(f); dm = date_maj(f)
    rows.append(dict(fichier=n, type='beta' if n.startswith('betaGlobal') else 'primes', date_maj=dm,
                     sert_des_fin=pd.Period(dm, 'M').end_time.date()))
    print(n.ljust(24), 'mis à jour le', dm, '-> sert à partir de la fin', rows[-1]['sert_des_fin'], flush=True)
pd.DataFrame(rows).sort_values(['type', 'date_maj']).to_csv(os.path.join(D, 'dates_editions.csv'), index=False)
