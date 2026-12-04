"""Point (5), version du 04/12/2026 : composition vs précaution + épargne à investir (+ assurance-vie existante).
Règle : composition = somme -> rien ; composition > somme -> AVERTISSEMENT non bloquant « composition X € ≠ précaution + investir (+ AV existante) Y € : écart Z € à expliquer à Victor »
(patrimoine relevé non affecté : PEA, crypto, etc.), le PDF est généré ; composition < somme -> REFUS chiffré (des sommes affichées n'existent pas dans le patrimoine relevé).
Contrôles : modèles égaux sans avertissement ; excès = avertissement exact, aucune erreur, PDF généré en ligne de commande avec l'avertissement affiché ;
défaut = refus chiffré (code 1, aucun PDF) ; l'AV existante entre dans la somme attendue (excès et défaut) ; aucun modèle de spec/ refusé ; seul client_per_seul_exemple porte l'avertissement (écart 12 000 €).
Usage : python3 tests/test_controle_composition.py"""
import glob, os, tempfile
from _outils import spec, erreurs, avertissements, lancer_gen, conclure, RACINE

ko = {}


def err(c):
    return [e for e in erreurs(c) if e.startswith("situation.composition")]


def avert(c):
    return [w for w in avertissements(c) if w.startswith("composition ")]


ATTENDU_SPEC = {"client_per_seul_exemple.json": "composition 41 250 € ≠ précaution + investir (+ AV existante) 29 250 € : écart 12 000 € à expliquer à Victor"}
for chemin in sorted(glob.glob(os.path.join(RACINE, "spec", "client_*.json"))):          # aucun modèle refusé ; seul per_seul porte un écart (12 000 € hors précaution et investissement)
    nom = os.path.basename(chemin)
    if err(spec(nom)):
        ko[f"spec {nom}"] = f"modèle de spec/ : aucun refus de composition attendu : {err(spec(nom))}"
    attendu_spec = [ATTENDU_SPEC[nom]] if nom in ATTENDU_SPEC else []
    if avert(spec(nom)) != attendu_spec:
        ko[f"spec {nom} (avertissement)"] = f"avertissement attendu {attendu_spec} : {avert(spec(nom))}"
c = spec("client_exemple.json"); c["situation"]["composition"][0]["montant"] += 1000       # 43 000 € relevés pour 42 000 € affichés
a = avert(c)
attendu = "composition 43 000 € ≠ précaution + investir (+ AV existante) 42 000 € : écart 1 000 € à expliquer à Victor"
if a != [attendu]:
    ko["excès (avertissement)"] = f"avertissement exact attendu « {attendu} » : {a}"
if err(c):
    ko["excès (non bloquant)"] = f"aucun refus attendu quand la composition dépasse la somme : {err(c)}"
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    if r.returncode != 0 or not pdf or "écart 1" not in r.stdout.replace(" ", " ").replace(" ", " "):
        ko["excès (ligne de commande)"] = f"PDF généré (code 0) et avertissement affiché attendus : code {r.returncode}, pdf {pdf}"
c = spec("client_exemple.json"); c["situation"]["composition"][0]["montant"] -= 500
e = err(c)
if len(e) != 1 or not all(x in e[0] for x in ("41 500 €", "42 000 €", "il manque 500 €")):
    ko["défaut (refus)"] = f"refus chiffré attendu (41 500 / 42 000 / manque 500) : {e}"
if avert(c):
    ko["défaut (pas d'avertissement)"] = f"le défaut est un refus, pas un avertissement : {avert(c)}"
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    if r.returncode != 1 or pdf or "situation.composition" not in r.stdout:
        ko["défaut (ligne de commande)"] = f"code 1 sans PDF attendu : code {r.returncode}, pdf {pdf}"
c = spec("client_av_existante_exemple.json"); c["situation"]["av_existante"]["detail"][0]["montant"] += 100       # somme attendue 76 100 € pour 76 000 € relevés
e = err(c)
if len(e) != 1 or "assurance-vie existante" not in e[0] or "76 100 €" not in e[0]:
    ko["AV existante (défaut)"] = f"l'AV existante doit entrer dans la somme attendue (76 100 €) : {e}"
c = spec("client_av_existante_exemple.json"); c["situation"]["av_existante"]["detail"][0]["montant"] -= 100
a = avert(c)
if a != ["composition 76 000 € ≠ précaution + investir (+ AV existante) 75 900 € : écart 100 € à expliquer à Victor"] or err(c):
    ko["AV existante (excès)"] = f"avertissement 76 000 / 75 900 / écart 100 sans refus attendu : {a} {err(c)}"
c = spec("client_av_existante_exemple.json"); c["situation"].pop("av_existante")
if not avert(c) or err(c):
    ko["AV existante retirée"] = f"sans av_existante la composition (76 000 €) dépasse 14 000 € : avertissement sans refus attendu : {avert(c)} {err(c)}"
conclure(ko, "composition vs précaution + investir (+ AV existante) : égalité silencieuse, excès = avertissement non bloquant, défaut = refus chiffré")
