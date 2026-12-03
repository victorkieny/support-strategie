"""Test du champ optionnel situation.origine_sans_montants (décision du 03/12/2026) : provenance du versement initial (page 1) en noms
seuls quand elle mêle un livret et un autre poste (compte courant, PEA...).
Contrôles : (1) sans le champ : noms et montants inchangés ; (2) champ true : noms seuls, aucun montant dans la provenance ;
(3) champ non booléen refusé ; (4) livrets seuls : comportement de la règle du 30/11 inchangé quel que soit le champ.
Usage : python3 tests/test_origine_sans_montants.py"""
import json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

SPEC = os.path.join(RACINE, "spec", "client_sans_financement_exemple.json")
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


def provenance(p1):
    m = re.search(r"prélevé sur (.*?)\.(?: |$)", p1)
    return m.group(1) if m else ""


base = json.load(open(SPEC, encoding="utf-8"))
ori = base["situation"]["origine"]
noms = [p["libelle"] for p in ori]
assert len(ori) >= 2 and any(not re.search("livret|LDD", n, re.I) for n in noms), "le modèle de spec doit mêler un livret et un autre poste"

with tempfile.TemporaryDirectory() as tmp:
    # (1) sans le champ : montants conservés
    s1 = os.path.join(tmp, "defaut"); os.makedirs(s1)
    r, pdf = generer(base, s1)
    if r.returncode != 0 or not pdf:
        ko["gen défaut"] = (r.stdout + r.stderr)[-400:]
    elif not re.search(r"\d\s*€", provenance(page1(pdf))):
        ko["défaut"] = "sans le champ, les montants doivent rester affichés dans la provenance (comportement inchangé)"
    # (2) champ true : noms seuls
    c = json.loads(json.dumps(base)); c["situation"]["origine_sans_montants"] = True
    s2 = os.path.join(tmp, "vrai"); os.makedirs(s2)
    r, pdf = generer(c, s2)
    if r.returncode != 0 or not pdf:
        ko["gen vrai"] = (r.stdout + r.stderr)[-400:]
    else:
        prov = provenance(page1(pdf))
        if re.search(r"\d", prov) or "€" in prov:
            ko["vrai"] = f"aucun montant attendu dans la provenance, obtenu : « {prov} »"
        if not all(n in prov for n in noms):
            ko["noms"] = f"tous les postes ({noms}) attendus dans la provenance, obtenu : « {prov} »"
    # (3) non booléen : refusé
    c = json.loads(json.dumps(base)); c["situation"]["origine_sans_montants"] = "oui"
    s3 = os.path.join(tmp, "refus"); os.makedirs(s3)
    r, pdf = generer(c, s3)
    if r.returncode == 0 or "origine_sans_montants" not in r.stdout:
        ko["refus"] = "valeur non booléenne : refus attendu"
    # (4) livrets seuls : inchangé
    c = json.loads(json.dumps(base)); c["situation"]["origine_sans_montants"] = True
    c["situation"]["origine"] = [{"libelle": "Livrets bancaires", "montant": base["situation"]["investir"]}]
    s4 = os.path.join(tmp, "livrets"); os.makedirs(s4)
    r, pdf = generer(c, s4)
    if r.returncode != 0 or not pdf:
        ko["gen livrets"] = (r.stdout + r.stderr)[-400:]
    elif provenance(page1(pdf)) != "tes livrets bancaires":
        ko["livrets"] = f"« tes livrets bancaires » attendu, obtenu : « {provenance(page1(pdf))} »"

if ko:
    for k, v in ko.items():
        print(f"ÉCART {k} : {v}")
    sys.exit(1)
print("OK  origine sans montants : noms seuls avec le champ, montants sans le champ, refus non booléen, livrets seuls inchangés")
