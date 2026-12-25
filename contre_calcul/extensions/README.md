# Tests complémentaires

`tests.py` réutilise les définitions de `../audit.py`. Il se lance depuis la racine du dépôt, après `audit.py` :

```
python contre_calcul/extensions/tests.py
```

- `fama_macbeth.csv` et `pentes.csv` : régressions mensuelles du rang futur sur le rang de Gordon, seul ou avec le bénéfice rapporté au cours et les autres parties du modèle. On fait la moyenne des coefficients de chaque mois, avec des statistiques t de Newey et West (onze retards, puis dix-huit en contrôle).
- `bootstrap.csv` : intervalles de l'écart de rendement annuel, par tirage de blocs de 6, 12, 18 et 24 mois (mêmes dates tirées pour les deux portefeuilles, 100 000 tirages par taille de bloc).
- `comparaisons.csv` et `rendements.csv` : portefeuilles dont la part distribuée est remplacée par 1 − g/ROE, comparés sur les mêmes titres.

Références : [Fama et MacBeth (1973)](https://doi.org/10.1086/260061), [Damodaran, croissance stable et distribution](https://pages.stern.nyu.edu/~adamodar/pdfiles/eqnotes/dcfstabl.pdf), [tirage par blocs circulaire](https://bashtage.github.io/arch/doc/bootstrap/timeseries-bootstraps.html).
