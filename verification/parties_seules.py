"""Chaque partie de la formule seule : V/P = (BPA/P) x d x (1+rf)/(beta x prime)."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from outils_calcul import charger, ic
cas = {"part distribuée d seule": lambda G: G.payout,
       "risque seul (1+rf)/(ke-rf)": lambda G: (1 + G.rf) / (G.ke - G.rf),
       "bénéfice / cours seul": lambda G: G.eps / G.cours}
for nom, f in cas.items():
    e = charger(potentiel=f); p, u = e["simulate"]("principal"), e["simulate"]("univers"); st = e["stats"]
    x = e["returns"](p) - e["returns"](u); m, t, n = ic(e)
    print(f"{nom:28s} principal {100*st(p)[0]:.2f} | univers {100*st(u)[0]:.2f} | écart {100*(st(p)[0]-st(u)[0]):+.2f} t {e['nw'](x,3):.2f} | corrélation {m:.2f} t {t:.2f}")
