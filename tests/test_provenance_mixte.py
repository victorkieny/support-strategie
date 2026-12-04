"""Point (9) : provenance mixte (livret + PEA ou compte courant) : noms seuls, sans montants, dans le levier « Versement initial » (page 1).
Contrôles : modèle à provenance mixte (Livret A, LDDS, PEA) : la phrase « prélevé sur ... » cite les trois noms sans aucun montant ni « € » ;
provenance livrets seuls : phrase « tes livrets bancaires (...) » inchangée ; PEA seul : nom seul.
Usage : python3 tests/test_provenance_mixte.py"""
import os, re, tempfile
from _outils import spec, lancer_gen, pages, conclure

ko = {}
COMPOSITION = 41250      # total de la composition du modèle : précaution = composition − investir (composition égale à la somme : aucun avertissement du contrôle 5)


def phrase(c, tmp, nom):
    """Texte qui suit « prélevé sur » en page 1 (ou None) et un extrait de diagnostic."""
    dossier = os.path.join(tmp, nom); os.makedirs(dossier)
    r, pdf = lancer_gen(c, dossier)
    if r.returncode != 0 or not pdf:
        return None, (r.stdout + r.stderr)[-400:]
    m = re.search(r"prélevé sur (.*?)\. ", pages(pdf)[0])
    return (m.group(1) if m else None), ""


def cas(origine, investir):
    c = spec("client_sans_financement_exemple.json")           # origine d'origine : Livret A 5 000, LDDS 12 000, PEA 9 250
    ancien = c["situation"]["investir"]
    c["situation"]["origine"] = origine
    c["situation"]["investir"] = investir
    c["av"]["initial"] += investir - ancien                     # versements initiaux = épargne à investir
    c["situation"]["precaution"]["montant"] = COMPOSITION - investir
    return c


with tempfile.TemporaryDirectory() as tmp:
    p, aide = phrase(spec("client_sans_financement_exemple.json"), tmp, "mixte")
    if p != "Livret A, LDDS et PEA":
        ko["mixte"] = f"noms seuls attendus (« Livret A, LDDS et PEA ») : « {p} » {aide}"
    elif re.search(r"\d|€", p):
        ko["mixte (montant)"] = f"aucun montant attendu : « {p} »"
    p, aide = phrase(cas([{"libelle": "Livret A", "montant": 5000}, {"libelle": "LDDS", "montant": 12000}], 17000), tmp, "livrets")
    if p != "tes livrets bancaires (Livret A et LDDS)":
        ko["livrets seuls"] = f"texte inchangé attendu : « {p} » {aide}"
    p, aide = phrase(cas([{"libelle": "PEA", "montant": 9250}], 9250), tmp, "pea")
    if p != "PEA":
        ko["PEA seul"] = f"nom seul attendu : « {p} » {aide}"
conclure(ko, "provenance mixte : noms seuls sans montants ; livrets seuls inchangé")
