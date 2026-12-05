"""Test de la clé docs_fournis « mandat » : ligne « Mandat de recherche » « ✓ Signé » au lieu de « À signer » (financement retenu).
Contrôles : sans la clé, « À signer » (comportement inchangé) ; avec la clé, « ✓ Signé » et plus de « À signer » ; nombre de pages inchangé ;
sans financement retenu, aucune ligne « Mandat de recherche ».
Usage : python3 tests/test_mandat_signe.py"""
import json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

ko = {}


def generer(c, tmp):
    os.makedirs(tmp, exist_ok=True)
    chemin = os.path.join(tmp, "client.json")
    json.dump(c, open(chemin, "w", encoding="utf-8"), ensure_ascii=False)
    sortie = os.path.join(tmp, "out"); os.makedirs(sortie, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), chemin, "--out", sortie, "--version", "2026-12-03"], capture_output=True, text=True)
    pdfs = [os.path.join(sortie, f) for f in os.listdir(sortie) if f.endswith(".pdf")]
    return r, (pdfs[0] if pdfs else None)


def texte(pdf):
    return re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout)


base = json.load(open(os.path.join(RACINE, "spec", "client_exemple.json"), encoding="utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    r0, p0 = generer(base, os.path.join(tmp, "a"))
    avec = json.loads(json.dumps(base)); avec["docs_fournis"] = list(base.get("docs_fournis", [])) + ["mandat"]
    r1, p1 = generer(avec, os.path.join(tmp, "b"))
    if r0.returncode or r1.returncode or not p0 or not p1:
        ko["gen"] = (r0.stdout + r0.stderr + r1.stdout + r1.stderr)[-400:]
    else:
        t0, t1 = texte(p0), texte(p1)
        if "Mandat de recherche À signer" not in t0:
            ko["défaut"] = "sans la clé, « Mandat de recherche À signer » attendu"
        if "Mandat de recherche ✓ Signé" not in t1 or "Mandat de recherche À signer" in t1:
            ko["mandat"] = "avec la clé, « Mandat de recherche ✓ Signé » attendu"
        if t0.count("\f") != t1.count("\f"):
            ko["pages"] = "nombre de pages inchangé attendu"
    sans = json.load(open(os.path.join(RACINE, "spec", "client_sans_financement_exemple.json"), encoding="utf-8"))
    sans["docs_fournis"] = list(sans.get("docs_fournis", [])) + ["mandat"]
    r2, p2 = generer(sans, os.path.join(tmp, "c"))
    if r2.returncode or not p2:
        ko["gen sans financement"] = (r2.stdout + r2.stderr)[-400:]
    elif "Mandat de recherche" in texte(p2):
        ko["sans financement"] = "aucune ligne « Mandat de recherche » sans financement retenu"
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
sys.exit(1 if ko else 0)
