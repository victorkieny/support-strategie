"""Test des loyers « Revenu passif (loyers SCPI) » sous chaque barre de la page 5 (un par horizon) : loyer mensuel net de la SCPI en direct à chaque horizon (valeur du simulateur :
loyers perçus, ou loyers générés par le capital quand ils sont réinvestis). Présentes avec SCPI en direct ou financement retenu ; avec financement, montant seulement aux horizons postérieurs à la fin du prêt (sinon « Financement en cours »). Contrôles : montants du PDF = modèle arrondi à 10 € ; identité loyer = 4,4 % x capital SCPI / 12 sans réinvestissement ;
mode réinvesti : loyer > mode perçu (même client) ; absence dans les autres cas.
Usage : python3 tests/test_loyers_horizons.py"""
import copy, json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import model

def charge(nom):
    return json.load(open(os.path.join(RACINE, "spec", nom), encoding="utf-8"))

def montants_pdf(c, tmp):
    f = os.path.join(tmp, "c.json"); json.dump(c, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), f, "--out", tmp, "--version", "2026-11-29"], capture_output=True, text=True, cwd=RACINE)
    if r.returncode != 0:
        return None, (r.stdout + r.stderr)[-300:]
    p = os.path.join(tmp, [x for x in os.listdir(tmp) if x.endswith(".pdf")][0])
    txt = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout.replace(" ", " ")
    os.remove(p)
    txt = next(pg for pg in txt.split("\f") if "patrimoine peut devenir" in pg)       # la page 5 seule (« + 250 €/mois » existe aussi page 3)
    return [int(re.sub(r"\s", "", m)) for m in re.findall(r"\+\s*([\d ]+?)\s*€\s*/mois", txt)], None

ko = {}
with tempfile.TemporaryDirectory() as tmp:
    for nom in ("client_sans_financement_sans_per_exemple.json", "client_reinvest_sans_financement_sans_per_exemple.json", "client_sans_financement_exemple.json", "client_exemple.json"):
        c = charge(nom); d = model.prepare(c, version="29/11/2026"); hz = tuple(c["horizons"])
        s = model.simulate(d, hz, horizon_courbe=hz[-1])
        attendu = [round(model.revenu_passif_horizon(s[h], d, h), -1) for h in hz if model.revenu_passif_horizon(s[h], d, h) is not None]   # financement en cours : pas de montant
        got, err = montants_pdf(c, tmp)
        if err or got != [int(x) for x in attendu]:
            ko["pdf:" + nom] = err or (got, "attendu", attendu)
        if not d["reinv"]:                                    # sans réinvestissement : loyer = taux de distribution net x capital SCPI / 12
            for h in hz:
                if abs(s[h]["loy_dir_mois"] - s[h]["scpi"] * d["hyp"]["scpi_distribution"] / 12) > 0.01:
                    ko[f"identite:{nom}:{h}"] = (s[h]["loy_dir_mois"], s[h]["scpi"])
    # même client, réinvesti vs perçu : le loyer à l'horizon est plus élevé quand les loyers sont réinvestis (capital plus gros)
    c = charge("client_sans_financement_sans_per_exemple.json"); c2 = copy.deepcopy(c); c2["scpi"]["reinvestir_loyers"] = True
    a = model.simulate(model.prepare(c, version="29/11/2026"), (10, 20, 30), horizon_courbe=30)
    dr = model.prepare(c2, version="29/11/2026"); b = model.simulate(dr, (10, 20, 30), horizon_courbe=30)
    if not all(model.loyer_mensuel_scpi(b[h], dr) > model.loyer_mensuel_scpi(a[h], model.prepare(c, version="29/11/2026")) for h in (10, 20, 30)):
        ko["reinvesti_plus_haut"] = "loyer réinvesti attendu > loyer perçu"
    # absence : financement retenu, et SCPI en direct absente (HTML de la page 5)
    import build
    for nom, doit in (("client_exemple.json", True), ("client_av_seule_exemple.json", False), ("client_sans_financement_sans_per_exemple.json", True)):
        cx = charge(nom); dx = model.prepare(cx, version="29/11/2026")
        if ("Revenu passif" in build.page5(dx)) != doit:
            ko["presence:" + nom] = f"cartes attendues : {doit}"
print("OK" if not ko else f"ÉCART : {ko}")
sys.exit(1 if ko else 0)
