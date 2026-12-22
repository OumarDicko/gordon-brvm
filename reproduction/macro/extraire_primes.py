"""Lit dans un fichier ctryprem de Damodaran la prime du marché mature et, pour chaque pays, la note, l'écart de défaut
et la prime pays (feuille « ERPs by country » ; feuille PRS pour les pays sans note).
Lancé seul : contrôle que chaque prime « Damodaran - notation » ou « Damodaran - PRS » des tables crp_par_pays_edition.csv
et ../pond_pays/crp_extraction_brute.csv se retrouve dans son fichier (21/12/2026)."""
import os, unicodedata, warnings, pandas as pd
warnings.filterwarnings('ignore')
D = os.path.dirname(os.path.abspath(__file__)); DAMO = os.path.join(D, '..', 'damo')
NOM = {'bj': 'Benin', 'bf': 'Burkina Faso', 'ci': "Cote d'Ivoire", 'gw': 'Guinea-Bissau', 'ml': 'Mali', 'ne': 'Niger',
       'sn': 'Senegal', 'tg': 'Togo', 'gh': 'Ghana', 'ng': 'Nigeria', 'gn': 'Guinea', 'sl': 'Sierra Leone',
       'cm': 'Cameroon', 'cv': 'Cape Verde', 'cd': 'Congo (Democratic Republic of)', 'cg': 'Congo (Republic of)',
       'ga': 'Gabon', 'ke': 'Kenya', 'mz': 'Mozambique', 'rw': 'Rwanda', 'tz': 'Tanzania', 'ug': 'Uganda',
       'zm': 'Zambia', 'gm': 'Gambia', 'lr': 'Liberia', 'mw': 'Malawi', 'zw': 'Zimbabwe'}
def _n(s): return unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().strip().lower()
# 22/12/2026 (audit 4) : autres noms d'un même pays selon l'édition
AUTRES_NOMS = {'cd': ['Democratic Republic of Congo'], 'cg': ['Republic of the Congo']}
def extraire(f):
    """Renvoie (prime mature, {pays: (source, note ou score PRS, écart de défaut, prime pays)})."""
    x = pd.ExcelFile(f); E = pd.read_excel(f, sheet_name='ERPs by country', header=None)
    erp = None
    for r in E.values:
        t = [i for i, v in enumerate(r) if isinstance(v, str) and 'mature equity market' in v.lower()]
        if t: erp = next(float(v) for v in r[t[0] + 1:] if isinstance(v, (int, float)) and pd.notna(v)); break
    h = E.index[E[0].astype(str).str.strip() == 'Country'][0]; c = [str(v) for v in E.iloc[h]]
    i_note = [i for i, v in enumerate(c) if 'rating' in v.lower() and 'spread' not in v.lower()][0]
    i_ecart = [i for i, v in enumerate(c) if 'Rating-based Default Spread' in v][0]; i_crp = c.index('Country Risk Premium')
    out = {}
    for k, nom in NOM.items():
        r = E[E[0].map(_n).isin([_n(x) for x in [nom] + AUTRES_NOMS.get(k, [])])]
        if len(r): r = r.iloc[0]; out[(k, 'notation')] = (r[i_note], float(r[i_ecart]), float(r[i_crp]))
    p = [s for s in x.sheet_names if 'PRS' in s]
    if p:
        Q = pd.read_excel(f, sheet_name=p[0], header=None)
        h = Q.index[Q[0].astype(str).str.strip() == 'Country'][0]; c = [str(v).strip() for v in Q.iloc[h]]
        i_crp = c.index('CRP') if 'CRP' in c else None
        i_fin = next((i for i, v in enumerate(c) if v in ('Final ERP', 'Total Equity Risk Premium', 'ERP')), None)
        i_ec = next((i for i, v in enumerate(c) if 'Default Spread' in v), None)
        for k, nom in NOM.items():
            r = Q[Q[0].map(_n).isin([_n(x) for x in [nom] + AUTRES_NOMS.get(k, [])])]
            if not len(r): continue
            if i_crp is None and i_fin is None: break   # ancienne mise en page de la feuille PRS : non lue
            r = r.iloc[0]; crp = float(r[i_crp]) if i_crp is not None else float(r[i_fin]) - erp
            out[(k, 'PRS')] = (r[1], float(r[i_ec]) if i_ec is not None else None, crp)
    return erp, out
if __name__ == '__main__':
    for tab in ['crp_par_pays_edition.csv', '../pond_pays/crp_extraction_brute.csv']:
        T = pd.read_csv(os.path.join(D, tab)); n = bad = nl = 0
        for fic, g in T.groupby('fichier'):
            erp, o = extraire(os.path.join(DAMO, fic))
            for _, r in g[g.methode.str.startswith('Damodaran')].iterrows():
                v = o.get((r.pays, r.source))
                if v is None and r.source == 'absent': v = o.get((r.pays, 'PRS'))   # pays absent du tableau principal : prime de la feuille PRS (22/12/2026, audit 4)
                if v is None and r.source == 'PRS': nl += 1; continue
                n += 1
                if v is None or abs(v[2] - r.crp) > 1e-9: bad += 1; print('  ÉCART', tab, fic, r.pays, r.source, r.crp, v)
            print(f'{tab} {fic}: contrôlé', flush=True)
        print(f'{tab}: {n} primes contrôlées, {bad} écarts, {nl} primes PRS dans une mise en page non lue')
