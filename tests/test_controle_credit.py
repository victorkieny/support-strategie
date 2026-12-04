"""Point (4) : « crédit » côté client n'est plus un avertissement mais un refus.
Contrôles : le texte du PDF contenant « crédit » est refusé (erreur, aucun avertissement) ; la mention légale « opération de crédit » et terme fiscal « crédit d'impôt » (04/12/2026) restent acceptés, même
coupés par des retours à la ligne ; le JSON est refusé avant tout rendu ; refus en ligne de commande (code 1, aucun PDF).
Usage : python3 tests/test_controle_credit.py"""
import tempfile
import _outils
import gen
from _outils import spec, erreurs, lancer_gen, conclure

ko = {}
d = {"has_per": True, "objectifs": [], "fin": {"duree": 25, "annee_limite": 25}}
E, W = gen.controles_texte("Ton crédit immobilier est étudié par la banque.", d, True)
if not [e for e in E if "crédit" in e] or [w for w in W if "crédit" in w]:
    ko["PDF « crédit »"] = f"erreur attendue, aucun avertissement : E={E} W={W}"
E, W = gen.controles_texte("Souscription.\nToute opération de\n   crédit est soumise à l'acceptation de la banque.", d, True)
if [e for e in E if "crédit" in e]:
    ko["mention légale"] = f"« opération de crédit » acceptée attendue, même coupée par des retours à la ligne : {E}"
for texte in ("Le PER ouvre droit à un crédit d'impôt.", "Un crédit d’impôt de 500 €.", "Des crédits\n d’impôts éventuels.", "Crédit D'Impôt"):
    E, W = gen.controles_texte(texte, d, True)
    if [e for e in E if "crédit" in e.lower()]:
        ko[f"crédit d'impôt « {texte[:20]} »"] = f"« crédit d'impôt » accepté attendu (apostrophe droite ou typographique, pluriel, retour à la ligne, casse) : {E}"
E, W = gen.controles_texte("Un crédit d'impôt et, plus loin, ton crédit immobilier.", d, True)
if len([e for e in E if "crédit" in e]) != 1 or not any("crédit immobilier" in e for e in E):
    ko["crédit d'impôt + crédit"] = f"seul le « crédit » hors exemption doit être refusé (1 erreur sur « crédit immobilier ») : {E}"
E, W = gen.controles_texte("Le crédit d'inflation n'existe pas.", d, True)
if not [e for e in E if "crédit" in e]:
    ko["faux ami"] = f"« crédit d'... » autre que d'impôt doit rester refusé : {E}"
c = spec("client_exemple.json"); c["objectifs"] = list(c["objectifs"]); c["objectifs"][0] = "Acheter ta résidence principale sans trop de crédit."
if not [e for e in erreurs(c) if "objectifs[0]" in e and "crédit" in e]:
    ko["JSON objectif"] = "refus attendu avec le chemin objectifs[0]"
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    if r.returncode != 1 or pdf or "crédit" not in r.stdout:
        ko["ligne de commande"] = f"code 1 sans PDF attendu : code {r.returncode}, pdf {pdf}"
conclure(ko, "« crédit » : refus (PDF et JSON), mentions « opération de crédit » et « crédit d'impôt » acceptées, plus d'avertissement")
