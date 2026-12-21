"""Préparer les cours de la v10 sans écraser une base locale différente."""

from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
import pandas as pd

folder = Path(__file__).resolve().parent
path = folder / "cours_complets.parquet"
url = "https://huggingface.co/datasets/OumarDicko/brvm-prix-historiques/resolve/83708d238c4b719d261f7f7b6b9072290d3aa7bf/data/boc_actions.parquet"
data = path.read_bytes() if path.exists() else urlopen(url, timeout=150).read()
if (
    sha256(data).hexdigest()
    != "c74759409558dd21c01bcddf2e593072b178a14c14d0037ddb233cbfadcd4d0d"
):
    raise ValueError("Version des cours différente de la source de contrôle")
if not path.exists():
    path.write_bytes(data)
df = pd.read_parquet(path)
df = df[pd.to_datetime(df.date) <= "2026-11-27"]
target = folder.parent / "reproduction/hf_prix/data/boc_actions.parquet"
target.parent.mkdir(exist_ok=True, parents=True)
if target.exists():
    pd.testing.assert_frame_equal(df, pd.read_parquet(target))
else:
    df.to_parquet(target)
print("Cours du moteur arrêtés au 27 novembre 2026")
