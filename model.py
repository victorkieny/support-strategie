"""Modèle du support « Stratégie patrimoniale » : données client (JSON) -> données de génération.
Les calculs viennent des simulateurs de Victor (JavaScript exécuté tel quel, cf. engine.py)."""
import datetime, json, os, re

from engine import run_financement, run_direct_apres_equilibre, run_direct_leg

MOIS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
HYP_DEFAUT = {"taux_av_per": 0.055, "scpi_brut": 0.055, "fiscalite_comptant": 0.20, "scpi_reval": 0.005, "loyers_taux_simu": 0.055}
APPORT_DEFAUT = 750
APPORT_MIN = 750            # plancher de l'apport du financement (frais initiaux affichés « d'apport ») : valeur par défaut ajustable à la hausse seulement
REINV_APRES = "apres_autofinancement"
ROLES_AV = {          # page 3 : rôle de l'assurance-vie, choisi par Victor pour chaque client (av.role ; absent = « rentabiliser », texte historique)
    "rentabiliser": "Rentabiliser ton capital, tout en le gardant disponible.",
    "diversifier": "Diversifier ton patrimoine financier, à travers des moteurs de performance décorrélés les uns des autres.",
}
LIVRETS_AGREGE = "Livrets bancaires"       # poste d'origine global : « prélevé sur tes livrets bancaires », sans répartition par livret


def est_livret(libelle):
    """Livret bancaire ou réglementé (Livret A, LDD/LDDS, LEP, livret jeune...) ou poste global « Livrets bancaires »."""
    return bool(re.match(r"\s*(livret|ldds?\b|lep\b)", libelle, re.I))


def montants_leviers(d):
    """Montants affichés dans les leviers « Versement initial » et « Versement mensuel » (page 1) : source unique pour build.py et gen.py."""
    hf = bool(d.get("financement"))
    ini = d["av"]["initial"] + d["scpi"]["initial"] + d["per"]["initial"] + (d["fin"]["apport"] if hf else 0)
    mens = d["av"]["mensuel"] + d["scpi"]["mensuel"] + d["per"]["mensuel"] + (d["fin"]["effort"] if hf else 0)
    return ini, mens


