# Moteur de valorisation

- `damodaran_variantes.py` : les formules (Gordon, part distribuée, coût des fonds propres) et les options de chaque version du modèle (`rn_courant`, `payout_un`, `sans_dividende`, `rn_hors_hao`, `sans_cp_nb`, `sans_croissance`…).
- `lancer_base.py NOM '{options}'` : produit les valorisations mensuelles d'une version dans `reproduction/moteur/variantes_base/NOM.csv`, à partir des comptes datés de `brvm_ddm` et de la liste des sociétés de `brvm_ddm/references.py`. Les commandes des versions du papier sont en tête de `verification/LISEZMOI.md`.
- `tampon_base.py`, `sans_matieres.py` : portefeuilles sans SAPH, SOGB et PALM CI et coût d'impact, lus par `calculs_papier/calc_v8b.py`.
- `dividende_eco.py` : part distribuée des banques selon leurs fonds propres (annexe E.4).
