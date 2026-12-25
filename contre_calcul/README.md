# Contre-calcul indépendant

Ce dossier refait les portefeuilles du papier avec un code séparé de `calculs_papier/`, à partir des cours, des dividendes et des valorisations mensuelles du dépôt.

- `audit.py` reconstruit les rendements mensuels, les six courbes de richesse et les comparaisons, puis vérifie qu'elles sont égales à celles de `calculs_papier/` à 10⁻¹⁰ près.
- `extensions/tests.py` ajoute des tests complémentaires (rééchantillonnage, pentes).
- `preparer.py` n'est pas nécessaire pour refaire le papier : il télécharge les cours depuis Hugging Face quand le fichier du dépôt manque.

Les fichiers `.csv` et `.json` sont les sorties de ces scripts, sauf mention contraire dans leur nom. `../verification/LISEZMOI.md` dit quel fichier donne quel chiffre du papier.

Depuis la racine du dépôt :

```
python contre_calcul/audit.py
python contre_calcul/extensions/tests.py
```