def prepare(c, version=None):
    """Transforme les entrées d'un client (cf. spec/client_exemple.json) en données prêtes pour build.py."""
    y, m, j = (int(x) for x in c["rdv"]["date"].split("-"))
    fi = c["financement"]
    per = {k: v for k, v in c["per"].items() if k != "economie_annee1"}
    eco1 = c["per"].get("economie_annee1")       # économie d'impôt réelle année 1 (simulateur PER), sinon versement × TMI
    per["taux_eco"] = eco1 / (per["initial"] + 12 * per["mensuel"]) if eco1 else c.get("leviers", {}).get("tmi", 0)
    h = {**HYP_DEFAUT, **c.get("hypotheses", {})}
    d = {
        "client": {"prenom": " et ".join(c["client"]["prenoms"]), "nom": c["client"]["nom"], "registre": c["client"]["registre"]},
        "titre": c.get("titre"),
        "sous_titre": c.get("sous_titre"),                    # None : sous-titre par défaut de la page 1
        "date_rdv": f"{j} {MOIS_FR[m - 1]} {y}",
        "passe": c["rdv"].get("passe", "brouillon"),
        "fictif": c.get("fictif", False),                     # exemples et tests uniquement
        "version": version or datetime.date.today().strftime("%d/%m/%Y"),
        "situation": {"precaution": c["situation"]["precaution"], "investir": {"montant": c["situation"]["investir"]}, "composition": c["situation"].get("composition", []), "origine": c["situation"].get("origine", [])},
        "objectifs": c["objectifs"],
        "financement": fi["retenu"],
        "docs_fournis": c.get("docs_fournis", []),
        "mensuel_texte": c.get("mise_en_place", {}).get("mensuel_texte"),   # texte libre sous « Versement mensuel » (page 1), remplace la phrase par défaut
        "deja_souscrit": c.get("mise_en_place", {}).get("deja_souscrit"),   # None ou {"montant": ..., "date": ...} : souscriptions faites, étape finale « versements mensuels »
        "signe": c.get("mise_en_place", {}).get("signe"),   # None ou liste parmi "scpi", "per", "av" : enveloppes déjà signées (page « mise en place »), sans étape finale
        "etude_faite": bool(c.get("mise_en_place", {}).get("etude_financement_faite", False)),   # True : étape « Étude du financement » marquée réalisée (page « mise en place », financement retenu)
        "sans_mise_en_place": bool(c.get("mise_en_place", {}).get("masquer_page", False)),   # True : page « mise en place » retirée, bloc « À savoir » en haut de la dernière page, pieds x/N recalculés
        "logement": {"statut": fi.get("logement", "locataire"), "par": fi.get("heberge_par", "la personne qui t’héberge")},   # locataire | heberge
        "pertinence": fi.get("pertinence", {}),
        "horizons": tuple(c.get("horizons", (10, 20, 30))),
        "horizon_courbe": c.get("horizon_courbe"),            # page 5 : la courbe peut aller plus loin que les barres (None = dernier horizon)
        "leviers": c.get("leviers", {}),
        "declare": c.get("declare") or {},                    # montants communiqués par le client à l'audit (initial, precaution, mensuel), affichés discrètement en page 1
        "has_per": (per["initial"] + per["mensuel"]) > 0,      # sans PER : 3 enveloppes (pas de colonne, de page ni de mention PER)
        "av": c["av"], "scpi": c["scpi"], "per": per,
        "fin": ({"apport": fi.get("apport", APPORT_DEFAUT), "emprunte": fi["emprunte"], "duree": fi["duree"],
                 "taux": fi["taux"], "assurance": fi.get("assurance", 0.0), "loyers_taux_simu": h["loyers_taux_simu"]}
                if fi["retenu"] else None),             # sans financement : None (jamais des zéros, un oubli doit planter)
        "hyp": {"taux_av_per": h["taux_av_per"], "scpi_brut": h["scpi_brut"],
                "fiscalite_comptant": h["fiscalite_comptant"], "scpi_reval": h["scpi_reval"]},
    }
    d["hyp"]["scpi_distribution"] = h["scpi_brut"] * (1 - h["fiscalite_comptant"])   # part perçue après impôt
    # page 4 (effort réel) : n'existe que s'il y a un PER (économie d'impôt) ou une SCPI (loyers, en direct ou financée)
    # assurance-vie déjà constituée à mettre en avant (page 2) : montants qui restent investis après l'opération, un contrat par ligne ;
    # sans versement nouveau en assurance-vie, l'enveloppe disparaît alors des étapes, légendes et hypothèses de projection
    ae = c["situation"].get("av_existante")
    d["av_exist"] = ({"detail": ae["detail"], "total": sum(p["montant"] for p in ae["detail"])} if ae else None)
    d["av_cache"] = bool(ae) and (c["av"]["initial"] + c["av"]["mensuel"]) == 0
    # plusieurs contrats d'assurance-vie nouveaux (av.contrats : 2 ou 3, ex. moyen terme et long terme) : affichage seulement, les calculs
    # restent ceux d'une seule assurance-vie (même hypothèse de rendement, projection linéaire : la somme des contrats = av.initial / av.mensuel)
    ct = c["av"].get("contrats")
    d["av_contrats"] = ([{"nom": k["nom"].strip(), "initial": k["initial"], "mensuel": k["mensuel"],
                          "role": k.get("role") or "rentabiliser"} for k in ct] if ct else None)
    d["has_sd"] = (c["scpi"]["initial"] + c["scpi"]["mensuel"]) > 0         # SCPI en direct (sinon : aucune mention de la SCPI en direct)
    # page « relais » (financement retenu seulement) : à partir de quand les loyers couvrent la mensualité du financement.
    # Affichée par défaut dès qu'un financement est retenu (décision du 03/12/2026) ; page_relais: false la retire explicitement
    d["page_relais"] = (c.get("page_relais") is not False) and fi["retenu"]
    # loyers de la SCPI en direct réinvestis (choix du client, demandé avant chaque dossier) : jamais de valeur par défaut, cf. gen.py
    # scpi.reinvestir_loyers : true (tout réinvestir), false (rien), ou "apres_autofinancement" (loyers perçus tant que le financement n'est pas
    # couvert, puis les versements suivants réinvestissent leurs loyers : option « Réinvestir les loyers après l'autofinancement » du simulateur du site).
    # Ne jamais faire bool() sur la valeur : la chaîne serait lue comme « tout réinvestir ».
    mode = c["scpi"].get("reinvestir_loyers")
    d["reinv"] = (mode is True) and d["has_sd"]
    d["reinv_apres"] = (mode == REINV_APRES) and d["has_sd"]
    d["reinv_apres_sans_effet"] = False
    d["bascule"] = None
    if d["reinv_apres"] and not fi["retenu"]:
        raise ValueError("scpi.reinvestir_loyers = apres_autofinancement exige un financement retenu (l'équilibre n'existe pas sans financement)")
    # sans versement mensuel ni financement, il n'y a pas d'effort mensuel à montrer : page absente (division par zéro sinon)
    prog_mensuel = c["av"]["mensuel"] + c["scpi"]["mensuel"] + per["mensuel"]
    d["page_effort"] = (d["has_per"] or d["has_sd"] or fi["retenu"]) and (prog_mensuel > 0 or fi["retenu"])
    f = d["fin"]
    if f is None:                                             # variante sans financement : aucun calcul de financement
        return d
    r = run_financement(f, d["hyp"], max(d["horizons"]))      # simulateur de Victor (JavaScript, tel quel)
    f["mensualite_exacte"] = r["mensualite"]
    f["mensualite"] = round(r["mensualite"])                  # mensualité affichée (assurance comprise)
    f["mensualite_pret"] = r["mensualite_pret"]               # hors assurance (amortissement du capital)
    f["loyers"] = round(r["loyer_mois1"])                     # loyer mensuel brut de la SCPI financée, année 1
    f["effort"] = round(r["effort_m1"])                       # effort réel du 1er mois (diminue ensuite)
    f["effort_fin"] = round(r["effort_fin"])
    f["annee_limite"] = r["annee_limite"]                     # année de comparaison (autofinancement, sinon fin du financement)
    f["annee_autofinancement"] = r["annee_autofinancement"]
    f["effort_total"] = round(r["effort_total"])
    f["patrimoine_avec"] = round(r["avec"])
    f["parts_sans"] = round(r["capital_sans"])
    f["loyers_sans"] = round(r["loyers_sans"])
    f["patrimoine_sans"] = round(r["sans"])                   # parts + loyers perçus cumulés (non réinvestis)
    f["levier"] = f["patrimoine_avec"] - f["patrimoine_sans"]   # le simulateur affiche 1 € de moins (arrondi)
    f["levier_pct"] = round(r["levier_pct"])
    if d["reinv_apres"]:                                      # année d'équilibre N, avec la SCPI en direct (simulateur du site)
        d["bascule"] = run_direct_apres_equilibre(d, max(d["horizons"]))["annee_bascule"]
        if d["bascule"] is None:                              # équilibre jamais atteint pendant le financement : l'option est sans effet
            d["reinv_apres"], d["reinv_apres_sans_effet"] = False, True
    return d


_EXEMPLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spec", "client_exemple.json")
DATA = prepare(json.load(open(_EXEMPLE, encoding="utf-8")), version="19/11/2026") if os.path.exists(_EXEMPLE) else None


def eur(x, dec=0):
    s = f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")
    return s + " €"


def num(x):
    return f"{x:,.0f}".replace(",", " ")


def simulate(d, horizons=(10, 20, 30), horizon_courbe=None):
    """Projection année par année. AV, PER, SCPI en direct et financement viennent des simulateurs de Victor
    (projection.html et une-pierre-deux-coups.html, exécutés tels quels) ; le modèle ne fait que les assembler.
    `horizon_courbe` (optionnel) prolonge la série année par année au-delà du dernier horizon (courbe de la page 5)."""
    from engine import run_projection
    H = max(max(horizons), horizon_courbe or 0)
    proj = run_projection(d, H)
    sc = None
    if d.get("reinv_apres"):
        # SCPI en direct « loyers perçus jusqu'à l'équilibre, puis réinvestis pour les versements suivants » : deux poches du simulateur du site.
        # Poche A (distribuante) : loyers perçus, qui couvrent le financement ; poche B (réinvestie) : versements après l'année d'équilibre N.
        sc, cum = [], 0.0
        for r in run_direct_apres_equilibre(d, H)["annees"][:H]:
            percu = r["rev_dist_mois"] + (r["rev_percu_b_mois"] or 0.0)            # poche A + poche B (perçue une fois le prêt remboursé)
            cum += percu * 12
            sc.append({"capital": r["cap_dist"] + r["cap_reinv"], "revenusCumules": cum, "revenuMensuel": percu, "reinvMois": r["rev_reinv_mois"]})
    fin = d["fin"]
    rf = run_financement(fin, d["hyp"], H)["annees"] if fin else None
    fisc = d["hyp"]["fiscalite_comptant"]
    tmi = d["leviers"].get("tmi", 0)
    prog = d["av"]["mensuel"] + d["scpi"]["mensuel"] + d["per"]["mensuel"]
    invest0 = d["situation"]["investir"]["montant"] + (d["av_exist"]["total"] if d.get("av_exist") else 0)   # AV déjà constituée : comptée comme versement initial
    loy_dir = loy_fin = 0.0
    out, series = {}, {}
    for y in range(1, H + 1):
        a, p, s = proj["av"][y - 1], proj["per"][y - 1], (sc[y - 1] if sc else proj["scpi"][y - 1])
        f = rf[y - 1] if fin else {"loyer": 0.0, "valeur": 0.0, "crd": 0.0, "loyer_mois": 0.0, "loyer_net": 0.0, "loyer_net_mois": 0.0}   # sans financement : rien
        loy_fin += f["loyer_net"]          # brut pendant le prêt (charges déductibles), imposé une fois le prêt remboursé (simulateur)
        # déjà nets de fiscalité dans projection.html (fiscaliteEuropeenne, taux effectif). Loyers réinvestis (reinvestir) : ils sont
        # dans le capital de la SCPI (le simulateur les y ajoute) et ne sont pas perçus : rien à déduire de la poche du client.
        loy_dir = 0.0 if d["reinv"] else s["revenusCumules"]
        versé = invest0 + 12 * y * prog + (12 * fin["mensualite_exacte"] * min(y, fin["duree"]) if fin else 0)
        impot = (d["per"]["initial"] + 12 * y * d["per"]["mensuel"]) * d["per"]["taux_eco"]
        total = a["capital"] + p["capital"] + s["capital"] + f["valeur"] - f["crd"]
        rec = {
            "av": a["capital"], "per": p["capital"], "scpi": s["capital"], "fin": f["valeur"] - f["crd"], "total": total,
            "versé": versé, "impot": impot, "loyers": loy_dir + loy_fin,
            "poche": versé - impot - loy_dir - loy_fin,
            "loyers_mois": (0.0 if d["reinv"] else s["revenuMensuel"]) + f["loyer_net_mois"],      # loyers perçus (hors réinvestis), nets de fiscalité
            "loy_dir_mois": 0.0 if d["reinv"] else s["revenuMensuel"],   # loyers mensuels perçus nets de la seule SCPI en direct (page 4)
            "reinv_mois": s["revenuMensuel"] if d["reinv"] else (s["reinvMois"] if sc else 0.0),     # loyers mensuels réinvestis (équivalent mensuel d'un réinvestissement annuel)
            "loy_fin_mois": f["loyer_net_mois"],         # loyer mensuel de la SCPI en financement (page 4) : brut pendant le prêt, net ensuite
        }
        series[y] = rec
        if y in horizons:
            out[y] = rec
    out["series"] = series
    return out


