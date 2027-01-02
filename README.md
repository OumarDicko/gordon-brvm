# Le modèle de Gordon apporte-t-il de l'information à la BRVM ?

> **Contrôles complémentaires.** Les sections 4 et 9 partagent les dix places entre les ex æquo. Gordon devance la cote sept années sur douze pour les dix meilleurs rendements et évite davantage le dernier tiers les douze années. À exposition mensuelle identique, la cote liquide rapporte 16,98 % par an après commissions, contre 17,70 % pour Gordon.

> **Mise à jour du 30 décembre 2026.** Le portefeuille avec marge est maintenant comparé d'abord à la cote liquide, c'est-à-dire tous les titres échangés au moins cinq séances dans le mois, valorisés ou non : 17,70 % par an contre 18,99 %, un écart non significatif, avec une perte maximale de 34,28 % contre 52,00 %. L'univers éligible reste en second (15,86 %). Les valorisations et le classement ne changent pas. Nouveau script : `verification/contre_cote_liquide.py`. [Version précédente](https://github.com/OumarDicko/gordon-brvm/tree/3b489ec).

> **Mise à jour du 29 décembre 2026.** 50 dates de publication corrigées et 110 ajoutées (`donnees/dates_verifiees.csv`, 896 documents, avec la source de chaque date). Tous les calculs, le texte, les tableaux et les figures sont refaits. Le portefeuille avec marge rapporte 17,70 % par an au lieu de 17,52 %, l'univers 15,86 % au lieu de 15,94 %. Les conclusions ne changent pas. [Version précédente](https://github.com/OumarDicko/gordon-brvm/tree/838247e).

Code et données du papier SANKORE (Oumar Dicko, décembre 2026). Le papier applique le modèle de Gordon de la même façon aux sociétés de la BRVM qui versent un dividende, de 2015 à 2026, et mesure l'information qu'il apporte sur leurs rendements futurs.

