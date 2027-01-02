"""Témoin à exposition identique, avec transactions sur titres et trois calendriers."""

from pathlib import Path
import numpy as np
import pandas as pd
from portefeuille_marge import dates, rep, monthly, FRAIS, stats, pair, marge

d = Path(__file__).parent
r = monthly(rep / "moteur/rendements_mensuels.csv").loc[dates + 1]
quotes = pd.read_parquet(
    rep / "hf_prix/data/boc_actions.parquet", columns=["date", "symbole", "volume"]
)
sessions = (
    quotes[quotes.volume > 0]
    .groupby([pd.to_datetime(quotes.date).dt.to_period("M"), "symbole"])
    .size()
    .unstack()
)
eligible = sessions.reindex(index=dates, columns=r.columns).fillna(0).to_numpy() >= 5
ref = pd.read_csv(d / "contre_cote_mensuel.csv", index_col=0)
assert list(ref.index) == list((dates + 1).astype(str))
nav, positions, _ = marge()
exposure = positions.sum((0, 2)) / np.r_[3.0, nav.sum(0)[:-1]]
np.testing.assert_allclose(nav.mean(0), ref.marge, atol=1e-10)
np.testing.assert_allclose(
    exposure, pd.read_csv(d / "marge_mensuel.csv").investi, atol=1e-10
)
assert np.all((exposure >= 0) & (exposure <= 1 + 1e-12))


def replay(target):
    # Chaque tranche suit sa propre composition théorique même en période de liquidités.
    x = np.ones(3)
    mix = np.zeros((3, r.shape[1]))
    held = np.zeros_like(mix)
    history = []
    for i, month in enumerate(dates):
        for cal in range(3):
            if i == 0 or month.month % 3 == cal:
                mix[cal] = eligible[i] / eligible[i].sum()
        weights = target[i] * mix
        np.testing.assert_allclose(weights.sum(1), target[i], atol=1e-12)
        traded = np.abs(weights - held).sum(1)
        fees = FRAIS * traded
        ret = np.nan_to_num(r.iloc[i].to_numpy())
        growth = 1 + weights @ ret
        cost = (fees @ x) / x.sum()
        x *= (1 - fees) * growth
        held = weights * (1 + ret) / growth[:, None]
        mix = mix * (1 + ret) / (1 + mix @ ret)[:, None]
        history.append((x.mean(), cost))
    return np.array(history).T


full, _ = replay(np.ones(len(dates)))
np.testing.assert_allclose(full, ref.cote, rtol=1e-10)
matched, costs = replay(exposure)
out = ref[["marge", "cote"]].assign(
    part_actions=exposure, temoin=matched, frais_taux=costs
)
out.to_csv(d / "exposition_mensuelle.csv", float_format="%.12g")
for name in ("marge", "cote", "temoin"):
    print(name, stats(out[name].to_numpy()) * 100)
print("Gordon moins témoin", pair(nav.mean(0), matched))
