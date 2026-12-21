"""Rééquilibrages où le titre classé premier n'est pas acheté parce que les dix titres détenus sont encore dans les quinze premiers."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
from outils_calcul import charger
import numpy as np
e = charger(); L, dates, r, names, select = e["L"], e["dates"], e["r"], e["names"], e["select"]
n = 0; cas = []
for cal in range(3):
    held = []
    for i, m in enumerate(dates[: len(r)]):
        if not i or m.month % 3 == cal:
            el = L[i]; held = select(el, held); n += 1
            if el[0] not in held: cas.append((str(m)[:7], names[el[0]]))
print(f"premier non acheté : {len(cas)} rééquilibrages sur {n}"); print(sorted(cas))
