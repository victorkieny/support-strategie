"""Test du champ optionnel `horizon_courbe` (page 5 : courbe plus longue que les barres).
Contrôles : sans le champ, aucune différence ; avec horizon_courbe = 30 et horizons 10/15/20, la série annuelle va à 30 ans
et les valeurs aux horizons 10/15/20 sont identiques à celles calculées sans prolongation ; gen.py refuse une valeur
inférieure au dernier horizon ou non entière ; le PDF garde 8 pages.
Phrase de couverture des loyers (page 5) : affichée à partir de la première année où les loyers perçus couvrent le versement
mensuel et où l'effort réel cumulé cesse d'augmenter, absente si ce seuil n'est jamais atteint dans la courbe.
Usage : python3 tests/test_horizon_courbe.py"""
import json, os, re, subprocess, sys, tempfile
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


def attendu(c):
    """Année attendue de la phrase de couverture (recalculée ici, indépendamment de build.py), ou None."""
    d = model.prepare(c, version="29/11/2026")
    if not d["fin"]:
        return None
    se = model.simulate(d, tuple(c["horizons"]), c["horizon_courbe"])["series"]
    prog = d["av"]["mensuel"] + d["scpi"]["mensuel"] + d["per"]["mensuel"]
    return next((y for y in range(d["fin"]["duree"] + 1, c["horizon_courbe"] + 1)
                 if se[y]["loyers_mois"] >= prog and se[y]["poche"] <= se[y - 1]["poche"]), None)


def gen(c):
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "c.json")
        json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), p, "--out", tmp, "--version", "2026-11-29"], capture_output=True, text=True)
        pdf = [os.path.join(tmp, f) for f in os.listdir(tmp) if f.endswith(".pdf")]
        pages = subprocess.run(["pdftotext", "-layout", pdf[0], "-"], capture_output=True, text=True).stdout.count("\f") if pdf else 0
        txt = subprocess.run(["pdftotext", "-f", "5", "-l", "5", pdf[0], "-"], capture_output=True, text=True).stdout if pdf else ""
        m = re.search(r"À partir de la\s+(\d+)\s*e\s+année,\s+tes loyers perçus", txt.replace("\n", " "))
        gen.annee = int(m.group(1)) if m else None
        return r.returncode, pages, (r.stdout + r.stderr)[-300:]

rc, pages, sortie = gen(base30)
if rc != 0 or pages != 9:     # financement retenu : page relais incluse par défaut (03/12/2026)
    ko["gen_30"] = (rc, pages, sortie)
# phrase de couverture : cas avec seuil atteint (client_exemple : financement 25 ans) et cas sans loyers perçus (réinvestis)
for nom, mod in (("client_exemple.json", {}), ("client_reinvest_exemple.json", {}), ("client_exemple.json:versements_eleves", {"av": 3000})):
    c = json.load(open(os.path.join(RACINE, "spec", nom.split(":")[0]), encoding="utf-8"))
    c.update(horizons=[10, 15, 20], horizon_courbe=40)
    if "av" in mod:
        c["av"] = dict(c["av"], mensuel=mod["av"])          # versements trop élevés : les loyers ne les couvrent jamais
        c["declare"] = dict(c["declare"], mensuel=5000)     # plafond déclaré (obligatoire) relevé en conséquence
    rc, pages, sortie = gen(c)
    attendue = attendu(c)
    if rc != 0:
        ko["phrase_" + nom] = sortie
    elif gen.annee != attendue:
        ko["phrase_" + nom] = (gen.annee, attendue)
    if ":" in nom and attendue is not None:
        ko["phrase_" + nom + ":cas_negatif_invalide"] = "le cas devait rester sans couverture"
for mauvais in (15, 20.5, "30", 60):
    rc, _, sortie = gen(dict(base, horizon_courbe=mauvais))
    if rc == 0:
        ko[f"refus_{mauvais}"] = "gen.py aurait dû refuser"
print("OK" if not ko else f"ÉCART : {ko}")
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
