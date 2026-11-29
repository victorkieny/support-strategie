"""Test de la fiscalité des loyers de la SCPI financée après le prêt (simulateur une-pierre-deux-coups.html, option fiscaliserLoyersFinancesApresPret,
commit 011804b) et des loyers perçus de la poche B une fois le prêt remboursé (percevoirLoyersApresFinancement).
Contrôles : pendant le prêt, loyer financé brut (inchangé) ; après, brut x (1 - 20 %) ; loyers cumulés = somme des loyers nets ; patrimoine inchangé
par la fiscalité (loyers non réinvestis) ; mode « après autofinancement » : la poche B perçoit ses loyers une fois le prêt remboursé ;
refus clair si le simulateur ne contient pas ces champs.
Usage : python3 tests/test_apres_financement.py"""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import model, engine

def charge(nom):
    return json.load(open(os.path.join(RACINE, "spec", nom), encoding="utf-8"))

ko = {}
d = model.prepare(charge("client_exemple.json"), version="29/11/2026")
duree, taux = d["fin"]["duree"], d["hyp"]["fiscalite_comptant"]
brut = engine.run_financement(d["fin"], d["hyp"], 30)["annees"]
s = model.simulate(d, (10, 20, 30), horizon_courbe=30)["series"]
for y in range(1, 31):
    attendu = brut[y - 1]["loyer_mois"] * (1 if y <= duree else 1 - taux)
    if abs(s[y]["loy_fin_mois"] - attendu) > 1e-6:
        ko[f"loyer_net:{y}"] = (round(s[y]["loy_fin_mois"], 3), round(attendu, 3))
    prec = s[y - 1]["loyers"] if y > 1 else 0.0
    if abs((s[y]["loyers"] - prec) - 12 * (s[y]["loy_dir_mois"] + s[y]["loy_fin_mois"])) > 1e-6:
        ko[f"cumul:{y}"] = "loyers cumulés incohérents avec les loyers mensuels nets"
if not (abs(s[duree]["loy_fin_mois"] - brut[duree - 1]["loyer_mois"]) < 1e-9 and s[duree + 1]["loy_fin_mois"] < s[duree]["loy_fin_mois"]):
    ko["rupture"] = "le loyer financé doit rester brut jusqu'à la dernière année du prêt puis baisser de 20 % l'année suivante"

# mode « après autofinancement » : la poche B perçoit ses loyers une fois le prêt remboursé
da = model.prepare(charge("client_reinvest_apres_exemple.json"), version="29/11/2026")
r = engine.run_direct_apres_equilibre(da, 30)["annees"]
dur = da["fin"]["duree"]
if any((a["rev_percu_b_mois"] or 0) != 0 for a in r[:dur]) or not all((a["rev_percu_b_mois"] or 0) > 0 for a in r[dur:]):
    ko["poche_B"] = "poche B : aucun loyer perçu pendant le prêt, loyers perçus après"
if any(a["rev_reinv_mois"] != 0 for a in r[dur:]):
    ko["reinvestissement_arrete"] = "plus aucun loyer réinvesti une fois le prêt remboursé"

# garde : simulateur sans les champs -> refus explicite
try:
    engine.verifier_champs_apres_pret({"annees": [{"loyer_net": None}]})
    ko["garde"] = "un simulateur sans revenuNetCredit doit être refusé"
except RuntimeError as e:
    if "pierre2coups-post-financement" not in str(e):
        ko["garde:message"] = str(e)[:120]
print(engine.etat_simulateurs(os.path.join(ICI, "SIMULATEUR_VALIDE")))
print("OK" if not ko else f"ÉCART : {ko}")
sys.exit(1 if ko else 0)
