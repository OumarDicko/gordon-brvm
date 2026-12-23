# Gordon BRVM • Étude exploratoire des seuils
Dépôt OumarDicko/gordon-brvm, e6ed4c39731c53f81bfa596d3c8d3c99b3e789ba. Modèle principal à distribution historique. Aucun changement du dépôt.

## Points à vérifier pour la revue

L'article reste à 13 pages. Voir la [comparaison côte à côte](../../papier/Comparaison_figures.pdf) et la [version à relire](../../papier/Gordon_BRVM.pdf). La base de comparaison est la v27 au commit e6ed4c39731c53f81bfa596d3c8d3c99b3e789ba. Le classement garde son rôle de test principal. La variante de la section 8 utilise la distribution historique du papier. Les seuils mesurent le potentiel V/P − 1.

1. Refaire les listes à partir des séances réelles avec l'option `--direct`, comparer les entrées et les courbes au calcul livré. Vérifier les 20 entrées surévaluées sur 61 entrées agrégées et les 33 mois liquides au seuil de 20 %.
2. Revoir le choix de conserver une position en l’absence de valeur calculable, notamment SEMC, ainsi que les frais des ajustements partiels. Tester la liquidité des sorties. Le calendrier mensuel diffère du portefeuille de référence. À fréquence mensuelle aussi, le classement rapporte 20,77 % par an.
3. Vérifier la dépendance à Sucrivoire de 2016 à 2019, la concentration et les 18,35 % du scénario sans rééquilibrage. L'effet d'une règle choisie après examen de l'historique reste exploratoire.
4. Ne pas confondre les 394 places à douze mois en figure 4 et les 379 places à un mois de la section 9. Dans `gagnants_mensuels.csv`, chaque ligne rapproche la décision de fin de mois et le rendement du mois suivant. Les positions sont agrégées sur les trois tranches du portefeuille principal. Les ex æquo se partagent les places restantes au dixième rang. Les rendements mensuels utilisent les colonnes du fichier des rendements du papier, après le raccord SEMC. Les calculs à douze mois restent ceux de la v27.

## Remplacements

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

Les figures des annexes séparées sont conservées. Le comparatif est une photographie de cette révision. Les figures du papier sont régénérées par `papier/figures_lecture.py` après les scripts historiques.

## Reproduction

À la racine, lancer `python verification/seuils/calcul.py` avec pandas et numpy, puis suivre la compilation du README. Les entrées proviennent des dossiers `reproduction` et `contre_calcul`. Le script vérifie la trajectoire publiée du classement, les effectifs et la règle de sortie.
Le fichier `eligible.json` reconstitue les classements admissibles à partir des agrégats publiés. La trajectoire principale est reproduite à moins de 10⁻¹⁰ près, ce qui ne garantit pas l'unicité des listes. Pour le contrôle indépendant, lancer `python verification/seuils/calcul.py --direct` avec pyarrow et le parquet quotidien du dépôt. Les résultats sont écrits dans le sous-dossier direct. Cette option n'a pas pu être exécutée dans l'environnement de préparation.

## Résultats
Les fichiers CSV de résultats utilisent la virgule décimale. Les taux sont en fractions. Dans la colonne regle, 0.2 désigne un potentiel strictement supérieur à 20 % (valeur / cours − 1). Les simulations commencent fin janvier 2015. La dernière observation disponible est le 25 novembre 2026. Le mois de novembre est donc incomplet. Les fenêtres sont calculées sans relancer les portefeuilles. Les rendements de février à décembre 2015 couvrent onze mois.

- synthese.csv contient les résultats globaux et par période. Sélection principale avec frais de 0,0126 par sens. Rang utilise trois tranches trimestrielles décalées, dix titres par tranche, maintien dans les quinze premiers. Les seuils utilisent une tranche mensuelle de style strict. Les autres lignes sont des tests de sensibilité. Rotation annualisée égale à la moitié de la somme des changements absolus de poids des actions, mise en place comprise. Repli maximal calculé sur les clôtures de la fenêtre. Les deux dernières colonnes donnent les rendements mensuels moyens selon le signe du BRVM Composite.
- mensuel.csv présente les quatre simulations principales. Chaque ligne donne les poids et l'exposition au début du mois de rendement, la richesse à la fin. Cash non rémunéré. Rendements avec dividendes. Frais prélevés sur l'actif comme dans le papier. Ni impact de marché ni liquidation finale.
- parcours.csv suit les positions agrégées des quatre simulations principales. Les dates correspondent aux clôtures. Cours et valeurs en F CFA ajustés des opérations sur capital. Les champs finaux vides signalent une donnée absente. Le rendement brut par titre ignore les changements de poids et les commissions. Pour les seuils, une vente exige un potentiel nul ou négatif, même si la valeur a changé. Le franchissement de la cible initiale à la vente est une comparaison descriptive. Les entrées du classement réunissent les trois tranches.

## Allocation
En style strict, les positions encore sous-évaluées qui ne remplissent plus le seuil d’achat ou la liquidité gardent leur poids avant frais. En l’absence de valorisation, elles restent détenues. Le solde est réparti également entre les titres admissibles au-dessus du seuil, avec rééquilibrages partiels possibles. Seule la clôture complète correspond à une vente dans parcours.csv. Les tests en trois tranches appliquent la règle lors de chaque révision de tranche.
Le style égal rééquilibre tous les titres détenus. Le style plafond limite à 10 % les poids cibles rééquilibrés des titres achetables. Les autres positions peuvent dépasser 10 %. Les tests sans_SCRC et sans_SEMC excluent chacun une société. Le style lots utilise les seules liquidités pour les nouvelles lignes, dans la limite de 10 % du portefeuille par achat, sans rééquilibrage des lignes conservées avant frais. Les conventions de pondération sont des choix exploratoires.

## Limites
Pour SEMC, les rendements sont absents de juillet 2024 à janvier 2026. Le cours est maintenu à 700 F puis réévalué à 1 590 F en janvier 2026, sans rendement intermédiaire. Le test sans_SEMC permet de vérifier la sensibilité. Les dates et prix d’exécution sont théoriques. Les tests partagent le même historique et ne permettent pas d'identifier un seuil optimal.
