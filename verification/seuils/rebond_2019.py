"""Section 8. Portefeuilles figés fin 2019, dividendes réinvestis, sans frais."""
import json
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
positions = pd.read_csv(HERE / 'parcours.csv', sep=';', decimal=',')
returns = pd.read_csv(HERE.parents[1] / 'reproduction/moteur/rendements_mensuels.csv', index_col=0)
cut = '2019-12'
eligible = json.loads((HERE / 'eligible.json').read_text())[cut]
held = positions.loc[(positions.regle == '0.1') & (positions.achat <= cut)
                     & (positions.fin > cut)].set_index('titre', verify_integrity=True)
others = sorted(set(eligible) - set(held.index))

def cumulative(start, end, tickers):
    frame = returns.loc[start:end, tickers].iloc[1:]
    assert len(frame) == pd.Period(end).ordinal - pd.Period(start).ordinal
    assert frame.notna().all().all()
    return (1 + frame).prod() - 1

initial = pd.Series({t: cumulative(m, cut, [t])[t] for t, m in held.achat.items()})
losers = initial[initial < 0].index
after = cumulative(cut, '2021-12', list(losers) + others)
median = after[others].median()
print('Détenus, en perte, autres, au-dessus de la médiane')
print(len(held), len(losers), len(others), (after[losers] > median).sum())
print('Médianes sur deux ans', after[losers].median(), median)
print(pd.DataFrame({'depuis_achat': initial, '2020_2021': after[losers]}))
