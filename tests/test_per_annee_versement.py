"""per.annee_versement (optionnel) : année du versement du PER, pour un PER versé après l'année du rendez-vous.
Contrôles : absent = textes historiques (« avant le 31/12 », « dès tes impôts AAAA ») ; avec 2027 : « en 2027 » en pages 4 et mise en place,
phrase « en 2027 pour compter dans tes impôts 2028 (revenus 2027) » ; refus : sans PER, valeur illisible, année antérieure au rendez-vous ;
avertissement si leviers.annee_impot ≠ annee_versement + 1.
Usage : python3 tests/test_per_annee_versement.py"""
import tempfile
from _outils import spec, erreurs, avertissements, lancer_gen, pages, conclure

ko = {}


def err(c):
    return [e for e in erreurs(c) if "annee_versement" in e]


c = spec("client_exemple.json")                      # rdv 2026-11-19, annee_impot 2027
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    t = " ".join(pages(pdf)) if pdf else ""
    if not pdf or "avant le 31/12" not in t or "pour compter dès tes impôts 2026" not in t:
        ko["absent"] = "textes historiques attendus sans per.annee_versement"

c = spec("client_exemple.json"); c["per"]["annee_versement"] = 2027; c["leviers"]["annee_impot"] = 2028
if err(c) or [w for w in avertissements(c) if "annee_versement" in w]:
    ko["valide"] = f"accepté sans avertissement attendu : {err(c)}"
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    t = " ".join(pages(pdf)) if pdf else ""
    if not pdf:
        ko["génération"] = (r.stdout + r.stderr)[-300:]
    else:
        if "avant le 31/12" in t or "avant le 31 décembre" in t:
            ko["texte historique"] = "« avant le 31/12 » ne doit plus apparaître"
        for attendu in ("Versement initial (en 2027)", "le PER est à mettre en place en 2027 pour compter dans tes impôts 2028 (revenus 2027)"):
            if attendu not in t:
                ko[f"texte {attendu[:30]}"] = "absent du PDF"
        if t.count("en 2027") < 3:
            ko["carte du PER"] = "« en 2027 » attendu sur la page 4, la carte du PER et la phrase de la page mise en place"

for nom, v in (("texte", "prochaine année"), ("booléen", True), ("hors plage", 1999), ("antérieure au rdv", 2025), ("décimale", 2027.5)):
    c = spec("client_exemple.json"); c["per"]["annee_versement"] = v
    if not err(c):
        ko[f"valeur {nom}"] = "refus attendu"
c = spec("client_sans_per_exemple.json"); c["per"]["annee_versement"] = 2027
if not err(c):
    ko["sans PER"] = "refus attendu"
c = spec("client_exemple.json"); c["per"]["annee_versement"] = 2027            # annee_impot = 2027 : incohérent (attendu 2028)
if not [w for w in avertissements(c) if "annee_versement" in w]:
    ko["incohérence annee_impot"] = "avertissement attendu"
conclure(ko, "per.annee_versement : textes « en AAAA », refus lisibles, avertissement d'incohérence, textes historiques inchangés sans le champ")
