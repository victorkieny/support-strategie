"""Test du champ optionnel av.role : texte du rôle de l'assurance-vie en page 3.
Contrôles : sans le champ (ou « rentabiliser »), texte historique « Rentabiliser ton capital, tout en le gardant disponible. » ;
« diversifier » : « Diversifier ton patrimoine financier, à travers des moteurs de performance décorrélés les uns des autres. » et plus
le texte historique ; valeur inconnue refusée par gen.py.
Usage : python3 tests/test_av_role.py"""
import json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

SPEC = os.path.join(RACINE, "spec", "client_sans_financement_exemple.json")
RENTA = "Rentabiliser ton capital, tout en le gardant disponible."
DIVERS = "Diversifier ton patrimoine financier, à travers des moteurs de performance décorrélés les uns des autres."
ko = {}


def generer(c, tmp):
    chemin = os.path.join(tmp, "client.json")
    json.dump(c, open(chemin, "w", encoding="utf-8"), ensure_ascii=False)
    sortie = os.path.join(tmp, "out"); os.makedirs(sortie, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), chemin, "--out", sortie, "--version", "2026-12-01"], capture_output=True, text=True)
    pdfs = [os.path.join(sortie, f) for f in os.listdir(sortie) if f.endswith(".pdf")]
    return r, (pdfs[0] if pdfs else None)


def page3(pdf):
    txt = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
    return re.sub(r"\s+", " ", txt.split("\f")[2])


base = json.load(open(SPEC, encoding="utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    for nom, role, attendu, interdit in (("absent", None, RENTA, DIVERS), ("rentabiliser", "rentabiliser", RENTA, DIVERS), ("diversifier", "diversifier", DIVERS, RENTA)):
        c = json.loads(json.dumps(base))
        if role:
            c["av"]["role"] = role
        sous = os.path.join(tmp, nom); os.makedirs(sous)
        r, pdf = generer(c, sous)
        if r.returncode != 0 or not pdf:
            ko[f"gen {nom}"] = (r.stdout + r.stderr)[-400:]
            continue
        p3 = page3(pdf)
        if attendu not in p3:
            ko[nom] = f"texte attendu absent de la page 3 : {attendu}"
        if interdit in p3:
            ko[f"{nom} (autre texte)"] = f"texte de l'autre rôle présent en page 3 : {interdit}"
    c = json.loads(json.dumps(base)); c["av"]["role"] = "autre"
    sous = os.path.join(tmp, "refus"); os.makedirs(sous)
    r, pdf = generer(c, sous)
    if r.returncode == 0 or "av.role" not in r.stdout:
        ko["refus"] = "av.role inconnu : refus attendu"

if ko:
    for k, v in ko.items():
        print(f"ÉCART {k} : {v}")
    sys.exit(1)
print("OK  av.role : texte historique par défaut, texte « diversifier » sur demande, valeur inconnue refusée")
