"""Point (10) : « versements programmés » devient « versements mensuels » côté client, partout.
Contrôles : un dossier avec souscriptions déjà signées (étape finale de la page de mise en place et phrase d'introduction) affiche « Versements mensuels »
et aucun « programm » ; gen.py refuse tout PDF contenant « programmé » (mot interdit) ; modèles de spec/ sans « programm ».
Usage : python3 tests/test_versements_mensuels.py"""
import re, tempfile
import _outils
import gen
from _outils import RACINE, spec, lancer_gen, pages, conclure

ko = {}
c = spec("client_sans_financement_exemple.json")
c["mise_en_place"] = {"deja_souscrit": {"montant": "26 250 €", "date": "signé le 1er décembre"}}
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    if r.returncode != 0 or not pdf:
        ko["génération"] = (r.stdout + r.stderr)[-400:]
    else:
        txt = " ".join(pages(pdf))
        if "Versements mensuels" not in txt:
            ko["étape finale"] = "« Versements mensuels » attendu dans la page de mise en place"
        if "Prochaine étape, les versements mensuels." not in txt:
            ko["introduction"] = "« Prochaine étape, les versements mensuels. » attendu"
        if re.search(r"programm", txt, re.I):
            ko["programmé"] = "aucun « programm » attendu dans le PDF"
d = {"has_per": True, "objectifs": [], "fin": {"duree": 25, "annee_limite": 25}}
for t in ("Les versements programmés mensuels.", "Un versement programmé de 150 €."):
    E, _ = gen.controles_texte(t, d, True)
    if not [e for e in E if "mot interdit" in e and "programm" in e.lower()]:
        ko[f"mot interdit « {t} »"] = f"refus attendu : {E}"
E, _ = gen.controles_texte("Versements mensuels de 150 € à partir de janvier.", d, True)
if [e for e in E if "programm" in e.lower()]:
    ko["texte propre"] = f"accepté attendu : {E}"
conclure(ko, "versements mensuels : étape finale et introduction renommées, « programmé » refusé par gen.py")
