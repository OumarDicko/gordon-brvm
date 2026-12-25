# Données d'entrée du moteur

Ce dossier contient tout ce que les scripts de `calculs_papier/` et `moteur_papier/` lisent.

## Lancer les scripts

Les chemins sont relatifs à la racine du dépôt (le dossier qui contient `brvm_ddm/`). Chaque script la retrouve tout seul à partir de son propre emplacement. Pour la forcer, il suffit de définir la variable d'environnement `BRVM_DDM` (par exemple `export BRVM_DDM=/chemin/vers/gordon-brvm`).

Les scripts écrivent leurs sorties dans le dossier courant. Il faut donc les lancer depuis `calculs_papier/` pour retrouver les fichiers du papier.

## Modèle principal : commande vérifiée

Depuis un dossier quelconque :

```
python moteur_papier/lancer_base.py gordon_dernier_benef_courant '{"gordon": true, "benef": "dernier", "rn_courant": true, "sans_cp_nb": true, "sans_croissance": true}'
```

Durée : environ 3 minutes. Relancée le 21/12/2026, la commande redonne les 4 684 valorisations de `reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv` à l'identique (0 différence).

Les commandes des autres versions du modèle sont dans le `README.md` à la racine.

## Contenu

- `moteur/` contient :
  - `rendements_mensuels.pkl`, et sa copie `rendements_mensuels.csv` : le rendement total mensuel (cours ajusté plus dividende détaché), produit par `rendements.py` ;
  - `rendements_decales.pkl`, produit par `decalage.py` ;
  - `moteur.py` et `decomposition.py` ;
  - `variantes_base/` : les valorisations mensuelles de chaque variante.
- `hf_prix/data/boc_actions.parquet` : les cours des bulletins officiels de la cote (base brvm-prix-historiques).
- `hf_div/frac/ajustements.csv` : les fractionnements.
- `hf_div_corr/dividendes.csv` : les dividendes.
- `evenements_capital/` : les autres opérations sur le capital.
- `beta/` contient :
  - `commun.py` ;
  - `beta_final_mensuel.csv` : les bêtas ;
  - `brvm_composite_mensuel.csv` : l'indice BRVM Composite.
- `macro/macro_mensuel.csv` : le taux sans risque (BCE AAA 10 ans), l'ERP et les primes pays (CRP) de Damodaran par édition.
- `pond_pays/` : les pondérations par le PIB des groupes multi-pays.
- `damo/` : les fichiers betaGlobal de Damodaran, une édition par année.
- `pubdates/` : les dates de publication.
- Les comptes viennent de la base harmonisée des états financiers de l'auteur ; la partie lue par le papier est dans `donnees/donnees_papier.xlsx`.
- `payout/` : des compléments de résultat net.
- Le nombre d'actions, le pays, le secteur de Damodaran et la catégorie banque viennent de `brvm_ddm/references.py` ; la part du groupe de Sonatel, Oragroup et ETI des feuilles `part_groupe_*` de `donnees/donnees_papier.xlsx`, avec la source de chaque chiffre.
- Dans `calculs_papier/` ont été ajoutés :
  - `richesse_v8.pkl`, et sa copie `richesse_v8.csv` ;
  - `tirages_1000.npy` ;
  - `chiffres_v8b.json` ;
  - `etage3b_trimestres.csv`.

Les comptes par document lus par le modèle sont dans la feuille `comptes_par_document` de `donnees/donnees_papier.xlsx`. Chaque montant y a son document et son emplacement : page et coordonnées.

## Ce qui manque

- `hf_prix/data/boc_indices.parquet` n'est pas dans le dépôt : l'étape 7 de `calc_v8.py` l'ignore (bloc `try`). L'indice utilisé par le papier est `beta/brvm_composite_mensuel.csv`.
- `outils/reconstituer_totaux.py`, `outils/regroupements_totaux.py` et `moteur_papier/dividende_eco.py` lisent des fichiers temporaires (`/tmp/propre`, `/tmp/appl`, `/tmp/fond.pkl`) liés à la construction de la base. Ils ne servent pas aux chiffres du papier, sauf `dividende_eco.py`, dont la sortie est versionnée (`moteur_papier/dividende_eco.xlsx`).

## À savoir en réutilisant les fichiers

- `etage3b.py` : les titres qui ne sont plus valorisables en fin de trimestre sortent du calcul.
- `richesse_v8.csv` commence fin février 2015, sans la valeur de départ 1 de fin janvier. Un `pct_change()` seul perd donc le premier mois ; les t du papier le comptent.