def vases(d):
    """Cascade mensuelle (1er mois) : versements programmés + participation au financement,
    moins économie PER et loyers SCPI en direct perçus."""
    prog_av, prog_sc, prog_per = d["av"]["mensuel"], d["scpi"]["mensuel"], d["per"]["mensuel"]
    part = d["fin"]["effort"] if d["fin"] else 0    # participation mensuelle au financement (0 sans financement)
    eco = prog_per * d["per"]["taux_eco"]
    loy_dir = 0.0 if d["reinv"] else d["scpi"]["initial"] * d["hyp"]["scpi_distribution"] / 12     # loyers perçus au 1er mois (réinvestis : aucun)
    brut = prog_av + prog_sc + prog_per + part
    reel = brut - eco - loy_dir
    return dict(av=prog_av, sc=prog_sc, per=prog_per, part=part, eco=eco,
                loy_dir=loy_dir, brut=brut, reel=reel, prog=prog_av + prog_sc + prog_per)


def loyer_mensuel_scpi(r, d):
    """Loyer mensuel net des SCPI en direct à un horizon (sortie de simulate) : loyers perçus, ou loyers générés par le capital quand ils sont réinvestis
    (mêmes loyers dans les deux cas, seul leur usage change). Valeur du simulateur, aucun calcul ici."""
    return r["reinv_mois"] if d["reinv"] else r["loy_dir_mois"]


