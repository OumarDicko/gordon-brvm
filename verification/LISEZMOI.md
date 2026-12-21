# D'où vient chaque chiffre du papier

Tous les chiffres viennent des fichiers du dépôt, base des états financiers **b419** (20/12/2026). Aucun script du papier ne lit de fichier hors du dépôt. Lancer les scripts depuis la racine du dépôt, dans cet ordre :

```
python reproduction/beta/beta.py          # bêtas mensuels (dette et cours connus à la fin du mois)
python moteur_papier/lancer_base.py gordon_dernier_benef_courant '{"gordon": true, "benef": "dernier", "rn_courant": true, "sans_cp_nb": true, "sans_croissance": true}'
python moteur_papier/lancer_base.py gordon_payout_un        '{"gordon": true, "benef": "dernier", "rn_courant": true, "sans_cp_nb": true, "sans_croissance": true, "payout_un": true}'
python moteur_papier/lancer_base.py gordon_payout_un_tous   '{"gordon": true, "benef": "dernier", "rn_courant": true, "sans_cp_nb": true, "sans_croissance": true, "payout_un": true, "sans_dividende": true}'
python moteur_papier/lancer_base.py gordon_dernier_benef    '{"gordon": true, "benef": "dernier", "sans_cp_nb": true, "sans_croissance": true}'
python moteur_papier/lancer_base.py gordon_dernier_benef_sans_hao '{"gordon": true, "benef": "dernier", "rn_hors_hao": true, "sans_cp_nb": true, "sans_croissance": true}'
python calculs_papier/variantes_simples.py     # bénéfice / cours, dividende / cours, 100 % distribué sur le même échantillon
cd calculs_papier && python calc_v8.py && python etage3b.py && python etage4.py && python calc_v8b.py && python secteurs_v8.py && python neutre_s15.py
python -c "import pandas as pd; pd.read_pickle('richesse_v8.pkl').to_csv('richesse_v8.csv')" && cd ..
cd moteur_papier && python dividende_eco.py && cd ..
python contre_calcul/audit.py                 # contre-calcul indépendant : refait les portefeuilles et vérifie l'égalité avec calculs_papier (écart < 1e-10)
python contre_calcul/extensions/tests.py
for s in seuils_de_sortie tirages_et_attribution titres_retrouves titres_retrouves_cote variantes_du_modele plus_fortes_hausses prevision_dividende part_distribuee_et_avril_juin documents_sans_date parts_des_familles toute_la_cote rang_du_premier dividende_reel_sur_cours parties_seules ablation ajout_des_parties annees_retirees bas_du_classement composition_du_bas regle_du_quinzieme top10_contre_cote elements_non_courants controle_ddmst; do python verification/$s.py; done
cd papier && python figures_texte.py && python figures_annexes.py && xelatex gordon_brvm_xelatex.tex
```

La ligne `richesse_v8.csv` recrée, avant `audit.py`, le fichier lu par le contre-calcul (une colonne par portefeuille). Durée totale : environ 25 minutes.

Les feuilles de `donnees/donnees_papier.xlsx` sont préparées une fois par `outils/regenerer_donnees.py` et `outils/dettes_et_credits.py`, à partir de la base propre ; les scripts du papier les lisent ensuite sans autre accès à la base.

