"""Fichier compagnon du support (strategie-<slug>.txt) : le contrat entre ce générateur et le moteur de présentation Prez-R2.
Écrit par gen.py après chaque génération réussie (brouillon comme finale), jamais stocké dans un dépôt ni dans Notion (donnée client).
Le format et les règles de dérivation sont décrits UNE seule fois, dans le README (section « Fichier compagnon »). Ce module est l'implémentation.
Il ne contient aucun texte destiné au client, à l'exception de la phrase de rôle de chaque contrat d'assurance-vie (model.ROLES_AV, source unique)."""
import re, unicodedata

from model import ROLES_AV, eur, montants_leviers

FORMAT = 2          # à incrémenter à tout changement de syntaxe du fichier ; Prez-R2 s'arrête s'il ne connaît pas la valeur
ENVELOPPES = (("per", "PER"), ("av", "Assurance-vie"), ("scpi", "SCPI en direct"))      # ordre d'affichage fixe de la slide de clôture
SLUG_OK = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _ascii(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def _eur(x):
    """Montant en texte brut : espaces simples (pas d'insécables)."""
    return re.sub(r"[\u202f\u00a0]", " ", eur(x))


def slug(c):
    """nom puis prénom, minuscules, sans accents, séparés par des tirets (ex. « Alex Martin » -> martin-alex).
    Le nom de famille est ce qui suit le premier prénom dans client.nom ; sinon (ou pour forcer une forme) client.slug.
    Lève ValueError si le slug ne peut pas être déterminé."""
    cl = c["client"]
    if cl.get("slug") is not None:
        if not isinstance(cl["slug"], str) or not SLUG_OK.match(cl["slug"]):
            raise ValueError("client.slug : minuscules, chiffres et tirets seulement (ex. martin-alex)")
        return cl["slug"]
    prenom, nom = cl["prenoms"][0], cl["nom"]
    if not nom.startswith(prenom + " "):
        raise ValueError(f"client.nom « {nom} » ne commence pas par le prénom « {prenom} » : slug indéterminé, renseigner client.slug")
    s = _ascii(f"{nom[len(prenom) + 1:]} {prenom}")
    if not SLUG_OK.match(s):
        raise ValueError(f"slug dérivé invalide ({s!r}) : renseigner client.slug")
    return s


def verifier(c):
    """Erreurs bloquantes propres au fichier compagnon (appelé par gen.valider, avant toute génération)."""
    E = []
    try:
        slug(c)
    except ValueError as e:
        E.append(str(e))
    at = c.get("a_terme")
    if at is not None and not (isinstance(at, list) and 1 <= len(at) <= 3 and all(isinstance(x, str) and 3 <= len(x.strip()) <= 80 for x in at)):
        E.append("a_terme : liste de 1 à 3 textes courts (3 à 80 caractères), au tutoiement, ou champ absent (fichier compagnon sans bloc A_TERME)")
    return E


def _montants(env):
    parts = []
    if env["initial"]:
        parts.append(f"{_eur(env['initial'])} de versement initial")
    if env["mensuel"]:
        parts.append(f"{_eur(env['mensuel'])}/mois")
    return " ; ".join(parts)


def cles_deja_en_place(c):
    """Enveloppes déjà en place avant le RDV (parmi per, av, scpi), dans l'ordre d'affichage ; liste vide si néant. Partagé avec deck.py."""
    mep = c.get("mise_en_place") or {}
    if mep.get("signe"):
        return [k for k, _ in ENVELOPPES if k in mep["signe"]]
    if mep.get("deja_souscrit") is not None:
        return [k for k, _ in ENVELOPPES if c[k]["initial"] + c[k]["mensuel"] > 0]
    return []


def _deja_en_place(c):
    mep = c.get("mise_en_place") or {}
    lignes = []
    cles = cles_deja_en_place(c)
    if not cles:
        return ["- Déjà en place avant ce RDV: néant"]
    noms = dict(ENVELOPPES)
    lignes.append("- Déjà en place avant ce RDV:")
    lignes += [f"  - {noms[k]} : {_montants(c[k])}" for k in cles]
    ds = mep.get("deja_souscrit")
    if ds and ds.get("montant"):
        lignes.append(f"  - versements mensuels : {ds['montant']}" + (f" ; {ds['date']}" if ds.get("date") else ""))
    return lignes


def texte(c, d, version):
    """Contenu du fichier compagnon. c : JSON du client ; d : model.prepare(c) ; version : AAAA-MM-JJ (même date que le pied de page du PDF)."""
    _, mens = montants_leviers(d)
    cap_ini, cap_mens = c["declare"]["initial"], c["declare"]["mensuel"]      # plafonds communiqués par le client à l'audit (declare, obligatoire), pas les montants retenus
    prec = c["situation"]["precaution"]
    prec = prec["montant"] if isinstance(prec, dict) else prec
    L = [f"FORMAT: {FORMAT}", f"PASSE: {c['rdv'].get('passe', 'brouillon')}", f"VERSION: {version}",
         f"CLIENT: {slug(c)}", f"NOM_AFFICHE: {c['client']['nom']}", "TUTOIEMENT: oui", ""]
    inv = c["situation"]["investir"]
    lev = c.get("leviers") or {}
    kpis = ["KPIS_CONSTAT:", f"Épargne de précaution | {_eur(prec)}",
            f"Épargne disponible | {_eur(prec + inv)}",                     # précaution + épargne à investir (décision du 20/12/2026) ; ignore PEA, PER et assurance-vie existante
            f"Épargne à investir | {_eur(inv)}",
            f"Capacité d'épargne mensuelle | {_eur(cap_mens)}/mois"]
    if c["per"]["initial"] + c["per"]["mensuel"] > 0 and "impot_annee" in lev:       # année des revenus = année de paiement − 1 (comme le levier du PDF)
        kpis.append(f"Impôt sur le revenu {int(lev['annee_impot']) - 1} | {_eur(lev['impot_annee'])}")
    if c["financement"]["retenu"]:
        kpis.append(f"Capacité de financement | {_eur(lev['capacite_mensualite'])}/mois")
    L += kpis + [""]
    L += ["SUPPORTS_EXISTANTS:"] + [f"- {p['libelle']} | {_eur(p['montant'])}" for p in c["situation"].get("composition", [])] + [""]
    L += ["OBJECTIFS:"] + [f"- {o}" for o in c["objectifs"]] + [""]
    L += [f"EFFORT_EPARGNE_MENSUEL_TOTAL: {_eur(mens)}/mois", ""]
    L += ["PRECONISATIONS:"]
    for cle, nom in ENVELOPPES:
        env = c[cle]
        if env["initial"] + env["mensuel"] <= 0:
            L.append(f"- {nom}: non")
            continue
        L.append(f"- {nom}: oui")
        if cle == "av" and env.get("contrats"):
            L += [f"  - {k['nom']} : {ROLES_AV[k.get('role', 'rentabiliser')]}" for k in env["contrats"]]
        else:
            L.append("  bullets: défaut")
        if cle == "scpi":
            L.append(f"  3e bullet (variante {'B' if env.get('reinvestir_loyers') is True else 'A'})")
        if cle == "per":       # les bullets par défaut du PER citent la TMI du client et l'année des versements complémentaires (rdv + 1)
            tmi = (c.get("leviers") or {}).get("tmi")
            if tmi is not None:
                L.append(f"  TMI: {round(tmi * 100)} %")
            L.append(f"  annee_versements_complementaires: {int(c['rdv']['date'][:4]) + 1}")
    fin = c["financement"]["retenu"]
    L.append(f"- SCPI en financement: {'oui' if fin else 'non'}")
    if fin:
        L.append("  bullets: défaut")
    L += _deja_en_place(c) + [""]
    L += ["BUDGET_CLOTURE:", f"Capacité d'épargne mensuelle : {_eur(cap_mens)}/mois ; Capacité d'investissement initial : {_eur(cap_ini)}"]
    if c.get("a_terme"):
        L += ["", "A_TERME:"] + [f"- {x.strip()}" for x in c["a_terme"]]
    return "\n".join(L) + "\n"
