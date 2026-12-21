"""Rendement du dividende réel (dividendes détachés sur 12 mois / cours), même échantillon que le modèle principal."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from outils_calcul import charger, ic
import numpy as np, pandas as pd
base = charger(); P, D = base["P"], base["D"]
dy = (D.rolling(12, min_periods=1).sum() / P)          # dividendes ajustés détachés sur 12 mois / cours ajusté, fin de mois
def pot(G):
    s = dy.stack(); s.index.names = ["m", "ticker"]
    return pd.Series([s.get((m, t), np.nan) for m, t in zip(G.m, G.ticker)], index=G.index)
e = charger(potentiel=pot)
print("valeurs :", int(e["G"].potentiel.notna().sum()), "| nulles :", int((e["G"].potentiel == 0).sum()))
p, u = e["simulate"]("principal"), e["simulate"]("univers"); st = e["stats"]
x = e["returns"](p) - e["returns"](u); m, t, n = ic(e)
print(f"dividende réel / cours : principal {100*st(p)[0]:.2f} | univers {100*st(u)[0]:.2f} | écart {100*(st(p)[0]-st(u)[0]):+.2f} t {e['nw'](x,3):.2f} | corrélation {m:.2f} t {t:.2f} ({n} mois)")
