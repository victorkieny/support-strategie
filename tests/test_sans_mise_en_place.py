"""Test de l'option mise_en_place.masquer_page : la page « mise en place » est retirée.
Contrôles : PDF de 6 pages (7 sans l'option), pieds « x/6 », onglet « Mise en place » absent de l'en-tête, aucun contenu de la page retirée
(« prochaines étapes », « À préparer »), bloc « À savoir » en haut de la dernière page, au-dessus du bloc « Confidentiel » ; sans l'option,
le même dossier reste à 7 pages avec l'onglet. Valeur non booléenne refusée par gen.py.
Usage : python3 tests/test_sans_mise_en_place.py"""
import json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

SPEC = os.path.join(RACINE, "spec", "client_sans_mise_en_place_exemple.json")
ko = {}


def generer(c, tmp):
    chemin = os.path.join(tmp, "client.json")
    json.dump(c, open(chemin, "w", encoding="utf-8"), ensure_ascii=False)
    sortie = os.path.join(tmp, "out"); os.makedirs(sortie, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), chemin, "--out", sortie, "--version", "2026-11-29"], capture_output=True, text=True)
    pdfs = [os.path.join(sortie, f) for f in os.listdir(sortie) if f.endswith(".pdf")]
    return r, (pdfs[0] if pdfs else None)


def pages(pdf):
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
    return txt.split("\f")[:-1]


c = json.load(open(SPEC, encoding="utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = generer(c, tmp)
    if r.returncode != 0 or not pdf:
        ko["gen avec option"] = (r.stdout + r.stderr)[-400:]
    else:
        p = pages(pdf)
        if len(p) != 6:
            ko["pages"] = f"{len(p)} pages au lieu de 6"
        elif not all(re.search(rf"{i + 1}\s*/\s*6", t) for i, t in enumerate(p)):
            ko["pieds"] = "pieds « x/6 » attendus sur chaque page"
        tout = "\n".join(p)
        if re.search(r"M\s*I\s*S\s*E\s*E\s*N\s*P\s*L\s*A\s*C\s*E", tout, re.I):
            ko["onglet"] = "l'onglet « Mise en place » doit disparaître de l'en-tête"
        if re.search(r"prochaines étapes|À préparer", tout, re.I):
            ko["contenu"] = "contenu de la page retirée encore présent"
        if len(p) == 6:
            derniere = p[-1]
            i_savoir, i_conf = derniere.find("À S AVO I R"), derniere.find("CONFIDENTIEL")
            if i_savoir < 0:
                i_savoir = derniere.find("À savoir")
            if i_savoir < 0 or i_conf < 0 or i_savoir > i_conf:
                ko["à savoir"] = "bloc « À savoir » attendu en haut de la dernière page, avant « Confidentiel »"
            if "Risques" not in derniere or "Souscription" not in derniere:
                ko["à savoir complet"] = "hypothèses, risques et souscription attendus dans le bloc"
    # sans l'option : comportement inchangé (7 pages, onglet présent)
    c2 = json.loads(json.dumps(c)); c2["mise_en_place"].pop("masquer_page")
    os.makedirs(os.path.join(tmp, "b"))
    r2, pdf2 = generer(c2, os.path.join(tmp, "b"))
    if r2.returncode != 0 or not pdf2:
        ko["gen sans option"] = (r2.stdout + r2.stderr)[-400:]
    elif len(pages(pdf2)) != 7:
        ko["sans option"] = f"{len(pages(pdf2))} pages au lieu de 7"
    # valeur non booléenne refusée
    c3 = json.loads(json.dumps(c)); c3["mise_en_place"]["masquer_page"] = "oui"
    os.makedirs(os.path.join(tmp, "c"))
    r3, _ = generer(c3, os.path.join(tmp, "c"))
    if r3.returncode == 0:
        ko["validation"] = "masquer_page non booléen doit être refusé"
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
sys.exit(1 if ko else 0)
