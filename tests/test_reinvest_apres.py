"""Test du mode scpi.reinvestir_loyers = "apres_autofinancement" : loyers de la SCPI en direct perçus jusqu'à l'équilibre du financement
(année N, calculée par le simulateur une-pierre-deux-coups.html, option « Réinvestir les loyers après l'autofinancement »), puis versements
suivants réinvestis, le capital déjà constitué continuant de verser ses loyers.
Contrôles : N de référence ; jusqu'à N, mêmes capitaux que projection.html sans réinvestissement (deux simulateurs, même convention) ;
après N, loyers perçus plus bas, capital plus haut, loyers réinvestis > 0 ; loyers perçus + loyer de la SCPI financée >= mensualité du financement
de N à la fin du financement (l'équilibre tient) ; page 4 : segment « Loyers réinvestis » absent avant N ; validation de gen.py ;
les autres modes (true, false) ne changent pas.
Usage : python3 tests/test_reinvest_apres.py"""
import copy, json, os, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import model, engine
from gen import valider

def charge(nom):
    return json.load(open(os.path.join(RACINE, "spec", nom), encoding="utf-8"))

ko = {}
c = charge("client_reinvest_apres_exemple.json")
N_REF = 7                                                    # simulateur 98162a1 : 100 000 € sur 25 ans à 6 %, SCPI en direct 5 000 € + 600 €/mois
d = model.prepare(c, version="29/11/2026")
if not d["reinv_apres"] or d["reinv"] or d["bascule"] != N_REF:
    ko["mode"] = f"reinv_apres={d['reinv_apres']} reinv={d['reinv']} bascule={d['bascule']} (attendu : mode après, N={N_REF})"
