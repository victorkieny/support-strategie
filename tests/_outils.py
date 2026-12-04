"""Outils communs des tests de contrôles (fichier sans préfixe test_ : ignoré par run_all.py)."""
import json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, RACINE)
import gen                                    # noqa: E402


def spec(nom):
    """Copie profonde d'un modèle de spec/ (nom de fichier sans le dossier)."""
    return json.load(open(os.path.join(RACINE, "spec", nom), encoding="utf-8"))


def norm(t):
    """Espaces insécables (milliers, avant €) ramenés à des espaces simples."""
    return re.sub(r"[\u202f\u00a0\s]+", " ", t)


def erreurs(c):
    """Erreurs bloquantes de valider(c), sans générer de PDF (espaces normalisés)."""
    return [norm(e) for e in gen.valider(c)[0]]


def avertissements(c):
    """Avertissements non bloquants de valider(c) (espaces normalisés)."""
    return [norm(w) for w in gen.valider(c)[1]]


def lancer_gen(c, tmp, version="2026-12-03"):
    """Lance gen.py sur le JSON c : retourne (processus, chemin du PDF ou None)."""
    chemin = os.path.join(tmp, "client.json")
    json.dump(c, open(chemin, "w", encoding="utf-8"), ensure_ascii=False)
    sortie = os.path.join(tmp, "out"); os.makedirs(sortie, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), chemin, "--out", sortie, "--version", version], capture_output=True, text=True)
    pdfs = [os.path.join(sortie, f) for f in os.listdir(sortie) if f.endswith(".pdf")]
    return r, (pdfs[0] if pdfs else None)


def pages(pdf):
    """Texte du PDF page par page, espaces normalisés."""
    txt = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
    return [re.sub(r"\s+", " ", p) for p in txt.split("\f")]


def conclure(ko, message_ok):
    if ko:
        for k, v in ko.items():
            print(f"ÉCART {k} : {v}")
        sys.exit(1)
    print("OK  " + message_ok)