[Article, 14 pages](<papier/Le modèle de Gordon apporte-t-il de l information à la BRVM.pdf>) · [Annexes techniques, 11 pages](<papier/Le modèle de Gordon apporte-t-il de l information à la BRVM - Annexes.pdf>) · [D'où vient chaque chiffre](verification/LISEZMOI.md)

Le classement est jugé sur le rendement du mois suivant. Le portefeuille principal achète un titre quand Gordon l'estime plus de 10 % au-dessus de son cours, avec 10 % du capital au plus par titre, et le vend quand le cours rejoint la valeur. Les achats et les ventes se décident chaque fin de mois, et les poids sont remis à égalité chaque trimestre. Les dix premiers titres servent de comparaison.

## Organisation

| Dossier | Contenu |
|---|---|
| `papier/` | Source LaTeX du papier (`gordon_brvm_xelatex.tex` et `annexes_xelatex.tex`), figures (`fig/`, `figA/`) et scripts qui les produisent à partir des fichiers de calcul (`figures.py`, `figures_annexes.py`) |
| `brvm_ddm/` | Références des sociétés (pays, banque ou non, secteur de Damodaran, nombre d'actions) et lecture datée des comptes |
| `donnees/` | Un classeur, `donnees_papier.xlsx` : une feuille par table (comptes par document avec leur emplacement dans le PDF, dates de publication, éléments non courants, totaux reconstitués, part du groupe de Sonatel, Oragroup et ETI) et une feuille `lisez_moi` qui décrit chacune |
| `moteur_papier/` | Le moteur de valorisation : `lancer_base.py` produit les valorisations mensuelles d'une version du modèle |
| `reproduction/` | Données d'entrée lues par le moteur : cours, dividendes, opérations sur le capital, bêtas et primes de Damodaran, taux, et les valorisations produites (`moteur/variantes_base/`) |
| `calculs_papier/` | Calculs des portefeuilles, corrélations, coût d'impact et familles de secteurs (`calc_v8.py`, `calc_v8b.py`, `secteurs_v8.py`, `neutre_s15.py`) |
| `contre_calcul/` | Contre-calcul indépendant des portefeuilles (`audit.py`), qui vérifie l'égalité avec `calculs_papier` à 10⁻¹⁰ près, et tests complémentaires (`extensions/tests.py`) |
| `verification/` | Un script par groupe de chiffres du papier ; `verification/LISEZMOI.md` dit d'où vient chaque chiffre |
| `outils/` | Scripts qui préparent les feuilles de `donnees/donnees_papier.xlsx` à partir de la base propre des états financiers (`regenerer_donnees.py`, `dettes_et_credits.py`) ; seuls ces scripts lisent la base, ceux du papier ne lisent que le dépôt |

## Refaire les calculs

Prérequis complémentaires : LibreOffice (`soffice`), XeLaTeX, Latin Modern Roman et les paquets de `papier/preambule.tex`. Les coefficients d’impact proviennent de carnets privés.

Depuis la racine du dépôt, avec Python 3.12 ou 3.13 et les versions de `requirements.txt` (`pip install -r requirements.txt`) :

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
python verification/un_seul_etat.py
python verification/seuils/eligibles.py       # titres éligibles de chaque mois, à refaire quand les valorisations changent
python verification/seuils/calcul.py
python verification/seuils/complements_seuils.py
python verification/seuils/rebond_2019.py
python verification/seuils/rang_du_seuil.py    # classement à douze mois des titres au-dessus de la marge (version précédente)
python verification/poids_banques.py           # part des banques selon le classement (annexe D.2)
python verification/parts_et_betas.py          # part distribuée et bêta médians par famille (annexe D.2)
python verification/complements_v28.py
python verification/portefeuille_marge.py      # portefeuille avec marge (section 5)
python verification/mois_suivant.py            # tests du mois suivant (sections 4, 6 et 7)
python verification/fortes_hausses.py         # dix places partagées et signes annuels
python verification/exposition_comparable.py  # témoin à exposition mensuelle identique
python verification/ventes_sans_gain.py        # cinq groupes, ventes et changements de valeur
python verification/controles_marge.py         # risque, retraits, frais, exécution, impact
python verification/contre_cote_liquide.py    # portefeuille contre la cote liquide : risque, années, retraits, impact, exécution (section 5)
python verification/mois_suivant_variantes.py  # autres bénéfices, dates imputées
python verification/mois_suivant_retraits.py   # sans une société, sans une année
python papier/figures.py && python papier/figures_annexes.py
cd papier
for passe in 1 2; do for document in annexes_xelatex gordon_brvm_xelatex; do   # l'article lit les pages des annexes
  xelatex -halt-on-error "$document.tex" || exit 1
done; done
cp gordon_brvm_xelatex.pdf "Le modèle de Gordon apporte-t-il de l information à la BRVM.pdf"
cp annexes_xelatex.pdf "Le modèle de Gordon apporte-t-il de l information à la BRVM - Annexes.pdf"
```

La durée dépend du processeur et des démarrages de LibreOffice.

## Règles de calcul

- **Date de chaque valeur** : le modèle retient les publications disponibles à la date considérée. En l’absence de date propre, la première date connue de l’exercice est imputée (annexe A.7). Une société n'est valorisée qu'à partir de sa première publication de comptes à la BRVM.
- **Périmètre** : comptes consolidés, part du groupe, quand la société en publie ; sinon comptes sociaux. Quand la part du groupe n'est pas imprimée, le total consolidé est gardé et sa source le dit.
- **Modèle principal** : Gordon sur le dernier résultat courant publié, c'est-à-dire le résultat net part du groupe sans les éléments hors activités ordinaires, sans le résultat exceptionnel du plan bancaire de 1996 et sans les lignes non courantes listées dans la feuille `non_courants` de `donnees/donnees_papier.xlsx`. Part distribuée : médiane, sur les exercices connus (cinq au plus), du dividende rapporté au résultat courant. Croissance stable égale au taux sans risque.
- **Coût des fonds propres** : $k_e = r_f + \beta(ERP + CRP)$, avec le bêta sectoriel mondial de Damodaran, recalculé avec la dette de la société hors provisions, la prime d'un marché mature et la prime pays de Damodaran, et le taux à dix ans de la zone euro AAA.

## Sources des données

- Cours, dividendes, fractionnements et attributions : bases publiques de l'auteur sur Hugging Face (`OumarDicko/brvm-prix-historiques`, `OumarDicko/brvm-dividendes`, `OumarDicko/brvm-fractionnements`).
- États financiers : base harmonisée des états financiers des sociétés de la BRVM, exercices 2013 à 2025 (`OumarDicko/brvm-etats-financiers`).
- Bêtas sectoriels, primes de risque : fichiers annuels d'Aswath Damodaran, gardés tels quels dans `reproduction/damo/`.
- Taux sans risque : Banque centrale européenne. Produit intérieur brut : Banque mondiale.

## Licence
- **Code** : licence MIT (`LICENSE`).
- **Papier et données de l'auteur** : Creative Commons Attribution 4.0 (`LICENSE-PAPIER-DONNEES.md`), avec la citation à reprendre.
- **Exclus** : les fichiers d'Aswath Damodaran et les données d'autres sources, qui gardent leurs propres conditions.