else:
    H = 30
    s = model.simulate(d, (10, 20, 30), horizon_courbe=H)["series"]
    # même client sans réinvestissement : projection.html seul
    c0 = copy.deepcopy(c); c0["scpi"]["reinvestir_loyers"] = False
    d0 = model.prepare(c0, version="29/11/2026")
    s0 = model.simulate(d0, (10, 20, 30), horizon_courbe=H)["series"]
    for y in range(1, N_REF + 1):                            # jusqu'à N : mêmes capitaux et mêmes loyers (poche A seule)
        for k in ("scpi", "loyers_mois", "loy_dir_mois", "total", "loyers", "poche"):
            if abs(s[y][k] - s0[y][k]) > 1e-6:
                ko[f"avant_N:{y}:{k}"] = (round(s[y][k], 4), round(s0[y][k], 4))
        if s[y]["reinv_mois"] != 0:
            ko[f"avant_N:{y}:reinv"] = "aucun loyer réinvesti jusqu'à N"
    for y in range(1, H + 1):                                # loyers cumulés = somme des loyers perçus (poche A + SCPI financée), année par année
        prec = s[y - 1]["loyers"] if y > 1 else 0.0
        if abs((s[y]["loyers"] - prec) - 12 * (s[y]["loy_dir_mois"] + s[y]["loy_fin_mois"])) > 1e-6:
            ko[f"cumul_loyers:{y}"] = "loyers cumulés incohérents avec les loyers mensuels perçus"
    duree = d["fin"]["duree"]
    for y in range(N_REF + 1, duree + 1):                    # après N, pendant le financement
        if not (s[y]["loy_dir_mois"] < s0[y]["loy_dir_mois"] and s[y]["scpi"] > s0[y]["scpi"] and s[y]["reinv_mois"] > 0 and s[y]["total"] > s0[y]["total"]):
            ko[f"apres_N:{y}"] = "loyers perçus plus bas, capital et total plus hauts, loyers réinvestis > 0"
    for y in range(duree + 1, H + 1):                        # prêt remboursé : tous les loyers sont perçus (la poche B ne réinvestit plus)
        if not (s[y]["reinv_mois"] == 0 and s[y]["loy_dir_mois"] >= s0[y]["loy_dir_mois"] and s[y]["scpi"] > s0[y]["scpi"] and s[y]["total"] > s0[y]["total"]):
            ko[f"apres_financement:{y}"] = "plus aucun loyer réinvesti ; loyers perçus >= mode false ; capital et total plus hauts"
    # l'équilibre tient : loyers perçus (poche A) + loyer de la SCPI financée >= mensualité, de N à la fin du financement
    r = engine.run_direct_apres_equilibre(d, H)
    mens = d["fin"]["mensualite_exacte"]
    for a in r["annees"][N_REF - 1:d["fin"]["duree"]]:
        if a["rev_dist_mois"] + a["loyer_mois"] < mens - 1e-6:
            ko[f"equilibre:{a['annee']}"] = (round(a["rev_dist_mois"] + a["loyer_mois"], 2), round(mens, 2))
    # page 4
    cols = model.evolution(d)
    if cols[0]["reinv"] != 0 or cols[1]["reinv"] != 0 or cols[2]["reinv"] <= 0 or cols[3]["reinv"] <= cols[2]["reinv"]:
        ko["page4:cols"] = [round(x["reinv"], 1) for x in cols]       # 1er mois, 5 ans : avant N=7 ; 10 et 15 ans : croissant
    if any(abs(x["reel"] + x["eco"] + x["loy"] - x["brut"]) > 1e-6 for x in cols):
        ko["page4:hauteur"] = "effort + économie + loyers perçus doit rester égal au versement mensuel"
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, "c.json"); json.dump(c, open(f, "w", encoding="utf-8"))
        g = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), f, "--out", tmp, "--version", "2026-11-29"], capture_output=True, text=True)
        if g.returncode != 0:
            ko["gen"] = (g.stdout + g.stderr)[-300:]
        else:
            pdf = [os.path.join(tmp, x) for x in os.listdir(tmp) if x.endswith(".pdf")][0]
            p4 = " ".join(subprocess.run(["pdftotext", "-f", "4", "-l", "4", "-layout", pdf, "-"], capture_output=True, text=True).stdout.split())
            p7 = " ".join(subprocess.run(["pdftotext", "-f", "8", "-l", "8", "-layout", pdf, "-"], capture_output=True, text=True).stdout.split())
            if "Loyers réinvestis (SCPI en direct)" not in p4 or "Loyers perçus (SCPI)" not in p4 or f"À partir de la {N_REF}e année" not in p4:
                ko["pdf:page4"] = "légendes « Loyers perçus » et « Loyers réinvestis », phrase « À partir de la 7e année »"
            if f"perçus jusqu’à la {N_REF}e année (équilibre du financement), puis réinvestis pour les versements suivants jusqu’à la fin du financement, tous les loyers étant perçus ensuite" not in p7:
                ko["pdf:page7"] = "hypothèses : loyers perçus jusqu'à l'équilibre puis réinvestis"

# équilibre jamais atteint (SCPI en direct trop petite) : option sans effet, comportement de « false »
cs = charge("client_reinvest_apres_exemple.json")
cs["scpi"].update(initial=1000, mensuel=0)
ds = model.prepare(cs, version="29/11/2026")
if ds["reinv_apres"] or not ds["reinv_apres_sans_effet"] or ds["bascule"] is not None:
    ko["sans_effet"] = "N=None : l'option doit être sans effet et signalée"

# validation gen.py : valeurs acceptées / refusées
def erreurs(modif):
    x = charge("client_reinvest_apres_exemple.json"); modif(x)
    return " | ".join(valider(x)[0])
if erreurs(lambda x: None):
    ko["valider:ok"] = erreurs(lambda x: None)
if "financement retenu" not in erreurs(lambda x: x["financement"].update(retenu=False)):
    ko["valider:sans_financement"] = "apres_autofinancement doit être refusé sans financement retenu"
if "reinvestir_loyers" not in erreurs(lambda x: x["scpi"].update(reinvestir_loyers="oui")):
    ko["valider:valeur"] = "toute autre chaîne doit être refusée"
# les autres modes ne changent pas
for nom, attendu in (("client_exemple.json", (False, False)), ("client_reinvest_exemple.json", (True, False))):
    dm = model.prepare(charge(nom), version="29/11/2026")
    if (dm["reinv"], dm["reinv_apres"]) != attendu:
        ko["modes:" + nom] = (dm["reinv"], dm["reinv_apres"], "attendu", attendu)
print("OK" if not ko else f"ÉCART : {ko}")
sys.exit(1 if ko else 0)
