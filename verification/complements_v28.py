"""Compléments de lecture des sections 4 et 7. Lancer à la racine."""
import numpy as np
import pandas as pd

g = pd.read_csv("reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv").dropna(subset=["potentiel"])
r = pd.read_csv("reproduction/moteur/rendements_mensuels.csv", index_col=0)
y = (1+r).rolling(12).apply(np.prod, raw=True).shift(-12)-1
families = pd.read_csv("calculs_papier/familles_v8.csv", index_col=0).iloc[:, 0]
g["famille"] = g.ticker.map(families)
g["bp"] = g.eps / g.cours

def ranks(family, key):
    s = g[g.famille.str.startswith(family)].pivot(index="mois", columns="ticker", values=key)
    target = y.reindex_like(s).where(s.notna())
    forecast = s.where(target.notna())
    return forecast.rank(axis=1).corrwith(target.rank(axis=1), axis=1)[target.count(axis=1)>=4]

def paired(x):
    x = x.dropna()
    u = (x-x.mean()).to_numpy()
    v = u @ u + 2*sum((1-j/12)*(u[j:] @ u[:-j]) for j in range(1,12))
    print(len(x), x.mean(), x.sum()/np.sqrt(v))

paired(ranks("industrie","potentiel") - ranks("banques","potentiel"))
paired(ranks("énergie","potentiel") - ranks("énergie","bp"))
print(g.merge(pd.read_csv("reproduction/beta/beta_final_mensuel.csv"),on=["ticker","mois"]).groupby("source_beta").size()/len(g))
print(g.groupby("ticker").size().to_dict())

# Section 9. Même nombre de lignes, choix uniforme parmi les rendements
# disponibles ce mois-là dans la série brute. Distinguer le raccord SEMC.
s = pd.read_csv("verification/seuils/mensuel.csv", sep=";", decimal=",", index_col=0)
n = s.loc[s.regle == "Rang", "titres"]
obs = r.loc[n.index].copy()
print("Places attendues, cours observés", (10*n/obs.count(axis=1)).sum())
obs.loc["2024-07":"2026-01", "SEMC"] = 0
print("Places attendues, avec raccord SEMC", (10*n/obs.count(axis=1)).sum())
banks = pd.read_excel("moteur_papier/dividende_eco.xlsx", sheet_name="banques_fonds_propres")
print("Moyennes des médianes annuelles", banks[["payout_fp_eleves","payout_fp_faibles"]].mean())
