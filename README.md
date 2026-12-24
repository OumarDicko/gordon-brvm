# Le modèle de Gordon apporte-t-il de l'information à la BRVM ?

Code et données du papier SANKORE (Oumar Dicko, décembre 2026). Le papier applique le modèle de Gordon de la même façon aux sociétés de la BRVM qui versent un dividende, de 2015 à 2026, et mesure l'information qu'il apporte sur les rendements des douze mois suivants.

**Version 30 · décembre 2026 · base b427**

[Article, 14 pages](papier/Gordon_BRVM.pdf) · [Annexes techniques, 19 pages](papier/Gordon_BRVM_Annexes.pdf) · [Calculs et révisions](verification/LISEZMOI.md)

[Changements de la v28](verification/CHANGEMENTS_V28.md) · [Revue des seuils et des figures](verification/seuils/LISEZMOI.md) · [Comparaison historique des figures de la v27](papier/Comparaison_figures.pdf)

Cette édition reprend la [v26 de référence](https://github.com/OumarDicko/brvm-ddm/tree/b0ea014b57feedf5e1f333e85152c911b467da18). Les deux PDF se compilent séparément. Les graphiques utilisent le noir, le gris et le blanc. Les 15 références de résultat corrigées ne changent aucune valorisation. Les résultats des tests exploratoires et leurs limites figurent dans les annexes B et E. Le portefeuille avec marge est présenté dans la section 8 et l'annexe C.9.

## Organisation

| Dossier | Contenu |
|---|---|
| `papier/` | Source LaTeX du papier (`gordon_brvm_xelatex.tex` et `annexes_xelatex.tex`), figures (`fig/`, `figA/`) et scripts qui les produisent à partir des fichiers de calcul (`figures_texte.py`, `figures_annexes.py`, `figures_v27.py`, `figures_lecture.py`, `figures_banques_et_marge.py`) |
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
python verification/seuils/calcul.py
python verification/seuils/complements_seuils.py
python verification/seuils/rebond_2019.py
python verification/seuils/rang_du_seuil.py    # classement à douze mois des titres au-dessus de la marge (annexe C.9)
python verification/poids_banques.py           # part des banques selon le classement (figure 10)
python verification/parts_et_betas.py          # part distribuée et bêta médians par famille (section 6)
python verification/complements_v28.py
cd papier && python figures_texte.py && python figures_annexes.py && python figures_v27.py && python figures_lecture.py && python figures_banques_et_marge.py
for document in gordon_brvm_xelatex annexes_xelatex; do
  xelatex -halt-on-error "$document.tex" && xelatex -halt-on-error "$document.tex" || exit 1
done
cp gordon_brvm_xelatex.pdf Gordon_BRVM.pdf
cp annexes_xelatex.pdf Gordon_BRVM_Annexes.pdf
```

La durée dépend du processeur et des démarrages de LibreOffice. Le test des retraits simule 9 000 tirages.

## Règles de calcul

- **Date de chaque valeur** : le modèle retient les publications disponibles à la date considérée. En l’absence de date propre, la première date connue de l’exercice est imputée (annexe A.7). Une société n'est valorisée qu'à partir de sa première publication de comptes à la BRVM.
- **Périmètre** : comptes consolidés, part du groupe, quand la société en publie ; sinon comptes sociaux. Quand la part du groupe n'est pas imprimée, le total consolidé est gardé et sa source le dit.
- **Modèle principal** : Gordon sur le dernier résultat courant publié, c'est-à-dire le résultat net part du groupe sans les éléments hors activités ordinaires, sans le résultat exceptionnel du plan bancaire de 1996 et sans les lignes non courantes listées dans la feuille `non_courants` de `donnees/donnees_papier.xlsx`. Part distribuée : médiane, sur les exercices connus (cinq au plus), du dividende rapporté au résultat courant. Croissance stable égale au taux sans risque.
- **Coût des fonds propres** : $k_e = r_f + \beta(ERP + CRP)$, avec le bêta sectoriel mondial de Damodaran, la prime d'un marché mature et la prime pays de Damodaran, et le taux à dix ans de la zone euro AAA.

## Sources des données

- Cours, dividendes, fractionnements et attributions : bases publiques de l'auteur sur Hugging Face (`OumarDicko/brvm-prix-historiques`, `OumarDicko/brvm-dividendes`, `OumarDicko/brvm-fractionnements`).
- États financiers : base harmonisée des états financiers des sociétés de la BRVM, exercices 2013 à 2025 (`OumarDicko/brvm-etats-financiers`).
- Bêtas sectoriels, primes de risque : fichiers annuels d'Aswath Damodaran, gardés tels quels dans `reproduction/damo/`.
- Taux sans risque : Banque centrale européenne. Produit intérieur brut : Banque mondiale.

## Licence
- **Code** : licence MIT (`LICENSE`).
- **Papier et données de l'auteur** : Creative Commons Attribution 4.0 (`LICENSE-PAPIER-DONNEES.md`), avec la citation à reprendre.
- **Exclus** : les fichiers d'Aswath Damodaran et les données d'autres sources, qui gardent leurs propres conditions.
