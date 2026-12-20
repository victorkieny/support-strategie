"""Génère le PDF « Stratégie patrimoniale » d'un client : python3 gen.py client.json [--out dossier] [--version AAAA-MM-JJ]
Étapes : contrôles des entrées -> calculs (simulateurs de Victor) -> HTML -> PDF -> contrôles du PDF."""
import argparse, datetime, json, os, re, subprocess, sys

from model import est_livret, LIVRETS_AGREGE, ROLES_AV, montants_leviers, HYP_DEFAUT, APPORT_DEFAUT, APPORT_MIN, eur
import compagnon, deck

HERE = os.path.dirname(os.path.abspath(__file__))
TMI_VALIDES = (0, 0.11, 0.30, 0.41, 0.45)       # barème de l'IR : à vérifier chaque année
MOTS_INTERDITS = [r"\bnous\b", r"\bsocle\b", r"\bscénarios?\b", r"\bindépendant", r"\bProdémial", r"\bde ta poche",
                  r"\bSONCAS\b",          # jamais de mention de SONCAS dans le document (règle du projet)
                  r"\bprogramm"]           # « versement mensuel », jamais « programmé » côté client (glossaire du 03/12/2026)
# hypothèses fixes (règle de Victor, jamais surchargées par client) : les valeurs sont celles de model.HYP_DEFAUT
LIBELLES_HYPOTHESES = {"taux_av_per": "assurance-vie et PER", "scpi_brut": "loyers de la SCPI en direct", "fiscalite_comptant": "fiscalité des loyers de la SCPI en direct",
                       "scpi_reval": "revalorisation des parts de SCPI", "loyers_taux_simu": "loyers de la SCPI en financement"}
NON_AFFICHES = {"source", "label"}      # champs du JSON qui n'apparaissent jamais dans le PDF (declare.source, situation.precaution.label)


def _pct(x):
    return f"{x * 100:g}".replace(".", ",") + " %"


