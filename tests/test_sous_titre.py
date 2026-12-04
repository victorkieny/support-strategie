"""Test du champ optionnel sous_titre : sous-titre de la page 1 (sous le titre).
Contrôles : sans le champ, sous-titre par défaut inchangé (« Ce qui a été défini lors de notre rendez-vous du ... ») ;
avec le champ, le texte du client le remplace en page 1 et le texte par défaut disparaît ; valeur trop courte ou trop longue refusée par gen.py.
Usage : python3 tests/test_sous_titre.py"""
import json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

SPEC = os.path.join(RACINE, "spec", "client_sans_financement_exemple.json")
DEFAUT = "Ce qui a été défini lors de notre rendez-vous du"
PERSO = "Le point de départ de ton projet, et ce qu'il peut devenir avec le temps."
ko = {}


def generer(c, tmp):
    chemin = os.path.join(tmp, "client.json")
    json.dump(c, open(chemin, "w", encoding="utf-8"), ensure_ascii=False)
    sortie = os.path.join(tmp, "out"); os.makedirs(sortie, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), chemin, "--out", sortie, "--version", "2026-12-03"], capture_output=True, text=True)
    pdfs = [os.path.join(sortie, f) for f in os.listdir(sortie) if f.endswith(".pdf")]
    return r, (pdfs[0] if pdfs else None)


def page1(pdf):
    txt = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
    return re.sub(r"\s+", " ", txt.split("\f")[0])


base = json.load(open(SPEC, encoding="utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    for nom, sous_titre, attendu, interdit in (("absent", None, DEFAUT, PERSO), ("perso", PERSO, PERSO, DEFAUT)):
        c = json.loads(json.dumps(base))
        c.pop("sous_titre", None)
        if sous_titre:
            c["sous_titre"] = sous_titre
        sous = os.path.join(tmp, nom); os.makedirs(sous)
        r, pdf = generer(c, sous)
        if r.returncode != 0 or not pdf:
            ko[f"gen {nom}"] = (r.stdout + r.stderr)[-400:]
            continue
        p1 = page1(pdf)
        if attendu not in p1:
            ko[nom] = f"texte attendu absent de la page 1 : {attendu}"
        if interdit in p1:
            ko[f"{nom} (autre texte)"] = f"texte de l'autre cas présent en page 1 : {interdit}"
    for nom, valeur in (("trop court", "Trop court"), ("trop long", "x" * 241)):
        c = json.loads(json.dumps(base)); c["sous_titre"] = valeur
        sous = os.path.join(tmp, nom.replace(" ", "_")); os.makedirs(sous)
        r, pdf = generer(c, sous)
        if r.returncode == 0 or "sous_titre" not in r.stdout:
            ko[f"refus {nom}"] = "sous_titre hors 20 à 240 caractères : refus attendu"

if ko:
    for k, v in ko.items():
        print(f"ÉCART {k} : {v}")
    sys.exit(1)
print("OK  sous_titre : défaut inchangé sans le champ, texte du client en page 1 sur demande, longueurs hors bornes refusées")
