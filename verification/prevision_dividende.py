"""Prévision du dividende suivant : modèle BPA x d x (1+g) contre dernier dividende connu (section 6, annexe D)."""
from pathlib import Path
import pandas as pd

def previsions(racine):
    racine = Path(racine)
    G = pd.read_csv(racine / 'reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv').dropna(subset=['potentiel'])
    G['m'] = pd.PeriodIndex(G.mois, freq='M')
    fam = pd.read_csv(racine / 'calculs_papier/familles_v8.csv', index_col=0).iloc[:, 0]
    dv = pd.read_csv(racine / 'reproduction/hf_div_corr/dividendes.csv', parse_dates=['publication', 'ex'])
    dv['annonce'] = dv.publication.fillna(dv.ex); dv = dv[dv['div'] > 0].sort_values(['ticker', 'exercice'])
    rows = []
    for t, d in dv.groupby('ticker'):
        if t not in set(G.ticker): continue
        d = d.groupby('exercice').agg(div=('div', 'sum'), div_aj=('div_aj', 'sum'), annonce=('annonce', 'min'), connu=('annonce', 'max')); g = G[G.ticker == t].sort_values('m')   # acomptes additionnés ; le total n'est connu qu'à la dernière annonce (20/12/2026, audit ChatGPT)
        for e in d.index:
            if e + 1 not in d.index or pd.isna(d.at[e, 'connu']) or pd.isna(d.at[e + 1, 'annonce']): continue
            a0, a1 = pd.Period(d.at[e, 'connu'], 'M'), pd.Period(d.at[e + 1, 'annonce'], 'M')
            x = g[(g.m >= a0) & (g.m < a1)]
            if x.empty: continue
            x = x.iloc[0]
            reel = d.at[e, 'div'] * d.at[e + 1, 'div_aj'] / d.at[e, 'div_aj']      # dividende e+1 sur la base d'actions du dividende e
            prev = x.eps * x.payout * (1 + x.rf); naif = d.at[e, 'div']
            rows.append(dict(ticker=t, exercice=e, banque=fam.get(t) == 'banques et finance', err_modele=abs(prev - reel) / reel, err_naif=abs(naif - reel) / reel))
    return pd.DataFrame(rows)


if __name__ == '__main__':
    racine = Path(__file__).resolve().parents[1]
    P = previsions(racine)
    for b, x in P.groupby('banque'):
        an = x.groupby('exercice')[['err_modele', 'err_naif']].median()
        print('banques' if b else 'autres', len(x), 'paires | modèle', f"{100*x.err_modele.median():.2f}", '| dernier dividende', f"{100*x.err_naif.median():.2f}",
              '| années où le dernier dividende fait mieux', int((an.err_naif < an.err_modele).sum()), '/', len(an), list(an.index))
    P.to_csv(racine / 'verification/prevision_dividende.csv', index=False)
