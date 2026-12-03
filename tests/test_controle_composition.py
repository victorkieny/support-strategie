"""Point (5) : gen.py exige l'égalité composition = précaution + épargne à investir (+ assurance-vie existante), avec un message lisible.
Contrôles : modèles égaux acceptés (avec et sans AV existante) ; composition en excès ou en défaut refusée, message chiffré (total relevé, somme attendue,
écart, précaution à retenir) ; l'AV existante est bien comptée dans l'égalité ; refus en ligne de commande (code 1, aucun PDF).
Usage : python3 tests/test_controle_composition.py"""
import tempfile
from _outils import spec, erreurs, lancer_gen, conclure

ko = {}


def err(c):
    return [e for e in erreurs(c) if e.startswith("situation.composition")]


for nom in ("client_exemple.json", "client_av_existante_exemple.json", "client_sans_financement_exemple.json"):
    if err(spec(nom)):
        ko[f"égalité {nom}"] = f"modèle égal : aucun refus attendu : {err(spec(nom))}"
c = spec("client_exemple.json"); c["situation"]["composition"][0]["montant"] += 1000       # 43 000 € relevés pour 42 000 € affichés
e = err(c)
if len(e) != 1 or not all(x in e[0] for x in ("43 000 €", "42 000 €", "1 000 €", "relever la précaution", "16 000 €")):
    ko["excès"] = f"message chiffré attendu (43 000 / 42 000 / écart 1 000 / précaution 16 000) : {e}"
c = spec("client_exemple.json"); c["situation"]["composition"][0]["montant"] -= 500
e = err(c)
if len(e) != 1 or not all(x in e[0] for x in ("41 500 €", "42 000 €", "il manque 500 €")):
    ko["défaut"] = f"message chiffré attendu (41 500 / 42 000 / manque 500) : {e}"
c = spec("client_av_existante_exemple.json"); c["situation"]["av_existante"]["detail"][0]["montant"] += 100
e = err(c)
if len(e) != 1 or "assurance-vie existante" not in e[0] or "76 100 €" not in e[0]:
    ko["AV existante"] = f"l'AV existante doit entrer dans la somme attendue (76 100 €) : {e}"
c = spec("client_av_existante_exemple.json"); c["situation"].pop("av_existante")
if not err(c):
    ko["AV existante retirée"] = "sans av_existante, la composition de 76 000 € ne peut plus égaler 14 000 € : refus attendu"
c = spec("client_exemple.json"); c["situation"]["composition"][0]["montant"] += 1000
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    if r.returncode != 1 or pdf or "situation.composition" not in r.stdout:
        ko["ligne de commande"] = f"code 1 sans PDF attendu : code {r.returncode}, pdf {pdf}"
conclure(ko, "composition = précaution + investir (+ AV existante) : modèles égaux acceptés, excès et défaut refusés avec montants et conduite à tenir")
