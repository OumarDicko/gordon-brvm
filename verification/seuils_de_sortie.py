import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from base import *
fr = lambda x: f"{100*x:.2f}"
u = simulate("univers")
print("1. Seuils de sortie (rendement net, avance, t3)")
SE = []
for k in [10, 12, 15, 20]:
    p = simulate_k("principal", k)
    a = pair(p, u); print("  rang", k, fr(a[0]), fr(a[2]), round(a[3], 2)); SE.append(dict(rang=k, rendement=a[0], ecart=a[2], t3=a[3]))
pd.DataFrame(SE).to_csv("verification/seuils_sortie.csv", index=False)   # lu par papier/figures_annexes.py (20/12/2026)
# 3. titres communs Gordon / bénéfice sur cours
G2 = G.copy(); G2["EP"] = G2.eps / G2.cours
Lep = rankings(G2.pivot(index="m", columns="ticker", values="EP").reindex(index=S.index, columns=names))
_, sg, _ = simulate("principal", detail=True); _, se, _ = simulate("principal", orders=Lep, detail=True)
com = ((sg > 0) & (se > 0)).sum(axis=2)  # tranches x mois
wg = sg.sum(0); we = se.sum(0)
wg = wg / wg.sum(1, keepdims=True); we = we / we.sum(1, keepdims=True)
print("3. Titres communs moyen par tranche", round(com.mean(), 2), "min", com.min(), "max", com.max(), "| capital à déplacer", fr(0.5 * np.abs(wg - we).sum(1).mean()), "| mois", wg.shape[0])
# 10. tirages
t = pd.read_csv("contre_calcul/tirages.csv", index_col=0)
print("10. Tirages colonnes", list(t.columns), len(t))
