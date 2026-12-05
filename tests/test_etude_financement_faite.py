"""Test de l'option mise_en_place.etude_financement_faite : « ✓ Réalisée » sous l'étape « Étude du financement » (page « mise en place »).
Contrôles : une mention « Réalisée », phrase « Étude du financement réalisée » et « la SCPI en financement » parmi les étapes restantes,
combinaison avec signe = ["scpi"], ligne « Mandat de recherche » inchangée (« À signer »), nombre de pages inchangé ; sans l'option aucune mention « Réalisée » ;
valeurs invalides refusées (non booléen, sans financement retenu, avec masquer_page).
Usage : python3 tests/test_etude_financement_faite.py"""
import json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

SPEC = os.path.join(RACINE, "spec", "client_exemple.json")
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
    return subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout


base = json.load(open(SPEC, encoding="utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    # sans l'option : aucune mention « Réalisée »
    r0, pdf0 = generer(base, os.path.join(tmp, "a"))
    if r0.returncode != 0 or not pdf0:
        ko["gen sans option"] = (r0.stdout + r0.stderr)[-400:]
        nb0 = None
    else:
        t0 = texte(pdf0)
        nb0 = len(t0.split("\f")[:-1])
        if "Réalisée" in t0 or "Étude du financement réalisée" in t0:
            ko["sans option"] = "aucune mention « Réalisée » attendue sans l'option"
    # avec l'option, seule puis combinée à signe
    for nom, mep, signe in (("seule", {"etude_financement_faite": True}, False),
                            ("avec signe", {"etude_financement_faite": True, "signe": ["scpi"]}, True)):
        c = json.loads(json.dumps(base)); c["mise_en_place"] = mep
        r, pdf = generer(c, os.path.join(tmp, "b_" + nom.replace(" ", "_")))
        if r.returncode != 0 or not pdf:
            ko["gen " + nom] = (r.stdout + r.stderr)[-400:]
            continue
        t = texte(pdf)
        plat = re.sub(r"\s+", " ", t)
        if len(re.findall(r"✓\s*Réalisée", t)) != 1:
            ko["réalisée " + nom] = "une seule mention « ✓ Réalisée » attendue"
        if "Étude du financement réalisée." not in plat or "la SCPI en financement" not in plat.split("Restent à faire")[-1][:200]:
            ko["phrase " + nom] = "phrase « Étude du financement réalisée. Restent à faire : … la SCPI en financement » attendue"
        if signe and "Déjà signé : la SCPI en direct." not in plat:
            ko["signé"] = "« Déjà signé : la SCPI en direct. » attendu avec signe"
        if "Mandat de recherche À signer" not in plat:
            ko["mandat " + nom] = "la ligne « Mandat de recherche » doit rester « À signer »"
        if nb0 is not None and len(t.split("\f")[:-1]) != nb0:
            ko["pages " + nom] = "nombre de pages inchangé attendu"
    # valeurs refusées
    sans_fin = json.load(open(os.path.join(RACINE, "spec", "client_sans_financement_exemple.json"), encoding="utf-8"))
    cas = [("non booléen", base, {"etude_financement_faite": "oui"}),
           ("sans financement", sans_fin, {"etude_financement_faite": True}),
           ("avec masquer_page", base, {"etude_financement_faite": True, "masquer_page": True})]
    for nom, modele, mep in cas:
        c3 = json.loads(json.dumps(modele)); c3["mise_en_place"] = mep
        r3, _ = generer(c3, os.path.join(tmp, "c_" + nom.replace(" ", "_")))
        if r3.returncode == 0:
            ko["validation " + nom] = "doit être refusé"
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
sys.exit(1 if ko else 0)