def _textes_client(o, chemin=""):
    """Tous les textes du JSON qui peuvent apparaître dans le PDF, avec leur chemin (pour contrôler les mots interdits sans générer de PDF)."""
    if isinstance(o, str):
        yield chemin, o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in NON_AFFICHES:
                yield from _textes_client(v, f"{chemin}.{k}" if chemin else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _textes_client(v, f"{chemin}[{i}]")


def _credits(txt):
    """Occurrences de « crédit » hors mentions exemptées : « opération de crédit » (mention légale) et « crédit d'impôt » (terme fiscal ; décision du 04/12/2026).
    Le client lit « financement », jamais « crédit »."""
    tn = re.sub(r"\s+", " ", txt)
    return [tn[max(0, m.start() - 25):m.end() + 25].strip() for m in re.finditer(r"cr[ée]dit", tn, flags=re.I)
            if "opération de crédit" not in tn[max(0, m.start() - 25):m.end() + 25]
            and not re.match(r"cr[ée]dits? d[’'‘]\s?imp[ôo]ts?\b", tn[m.start():m.start() + 30], flags=re.I)]


def valider(c):
    """Retourne (erreurs, avertissements). Les erreurs bloquent la génération."""
    E, W = [], []
    cl, fi = c["client"], c["financement"]
    if cl["registre"] not in ("tu", "vous", "couple"):
        E.append("registre : tu, vous ou couple")
    tit = c.get("titre")
    if tit is not None and not (isinstance(tit, list) and 1 <= len(tit) <= 2 and all(isinstance(x, str) and 8 <= len(x.strip()) <= 42 for x in tit)):
        E.append("titre : liste de 1 ou 2 lignes (8 à 42 caractères chacune), ou champ absent pour garder le titre par défaut")
    stt = c.get("sous_titre")
    if stt is not None and not (isinstance(stt, str) and 20 <= len(stt.strip()) <= 240):
        E.append("sous_titre : texte de 20 à 240 caractères, ou champ absent pour garder le sous-titre par défaut (page 1)")
    if len(cl["prenoms"]) != (2 if cl["registre"] == "couple" else 1):
        E.append("prénoms : 2 pour un couple, 1 sinon")
    try:
        datetime.date.fromisoformat(c["rdv"]["date"])
    except ValueError:
        E.append("rdv.date : format AAAA-MM-JJ")
    if c["rdv"].get("passe") not in ("brouillon", "final"):
        E.append("rdv.passe : brouillon ou final")
    apport = fi.get("apport", APPORT_DEFAUT) if fi["retenu"] else 0
    if fi["retenu"]:
        if isinstance(apport, bool) or not isinstance(apport, (int, float)):
            E.append("financement.apport : montant en €, ou champ absent (apport par défaut : " + eur(APPORT_DEFAUT) + ")")
            apport = APPORT_DEFAUT
        elif apport < APPORT_MIN:
            E.append(f"financement.apport = {eur(apport)} : l'apport d'un financement retenu ne peut pas être inférieur à {eur(APPORT_MIN)} (frais initiaux, affichés « d'apport ») ; "
                     f"relever l'apport ou ne pas retenir le financement")
    ini = c["av"]["initial"] + c["scpi"]["initial"] + c["per"]["initial"] + apport
    if ini != c["situation"]["investir"]:
        E.append(f"AV + SCPI + PER (initiaux)" + (" + apport" if fi["retenu"] else "") + f" = {ini} € ≠ épargne à investir {c['situation']['investir']} €")
    dc = c.get("declare")
    # montants communiqués par le client à l'audit : obligatoires (décision du 20/12/2026, tous les supports). Affichés sous « Versement initial » et « Versement mensuel » (page 1) : « jusqu'à X € »,
    # et repris comme plafond (capacité d'investissement initial, capacité d'épargne mensuelle) dans le fichier compagnon
    if dc is None:
        E.append("declare : obligatoire (declare.initial et declare.mensuel, montants communiqués par le client à l'audit, relevés au R1 ou demandés à Victor) ; declare.source facultatif")
    elif not isinstance(dc, dict) or set(dc) - {"initial", "mensuel", "source", "hors_financement"} or not {"initial", "mensuel"} <= set(dc):
        E.append("declare : objet avec initial et mensuel (obligatoires, montants en €), source (texte, non affiché, facultatif) et hors_financement (booléen, facultatif)")
    elif "hors_financement" in dc and (not isinstance(dc["hors_financement"], bool) or (dc["hors_financement"] and not fi["retenu"])):
        E.append("declare.hors_financement : booléen, et true seulement avec un financement retenu (le plafond mensuel de l'audit n'incluait pas l'effort du financement)")
    else:
        nombres = {k: dc[k] for k in ("initial", "mensuel")}
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in nombres.values()):
            E.append("declare : montants en nombres strictement positifs")
        elif ini > dc["initial"]:
            E.append(f"versement initial retenu ({ini} €) supérieur au montant indiqué par le client à l'audit (declare.initial = {dc['initial']} €) : le document ne peut pas afficher « jusqu'à » un plafond dépassé ; où est l'écart ?")
    if c["av"].get("role") is not None and c["av"]["role"] not in ROLES_AV:
        E.append(f"av.role : {' ou '.join(ROLES_AV)}, ou champ absent (texte historique « rentabiliser »)")
    if c["scpi"].get("diversification_europe") is not None and not isinstance(c["scpi"]["diversification_europe"], bool):
        E.append("scpi.diversification_europe : booléen (true : ajoute en page 3 la ligne sur la diversification dans plusieurs pays d'Europe), ou champ absent")
    ct = c["av"].get("contrats")
    if ct is not None:
        # plusieurs contrats d'assurance-vie nouveaux (affichage : pages 2, 3 et « mise en place ») ; les calculs restent ceux d'une seule AV
        nombre = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0
        if not (isinstance(ct, list) and 2 <= len(ct) <= 3 and all(isinstance(k, dict) and set(k) <= {"nom", "initial", "mensuel", "role"}
                and isinstance(k.get("nom"), str) and 3 <= len(k["nom"].strip()) <= 24 and nombre(k.get("initial")) and nombre(k.get("mensuel"))
                and k["initial"] + k["mensuel"] > 0 for k in ct)):
            E.append("av.contrats : liste de 2 ou 3 contrats {nom (3 à 24 caractères), initial, mensuel (€, > 0 au total), role facultatif}, ou champ absent")
        else:
            if sum(k["initial"] for k in ct) != c["av"]["initial"] or sum(k["mensuel"] for k in ct) != c["av"]["mensuel"]:
                E.append(f"av.contrats : somme des contrats ({sum(k['initial'] for k in ct)} € + {sum(k['mensuel'] for k in ct)} €/mois) ≠ av.initial / av.mensuel ({c['av']['initial']} € + {c['av']['mensuel']} €/mois)")
            if len({k["nom"].strip().lower() for k in ct}) != len(ct):
                E.append("av.contrats : noms de contrats distincts requis")
            for k in ct:
                if k.get("role") is not None and k["role"] not in ROLES_AV:
                    E.append(f"av.contrats[{k['nom']}].role : {' ou '.join(ROLES_AV)}, ou champ absent (texte historique « rentabiliser »)")
            if c["av"].get("role") is not None:
                E.append("av.role est sans objet avec av.contrats : le rôle se donne par contrat (av.contrats[].role)")
            if c["situation"].get("av_existante"):
                E.append("av.contrats et situation.av_existante : combinaison non prise en charge par le générateur")
            mp = c.get("mise_en_place") or {}
            if (c.get("financement") or {}).get("retenu") or mp.get("deja_souscrit") or mp.get("signe"):
                E.append("av.contrats avec un financement retenu, mise_en_place.deja_souscrit ou mise_en_place.signe : combinaison non prise en charge (page « mise en place » : une étape par contrat, chemin scindé)")
    if c.get("page_relais") is not None and not isinstance(c["page_relais"], bool):
        E.append("page_relais : true ou false (page « Quand tes loyers prennent le relais », optionnelle)")
    if c.get("page_relais") is True and not fi["retenu"]:
        E.append("page_relais exige un financement retenu : la page compare les loyers à la mensualité du financement")
    rl = c["scpi"].get("reinvestir_loyers")
    if (c["scpi"]["initial"] + c["scpi"]["mensuel"]) > 0 and not (isinstance(rl, bool) or rl == "apres_autofinancement"):
        E.append("scpi.reinvestir_loyers (true, false ou \"apres_autofinancement\") requis dès qu'il y a une SCPI en direct : le client réinvestit-il ses loyers ? À demander (QCM), jamais à déduire")
    if rl == "apres_autofinancement":
        if (c["scpi"]["initial"] + c["scpi"]["mensuel"]) <= 0:
            E.append("scpi.reinvestir_loyers = apres_autofinancement : aucune SCPI en direct dans le dossier")
        if not fi["retenu"]:
            E.append("scpi.reinvestir_loyers = apres_autofinancement exige un financement retenu : l'équilibre (loyers qui couvrent le financement) n'existe pas sans financement")
    comp = c["situation"].get("composition")
    if not comp:
        E.append("situation.composition requise : patrimoine actuel du client, un poste par ligne (libelle, montant), tel que relevé au R1 ; à demander, jamais à déduire")
    else:
        if not (1 <= len(comp) <= 8) or any(not p.get("libelle") or not p.get("montant", 0) > 0 for p in comp):
            E.append("situation.composition : 1 à 8 postes, chacun avec libelle et montant > 0")
        else:
            # règle du 29/11/2026, assouplie le 04/12/2026 : la page 2 affiche précaution + à investir (+ AV existante) comme épargne disponible.
            # Composition < somme : refus (des sommes affichées n'existent pas dans le patrimoine relevé). Composition > somme : avertissement non bloquant
            # (patrimoine relevé qui n'est ni en précaution ni à investir : PEA, crypto, etc.), écart à expliquer.
            aet = sum(p.get("montant", 0) for p in ((c["situation"].get("av_existante") or {}).get("detail") or []) if isinstance(p, dict))
            prec, inv, tot = c["situation"]["precaution"]["montant"], c["situation"]["investir"], sum(p["montant"] for p in comp)
            attendu = prec + inv + aet
            if tot < attendu - 0.01:
                somme = f"précaution {eur(prec)} + épargne à investir {eur(inv)}" + (f" + assurance-vie existante {eur(aet)}" if aet else "") + f" = {eur(attendu)}"
                E.append(f"situation.composition : le patrimoine relevé ({eur(tot)}) < l'épargne affichée en page 2 ({somme}) ; il manque {eur(attendu - tot)} dans la composition : où se trouvent ces sommes ?")
            elif tot > attendu + 0.01:
                W.append(f"composition {eur(tot)} ≠ précaution + investir (+ AV existante) {eur(attendu)} : écart {eur(tot - attendu)} à expliquer à Victor")
    ae = c["situation"].get("av_existante")
    if ae is not None:
        det = ae.get("detail") if isinstance(ae, dict) else None
        if not det or not (1 <= len(det) <= 4) or any(not p.get("libelle") or not p.get("montant", 0) > 0 for p in det):
            E.append("situation.av_existante.detail : 1 à 4 contrats restant investis, chacun avec libelle et montant > 0")
    ori = c["situation"].get("origine")
    if not ori:
        E.append("situation.origine requise : d'où vient l'épargne à investir, poste par poste (libelle identique à la composition, montant) ; à demander, jamais à déduire")
    elif comp:
        lignes = {p["libelle"]: p["montant"] for p in comp if p.get("libelle")}
        if sum(p["montant"] for p in ori) != c["situation"]["investir"]:
            E.append(f"situation.origine : total {sum(p['montant'] for p in ori)} € ≠ épargne à investir {c['situation']['investir']} €")
        livrets_detenus = sum(m for l, m in lignes.items() if est_livret(l))
        agrege = [p for p in ori if p["libelle"].strip().lower() == LIVRETS_AGREGE.lower()]
        if agrege:
            # poste global « Livrets bancaires » : provenance sans répartition par livret, bornée par le total des livrets détenus
            pris = sum(p["montant"] for p in ori if est_livret(p["libelle"]))
            if pris > livrets_detenus:
                E.append(f"situation.origine : livrets prélevés {pris} € > livrets détenus {livrets_detenus} € (composition)")
        for p in ori:
            if p in agrege:
                continue
            if p["libelle"] not in lignes:
                E.append(f"situation.origine : « {p['libelle']} » absent de la composition")
            elif p["montant"] > lignes[p["libelle"]]:
                E.append(f"situation.origine : {p['libelle']} {p['montant']} € > montant détenu {lignes[p['libelle']]} €")
    L = c.get("leviers", {})
    has_per = c["per"]["initial"] + c["per"]["mensuel"] > 0
    if (has_per or "tmi" in L) and L.get("tmi") not in TMI_VALIDES:
        E.append(f"TMI {L.get('tmi')} hors barème {TMI_VALIDES}")
    for o in c.get("objectifs", []):
        if re.search(r"imp[ôo]t\s+20\d\d", o, re.I):
            W.append(f"objectif « {o} » : écrire « impôt sur tes revenus AAAA » (l'année est celle des revenus, pas celle du paiement)")
    if has_per and "impot_annee" not in L:
        E.append("leviers.impot_annee requis dès qu'il y a un PER")
    if has_per:
        if "annee_impot" not in L:
            E.append("leviers.annee_impot requis dès qu'il y a un PER : année de paiement de l'impôt (le levier affiche « l'impôt que tu devrais payer en <annee_impot> sur tes revenus <annee_impot − 1> ») ; à demander (QCM), jamais à déduire")
        else:
            try:
                ok = not isinstance(L["annee_impot"], bool) and 2000 <= int(L["annee_impot"]) <= 2100
            except (TypeError, ValueError):
                ok = False
            if not ok:
                E.append(f"leviers.annee_impot = {L['annee_impot']!r} : année de paiement de l'impôt attendue (ex. 2027)")
    if "annee_versement" in c["per"]:
        av_ = c["per"]["annee_versement"]
        try:
            ok = not isinstance(av_, bool) and int(av_) == av_ and 2000 <= int(av_) <= 2100
        except (TypeError, ValueError):
            ok = False
        if not has_per:
            E.append("per.annee_versement sans PER (initial et mensuel à 0)")
        elif not ok:
            E.append(f"per.annee_versement = {av_!r} : année du versement du PER attendue (ex. 2027)")
        else:
            if int(av_) < int(str(c["rdv"]["date"])[:4]):
                E.append(f"per.annee_versement = {av_} antérieure à l'année du rendez-vous ({str(c['rdv']['date'])[:4]})")
            if "annee_impot" in L and int(L["annee_impot"]) != int(av_) + 1:
                W.append(f"per.annee_versement = {av_} mais leviers.annee_impot = {L['annee_impot']} (attendu {int(av_) + 1} : l'impôt réduit est celui des revenus {av_}, payé en {int(av_) + 1})")
    hyp = c.get("hypotheses", {})
    if not isinstance(hyp, dict):
        E.append("hypotheses : objet attendu (ou champ absent : ne jamais le renseigner)")
    else:
        for k, v in hyp.items():
            if k not in HYP_DEFAUT:
                E.append(f"hypotheses.{k} : hypothèse inconnue ; les hypothèses sont fixes ({', '.join(f'{LIBELLES_HYPOTHESES[x]} {_pct(HYP_DEFAUT[x])}' for x in HYP_DEFAUT)}), ne jamais les renseigner")
            elif isinstance(v, bool) or not isinstance(v, (int, float)) or abs(v - HYP_DEFAUT[k]) > 1e-12:
                E.append(f"hypotheses.{k} = {v!r} ≠ {_pct(HYP_DEFAUT[k])} ({LIBELLES_HYPOTHESES[k]}) : hypothèse fixe, valeur de Victor, jamais surchargée par client (fiscalité 20 %, revalorisation 0,5 %, AV/PER 5,5 %, SCPI 5,5 %)")
    h = c.get("horizons", [10, 20, 30])
    if not (2 <= len(h) <= 3 and list(h) == sorted(set(h))):
        E.append("horizons : 2 ou 3 valeurs strictement croissantes")
    mq = c.get("mise_en_place", {}).get("masquer_page")
    if mq is not None and not isinstance(mq, bool):
        E.append("mise_en_place.masquer_page : true ou false (true retire la page « mise en place »), ou champ absent")
    sg = c.get("mise_en_place", {}).get("signe")
    if sg is not None:
        ok_env = {"scpi", "per", "av"}
        if not (isinstance(sg, list) and sg and set(sg) <= ok_env and len(set(sg)) == len(sg)):
            E.append("mise_en_place.signe : liste non vide parmi « scpi », « per », « av » (sans doublon), ou champ absent")
        elif c.get("mise_en_place", {}).get("deja_souscrit"):
            E.append("mise_en_place.signe et mise_en_place.deja_souscrit sont exclusifs (deja_souscrit marque toutes les enveloppes)")
        elif c.get("mise_en_place", {}).get("masquer_page"):
            E.append("mise_en_place.signe est sans objet avec masquer_page (la page est retirée)")
        elif any(k in sg and not c[k].get("initial", 0) + c[k].get("mensuel", 0) for k in ok_env):
            E.append("mise_en_place.signe : enveloppe absente du dossier (montants à 0)")
    ef = c.get("mise_en_place", {}).get("etude_financement_faite")
    if ef is not None:
        if not isinstance(ef, bool):
            E.append("mise_en_place.etude_financement_faite : true ou false, ou champ absent")
        elif ef and not fi["retenu"]:
            E.append("mise_en_place.etude_financement_faite : sans objet sans financement retenu")
        elif ef and c.get("mise_en_place", {}).get("masquer_page"):
            E.append("mise_en_place.etude_financement_faite est sans objet avec masquer_page (la page est retirée)")
    hc = c.get("horizon_courbe")
    if hc is not None and not (isinstance(hc, int) and max(h) <= hc <= 50):
        E.append("horizon_courbe : entier entre le dernier horizon et 50 ans (courbe de la page 5), ou champ absent")
    if fi["retenu"] and max(h) <= fi["duree"]:
        W.append(f"horizons {list(h)} : aucune barre après la fin du financement ({fi['duree']} ans), les loyers perçus à terme ne seraient pas visibles en page 5 ; "
                 f"proposer un dernier horizon d'au moins {fi['duree'] + 5} ans (règle du 03/12/2026)")
    if fi["retenu"]:
        if not (5 <= fi["duree"] <= 25): E.append("financement.duree hors plage du simulateur (5 à 25 ans)")
        if not (10000 <= fi["emprunte"] <= 500000): E.append("financement.emprunte hors plage du simulateur (10 000 à 500 000 €)")
        if not (0.03 <= fi["taux"] <= 0.075): E.append("financement.taux hors plage du simulateur (3 à 7,5 %)")
    eco1 = (c["per"].get("economie_annee1") or (c["per"]["initial"] + 12 * c["per"]["mensuel"]) * L.get("tmi", 0)) if has_per else 0
    if has_per and eco1 > L.get("impot_annee", 0):
        E.append(f"économie d'impôt PER année 1 ({eco1:.0f} €) supérieure à l'impôt prévisionnel ({L.get('impot_annee')} €)")
    if has_per and "economie_annee1" not in c["per"]:
        W.append("économie d'impôt PER = versement × TMI (approximation) ; renseigner per.economie_annee1 si le cas est limite")
    E += deck.verifier(c)             # supports connus et TMI pour le deck Prez-R2 (README, « Deck Prez-R2 »)
    E += compagnon.verifier(c)       # slug du fichier compagnon et champ a_terme (README, « Fichier compagnon »)
    for chemin, t in _textes_client(c):
        if re.search(r"\bSONCAS\b", t, re.I):
            E.append(f"{chemin} : mention de SONCAS interdite dans le document")
        for ctx in _credits(t):
            E.append(f"{chemin} : « crédit » interdit côté client, écrire « financement » : …{ctx}…")
    return E, W


