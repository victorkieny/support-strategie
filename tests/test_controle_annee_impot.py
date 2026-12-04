"""Point (8) : gen.py refuse, avec un message lisible, un dossier avec PER auquel manque leviers.annee_impot.
Contrôles : sans annee_impot et avec PER : refus nommant le champ (et non plus une KeyError au rendu) ; avec la valeur : accepté ; valeur illisible refusée ;
sans PER : le champ reste facultatif ; refus en ligne de commande (code 1, message lisible, aucune trace Python, aucun PDF).
Usage : python3 tests/test_controle_annee_impot.py"""
import tempfile
from _outils import spec, erreurs, lancer_gen, conclure

ko = {}


def err(c):
    return [e for e in erreurs(c) if "annee_impot" in e]


c = spec("client_exemple.json")
if err(c):
    ko["avec valeur"] = f"accepté attendu : {err(c)}"
c = spec("client_exemple.json"); c["leviers"].pop("annee_impot")
e = err(c)
if len(e) != 1 or "requis" not in e[0] or "PER" not in e[0]:
    ko["manquant avec PER"] = f"refus lisible attendu : {e}"
for nom, v in (("texte", "prochaine année"), ("hors plage", 1999), ("booléen", True)):
    c = spec("client_exemple.json"); c["leviers"]["annee_impot"] = v
    if not err(c):
        ko[f"valeur {nom}"] = "refus attendu"
c = spec("client_sans_per_exemple.json"); c.get("leviers", {}).pop("annee_impot", None)
if err(c):
    ko["sans PER"] = f"champ facultatif sans PER : {err(c)}"
c = spec("client_exemple.json"); c["leviers"].pop("annee_impot")
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    if r.returncode != 1 or pdf or "leviers.annee_impot" not in r.stdout or "Traceback" in r.stdout + r.stderr:
        ko["ligne de commande"] = f"code 1, message lisible, sans trace ni PDF attendus : code {r.returncode}, pdf {pdf}, {(r.stdout + r.stderr)[-300:]}"
conclure(ko, "leviers.annee_impot : refus lisible avec PER si absent ou illisible, facultatif sans PER")
