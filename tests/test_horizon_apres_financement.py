"""Test de l'avertissement « aucune barre après la fin du financement » (page 5, règle du 03/12/2026) : avec financement retenu, si le dernier horizon des barres
est inférieur ou égal à la durée du financement, gen.py avertit (sans refuser) et propose durée + 5 ans ; sinon aucun avertissement.
Usage : python3 tests/test_horizon_apres_financement.py"""
import json, os, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
base = json.load(open(os.path.join(RACINE, "spec", "client_exemple.json"), encoding="utf-8"))   # financement sur 25 ans
ko = {}
MOT = "aucune barre après la fin du financement"
with tempfile.TemporaryDirectory() as tmp:
    for hz, avert in (([10, 15, 20], True), ([10, 20, 25], True), ([10, 20, 30], False)):
        c = dict(base, horizons=hz)
        f = os.path.join(tmp, "c.json"); json.dump(c, open(f, "w", encoding="utf-8"), ensure_ascii=False)
        r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), f, "--out", tmp, "--version", "2026-12-03"], capture_output=True, text=True, cwd=RACINE)
        sortie = r.stdout + r.stderr
        if r.returncode != 0:
            ko[f"echec_{hz}"] = sortie[-300:]
        if (MOT in sortie) != avert:
            ko[f"avertissement_{hz}"] = f"attendu : {avert}"
        if avert and "30 ans" not in sortie:
            ko[f"proposition_{hz}"] = "durée + 5 = 30 ans attendu dans le message"
print("OK" if not ko else f"ÉCART : {ko}")
sys.exit(1 if ko else 0)
