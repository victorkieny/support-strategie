"""Test des montants communiqués par le client à l'audit (champ `declare`, demande du 03/12/2026, obligatoire depuis le 20/12/2026) :
affichage « jusqu'à X € » sous « Versement initial » et « Versement mensuel » en page 1, refus de génération sans declare.initial ou declare.mensuel,
et refus de génération si le versement retenu dépasse le montant indiqué.
Usage : python3 tests/test_declare.py"""
import copy, json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import model

SPEC = os.path.join(RACINE, "spec", "client_declare_exemple.json")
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
        for attendu in ("jusqu’à30000€", "jusqu’à700€/mois"):
            if attendu not in t:
                ko["texte page 1"] = f"absent : {attendu}"

# cas refusés : (modification, fragment attendu dans le message d'échec)
refus = {
    "initial dépassé": (lambda c: c["declare"].update(initial=20000), "versement initial retenu"),
    "mensuel dépassé": (lambda c: c["declare"].update(mensuel=500), "versement mensuel affiché"),
    "précaution (champ supprimé)": (lambda c: c["declare"].update(precaution=12000), "declare : objet"),
    "declare absent": (lambda c: c.pop("declare"), "declare : obligatoire"),
    "initial absent": (lambda c: c["declare"].pop("initial"), "declare : objet"),
    "mensuel absent": (lambda c: c["declare"].pop("mensuel"), "declare : objet"),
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

# declare.hors_financement : plafond mensuel de l'audit communiqué hors financement (demande du 20/12/2026), comparé sans l'effort du financement
cf = json.load(open(os.path.join(RACINE, "spec", "client_reinvest_apres_exemple.json"), encoding="utf-8"))
dcf = model.prepare(cf, version="20/12/2026")
mens_tot = model.montants_leviers(dcf)[1]
mens_hors = mens_tot - dcf["fin"]["effort"]
if dcf["fin"]["effort"] <= 0:
    ko["hors_financement : effort du financement nul dans le modèle de test"] = dcf["fin"]["effort"]
else:
    cas = {
        "refus sans l'option": ({"mensuel": mens_hors}, 1, "versement mensuel affiché"),
        "accepté avec l'option": ({"mensuel": mens_hors, "hors_financement": True}, 0, None),
        "refus si le hors-financement dépasse": ({"mensuel": mens_hors - 1, "hors_financement": True}, 1, "financement exclu"),
        "refus option non booléenne": ({"mensuel": mens_hors, "hors_financement": "oui"}, 1, "declare.hors_financement"),
    }
    for nom, (maj, code, frag) in cas.items():
        c = copy.deepcopy(cf)
        c["declare"].update(maj)
        with tempfile.TemporaryDirectory() as tmp:
            r, pdf = gen(c, tmp)
            if (r.returncode != 0) != bool(code) or (frag and frag not in r.stdout):
                ko[f"hors_financement « {nom} »"] = (r.stdout + r.stderr)[-300:]
    c = copy.deepcopy(base)
    c["declare"]["hors_financement"] = True       # base sans financement retenu : option refusée
    if json.load(open(SPEC, encoding="utf-8"))["financement"]["retenu"] is False:
        with tempfile.TemporaryDirectory() as tmp:
            r, pdf = gen(c, tmp)
            if r.returncode == 0 or "declare.hors_financement" not in r.stdout:
                ko["hors_financement sans financement"] = (r.stdout + r.stderr)[-300:]

import engine
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
sys.exit(1 if ko else 0)