def controles_pdf(pdf, d, retenu):
    E, W = [], []
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
    attendu = 6 + (1 if retenu else 0) + (1 if d["page_effort"] else 0) + (1 if d.get("page_relais") else 0) - (1 if d.get("sans_mise_en_place") else 0)     # 6 pages de base + financement + effort réel + relais - mise en place retirée
    if n != attendu:
        E.append(f"{n} pages au lieu de {attendu}")
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
    Et, Wt = controles_texte(txt, d, retenu)
    return E + Et, W + Wt


def controles_texte(txt, d, retenu):
    """Contrôles du texte du PDF (pdftotext), séparés du rendu pour pouvoir être testés sans générer de PDF."""
    E, W = [], []
    for mot in MOTS_INTERDITS:
        for m in re.finditer(mot, txt, flags=re.I):
            E.append(f"mot interdit « {m.group(0)} » : …{txt[max(0, m.start()-30):m.end()+30].strip()}…".replace("\n", " "))
    # horizon écrit comme un âge (« estimé à 30 ans ») : le client peut le lire comme son âge ; toujours « dans N ans » (règle du 29/11/2026, tous les supports)
    compact = re.sub(r"\s+", "", txt).upper()
    for m in re.finditer(r"(?:ESTIMÉ|PATRIMOINE)À\d+ANS", compact):
        E.append("horizon formulé comme un âge (« à N ans ») : écrire « dans N ans » : …" + compact[max(0, m.start()-15):m.end()+15] + "…")
    if not d.get("has_per", True):
        for m in re.finditer(r"\bPER\b", txt):
            E.append("« PER » présent alors que le dossier est sans PER : …" + txt[max(0, m.start()-30):m.end()+30].strip().replace("\n", " ") + "…")
    for ctx in _credits(txt):       # « crédit » côté client : refus (« opération de crédit » et « crédit d'impôt » exceptés)
        E.append(f"« crédit » interdit côté client, écrire « financement » : …{ctx}…")
    if not retenu:
        # Les objectifs sont le projet de vie du client, validés un à un par Victor : un objectif peut parler d'emprunt ou de financement
        # (projet d'achat du client) sans que le levier de financement soit recommandé (règle du 30/11/2026, tous les supports).
        # Seules les occurrences en plus de celles des objectifs trahissent un reliquat du levier dans le reste du document.
        mots = r"financement|Démultiplicatrice|emprunt"
        trouves = list(re.finditer(mots, txt, flags=re.I))
        permis = len(re.findall(mots, " ".join(d.get("objectifs", [])), flags=re.I))
        if len(trouves) > permis:
            for m in trouves:
                E.append("mention du financement alors qu'il n'est pas retenu (hors objectifs du client ; " + str(permis) + " occurrence(s) permise(s) dans les objectifs) : …" + txt[max(0, m.start()-30):m.end()+30].strip().replace("\n", " ") + "…")
    if retenu and d["fin"]["duree"] < 15:
        W.append(f"financement de {d['fin']['duree']} ans : page 4, la participation au financement disparaît avant l'horizon de 15 ans, à relire")
    if retenu and d["fin"]["annee_limite"] < d["fin"]["duree"]:
        W.append(f"autofinancement atteint en année {d['fin']['annee_limite']} (avant le terme {d['fin']['duree']}) : page 6 à relire")
    return E, W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("client"); ap.add_argument("--out", default=os.path.join(HERE, "out")); ap.add_argument("--version")
    a = ap.parse_args()
    c = json.load(open(a.client, encoding="utf-8"))
    E, W = valider(c)
    if c["client"]["registre"] != "tu":
        E.append("la version « vous » / « couple » du texte n'existe pas encore : génération refusée plutôt que de produire un texte au tutoiement")
    for w in W: print("  ! " + w)
    if E:
        print("ÉCHEC — corriger avant génération :"); [print("  ✗ " + e) for e in E]; sys.exit(1)
    sys.path.insert(0, HERE)
    import model, build
    v = datetime.date.fromisoformat(a.version).strftime("%d/%m/%Y") if a.version else None
    d = model.prepare(c, version=v)
    dm = (c.get("declare") or {}).get("mensuel")
    if dm is not None:
        mens = montants_leviers(d)[1]
        hors = bool(c["declare"].get("hors_financement"))
        if hors:
            mens -= d["fin"]["effort"]       # plafond de l'audit communiqué hors financement (declare.hors_financement) : l'effort du financement n'est pas comparé
        if mens > dm:
            print("ÉCHEC — corriger avant génération :")
            print(f"  ✗ versement mensuel affiché page 1 ({mens} €, {'financement exclu' if hors else 'financement compris'}) supérieur au montant indiqué par le client à l'audit (declare.mensuel = {dm} €) : où est l'écart ?")
            sys.exit(1)
    if d.get("reinv_apres_sans_effet"):
        print("  ! scpi.reinvestir_loyers = apres_autofinancement : l'équilibre (loyers qui couvrent le financement) n'est jamais atteint pendant le financement ; "
              "l'option est sans effet, les loyers restent perçus (comme false). À signaler à Victor.")
    if d.get("reinv_apres"):
        print(f"  i loyers de la SCPI en direct perçus jusqu'à l'année {d['bascule']} (équilibre), puis réinvestis pour les versements suivants")
    os.makedirs(a.out, exist_ok=True)
    html = build.build(d, os.path.join(HERE, "out", "maquette.html"))
    subprocess.run([sys.executable, os.path.join(HERE, "render.py")], check=True, capture_output=True)
    def propre(t): return re.sub(r'[\\/:*?"<>|]+', " ", t).strip()
    jour = a.version or datetime.date.today().isoformat()      # même date que le pied de page « Version du … »
    pdf = os.path.join(a.out, f"Strategie patrimoniale - {propre(c['client']['nom'])} - {jour}.pdf")
    os.replace(os.path.join(HERE, "out", "Strategie_patrimoniale_maquette.pdf"), pdf)
    E2, W2 = controles_pdf(pdf, d, c["financement"]["retenu"])
    for w in W2: print("  ! " + w)
    if E2:
        print("ÉCHEC contrôles PDF :"); [print("  ✗ " + e) for e in E2]; sys.exit(1)
    fichier_deck = os.path.join(a.out, f"{compagnon.slug(c)}.json")       # deck Prez-R2 : mêmes passe et date que le PDF (README, « Deck Prez-R2 »)
    deck_ecrit = True
    try:
        deck.ecrire(c, d, jour, fichier_deck)
    except ValueError as e:          # gabarit Prez-R2 modifié (vouvoiement résiduel) : le PDF reste produit, le deck non
        deck_ecrit = False
        print("  ! deck NON écrit : " + str(e))
    for w in deck.avertissements(c): print("  ! " + w)
    fichier = os.path.join(a.out, f"strategie-{compagnon.slug(c)}.txt")       # fichier compagnon pour Prez-R2 (README) : mêmes passe et date que le PDF
    with open(fichier, "w", encoding="utf-8") as f:
        f.write(compagnon.texte(c, d, jour))
    print("OK  " + pdf)
    print("OK  " + fichier)
    if deck_ecrit:
        print("OK  " + fichier_deck)


if __name__ == "__main__":
    main()