| Chiffres du papier | Fichier qui les produit |
|---|---|
| Corrélation de rang, marge d'erreur, mois positifs, portefeuilles (rendement, frais, rotation, calendriers), contributions par titre, années | `calculs_papier/calc_v8.py` → `chiffres_v8.json`, `annuel_v8.csv`, `contributions_v8.csv` |
| Volatilité, perte maximale, Sharpe (avec le premier mois) | `contre_calcul/audit.py` → `risque.csv` |
| Tirages au hasard | `contre_calcul/audit.py` → `tirages.csv` ; pourcentiles et parts battues : `verification/tirages_et_attribution.py` |
| Décomposition du rendement | `contre_calcul/audit.py` → `decomposition.csv` |
| Exécution le lendemain, retrait d'une société, parts de familles du principal | `contre_calcul/audit.py` → `comparaisons.csv`, `retraits.csv` |
| Fama-MacBeth, distribution fondamentale | `contre_calcul/extensions/tests.py` |
| Coût d'impact | `calculs_papier/calc_v8b.py` → `impact_v8.csv`. Les deux coefficients de la formule ($\ln(\text{coût})=-3{,}589+0{,}390\ln x$) sont une donnée d'entrée : ils ont été estimés sur des carnets d'ordres privés de quinze séances d'octobre et novembre 2026, qui ne sont pas publiés |
| Corrélation par famille, quotas | `calculs_papier/secteurs_v8.py`, `calculs_papier/neutre_s15.py` |
| Seuils de sortie, titres communs | `verification/seuils_de_sortie.py` |
| Attribution (poids des familles, choix des titres ; détail par famille selon Brinson et Fachler) | `verification/tirages_et_attribution.py` |
| Titres retrouvés, distance à la valeur initiale | `verification/titres_retrouves.py` |
| Variantes : 100 % distribuable, bénéfice seul, dividende seul, sans dividende, résultat net complet, sans HAO, sans SAPH-SOGB-PALM | `verification/variantes_du_modele.py` (`verification/outils_calcul.py`) |
| Plus fortes hausses | `verification/plus_fortes_hausses.py` |
| Prévision du dividende | `verification/prevision_dividende.py` |
| Variations de la part distribuée, avril contre juin | `verification/part_distribuee_et_avril_juin.py` |
| Valorisations datées par la date de l'exercice | `verification/documents_sans_date.py` |
| Parts moyennes des familles, Ecobank Transnational fin 2025 | `verification/parts_des_familles.py` |
| Titres retrouvés sur toute la cote (2,79 contre 2,34 ; 3,01 meilleurs gagnants hors du modèle) | `verification/titres_retrouves_cote.py` → `titres_retrouves_cote.csv` |
| Repère : ensemble de la cote (18,99 %) | `verification/toute_la_cote.py` |
| Rang final du titre classé premier et des dix premiers (8,40 %, 51,15 %, 32,06 %, 18,62 %) | `verification/rang_du_premier.py` → `rang_reel.csv` |
| Dividende réel / cours (non repris dans le papier) | `verification/dividende_reel_sur_cours.py` |
| Chaque partie de la formule seule ; ablation complète, 7 combinaisons (tableau d'ablation) | `verification/parties_seules.py`, `verification/ablation.py` → `ablation.csv` |
| Ce que chaque partie change à la corrélation quand on l'ajoute aux autres (annexe D.3) | `verification/ajout_des_parties.py` → `ajout_des_parties.csv` |
| Corrélation sans 2016, sans 2022 et par année de départ (section 4, annexe B.4) | `verification/annees_retirees.py` → `annees_retirees.csv` |
| Haut et bas du classement (section 8, annexe B.6) | `verification/composition_du_bas.py`, `verification/bas_du_classement.py` |
| Rééquilibrages où le premier du classement n'est pas acheté (annexe C.1) | `verification/regle_du_quinzieme.py` |
| Top 10 contre la médiane de toute la cote (section 4) | `verification/top10_contre_cote.py` → `top10_contre_cote.csv` |
| Tableau des éléments non courants (annexe A.2) | `verification/elements_non_courants.py` |
| Seuils de sortie, distance à la valeur (fichiers lus par les figures) | `verification/seuils_de_sortie.py` → `seuils_sortie.csv` ; `verification/titres_retrouves.py` → `distance_valeur.csv` |
| Dividende des banques selon leurs fonds propres (annexe E.4) | `moteur_papier/dividende_eco.py` → `dividende_eco.xlsx` |
| Contrôle contre le fichier ddmst.xls de Damodaran (15 valorisations, section 3) | `verification/controle_ddmst.py` → `controle_ddmst.csv` (fichier de Damodaran dans `reproduction/damo/ddmst.xls`, recalculé par LibreOffice) |
| Figures du texte et des annexes | `papier/figures_texte.py`, `papier/figures_annexes.py`, qui lisent les fichiers ci-dessus (aucune valeur écrite en dur) |

## Corrections faites après le troisième audit de ChatGPT (21/12/2026)

- Valorisations sans date propre : 112 et non 100. Un rapport du groupe BOA sert à plusieurs banques ; `verification/documents_sans_date.py` identifie maintenant chaque cas par société, exercice et document (12 mois de BOA Mali manquaient). Corrélation 0,12 (t = 1,995), avance de 1,91 point.
- Annexe B.6 : le rang moyen au hasard vaut 50 × (N+1)/N, soit 51,57 en moyenne, et non 50. Écarts refaits par `verification/composition_du_bas.py`. Les parts par tiers (77,13 % et 53,26 %) sont obtenues avec pandas 3 ; avec pandas 2.3.3, les ex aequo tombent autrement (75,58 % pour la première).
- Coût d'impact : `calculs_papier/calc_v8b.py` ajoute le cas où la taille des ordres suit le capital accumulé (`impact_v8.csv`, colonne `ordres`).
- Titres changés par la distribution et le risque : 37 % des titres (6,29 communs sur dix) ; 36,27 % est la part du capital (`verification/seuils_de_sortie.py`).
- Textes précisés : règle d'achat (section 5), portée du contrôle des comptes (A.1), sociétés non valorisées (section 9).

## Relance complète et contrôle de chaque chiffre du papier (21/12/2026), v23

- Toute la chaîne ci-dessus relancée sur une copie : résultats identiques à ceux du dépôt (écart relatif < 10⁻¹¹).
- Chiffres du papier corrigés parce qu'ils ne suivaient pas les sorties : sources des bêtas sur les 4 684 valorisations (94,43 % et 5,57 %), années où Gordon fait mieux que le hasard (sept sur onze), au moins quatre gagnants sur toute la cote au hasard (21), corrélation sans les valorisations sans date propre (0,12 ; effectif corrigé ensuite, voir ci-dessus), valorisations ajoutées (467), places manquées (60,84 % et 45,65 %), cas des plus fortes hausses (annexe F.1).
- Coût d'impact : les t de `calculs_papier/calc_v8b.py` comptent maintenant le premier mois, comme les autres (0,68, 0,53 et 0,42).

## Contrôles faits le 21/12/2026 (v23, après les audits de ChatGPT et de Claude Science)

- Éditions de Damodaran : `reproduction/damo/dates_editions.py` lit la date de mise à jour écrite dans chaque fichier ; une édition ne sert qu'à partir de la fin du mois de cette date (avant : un an trop tôt). `reproduction/macro/construire_macro.py` refait les primes mensuelles et vérifie qu'aucune édition ne sert avant sa mise à jour ; `reproduction/macro/extraire_primes.py` retrouve chaque prime dans son fichier.
- Le test commence en janvier 2015 (4 684 valorisations, rendements de février 2015 à novembre 2026) : avant, Damodaran ne donne pas de prime pour la Côte d'Ivoire et six autres pays sans note.
- Pour les gagnants retrouvés et le rang du premier, le classement couvre toutes les sociétés valorisées à la date. Pour le top 10 contre la cote, les deux extrémités du classement exigent cinq séances avec échange. La médiane couvre toute la cote. Ce test accepte onze rendements mensuels sur douze, tandis que les corrélations exigent les douze (4 237 observations sur 131 mois). Les tests de rendement des portefeuilles incluent le premier des 142 mois.
- Scripts renommés d'après leur résultat ; `papier_v8` → `calculs_papier`, `audit_v10` → `contre_calcul`.

## Contrôles faits le 20/12/2026 (v22, base b419)

- Chaque chiffre de la v21 a d'abord été retrouvé dans la sortie du même script lancé sur les données de la v21, puis remplacé par la sortie du même script sur b419.
- Plus aucun script du papier ne lit l'ancienne base ni de fichier hors du dépôt ; les valorisations et les bêtas sont restés identiques après ces changements.
- Le contre-calcul `contre_calcul/audit.py` et `contre_calcul/extensions/tests.py` passent sur b419.
- Bêtas : toutes les régressions sont recalculées par `reproduction/beta/beta.py` (plus aucun fichier de la v21 n'est lu). La grille est chaque société des références, chaque mois de mai 2014 à novembre 2026, avec l'information connue en fin de mois. Sources sur les 4 861 valorisations : bêta sectoriel 94,63 %, régression sur cinq ans 5,37 % (Servair, SMB, et quelques mois de CFAO, Sucrivoire et Onatel).
- Après ce recalcul, chaque chiffre du papier a été remplacé par la sortie des mêmes scripts (4 861 valorisations au lieu de 4 852).

## Contrôles faits le 16/12/2026

- Le contre-calcul `contre_calcul/audit.py` retrouve les richesses de `calculs_papier` à 10⁻¹⁴ près.
- Chaque nouveau script a d'abord été lancé sur les données d'avant l'ajout de PALM CI 2023, pour vérifier qu'il retrouve les chiffres de la v14.
- Identiques à la v14 : seuils, titres communs, tirages, partage de l'attribution, titres retrouvés, avril contre juin, sans SAPH-SOGB-PALM.
- Différences de méthode, écrites ici :
  - **Plus fortes hausses** : le portefeuille commence en décembre 2014, comme dans le papier. L'ancien décompte le faisait commencer en juin 2014 et comptait à tort BNBC 2015 comme jamais détenue.
  - **Prévision du dividende** : les acomptes de l'exercice sont additionnés, ce qui donne 330 paires au lieu de 320.
  - **Distance à 12 mois** : 2 à 6 observations de plus en fin de période.
  - **Parts de familles** : moyenne des poids en capital de chaque mois.
  - **Valorisations sans date propre** : 87, selon `source_date` de la feuille `comptes_par_document` de `donnees/donnees_papier.xlsx`.
