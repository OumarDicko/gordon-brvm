# D'où vient chaque chiffre du papier

Les commandes, dans l'ordre, sont dans le `README.md` à la racine. Les chiffres propres à cette version :

| Chiffres du papier | Fichier qui les produit |
|---|---|
| Tiers, médiane, dix meilleurs, années, durées, sept combinaisons, familles, poids par famille (sections 4, 6 et 7, annexes B, D.1, D.2, E.1) | `mois_suivant.py` → `mois_suivant.pkl` |
| Cinq groupes du classement, ventes, changements du bénéfice, de la distribution et du risque (sections 4, 5 et 8, annexe C.3) | `ventes_sans_gain.py` → `cinquiemes_mois_suivant.csv`, `ventes_marge.csv` |
| Portefeuille avec marge, 105 achats (section 5, annexe C.1) | `portefeuille_marge.py` → `achats_marge.csv`, `marge_mensuel.csv` |
| Portefeuille avec marge contre la cote liquide : 100 F, risque, années, société retirée, frais, impact, exécution, autres bénéfices, dates imputées (sections 5 et 9, annexes A.7, C.2, C.4 à C.6 et F.1) | `contre_cote_liquide.py` → `contre_cote_liquide.json`, `contre_cote_*.csv` |
| Les mêmes mesures contre l'univers éligible, règles voisines, contributions, places parmi les dix meilleurs (sections 5 et 9, annexes C et F.1) | `controles_marge.py` → `controles_marge.json`, `marge_*.csv` |
| Autres bénéfices, dates imputées, univers éligible (annexe B.3) | `mois_suivant_variantes.py` |
| Sans une société, sans une année, $t$ sans correction, achats des dix premiers au-dessus de leur valeur (annexes B.2, B.3 et C.2) | `mois_suivant_retraits.py` → `mois_suivant_retraits.csv` |
| Titres communs entre Gordon et le bénéfice sur cours (section 6) | `seuils_de_sortie.py` |
| Dix premiers titres sans Sitab, 18,41 % (section 5) | `contre_calcul/audit.py` → `retraits.csv` |
| Cote liquide, 18,99 % (section 5, annexe C.4) | `toute_la_cote.py` → `cote_liquide.csv` |
| Prévision du dividende (section 6, annexe D.3) | `prevision_dividende.py` |
| Part distribuée et bêta par famille (annexe D.2) | `parts_et_betas.py` |

## Dette et bêta

- `reproduction/beta/beta.py` : quand une société publie son résultat sans son bilan, sa dernière dette connue est gardée.
- Les provisions pour risques et charges sont retirées du total « dettes financières » des bilans résumés : montant imprimé, sinon dernier montant publié par la société, sinon premier montant publié. Les montants lus dans le texte d'un rapport sont dans `reproduction/beta/provisions_lues.csv`.

Les scripts restants servent aux données, aux contrôles ou aux versions précédentes, dont le détail suit. Leurs numéros de section et d'annexe sont ceux de l'époque.

---

# Versions précédentes (v22 à v27)

Tous les chiffres viennent des fichiers du dépôt, base des états financiers **b419** (20/12/2026). Aucun script du papier ne lit de fichier hors du dépôt. Lancer les scripts depuis la racine du dépôt, dans cet ordre :