def revenu_passif_horizon(r, d, h):
    """Revenu passif mensuel à l'horizon h (page 5) : loyers nets des SCPI en direct et, une fois le financement remboursé, de la SCPI financée.
    None pendant le financement : ses loyers servent alors à le rembourser (page « relais »), ils ne sont pas un revenu."""
    if d["fin"] and h <= d["fin"]["duree"]:
        return None
    return loyer_mensuel_scpi(r, d) + r["loy_fin_mois"]


def relais(d):
    """Page « relais » : de l'année 1 à la fin du financement, la mensualité face aux loyers perçus (SCPI en financement + SCPI en direct).
    Tout vient de une-pierre-deux-coups.html (jambe SCPI en direct, avec l'option après équilibre si le dossier la retient) ; ici on assemble.
    SCPI en direct réinvestie en totalité (reinvestir_loyers = true) : ses loyers ne sont pas perçus, ils ne couvrent donc pas la mensualité.
    N = année où les loyers couvrent la mensualité (None : jamais pendant le financement)."""
    f = d["fin"]
    ini, men = (0, 0) if d["reinv"] else (d["scpi"]["initial"], d["scpi"]["mensuel"])
    r = run_direct_leg(d, f["duree"], ini, men, bool(d["reinv_apres"]))
    mens = f["mensualite_exacte"]
    # Loyers réinvestis (produits mais non perçus), affichés au-dessus des loyers perçus (décision du 21/12/2026 : le client voit tout ce que ses SCPI génèrent).
    # Option « après autofinancement » : poche B du simulateur (rev_reinv_mois) ; réinvestissement total : loyers du capital de la SCPI en direct (projection.html,
    # même série que la page 5) ; sinon aucun. Ils ne couvrent pas la mensualité : total, effort et N ne les comptent pas.
    reinv = {}
    if d["reinv"]:
        reinv = {y: v["reinv_mois"] for y, v in simulate(d, (f["duree"],))["series"].items()}
    rows = []
    for a in r["annees"][:f["duree"]]:
        tot = a["loyer_mois"] + a["rev_dist_mois"]
        ri = reinv.get(a["annee"], 0.0) if d["reinv"] else (a["rev_reinv_mois"] or 0.0)
        rows.append(dict(annee=a["annee"], fin=a["loyer_mois"], dir=a["rev_dist_mois"], total=tot, reinv=ri, produit=tot + ri,
                         effort=max(mens - tot, 0.0), effort_fin=max(mens - a["loyer_mois"], 0.0)))
    # Colonne « Départ » (1er mois du financement, avant tout loyer de la SCPI en direct) : sans elle, la colonne « 1 an » reprend le loyer
    # de la SCPI en direct calculé sur le capital de FIN d'année 1 (convention du simulateur) et ne retrouve pas l'effort du 1er mois (pages 3, 4, 6).
    # Loyer de la SCPI financée du 1er mois = valeur du simulateur (loyer_mois1) ; absente quand aucun loyer direct n'est perçu en année 1
    # (elle serait identique à la colonne « 1 an »).
    depart = None
    if rows and rows[0]["dir"] > 0.0001:
        loy1 = r["loyer_mois1"]
        depart = dict(annee=0, fin=loy1, dir=0.0, total=loy1, reinv=0.0, produit=loy1, effort=max(mens - loy1, 0.0), effort_fin=max(mens - loy1, 0.0))
    return dict(mens=mens, rows=rows, N=r["annee_autofinancement"], depart=depart)


