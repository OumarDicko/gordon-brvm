"""Contre-calcul indépendant du papier v10. Exécuter depuis le dépôt."""

from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
base = out.parent
rep = base / "reproduction"
papier = base / "calculs_papier"


def save(x, name):
    x.to_csv(out / (name + ".csv"), float_format="%.12g")


def monthly(path):
    d = pd.read_csv(path, index_col=0)
    d.index = pd.PeriodIndex(d.index, freq="M")
    return d


V = rep / "moteur/variantes_base"
G = pd.read_csv(V / "gordon_dernier_benef_courant.csv").dropna(subset=["potentiel"])
assert len(G) == 4766 and "UNLC" not in set(G.ticker)  # 4684 en v27 (base b419), 4756 sur la base b427 (23/12/2026), 4766 avec les dates vérifiées (29/12/2026)
G["m"] = pd.PeriodIndex(G.mois, freq="M")
np.testing.assert_allclose(
    G.eps * G.payout * (1 + G.rf) / (G.ke - G.rf), G.valeur, atol=1e-7
)
if (V / "controle27.csv").exists():
    c = pd.read_csv(V / "controle27.csv").dropna(subset=["potentiel"])
    pd.testing.assert_frame_equal(
        c.reset_index(drop=True),
        G.drop(columns="m").reset_index(drop=True),
        check_exact=False,
        atol=1e-12,
        rtol=1e-13,
    )
    np.testing.assert_array_equal(
        c[["valeur", "potentiel"]].values, G[["valeur", "potentiel"]].values
    )
    print("Moteur identique", len(c))
S = G.pivot(index="m", columns="ticker", values="potentiel")
names = S.columns
fam = (
    pd.read_csv(papier / "familles_v8.csv", index_col=0)
    .iloc[:, 0]
    .loc[names]
    .to_numpy()
)
R = monthly(rep / "moteur/rendements_mensuels.csv")[names]
W = monthly(papier / "richesse_v8.csv")
dates = W.index - 1
DEBUT = str(dates[0])   # premier mois de constitution des portefeuilles (janvier 2015 depuis le 21/12/2026)
X = pd.read_parquet(
    (
        out / "cours_complets.parquet"
        if (out / "cours_complets.parquet").is_file()
        else rep / "hf_prix/data/boc_actions.parquet"
    ),
    columns=["date", "symbole", "cloture", "volume"],
)
X.date = pd.to_datetime(X.date)
last = (
    X[X.date == pd.Timestamp("2026-11-30")].set_index("symbole").cloture.reindex(names)
)
X = X[X.date <= "2026-11-27"].copy()
X["m"] = X.date.dt.to_period("M")
sessions = (
    X[X.volume.fillna(0) > 0]
    .groupby(["m", "symbole"])
    .size()
    .unstack()
    .reindex_like(S)
    .fillna(0)
)
X["adj"] = X.cloture.astype(float)
for f in pd.read_csv(rep / "hf_div/frac/ajustements.csv").itertuples():
    X.loc[(X.symbole == f.ticker) & (X.date < f.date_effet), "adj"] /= f.facteur
P = (
    X.dropna(subset=["adj"])
    .sort_values("date")
    .groupby(["m", "symbole"])
    .adj.last()
    .unstack()[names]
    .ffill(limit=6)
)
dv = pd.read_csv(rep / "hf_div_corr/dividendes.csv", parse_dates=["ex"])
D = (
    dv.groupby([dv.ex.dt.to_period("M"), "ticker"])
    .div_aj.sum()
    .unstack()
    .reindex_like(P)
    .fillna(0)
)
rebuild = (P + D) / P.shift() - 1
np.testing.assert_allclose(rebuild.loc[R.index], R, atol=1e-11)
print("prix vérifiés", len(names))
r = R.loc[dates + 1].to_numpy()
rankings = lambda s: [
    np.flatnonzero(np.isfinite(a))[np.argsort(-a[np.isfinite(a)])]
    for a in s.where(sessions >= 5).loc[dates].to_numpy()
]
L = rankings(S)


def nw(x, k):
    x = np.asarray(x)
    e = x - x.mean()
    return x.sum() / np.sqrt(
        e @ e + 2 * sum((1 - i / (k + 1)) * e[i:] @ e[:-i] for i in range(1, k + 1))
    )


def stats(w):
    x = np.diff(np.r_[1, w]) / np.r_[1, w[:-1]]
    return np.array(
        [
            w[-1] ** (12 / len(w)) - 1,
            x.std(ddof=1) * np.sqrt(12),
            np.min(w / np.maximum.accumulate(np.r_[1, w])[1:] - 1),
        ]
    )


