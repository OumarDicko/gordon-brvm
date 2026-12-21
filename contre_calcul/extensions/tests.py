"""Tests exploratoires complémentaires. Utilise les entrées préparées de l'audit."""

from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
source = out.parent / "audit.py"
# Réutiliser les définitions et les contrôles du moteur sans lancer ses exports.
marker = "kinds = ["
text = source.read_text()
assert text.count(marker) == 1
env = {"__file__": str(source)}
exec(compile(text.split(marker)[0], str(source), "exec"), env)
G, R, simulate, rankings, pair, returns, nw, dates, r, base, W, S, fam, names, L = [
    env[k]
    for k in "G R simulate rankings pair returns nw dates r base W S fam names L".split()
]


def save(df, key):
    df.to_csv(out / (key + ".csv"), float_format="%.12g")
    print(key, df.round(5).to_string(), flush=True)


G = G.copy()
G["EP"] = G.eps / G.cours
G["risque"] = G.ke - G.rf
G["ajuste"] = G.EP / G.risque
G["Gordon"] = G.potentiel
G["famille"] = G.ticker.map(dict(zip(names, fam)))
# Coupes mensuelles avec constante. Chaque coefficient mesure l'effet d'un
# écart-type du rang. La cible principale est le rang standardisé à douze mois.
slopes = []
for m, d in G.groupby("m"):
    future = R.loc[m + 1 : m + 12]
    if len(future) < 12:
        continue
    d = d.set_index("ticker").copy()
    d["rendement"] = (1 + future).prod(min_count=12) - 1
    d = d.dropna(subset=["rendement"])
    if len(d) < 8:   # même seuil que la corrélation du papier (outils.ic_mensuels, min_n=8) — 20/12/2026
        continue
    for spec, variables in [
        ("composantes", ["EP", "payout", "risque"]),
        ("increment", ["EP", "Gordon"]),
        ("seul", ["Gordon"]),
        ("familles", ["EP", "payout", "risque"]),
    ]:
        a = d[variables + ["rendement"]].rank()
        z = (a - a.mean()) / a.std(ddof=0)
        x = z[variables].assign(const=1.0)
        if spec == "familles":
            x = x.join(pd.get_dummies(d.famille, drop_first=True, dtype=float))
        if np.linalg.matrix_rank(x) < len(x.columns):
            continue
        for measure, y in [("rang", z.rendement), ("points", 100 * d.rendement)]:
            b = np.linalg.lstsq(x, y, rcond=None)[0]
            for j, col in enumerate(variables):
                slopes.append([m, spec, measure, col, b[j], len(d)])
slopes = pd.DataFrame(
    slopes, columns=["mois", "modele", "cible", "variable", "pente", "n"]
)
slopes.to_csv(out / "pentes.csv", index=False)
save(
    slopes.groupby(["modele", "cible", "variable"])
    .pente.agg(["size", "mean", lambda x: nw(x, 11), lambda x: nw(x, 18)])
    .set_axis(["mois", "moyenne", "t11", "t18"], axis=1),
    "fama_macbeth",
)
# Capital d'ouverture et bénéfice datés, même périmètre. Pas d'imputation.
B = pd.read_excel(
    base / "donnees/donnees_papier.xlsx", sheet_name="comptes_par_document", parse_dates=["date_publication"]
).dropna(subset=["date_publication"])
B = B.sort_values(["date_publication"], kind="stable")
acct = {}
for key, df in B.groupby(["ticker", "exercice", "perimetre"]):
    acct[key] = [
        (p.date_publication.to_period("M"), p.resultat_courant, p.capitaux_propres)
        for p in df.itertuples()
    ]


def latest(row, lag, field):
    items = acct.get((row.ticker, row.exercice - lag, row.perimetre), [])
    return next(
        (a[field] for a in reversed(items) if a[0] <= row.m and pd.notna(a[field])),
        np.nan,
    )


G["rn"] = [latest(row, 0, 1) for row in G.itertuples()]
G["cp"] = [latest(row, 1, 2) for row in G.itertuples()]
G["roe"] = G.rn / G.cp.where(G.cp > 0)
G["dist"] = (1 - G.rf / G.roe.where(G.roe > 0)).clip(0, 1)
G["fond"] = G.ajuste * G.dist
print(
    "Couverture",
    G.dist.count(),
    "médiane",
    G.dist.median(),
    "bornes",
    G.dist.eq(1).sum(),
    G.dist.eq(0).sum(),
)


def order(col, mask):
    return rankings(
        G.assign(score=G[col].where(mask)).pivot(
            index="m", columns="ticker", values="score"
        )
    )


