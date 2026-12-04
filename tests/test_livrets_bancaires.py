"""Test de la règle du 30/11/2026 : la page 2 ne dit jamais où l'épargne de précaution est détenue, et la provenance du versement
initial (page 1) n'affiche jamais de montant par livret quand elle ne vient que de livrets.
Contrôles : (1) origine = poste global « Livrets bancaires » -> « prélevé sur tes livrets bancaires », sans montant ni nom de livret ;
(2) origine = livrets nommés -> « tes livrets bancaires (Livret A et LDDS) », sans montants ; (3) origine mêlant livret et PEA -> noms seuls, sans montants (décision du 03/12/2026) ; (4) page 2 : « restent disponibles. » sans « instantanément » ni « sur ton » ; (5) poste global > livrets détenus refusé.
Usage : python3 tests/test_livrets_bancaires.py"""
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
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), chemin, "--out", sortie, "--version", "2026-12-01"], capture_output=True, text=True)
    pdfs = [os.path.join(sortie, f) for f in os.listdir(sortie) if f.endswith(".pdf")]
    return r, (pdfs[0] if pdfs else None)


def pages(pdf):
    txt = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
    return [re.sub(r"\s+", " ", t) for t in txt.split("\f")[:-1]]


base = json.load(open(SPEC, encoding="utf-8"))
inv = base["situation"]["investir"]


def variante(origine):
    c = json.loads(json.dumps(base)); c["situation"]["origine"] = origine
    return c


cas = {
    "global": [{"libelle": "Livrets bancaires", "montant": inv}],
    "nommes": [{"libelle": "Livret A", "montant": inv - 12000}, {"libelle": "LDDS", "montant": 12000}],
    "mixte": base["situation"]["origine"],
}
with tempfile.TemporaryDirectory() as tmp:
    for i, (nom, ori) in enumerate(cas.items()):
        sous = os.path.join(tmp, nom); os.makedirs(sous)
        r, pdf = generer(variante(ori), sous)
        if r.returncode != 0 or not pdf:
            ko[f"gen {nom}"] = (r.stdout + r.stderr)[-400:]
            continue
        p = pages(pdf)
        p1, p2 = p[0], p[1]
        if nom == "global" and not re.search(r"prélevé sur tes livrets bancaires\.", p1):
            ko["global"] = "« prélevé sur tes livrets bancaires. » attendu en page 1"
        if nom == "nommes" and not re.search(r"prélevé sur tes livrets bancaires \(Livret A et LDDS\)\.", p1):
            ko["nommes"] = "« tes livrets bancaires (Livret A et LDDS) » attendu en page 1, sans montants"
        if nom in ("global", "nommes") and re.search(r"prélevé sur[^.]*\d\s*€", p1.split("prélevé sur")[-1][:120]):
            ko[f"montants {nom}"] = "aucun montant par livret attendu dans la provenance"
        if nom == "mixte" and not re.search(r"prélevé sur Livret A, LDDS et PEA\.", p1):
            ko["mixte"] = "provenance avec PEA : noms seuls attendus, sans montants (décision du 03/12/2026 ; détail dans test_provenance_mixte.py)"
        if re.search(r"instantanément|sur ton Livret", p2, re.I):
            ko[f"page 2 {nom}"] = "lieu de détention ou « instantanément » encore présent en page 2"
        if not re.search(r"restent disponibles\. C’est un matelas", p2):
            ko[f"page 2 texte {nom}"] = "« X € restent disponibles. » attendu en page 2"
    # poste global > livrets détenus : refusé
    c = variante([{"libelle": "Livrets bancaires", "montant": inv}])
    c["situation"]["composition"] = [{"libelle": "Livret A", "montant": 10000}, {"libelle": "PEA", "montant": 40000}]
    sous = os.path.join(tmp, "refus"); os.makedirs(sous)
    r, pdf = generer(c, sous)
    if r.returncode == 0 or "livrets prélevés" not in r.stdout:
        ko["refus"] = "poste global supérieur aux livrets détenus : refus attendu"

if ko:
    for k, v in ko.items():
        print(f"ÉCART {k} : {v}")
    sys.exit(1)
print("OK  livrets bancaires : provenance sans montant par livret, page 2 sans lieu de détention, refus du poste global trop grand")