def returns(w):
    return np.diff(np.r_[1, w]) / np.r_[1, w[:-1]]


def pair(w, u):
    x = returns(w) - returns(u)
    return [
        stats(w)[0],
        stats(u)[0],
        stats(w)[0] - stats(u)[0],
        *[nw(x, k) for k in [3, 6, 12]],
    ]


cols = ["rendement", "reference", "ecart", "t3", "t6", "t12"]


def select(el, held):
    keep = el[:15][np.isin(el[:15], held)][:10]
    return np.r_[keep, el[~np.isin(el, keep)][: 10 - len(keep)]]


def simulate(kind, orders=L, rr=r, fee=0.0126, detail=False):
    paths = []
    starts = []
    trades = []
    for cal in range(3):
        held = []
        w = np.zeros(len(names))
        path = []
        weights = []
        flows = []
        wealth = 1.0
        for i, m in enumerate(dates[: len(rr)]):
            trade = 0.0
            if not i or m.month % 3 == cal:
                el = orders[i]
                held = select(el, held)
                target = np.zeros_like(w)
                if kind == "familles":
                    for f in np.unique(fam[held]):
                        j = el[fam[el] == f]
                        target[j] = np.mean(fam[held] == f) / len(j)
                else:
                    chosen = {"principal": held, "strict": el[:10], "univers": el}.get(
                        kind
                    )
                    if chosen is None:
                        chosen = np.array_split(el, 3)[int(kind[-1]) - 1]
                    target[chosen] = 1 / len(chosen)
                trade = abs(target - w)
                w = target
            flows.append(np.broadcast_to(trade, w.shape))
            weights.append(w * wealth)
            z = np.nan_to_num(rr[i])
            g = w @ z
            wealth *= (1 - fee * np.sum(trade)) * (1 + g)
            path.append(wealth)
            w = w * (1 + z) / (1 + g)
        paths.append(path)
        starts.append(weights)
        trades.append(flows)
    paths = np.array(paths)
    return (paths, np.array(starts), np.array(trades)) if detail else paths.mean(axis=0)


kinds = ["principal", "strict", "tiers1", "tiers2", "tiers3", "univers", "familles"]
net = {k: simulate(k) for k in kinds}
for k, c in zip(kinds, W):
    print(k, stats(net[k]), "delta maximal", abs(net[k] - W[c]).max())
    np.testing.assert_allclose(net[k], W[c], atol=1e-10, rtol=0)
u = net["univers"]
p = net["principal"]
print("ancien t", nw((returns(p) - returns(u))[1:], 3))
save(
    pd.DataFrame(
        np.vstack([np.ones(len(net)), np.array(list(net.values())).T]),
        index=[dates[0], *W.index],
        columns=list(net),
    ),
    "richesse",
)
tests = {k: pair(net[k], u) for k in kinds if k != "univers"}
tests["principal vs familles"] = pair(p, net["familles"])
tests["principal vs strict"] = pair(p, net["strict"])
for k, score in {
    "benefice": G.eps / G.cours,
    "benefice_risque": G.eps / G.cours / (G.ke - G.rf),
    "dividende": G.dps / G.cours,
}.items():
    net[k] = simulate(
        "principal",
        rankings(G.assign(sc=score).pivot(index="m", columns="ticker", values="sc")),
    )
    tests[k] = pair(net[k], u)
for a, b in [
    ("principal", "benefice"),
    ("principal", "dividende"),
    ("benefice_risque", "benefice"),
    ("dividende", "benefice"),
    ("principal", "benefice_risque"),
]:
    tests[a + " vs " + b] = pair(net[a], net[b])
T = pd.DataFrame.from_dict(tests, orient="index", columns=cols)
print(T.to_string())
save(T, "comparaisons")
# Corrélations sur les seules fenêtres entièrement contenues dans chaque régime
ic = {}
for m, s in S.iterrows():
    window = R.loc[m + 1 : m + 12]
    if len(window) == 12:
        y = (1 + window).prod(min_count=12) - 1
        valid = y.notna() & s.notna()
        ic[m] = s[valid].rank().corr(y[valid].rank())
