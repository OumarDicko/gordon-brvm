"""Charge les définitions vérifiées du contre-calcul (contre_calcul/audit.py) sans lancer ses exports."""
from pathlib import Path
import numpy as np, pandas as pd
src = Path(__file__).resolve().parent.parent / "contre_calcul" / "audit.py"
text = src.read_text(); marker = "kinds = ["
env = {"__file__": str(src)}
exec(compile(text.split(marker)[0], str(src), "exec"), env)
globals().update({k: v for k, v in env.items() if not k.startswith("__")})

def simulate_k(kind, k=15, orders=None, rr=None, fee=0.0126, detail=False):
    """Même calcul que simulate, avec le dernier rang conservé k comme paramètre."""
    orders = L if orders is None else orders
    def sel(el, held):
        keep = el[:k][np.isin(el[:k], held)][:10]
        return np.r_[keep, el[~np.isin(el, keep)][: 10 - len(keep)]]
    old = env["select"]; env["select"] = sel
    try:
        return env["simulate"](kind, orders=orders, rr=r if rr is None else rr, fee=fee, detail=detail)
    finally:
        env["select"] = old