def path(orders, kind="principal", start=0):
    # Redémarrage à capital unitaire pour les comparaisons sur univers commun.
    env["dates"] = dates[start:]
    try:
        return simulate(kind, orders[start:], rr=r[start:])
    finally:
        env["dates"] = dates


allvalid = G.Gordon.notna()
paths = {
    "Gordon": path(L),
    "univers": path(L, "univers"),
    "EP": path(order("EP", allvalid)),
    "familles": path(L, "familles"),
}
np.testing.assert_allclose(paths["Gordon"], W.top10_s15, atol=1e-10)
common = G.dist.notna()
orders = {c: order(c, common) for c in ["fond", "Gordon", "EP", "ajuste"]}
counts = np.array(list(map(len, orders["fond"])))
start = 1 + max(np.flatnonzero(counts < 10), default=-1)
print("Début", dates[start], counts[start:].min(), counts[start:].max())
for c, ll in orders.items():
    paths[c + "_commun"] = path(ll, start=start)
paths["univers_commun"] = path(orders["Gordon"], "univers", start)
paths["ajuste"] = path(order("ajuste", allvalid))
comparisons = [
    ("Gordon", "univers"),
    ("Gordon", "EP"),
    ("Gordon", "familles"),
    ("ajuste", "EP"),
    ("fond_commun", "Gordon_commun"),
    ("fond_commun", "ajuste_commun"),
    ("fond_commun", "EP_commun"),
    ("fond_commun", "univers_commun"),
    ("Gordon_commun", "univers_commun"),
]
save(
    pd.DataFrame(
        [pair(paths[a], paths[b]) for a, b in comparisons],
        index=[a + " - " + b for a, b in comparisons],
        columns=["rendement", "reference", "ecart", "t3", "t6", "t12"],
    ),
    "comparaisons",
)
pd.DataFrame(
    {k: pd.Series(returns(w), index=(dates + 1)[-len(w) :]) for k, w in paths.items()}
).to_csv(out / "rendements.csv")
# Bootstrap circulaire apparié. Mêmes blocs mensuels pour tous les portefeuilles.
results = []
for n in sorted(set(len(w) for w in paths.values())):
    keys = [k for k, w in paths.items() if len(w) == n]
    logs = np.log1p(np.column_stack([returns(paths[k]) for k in keys]))
    for block in [6, 12, 18, 24]:
        rng = np.random.default_rng(20261214)

        def batch():
            starts = rng.integers(0, n, (5000, int(np.ceil(n / block))))
            ix = ((starts[:, :, None] + np.arange(block)) % n).reshape(len(starts), -1)[
                :, :n
            ]
            return np.column_stack(
                [np.expm1(logs[:, i][ix].mean(axis=1) * 12) for i in range(len(keys))]
            )

        sim = np.vstack([batch() for _ in range(20)])
        for a, b in comparisons:
            if a not in keys:
                continue
            x = sim[:, keys.index(a)] - sim[:, keys.index(b)]
            results.append(
                [
                    a + " - " + b,
                    block,
                    *np.quantile(x, [0.025, 0.5, 0.975]),
                    (x > 0).mean(),
                ]
            )
boot = pd.DataFrame(
    results, columns=["comparaison", "bloc", "q025", "mediane", "q975", "part_positive"]
)
boot.to_csv(out / "bootstrap.csv", index=False)
print(boot.query("bloc==12").round(5).to_string(index=False))

# Part de titres communs aux dates de rééquilibrage, en comptant les 3 tranches initiales.
hold = {}
env["dates"] = dates[start:]
for k, ll in orders.items():
    weights = simulate("principal", ll[start:], rr=r[start:], detail=True)[1]
    hold[k] = np.array(
        [
            weights[c, i] > 0
            for c in range(3)
            for i, m in enumerate(dates[start:])
            if not i or m.month % 3 == c
        ]
    )
env["dates"] = dates
assert all(np.all(y.sum(1) == 10) for y in hold.values())
overlap = pd.DataFrame({key: (hold["fond"] & h).sum(axis=1) for key, h in hold.items()})
print("Titres communs", overlap.mean(), (overlap == 10).sum(), len(overlap))
print("taux négatifs", G[common].rf.lt(0).sum())
print(boot[boot.comparaison == "Gordon - univers"])
assert (
    abs(
        slopes.query("modele=='seul' and cible=='rang'").pente.mean()
        - __import__('json').load(open(__import__('pathlib').Path(__file__).resolve().parents[2] / 'calculs_papier' / 'chiffres_v8.json'))['IC']
    )
    < 1e-10
)