ic = pd.Series(ic, name="rho")
rolling = ic.rolling(36).mean().rename("moyenne36")
save(pd.concat([ic, rolling], axis=1), "correlations")
print(
    "IC",
    ic.mean(),
    nw(ic, 11),
    rolling.idxmin(),
    rolling.min(),
    rolling.idxmax(),
    rolling.max(),
    rolling.iloc[-1],
)
_se = ic.std(ddof=1) / np.sqrt(len(ic))   # sans correction du chevauchement (annexe B.2), ajouté le 21/12/2026
print("IC sans correction", ic.mean() - 1.96 * _se, ic.mean() + 1.96 * _se, ic.mean() / _se, "| mois sous zéro (moyenne 36)", str(rolling[rolling < 0].index.min()), str(rolling[rolling < 0].index.max()))
for a, b in [(DEBUT, "2019-12"), ("2020-12", "2025-11")]:
    print(a, b, len(ic.loc[a:b]), ic.loc[a:b].mean())
# J+1, signal inchangé, première séance de chaque mois et borne finale commune
J = X.pivot_table(index="date", columns="symbole", values="adj", aggfunc="last")[names]
volume = (
    X.pivot_table(index="date", columns="symbole", values="volume", aggfunc="sum")
    .reindex_like(J)
    .fillna(0)
)
first = J.groupby(J.index.to_period("M")).apply(lambda y: y.index.min())
boundary = list(first.loc[dates + 1]) + [J.index[-1]]
heldprice = J.ffill().loc[boundary].to_numpy()
divs = np.array(
    [
        dv[(dv.ex > a) & (dv.ex <= b)]
        .groupby("ticker")
        .div_aj.sum()
        .reindex(names, fill_value=0)
        for a, b in zip(boundary, boundary[1:])
    ]
)
late = (heldprice[1:] + divs) / heldprice[:-1] - 1
flow = {}
for k in ["principal", "univers", "familles"]:
    paths, positions, orders = simulate(k, rr=late, detail=True)
    assert not ((positions > 0) & ~np.isfinite(late)).any()
    flow[k] = paths.mean(axis=0)
    mask = orders > 1e-10
    print(
        "J+1",
        k,
        stats(flow[k]),
        "sans volume",
        np.sum(mask & (volume.loc[boundary[:-1]].values <= 0)),
        mask.sum(),
    )
print("J+1", pair(flow["principal"], flow["univers"]))
save(pd.DataFrame(flow, index=W.index), "j1")
# Tirages. Comparer les seuils publiés aux observations puis refaire les simulations.
h = np.load(papier / "tirages_1000.npy", allow_pickle=False)
print("archives", np.median(h[:, 0]), [(h[:, 0] < b).sum() for b in [0.2399, 0.2504]])


def random_test(start, drift):
    months = pd.period_range(start, "2026-10", freq="M")
    orders = [
        s.dropna().sort_values(ascending=False).index
        for _, s in S.where(sessions >= 5).loc[months].iterrows()
    ]
    rng = np.random.default_rng(1)
    tape = R.loc[months + 1].fillna(0).to_numpy()
    reb = sorted({0} | {i for i, m in enumerate(months) if m.month % 3 == 0})   # premier mois, puis mars, juin, septembre, décembre (21/12/2026)
    groups = [names.get_indexer(orders[i]) for i in reb]
    draws = np.array(
        [[rng.choice(el, 10, replace=False) for el in groups] for _ in range(1000)]
    )
    ref = []
    for strict in [False, True]:
        keep = []
        plan = []
        for el in groups:
            keep = el[:10] if strict else select(el, keep)
            plan.append(keep)
        ref.append(plan)
    idx = np.concatenate([draws, np.array(ref)])
    wealth = np.ones(len(idx))
    history = []
    for i, row in enumerate(tape):
        if i in reb:
            weights = np.full((len(idx), 10), 0.1)
        gains = 1 + row[idx[:, sum(1 for j in reb if j <= i) - 1]]
        step = (weights * gains).sum(axis=1)
        wealth *= step
        history.append(wealth.copy())
        if drift:
            weights = weights * gains / step[:, None]
    returns_all = wealth ** (12 / len(months)) - 1
    a = returns_all[:-2]
    b = returns_all[-2:]
    print(
        start,
        drift,
        "médiane",
        np.median(a),
        "seuils",
        b,
        "battus",
        [(a < t).sum() for t in b],
        "écart archive",
        abs(a - h[:, 0]).max(),
    )
    if drift:
        history = np.vstack([np.ones(len(idx)), history])
        vol = np.std(history[1:] / history[:-1] - 1, axis=0, ddof=1) * np.sqrt(12)
        drawdown = (history / np.maximum.accumulate(history, axis=0) - 1).min(axis=0)
        np.testing.assert_allclose(
            b,
            [
                simulate(k, fee=0, detail=True)[0][0, -1] ** (12 / len(months)) - 1
                for k in ["principal", "strict"]
            ],
        )
        save(
            pd.DataFrame(
                {
                    "rendement": returns_all,
                    "volatilite": vol,
                    "ratio": returns_all / vol,
                    "perte_max": drawdown,
                },
                index=[*range(1, 1001), "principal", "strict"],
            ),
            "tirages",
        )


