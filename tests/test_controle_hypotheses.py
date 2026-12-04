"""Point (1) : gen.py refuse toute hypothèse différente des valeurs fixes (fiscalité 20 %, revalorisation 0,5 %, taux AV/PER 5,5 %, SCPI 5,5 %).
Contrôles : chaque hypothèse modifiée est refusée avec son nom et la valeur fixe ; les valeurs fixes (écrites explicitement) et l'absence du bloc sont acceptées ;
une hypothèse inconnue ou non numérique est refusée ; refus aussi en ligne de commande (code 1, aucun PDF).
Usage : python3 tests/test_controle_hypotheses.py"""
import tempfile
from _outils import spec, erreurs, lancer_gen, conclure

FIXES = {"taux_av_per": 0.055, "scpi_brut": 0.055, "fiscalite_comptant": 0.20, "scpi_reval": 0.005, "loyers_taux_simu": 0.055}   # écrites en dur : indépendantes du code testé
AUTRES = {"taux_av_per": 0.06, "scpi_brut": 0.05, "fiscalite_comptant": 0.30, "scpi_reval": 0.01, "loyers_taux_simu": 0.06}
ko = {}
base = spec("client_exemple.json")

c = spec("client_exemple.json"); c["hypotheses"] = dict(FIXES)
if [e for e in erreurs(c) if "hypotheses" in e]:
    ko["valeurs fixes"] = "les valeurs fixes écrites explicitement doivent être acceptées"
c = spec("client_exemple.json"); c.pop("hypotheses", None)
if [e for e in erreurs(c) if "hypotheses" in e]:
    ko["bloc absent"] = "l'absence du bloc hypotheses doit être acceptée"
for k, v in AUTRES.items():
    c = spec("client_exemple.json"); c["hypotheses"] = {**FIXES, k: v}
    e = [x for x in erreurs(c) if f"hypotheses.{k}" in x]
    if len(e) != 1 or "hypothèse fixe" not in e[0]:
        ko[f"{k} = {v}"] = f"refus attendu, message nommant l'hypothèse : {e}"
for nom, val in (("hypothèse inconnue", {"scpi_rendement": 0.055}), ("valeur non numérique", {"scpi_brut": "5,5 %"}), ("valeur booléenne", {"scpi_brut": True})):
    c = spec("client_exemple.json"); c["hypotheses"] = val
    if not [x for x in erreurs(c) if "hypotheses." in x]:
        ko[nom] = "refus attendu"
c = spec("client_exemple.json"); c["hypotheses"] = {**FIXES, "fiscalite_comptant": 0.30}
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    if r.returncode != 1 or pdf or "hypotheses.fiscalite_comptant" not in r.stdout:
        ko["ligne de commande"] = f"code 1 sans PDF attendu : code {r.returncode}, pdf {pdf}, sortie {r.stdout[-300:]}"
conclure(ko, "hypothèses : valeurs fixes acceptées, chaque écart (20 %, 0,5 %, 5,5 %, 5,5 %), nom inconnu ou valeur non numérique refusé")
