"""Test du champ optionnel `horizon_courbe` (page 5 : courbe plus longue que les barres).
Contrôles : sans le champ, aucune différence ; avec horizon_courbe = 30 et horizons 10/15/20, la série annuelle va à 30 ans
et les valeurs aux horizons 10/15/20 sont identiques à celles calculées sans prolongation ; gen.py refuse une valeur
inférieure au dernier horizon ou non entière ; le PDF garde 8 pages.
Usage : python3 tests/test_horizon_courbe.py"""
import json, os, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import model, engine

spec = os.path.join(RACINE, "spec", "client_exemple.json")
base = json.load(open(spec, encoding="utf-8"))
base["horizons"] = [10, 15, 20]
ko = {}

d0 = model.prepare(base, version="29/11/2026")
court = model.simulate(d0, (10, 15, 20))
base30 = dict(base, horizon_courbe=30)
d1 = model.prepare(base30, version="29/11/2026")
long_ = model.simulate(d1, (10, 15, 20), d1["horizon_courbe"])
if sorted(court["series"]) != list(range(1, 21)) or sorted(long_["series"]) != list(range(1, 31)):
    ko["series"] = (len(court["series"]), len(long_["series"]))
for y in (10, 15, 20):
    for k in ("total", "poche", "versé"):
        if abs(court[y][k] - long_[y][k]) > 1e-6:
            ko[f"valeur_{y}_{k}"] = (court[y][k], long_[y][k])


def gen(c):
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "c.json")
        json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), p, "--out", tmp, "--version", "2026-11-29"], capture_output=True, text=True)
        pdf = [os.path.join(tmp, f) for f in os.listdir(tmp) if f.endswith(".pdf")]
        pages = subprocess.run(["pdftotext", "-layout", pdf[0], "-"], capture_output=True, text=True).stdout.count("\f") if pdf else 0
        return r.returncode, pages, (r.stdout + r.stderr)[-300:]

rc, pages, sortie = gen(base30)
if rc != 0 or pages != 8:
    ko["gen_30"] = (rc, pages, sortie)
for mauvais in (15, 20.5, "30", 60):
    rc, _, sortie = gen(dict(base, horizon_courbe=mauvais))
    if rc == 0:
        ko[f"refus_{mauvais}"] = "gen.py aurait dû refuser"
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