random_test(DEBUT, False)
random_test(DEBUT, True)


# Un seul essai à J+1. Conserver les lignes non négociées et répartir le solde
# entre les cibles négociées, au prorata. Frais imputés comme dans la v10.
def frozen(kind):
    paths = []
    for cal in range(3):
        held = []
        w = np.zeros(len(names))
        wealth = 1.0
        path = []
        for i, m in enumerate(dates):
            cost = 0
            if not i or m.month % 3 == cal:
                el = L[i]
                held = select(el, np.flatnonzero(w > 0)) if kind == "principal" else el
                available = volume.loc[boundary[i]].values > 0
                target = np.where(available, 0.0, w)
                chosen = held[available[held]]
                if len(chosen):
                    target[chosen] = (1 - target.sum()) / len(chosen)
                cost = 0.0126 * np.abs(target - w).sum()
                w = target
            z = late[i]
            assert np.isfinite(z[w > 0]).all()
            z = np.nan_to_num(z)
            g = w @ z
            wealth *= (1 - cost) * (1 + g)
            path.append(wealth)
            w = w * (1 + z) / (1 + g)
        paths.append(path)
    return np.mean(paths, axis=0)


fr = {k: frozen(k) for k in ["principal", "univers"]}
print("J+1 gel", pair(fr["principal"], fr["univers"]))
save(pd.DataFrame(fr, index=W.index), "j1_gel")
# Décomposition sur les vraies périodes et les poids du capital brut.
# L'effet des dividendes inclut le réinvestissement mensuel.
ratio = (1 + S).reindex(P.index).to_numpy()
prices = P.to_numpy()


def attribution(kind):
    paths, w, _ = simulate(kind, fee=0, detail=True)
    rows = []
    for cal in range(3):
        bounds = sorted(
            set(
                [0, len(dates)] + [i for i, m in enumerate(dates) if m.month % 3 == cal]
            )
        )
        for i, j in zip(bounds, bounds[1:]):
            s = w[cal, i] / 3
            ix = np.flatnonzero(s > 0)
            a = P.index.get_loc(dates[i])
            b = a + j - i
            gross = np.prod(1 + np.nan_to_num(r[i:j, ix]), axis=0)
            price = prices[b, ix] / prices[a, ix]
            assert np.isfinite(price).all()
            value = price * ratio[b, ix] / ratio[a, ix]
            known = np.isfinite(value) & (value > 0)
            # Même panier valorisable et mêmes quantités aux deux dates.
            # On attribue sa variation agrégée au prorata des poids de départ.
            if known.any():
                use = ix[known]
                vfactor = (
                    (s[use] * price[known]) @ ratio[b, use] / (s[use] @ ratio[a, use])
                )
            for h, k in enumerate(ix):
                q = s[k]
                rows.append(
                    dict(
                        cal=cal,
                        debut=str(P.index[a]),
                        fin=str(P.index[b]),
                        titre=names[k],
                        capital=q,
                        disponible=known[h],
                        dividendes=q * (gross[h] - price[h]),
                        variation_valeur=q * (vfactor - 1) if known[h] else 0,
                        residu_ratio=q * (price[h] - vfactor) if known[h] else 0,
                        prix_non_decompose=0 if known[h] else q * (price[h] - 1),
                    )
                )
    d = pd.DataFrame(rows)
    final = paths[:, -1].mean()
    gain = final ** (12 / len(dates)) - 1
    x = d.iloc[:, -4:].sum()
    np.testing.assert_allclose(x.sum(), final - 1)
    missing = d[~d.disponible]
    return {
        "brut": gain,
        "lignes": len(d),
        "indisponibles": len(missing),
        "part_capital": missing.capital.sum() / d.capital.sum(),
        **(x * gain / (final - 1)).to_dict(),
    }, missing


att = {}
miss = []
for k in kinds[:6]:
    att[k], lost = attribution(k)
    miss.append(lost.assign(portefeuille=k))
A = pd.DataFrame(att).T
print(A.to_string())
save(A, "decomposition")
save(pd.concat(miss, ignore_index=True), "observations_non_decomposees")
# Contrôle des deux fichiers historiques
old = pd.read_csv(papier / "etage3b_trimestres.csv")
e4 = pd.read_csv(papier / "etage4_trimestres.csv")
for k in ["top 10", "top 10 s15", "univers"]:
    z = old[old.regle == k].merge(e4, on=["cal", "m"])
    col = "univers" if k == "univers" else "top10"
    print(
        "étage4",
        k,
        len(z),
        np.isclose(z.total, z[col + "_total"]).sum(),
        z.groupby("cal")
        .total.apply(lambda v: (1 + v).prod() ** (4 / len(v)) - 1)
        .mean(),
    )