HORIZONS_EFFORT = (5, 10, 15)    # page 4 : 1er mois, puis dans 5, 10 et 15 ans (indépendant des horizons de la page 5)


def evolution(d):
    """Page 4 : ce que financent chaque mois l'économie d'impôt du PER et les loyers des SCPI, au 1er mois puis à chaque horizon.
    Le versement programmé (brut) est celui du 1er mois (participation au financement comprise, nette des loyers de la SCPI
    financée). Les loyers qui s'y ajoutent ensuite viennent des simulateurs : SCPI en direct (versements mensuels et
    revalorisation des parts déjà acquises) et progression du loyer de la SCPI financée (revalorisation), qui réduit la
    participation au financement. L'économie d'impôt du PER est gardée constante (tranche constante)."""
    v = vases(d)
    sim = simulate(d, HORIZONS_EFFORT)
    l1_fin = sim["series"][1]["loy_fin_mois"]
    plafond = v["brut"] - v["eco"]
    pts = [("Au 1er mois", v["loy_dir"], 0.0)]
    for h in HORIZONS_EFFORT:
        r = sim[h]
        gain_fin = 0.0
        if d["fin"]:
            # financement terminé avant l'horizon : la participation disparaît ; sinon elle baisse avec le loyer de la SCPI financée
            gain_fin = v["part"] if h > d["fin"]["duree"] else r["loy_fin_mois"] - l1_fin
        pts.append((f"Dans {h} ans", r["loy_dir_mois"] + gain_fin, r["reinv_mois"]))   # reinv_mois : non nul seulement en mode « après autofinancement »
    cols = []
    for lab, loy, reinv in pts:
        loy = min(max(loy, 0.0), plafond)
        cols.append(dict(label=lab, loy=loy, eco=v["eco"], reel=plafond - loy, brut=v["brut"], reinv=reinv))
    return cols


if __name__ == "__main__":
    import json
    s = simulate(DATA)
    for y, v in [(k, x) for k, x in s.items() if k != "series"]:
        print(y, {k: round(x) for k, x in v.items()})
    print({k: round(v, 1) for k, v in vases(DATA).items()})


def evolution_reinv(d):
    """Page 4, loyers de la SCPI en direct réinvestis : la quantité investie par mois augmente, l'effort réel reste le même.
    Colonnes : effort réel (bas, constant), économie d'impôt du PER, loyers réinvestis de la SCPI en direct (haut, croissants).
    Les loyers de la SCPI financée ne figurent pas et ne modifient pas l'effort affiché : ils remboursent la banque, ils ne sont pas
    investis (décision du 26/11/2026 ; l'effort est donc légèrement surévalué pour un client avec financement, la baisse figure
    page 6). Seule la fin du financement retire la participation au financement (horizon > durée).
    Au 1er mois aucun loyer n'est encore réinvesti (délai de jouissance).
    Les loyers réinvestis viennent du simulateur (projection.html, reinvestir) : réinvestis une fois par an dans le simulateur,
    affichés ici en équivalent mensuel."""
    v = vases(d)
    sim = simulate(d, HORIZONS_EFFORT)
    base_effort = v["brut"] - v["eco"]
    cols = [dict(label="Au 1er mois", effort=base_effort, eco=v["eco"], reinv=0.0)]
    for h in HORIZONS_EFFORT:
        r = sim[h]
        part_h = 0.0 if (d["fin"] and h > d["fin"]["duree"]) else v["part"]   # financement terminé : plus de participation
        effort = max(v["brut"] - v["part"] + part_h - v["eco"], 0.0)
        cols.append(dict(label=f"Dans {h} ans", effort=effort, eco=v["eco"], reinv=r["reinv_mois"]))
    for c in cols:
        c["total"] = c["effort"] + c["eco"] + c["reinv"]
    return cols
