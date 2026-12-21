import os as _os
def _racine_depot():
    p=_os.path.abspath(_os.path.dirname(globals().get('__file__') or _os.path.join(_os.getcwd(),'x')))
    while not _os.path.isdir(_os.path.join(p,'brvm_ddm')):
        q=_os.path.dirname(p)
        if q==p: raise RuntimeError("Racine du dépôt introuvable : définir la variable BRVM_DDM")
        p=q
    return p
RACINE=_os.environ.get('BRVM_DDM') or _racine_depot()
import sys; sys.path.insert(0,RACINE)
from brvm_ddm import references as REF
ARCH={t:'BANQUE' if REF.est_banque(t) else 'AUTRE' for t in REF.SOCIETES}
banque=lambda t:ARCH.get(t)=='BANQUE'