# Retrait du titre des deux portefeuilles avant le classement
jack = {}
for i, n in enumerate(names):
    ll = [el[el != i] for el in L]
    jack[n] = pair(simulate("principal", ll), simulate("univers", ll))
jack = pd.DataFrame.from_dict(jack, orient="index", columns=cols).sort_values("ecart")
print(jack.head(), jack.tail(), (jack.t3 >= 2).sum())
save(jack, "retraits")
# Dernière séance du mois, à positions inchangées
if last.notna().any():
    rr = r.copy()
    rr[-1] = ((last.fillna(P.iloc[-1]) + D.iloc[-1]) / P.iloc[-2] - 1).values
    tests["cloture 30 novembre"] = pair(
        simulate("principal", rr=rr), simulate("univers", rr=rr)
    )
tests["J+1"] = pair(flow["principal"], flow["univers"])
tests["J+1 gel"] = pair(fr["principal"], fr["univers"])
T = pd.DataFrame.from_dict(tests, orient="index", columns=cols)
print(T.tail(3))
save(T, "comparaisons")
rf = G.groupby("m").rf.median().loc[W.index].values / 12
risk = {}
for k in kinds:
    a, b, c = stats(net[k])
    risk[k] = [
        a,
        b,
        c,
        12 * (returns(net[k]) - rf).mean() / b,
        stats(simulate(k, fee=0))[0],
    ]
save(
    pd.DataFrame.from_dict(
        risk,
        orient="index",
        columns=["net", "volatilite", "perte_max", "sharpe", "brut"],
    ),
    "risque",
)
# Refaire l'étage 4 historique depuis le classement et isoler la sélection ex post.
rows = []
for cal in range(3):
    held = []
    for m in S.index:
        if m.month % 3 != cal or m + 3 > S.index[-1]:
            continue
        el = names.get_indexer(
            S.loc[m]
            .where(sessions.loc[m] >= 5)
            .dropna()
            .sort_values(ascending=False)
            .index
        )
        if len(el) < 6:
            continue
        held = select(el, held)
        row = {
            "m": str(m),
            "cal": ["mars", "janv", "févr"][cal],
            "part_banques": np.mean(fam[held] == "banques et finance"),
        }
        a = P.index.get_loc(m)
        b = a + 3
        price = prices[b] / prices[a]
        cash = D.iloc[a + 1 : b + 1].sum().values / prices[a]
        for label, ix in [("top10", held), ("univers", el)]:
            bank = fam[ix] == "banques et finance"
            for tag, ids in [
                (label, ix),
                (label.split("ers")[0] + "_banques", ix[bank]),
                (label.split("ers")[0] + "_autres", ix[~bank]),
            ]:
                ok = ids[np.isfinite(ratio[b, ids]) & np.isfinite(price[ids])]
                row[tag + "_initial"] = len(ids)
                row[tag + "_final"] = len(ok)
                row[tag + "_sans_filtre"] = (
                    np.mean(price[ids] + cash[ids]) - 1 if len(ids) else np.nan
                )
                if len(ok) < 2:
                    continue
                pv = price[ok].mean()
                vf = price[ok] @ ratio[b, ok] / ratio[a, ok].sum()
                for field, y in dict(
                    total=pv + cash[ok].mean() - 1,
                    prix=pv - 1,
                    valeur=vf - 1,
                    ecart=pv / vf - 1,
                    pv0=1 / ratio[a, ok].mean(),
                ).items():
                    row[tag + "_" + field] = y
        rows.append(row)
e = pd.DataFrame(rows).sort_values("m").set_index("m")
for k, tag in [("top 10 s15", "top10"), ("univers", "univers")]:
    check = old[old.regle == k].set_index("m").loc[e.index]
    np.testing.assert_allclose(e[tag + "_total"], check.total, atol=1e-10)
    for suffix in ["total", "sans_filtre"]:
        print(
            tag,
            suffix,
            e.groupby("cal")[tag + "_" + suffix]
            .apply(lambda v: (1 + v).prod() ** (4 / len(v)) - 1)
            .mean(),
        )
x = np.log1p(e.top10_ecart) - np.log1p(e.univers_ecart)
print("log v10", x.mean() * 4, nw(x, 2))
save(e, "etage4_historique")
