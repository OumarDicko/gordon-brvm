"""Section 6. Extrait adapté de recherches/diversification.py, branche recherches-seuils.
Poids agrégés après commission, avant rendement du mois suivant, univers compris.
Lancer depuis la racine avec python verification/poids_banques.py.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def calcul():
    f = pd.read_csv(ROOT / "calculs_papier/familles_v8.csv", index_col=0).iloc[:, 0]
    finance = f.eq("banques et finance").to_numpy()
    r = pd.read_csv(ROOT / "reproduction/moteur/rendements_mensuels.csv",
                    index_col=0).loc["2015-01":"2026-11", f.index]
    g = pd.read_csv(ROOT / "reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv")
    g = g.set_index(["mois", "ticker"])
    e = json.loads((ROOT / "verification/seuils/eligible.json").read_text())
    reference = pd.read_csv(ROOT / "contre_calcul/richesse.csv", index_col=0)
    resultats = {}
    for k in ["E", "Ed", "ER", "G", "univers"]:
        w = np.zeros((3, len(f)))
        capital = np.ones(3) / 3
        poids = []
        for i, m in enumerate(r.index[:-1]):
            b = g.loc[m].loc[e[m]]
            x = b.eps / b.cours
            if k in ("Ed", "G"):
                x = x * b.payout
            if k in ("ER", "G"):
                x = x / (b.beta * b.rp)
            a = f.index.get_indexer(x.sort_values(ascending=False).index)
            assert min(a) >= 0
            for j in range(3):
                if i and int(m[-2:]) % 3 != j:
                    continue
                garder = [t for t in a[:15] if w[j, t] > 0]
                choix = a if k == "univers" else (garder + [t for t in a if t not in garder])[:10]
                cible = np.zeros(len(f))
                cible[choix] = 1 / len(choix)
                capital[j] *= 1 - .0126 * np.abs(cible - w[j]).sum()
                w[j] = cible
            p = capital @ w / capital.sum()
            poids.append(p[finance].sum())
            y = r.iloc[i+1].to_numpy()
            assert np.isfinite(y[p > 0]).all()
            w *= 1 + np.nan_to_num(y)
            facteurs = w.sum(axis=1)
            capital *= facteurs
            w /= facteurs[:, None]
            if k in ("G", "univers"):
                col = "principal" if k == "G" else k
                assert abs(capital.sum() - reference.loc[r.index[i+1], col]) < 1e-9
        resultats[k] = poids
    return pd.DataFrame(resultats, index=r.index[:-1])


if __name__ == "__main__":
    print("Banques et finance, part moyenne en %")
    print((100 * calcul().mean()).round(4))
