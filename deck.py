"""Deck Prez-R2 du client (<slug>.json) : le moteur de présentation lit ce fichier tel quel (data/clients/<slug>.json côté Prez-R2).
Écrit par gen.py après chaque génération réussie, en même temps que le PDF. Le format et les règles de dérivation sont décrits UNE seule fois,
dans le README (section « Deck Prez-R2 »). Ce module est l'implémentation.

Principe : le gabarit est `data/clients/_demo.json` du dépôt public Prez-R2 (cloné à l'exécution, jamais recopié ici : les slides pédagogiques
restent la propriété du moteur). Ce module ne remplace que les slides qui dépendent du client (constat, résilience, impact fiscal, clôture)
et ne recalcule aucune simulation : chaque montant vient du JSON du client, de model.montants_leviers ou des jeux de valeurs fixes ci-dessous.
Les textes destinés au client (bullets par défaut, questions) viennent de DEFAUTS_PRECOS, source unique côté générateur."""
import copy, json, os, re, subprocess

from model import ROLES_AV, eur, montants_leviers
import compagnon

DEPOT = os.environ.get("PREZ_R2_DEPOT", "/home/claude/victorkieny/Prez-R2")
GABARIT = os.environ.get("PREZ_R2_GABARIT", os.path.join(DEPOT, "data", "clients", "_demo.json"))
FORMAT_DECK = 1       # à incrémenter à tout changement de structure produite ; consigné dans meta.source

# Disponibilité réelle des supports (règle 1 de Prez-R2 : jamais un repère fiscal). Clé = libellé normalisé (minuscules, sans accents ni tirets).
HORIZON = {
    "livret a": "disponible", "ldds": "disponible", "ldd": "disponible", "livret jeune": "disponible", "pel": "disponible", "lep": "disponible",
    "livret bleu": "disponible", "assurance vie": "disponible", "assurance-vie": "disponible", "compte titres": "disponible", "cto": "disponible",
    "compte courant": "disponible",
    "compte a terme": "bloqué à échéance",
    "pea": "5 ans", "pee": "5 ans",
    "scpi": "10 ans +",
    "per": "retraite", "perco": "retraite", "per collectif": "retraite",
    "residence principale": "",
}
SEUIL_LIGNES_SUPPORTS = 6        # au-delà, règle 4bis de Prez-R2 (nom court sans établissement) : avertissement, jamais de troncature silencieuse

# Jeux de valeurs fixes de la simulation « Valoriser son épargne à l'abri de la fiscalité » (av-impact-40), sortis du simulateur de Victor (jamais recalculés ici).
SEUIL_IMPACT = 1000
IMPACT = {
    True: {"hypothese": "Hypothèse : 500 € investis chaque mois, 5 % de rendement annuel, sur 40 ans.", "verse": 240000, "assuranceVie": 724799, "bancaire": 507302, "ecart": 217497},
    False: {"hypothese": "Hypothèse : 100 € investis chaque mois, 5 % de rendement annuel, sur 40 ans.", "verse": 48000, "assuranceVie": 148200, "bancaire": 103200, "ecart": 45000},
}

QUESTIONS = ["Quid du versement programmé ?", "Quid du versement initial ?"]
DEFAUTS_PRECOS = {       # bullets au tutoiement (seul registre supporté) ; <TMI> et <annee> remplacés à la construction
    "per": ["Impacter ta fiscalité : TMI <TMI> % = <TMI> % de rentabilité fiscale instantanée",
            "Abonder ce PER en versements programmés + option versements complémentaires fin <annee>"],
    "av": ["Rentabiliser ton épargne, tout en la gardant disponible",
           "Te placer à l'abri de la fiscalité, et hors masse successorale",
           "Diversifier les moteurs de performance de ton patrimoine"],
    "scpi": ["Créer un complément de revenus passifs grâce aux loyers perçus chaque mois",
             "Allocation de SCPI diversifiée géographiquement et sectoriellement pour constituer ton patrimoine immobilier"],
    "scpi_A": "Tes revenus SCPI complètent l'effort d'épargne, en tenant compte de ta fiscalité",
    "scpi_B": "Rentabiliser ton effort d'épargne, en tenant compte de ta fiscalité",
    "fin": ["Une partie de ton effort d'épargne dope ton patrimoine grâce au levier du financement",
            "Tes revenus SCPI compensent l'effort d'épargne du financement, et améliorent ton profil bancaire"],
}
QUESTIONS_FIN = ["Quid de la participation mensuelle ?"]
# Slides pédagogiques copiées du gabarit, dont le gabarit est au vouvoiement : passées au tutoiement (seul registre supporté, décision du 20/12/2026).
# Correspondance exacte (le genre compte : « Votre TMI » → « Ta TMI ») ; un vouvoiement résiduel sur ces slides est signalé par avertissements().
TUTOIEMENT_PEDAGOGIQUE = {
    "Votre épargne reste disponible à tout moment, elle n'est jamais bloquée.": "Ton épargne reste disponible à tout moment, elle n'est jamais bloquée.",
    "Montant de votre versement": "Montant de ton versement",
    "Votre TMI": "Ta TMI",
    "Votre économie d'impôt": "Ton économie d'impôt",
}
SLIDES_PEDAGOGIQUES_TU = ("av-pourquoi", "av-synthese", "per-mecanisme", "per-mecanisme-tmi45")
VOUVOIEMENT = re.compile(r"\b(vous|votre|vos)\b", re.I)
LIBELLE_STATUT = "Déjà en place"
ACCENTS = ["or", "bleu", "or", "bleu"]


