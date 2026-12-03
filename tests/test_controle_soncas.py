"""Point (3) : SONCAS fait partie des mots interdits de tout le document.
Contrôles : le texte du PDF (controles_texte) est refusé quel que soit la casse ; un texte propre est accepté ; le JSON est refusé avant tout rendu
(objectif, titre) sauf dans les champs jamais affichés (declare.source) ; refus en ligne de commande (code 1, aucun PDF).
Usage : python3 tests/test_controle_soncas.py"""
import tempfile
import _outils
import gen
from _outils import spec, erreurs, lancer_gen, conclure

ko = {}
d = {"has_per": True, "objectifs": [], "fin": {"duree": 25, "annee_limite": 25}}
propre = "Ta stratégie patrimoniale. Les risques et le réglementaire figurent dans la page 8."
for nom, txt in (("majuscules", propre + " Méthode SONCAS appliquée."), ("minuscules", propre + " méthode soncas appliquée.")):
    E, _ = gen.controles_texte(txt, d, True)
    if not [e for e in E if "SONCAS" in e.upper()]:
        ko[f"PDF {nom}"] = f"refus attendu : {E}"
E, _ = gen.controles_texte(propre, d, True)
if E:
    ko["PDF propre"] = f"texte propre accepté attendu : {E}"
c = spec("client_exemple.json"); c["objectifs"] = list(c["objectifs"]); c["objectifs"][0] = "Appliquer la méthode SONCAS à ton projet."
if not [e for e in erreurs(c) if "objectifs[0]" in e and "SONCAS" in e]:
    ko["JSON objectif"] = "refus attendu avec le chemin objectifs[0]"
c = spec("client_exemple.json"); c["titre"] = ["Alex : ton projet,", "selon la méthode SONCAS."]
if not [e for e in erreurs(c) if e.startswith("titre") and "SONCAS" in e]:
    ko["JSON titre"] = "refus attendu avec le chemin titre[...]"
c = spec("client_declare_exemple.json"); c["declare"]["source"] = "audit du 01/12 (grille SONCAS)"
if [e for e in erreurs(c) if "SONCAS" in e]:
    ko["declare.source"] = "champ jamais affiché : aucun refus attendu"
c = spec("client_exemple.json"); c["objectifs"] = list(c["objectifs"]); c["objectifs"][0] = "Appliquer la méthode SONCAS à ton projet."
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    if r.returncode != 1 or pdf or "SONCAS" not in r.stdout:
        ko["ligne de commande"] = f"code 1 sans PDF attendu : code {r.returncode}, pdf {pdf}"
conclure(ko, "SONCAS : refusé dans le texte du PDF (toute casse) et dans le JSON, champ jamais affiché toléré, texte propre accepté")
