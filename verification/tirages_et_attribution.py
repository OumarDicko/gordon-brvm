import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from base import *
fr = lambda x: f"{100*x:.2f}"
t = pd.read_csv("contre_calcul/tirages.csv", index_col=0)
h = t.iloc[:1000].astype(float); top = t.iloc[1000:]
print("10. Tirages : percentiles 5/50/95")
for c in h.columns: print("  ", c, [fr(h[c].quantile(q)) if c!='ratio' else round(h[c].quantile(q),2) for q in [.05,.5,.95]])
for nm, row in top.iterrows():
    row = row.astype(float)
    b = [(h.rendement < row.rendement).mean(), (h.volatilite > row.volatilite).mean(), (h.ratio < row.ratio).mean(), (h.perte_max < row.perte_max).mean()]
    both = ((h.rendement < row.rendement) & (h.ratio < row.ratio)).sum()
    print("  ", nm, fr(row.rendement), fr(row.volatilite), round(row.ratio, 2), fr(row.perte_max), "battus %", [fr(x) for x in b], "deux critères", both, "vol plus forte", int((h.volatilite > row.volatilite).sum()))
# 4. attribution avant frais
pp, sp, _ = simulate("principal", fee=0.0, detail=True); pu, su, _ = simulate("univers", fee=0.0, detail=True)
wp = sp.sum(0); wu = su.sum(0)
wp = wp / wp.sum(1, keepdims=True); wu = wu / wu.sum(1, keepdims=True)
z = np.nan_to_num(r[: wp.shape[0]])
F = np.unique(fam); A = np.zeros(len(wp)); Sel = np.zeros(len(wp)); byf = {f: np.zeros(len(wp)) for f in F}
p = (wp * z).sum(1); u = (wu * z).sum(1)
for f in F:
    m = fam == f
    Wp, Wu = wp[:, m].sum(1), wu[:, m].sum(1)
    Rp = np.where(Wp > 0, (wp[:, m] * z[:, m]).sum(1) / np.where(Wp > 0, Wp, 1), 0)
    Ru = np.where(Wu > 0, (wu[:, m] * z[:, m]).sum(1) / np.where(Wu > 0, Wu, 1), 0)
    a = (Wp - Wu) * Ru; s = Wp * (Rp - Ru); A += a; Sel += s; byf[f] = a + s
k = np.where(np.isclose(p, u), 1 / (1 + p), (np.log1p(p) - np.log1p(u)) / np.where(np.isclose(p, u), 1, p - u))
wpath = pp.mean(0); upath = pu.mean(0)
gap = stats(wpath)[0] - stats(upath)[0]
tot = (k * (A + Sel)).sum(); c = gap / tot
print("4. Attribution : écart brut", fr(gap), "| poids", fr(c * (k * A).sum()), "| titres", fr(c * (k * Sel).sum()), "|", {f: fr(c * (k * byf[f]).sum()) for f in F})
print("   contrôle somme mensuelle vs p-u", float(np.abs(A + Sel - (p - u)).max()))
# variante Brinson-Fachler : effet de poids mesuré par rapport au rendement total de l'univers
byf2 = {}
for f in F:
    m = fam == f
    Wp, Wu = wp[:, m].sum(1), wu[:, m].sum(1)
    Rp = np.where(Wp > 0, (wp[:, m] * z[:, m]).sum(1) / np.where(Wp > 0, Wp, 1), 0)
    Ru = np.where(Wu > 0, (wu[:, m] * z[:, m]).sum(1) / np.where(Wu > 0, Wu, 1), 0)
    byf2[f] = ((Wp - Wu) * (Ru - u), Wp * (Rp - Ru))
print("   Brinson-Fachler par famille (poids, titres, total):", {f: (fr(c*(k*a).sum()), fr(c*(k*s).sum()), fr(c*(k*(a+s)).sum())) for f,(a,s) in byf2.items()})
print("   Brinson simple par famille (poids, titres):", {f: (fr(c*(k*((wp[:,fam==f].sum(1)-wu[:,fam==f].sum(1))*np.where(wu[:,fam==f].sum(1)>0,(wu[:,fam==f]*z[:,fam==f]).sum(1)/np.where(wu[:,fam==f].sum(1)>0,wu[:,fam==f].sum(1),1),0))).sum())) for f in F})
