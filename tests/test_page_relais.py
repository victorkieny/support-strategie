"""Test de la page « Quand tes loyers prennent le relais » (financement retenu seulement ; affichée par défaut, retirée par page_relais: false, décision du 03/12/2026).
Contrôles : page présente par défaut avec financement, champ absent (9 pages, pieds « x/9 ») ; retirée avec page_relais: false (8 pages) ; jamais produite sans financement ; séries par année cohérentes (total = loyer SCPI financée
+ loyers perçus de la SCPI en direct ; effort = mensualité - total, plancher 0 ; N = première année où le total couvre la mensualité) ;
N = 7 de référence (simulateur 98162a1, même N que la bascule du mode « après autofinancement ») ; cas sans SCPI en direct : N jamais atteint, effort décroissant,
texte « Pas avant la fin » ; réinvestissement total : seule la SCPI financée compte ; validation de gen.py ; les 7 autres tests ne sont pas touchés.
Usage : python3 tests/test_page_relais.py"""
import copy, json, os, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import model, build
from gen import valider

def charge(nom):
    return json.load(open(os.path.join(RACINE, "spec", nom), encoding="utf-8"))

def texte_pdf(c, tmp, nom):
    f = os.path.join(tmp, nom + ".json"); json.dump(c, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), f, "--out", tmp, "--version", "2026-11-29"], capture_output=True, text=True, cwd=RACINE)
    if r.returncode != 0:
        return None, (r.stdout + r.stderr)[-400:]
    pdf = [x for x in os.listdir(tmp) if x.endswith(".pdf")][0]
    p = os.path.join(tmp, pdf)
    pages = int([l for l in subprocess.run(["pdfinfo", p], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages")][0].split()[1])
    txt = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
    os.remove(p)
    return (pages, txt), None

ko = {}
N_REF = 7
c = charge("client_relais_exemple.json")
d = model.prepare(c, version="29/11/2026")
R = model.relais(d)
mens = d["fin"]["mensualite_exacte"]
if len(R["rows"]) != d["fin"]["duree"]:
    ko["duree"] = (len(R["rows"]), d["fin"]["duree"])
if R["N"] != N_REF or R["N"] != d["bascule"]:
    ko["N"] = (R["N"], "attendu", N_REF, "bascule", d["bascule"])
prem = next((r["annee"] for r in R["rows"] if r["total"] >= mens), None)
if prem != R["N"]:
    ko["N_premiere_annee"] = (prem, R["N"])
for r in R["rows"]:
    if abs(r["total"] - (r["fin"] + r["dir"])) > 1e-9 or abs(r["effort"] - max(mens - r["total"], 0)) > 1e-9:
        ko[f"ligne:{r['annee']}"] = r
        break
if any(r["effort"] > 0 for r in R["rows"] if r["annee"] >= R["N"]) or any(R["rows"][i]["total"] < R["rows"][i - 1]["total"] - 1e-9 for i in range(1, len(R["rows"]))):
    ko["monotonie"] = "effort nul dès N, loyers perçus croissants"

# colonne « Départ » (1er mois, avant tout loyer de la SCPI en direct) : même effort que les pages 3, 4 et 6, distinct de la colonne « 1 an » (loyers directs de fin d'année 1)
dep = R["depart"]
if dep is None or dep["dir"] != 0 or round(dep["effort"]) != d["fin"]["effort"] or abs(dep["effort"] - (mens - dep["fin"])) > 1e-9:
    ko["depart"] = (dep, "effort du 1er mois attendu (= effort du financement, loyers directs nuls)")
elif not dep["effort"] > R["rows"][0]["effort"] > 0 or abs(dep["fin"] - R["rows"][0]["fin"]) > 1e-9:
    ko["depart:an1"] = (dep["effort"], R["rows"][0]["effort"], "« Départ » > « 1 an » > 0 et même loyer financé attendus")
svg = build.relais_chart(R)
if svg.count(">Départ<") != 1 or ">1\u00a0an<" in svg:
    ko["depart:axe"] = "étiquette « Départ » attendue une fois, « 1 an » omise"

with tempfile.TemporaryDirectory() as tmp:
    # page présente par défaut (champ absent) avec financement retenu
    c0 = copy.deepcopy(c); c0.pop("page_relais")
    res, err = texte_pdf(c0, tmp, "defaut")
    if err or res[0] != 9 or "Quand tes loyers prennent le relais" not in res[1] or "/9" not in res[1]:
        ko["defaut"] = err or (res[0], "9 pages avec la page relais attendues par défaut")
    # page retirée explicitement
    cf = copy.deepcopy(c); cf["page_relais"] = False
    res, err = texte_pdf(cf, tmp, "retiree")
    if err or res[0] != 8 or "prennent le relais" in res[1] or "/8" not in res[1]:
        ko["retiree"] = err or (res[0], "8 pages sans la page relais attendues avec page_relais: false")
    # page présente (champ explicite à true)
    res, err = texte_pdf(c, tmp, "relais")
    if err:
        ko["relais"] = err
    else:
        pages, txt = res
        if pages != 9 or "Quand tes loyers prennent le relais" not in txt or f"{N_REF}e année" not in txt.replace(" ", " ") or "/9" not in txt:
            ko["relais:pdf"] = (pages, "page, N ou pieds x/9 manquants")
        pg = txt.split("\f")[6]                                  # page 7 : la page relais (la mention légale de la page 8 contient « crédit »)
        if "prennent le relais" not in pg or "crédit" in pg.lower() or "SONCAS" in pg:
            ko["relais:mots"] = "page relais absente en page 7 ou mot interdit"
    # sans SCPI en direct : jamais d'équilibre, la SCPI financée seule ne couvre pas la mensualité
    cs = copy.deepcopy(c)
    cs["scpi"].update(initial=0, mensuel=0, reinvestir_loyers=False); cs["av"]["initial"] += cs["scpi"].get("initial", 0) + 5000
    ds = model.prepare(cs, version="29/11/2026"); Rs = model.relais(ds)
    if Rs["N"] is not None or any(r["dir"] != 0 for r in Rs["rows"]) or not Rs["rows"][0]["effort"] > Rs["rows"][-1]["effort"] > 0:
        ko["sans_direct"] = (Rs["N"], Rs["rows"][0]["effort"], Rs["rows"][-1]["effort"])
    if Rs["depart"] is not None or ">Départ<" in build.relais_chart(Rs):
        ko["sans_direct:depart"] = "pas de colonne « Départ » sans loyer direct en année 1 (identique à « 1 an »)"
    res, err = texte_pdf(cs, tmp, "sans_direct")
    if err or "Pas avant la fin" not in res[1]:
        ko["sans_direct:pdf"] = err or "texte « Pas avant la fin » absent"
    # réinvestissement total : les loyers de la SCPI en direct ne sont pas perçus
    cr = copy.deepcopy(c); cr["scpi"]["reinvestir_loyers"] = True
    Rr = model.relais(model.prepare(cr, version="29/11/2026"))
    if any(r["dir"] != 0 for r in Rr["rows"]) or Rr["N"] is not None:
        ko["reinvestissement_total"] = (Rr["N"], "aucun loyer direct perçu attendu")
    if Rr["depart"] is not None:
        ko["reinvestissement_total:depart"] = "pas de colonne « Départ » quand les loyers directs sont réinvestis en totalité"

# validation gen.py
def erreurs(modif):
    x = charge("client_relais_exemple.json"); modif(x)
    return " | ".join(valider(x)[0])
if erreurs(lambda x: None):
    ko["valider:ok"] = erreurs(lambda x: None)
if "financement retenu" not in erreurs(lambda x: x["financement"].update(retenu=False)):
    ko["valider:sans_financement"] = "page_relais doit être refusé sans financement retenu"
if "page_relais" not in erreurs(lambda x: x.update(page_relais="oui")):
    ko["valider:type"] = "page_relais non booléen doit être refusé"
# sans financement retenu : jamais de page, que le champ soit absent ou à false ; false reste accepté
csf = charge("client_sans_financement_exemple.json")
if model.prepare(csf, version="29/11/2026")["page_relais"]:
    ko["sans_financement:defaut"] = "aucune page relais sans financement retenu"
csf["page_relais"] = False
if valider(csf)[0] or model.prepare(csf, version="29/11/2026")["page_relais"]:
    ko["sans_financement:false"] = "page_relais: false sans financement doit être accepté, sans page"
# valeur nulle : traitée comme l'absence (défaut = affichée)
cn = charge("client_exemple.json"); cn["page_relais"] = None
if not model.prepare(cn, version="29/11/2026")["page_relais"]:
    ko["null"] = "page_relais null = défaut (affichée avec financement)"
print("OK" if not ko else f"ÉCART : {ko}")
sys.exit(1 if ko else 0)
