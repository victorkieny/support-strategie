"""Point (2) : gen.py refuse un apport inférieur à 750 € quand le financement est retenu.
Contrôles : 749 € refusé (message avec le plancher), 750 € et apport absent (défaut 750 €) acceptés, 1 000 € accepté (l'apport est ajustable à la hausse),
valeur non numérique refusée ; sans financement retenu, le contrôle ne s'applique pas ; refus en ligne de commande (code 1, aucun PDF).
Usage : python3 tests/test_controle_apport.py"""
import tempfile
from _outils import spec, erreurs, lancer_gen, conclure

ko = {}


def avec_apport(a, retenu=True):
    c = spec("client_exemple.json") if retenu else spec("client_sans_financement_exemple.json")
    ancien = c["financement"].get("apport", 750)
    if retenu:
        if a is None:
            c["financement"].pop("apport", None)
        else:
            c["financement"]["apport"] = a
        c["av"]["initial"] += (a if a is not None else 750) - ancien      # somme des versements initiaux maintenue égale à l'épargne à investir
    return c


def err_apport(c):
    return [e for e in erreurs(c) if "financement.apport" in e]


e = err_apport(avec_apport(749))
if len(e) != 1 or "750" not in e[0]:
    ko["749 €"] = f"refus attendu, message citant 750 € : {e}"
for nom, a in (("750 €", 750), ("absent", None), ("1 000 €", 1000)):
    if err_apport(avec_apport(a)):
        ko[nom] = "apport accepté attendu"
c = spec("client_exemple.json"); c["financement"]["apport"] = "750"
if not err_apport(c):
    ko["texte"] = "valeur non numérique : refus attendu"
c = spec("client_sans_financement_exemple.json")
if err_apport(c):
    ko["sans financement"] = "le contrôle ne doit pas s'appliquer sans financement retenu"
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(avec_apport(749), tmp)
    if r.returncode != 1 or pdf or "financement.apport" not in r.stdout:
        ko["ligne de commande"] = f"code 1 sans PDF attendu : code {r.returncode}, pdf {pdf}"
conclure(ko, "apport : 749 € refusé avec financement retenu, 750 € / absent / 1 000 € acceptés, sans effet sans financement")
