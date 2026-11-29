"""Test de l'assurance-vie déjà constituée (situation.av_existante) sans versement nouveau en assurance-vie :
page 2 (épargne disponible = précaution + à investir + AV existante, pochette AV avec détail par contrat, phrase « restent investis »),
et plus aucune assurance-vie dans la légende de la projection (page 5), les étapes et les hypothèses (page 6).
Usage : python3 tests/test_av_existante.py"""
import os, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
ko = []
with tempfile.TemporaryDirectory() as tmp:
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), os.path.join(RACINE, "spec", "client_av_existante_exemple.json"), "--out", tmp, "--version", "2026-11-29"], capture_output=True, text=True)
    if r.returncode != 0:
        print("ÉCART :", (r.stdout + r.stderr)[-300:]); sys.exit(1)
    pdf = [os.path.join(tmp, f) for f in os.listdir(tmp) if f.endswith(".pdf")][0]
    page = lambda n: " ".join(subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), "-layout", pdf, "-"], capture_output=True, text=True).stdout.split())
    nb = int(next(l for l in subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages")).split()[1])
    p2, p3, p5, p7 = page(2), page(3), page(5), page(nb)
    if "TONÉPARGNEDISPONIBLE" not in p2.replace(" ", "").upper():       # libellé en petites capitales espacées : on compare sans espaces
        ko.append("page 2 : « ton épargne disponible » absent")
    for att in ("72 000 €", "Alpha 40 000 €", "Bêta 22 000 €", "62 000 € restent investis en assurance-vie", "10 000 € sont investis ailleurs en SCPI"):
        if att.replace(" ", " ") not in p2.replace(" ", " ").replace(" ", " "):
            ko.append(f"page 2 : « {att} » absent")
    if "62 000 € déjà constitués" not in p3.replace(" ", " ").replace(" ", " "):
        ko.append("page 3 : carte assurance-vie « déjà constitués » absente")
    if "Assurance-vie" in p5 or "assurance-vie" in p5.lower():
        ko.append("page 5 : assurance-vie nommée dans la projection")
    if "Assurance-vie :" in p7 or "Assurance-vie" in p7.split("À préparer")[0]:
        ko.append("dernière page : assurance-vie dans les étapes ou les hypothèses")
print("OK" if not ko else f"ÉCART : {ko}")
