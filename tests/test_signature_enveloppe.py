"""Test de l'option mise_en_place.signe : « ✓ Signé » sous les seules enveloppes listées (page « mise en place »).
Contrôles : une seule mention « Signé » pour signe = ["scpi"], phrase « Déjà signé : la SCPI en direct. Restent à faire : le PER et l'assurance-vie. »,
aucune étape « Versements mensuels » (étape finale réservée à deja_souscrit), nombre de pages inchangé (7) ; sans l'option, aucune mention « Signé » ;
valeurs invalides (enveloppe inconnue, liste vide, cumul avec deja_souscrit) refusées par gen.py.
Usage : python3 tests/test_signature_enveloppe.py"""
import json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

SPEC = os.path.join(RACINE, "spec", "client_signature_enveloppe_exemple.json")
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


c = json.load(open(SPEC, encoding="utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = generer(c, os.path.join(tmp, "a"))
    if r.returncode != 0 or not pdf:
        ko["gen avec option"] = (r.stdout + r.stderr)[-400:]
    else:
        t = texte(pdf)
        plat = re.sub(r"\s+", " ", t)
        if len(re.findall(r"✓\s*Signé", t)) != 1:
            ko["signé"] = f"{len(re.findall(r'✓ Signé', t))} mention(s) « ✓ Signé » au lieu de 1 (SCPI seule)"
        if "Déjà signé : la SCPI en direct." not in plat or "Restent à faire : le PER et l’assurance-vie" not in plat:
            ko["phrase"] = "phrase « Déjà signé… Restent à faire… » attendue"
        mep = [pg for pg in t.split("\f") if "prochaines étapes" in pg]     # page de mise en place seule (« Versements mensuels » figure aussi dans la cascade fiscale du PER)
        if len(mep) != 1:
            ko["page mise en place"] = f"{len(mep)} page(s) « prochaines étapes » au lieu de 1"
        elif "Versements mensuels" in mep[0]:
            ko["étape finale"] = "l'étape « Versements mensuels » est réservée à deja_souscrit"
        if len(t.split("\f")[:-1]) != 7:
            ko["pages"] = f"{len(t.split(chr(12))[:-1])} pages au lieu de 7"
    # sans l'option : aucune mention « Signé », phrase par défaut
    c2 = json.loads(json.dumps(c)); c2.pop("mise_en_place")
    r2, pdf2 = generer(c2, os.path.join(tmp, "b"))
    if r2.returncode != 0 or not pdf2:
        ko["gen sans option"] = (r2.stdout + r2.stderr)[-400:]
    else:
        t2 = texte(pdf2)
        if "Signé" in t2 or "Déjà signé" in t2:
            ko["sans option"] = "aucune mention « Signé » attendue sans l'option"
    # valeurs refusées
    for nom, mep in (("enveloppe inconnue", {"signe": ["scpi", "plan"]}), ("liste vide", {"signe": []}),
                     ("cumul deja_souscrit", {"signe": ["scpi"], "deja_souscrit": {"montant": "x", "date": "y"}}),
                     ("doublon", {"signe": ["scpi", "scpi"]})):
        c3 = json.loads(json.dumps(c)); c3["mise_en_place"] = mep
        r3, _ = generer(c3, os.path.join(tmp, "c_" + nom.replace(" ", "_")))
        if r3.returncode == 0:
            ko["validation " + nom] = "doit être refusé"
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
sys.exit(1 if ko else 0)
