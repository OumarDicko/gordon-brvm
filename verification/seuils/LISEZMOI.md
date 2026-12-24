# Gordon à la BRVM · Variante des seuils, version 28

Le [papier](../../papier/Gordon_BRVM.pdf) conserve le classement comme règle principale. Le seuil porte sur le potentiel V/P − 1. Le portefeuille principal suit trois calendriers trimestriels décalés. La comparaison à fréquence égale oppose le seuil de 20 % au classement mensuel, soit 22,05 % contre 21,42 % après commissions.

- Sur les 60 entrées du principal, 20 sont surévaluées et 17 de celles-ci précèdent octobre 2017. Au seuil de 20 %, le portefeuille reste liquide pendant les 33 premiers mois consécutifs.
- Sur 2016–2019, le gain cumulé du seuil de 20 % passe de 27,87 % à 3,30 % sans Sucrivoire. La variante par lots sans rééquilibrage rapporte 16,35 % par an sur toute la période.
- La figure 4 compte 388 places à douze mois pour des titres non valorisés à la date du classement. La section 9 compte 371 places à un mois pour les titres effectivement détenus. Les ex æquo au dixième rang se partagent les places restantes.
- Pour le repère aléatoire mensuel, on conserve le nombre de positions et on tire parmi les rendements observés sur toute la cote. L’espérance vaut 385,42 places. En incluant les cours reconstitués de SEMC dans le dénominateur, elle vaut 384,25. La conclusion reste la même.
- Le suivi de fin 2019 au seuil de 10 % fige la composition des deux groupes pendant 24 mois, sans ventes, sans frais et dividendes réinvestis. Le groupe de comparaison inclut les 17 titres éligibles non détenus à cette date. On mesure le rendement médian des titres de chaque groupe. Il ne s’agit pas du rendement de la stratégie avec ses sorties.

## Historique des figures

| Figure v27 | Nouvelle figure | Lecture |
|---|---|---|
| 1 | 1 | Date de fin de fenêtre et sens de la corrélation |
| Ajout | 2 | Rang final du premier choix sur 131 classements |
| 2 | 3 | Choix de Gordon et hasard par année de départ |
| 3 | 4 | Groupe de tirage et décompte des 1 310 places |
| 4 | 5 | Fréquences et écarts en points |
| 5 | 6 | Placement de 100 F CFA sur une échelle linéaire |
| 6 | 7 | Baisse maximale sous zéro |
| 7 | 8 | Années d’avance ou de retard en points |
| 8 | 9 | Rendement et écart annuel avec l’univers |
| 9 | 10 | Même échelle sectorielle, zéro visible |
| Ajout | 11 | Rendement annuel complet et variation cumulée pendant la baisse |

Les figures des annexes séparées sont conservées. Le comparatif antérieur illustre la v27. La figure 11 de la v28 inclut également le classement mensuel. Les figures du papier sont régénérées par `papier/figures_lecture.py` après les scripts historiques.

## Reproduction

À la racine, lancer `python verification/seuils/calcul.py` avec pandas et numpy, puis suivre la compilation du README. Les entrées proviennent des dossiers `reproduction` et `contre_calcul`. Le script vérifie la trajectoire publiée du classement, les effectifs et la règle de sortie.
Le fichier eligible.json a été vérifié à partir des séances du parquet quotidien avec les commandes suivantes. Les 142 listes et leur ordre coïncident avec le calcul direct. Les résultats de la première commande vont dans le sous-dossier direct.

    python verification/seuils/calcul.py --direct
    python verification/seuils/complements_seuils.py
    python verification/seuils/rebond_2019.py
    python verification/complements_v28.py

## Résultats
Les fichiers CSV de résultats utilisent la virgule décimale. Les taux sont en fractions. Dans la colonne regle, 0.2 désigne un potentiel strictement supérieur à 20 % (valeur / cours − 1). Les simulations commencent fin janvier 2015. La dernière observation disponible est le 27 novembre 2026. Le mois de novembre est donc incomplet. Les fenêtres sont calculées sans relancer les portefeuilles. Les rendements de février à décembre 2015 couvrent onze mois.

- synthese.csv contient les résultats globaux et par période. Sélection principale avec frais de 0,0126 par sens. Rang utilise trois tranches trimestrielles décalées, dix titres par tranche, maintien dans les quinze premiers. Les seuils utilisent une tranche mensuelle de style strict. Les autres lignes sont des tests de sensibilité. Rotation annualisée égale à la moitié de la somme des changements absolus de poids des actions, mise en place comprise. Repli maximal calculé sur les clôtures de la fenêtre. Les deux dernières colonnes donnent les rendements mensuels moyens selon le signe du BRVM Composite.
- mensuel.csv présente les quatre simulations principales. Chaque ligne donne les poids et l'exposition au début du mois de rendement, la richesse à la fin. Cash non rémunéré. Rendements avec dividendes. Frais prélevés sur l'actif comme dans le papier. Ni impact de marché ni liquidation finale.
- parcours.csv suit les positions agrégées des quatre simulations principales. Les dates correspondent aux clôtures. Cours et valeurs en F CFA ajustés des opérations sur capital. Les champs finaux vides signalent une donnée absente. Le rendement brut par titre ignore les changements de poids et les commissions. Pour les seuils, une vente exige un potentiel nul ou négatif, même si la valeur a changé. Le franchissement de la cible initiale à la vente est une comparaison descriptive. Les entrées du classement réunissent les trois tranches.

## Allocation
En style strict, les positions encore sous-évaluées qui ne remplissent plus le seuil d’achat ou la liquidité gardent leur poids avant frais. En l’absence de valorisation, elles restent détenues. Le solde est réparti également entre les titres admissibles au-dessus du seuil, avec rééquilibrages partiels possibles. Seule la clôture complète correspond à une vente dans parcours.csv. Les tests en trois tranches appliquent la règle lors de chaque révision de tranche.
Le style égal rééquilibre tous les titres détenus. Le style plafond limite à 10 % les poids cibles rééquilibrés des titres achetables. Les autres positions peuvent dépasser 10 %. Les tests sans_SCRC et sans_SEMC excluent chacun une société. Le style lots utilise les seules liquidités pour les nouvelles lignes, dans la limite de 10 % du portefeuille par achat, sans rééquilibrage des lignes conservées avant frais. Les conventions de pondération sont des choix exploratoires.

## Limites
Pour SEMC, les rendements sont absents de juillet 2024 à janvier 2026. Le cours est maintenu à 700 F puis réévalué à 1 590 F en janvier 2026, sans rendement intermédiaire. Le test sans_SEMC permet de vérifier la sensibilité. Les dates et prix d’exécution sont théoriques. Les tests partagent le même historique et ne permettent pas d'identifier un seuil optimal.