```
set -e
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
for s in seuils_de_sortie tirages_et_attribution titres_retrouves titres_retrouves_cote variantes_du_modele plus_fortes_hausses prevision_dividende part_distribuee_et_avril_juin documents_sans_date parts_des_familles toute_la_cote rang_du_premier dividende_reel_sur_cours parties_seules ablation ajout_des_parties annees_retirees bas_du_classement composition_du_bas regle_du_quinzieme top10_contre_cote elements_non_courants controle_ddmst dates_imputees_anciens societes_retirees sans_les_meilleurs comparaisons_v27; do python verification/$s.py; done
python verification/controle_v27.py
cd papier && python figures_texte.py && python figures_annexes.py && python figures_v27.py
for document in gordon_brvm_xelatex annexes_xelatex; do
  xelatex -halt-on-error "$document.tex" && xelatex -halt-on-error "$document.tex" || exit 1
done
cp gordon_brvm_xelatex.pdf Gordon_BRVM.pdf
cp annexes_xelatex.pdf Gordon_BRVM_Annexes.pdf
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
| Haut et bas du classement (section 8, annexe B.6 ; résultats qui sautent : figure de B.6) | `verification/composition_du_bas.py`, `verification/bas_du_classement.py` → `bas_du_classement_groupes.csv` |
| Rééquilibrages où le premier du classement n'est pas acheté (annexe C.1) | `verification/regle_du_quinzieme.py` |
| Top 10 contre la médiane de toute la cote (section 4) | `verification/top10_contre_cote.py` → `top10_contre_cote.csv` |
| Tableau des éléments non courants (annexe A.2) | `verification/elements_non_courants.py` |
| Seuils de sortie, distance à la valeur (fichiers lus par les figures) | `verification/seuils_de_sortie.py` → `seuils_sortie.csv` ; `verification/titres_retrouves.py` → `distance_valeur.csv` |
| Dividende des banques selon leurs fonds propres (annexe E.4) | `moteur_papier/dividende_eco.py` → `dividende_eco.xlsx` |
| Contrôle contre le fichier ddmst.xls de Damodaran (15 valorisations, section 3) | `verification/controle_ddmst.py` → `controle_ddmst.csv` (fichier de Damodaran dans `reproduction/damo/ddmst.xls`, recalculé par LibreOffice) |
| Valorisations dont la part distribuée utilise un ancien exercice sans date propre (annexe A.7, 346 valorisations) | `verification/dates_imputees_anciens.py` → `dates_imputees_anciens.csv` |
| Corrélation sans une ou plusieurs sociétés (section 4, annexe B.7) | `verification/societes_retirees.py` → `societes_retirees_*.csv` |
| Portefeuille sans ses meilleurs titres de chaque année (section 5, annexe C.8) | `verification/sans_les_meilleurs.py` → `sans_les_meilleurs.csv` |
| Figures du texte et des annexes | `papier/figures_texte.py`, `papier/figures_annexes.py`, qui lisent les fichiers ci-dessus (aucune valeur écrite en dur) |

## Version 27 du 22 décembre 2026
- La couverture géographique (couverture_pib) concerne ETIT et ORGT. Elle se distingue de la disponibilité des primes parmi les pays retenus (colonne couverture, recalculable avec python reproduction/macro/construire_macro.py). Le fichier des primes du dépôt est conservé tel quel.

- Le texte et les annexes ont une numérotation indépendante. Les bibliographies et renvois sont portés par les sources de chaque PDF. Les anciennes rubriques ci-dessous documentent les versions antérieures.
- La dernière pièce contenant le résultat choisi fournit désormais son nom et sa date dans `moteur_papier/lancer_base.py`. Vérification sur les cinq calculs et leurs trois dérivés : 15 changements de référence par fichier, sur les mêmes lignes (BOAS 9, BNBC 4, ONTBF 2). Aucun changement de valeur.
- `verification/bas_du_classement.py` traite les publications disponibles à la date de chaque classement, y compris pour l’exercice précédent. Le diagnostic rétrospectif « cours sans explication » reste séparé. Le fichier `bas_sensibilite.csv` conserve les mois vides pour les retards, mais les exclut de la moyenne. Avec les 59 résultats antérieurs inconnus, t = −2,06. En les retirant, t = −1,95. Le texte donne les deux calculs.
- `verification/controle_v27.py` vérifie les références des résultats et les statistiques clés. Dans cette édition, la feuille de prévision et le CSV de dividendes utilisent la même fonction que le papier.
- `verification/comparaisons_v27.py` produit les comparaisons des gagnants et des tiers et teste les écarts entre corrélations sur les mêmes dates. Le tirage restreint et les deux contrastes sectoriels sont exploratoires. Les seuils individuels ne corrigent pas les comparaisons multiples.
- `verification/toute_la_cote.py` exporte `cote_liquide.csv`. Les figures de lecture se trouvent dans `papier/figures_v27.py`. Utiliser le bloc complet ci-dessus.
- Les 9 000 tirages de sociétés, les retraits ciblés et les scénarios de titres manquants sont des diagnostics de sensibilité. Les plus fortes performances annuelles sont identifiées a posteriori.

## Ajout de la v26 (22/12/2026)

- Annexe B.6 et section 8 : le bas du classement sans les sociétés dont le résultat courant a doublé, a été divisé par deux ou a changé de signe (rang futur 42,15, écart au hasard −8,25, $t=-2{,}04$). Script `verification/bas_du_classement.py`, qui lit les résultats courants de chaque exercice dans la base (dernier document publié de l'exercice, comptes consolidés quand il y en a).

## Corrections de la v25, après le quatrième audit de ChatGPT (22/12/2026)

- Section 9 : une société n'est pas valorisée quand son résultat courant (et non son résultat net) du dernier exercice publié est négatif ou nul.
- Annexe D.3 : les 4 684 valorisations donnent 4 237 observations avec douze rendements, sur 131 mois de départ (`ajout_des_parties.py` les compte).
- Annexe A.7 : les 112 valorisations portent sur le document du dernier exercice. Test élargi aux anciens exercices de la part distribuée : 346 valorisations en tout, chez qui le résultat reste du même ordre (`dates_imputees_anciens.py`).
- Annexe A.4 : poids des pays ramenés à 100 % pour Ecobank Transnational et Orange Côte d'Ivoire (158 valorisations, couverture d'au moins 85,39 %). `construire_macro.py` écrit aussi la couverture des primes (colonne `couverture`).
- Annexe B.4 : $t$ sans 2016 / sans 2022 avec les retards comptés en mois du calendrier (1,63 ; 1,76 ; 1,20).
- Section 4 : le test du top 10 contre la cote exige douze rendements, comme le reste du papier (60,31 %, $t=3{,}12$).
- Annexes B.7 et C.8 : retrait de sociétés et retrait des meilleurs titres de chaque année.
- Scripts : contrôle des primes sans faux écarts (feuille PRS, noms du Congo) ; volatilité et Sharpe de `chiffres_v8.json` avec le premier mois ; feuille de prévision retirée de `dividende_eco.xlsx` (le papier utilise `prevision_dividende.py`) ; `bas_du_classement.py` lit les résultats de chaque exercice dans la base et prend le bon hasard ; `requirements.txt`.

## Corrections de la v24, après le troisième audit de ChatGPT (21/12/2026)

- Valorisations sans date propre : 112 et non 100. Un rapport du groupe BOA sert à plusieurs banques ; `verification/documents_sans_date.py` identifie maintenant chaque cas par société, exercice et document (12 mois de BOA Mali manquaient). Corrélation 0,12 (t = 1,995), avance de 1,91 point.
- Annexe B.6 : le rang moyen au hasard vaut 50 × (N+1)/N, soit 51,57 en moyenne, et non 50. Écarts refaits par `verification/composition_du_bas.py`. Les parts par tiers (77,13 % et 53,26 %) sont obtenues avec pandas 3 ; avec pandas 2.3.3, les ex aequo tombent autrement (75,58 % pour la première).
- Coût d'impact : `calculs_papier/calc_v8b.py` ajoute le cas où la taille des ordres suit le capital accumulé (`impact_v8.csv`, colonne `ordres`).
- Titres changés par la distribution et le risque : 37 % des titres (6,29 communs sur dix) ; 36,27 % est la part du capital (`verification/seuils_de_sortie.py`).
- Textes précisés : règle d'achat (section 5), portée du contrôle des comptes (A.1), sociétés non valorisées (section 9).

## Relance complète et contrôle de chaque chiffre du papier (21/12/2026), v23

- Toute la chaîne ci-dessus relancée sur une copie : résultats identiques à ceux du dépôt (écart relatif < 10⁻¹¹).
- Chiffres du papier corrigés parce qu'ils ne suivaient pas les sorties : sources des bêtas sur les 4 684 valorisations (94,43 % et 5,57 %), années où Gordon fait mieux que le hasard (sept sur onze), au moins quatre gagnants sur toute la cote au hasard (21), corrélation sans les valorisations sans date propre (0,12 ; effectif corrigé ensuite, voir v24), valorisations ajoutées (467), places manquées (60,84 % et 45,65 %), cas des plus fortes hausses (annexe F.1).
- Coût d'impact : les t de `calculs_papier/calc_v8b.py` comptent maintenant le premier mois, comme les autres (0,68, 0,53 et 0,42).

## Contrôles faits le 21/12/2026 (v23, après les audits de ChatGPT et de Claude Science)

- Éditions de Damodaran : `reproduction/damo/dates_editions.py` lit la date de mise à jour écrite dans chaque fichier ; une édition ne sert qu'à partir de la fin du mois de cette date (avant : un an trop tôt). `reproduction/macro/construire_macro.py` refait les primes mensuelles et vérifie qu'aucune édition ne sert avant sa mise à jour ; `reproduction/macro/extraire_primes.py` retrouve chaque prime dans son fichier.
- Le test commence en janvier 2015 (4 684 valorisations, rendements de février 2015 à novembre 2026) : avant, Damodaran ne donne pas de prime pour la Côte d'Ivoire et six autres pays sans note.
- Gagnants retrouvés, rang du premier, top 10 contre la cote : le classement porte sur toutes les sociétés valorisées à la date. Statistiques t du papier sur les 142 rendements mensuels, premier mois compris.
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

### Contrôles des sections 4, 5 et 9

Depuis la racine, lancer `python verification/fortes_hausses.py` pour les fichiers hausses_mensuelles.csv et hausses_annuelles.csv. Le mois indiqué est celui du classement, le rendement est celui du mois suivant. Les parts sont en pourcentage et les écarts en points (Gordon moins cote). ancien_ecart compte intégralement les ex æquo à la dixième place. ecart_bas concerne le tiers le moins rentable.

Lancer python verification/exposition_comparable.py pour exposition_mensuelle.csv. Le mois indiqué est celui du rendement. Les trois valeurs de portefeuille partent de 1. part_actions et frais_taux sont des fractions du capital au début du mois. Le programme contrôle les séries d'origine et recalcule les commissions du témoin titre par titre.
