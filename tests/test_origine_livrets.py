"""Test de la provenance du versement initial (levier « Versement initial », page 1), règle du 30/11/2026 :
si toutes les provenances sont des livrets, le texte nomme « tes livrets bancaires (LEP et LDDS) » (« ton livret bancaire (LEP) » pour un seul),
sans détail des montants par livret ; sinon, les noms seuls, sans montants. Les montants restent dans le JSON pour le contrôle des totaux.
Usage : python3 tests/test_origine_livrets.py"""
import copy, json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

base = json.load(open(os.path.join(RACINE, "spec", "client_sans_financement_sans_per_exemple.json"), encoding="utf-8"))
CAS = {
    "deux_livrets": ([("Livret A", 3000), ("LDDS", 7000)], r"prélevé sur\s+tes livrets bancaires\s+\(Livret A et LDDS\)\."),
    "un_livret": ([("Livret A", 10000)], r"prélevé sur\s+ton livret bancaire\s+\(Livret A\)\."),
    "mixte": ([("Livret A", 3000), ("Compte courant", 7000)], r"prélevé sur\s+Livret A et Compte courant\."),
}
ko = {}
with tempfile.TemporaryDirectory() as tmp:
    for nom, (origine, motif) in CAS.items():
        c = copy.deepcopy(base)
        s = c["situation"]
        s["composition"] = [{"libelle": l, "montant": max(m, 10000)} for l, m in origine] + [p for p in s["composition"] if p["libelle"] not in [l for l, _ in origine]]
        s["origine"] = [{"libelle": l, "montant": m} for l, m in origine]
        s["investir"] = sum(m for _, m in origine)
        s["precaution"] = {"label": s["precaution"].get("label", "Livret A"), "montant": s["precaution"]["montant"]}
        c["av"]["initial"] = s["investir"] - c["scpi"]["initial"] - c["per"]["initial"]
        fic = os.path.join(tmp, nom + ".json")
        json.dump(c, open(fic, "w", encoding="utf-8"), ensure_ascii=False)
        out = os.path.join(tmp, nom)
        r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), fic, "--out", out, "--version", "2026-11-30"], capture_output=True, text=True)
        if r.returncode != 0:
            ko[nom + ":gen"] = (r.stdout + r.stderr)[-300:]
            continue
        pdf = [os.path.join(out, f) for f in os.listdir(out) if f.endswith(".pdf")][0]
        txt = re.sub(r"\s+", " ", subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout)
        if not re.search(motif, txt):
            ko[nom + ":texte"] = "formulation attendue absente : " + motif
        for l, m in origine:
            montant = f"{m:,}".replace(",", " ")
            if re.search(re.escape(l) + r"\s*\(\s*" + montant + r"\s*€", txt):
                ko[nom + ":montant"] = f"montant par livret affiché : {l} ({montant} €)"
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
sys.exit(1 if ko else 0)
