"""Test des montants communiqués par le client à l'audit (champ optionnel `declare`, demande du 03/12/2026) :
affichage « jusqu'à X € » sous « Versement initial » et « Versement mensuel » en page 1, absent sans le champ (rétro-compatible),
et refus de génération si le versement retenu dépasse le montant indiqué.
Usage : python3 tests/test_declare.py"""
import copy, json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import model

SPEC = os.path.join(RACINE, "spec", "client_declare_exemple.json")
SANS = os.path.join(RACINE, "spec", "client_exemple.json")
base = json.load(open(SPEC, encoding="utf-8"))
ko = {}


def gen(c, tmp, nom="c.json"):
    f = os.path.join(tmp, nom)
    json.dump(c, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), f, "--out", tmp, "--version", "2026-12-03"], capture_output=True, text=True)
    pdf = [os.path.join(tmp, x) for x in os.listdir(tmp) if x.endswith(".pdf")]
    return r, (pdf[0] if pdf else None)


def page1(pdf):
    t = subprocess.run(["pdftotext", "-f", "1", "-l", "1", "-raw", pdf, "-"], capture_output=True, text=True).stdout
    return re.sub(r"\s+", "", t).lower()      # le style des titres de leviers est en majuscules : comparaison insensible à la casse


d = model.prepare(base, version="03/12/2026")
if model.montants_leviers(d) != (27000, 584):
    ko["montants_leviers"] = model.montants_leviers(d)

with tempfile.TemporaryDirectory() as tmp:
    r, pdf = gen(base, tmp)
    if r.returncode != 0 or not pdf:
        ko["gen avec declare"] = (r.stdout + r.stderr)[-500:]
    else:
        t = page1(pdf)
        n_avec = t.count("jusqu’à")
        for attendu in ("jusqu’à30000€", "jusqu’à700€/mois"):
            if attendu not in t:
                ko["texte page 1"] = f"absent : {attendu}"

with tempfile.TemporaryDirectory() as tmp:
    r, pdf = gen(json.load(open(SANS, encoding="utf-8")), tmp)
    if r.returncode != 0 or not pdf:
        ko["gen sans declare"] = (r.stdout + r.stderr)[-500:]
    elif "n_avec" in globals() and page1(pdf).count("jusqu’à") != n_avec - 2:      # la carte « Capacité de financement » porte déjà un « jusqu’à » : on compare les nombres d'occurrences
        ko["rétro-compatibilité"] = "mention affichée sans champ declare"

# cas refusés : (modification, fragment attendu dans le message d'échec)
refus = {
    "initial dépassé": (lambda c: c["declare"].update(initial=20000), "versement initial retenu"),
    "mensuel dépassé": (lambda c: c["declare"].update(mensuel=500), "versement mensuel affiché"),
    "précaution (champ supprimé)": (lambda c: c["declare"].update(precaution=12000), "declare : objet"),
    "champ inconnu": (lambda c: c["declare"].update(autre=1), "declare : objet"),
    "montant nul": (lambda c: c["declare"].update(mensuel=0), "strictement positifs"),
}
for nom, (modif, frag) in refus.items():
    c = copy.deepcopy(base)
    modif(c)
    with tempfile.TemporaryDirectory() as tmp:
        r, pdf = gen(c, tmp)
        if r.returncode == 0 or frag not in r.stdout:
            ko[f"refus « {nom} »"] = (r.stdout + r.stderr)[-300:]

# égalité avec le montant retenu : acceptée, la ligne s'affiche quand même
c = copy.deepcopy(base)
c["declare"].update(initial=27000, mensuel=584)
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = gen(c, tmp)
    if r.returncode != 0 or not pdf or "jusqu’à27000€" not in page1(pdf):
        ko["égalité acceptée"] = (r.stdout + r.stderr)[-300:]

import engine
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
sys.exit(1 if ko else 0)
