"""Figures des sections 6 et 8. Lancer avec python papier/figures_banques_et_marge.py."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "verification"))
from poids_banques import calcul

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "pdf.fonttype": 42, "axes.spines.top": False,
                     "axes.spines.left": False, "axes.spines.right": False,
                     "axes.spines.bottom": False, "ytick.major.size": 0,
                     "xtick.major.size": 0, "text.color": ".08"})


def fr(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",")


def export(fig, nom):
    fig.savefig(ROOT / "papier/fig" / (nom + ".pdf"), metadata={"CreationDate": None})
    plt.close(fig)


def barres(nom, titre, labels, nombres, valeurs, hauteur, gauche, couleurs, gras):
    fig = plt.figure(figsize=(7.5, hauteur))
    fig.text(.008, 1-.18/hauteur, titre, fontsize=11.5, weight="bold")
    ax = fig.add_axes([gauche, .02/hauteur, .99-gauche, 1-.32/hauteur])
    ax.barh(range(len(labels)), nombres, height=.56, color=couleurs)
    ax.set_ylim(len(labels)-.47, -.53)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_xticks([])
    ax.axvline(0, lw=.55, color=".25")
    ax.set_xlim(0, max(nombres)*1.31)
    for j, val in enumerate(valeurs):
        style = "bold" if j == gras else "normal"
        ax.get_yticklabels()[j].set_weight(style)
        ax.text(nombres[j]+max(nombres)*.027, j, val, va="center", weight=style)
    export(fig, nom)


def seuils(nom):
    return pd.read_csv(ROOT / "verification/seuils" / (nom + ".csv"), sep=";", decimal=",")


banques = calcul().mean() * 100
barres("banques", "La distribution réduit le poids des banques, le risque l’augmente",
       ["Bénéfice / cours", "Avec la distribution", "Avec le risque", "Gordon complet", "Univers éligible"],
       banques.to_numpy(), [fr(x)+" %" for x in banques], 1.64, .265,
       [".48", ".48", ".48", ".08", ".73"], 3)

p = seuils("parcours")
p = p[p.regle == "0.1"]
n = [sum(p.comparaison_achat == s) for s in ["Cible initiale atteinte à la vente",
     "Cours en hausse sous la cible initiale", "Cours stable ou en baisse", "Hors calcul"]]
assert n[-1] == (p.motif == "En cours").sum() and sum(n) == len(p)
barres("achats", f"Marge de 10 %. Sur {len(p)} achats, {n[0]} ont atteint la valeur estimée à l’achat",
       ["Vendu à cette valeur ou au-dessus", "Vendu en hausse, sous cette valeur",
        "Vendu à un cours stable ou en baisse", "Encore détenu"],
       n, [str(i) for i in n], 1.40, .507, [".14", ".42", ".42", ".72"], 0)

h = seuils("mensuel").pivot(index="mois", columns="regle", values="richesse")
w = pd.read_csv(ROOT / "contre_calcul/richesse.csv", index_col=0)
assert np.allclose(w.principal.iloc[1:], h.Rang)
fig = plt.figure(figsize=(7.5, 2.63))
fig.text(.008, .922, "Avec une marge de 10 %, 100 F deviennent " + fr(100*h["0.1"].iloc[-1]) + " F",
         weight="bold", fontsize=11.7)
ax = fig.add_axes([.084, .15, .647, .705])
ax.set_xlim(0, len(w)-1)
ax.set_ylim(0, 1320)
ax.set_yticks([0, 300, 600, 900, 1200], ["0", "300", "600", "900", "1 200 F"])
ax.grid(axis="y", color=".87", lw=.65)
ax.set_axisbelow(True)
ax.set_xticks([0, 36, 72, 108, 142], ["Janv. 2015", "2018", "2021", "2024", "Nov. 2026"])
ax.tick_params(axis="x", pad=9)
for k, label, color, style, lw, y in [
    ("univers", "Univers", ".67", "-", 1.4, 378),
    ("Rang", "Principal", ".32", (0,(4,2)), 1.25, 870),
    ("0.2", "Marge 20 %", ".46", (0,(1.2,1.35)), 1.6, 1105),
    ("0.1", "Marge 10 %", ".05", "-", 1.7, 624)]:
    courbe = 100 * (w.univers.to_numpy() if k == "univers" else np.r_[1, h[k]])
    ax.plot(courbe, color=color, ls=style, lw=lw)
    ax.plot([142, 146, 150], [courbe[-1], y, y], color=color, lw=.85, clip_on=False)
    ax.text(151, y, label, va="center", size=9.1, weight="bold" if k=="0.1" else "normal")
    ax.text(199, y, fr(courbe[-1])+" F", va="center", ha="right", size=9.1,
            weight="bold" if k=="0.1" else "normal")
export(fig, "marges")
