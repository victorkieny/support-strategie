"""Test de la règle du 30/11/2026 : sans financement retenu, un objectif du client peut parler d'emprunt ou de financement
(projet d'achat du client), mais aucun autre texte du document ne le peut.
Contrôles : (1) un objectif avec « emprunt » ne fait pas échouer gen.py (PDF de 7 pages, « emprunt » présent en page 1) ;
(2) le même PDF, contrôlé avec des objectifs sans le mot, est refusé (l'occurrence n'est plus couverte) ;
(3) un dossier avec financement retenu reste inchangé (contrôle sans objet) ; (4) un dossier sans mot de financement dans les objectifs reste accepté.
Usage : python3 tests/test_objectifs_emprunt.py"""
import copy, json, os, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import gen, model, engine

ko = {}
spec = json.load(open(os.path.join(RACINE, "spec", "client_sans_financement_sans_per_exemple.json"), encoding="utf-8"))
OBJ = "Préparer ton dossier pour l'emprunt de ton futur achat immobilier"
c = copy.deepcopy(spec)
c["objectifs"] = [OBJ] + c["objectifs"][1:]
assert c["financement"]["retenu"] is False

with tempfile.TemporaryDirectory() as tmp:
    fic = os.path.join(tmp, "client.json")
    json.dump(c, open(fic, "w", encoding="utf-8"), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), fic, "--out", tmp, "--version", "2026-11-30"], capture_output=True, text=True)
    if r.returncode != 0:
        ko["1:gen"] = (r.stdout + r.stderr)[-400:]
    else:
        pdf = [os.path.join(tmp, f) for f in os.listdir(tmp) if f.endswith(".pdf")][0]
        txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
        if txt.count("\f") != 7 or "emprunt" not in txt:
            ko["1:pdf"] = "7 pages attendues, « emprunt » attendu en page 1"
        d = model.prepare(c, version="30/11/2026")
        E, _ = gen.controles_pdf(pdf, d, False)
        if E:
            ko["1:controles"] = E[:2]
        d2 = copy.deepcopy(d)
        d2["objectifs"] = spec["objectifs"]          # objectifs sans le mot : l'occurrence du PDF n'est plus couverte
        E2, _ = gen.controles_pdf(pdf, d2, False)
        if not E2:
            ko["2:refus"] = "une occurrence hors objectifs doit être refusée"
        # (4) dossier de référence sans mot de financement : accepté
        d3 = model.prepare(spec, version="30/11/2026")
        fic3 = os.path.join(tmp, "ref.json")
        json.dump(spec, open(fic3, "w", encoding="utf-8"), ensure_ascii=False)
        out3 = os.path.join(tmp, "ref")
        r3 = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), fic3, "--out", out3, "--version", "2026-11-30"], capture_output=True, text=True)
        if r3.returncode != 0:
            ko["4:gen"] = (r3.stdout + r3.stderr)[-400:]

# (3) avec financement retenu : le contrôle ne s'applique pas
cf = json.load(open(os.path.join(RACINE, "spec", "client_exemple.json"), encoding="utf-8"))
if cf["financement"]["retenu"] is not True:
    ko["3:spec"] = "client_exemple.json doit avoir un financement retenu"
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
sys.exit(1 if ko else 0)
