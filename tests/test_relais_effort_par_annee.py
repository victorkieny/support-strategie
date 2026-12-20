"""Page « relais » : un montant d'effort restant (€/mois) au-dessus de chaque colonne, de l'année 1 à l'année précédant N (plus de libellé « Effort X € » unique).
Contrôles sur le graphique SVG (build.relais_chart) : les montants arrondis de model.relais(d) (effort > 0) apparaissent en texte « effort » (couleur sable),
dans l'ordre (colonne « Départ » puis années), un par colonne ; aucun montant pour N et après ; l'ancien libellé « Effort X € » a disparu ; cas sans N (financement sans SCPI en direct) :
un montant par année et l'étiquette de la mensualité relevée au-dessus des montants. Et le PDF généré du modèle de référence contient bien ces montants.
Usage : python3 tests/test_relais_effort_par_annee.py"""
import re, tempfile
from _outils import spec, lancer_gen, pages, conclure
import build, model

ko = {}
TAN = build.C["tan"]


def montants_svg(svg):
    return [m for fill, m in re.findall(r'<text [^>]*fill="([^"]+)"[^>]*>([^<]*)</text>', svg) if fill == TAN]


def verifier(nom, c):
    d = model.prepare(c)
    R = model.relais(d)
    attendu = [str(round(r["effort"])) for r in ([R["depart"]] if R.get("depart") else []) + R["rows"] if round(r["effort"]) > 0]    # « Départ » (1er mois) d'abord
    svg = build.relais_chart(R)
    if montants_svg(svg) != attendu:
        ko[nom] = f"montants {montants_svg(svg)} ≠ {attendu}"
    if R["N"] and len(attendu) != R["N"] - 1 + (1 if R.get("depart") else 0):
        ko[nom + " N"] = f"{len(attendu)} montants attendus avant N={R['N']} (« Départ » compris)"
    if not R["N"] and len(attendu) != len(R["rows"]):
        ko[nom + " sans N"] = "un montant par année attendu"
    if re.search(r"Effort\s+\d", re.sub(r"<[^>]+>", " ", svg)):
        ko[nom + " ancien libellé"] = "« Effort X € » unique encore présent"
    return d, R, svg


d, R, svg = verifier("avec SCPI en direct", spec("client_relais_exemple.json"))
c = spec("client_relais_exemple.json"); c["scpi"] = {"initial": 0, "mensuel": 0}
d2, R2, svg2 = verifier("sans SCPI en direct", c)
if R2["N"] is not None:
    ko["sans N"] = f"N jamais atteint attendu : {R2['N']}"
else:                                                           # l'étiquette de la mensualité est relevée quand le dernier montant occupe le bord droit
    y_mens = [float(y) for y, txt in re.findall(r'<text x="[^"]+" y="([^"]+)"[^>]*>(Mensualité[^<]*)</text>', svg2)]
    y_ligne = float(re.search(r'<line x1="[^"]+" y1="([^"]+)" x2="[^"]+" y2="\1" stroke="[^"]+" stroke-width="1.6"', svg2).group(1))
    if not y_mens or y_mens[0] > y_ligne - 15:
        ko["étiquette mensualité"] = f"relevée au-dessus des montants attendue : y={y_mens}, ligne={y_ligne}"

with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(spec("client_relais_exemple.json"), tmp)
    t = " ".join(pages(pdf)) if pdf else ""
    if not pdf or not all(m in t.split("prennent le relais")[-1] for m in montants_svg(svg)):
        ko["PDF"] = "montants d'effort absents de la page relais du PDF"
conclure(ko, "page relais : un montant d'effort restant par année avant N, étiquette de la mensualité dégagée, ancien libellé unique retiré")
