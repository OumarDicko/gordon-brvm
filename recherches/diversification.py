"""Complément de RECHERCHES_SEUILS.md. Aucun accès réseau.
python recherches/diversification.py [--csv REPERTOIRE]
Les tables suffixées pct et les rendements de la synthèse sont en pourcentage.
Les poids, HHI, corrélations et rendements mensuels sont en fractions.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE = ["E", "Ed", "ER", "G"]
FAMILLES = ["agro", "finance", "industrie", "energie"]


def charger():
    f = pd.read_csv(ROOT / "calculs_papier/familles_v8.csv", index_col=0).iloc[:, 0]
    dummy = pd.get_dummies(f)
    assert list(dummy.columns) == ["agro-industrie", "banques et finance",
                                   "industrie, distribution, services", "énergie, télécoms, eau"]
    brut = pd.read_csv(ROOT / "reproduction/moteur/rendements_mensuels.csv", index_col=0)[f.index]
    mois = brut.loc["2015-01":"2026-11"].index
    assert list(mois) == list(pd.period_range("2015-01", "2026-11", freq="M").astype(str))
    source = ROOT / "reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv"
    g = pd.read_csv(source).set_index(["mois", "ticker"])
    eligibles = json.loads((ROOT / "verification/seuils/eligible.json").read_text())
    ordres = {k: [] for k in BASE}
    for m in mois[:-1]:
        b = g.loc[m].loc[eligibles[m]]
        for k in BASE:
            x = b.eps / b.cours
            if k in ("Ed", "G"):
                x = x * b.payout
            if k in ("ER", "G"):
                x = x / (b.beta * b.rp)
            # 1 + rf est commun à tous les titres à cette date.
            assert np.isfinite(x).all()
            noms = x.sort_values(ascending=False).index
            if k == "G":
                assert list(noms) == eligibles[m]
            ids = f.index.get_indexer(noms)
            assert min(ids) >= 0 and len(set(ids)) == len(ids)
            ordres[k].append(ids)
    return brut, mois, dummy.to_numpy(float), ordres


def geographie(noms, dates):
    codes = {"CI": "ci", "Mali": "ml", "Bénin": "bj", "Burkina Faso": "bf",
             "Sénégal": "sn", "Togo": "tg", "Niger": "ne"}
    pays = {}
    for ligne in (ROOT / "papier/annexes.tex").read_text().splitlines():
        t = ligne.strip().split(" & ")
        if len(t) >= 4 and t[1] in noms and t[2] in codes:
            pays[t[1]] = codes[t[2]]
    assert set(noms) == set(pays)
    groupes = pd.read_csv(ROOT / "reproduction/pond_pays/crp_holdings_pib_mensuel.csv")
    poids = {(x.mois, x.ticker): json.loads(x.poids) for x in groupes.itertuples()}
    colonnes = sorted(set(codes.values()).union(*(set(d) for d in poids.values())))
    c = np.eye(len(colonnes))[[colonnes.index(pays[t]) for t in noms]]
    proxy = np.tile(c, (len(dates), 1, 1))
    for i, m in enumerate(dates):
        for t in groupes.ticker.unique():
            d = poids[m, t]
            proxy[i, noms.get_loc(t)] = np.array([d.get(a, 0) for a in colonnes]) / sum(d.values())
    return c, proxy, colonnes


def portefeuille(ordre, r, famille, plafond=10, quotas=None):
    """Trois tranches. Au départ, réviser les trois. Ensuite une par mois."""
    w = np.zeros((3, r.shape[1]))
    capital = np.ones(3) / 3
    poids, rendements, tranches, plans = [], [], [], {}
    for i, (m, liste) in enumerate(zip(r.index[:-1], ordre)):
        avant = capital.sum()
        for j in range(3):
            if i and int(m[-2:]) % 3 != j:
                continue
            garder = [t for t in liste[:15] if w[j, t] > 0]
            libres = np.full(4, plafond) if quotas is None else quotas[i, j].copy()
            choix = []
            for t in garder + [t for t in liste if t not in garder]:
                if libres[famille[t]] > 0:
                    choix.append(t)
                    libres[famille[t]] -= 1
                if len(choix) == 10:
                    break
            assert len(choix) == 10, (m, j, choix)
            plans[i, j] = np.bincount(famille[choix], minlength=4)
            if quotas is not None:
                assert np.array_equal(plans[i, j], quotas[i, j])
            cible = np.zeros(w.shape[1])
            cible[choix] = 0.1
            capital[j] *= 1 - 0.0126 * np.abs(w[j] - cible).sum()
            w[j] = cible
        tranches.append(w > 0)
        poids.append(capital @ w / capital.sum())
        y = r.iloc[i + 1].to_numpy()
        assert np.isfinite(y[poids[-1] > 0]).all(), m
        w *= 1 + np.nan_to_num(y)
        facteur = w.sum(axis=1)
        capital *= facteur
        w /= facteur[:, None]
        rendements.append(capital.sum() / avant - 1)
    return np.array(poids), np.array(rendements), np.array(tranches), plans


def vol(x):
    return 100 * np.sqrt(12) * np.std(x, ddof=1)


def nw(d):
    u = d - d.mean()
    v = u @ u + 2 * sum((1 - j / 4) * (u[j:] @ u[:-j]) for j in range(1, 4))
    return d.sum() / np.sqrt(v) if v > 0 else np.nan


def historique(brut, dates, w, n):
    """Historique se terminant au mois du classement. Exclure les séries
    incomplètes ou constantes, puis renormaliser les poids observables."""
    lignes = []
    for m, a in zip(dates, w):
        d = brut.loc[:m].tail(n)
        if len(d) < n:
            continue
        x = d.to_numpy()
        ok = (a > 0) & np.isfinite(x).all(0) & (x.std(0) > 0)
        masse = a[ok].sum()
        if masse == 0:
            print("Aucun historique complet", m, n)
            lignes.append([0, np.nan, np.nan])
            continue
        v = a[ok] / masse
        x = x[:, ok]
        rho = np.nan
        if len(v) >= 2:
            p = np.outer(v, v)
            np.fill_diagonal(p, 0)
            rho = (p * np.corrcoef(x.T)).sum() / p.sum()
        lignes.append([masse, 100 * np.sqrt(12) * (v @ x.std(0, ddof=1)), rho])
    df = pd.DataFrame(lignes, columns=["couverture", "vol_titre_pct", "rho"])
    return dict(df.mean(), mois=len(df), mois_vol=df.vol_titre_pct.count(), mois_rho=df.rho.count())


def calcul(dossier=None):
    brut, mois, f, ordres = charger()
    r = brut.loc[mois]
    dates = mois[:-1]
    c, proxy, pays = geographie(r.columns, dates)
    ci = pays.index("ci")
    banque = f[:, 1].astype(bool)
    print("Titres CI, total, hors finance CI, hors finance total",
          c[:, ci].sum(), len(c), c[~banque, ci].sum(), (~banque).sum())
    cas = {k: portefeuille(ordres[k], r, f.argmax(1)) for k in BASE}
    for n in range(3, 8):
        cas[str(n)] = portefeuille(ordres["ER"], r, f.argmax(1), plafond=n)
    cas["repere"] = portefeuille(ordres["ER"], r, f.argmax(1), quotas=cas["G"][3])
    bench = pd.read_csv(ROOT / "contre_calcul/richesse.csv", index_col=0)
    np.testing.assert_allclose(bench.loc[mois, "principal"], np.r_[1, (1 + cas["G"][1]).cumprod()],
                               rtol=0, atol=1e-10)
    controles = pd.read_csv(ROOT / "verification/ablation.csv", index_col=0)
    risque, poids, mensuel, fenetres, synthese = {}, [], {}, [], {}
    crise = (mois[1:] >= "2016-01") & (mois[1:] <= "2019-12")
    mai = list(mois[1:]).index("2021-05")
    stbc = r.columns.get_loc("STBC")
    y = r.iloc[1:].fillna(0).to_numpy()
    print("STBC mai 2021, rendement en %", 100 * y[mai, stbc])
    for k, (w, z, _, _) in cas.items():
        df = pd.DataFrame(w, columns=r.columns, index=dates)
        poids.append(df.assign(regle=k))
        a = pd.DataFrame(w @ f, columns=FAMILLES, index=dates)
        a["mois_rendement"] = mois[1:]
        a["net"] = z
        a["richesse"] = (1 + z).cumprod()
        a["ci"] = (w @ c)[:, ci]
        pib = np.einsum("ij,ijk->ik", w, proxy)
        a["ci_pib"] = pib[:, ci]
        for nom, q in [("sect", w @ f), ("pays", w @ c), ("pib", pib)]:
            np.testing.assert_allclose(q.sum(1), 1)
            a["H_" + nom] = (q * q).sum(1)
            a["N_" + nom] = 1 / a["H_" + nom]
        mensuel[k] = a
        v = np.r_[1, a.richesse]
        annuel = 100 * (v[-1] ** (12 / len(z)) - 1)
        if k in BASE:
            assert abs(annuel - controles.at["EdR" if k == "G" else k, "rendement"]) < 0.000051
        synthese[k] = dict(titres_eff=(1/(w**2).sum(axis=1)).mean(), annuel=annuel, volatilite=vol(z),
                           repli=100 * (v / np.maximum.accumulate(v) - 1).min(),
                           crise=100 * ((1 + z[crise]).prod() - 1),
                           baisse=100 * np.sqrt(12 * np.minimum(z, 0).dot(np.minimum(z, 0)) / len(z)),
                           pire=100 * z.min(), finance60=(a.finance > 0.6).mean(),
                           t_G=nw(z - cas["G"][1]), t_ER=nw(z - cas["ER"][1]),
                           **a.drop(columns=["mois_rendement","net","richesse"]).mean().to_dict())
        if k not in BASE:
            continue
        for n in [12, 24, 36]:
            fenetres.append(dict(regle=k, n=n, **historique(brut, dates, w, n)))
        # Variance des contributions réalisées, poids variables et commissions exclues.
        cov = np.cov((w * y).T) * 12e4
        np.testing.assert_allclose(cov.sum(), vol((w * y).sum(1)) ** 2)
        risque[k] = dict(brut=vol((w * y).sum(1)), diagonale=cov.trace(),
                         hors_diagonale=cov.sum() - cov.trace(), vol_crise=vol(z[crise]),
                         vol_apres=vol(z[mois[1:] >= "2020-01"]), poids_STBC=100*w[mai, stbc],
                         mai=100*z[mai], sans_mai=vol(np.delete(z, mai)))
        if k in ("G", "E", "ER"):
            for cible in ("E", "G"):
                u = w.copy()
                for masque in (banque, ~banque):
                    ref = cas[cible][0][:, masque].sum(1)
                    u[:, masque] *= (ref / w[:, masque].sum(1))[:, None]
                np.testing.assert_allclose(u.sum(1), 1)
                risque[k]["finance_" + cible] = vol((u * y).sum(1))
    for nom in ("H_sect", "H_pays", "H_pib"):
        delta = mensuel["G"][nom] - mensuel["ER"][nom]
        print(nom, "G inférieur, supérieur à ER", (delta < -1e-8).sum(), (delta > 1e-8).sum(),
              "variation du HHI moyen (%)", 100 * delta.mean() / mensuel["ER"][nom].mean())
    ecarts = []
    rng = np.random.default_rng(32)
    idx = (rng.integers(len(dates), size=(10000, 12, 1)) + np.arange(12)) % len(dates)
    idx = idx.reshape(len(idx), -1)[:, :len(dates)]
    for p, q in [("E", "G"), ("ER", "G"), ("E", "Ed"), ("E", "ER"), ("Ed", "G")]:
        w, x, s, _ = cas[p]
        u, z, t, _ = cas[q]
        boot = (z[idx].std(1, ddof=1) - x[idx].std(1, ddof=1)) * 100 * np.sqrt(12)
        # Illustration à portefeuille moitié-moitié, hors coûts de réallocation entre règles.
        mix = (x + z) / 2
        print("50/50", p, q, "annuel, vol, titres effectifs",
              100 * (np.prod(1 + mix)**(12/len(mix)) - 1), vol(mix),
              (1/(((w+u)/2)**2).sum(1)).mean())
        ecarts.append([p, q, (s & t).sum(2).mean(), np.abs(w-u).sum(1).mean()/2,
                       np.corrcoef(x,z)[0,1], vol(z)-vol(x), *np.quantile(boot, [.025, .975])])
    resume = pd.DataFrame(synthese).T
    tables = {"synthese": resume, "chocs_pct": -30 * resume[FAMILLES + ["ci"]],
              "risque": pd.DataFrame(risque).T, "fenetres": pd.DataFrame(fenetres),
              "ecarts": pd.DataFrame(ecarts, columns="de vers communs capital correlation delta_vol bas haut".split())}
    for nom, table in tables.items():
        print(nom, table.round(5).to_string(), sep="\n")
    if dossier:
        dossier.mkdir(parents=True, exist_ok=True)
        tables["mensuel"] = pd.concat(mensuel, names=["regle", "decision"])
        tables["poids"] = pd.concat(poids).set_index("regle", append=True).rename_axis(["decision", "regle"])
        for nom, table in tables.items():
            table.to_csv(dossier / (nom + ".csv"), sep=";", decimal=",")
    return tables, mensuel


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, help="Dossier local des tableaux et poids de contrôle")
    calcul(parser.parse_args().csv)
