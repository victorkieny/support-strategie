"""Page « relais » : le montant affiché est la somme des loyers PRODUITS (perçus + réinvestis), l'encart sous le graphique explique l'usage des loyers (décision du 21/12/2026).
Contrôles : model.relais(d) donne par année reinv (loyers réinvestis, non perçus) et produit = total + reinv ; total, effort et N ne comptent que les loyers perçus ;
option « après autofinancement » : reinv nul jusqu'à N puis positif ; réinvestissement total : reinv > 0 dès l'année 1 ; loyers perçus : reinv nul partout ;
graphique : légende et couche « Loyers réinvestis (non perçus) » seulement s'il y en a, total produit au sommet de la dernière colonne ;
PDF : KPI « Loyers produits dans 25 ans » = produit de la dernière année, encart « Ce que produisent tes SCPI » dans sa variante (perçus / perçus puis réinvestis / tout réinvestis),
sans « rente viagère » ni « nous » ; aucun encart sans SCPI en direct.
Usage : python3 tests/test_relais_loyers_produits.py"""
import copy, re, tempfile
from _outils import spec, lancer_gen, pages, conclure, norm
import build, model

ko = {}


def cas(nom, c):
    d = model.prepare(c, version="21/12/2026")
    return d, model.relais(d)


def pdf_page7(c, tmp):
    """Texte de la page 7 (page relais), apostrophes, espaces insécables et exposants « e » normalisés ; (None, erreur) si la génération échoue."""
    r, pdf = lancer_gen(c, tmp)
    if not pdf or len(pages(pdf)) < 7:
        return None, (r.stdout + r.stderr)[-300:]
    t = norm(pages(pdf)[6]).replace("’", "'")
    return re.sub(r"(\d) e année", r"\1e année", t), None


# 1. séries
d, R = cas("apres", spec("client_relais_exemple.json"))
for r in R["rows"] + [R["depart"]]:
    if abs(r["produit"] - (r["total"] + r["reinv"])) > 1e-9:
        ko["produit"] = r; break
if any(r["reinv"] > 0.0001 for r in R["rows"] if r["annee"] <= R["N"]) or not all(r["reinv"] > 0 for r in R["rows"] if r["annee"] > R["N"]):
    ko["apres:reinv"] = f"loyers réinvestis attendus à partir de l'année {R['N'] + 1} seulement"
if R["N"] != d["bascule"]:
    ko["apres:N"] = (R["N"], d["bascule"], "N ne compte que les loyers perçus")
dr, Rr = cas("reinv", spec("client_reinvest_exemple.json"))
if not all(r["reinv"] > 0 for r in Rr["rows"]) or Rr["N"] is not None or any(r["dir"] != 0 for r in Rr["rows"]):
    ko["reinvestis:reinv"] = "réinvestis dès l'année 1, rien de perçu en direct, N jamais atteint"
cp = spec("client_relais_exemple.json"); cp["scpi"]["reinvestir_loyers"] = False
dp, Rp = cas("percus", cp)
if any(r["reinv"] != 0 for r in Rp["rows"]):
    ko["percus:reinv"] = "aucun loyer réinvesti attendu"
cs = spec("client_relais_exemple.json"); cs["scpi"].update(initial=0, mensuel=0, reinvestir_loyers=False); cs["av"]["initial"] += 5000    # totaux inchangés (même retouche que test_page_relais.py)
ds, Rs = cas("sans_direct", cs)
if any(r["reinv"] != 0 for r in Rs["rows"]):
    ko["sans_direct:reinv"] = "aucun loyer réinvesti attendu"

# 2. graphique
for nom, RR, attendu in (("apres", R, True), ("reinvestis", Rr, True), ("percus", Rp, False)):
    svg = build.relais_chart(RR)
    if ("Loyers réinvestis (non perçus)" in svg) != attendu or ("url(#hreinv)" in svg) != attendu:
        ko[f"svg:{nom}"] = f"légende et couche hachurée attendues : {attendu}"
    if build.eur(round(RR["rows"][-1]["produit"])) not in svg.replace("\u00a0", " ") and build.eur(round(RR["rows"][-1]["produit"])) not in svg:
        ko[f"svg:{nom}:total"] = "total produit absent au sommet de la dernière colonne"

# 3. PDF
if True:
    for nom, c, RR, extrait, interdits in (
            ("apres", spec("client_relais_exemple.json"), R, f"te sont versés jusqu'à la {R['N']}e année, puis, selon le choix retenu dans ce document, ils sont réinvestis", ("te sont versés chaque mois", "réinvestis en totalité")),
            ("percus", cp, Rp, "te sont versés chaque mois, selon le choix retenu dans ce document", ("réinvestis en totalité", "jusqu'à la")),
            ("reinvestis", spec("client_reinvest_exemple.json"), Rr, "réinvestis en totalité, selon le choix retenu dans ce document : ils ne te sont pas versés", ("te sont versés chaque mois", "jusqu'à la"))):
        with tempfile.TemporaryDirectory() as tmp:           # un dossier par cas : les modèles n'ont pas tous le même nom de client (nom du PDF)
            txt, err = pdf_page7(c, tmp)
        if txt is None:
            ko[f"pdf:{nom}"] = err; continue
        sans_esp = txt.lower().replace(" ", "")               # libellés en petites capitales espacées : comparaison sans espaces
        if "ceque produisenttesscpi".replace(" ", "") not in sans_esp or "loyersproduitsdans25ans" not in sans_esp:
            ko[f"pdf:{nom}:encart"] = "encart ou libellé du KPI « Loyers produits dans 25 ans » absent"
        if norm(build.eur(round(RR["rows"][-1]["produit"]))) + "/mois" not in txt:
            ko[f"pdf:{nom}:montant"] = f"{build.eur(round(RR['rows'][-1]['produit']))}/mois absent du KPI"
        if extrait not in txt:
            ko[f"pdf:{nom}:variante"] = f"phrase attendue absente : {extrait}"
        if any(x in txt for x in interdits) or "rente viag" in txt.lower() or " nous " in txt:
            ko[f"pdf:{nom}:mots"] = "phrase d'une autre variante, « rente viagère » ou « nous » présents"
    with tempfile.TemporaryDirectory() as tmp:               # sans SCPI en direct : aucun encart
        txt, err = pdf_page7(cs, tmp)
    if txt is None:
        ko["pdf:sans_direct"] = err
    elif "ceque produisenttesscpi".replace(" ", "") in txt.lower().replace(" ", ""):
        ko["pdf:sans_direct"] = "pas d'encart sans SCPI en direct"
conclure(ko, "page relais : loyers produits (perçus + réinvestis), couche hachurée, KPI total produit, encart selon le mode, aucun encart sans SCPI en direct")
