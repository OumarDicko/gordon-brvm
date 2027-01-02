"""Dix places par mois, partagées à la frontière. Lancer depuis la racine."""

import json
from pathlib import Path
from math import comb
import numpy as np
import pandas as pd


def places(r):
    seuil = r.nlargest(10).min()
    avant, ex = r > seuil, r == seuil
    poids = avant.astype(float) + ex * ((10 - int(avant.sum())) / int(ex.sum()))
    assert np.isclose(poids.sum(), 10)
    return poids


def stats(x):
    x = np.asarray(x, float)
    u = x - x.mean()
    se = np.sqrt(
        u @ u + 2 * sum((1 - i / 4) * (u[i:] @ u[:-i]) for i in range(1, 4))
    ) / len(x)
    return dict(
        ecart=x.mean(),
        t=x.mean() / se,
        bas=x.mean() - 1.96 * se,
        haut=x.mean() + 1.96 * se,
    )


def main():
    dossier = Path("verification")
    e = json.loads((dossier / "seuils/eligible.json").read_text())
    g = pd.read_csv(
        "reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv"
    ).set_index(["mois", "ticker"])
    r = pd.read_csv("reproduction/moteur/rendements_mensuels.csv", index_col=0)
    rows = []
    for m in pd.period_range("2015-01", "2026-10", freq="M"):
        a = r.loc[str(m + 1)].dropna()
        top = g.loc[str(m)].loc[e[str(m)]].potentiel.nlargest(10).index
        assert len(top) == 10 and top.isin(a.index).all()
        w = places(a)
        old = (a.rank(ascending=False, method="min") <= 10).astype(float)
        low = (a.rank(method="min") <= len(a) / 3).astype(float)
        rows.append(
            dict(
                mois=str(m),
                annee=m.year,
                gordon=100 * w[top].mean(),
                cote=100 * w.mean(),
                ecart=100 * (w[top].mean() - w.mean()),
                ancien_ecart=100 * (old[top].mean() - old.mean()),
                anciennes_places=int(old.sum()),
                ecart_bas=100 * (low[top].mean() - low.mean()),
            )
        )
    v = pd.DataFrame(rows)
    an = v.groupby("annee").mean(numeric_only=True).drop(columns="anciennes_places")
    an.insert(0, "mois", v.groupby("annee").size())
    assert len(v) == 142 and (an.ecart_bas < 0).all()
    v.to_csv(dossier / "hausses_mensuelles.csv", index=False, float_format="%.8f")
    an.to_csv(dossier / "hausses_annuelles.csv", float_format="%.8f")
    print(an.round(3).to_string())
    for col in ["ecart", "ancien_ecart", "ecart_bas"]:
        n = int((an[col] != 0).sum())
        k = int((an[col] < 0).sum())
        p = min(1, 2 * sum(comb(n, i) for i in range(min(k, n - k) + 1)) / 2**n)
        print(col, k, n, p, stats(v[col]))
    print(v[["gordon", "cote"]].mean(), v.anciennes_places.sum())


if __name__ == "__main__":
    main()
