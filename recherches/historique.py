"""Rejouer les essais du 23 décembre en isolation sur l'ancêtre v27."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys, shutil

here = Path(__file__).resolve().parent
root = here.parent
ref = '580ee96adc9cf4b31e2e543418aa8e7134d24d35'
inputs = {
    'reproduction/moteur/variantes_base/gordon_dernier_benef_courant.csv':'v.csv',
    'reproduction/moteur/rendements_mensuels.csv':'r.csv',
    'reproduction/beta/brvm_composite_mensuel.csv':'index.csv',
    'reproduction/hf_div/frac/ajustements.csv':'split.csv',
    'reproduction/hf_div_corr/dividendes.csv':'div.csv',
    'contre_calcul/richesse.csv':'richesse.csv',
    'verification/seuils/eligible.json':'eligible.json',
}
tasks = 'test details seuil asym focus choix choix2 baisse checkb limites det suivi attribution detail cent gap stable mobile cyc norm comparaison'.split()
with TemporaryDirectory() as tmp:
    base = Path(tmp)
    work = base/'essais'
    shutil.copytree(here/'archives', work)
    for name in [*inputs, 'calculs_papier/familles_v8.csv', 'donnees/donnees_papier.xlsx',
                 'moteur_papier/lancer_base.py', 'moteur_papier/dividende_eco_donnees.csv']:
        p = base/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(subprocess.check_output(['git','show',ref+':'+name],cwd=root))
        if name in inputs:
            shutil.copyfile(p, work/inputs[name])
    # Les scripts des premières recherches utilisent les noms de fichiers historiques.
    for task in tasks:
        print('>>>',task,flush=True)
        subprocess.run([sys.executable,task+'.py'],cwd=work,check=True)
    print("Synthèse de la première comparaison, seuils et lots historiques")
    import pandas as pd
    d=pd.read_csv(work/"synthese.csv",sep=";",decimal=",")
    print(d[d.periode=="Total"].to_string(index=False))
