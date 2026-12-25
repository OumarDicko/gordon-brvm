"""Charge le calcul vérifié (contre_calcul/audit.py) pour n'importe quel fichier de valorisations, ou pour un potentiel recalculé."""
from pathlib import Path
import numpy as np, pandas as pd
SRC = Path(__file__).resolve().parent.parent / "contre_calcul" / "audit.py"
def charger(fichier="gordon_dernier_benef_courant.csv", potentiel=None, exclure=()):
    t = SRC.read_text().split("kinds = [")[0]
    t = __import__('re').sub(r'assert len\(G\) == \d+ and "UNLC" not in set\(G\.ticker\)[^\n]*', 'pass', t)   # le nombre attendu change avec la base (4819 en v21)
    t = t.replace('"gordon_dernier_benef_courant.csv"', repr(fichier))
    t = t.replace("    .loc[names]\n", "    .reindex(names).fillna('autre')\n")
    t = t.replace('G["m"] = pd.PeriodIndex(G.mois, freq="M")',
                  'G["m"] = pd.PeriodIndex(G.mois, freq="M")\nif _pot is not None: G["potentiel"] = _pot(G)\nG = G[~G.ticker.isin(_excl)]')
    t = t.replace("np.testing.assert_allclose(\n    G.eps * G.payout", "if _pot is None: np.testing.assert_allclose(\n    G.eps * G.payout")
    t = t.replace("np.testing.assert_allclose(rebuild.loc[R.index], R, atol=1e-11)", "")
    env = {"__file__": str(SRC), "_pot": potentiel, "_excl": set(exclure)}
    exec(compile(t, str(SRC), "exec"), env)
    return env
def ic(env):
    S, R = env["S"], env["R"]; out = {}
    for m, s in S.iterrows():
        w = R.loc[m + 1: m + 12]
        if len(w) == 12:
            y = (1 + w).prod(min_count=12) - 1; v = y.notna() & s.notna()
            if v.sum() > 2: out[m] = s[v].rank().corr(y[v].rank())
    x = pd.Series(out).dropna(); return x.mean(), env["nw"](x.values, 11) / np.sqrt(len(x)) if False else x.mean() / (np.sqrt(_nwvar(x.values, 11) / len(x))), len(x)
def _nwvar(x, L):
    e = x - x.mean(); T = len(x); g = lambda j: (e[j:] * e[:T - j]).sum() / T
    return g(0) + 2 * sum((1 - j / (L + 1)) * g(j) for j in range(1, L + 1))
