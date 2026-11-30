"""Test du rôle de l'assurance-vie en page 3 (règle du 30/11/2026) : av.role absent ou « rentabiliser » = texte de base,
« diversifier » = « Diversifier ton patrimoine financier, à travers des moteurs de performance décorrélés les uns des autres. »,
autre valeur refusée par gen.py. Le texte long ne doit pas changer le nombre de pages (le rendu de la carte est à relire à l'œil).
Usage : python3 tests/test_role_av.py"""
import copy, json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

base = json.load(open(os.path.join(RACINE, "spec", "client_sans_financement_sans_per_exemple.json"), encoding="utf-8"))
BASE_TXT = r"Rentabiliser ton capital, tout en le gardant disponible\."
DIV_TXT = r"Diversifier ton patrimoine financier, à travers des moteurs de performance décorrélés les uns des autres\."
CAS = {"absent": (None, BASE_TXT, DIV_TXT), "rentabiliser": ("rentabiliser", BASE_TXT, DIV_TXT), "diversifier": ("diversifier", DIV_TXT, BASE_TXT)}
ko, pages = {}, {}
with tempfile.TemporaryDirectory() as tmp:
    for nom, (role, attendu, absent) in CAS.items():
        c = copy.deepcopy(base)
        c["av"].pop("role", None)
        if role: c["av"]["role"] = role
        fic = os.path.join(tmp, nom + ".json"); json.dump(c, open(fic, "w", encoding="utf-8"), ensure_ascii=False)
        out = os.path.join(tmp, nom)
        r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), fic, "--out", out, "--version", "2026-11-30"], capture_output=True, text=True)
        if r.returncode != 0:
            ko[nom + ":gen"] = (r.stdout + r.stderr)[-300:]; continue
        pdf = [os.path.join(out, f) for f in os.listdir(out) if f.endswith(".pdf")][0]
        txt = re.sub(r"\s+", " ", subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout)
        if not re.search(attendu, txt) or re.search(absent, txt):
            ko[nom + ":texte"] = "texte attendu absent ou texte de l'autre choix présent"
        pages[nom] = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
    if len(set(pages.values())) != 1:
        ko["pages"] = f"le texte long ne doit pas changer le nombre de pages : {pages}"
    c = copy.deepcopy(base); c["av"]["role"] = "autre"
    fic = os.path.join(tmp, "refus.json"); json.dump(c, open(fic, "w", encoding="utf-8"), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), fic, "--out", os.path.join(tmp, "refus")], capture_output=True, text=True)
    if r.returncode == 0 or "av.role" not in r.stdout:
        ko["refus"] = "av.role inconnu doit être refusé"
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
sys.exit(1 if ko else 0)