def _norm(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[-_]", " ", t)).strip()


def _eur(x):
    return compagnon._eur(x)


def _horizon(libelle):
    """Disponibilité réelle d'un support ; None si le support n'est pas dans la table (à demander à Victor, puis à ajouter ici)."""
    n = _norm(libelle)
    for cle in sorted(HORIZON, key=len, reverse=True):          # plus long d'abord : « livret jeune » avant « livret a »
        if f" {_norm(cle)} " in f" {n} ":      # mot(s) entiers, n'importe où : « Épargne salariale - PEE », « Livret A - BPDA », « SCPI Corum »
            return HORIZON[cle]
    return None


def verifier(c):
    """Erreurs bloquantes propres au deck (appelé par gen.valider, avant toute génération)."""
    E = []
    for p in c["situation"].get("composition", []):
        if _horizon(p["libelle"]) is None:
            E.append(f"composition « {p['libelle']} » : support absent de la table de disponibilité (deck.HORIZON) : demander sa disponibilité réelle à Victor, puis l'ajouter")
    if c["per"]["initial"] + c["per"]["mensuel"] > 0 and (c.get("leviers") or {}).get("tmi") is None:
        E.append("leviers.tmi : requis pour le deck (bullets du PER) dès qu'il y a un PER")
    bf = c.get("budget_fiscalite")
    if bf is not None and not (isinstance(bf, str) and 5 <= len(bf.strip()) <= 120):
        E.append("budget_fiscalite : texte de 5 à 120 caractères (ex. « Impôt sur les revenus de 2026 : +7 500 € »), ou champ absent")
    return E


def avertissements(c):
    W = []
    if len(c["situation"].get("composition", [])) > SEUIL_LIGNES_SUPPORTS:
        W.append(f"deck : plus de {SEUIL_LIGNES_SUPPORTS} supports en page constat : règle 4bis de Prez-R2 (ne garder que le type de support, pas l'établissement) à appliquer si la slide déborde")
    if not c.get("a_terme"):
        W.append("deck NON écrit : a_terme absent (le moteur Prez-R2 ne sait pas afficher la clôture sans bloc « À terme ») ; poser la question a_terme à Victor, puis régénérer")
    return W


def ensure_gabarit():
    if not os.path.exists(GABARIT):
        os.makedirs(os.path.dirname(DEPOT), exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", "https://github.com/victorkieny/Prez-R2", DEPOT], check=True)
    return GABARIT


def _kpis(c):
    """Composition des KPI de la slide constat (table de référence de Prez-R2, Bloc 2) ; ordre et libellés fixes."""
    prec = c["situation"]["precaution"]
    prec = prec["montant"] if isinstance(prec, dict) else prec
    inv = c["situation"]["investir"]
    lev = c.get("leviers") or {}
    mens = f"{_eur(c['declare']['mensuel'])}/mois"
    complements = []
    if c["per"]["initial"] + c["per"]["mensuel"] > 0 and "impot_annee" in lev:
        complements.append((f"Impôt sur le revenu {int(lev['annee_impot']) - 1}", _eur(lev["impot_annee"])))
    if c["financement"]["retenu"]:
        complements.append(("Capacité de financement", f"{_eur(lev['capacite_mensualite'])}/mois"))
    if complements:
        liste = [("Épargne disponible hors épargne de précaution", _eur(inv)), ("Capacité d'épargne mensuelle", mens)] + complements
    else:
        liste = [("Épargne de précaution", _eur(prec)), ("Épargne disponible", _eur(prec + inv)), ("Capacité d'épargne mensuelle", mens)]
    return [{"label": l, "valeur": v, "accent": ACCENTS[i]} for i, (l, v) in enumerate(liste)]


def _supports(c):
    """Lignes d'épargne existantes, dans l'ordre du JSON (liquidité décroissante, voulue en amont), résidence principale en dernier."""
    L = [{"nom": p["libelle"], "montant": p["montant"], "horizon": _horizon(p["libelle"])} for p in c["situation"].get("composition", [])]
    return sorted(L, key=lambda s: _norm(s["nom"]) == "residence principale")      # tri stable : seul le poste « résidence principale » passe après


def _montant_detail(initial, mensuel):
    """Champ montant de cloture-detail : chaîne simple pour un seul montant mensuel, objet {initial, programme} sinon (ordre d'affichage géré par le gabarit)."""
    if initial and mensuel:
        return {"initial": _eur(initial), "programme": _eur(mensuel)}
    if initial:
        return {"initial": _eur(initial)}
    return f"{_eur(mensuel)}/mois"


def _preconisations(c, d):
    """(reflexion, detail) : listes de préconisations dans l'ordre fixe PER, assurance-vie, SCPI en direct, SCPI en financement, « déjà en place » en tête."""
    lev = c.get("leviers") or {}
    deja = set(compagnon.cles_deja_en_place(c))
    reflexion, detail = [], []

    def ajouter(cle, nom, bullets, initial, mensuel, questions=QUESTIONS):
        base = {"nom": nom, "bullets": bullets}
        if cle in deja:
            statut = {"label": LIBELLE_STATUT, "detail": compagnon._montants({"initial": initial, "mensuel": mensuel})}
            reflexion.append({**base, "statut": statut}); detail.append({**base, "statut": statut})
        else:
            reflexion.append({"nom": nom, "questions": list(questions), "bullets": bullets})
            detail.append({"nom": nom, "montant": _montant_detail(initial, mensuel), "bullets": bullets})

    per, av, scpi = c["per"], c["av"], c["scpi"]
    if per["initial"] + per["mensuel"] > 0:
        b = [t.replace("<TMI>", str(round(lev["tmi"] * 100))).replace("<annee>", str(int(c["rdv"]["date"][:4]) + 1)) for t in DEFAUTS_PRECOS["per"]]
        ajouter("per", "PER", b, per["initial"], per["mensuel"])
    if av["initial"] + av["mensuel"] > 0:
        if av.get("contrats"):
            for k in av["contrats"]:
                ajouter("av", f"Assurance-vie {k['nom'].strip()}", [ROLES_AV[k.get("role", "rentabiliser")]], k["initial"], k["mensuel"])
        else:
            ajouter("av", "Assurance-vie", list(DEFAUTS_PRECOS["av"]), av["initial"], av["mensuel"])
    if scpi["initial"] + scpi["mensuel"] > 0:
        variante = "scpi_B" if scpi.get("reinvestir_loyers") is True else "scpi_A"
        ajouter("scpi", "SCPI en direct", DEFAUTS_PRECOS["scpi"] + [DEFAUTS_PRECOS[variante]], scpi["initial"], scpi["mensuel"])
    if c["financement"]["retenu"]:
        reflexion.append({"nom": "SCPI en financement", "questions": list(QUESTIONS_FIN), "bullets": list(DEFAUTS_PRECOS["fin"])})
        detail.append({"nom": "SCPI en financement", "montant": f"{_eur(d['fin']['effort'])}/mois", "bullets": list(DEFAUTS_PRECOS["fin"])})
    en_tete = lambda L: [p for p in L if "statut" in p] + [p for p in L if "statut" not in p]      # tri stable : « déjà en place » d'abord
    return en_tete(reflexion), en_tete(detail)


def nb_etats_constat(supports, kpis):
    """Nombre d'états de la slide constat (js/slides/constat.js) : état 0 (titre), un par support, un pour les objectifs, un par KPI.
    Le gabarit (5 supports, 3 KPI) en compte 10 ; un client à 4 supports et 4 KPI en compte 10 par coïncidence, 3 supports et 3 KPI en compte 8."""
    return 2 + len(supports) + len(kpis)


def nb_etats(slide_type, precos):
    """Nombre d'états (clics) d'une slide de clôture, calculé comme le moteur (js/slides/cloture-reflexion.js et cloture-detail.js) : état 0 = titre et budget,
    puis par préconisation un état pour le nom, un par puce et (réflexion seulement, hors « déjà en place ») un par question, puis un état « À terme ».
    Le JSON doit porter exactement ce nombre dans `states` : trop peu, les dernières lignes ne s'affichent jamais ; trop, des clics à vide."""
    n = 1
    for p in precos:
        n += 1 + len(p.get("bullets", []))
        if slide_type == "cloture-reflexion" and "statut" not in p:
            n += len(p.get("questions", []))
    return n + 1


def _budget(c):
    ligne = (f"Capacité d'épargne mensuelle : {_eur(c['declare']['mensuel'])}/mois ; "
             f"Capacité d'investissement initial : {_eur(c['declare']['initial'])}.")
    return [ligne] + ([c["budget_fiscalite"].strip()] if c.get("budget_fiscalite") else [])


def _a_terme(c):
    if not c.get("a_terme"):
        return None
    return {"label": "À terme", "ligne": True, "bullets": [{"texte": x.strip()} for x in c["a_terme"]]}


def _montant_initial_resilience(c):
    """Base du graphique des slides de résilience (règle Q5bis de Prez-R2) : épargne à investir, 1 000 € minimum, sinon arrondi au multiple de 5 000 € inférieur.
    Simple base d'affichage, pas une simulation."""
    inv = c["situation"]["investir"]
    return max(1000, (inv // 5000) * 5000)


def _tutoyer_pedagogique(deck):
    """Passe au tutoiement les slides pédagogiques du gabarit. Refuse (ValueError) si un vouvoiement subsiste : le gabarit a changé, la table
    TUTOIEMENT_PEDAGOGIQUE est à compléter, jamais de vouvoiement silencieux dans un deck de client tutoyé."""
    def conv(o):
        if isinstance(o, str):
            return TUTOIEMENT_PEDAGOGIQUE.get(o, o)
        if isinstance(o, dict):
            return {k: conv(v) for k, v in o.items()}
        if isinstance(o, list):
            return [conv(v) for v in o]
        return o
    reste = []

    def cherche(o, chemin):
        if isinstance(o, str):
            if VOUVOIEMENT.search(o):
                reste.append(f"{chemin} : {o}")
        elif isinstance(o, dict):
            for k, v in o.items():
                cherche(v, f"{chemin}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                cherche(v, f"{chemin}[{i}]")
    for i, s in enumerate(deck["slides"]):
        if s["id"] in SLIDES_PEDAGOGIQUES_TU:
            deck["slides"][i] = conv(s)
            cherche(deck["slides"][i], s["id"])
    if reste:
        raise ValueError("vouvoiement résiduel dans les slides pédagogiques du gabarit (compléter TUTOIEMENT_PEDAGOGIQUE) : " + " | ".join(reste))


def construire(c, d, version):
    """Deck complet du client. c : JSON du client ; d : model.prepare(c) ; version : AAAA-MM-JJ (même date que le PDF)."""
    with open(ensure_gabarit(), encoding="utf-8") as f:
        deck = json.load(f)
    deck = copy.deepcopy(deck)
    _tutoyer_pedagogique(deck)
    deck["meta"]["client"] = c["client"]["nom"]
    deck["meta"]["date"] = c["rdv"]["date"]
    deck["meta"]["source"] = {"passe": c["rdv"].get("passe", "brouillon"), "version": version, "format_deck": FORMAT_DECK}
    mens_total = montants_leviers(d)[1]
    pre_refl, pre_det = _preconisations(c, d)
    for s in deck["slides"]:
        i = s["id"]
        if s["type"] == "constat":
            s["kpis"], s["supports"], s["objectifs"] = _kpis(c), _supports(c), list(c["objectifs"])
            s["states"] = [{} for _ in range(nb_etats_constat(s["supports"], s["kpis"]))]
        elif i in ("av-resilience", "av-resilience-covid"):
            s["montantInitial"] = _montant_initial_resilience(c)
        elif i == "av-impact-40":
            s.update(IMPACT[mens_total >= SEUIL_IMPACT])
        elif i in ("cloture-reflexion", "cloture-detail"):
            s["budget"] = _budget(c)
            s["preconisations"] = pre_refl if i == "cloture-reflexion" else pre_det
            s["states"] = [{} for _ in range(nb_etats(i, s["preconisations"]))]
            at = _a_terme(c)
            if at is not None:
                s["aTerme"] = at
            else:
                s.pop("aTerme", None)
    return deck


def ecrire(c, d, version, chemin):
    deck = construire(c, d, version)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(deck, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return deck
