# Seuils d’achat, décotes et sorties de Gordon à la BRVM

**Complément du 24 décembre** · [Section 12 — Distribution, risque et diversification économique](#12-distribution-risque-et-diversification-économique) · [Calculs](recherches/diversification.py) · [Graphiques](recherches/figures_diversification.py)

Dossier de relecture du 24 décembre 2026 pour Claude et Oumar Dicko. Point de départ [v28, f208d9e](https://github.com/OumarDicko/gordon-brvm/tree/f208d9e190f0ac1b6f317502fb518aad58520a2d). Les résultats historiques du 23 décembre sont conservés séparément. Aucune proposition de remplacement du portefeuille principal à ce stade.

**Verdict provisoire.** En v28 le seuil mensuel de 20 % rapporte 22,05 % par an contre 18,62 % pour le classement trimestriel et 21,42 % pour le classement mensuel. À fréquence égale l'écart tombe à 0,63 point par an. Pendant la baisse, le résultat dépend du temps passé en liquidités et de quelques positions. Une vente peut provenir d'une révision à la baisse de la cible. Ni l'anticipation de la crise ni la justesse du prix intrinsèque ne sont démontrées.

**Rectification de ChatGPT.** J'avais répondu trop affirmativement à Oumar. Le message sur +10 % précède le premier essai de seuil retrouvé. Ce premier balayage comprend déjà +20 %. La proposition explicite de comparer 10 et 20 comme candidats au portefeuille principal vient ensuite, avant la comparaison élargie. On ne peut donc pas attester que 20 % avait été désigné comme règle principale avant observation des rendements. Une motivation économique plausible et une validation indépendante sont deux questions différentes.

## 1. Registre des décisions et citations

Les identifiants Q renvoient aux messages d'Oumar reproduits tels quels, dans leur ordre relatif. « Avant » veut dire avant le test particulier indiqué, sur un historique déjà exploré. Les heures exactes, les messages originaux de ChatGPT fixant les grilles, les pondérations, les témoins et les paramètres techniques, ainsi que l'auteur du premier choix de 20 % ne sont pas tous retrouvés. Aucune citation n'est déduite du code. Les variantes techniques sont des calculs de ChatGPT sauf attribution explicite. Pour celles sans message, date de fixation inconnue, statut exploratoire. Les quatre graphiques des sections 7 à 9 sont de nouvelles synthèses de relecture.

**Q1 · Avant la distinction entre présence et détention**

> Mais la il y a un probleme si on a detenu une société une fois mais on la garder que 3 mois mais on dit qu'on la detenu alors que sont rendement finale est a 12 mois

**Q2 · Après les résultats à douze mois, avant le diagnostic des sorties**

> Mais il y a un probleme avec le douze mois si on l'identifie 1 fois apres il est mal classé ça signifie quoi est ce que c'est les autres qui ont augmenter de mal car leur valeur on baissé ou est ce que c'est lui qui a baissé car il a deja atteint sa valeur intrinseque ou quoi

**Q3 · Avant la première grille retrouvée**

> et si on ne met pas de limite fixe et on garde uniquement toutes les valeur dont la valeur est superieur a +10%

**Q4 · Après les premiers seuils, avant l'étude séparée de la baisse**

> Oui vas y enfaite cest pas les rendement qui m'interesse mais ce qui m'interesse le plus c'est que ça prouve que réellement les société sous evaluer par le modele finisse vraiment par être sous evaluer surtout je sais pas il faut pas melanger les periode entre 2016 et 2019 le marché a beaucoup baissé j'aimerais voir ce qu'il fait en ces moments

**Q5 et Q6 · Après les signaux isolés, demande de suivi des positions**

> Mais il faut distinguer une chose genre tu regardes les valeur a douze mois mais moi je veux savoir ce qui advient des titre detenu pas juste des titre selectionné une fois

> Non il y a plus de sortie maintennat genre on garde jusqu'a la valeur intrinseque ou quand c'est devenu surevaluer

**Q7 · Après les premières ventes, avant la décomposition**

> Ok regarde cela parce que il y a que 2 choses qui peuvent change la valeur intrinseque sois ces fondamentaux sois sont risque

**Q8 · Après la règle hybride, avant la vérification de la cible mobile**

> Oui je pense que c'est ça que je voulais depuis le debut peut être tu m'a mal compris genre on vend que lorsque on atteint la cible même si la cible augmente on attend jusqu'a latteinte de la cible

**Q9 et Q10 · Après examen des échecs, avant le diagnostic de cyclicité et de normalisation**

> Oui surtout si c'etait des société cyclique comme saph sobg ou palm

> Oui au debut c'etait ça on voulais une benefice normalisé sur 5 ans mais c'etait trop long et elle avait pas un pouvoir predictif sur le rendement meilleur mais peut être si ça peut nous empêcher de tomber sur ces 14 on a une explication economique beaucoup plus juste mais j'aimerais savoir ces 14 société est ce que les année precedente elles avaient des benefice tres fluctuante parce que damodaran explique deja que ces société la doivent être normalisé et ça expliquerais pourquoi gordon echouent et c'est normal

**Q11 · Après observation de 20 %, avant la comparaison finale des règles**

> Oui c'est bien je pense pas qu'il y a a ajouter je pense je me demande juste si on va pas mettre la variante on on achete seulement quand le seuil depasse 20% de valroisation ou 10% parce que bon c'est une methode assez commune d'utilisation des modeles de valorisation et je le trouve même plus pertinant ça serais bizarre d'acheter une chose que le modele trouve surevaluer et clamer quand même de l'avoir que le modele l'a detenu bon c'est bien parce qu'on garde toujours une certaines exposition mais bon je sais pas lequels prendre comme modele principale

**Q12 et Q13 · Interprétations formulées après les performances**

> Mais le fait que gorodn sois rester en liquidité 33 mois d'affilé sur la seul crise et sans surajustement montre bien que cette crise etait previsible avec les fondamentaux

> Mais quand le marché baissais gordon gagnais donc il voyais les société qui gagnais de ceux qui perdais

**Q14 · Après le décompte des positions, avant leur suivi prolongé**

> Mais les 17 positions qui etaient encore ouvertes fin 2019 qu'est ce qu'elles sont devenues si on les garde jusqu'a ce qu'elles atteignent leur valeur intrinseque ?

**Q15 · Après le suivi mensuel, avant la comparaison des sorties à l'ouverture**

> Mais pourquoi on garde les sociétés dont la valeur intrinseque est depassé depuis longtemps ou tu peux dire qu'on va vendu le lendemain ou on a atteind la valeur intrinseque et aussi c'est interessant car ça signifie que ces société acheté peut être en perte avais vraiment de bon fondamentaux et que c'est la crise qui les a impacté et c'etait donc de vrais decote plutot que juste de mauvais titre

## 2. Conventions communes et reproduction

- **Potentiel** u = V/P − 1, avec P le cours et V la valeur Gordon. Le seuil est strict. Pour 100 F de cours il faut une valeur supérieure à 120 F. À 120 F exactement la décote rapportée à V vaut 16,67 %. Pour acheter 20 % sous V il faudrait u ≥ 25 %. Les deux conventions ne sont pas interchangeables.
- **Portefeuilles** sauf exception, décision en clôture mensuelle de janvier 2015 à octobre 2026, 142 rendements de février 2015 à novembre 2026. Première et dernière années partielles. Achat parmi les titres valorisés avec au moins cinq séances échangées le mois du signal. Prix ajustés des divisions, dividendes réinvestis, liquidités à 0 %. Poids dérivants entre décisions. Une tranche révise tout chaque mois. Trois tranches commencent à parts égales, toutes investissables dès janvier puis une seule révisée chaque mois, chacune tous les trois mois. Les capitaux évoluent séparément.
- **Frais** 1,26 % par sens sur la somme des variations absolues des poids en actions, y compris à l'entrée, avant le rendement suivant. Pas de liquidation finale imposée. Brut signifie frais nuls. Aucune garantie d'exécution à ces prix ou dans ces quantités. Rendement annualisé = richesse finale pour 1 investi élevée à la puissance 12/n, moins 1. Les variations sur 2016–2019 sont cumulées.
- **Épisodes** une entrée ouvre une observation jusqu'à sortie complète, un rachat ultérieur en ouvre une autre. Les diagnostics individuels sont hors frais, sans pondération par capital, avec dividendes pour les rendements totaux et sans dividendes pour comparer cours et cible. Un signal répété chaque mois n'est pas une succession d'achats. Ne pas additionner les effectifs des études.
- **Sources** les chemins courts des premiers essais renvoient à [recherches/archives](recherches/archives). Le lanceur extrait les entrées de [580ee96](https://github.com/OumarDicko/gordon-brvm/tree/580ee96) en répertoire temporaire. Les premières recherches remontent à e6ed4c3. La liste historique des admissibles a été reconstituée après coup à partir des agrégats, puis contrôlée sur la richesse. L'identité de cette courbe ne garantit pas chaque admissibilité. Le cache initial de normalisation manque, `norm.py` relit le classeur historique. Les anciens essais sont des rejeux documentés, pas une copie certifiée de chaque environnement.
- **v28** les chemins `verification/` désignent les scripts déjà inclus dans la branche par héritage de v28. Pour les contrôles, utiliser un clone complet jetable, avec les dépendances du dépôt, Python 3.12, pandas 2.2, NumPy, SciPy, matplotlib, openpyxl et pyarrow. Les scripts de vérification régénèrent des CSV dans le clone. Depuis la racine, lancer dans cet ordre.

```bash
python recherches/historique.py > historique.log
python verification/seuils/calcul.py
python verification/seuils/complements_seuils.py
python verification/seuils/calcul.py --direct
python recherches/cohorte.py
python recherches/robustness.py
python recherches/match.py
python recherches/seances.py
python recherches/figures.py
```

Comparer les sorties de `--direct` dans `verification/seuils/direct/` aux fichiers habituels. Le mode direct reconstruit l'admissibilité par les volumes. Les assertions préexistantes ne constituent pas des preuves indépendantes. Pour cette note, les 21 scripts historiques ont tourné sur la copie locale des entrées historiques avec une référence Git locale équivalente. Les études mensuelles et graphiques ont tourné sur les résultats b427. La relecture quotidienne intégrale reste à confirmer, voir section 10.

## 3. Pourquoi sortir du classement ? Q1 et Q2

**Oumar** veut mesurer la détention effective. **ChatGPT**, après les premières analyses de rang, compare deux questions. En v28, sur toute la cote, répartir les dix meilleures places du mois suivant au prorata des ex æquo. Le classement principal détient environ 371 des 1 420 places, contre environ 385 attendues au hasard à effectif égal (384 avec le raccord SEMC, voir `verification/complements_v28.py`). Environ 352 places reviennent à des titres non valorisés et 697 à des titres valorisés non détenus. À douze mois, le diagnostic de sélection donne 3,89 gagnants sur dix contre 3,09 au hasard parmi les valorisés, 2,79 contre 2,34 sur la cote élargie, avec 388 places non couvertes dans ce dernier exercice. Ce sont des places répétables. La mention ancienne de 394 ne doit pas être reportée automatiquement. Voir `verification/seuils/calcul.py`, `verification/titres_retrouves.csv` et `verification/titres_retrouves_cote.csv`. Ces comptages sans frais ne mesurent pas le rendement encaissé.

**Règle témoin.** À chaque révision de la tranche, conserver les anciens encore parmi les 15 premiers admissibles puis compléter à dix par potentiel décroissant, 10 % chacun. Le principal v28 fait 18,62 % net contre 15,94 % pour l'univers admissible équipondéré, t de 0,83. Garder jusqu'aux rangs 10, 12 ou 20 donne respectivement 19,35 %, 20,89 % et 16,86 % (`verification/seuils_sortie.csv`). Sur 60 entrées agrégées du principal, 20 sont au-dessus de V, dont 17 avant octobre 2017 et dix dès le départ. Un rang élevé peut simplement désigner la plus faible surévaluation.

**Rejeu historique** (`test.py`, `details.py`, `choix.py`, `choix2.py`). 135 sorties de tranche sur 88 mois, dont 50 disparitions de toutes les tranches. Pour isoler la cause du changement de rang, combiner cours propre, valeur propre et concurrents avant/après, soit huit états et six ordres de substitution. La plus forte contribution défavorable vient 32 fois du cours, 55 fois de V et 26 fois des autres titres. Trois égalités, 18 valeurs absentes et un défaut de liquidité complètent les 135. Sur 116 encore admissibles, 103 sont à ou au-dessus de V mais seuls 65 passent d'un potentiel positif à non positif, dont 17 atteignent la cible d'achat ajustée. Une sortie du classement n'indique donc pas automatiquement un succès de valorisation.

**Faut-il patienter ?** Après observation des sorties, ChatGPT compare le panier équipondéré des remplaçants figé au sortant conservé, (1 + rendement entrant) × 0,9748 − (1 + rendement sortant). À 1, 3, 6 et 12 mois, sur 135, 133, 129 et 122 cas, écarts moyens de −1,55, +0,35, +1,21 et +14,52 points, médians de −2,79, −1,01, −3,40 et +12,54. La tranche réellement renouvelée face à la tranche conservée rééquipondérée, frais inclus, gagne en moyenne 0,07 point à trois mois, 40 gains sur 86. Avec retour à la même cible finale, +0,42 sur 85. Sans avril 2021, le premier écart devient −0,21.

Attendre deux révisions trimestrielles consécutives hors des 15 premiers si le titre reste admissible donne 18,03 % net contre 18,95 % habituels, 19,47 contre 20,80 % bruts. Les t à 3 et 12 retards sont 0,65 et 0,64. Exception limitée à avril 2021, 18,61 %. Retirer les rendements de mai 2021 donne 17,67 contre 16,49 % dans l'ordre principal puis attente, retirer 2021 donne 14,66 contre 12,94 %. Ces suppressions sont des diagnostics a posteriori. Le gain à douze mois d'un remplacement figé ne décrit pas la rotation effective.

## 4. Première génération de seuils, données historiques

**Q3, Oumar.** Supprimer le nombre fixe de titres et demander plus de 10 %. ChatGPT a testé les règles suivantes sur les mêmes dates et avec les frais de la section 2. L'antériorité des autres seuils n'est pas établie. `seuil.py`, `asym.py`, `focus.py`.

| Règle | Trois tranches net | Brut | Mensuel net | Brut |
|---|---:|---:|---:|---:|
| Classement | 18,95 % | 20,80 % | voir section 7 | — |
| Univers | 16,08 % | 17,25 % | — | — |
| Symétrique 0 % | 16,18 % | 19,13 % | — | — |
| Symétrique 5 % | 17,89 % | 20,85 % | — | — |
| Symétrique 10 % | 17,51 % | 20,57 % | 19,40 % | 24,72 % |
| Symétrique 15 % | 19,53 % | 22,78 % | — | — |
| Symétrique 20 % | 21,65 % | 25,13 % | 28,53 % | 35,47 % |
| Asymétrique 20/0 | 21,83 % | 24,19 % | 22,27 % | 25,81 % |

Symétrique signifie racheter ou garder tous les admissibles au-dessus du seuil, vendre le reste. Asymétrique signifie acheter au-dessus de 20 %, conserver les admissibles encore au-dessus de zéro. Toutes les lignes sont remises à poids égaux, donc un titre sous le seuil d'achat peut être renforcé. Une perte d'admissibilité suffit à vendre. Ces deux points diffèrent de la règle stricte ultérieure. À 20 % symétrique mensuel, une seule ligne peut absorber 100 % du capital. Pour l'asymétrique contre le principal, t de 0,67 en trois tranches et 0,75 en mensuel.

**Contrôles complémentaires historiques.** De janvier 2018 à la fin, annualisés nets de 21,65 % pour le principal, 21,27 / 26,78 / 27,03 % pour les règles 10, 20 et asymétrique en trois tranches, 25,14 / 34,55 / 27,19 % en mensuel. Pour la règle 10 en trois tranches, t à 3 et 12 retards de −0,20 et −0,16 face au principal, +0,39 et +0,29 face à l'univers. Pour 20 symétrique contre le principal, t à trois retards de 0,62 en trois tranches et 1,13 en mensuel.

**Compter les entrées** (`choix.py` et `choix2.py`). En comptant une seule fois la constitution initiale puis les nouveaux titres des tranches révisées, 29 des 145 achats historiques du classement ont un potentiel négatif. En agrégeant les tranches, 20 sur 61, dont huit sur 19 entre 2016 et 2019. Suivre sans contrainte de financement les signaux d'entrée au-dessus de 0, 10, 20 % jusqu'à u ≤ 0 donne 146, 101, 82 entrées et respectivement 29, 32, 33 mois vides. C'est un inventaire de signaux, distinct des épisodes à poids strictement positif.

**Tests après observation.** Dans l'ordre symétrique mensuel 20, asymétrique mensuel et principal, exclure 2018 donne 24,81 / 23,52 / 22,95 % annualisés. À partir de 2019, 30,01 / 29,62 / 27,66 %. Sans janvier 2018, 28,90 / 23,60 / 20,04 %. On retire des mois de rendement sans réinitialiser les positions.

**Concentration** (`limites.py`). Pour l'asymétrique, poids à la révision = minimum entre 1/n et le plafond, reliquat liquide. Les plafonds s'appliquent par tranche, puis les poids dérivent.

| Plafond | Mensuel annuel | Mensuel cumul 2016–19 | Trois tranches annuel | Trois tranches cumul 2016–19 |
|---|---:|---:|---:|---:|
| 10 % | 20,32 % | 1,24 % | 19,88 % | −2,43 % |
| 15 % | 20,47 % | 2,66 % | 19,56 % | −6,01 % |
| 20 % | 20,75 % | 7,43 % | 19,44 % | −6,75 % |
| Aucun | 22,27 % | 24,57 % | 21,83 % | 19,39 % |

**Détention réelle, Q5** (`det.py`). Départ liquide en décembre 2015, arrêté en décembre 2019. En mensuel, 24 épisodes sur 20 titres, huit sorties sur valeur atteinte, une pour liquidité, une sans valeur et 14 encore ouverts. Trois tranches, 20 épisodes agrégés, trois ventes sur valeur, une valeur manquante et 16 ouverts. Avec la rotation de fin décembre, le calcul mensuel donne 24,40 % contre 24,57 % sans cette dernière opération. La concentration change même le signe du résultat en trois tranches.

## 5. Les cours rattrapent-ils leur valeur pendant la baisse ? Q4

Oumar demande de séparer 2016–2019 après les premiers essais. ChatGPT mesure chaque signal mensuel u > 20 % de décembre 2015 à la dernière entrée laissant l'horizon complet avant fin 2019. Comparaison avec les autres admissibles du même mois, u ≤ 20 %. Variation du cours ajusté seul, sans frais, aucune vente anticipée, franchissement à une clôture mensuelle. `baisse.py` et `checkb.py`.

| Horizon | Signaux | Cours moyen | Témoins | Cible initiale touchée | Encore atteinte au terme |
|---|---:|---:|---:|---:|---:|
| 3 mois | 157 | −0,64 % | −4,61 % | 11 | 8 |
| 6 mois | 119 | −8,69 % | −13,35 % | 10 | 2 |
| 12 mois | 64 | −16,95 % | −26,69 % | 7 | 0 |

À douze mois les 64 observations proviennent de 13 mois de départ et 14 titres. 45 font mieux que leur comparaison et 14 montent. Une hausse de 20 % est touchée 23 fois et conservée deux fois au terme. La cible propre est touchée 7/64 contre 8,53 % pour une barrière comparable chez les témoins. Sans ETIT, 7/54. Sans SCRC et BOABF, 1/56. Sur les 119 signaux de janvier à novembre 2019 suivis jusqu'en décembre, 18 titres, neuf atteintes et six encore au-dessus. Le classement relatif est encourageant, la convergence absolue est rare. Ces observations se recouvrent.

Autres contrôles de `checkb.py`. Ne prendre que le premier signal de chaque titre laisse deux atteintes sur quatorze. Les corrélations de rang entre potentiel fin décembre et variation de cours des douze mois suivants valent 0,39, 0,35, 0,03 et 0,19 pour 2016 à 2019. En élargissant à u > 0, 130 signaux, 25 atteintes et une seule au terme, variation moyenne de −24,16 % contre −27,87 %. Attention, ce dernier témoin reste défini par u ≤ 20 % et chevauche donc le groupe étudié.

## 6. Quelle cible et quelle explication économique ?

**Q6 et Q7, Oumar.** ChatGPT a d'abord testé une règle hybride, ensuite précisée par Q8. Entrées mensuelles admissibles à plus de 20 % de décembre 2015 à novembre 2019, suivi jusqu'en novembre 2026, sans doublon simultané ni rachat le mois de sortie. Aucun poids ni frais pour ces épisodes. La cible courante indisponible ne force pas la vente. Les cours absents sont complétés si possible par le rendement total et le dividende ajusté. `suivi.py`, `attribution.py`, `detail.py`, `cent.py`, `gap.py` et `stable.py`.

- **Hybride** vendre si P atteint V d'achat, ou si P dépasse strictement V révisée. Distribution historique, 24 épisodes dont 14 ouverts fin 2019. Au terme, dix cibles initiales atteintes et 14 ventes par révision seule sur onze sociétés. Les 14 ouverts à une date et les 14 révisions finales désignent des événements différents.
- **Décomposition** V = BPA × d × (1 + taux sans risque) / (bêta × prime de risque), pour g égal au taux sans risque. Remplacer séparément les fondamentaux ou le multiplicateur de taux et de risque entre achat et vente. Sur les 14 révisions, les fondamentaux seuls suffisent dans neuf cas, le multiplicateur seul dans trois, chacun séparément dans un et la combinaison est nécessaire dans un. La contraction proportionnelle dominante est celle du BPA sept fois, de la distribution quatre fois et du multiplicateur trois fois. Une médiane de BPA sur trois exercices ramène le potentiel à 20 % ou moins dans cinq cas. Ce découpage comptable ne prouve pas une causalité.
- **Distribution théorique de 100 %** sur le même univers valorisable, recalculer le potentiel à d = 1. Sur 36 entrées, 18 atteintes initiales et 18 révisions, dont 14 dominées par le BPA et quatre par le risque. Seulement sept entrées communes. Aux 24 départs historiques imposés séparément, onze atteintes et treize révisions, onze dominées par le BPA et deux par le risque. La composition du groupe change fortement.
- **Stabilité** définir après coup des bandes de ±5, 10, 15, 20, 25 et 30 % autour des niveaux d'achat du BPA, du multiplicateur et, si variable, de d. Exiger que chaque mois jusqu'à la sortie reste dans la bande, isoler les inconnues. Les nombres de cibles initiales atteintes sans rupture sont 2, 3, 4, 5, 5, 5 sur 36 à d = 1 et 1, 2, 4, 4, 5, 5 sur 24 avec d historique. Trop peu de cas pour isoler un retour mécanique vers V.

**Contrôle du potentiel résiduel** (`gap.py`). Parmi les 18 atteintes de la cible initiale à d = 1, deux valeurs finales manquent. Pour sept des seize cas restants, le potentiel recalculé a diminué. Le franchissement de la valeur de départ ne suffit donc pas à conclure que la décote courante s’est réduite.

**Cible mobile seule, Q8** (`mobile.py`). Même fenêtre et mêmes entrées potentielles, mais attendre P ≥ V courante même si V a augmenté. À distribution historique, sur 24 épisodes, huit ventes à cours stable ou en baisse, quatre hausses avec cible stable ou relevée, onze hausses avec cible abaissée et une position ouverte. À d = 1, sur 36, respectivement 14, neuf, sept et six. Dans ce dernier groupe, 18 atteignent l'ancienne cible dont 15 avant leur fin. Les **14 ventes sans hausse** sur 13 sociétés sont le groupe étudié ci-dessous. Elles diffèrent des 14 révisions hybrides. Dividendes exclus, une vente sans hausse du cours ne signifie pas nécessairement une perte totale.

**Cyclicité puis normalisation, Q9 et Q10** (`cyc.py` et `norm.py`). Diagnostic demandé par Oumar après identification des 14. Quatre cas agricoles dont SPHC, SOGC et PALC en 2018. À l'achat, sur les cinq derniers exercices connus, comparer les 14 aux 22 autres, y compris les positions ouvertes. Avec au moins trois résultats courants, dispersion médiane (écart-type population rapporté à la moyenne absolue) de 24,58 % sur douze contre 22,59 % sur dix-huit. Variation symétrique moyenne entre exercices, 2|a−b|/(|a|+|b|), médianes de 23,51 contre 28,72 %. Les deux mesures ne racontent pas la même histoire.

Normaliser avec au moins deux ratios utilisables, médiane des marges courantes multipliée par le dernier chiffre d'affaires, ou pour une banque médiane du résultat sur fonds propres antérieurs multipliée par les derniers fonds propres. Conserver d = 1 et le multiplicateur initial. Au seuil de 20 %, seulement trois des onze cas défavorables calculables seraient écartés, huit gardés, trois indéterminés. Chez les 22 autres, trois écartés, treize gardés et six indéterminés. Filtre rétrospectif des achats existants, sans simulation des nouveaux entrants. L'ancien test prédictif sur cinq ans évoqué en Q10 n'a pas été retrouvé sous une forme permettant d'en certifier la règle et le résultat. Aucune preuve ici qu'il faille exclure systématiquement les cycliques.

## 7. Comparaison élargie après Q8 et Q11

**Oumar** propose de comparer le classement aux seuils 10 et 20. **ChatGPT** ajoute 0, plusieurs pondérations et des exclusions après avoir vu les premières grilles. `comparaison.py` pour l'ancien calcul, [calcul.py](verification/seuils/calcul.py) et [complements_seuils.py](verification/seuils/complements_seuils.py) pour la v28. Les calculs v28 sont ceux du dépôt, les mesures complémentaires et figures sont dans [recherches](recherches).

- **Strict** acheter tous les admissibles à u > seuil. Sortie complète seulement à u ≤ 0 lors de la révision, même si la cible est remontée depuis l'achat. Une valeur manquante ne déclenche aucune vente. Geler au poids courant les lignes conservées qui ne sont plus achetables. Partager le solde également entre les achetables, anciennes incluses. Il peut donc y avoir allègement avant la cible. Sans achetable, le solde reste liquide.
- **Égal** rééquipondérer toutes les lignes conservées et nouvelles, y compris les lignes sous le seuil. **Plafond** règle stricte avec 10 % maximum sur chaque poids réattribué, sans écrêter les poids gelés. **Sans SCRC ou SEMC** interdire les achats du seul titre nommé. **Lots** conserver les poids dérivants, partager seulement les liquidités entre nouvelles lignes avec 10 % maximum par entrée. En v28 ignorer un solde ≤ 10⁻⁹ pour éviter qu'un résidu numérique empêche un achat futur. À 20 % les lots passent de 18,35 à 16,35 % entre versions. Plusieurs entrées changent entre bases, ne pas imputer tout l'écart à l'arrondi.
- **SEMC** dernière référence de 700 F maintenue pendant le trou de cotation à partir de juillet 2024, reprise à 1 590 F en janvier 2026. Cette convention valorise une ligne immobilisée, elle ne garantit pas sa liquidité.

Les trois colonnes de droite sont des pourcentages. Frais de 1,26 % sauf mention « brut ». Chaque ligne correspond à une configuration par version, indépendamment du nombre de périodes qu'on en extrait.

| Règle | Tranches | Poids ou exclusion | Annuel ancien | Annuel v28 | Cumul v28 2016–19 |
|---|---:|---|---:|---:|---:|
| Rang | 3 | égal | 18,95 | 18,62 | -22,59 |
| Rang | 1 | égal | 20,77 | 21,42 | -21,87 |
| Rang | 3 | égal brut | 20,80 | 20,41 | -17,71 |
| 0 % | 1 | strict | 15,26 | 15,07 | -23,33 |
| 0 % | 3 | strict | 15,80 | 15,74 | -23,51 |
| 0 % | 1 | strict brut | 20,22 | 20,05 | -3,44 |
| 0 % | 1 | égal | 15,00 | 14,80 | -24,01 |
| 0 % | 1 | plafond | 17,00 | 16,81 | -9,77 |
| 0 % | 1 | sans SCRC | 14,78 | 14,59 | -27,30 |
| 0 % | 1 | sans SEMC | 14,90 | 14,71 | -23,33 |
| 0 % | 1 | lots | 15,13 | 15,36 | -11,70 |
| 10 % | 1 | strict | 18,02 | 17,92 | -4,99 |
| 10 % | 3 | strict | 18,96 | 18,87 | -0,97 |
| 10 % | 1 | strict brut | 21,49 | 21,43 | 7,48 |
| 10 % | 1 | égal | 17,74 | 17,64 | -5,42 |
| 10 % | 1 | plafond | 17,78 | 17,69 | -8,86 |
| 10 % | 1 | sans SCRC | 17,63 | 17,53 | -8,67 |
| 10 % | 1 | sans SEMC | 17,61 | 17,52 | -4,99 |
| 10 % | 1 | lots | 15,03 | 15,75 | -8,58 |
| 20 % | 1 | strict | 22,07 | 22,05 | 27,87 |
| 20 % | 3 | strict | 21,85 | 21,98 | 22,20 |
| 20 % | 1 | strict brut | 25,17 | 25,18 | 41,33 |
| 20 % | 1 | égal | 22,41 | 22,50 | 32,94 |
| 20 % | 1 | plafond | 20,61 | 20,63 | 10,10 |
| 20 % | 1 | sans SCRC | 19,89 | 19,87 | 3,30 |
| 20 % | 1 | sans SEMC | 21,66 | 21,65 | 27,87 |
| 20 % | 1 | lots | 18,35 | 16,35 | 2,74 |

![Rendements annuels et cumul pendant la baisse](recherches/comparaison.svg)

Lecture — De 2016 à 2019, 100 F placés au seuil mensuel de 10 % deviennent 95,01 F, dividendes réinvestis et commissions déduites.

**Sensibilité v28.** Autre balayage effectué après les premières comparaisons. Pour 5, 10, 15, 20, 25, 30, 35 et 40 % strict mensuel, rendements annuels nets de 16,95, 17,92, 19,40, 22,05, 20,63, 18,30, 28,09 et 20,90 %. Le pic à 35 % est isolé. Le t de Newey-West à trois retards sur les différences de rendements mensuels de 20 % vaut 0,78 contre le principal et 0,20 contre le classement mensuel. Aucune correction pour la multiplicité des recherches. On ne peut établir ni un seuil optimal ni une supériorité durable.

**Que signifie la vente ?** [parcours.csv](verification/seuils/parcours.csv), `figures.py`. Compter chaque épisode selon le cours de vente rapporté à la cible d'achat. Un franchissement antérieur suivi d'un recul est possible.

| Seuil mensuel | Cours de vente ≥ cible initiale | Hausse sous cette cible | Stable ou en baisse | En cours |
|---|---:|---:|---:|---:|
| 0 % | 78 | 25 | 34 | 10 |
| 10 % | 42 | 27 | 27 | 6 |
| 20 % | 30 | 30 | 15 | 6 |

Ainsi, à 20 %, les 75 ventes respectent la cible mobile, mais seulement 30 rejoignent encore la cible initiale au moment de vendre.

## 8. Liquidités, crise et sélection des gagnants, Q12 et Q13

**Oumar, après les résultats.** Les 33 décisions entièrement liquides du seuil de 20 % vont de janvier 2015 à septembre 2017 inclus. Le premier rendement investi suit la décision d'octobre. Pour 29 des 31 premiers mois, aucun admissible n'offre même un potentiel positif. Ces constats proviennent de `verification/seuils/complements_seuils.py`. Le seuil laisse aussi passer les +35,27 % du principal en 2015. Il ne correspond pas exactement aux dates de la crise.

![Trajectoires de 100 F CFA de janvier 2015 à décembre 2019](recherches/baisse.svg)

Lecture — Au départ de janvier 2015, 100 F deviennent fin 2019 environ 104,71 F avec le classement principal et 127,87 F avec le seuil de 20 %.

Le BRVM Composite recule de 47,61 % hors dividendes sur 2016–2019. À 20 % strict, le cumul net de +27,87 % tombe à +3,30 % sans SCRC et +2,74 % en lots. BOAC atteint 57,77 % en novembre 2017. Sur **l'ensemble** de l'historique, les mois de baisse du Composite donnent en moyenne −2,14 % au seuil de 20 % et −3,65 % au principal, les mois de hausse +6,84 et +6,32 %. Voir [synthese.csv](verification/seuils/synthese.csv). Le gain sur quatre ans ne veut donc pas dire que la stratégie gagnait chaque mois de baisse. L'indice sans dividendes et les portefeuilles avec dividendes mesurent des choses différentes.

**Avis.** Les fondamentaux ont conduit à peu d'achats au début de la période. Il reste impossible d'attribuer tout le gain à la sélection individuelle ou à la prévision du marché. Une seule crise, un début d'échantillon sans stock de titres hérité, la concentration et le choix après observation de la période limitent cette conclusion. Un témoin à exposition et concentration identiques serait utile. Aucun résultat de ce test n'est revendiqué ici.

## 9. Les 17 positions encore ouvertes fin 2019, Q14 et Q15

**Oumar** interroge les positions restantes après l'examen de la crise. Ce sont celles du **seuil mensuel strict de 10 %**, pas les lignes du 20 %. [cohorte.py](recherches/cohorte.py) reprend les 31 entrées antérieures à 2020 sur 24 sociétés, jusqu'à la première sortie mensuelle effective. Calcul brut individuel, dividendes inclus, sans réinvestissement dans un autre titre après sortie. Pour chaque achat, prendre la médiane des rendements complets, sur exactement les mêmes dates, des titres admissibles non détenus ce mois-là. La composition du groupe est figée à l'achat. Les médianes ci-dessous accordent le même poids à chaque épisode.

| Groupe | Gains depuis achat | Au-dessus de sa médiane témoin | Médiane titres | Médiane des médianes témoins |
|---|---:|---:|---:|---:|
| 31 entrées | 22 | 23 | 13,36 % | 2,56 % |
| 17 ouvertes fin 2019 | 11 | 11 | 34,68 % | 27,05 % |
| 13 en perte fin 2019 | 7 | 7 | 34,68 % | 32,53 % |

Pour les 17, six revendent au moins à la valeur prévue à l'achat, quatre en hausse sous cette valeur et sept à un cours stable ou inférieur. Pour les 13 en perte, seulement deux battent leurs témoins à fin 2019. Le passage de deux à sept est compatible avec un rattrapage partiel. Les durées propres aux sorties dépendent des prix et des révisions. La médiane des écarts individuels ne s'obtient pas en soustrayant les deux médianes du tableau.

**Bénéfices solides ?** Sur les 13, cinq utilisent encore le même exercice à fin 2019, trois ont un BPA en hausse, deux une baisse inférieure à celle du cours, un une baisse plus forte et deux un BPA Gordon indisponible. Parmi les huit à BPA inchangé ou en hausse, deux seulement finissent gagnants depuis l'achat. La reconduction du même exercice n'est pas une nouvelle preuve de stabilité. Le rebond n'établit pas que les fondamentaux étaient restés intacts.

**Horizons fixes proposés par ChatGPT après les ventes observées.** [robustness.py](recherches/robustness.py) ignore la vente et conserve chaque achat sur la durée indiquée avec les mêmes témoins initiaux. Pas de frais ni de rotation. Les 31 épisodes sont disponibles à chaque horizon.

| Mois après achat | Gains | Au-dessus du témoin | Médiane titres | Médiane témoins |
|---|---:|---:|---:|---:|
| 6 | 11 | 17 | −12,76 % | −5,10 % |
| 12 | 8 | 17 | −15,90 % | −16,22 % |
| 24 | 10 | 15 | −22,24 % | −23,12 % |
| 36 | 20 | 19 | 12,11 % | 42,40 % |
| 48 | 24 | 16 | 60,68 % | 53,78 % |
| 60 | 25 | 18 | 71,43 % | 39,52 % |

**Autre origine, fin décembre 2019.** Geler les 17 lignes et les 17 admissibles non détenus à cette date, même en cas de signal de vente ultérieur. En deux ans la médiane des 13 perdants atteint +85,46 % contre +42,84 % pour les témoins. Dix des treize et treize des dix-sept dépassent cette référence.

![Rebond individuel des treize positions en perte](recherches/rebond.svg)

Lecture — Entre fin 2019 et fin 2021, STBC aurait gagné 1 058,56 % en restant détenue, même si la règle de vente avait déclenché une sortie plus tôt.

![Nombre de positions dépassant les témoins entre fin 2019 et chaque fin d'année](recherches/horizons.svg)

Lecture — Sur les treize positions en perte fin 2019, neuf auraient dépassé la médiane des témoins en restant détenues jusqu'à fin 2025.

**Sensibilité au témoin.** De décembre 2019 à la sortie propre de chaque titre, dix sur treize dépassent la médiane des non-détenus de décembre, huit celle des non-détenus à l'entrée. [match.py](recherches/match.py) prend les trois témoins d'entrée les plus proches en rendement entre achat et décembre 2019. Huit sur treize battent ensuite leur médiane. De petits groupes, des témoins réutilisés et la sélection des perdants après coup limitent la portée de ce constat.

## 10. Vendre dès le franchissement, Q15

**Oumar, avant l'essai quotidien mais après avoir vu les sorties mensuelles.** Garder les 31 achats mensuels et comparer la clôture mensuelle d'origine, l'ouverture négociée après le signal mensuel et l'ouverture négociée après le premier signal quotidien. J+1 signifie la première séance ultérieure de volume et d'ouverture positifs. Le signal porte sur la clôture, jamais le plus haut intrajournalier. Cible du mois précédent ajustée des divisions, et le dernier jour du mois la plus basse des deux valeurs disponibles, ancienne et nouvelle. Sans valeur utilisable, pas de déclenchement. Les dividendes détachés jusqu'à la vente sont inclus. Pas de frais, pas de réemploi du capital libéré, pas de simulation d'un carnet d'ordres.

| Groupe | Clôture mensuelle | Ouverture après signal mensuel | Ouverture après signal quotidien |
|---|---:|---:|---:|
| 31 entrées, médiane et gains | 13,36 % · 22 | 17,01 % · 23 | 15,15 % · 23 |
| 17 ouvertes fin 2019 | 34,68 % · 11 | 33,12 % · 11 | 20,71 % · 11 |
| 13 en perte fin 2019 | 34,68 % · 7 | 33,12 % · 7 | 33,12 % · 7 |

Le contrôle quotidien avance 15 ventes. Par rapport à l'ouverture après signal mensuel, deux de ces 15 s'améliorent, douze se dégradent et une est inchangée. Sept ouvertures quotidiennes d'exécution sont sous la cible du signal. L'anticipation n'améliore pas la médiane. On ne peut pas déduire de ces épisodes ce que rapporterait un portefeuille réinvestissant immédiatement.

**Limite de reproduction.** Les dates ci-dessous et les rendements viennent du relevé historique `Gordon_BRVM_31_positions.csv`. Les fenêtres de séances conservées permettent de contrôler les déclenchements et les ouvertures correspondantes. Le script initial de recherche du premier franchissement n'a pas été retrouvé. [seances.py](recherches/seances.py) est un nouveau contrôle explicite sur le parquet du dépôt. Le fichier quotidien complet n'était pas disponible dans la copie locale de relecture. L'absence de franchissement plus précoce reste à vérifier, ainsi que le choix de la cible lors d'une révision de fin de mois. Les dates archivées sont conservées pour rendre toute divergence visible. Aucun cours ni volume brut n'est ajouté.

| Titre | Achat | Signal mensuel | Vente après mois | Signal quotidien | Vente après jour | Brut après mois (%) | Brut après jour (%) |
|---|---|---|---|---|---|---:|---:|
| SCRC | 2017-09 | 2018-02 | 2018-03-01 | 2017-12-29 | 2018-01-02 | 61,818 | 3,636 |
| BOAC | 2017-09 | 2023-10 | 2023-11-02 | 2017-12-22 | 2017-12-26 | 169,602 | 18,957 |
| BNBC | 2018-01 | 2018-07 | 2018-08-01 | 2018-07-10 | 2018-07-11 | 20,031 | 16,269 |
| BOAB | 2018-01 | 2021-09 | 2021-10-01 | 2021-09-30 | 2021-10-01 | 33,119 | 33,119 |
| SIBC | 2018-03 | 2018-07 | 2018-08-01 | 2018-07-31 | 2018-08-01 | 4,631 | 4,631 |
| ETIT | 2018-03 | 2022-06 | 2022-07-01 | 2022-06-30 | 2022-07-01 | -11,979 | -11,979 |
| BOAS | 2018-04 | 2018-07 | 2018-08-01 | 2018-07-31 | 2018-08-01 | 5,532 | 5,532 |
| BOAM | 2018-05 | 2018-07 | 2018-08-01 | 2018-07-31 | 2018-08-01 | 17,013 | 17,013 |
| SGBC | 2018-05 | 2018-07 | 2018-08-01 | 2018-07-31 | 2018-08-01 | 3,827 | 3,827 |
| BOABF | 2018-05 | 2018-12 | 2019-01-02 | 2018-08-03 | 2018-08-08 | 10,374 | 6,952 |
| SOGC | 2018-05 | 2019-04 | 2019-05-02 | 2019-04-30 | 2019-05-02 | -25,756 | -25,756 |
| STBC | 2018-05 | 2023-01 | 2023-02-01 | 2023-01-31 | 2023-02-01 | 232,617 | 232,617 |
| ECOC | 2018-06 | 2025-10 | 2025-11-03 | 2025-10-30 | 2025-10-31 | 463,182 | 459,641 |
| SGBC | 2018-09 | 2021-05 | 2021-06-01 | 2021-05-28 | 2021-05-31 | -6,218 | -6,218 |
| SIBC | 2018-09 | 2026-06 | 2026-07-01 | 2026-06-01 | 2026-06-02 | 1232,67 | 1174,207 |
| BOAM | 2018-09 | 2019-04 | 2019-05-02 | 2019-04-24 | 2019-04-25 | 45,5 | 40,0 |
| PALC | 2018-10 | 2021-05 | 2021-06-01 | 2021-05-31 | 2021-06-01 | 75,0 | 75,0 |
| BOAS | 2018-10 | 2021-10 | 2021-11-02 | 2021-08-16 | 2021-08-17 | 80,648 | 60,241 |
| NSBC | 2018-11 | 2019-06 | 2019-07-01 | 2019-06-28 | 2019-07-01 | -43,089 | -43,089 |
| SDSC | 2019-01 | 2021-08 | 2021-09-01 | 2021-08-31 | 2021-09-01 | 36,063 | 36,063 |
| BOABF | 2019-03 | 2021-09 | 2021-10-01 | 2021-09-22 | 2021-09-23 | 64,695 | 55,712 |
| PRSC | 2019-05 | 2019-11 | 2019-12-04 | 2019-11-08 | 2019-11-12 | 56,855 | 38,845 |
| BOAM | 2019-06 | 2022-03 | 2022-04-01 | 2022-03-31 | 2022-04-01 | -22,364 | -22,364 |
| NSBC | 2019-07 | 2019-12 | 2020-01-07 | 2019-12-10 | 2019-12-11 | 81,667 | 15,152 |
| TTLS | 2019-07 | 2020-06 | 2020-07-01 | 2019-12-24 | 2019-12-26 | 0,357 | 20,714 |
| UNXC | 2019-07 | 2021-05 | 2021-06-01 | 2021-05-31 | 2021-06-01 | -35,952 | -35,952 |
| ONTBF | 2019-07 | 2020-02 | 2020-03-02 | 2020-02-28 | 2020-03-02 | -26,829 | -26,829 |
| TTLC | 2019-08 | 2019-09 | 2019-10-02 | 2019-09-30 | 2019-10-02 | 7,17 | 7,17 |
| CFAC | 2019-09 | 2020-05 | 2020-06-02 | 2019-10-18 | 2019-10-21 | 1,266 | 6,329 |
| SMBC | 2019-09 | 2020-04 | 2020-05-04 | 2020-04-30 | 2020-05-04 | -31,081 | -31,081 |
| BOAN | 2019-11 | 2019-12 | 2020-01-02 | 2019-12-10 | 2019-12-11 | 20,893 | 19,821 |

## 11. Ce que Claude devrait vérifier en priorité

1. **Chronologie**. Un message de +10 % est retrouvé avant la première grille. Pour le 20 %, aucun engagement daté comme choix principal avant la grille n'a été retrouvé. La remarque ultérieure d'Oumar était exactement « On a bien fixé le seuil de 20% avant d'avoir vue les resultat non ». La réponse affirmative initiale de ChatGPT était trop forte.
2. **Nombre d'essais**. La seule table de la section 7 contient 27 configurations par version, dont des références, des doublons économiques et des exécutions sans frais. S'y ajoutent les grilles symétriques, les règles asymétriques, plafonds, calendriers, sorties différées, bandes de stabilité, sous-périodes, exclusions, témoins, horizons, distributions et variantes d'exécution. Les mêmes titres et les mêmes rendements reviennent souvent. Ni un nombre exact de tests indépendants ni un inventaire certifié des essais perdus ne sont disponibles. La mise à jour b427 corrige des données sur le même historique et ne crée pas un test hors échantillon.
3. **Exécution**. Refaire le mode direct, le raccord SEMC, l'arrondi des lots et les 31 premiers franchissements. Vérifier en particulier les mois de révision simultanée du cours et de V, et les fenêtres où la valeur disparaît. Une position gelée n'est pas nécessairement négociable.
4. **Conclusion proposée pour la revue**. Garder la comparaison mensuelle et la dépendance à SCRC à côté de tout chiffre sur la crise. Le suivi des 17 et le rôle des révisions éclairent la différence entre prix cible et gain effectivement encaissé. Les interprétations causales sur la crise, la cyclicité et les « vraies décotes » restent des hypothèses. Pour les départager, fixer la règle, le témoin et la mesure de succès avant de regarder une période nouvelle.

Aucun texte du papier n'est remplacé par cette note. Les graphiques sont destinés à la revue.

## 12. Distribution, risque et diversification économique

**Résultat à discuter.** Quand on ajoute la part distribuée au bénéfice sur cours déjà ajusté du risque, le portefeuille est moins concentré par famille d’activité pendant **131 mois sur 142**, mais plus concentré par pays de rattachement pendant **120 mois sur 142**. Le premier résultat répond à la question sectorielle d’Oumar. Le second montre pourquoi on ne peut pas conclure à une protection générale contre une crise. Ces essais concernent le **classement de dix titres par tranche** de la v28. Les seuils d’achat de 10 % et 20 % ne sont pas appliqués ici.

### 12.1. Origine des questions et ordre des essais

**Q16 · Oumar, après la comparaison des classements de la v28, avant les calculs de diversification**

> Pendant que claude verifie je me suis aussi demandé genre on vois que le risque et la distribution change de pres de 40% la distribution mais est ce que ça aide a mieux se diversifier et mathematiquement est ce que ça fait sens même

Les 38,10 % de l’annexe D.4 mesurent le capital moyen à déplacer pour passer du bénéfice sur cours à Gordon complet. Ils combinent le risque et la distribution. En partant du modèle déjà ajusté du risque, la distribution seule déplace 28,99 % du capital.

Après la première comparaison, ChatGPT a proposé de séparer la volatilité des titres, leurs corrélations et l’exposition bancaire. Oumar a répondu « OK vas y ». Le contrôle de mai 2021 est venu après examen des contributions des titres.

**Q17 · Oumar, après les mesures de volatilité, avant les chocs et les plafonds**

> Justement c'est ça que je voulais savoir mathematiquement 2 société peuvent presenter le même risque mais economquement avoir plus de poids repartie entre plusieurs secteur diversifie le risque systemique

ChatGPT a proposé les quatre contrôles suivants avant leur calcul. Oumar a répondu « Ok vas y ».

> - Mesurer la concentration sectorielle chaque mois avec l'indice de Herfindahl-Hirschman.
> - Mesurer la concentration géographique par pays.
> - Simuler des chocs sectoriels identiques sur les quatre variantes du modèle.
> - Comparer Gordon à la variante sans distribution à laquelle on impose directement une contrainte de diversification sectorielle.

Le choc bancaire de 30 % avait déjà servi d’exemple. La grille de trois à sept titres et le contrôle à quotas identiques ont été choisis par ChatGPT sur un historique déjà examiné. Aucun engagement préalable sur ces paramètres. Toutes ces analyses sont exploratoires.

### 12.2. Règles et reproduction

[Calculs](recherches/diversification.py) et [graphiques](recherches/figures_diversification.py). Depuis la racine de cette branche, avec Python, NumPy, pandas et matplotlib, lancer les commandes suivantes. Le dossier de sortie des CSV est facultatif.

```bash
python recherches/diversification.py --csv /tmp/gordon_diversification
python recherches/figures_diversification.py
```

Le premier script écrit sept tables locales. `poids.csv` donne les poids des titres après décision et avant rendement. `mensuel.csv` associe chaque décision au mois de rendement suivant et contient la richesse, les expositions et les indices de concentration. `synthese.csv`, `risque.csv`, `fenetres.csv`, `ecarts.csv` et `chocs_pct.csv` fournissent les contrôles agrégés. Rendements mensuels et poids en fractions, rendements et volatilités de synthèse en pourcentage. Le second script repart des calculs et régénère les quatre SVG. Les deux scripts lisent uniquement les fichiers de la branche.

**Univers et règles.** Les mêmes 44 sociétés potentielles, listes mensuelles d’admissibilité de `verification/seuils/eligible.json`, dates, commissions et trois tranches de la section 2 sont utilisées pour tous les portefeuilles. La première décision est prise fin janvier 2015 et la dernière fin octobre 2026. Les 142 rendements vont de février 2015 à novembre 2026. Pour chaque tranche révisée, priorité aux anciens titres encore dans les quinze premiers, puis complément dans l’ordre du score jusqu’à dix titres de 10 % chacun. Vente des autres titres. Les poids dérivent entre révisions. Le script vérifie que tous les rendements utilisés pour les positions détenues sont disponibles.

| Code | Score décroissant | Interprétation |
|---|---|---|
| E | BPA / cours | Bénéfice sur cours |
| Ed | E × d | Ajout de la part distribuée |
| ER | E / (β × prime de risque) | Ajout du risque seul |
| G | ER × d | Gordon complet |

Le facteur commun 1 + taux sans risque ne change pas l’ordre mensuel. Retirer d du score conserve l’univers valorisable de Gordon. Le script reconstruit les portefeuilles à partir des composantes, puis compare les quatre rendements annualisés à `verification/ablation.csv` et la trajectoire entière de G à `contre_calcul/richesse.csv`. Ces rapprochements contrôlent l’implémentation, sans valider de façon indépendante les données financières.

| Passage | Titres communs sur dix par tranche | Capital à déplacer |
|---|---:|---:|
| E → Ed | 5,64 | 43,18 % |
| E → ER | 7,55 | 23,64 % |
| Ed → G | 6,42 | 35,95 % |
| ER → G | 7,09 | 28,99 % |
| E → G | 6,11 | 38,10 % |

Le capital à déplacer est la moitié de la somme des écarts absolus de poids agrégés, calculée chaque mois puis moyennée. Le chevauchement des titres est calculé séparément dans chaque tranche. Ces différences ne s’additionnent pas. Les rendements mensuels nets de E et G présentent une corrélation de 0,861. À titre illustratif, leur combinaison mensuelle moitié-moitié donne 19,43 % par an, 19,90 % de volatilité et 13,33 titres effectifs, hors coût de réallocation entre stratégies. Les quatre autres combinaisons des lignes du tableau sont également imprimées par le script.

### 12.3. Secteurs et pays

Pour chaque mois, agréger les poids par groupe. L’indice de Herfindahl-Hirschman est la somme des carrés de ces poids. Le nombre effectif est l’inverse de cet indice à chaque date. Le tableau présente les moyennes mensuelles des deux mesures séparément. Quatre familles de même poids donnent un HHI de 0,25 et quatre familles effectives. Le regroupement, assez large, suit `calculs_papier/familles_v8.csv`.

| Règle | Titres effectifs | HHI familles | Familles effectives | HHI pays | Pays effectifs | Côte d’Ivoire |
|---|---:|---:|---:|---:|---:|---:|
| E | 11,15 | 0,454 | 2,39 | 0,411 | 2,56 | 59,69 % |
| Ed | 11,10 | 0,330 | 3,12 | 0,364 | 3,05 | 54,08 % |
| ER | 10,83 | 0,562 | 1,92 | 0,458 | 2,32 | 64,30 % |
| G | 10,87 | 0,434 | 2,57 | 0,533 | 2,04 | 69,62 % |

| Poids moyen | E | Ed | ER | G |
|---|---:|---:|---:|---:|
| Agro-industrie | 16,22 % | 17,61 % | 15,62 % | 17,26 % |
| Banques et finance | 59,35 % | 37,01 % | 70,17 % | 54,99 % |
| Industrie, distribution, services | 17,43 % | 17,92 % | 9,57 % | 14,24 % |
| Énergie, télécoms et eau | 7,00 % | 27,46 % | 4,64 % | 13,51 % |

![Écart mensuel de concentration entre Gordon et ER par famille et par pays](recherches/div_concentration.svg)

Lecture — Une barre sous zéro indique que l’ajout de la distribution a réduit la concentration du portefeuille ce mois-là.

De ER à G, le HHI sectoriel moyen baisse de 22,83 % et le HHI géographique moyen augmente de 16,41 %. La part des mois où les banques dépassent 60 % du capital passe de 80,3 % à 30,3 %. Les résultats dépendent du point de départ. De E à Ed, l’ajout de d réduit les deux indices moyens.

**Géographie.** Le pays de rattachement provient du tableau des sociétés de `papier/annexes.tex`. Sur les 44 sociétés, 31 sont rattachées à la Côte d’Ivoire, dont 25 des 29 hors banques et finance. Les banques donnent accès à plusieurs autres pays. En remplaçant une banque par un industriel ivoirien, on peut donc réduire une concentration et en augmenter une autre.

**Contrôle des groupes multinationaux.** Pour ETIT, ORGT et SNTS, répartir mensuellement leur poids selon les coefficients de PIB de `reproduction/pond_pays/crp_holdings_pib_mensuel.csv` ramenés à une somme de un. Les HHI géographiques moyens de E, Ed, ER et G valent alors 0,408, 0,356, 0,457 et 0,530. De ER à G, la hausse persiste sur 120 mois. Les poids ivoiriens correspondants sont 60,07 %, 54,24 %, 64,69 % et 69,79 %. Le PIB fournit une approximation. Les ventes, prêts et actifs réellement exposés à chaque pays peuvent se répartir autrement.

### 12.4. Scénarios de choc et justification mathématique

ChatGPT applique une baisse isolée de 30 % aux titres du groupe désigné, les autres cours restant inchangés. À chaque date, la perte est égale à 30 % du poids du groupe. On moyenne ces pertes sans les capitaliser. Les cinq scénarios sont distincts et se recouvrent.

| Groupe touché | E | Ed | ER | G |
|---|---:|---:|---:|---:|
| Agro-industrie | −4,87 % | −5,28 % | −4,69 % | −5,18 % |
| Banques et finance | −17,80 % | −11,10 % | −21,05 % | −16,50 % |
| Industrie, distribution, services | −5,23 % | −5,38 % | −2,87 % | −4,27 % |
| Énergie, télécoms et eau | −2,10 % | −8,24 % | −1,39 % | −4,05 % |
| Côte d’Ivoire, rattachement | −17,91 % | −16,22 % | −19,29 % | −20,89 % |

![Pertes simulées pour ER et Gordon lors de cinq chocs isolés](recherches/div_chocs.svg)

Lecture — Une baisse de 30 % des seules banques et sociétés financières aurait coûté en moyenne 16,50 % au portefeuille Gordon.

Si chaque famille est exposée à un choc de même variance σ², avec une sensibilité unitaire et des chocs non corrélés, la variance de la composante sectorielle du portefeuille vaut σ² × HHI. La diminution de 22,83 % s’applique à cette composante sous ces hypothèses. Avec des chocs corrélés ou d’amplitudes différentes, la variance dépend de toute leur matrice de covariance. Le HHI ne mesure ni la contagion d’une crise systémique ni la sensibilité au marché commun. Aucun de ces scénarios ne simule les effets d’une contraction du crédit sur les entreprises non financières.

### 12.5. La volatilité plus faible vient-elle de la diversification ?

**Comparaison des risques.** Volatilité annualisée par l’écart-type mensuel d’échantillon multiplié par √12. Déviation baissière égale à la racine de douze fois la moyenne sur tous les mois des carrés des rendements négatifs, les gains étant mis à zéro. Repli maximal depuis le précédent sommet de richesse, mise initiale incluse. Résultats nets.

| Règle | Rendement annuel | Volatilité | Déviation baissière | Pire mois | Repli maximal | Vol. 2016–19 | Vol. 2020–26 |
|---|---:|---:|---:|---:|---:|---:|---:|
| E | 19,93 % | 21,57 % | 9,93 % | −11,97 % | −50,59 % | 22,45 % | 20,81 % |
| Ed | 19,75 % | 21,42 % | 9,87 % | −10,42 % | −42,34 % | 23,78 % | 20,05 % |
| ER | 22,61 % | 20,64 % | 9,64 % | −11,19 % | −46,11 % | 21,62 % | 20,09 % |
| G | 18,62 % | 19,68 % | 9,76 % | −12,61 % | −42,28 % | 23,01 % | 17,72 % |

**Volatilités et corrélations connues à la révision.** Pour chaque date, reprendre les 12, 24 ou 36 rendements mensuels se terminant au mois de décision. Conserver les titres détenus avec série complète et non constante, renormaliser les poids disponibles. Moyenne pondérée des volatilités individuelles annualisées et moyenne des corrélations des paires distinctes pondérées par le produit des poids. Puis moyenne simple sur les dates calculables.

| Règle | Vol. 12 mois | Corr. 12 mois | Vol. 24 mois | Corr. 24 mois | Vol. 36 mois | Corr. 36 mois |
|---|---:|---:|---:|---:|---:|---:|
| E | 33,62 % | 0,172 | 34,92 % | 0,168 | 36,60 % | 0,184 |
| Ed | 34,49 % | 0,185 | 35,01 % | 0,183 | 36,76 % | 0,195 |
| ER | 33,57 % | 0,176 | 34,16 % | 0,166 | 35,49 % | 0,175 |
| G | 33,04 % | 0,182 | 34,27 % | 0,176 | 35,68 % | 0,185 |

**Correction du premier calcul de ChatGPT.** Septembre 2013, première ligne du fichier de rendements, est vide. Les fenêtres de 24 mois en août 2015 et de 36 mois en août 2016 ne contiennent donc aucun titre ayant un historique complet. Une somme sur un tableau vide avait donné une volatilité de zéro au lieu d’une valeur manquante. Les moyennes corrigées portent sur 142, 134 et 122 dates. À 24 mois les chiffres communiqués initialement étaient 34,66 %, 34,75 %, 33,91 % et 34,02 %. Cette correction ne change ni les corrélations ni les rendements de portefeuille. Les titres de G sont légèrement moins volatils que ceux de E sur ces fenêtres, mais leurs corrélations moyennes sont un peu plus élevées.

**Décomposition comptable.** Pour chaque titre, multiplier son poids de début de période par son rendement mensuel. La matrice de covariance de ces contributions, zéros compris hors détention, donne la variance brute du portefeuille par somme de ses éléments. Unité des deux dernières colonnes, points de pourcentage au carré annualisés.

| Règle | Volatilité brute | Somme des variances | Somme des covariances hors diagonale |
|---|---:|---:|---:|
| E | 21,58 % | 191,12 | 274,72 |
| Ed | 21,43 % | 188,98 | 270,19 |
| ER | 20,64 % | 182,36 | 243,75 |
| G | 19,74 % | 126,38 | 263,18 |

Dans le passage de ER à G, la somme des covariances des contributions augmente. La baisse de variance se situe dans la diagonale. Ces composantes incorporent la variation des poids et les périodes de détention. Elles ne permettent pas d’isoler à elles seules un risque spécifique ou un risque de marché.

**Neutralisation du poids bancaire.** Chaque mois, conserver les proportions internes des titres financiers et des autres titres de G, en ramenant les deux groupes aux poids de E. Sans frais de cette réallocation hypothétique, la volatilité brute de G passe de 19,74 % à 19,68 %, contre 21,58 % pour E. Dans l’autre sens, E aux poids bancaires de G atteint 21,40 %. Le poids bancaire seul explique peu l’écart observé dans ce contrôle.

**Sensibilité à mai 2021.** STBC gagne 208,93 % ce mois-là. Son poids avant rendement diffère fortement. Recalculer la volatilité nette en retirant ce seul mois de la série, sans modifier les achats ultérieurs.

| Règle | Poids de STBC | Rendement du portefeuille en mai | Volatilité sans mai 2021 |
|---|---:|---:|---:|
| E | 12,98 % | 34,16 % | 19,43 % |
| Ed | 12,99 % | 33,56 % | 19,35 % |
| ER | 12,84 % | 32,04 % | 18,72 % |
| G | 3,58 % | 14,94 % | 19,36 % |

![Volatilité nette avec et sans mai 2021](recherches/div_mai.svg)

Lecture — En retirant mai 2021, la volatilité du portefeuille sans distribution devient inférieure à celle de Gordon complet.

Entre E et G, l’écart passe de 1,88 à 0,07 point. Le retrait concerne tout le mois, pas seulement STBC. Il s’agit d’un diagnostic après observation d’une forte hausse. Mai 2021 reste dans le résultat principal.

**Incertitude.** Le script tire 10 000 fois douze blocs circulaires de douze mois, tronqués à 142 observations, avec les mêmes indices pour les deux stratégies et la graine 32. Les quantiles 2,5 % et 97,5 % des écarts de volatilité annualisée valent −5,73 et +1,88 points pour G moins E, −4,46 et +2,30 pour G moins ER. Les deux intervalles englobent zéro. Cette simulation rééchantillonne les rendements observés, sans réestimer les modèles ni corriger la multiplicité des tests.

### 12.6. Peut-on remplacer la distribution par une limite sectorielle ?

**Premier contrôle proposé par ChatGPT.** Garder le score ER. À chaque révision, parcourir les anciens titres encore dans les quinze premiers par rang, puis les autres candidats par rang. Sauter un titre dès que sa famille a atteint le nombre maximal autorisé dans la tranche. Dix lignes ont toujours pu être constituées. Les plafonds portent sur le nombre de lignes à la révision. Leurs poids agrégés fluctuent ensuite.

**Second contrôle.** Relever, à chaque date et pour chaque tranche révisée, les quatre nombres de titres effectivement choisis par G. Réutiliser ces quotas avec le score ER et les anciennes positions propres au portefeuille témoin. Le script vérifie l’égalité des quatre nombres à chaque révision. Les poids peuvent diverger entre les révisions. Cette règle utilise les choix sectoriels de Gordon et ne constitue donc pas une stratégie autonome sans information sur d.

| Règle | Net annuel | Volatilité | Repli maximal | Cumul 2016–19 | Familles effectives | Pays effectifs |
|---|---:|---:|---:|---:|---:|---:|
| ER sans plafond | 22,61 % | 20,64 % | −46,11 % | −22,86 % | 1,92 | 2,32 |
| ER, 7 titres maximum | 20,63 % | 20,82 % | −49,58 % | −31,28 % | 2,12 | 2,18 |
| ER, 6 | 20,00 % | 21,72 % | −52,92 % | −36,49 % | 2,37 | 1,99 |
| ER, 5 | 17,83 % | 21,96 % | −55,83 % | −40,06 % | 2,76 | 1,85 |
| ER, 4 | 18,21 % | 22,30 % | −57,91 % | −41,09 % | 3,19 | 1,74 |
| ER, 3 | 17,75 % | 22,61 % | −57,43 % | −39,20 % | 3,71 | 1,75 |
| ER, quotas de G | 17,74 % | 19,21 % | −47,31 % | −30,28 % | 2,57 | 2,08 |
| G | 18,62 % | 19,68 % | −42,28 % | −22,59 % | 2,57 | 2,04 |

![Rendement des cinq plafonds et du témoin aux quotas de Gordon](recherches/div_plafonds.svg)

Lecture — En limitant chaque famille à quatre titres sur dix, le portefeuille sans distribution aurait perdu 41,09 % entre 2016 et 2019.

Les cinq plafonds réduisent le rendement historique de ER et aggravent sa perte cumulée pendant la baisse. Avec les quotas de G, le poids bancaire moyen atteint 55,02 % contre 54,99 % pour G. L’avance annuelle de ER sur G, de 3,99 points sans contrainte, devient un retard de 0,88 point. Sur les différences de rendements mensuels, le t de Newey-West à trois retards vaut +1,22 pour ER moins G et −0,47 pour ER avec quotas moins G. Aucune des deux comparaisons n’établit une supériorité durable.

### 12.7. Avis soumis à Claude

L’ajout de d à ER a réduit la concentration sectorielle tout en augmentant la concentration géographique. La structure de la cote fournit une explication plausible. L’avantage de rendement historique de ER disparaît avec les quotas de G. Ce contrôle modifie aussi les sociétés retenues, les sorties et les frais. Il ne suffit donc pas à attribuer causalement l’écart aux secteurs. Les résultats de volatilité dépendent fortement de mai 2021.

Pour la revue, vérifier en priorité la définition des quatre familles, les quotas à chaque révision et le traitement des historiques incomplets. Les scénarios illustrent des expositions à des chocs isolés. Ils n’établissent aucune protection contre une crise systémique. Aucun changement de modèle principal n’est proposé.
