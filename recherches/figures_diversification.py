"""Quatre figures de la section 12, calculées directement sur la v28."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
from diversification import calcul, BASE

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5,
                     "svg.fonttype": "none", "svg.hashsalt": "gordon-v28-div",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "ytick.major.size": 0})
out = Path(__file__).resolve().parent
tables, mois = calcul()
r = tables["risque"]
s = tables["synthese"]
noms = ["Bénéfice / cours", "Avec distribution", "Avec risque", "Gordon complet"]


def fmt(x):
    return f"{x:.2f} %".replace(".", ",").replace("-", "−")


def finish(fig, name):
    fig.savefig(out / (name + ".svg"), bbox_inches="tight", pad_inches=.17,
                metadata={"Date": None}, facecolor="white")
    plt.close(fig)


def bar(ax, values, title, labels, limits, colors):
    ax.set_title(title, loc="left", weight="bold", pad=12, size=11)
    ax.barh(range(len(values)), values, color=colors, height=.55)
    ax.set_yticks(range(len(values)), labels)
    ax.invert_yaxis()
    ax.set_xlim(*limits)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.axvline(0, color="black", lw=.65)
    for i, v in enumerate(values):
        side = 1 if v > 0 else -1
        ax.text(v + side * .017 * (limits[1]-limits[0]), i, fmt(v),
                va="center", ha="left" if side == 1 else "right")


fig, axes = plt.subplots(2, 1, figsize=(10.7, 5.1), sharex=True)
for ax, metric, titre in zip(axes, ["H_sect", "H_pays"], ["Familles d’activité", "Pays de rattachement"]):
    delta = mois["G"][metric] - mois["ER"][metric]
    ax.bar(range(len(delta)), delta, width=.94, color=".22")
    ax.axhline(0, color="black", lw=.8)
    ax.set_ylim(-.55, .55)
    ax.set_yticks([-.4, -.2, 0, .2, .4])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.1f}".replace(".", ",")))
    ax.grid(axis="y", color=".87")
    ax.set_axisbelow(True)
    ax.set_title(titre, loc="left", weight="bold", size=12)
    ax.set_ylabel("Écart de HHI")
    ax.text(1, 1.03, f"Concentration accrue pendant {(delta>1e-8).sum()} mois sur {len(delta)}",
            ha="right", va="bottom", transform=ax.transAxes)
    assert delta.abs().max() < .55
axes[1].set_xticks(range(0, 142, 12), range(2015, 2027))
axes[1].set_xlim(-.6, 141.6)
axes[1].set_xlabel("Mois du classement   ·   Gordon complet moins la variante sans distribution")
fig.subplots_adjust(hspace=.44)
finish(fig, "div_concentration")

fig, axes = plt.subplots(1, 2, figsize=(10.6, 3))
for ax, col, titre in zip(axes, ["ER", "G"], ["Sans distribution (ER)", "Gordon complet"]):
    bar(ax, tables["chocs_pct"].loc[col].values, titre,
        ["Agro-industrie", "Banques et finance", "Industrie et services",
         "Énergie, télécoms et eau", "Côte d’Ivoire"] if ax == axes[0] else [""]*5,
        (-31, 0), [".27"]*4 + [".54"])
fig.suptitle("Perte moyenne si un seul groupe recule de 30 %", weight="bold", y=1.1)
finish(fig, "div_chocs")

fig, axes = plt.subplots(1, 2, figsize=(10.6, 3))
for ax, values, title in zip(axes, [s.loc[BASE, "volatilite"], r.sans_mai],
                              ["Tous les mois", "En retirant mai 2021"]):
    bar(ax, values.to_numpy(), title, noms if ax == axes[0] else [""]*4,
        (0, 31), [".52", ".52", ".52", ".12"])
fig.suptitle("Volatilité annualisée des rendements mensuels nets", weight="bold", y=1.1)
finish(fig, "div_mai")

fig, axes = plt.subplots(1, 2, figsize=(10.9, 4.1))
ordre = ["ER", "7", "6", "5", "4", "3", "repere", "G"]
labels = ["Sans plafond (ER)"] + [f"Maximum {i} sur 10" for i in range(7, 2, -1)]
labels += ["Quotas de Gordon (ER)", "Gordon complet"]
for ax, col, title, lim in zip(axes, ["annuel", "crise"],
                               ["Par an de 2015 à 2026", "Cumul de 2016 à 2019"],
                               [(0, 33), (-61, 0)]):
    bar(ax, s.loc[ordre, col].values, title, labels if ax == axes[0] else [""]*8,
        lim, [".23"] + [".55"]*5 + [".23", ".06"])
fig.suptitle("Rendements nets selon le nombre de titres autorisés par famille", weight="bold", y=1.04)
finish(fig, "div_plafonds")
