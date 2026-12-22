"""Référence « toute la cote » : équipondéré de toutes les actions cotées et échangées, même calcul que l'univers."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from base import *
import base as B
Ra = monthly(rep / "moteur/rendements_mensuels.csv")
toutes = Ra.columns
ses = (X[X.volume.fillna(0) > 0].groupby(["m", "symbole"]).size().unstack()
       .reindex(index=S.index, columns=toutes).fillna(0))
def univers_de(cols, exige_valeur):
    ordres = []
    for m in dates:
        ok = ses.loc[m, cols] >= 5   # échangé au moins 5 séances : même règle que l'univers (21/12/2026 : sans le filtre ajouté du rendement du mois)
        if exige_valeur: ok &= S.loc[m].reindex(cols).notna()
        ordres.append(np.flatnonzero(ok.to_numpy()))
    rr = Ra.loc[dates + 1][cols].to_numpy()
    old = B.env["names"]; B.env["names"] = cols
    try: w = B.env["simulate"]("univers", orders=ordres, rr=rr)
    finally: B.env["names"] = old
    return w, ordres
# contrôle : sur les sociétés valorisées, on doit retrouver l'univers du papier
w_v, o_v = univers_de(names, True)
print("contrôle univers DDM", fr := f"{100*stats(w_v)[0]:.2f}", "| papier", f"{100*stats(simulate('univers'))[0]:.2f}")
w_c, o_c = univers_de(toutes, False)
p = simulate('principal'); s = simulate('strict')
print("titres par mois : DDM", round(np.mean([len(o) for o in o_v]), 1), "| cote", round(np.mean([len(o) for o in o_c]), 1))
for nom, w in [("principal", p), ("strict", s), ("univers DDM", w_v)]:
    x = returns(w) - returns(w_c)
    print(f"{nom:12s} {100*stats(w)[0]:.2f} contre cote {100*stats(w_c)[0]:.2f} : {100*(stats(w)[0]-stats(w_c)[0]):+.2f} points, t (NW 3) {nw(x,3):.2f}")
print("volatilité cote", f"{100*stats(w_c)[1]:.2f}", "| pire baisse", f"{100*stats(w_c)[2]:.2f}")
# qui fait la différence : titres de la cote jamais valorisés, ou peu valorisés
hors = [t for t in toutes if t not in names]
print("jamais valorisés :", hors)
part = pd.Series({t: np.mean([toutes.get_loc(t) in o for o in o_c]) for t in toutes})
mv = pd.Series({t: np.mean([S.loc[m].get(t, np.nan) == S.loc[m].get(t, np.nan) for m in dates]) for t in toutes})
an = (1 + Ra.loc[dates + 1]).prod() ** (12 / len(dates)) - 1
d = pd.DataFrame({'présent_cote': part, 'valorisé': mv, 'rend_annuel': an}).round(3)
print(d[d.présent_cote - d.valorisé > 0.3].sort_values('rend_annuel').to_string())
z = Ra.loc[dates + 1].stack(); print("mois > +60 % :", z[z > 0.6].round(2).to_dict())

pd.DataFrame([stats(w_c)], columns=['net','volatilite','perte_max']).to_csv('verification/cote_liquide.csv',index=False,float_format='%.10f')
