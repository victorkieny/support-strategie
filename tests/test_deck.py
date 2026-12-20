"""Test du deck Prez-R2 (<slug>.json, README « Deck Prez-R2 »), clients fictifs de spec/ uniquement.
Contrôles : structure (mêmes slides que le gabarit, seules les slides dépendantes du client changent) ; KPI du constat (4 compositions) ; supports (disponibilité,
résidence principale en dernier) ; préconisations (ordre fixe, bullets, variantes SCPI A/B, contrats d'assurance-vie, « déjà en place » en tête) ;
clôture (montants identiques en brouillon et en final, issus de montants_leviers) ; slides pédagogiques au tutoiement ; jeux de valeurs de av-impact-40 ; montantInitial des slides de résilience ;
refus (support inconnu, TMI absente) ; deck écrit sans bloc « À terme » quand a_terme est absent (optionnel depuis le 20/12/2026) ; une génération complète.
Usage : python3 tests/test_deck.py"""
import copy, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _outils import spec, erreurs, lancer_gen, RACINE   # noqa: E402
import deck, model                                       # noqa: E402

ko = {}


def verifie(nom, cond, detail=""):
    if not cond:
        ko[nom] = detail or "écart"


def fabriquer(c, version="2026-12-03"):
    d = model.prepare(c, version="03/12/2026")
    return deck.construire(c, d, version), d


def slides(dk):
    return {s["id"]: s for s in dk["slides"]}


def avec_terme(c):
    c = copy.deepcopy(c)
    c["a_terme"] = ["Optimiser ta fiscalité", "Épargne de précaution préservée"]
    return c


gabarit = json.load(open(deck.ensure_gabarit(), encoding="utf-8"))
G = slides(gabarit)

# 1. dossier de référence (financement, PER, SCPI en direct, loyers perçus)
c = avec_terme(spec("client_exemple.json"))
dk, d = fabriquer(c)
S = slides(dk)
verifie("mêmes slides que le gabarit", [s["id"] for s in dk["slides"]] == [s["id"] for s in gabarit["slides"]], "ids différents")
dyn = {"constat-demo", "av-resilience", "av-resilience-covid", "av-impact-40", "cloture-reflexion", "cloture-detail"}
ped = [i for i in G if i not in dyn and i not in deck.SLIDES_PEDAGOGIQUES_TU]
verifie("slides pédagogiques identiques au gabarit (hors les 4 passées au tutoiement)", all(S[i] == G[i] for i in ped), str([i for i in ped if S[i] != G[i]]))
verifie("meta", dk["meta"]["client"] == "Alex Martin" and dk["meta"]["date"] == c["rdv"]["date"] and dk["meta"]["chapitres"] == gabarit["meta"]["chapitres"]
        and dk["meta"]["source"] == {"passe": "brouillon", "version": "2026-12-03", "format_deck": deck.FORMAT_DECK}, str(dk["meta"]))
k = S["constat-demo"]["kpis"]
verifie("kpis : 4 avec impôt et financement", [x["label"] for x in k] == ["Épargne disponible\n(hors épargne de précaution)", "Capacité d'épargne mensuelle", "Impôt sur le revenu 2026", "Capacité de financement"]
        and [x["valeur"] for x in k] == ["27 000 €", "700 €/mois", "6 240 €", "700 €/mois"], str(k))
verifie("kpis : plafond déclaré, pas le montant retenu", k[1]["valeur"] == f"{c['declare']['mensuel']} €/mois".replace(f"{c['declare']['mensuel']}", "700"), k[1]["valeur"])
verifie("supports", [(x["nom"], x["montant"], x["horizon"]) for x in S["constat-demo"]["supports"]] == [("Livret A", 15000, "disponible"), ("LDDS", 12000, "disponible"), ("PEA", 15000, "5 ans")], str(S["constat-demo"]["supports"]))
verifie("objectifs mot pour mot", S["constat-demo"]["objectifs"] == c["objectifs"])
R, D = S["cloture-reflexion"], S["cloture-detail"]
verifie("ordre des préconisations", [p["nom"] for p in R["preconisations"]] == ["PER", "Assurance-vie", "SCPI en direct", "SCPI en financement"], str([p["nom"] for p in R["preconisations"]]))
verifie("bullets PER : TMI et année", R["preconisations"][0]["bullets"] == ["Impacter ta fiscalité : TMI 30 % = 30 % de rentabilité fiscale instantanée",
        "Abonder ce PER en versements programmés + option versements complémentaires fin 2027"], str(R["preconisations"][0]["bullets"]))
verifie("SCPI variante A (loyers perçus)", R["preconisations"][2]["bullets"][2] == deck.DEFAUTS_PRECOS["scpi_A"])
verifie("questions", R["preconisations"][1]["questions"] == deck.QUESTIONS and R["preconisations"][3]["questions"] == deck.QUESTIONS_FIN)
verifie("brouillon : montants provisoires affichés (pas « À définir »)", all(p["montant"] != "À définir" and p["montant"] for p in D["preconisations"]), str([p["montant"] for p in D["preconisations"]]))
verifie("budget sur une ligne, plafonds déclarés", R["budget"] == D["budget"] == ["Capacité d'épargne mensuelle : 700 €/mois ; Capacité d'investissement initial : 30 000 €."], str(R["budget"]))
verifie("à terme", R["aTerme"] == D["aTerme"] == {"label": "À terme", "ligne": True, "bullets": [{"texte": "Optimiser ta fiscalité"}, {"texte": "Épargne de précaution préservée"}]}, str(R["aTerme"]))
verifie("budget identique sur les deux slides", R["budget"] == D["budget"])
verifie("bullets identiques sur les deux slides", [p["bullets"] for p in R["preconisations"]] == [p["bullets"] for p in D["preconisations"]])

# nombre d'états des slides de clôture : la formule reproduit le gabarit (3 préconisations) et le moteur atteint bien « À terme »
verifie("états : formule = gabarit (réflexion)", deck.nb_etats("cloture-reflexion", G["cloture-reflexion"]["preconisations"], "aTerme" in G["cloture-reflexion"]) == len(G["cloture-reflexion"]["states"]), str(len(G["cloture-reflexion"]["states"])))
Gc = G["constat-demo"]
verifie("états constat : formule = gabarit (5 supports, 3 KPI)", deck.nb_etats_constat(Gc["supports"], Gc["kpis"]) == len(Gc["states"]), f"{len(Gc['states'])}")
verifie("états constat : deck du client", len(S["constat-demo"]["states"]) == 2 + len(S["constat-demo"]["supports"]) + len(S["constat-demo"]["kpis"]), str(len(S["constat-demo"]["states"])))
verifie("états : formule = gabarit (détail)", deck.nb_etats("cloture-detail", G["cloture-detail"]["preconisations"], "aTerme" in G["cloture-detail"]) == len(G["cloture-detail"]["states"]), str(len(G["cloture-detail"]["states"])))
verifie("états : deck du client", len(R["states"]) == deck.nb_etats("cloture-reflexion", R["preconisations"], True) and len(D["states"]) == deck.nb_etats("cloture-detail", D["preconisations"], True))
verifie("états : plus nombreux avec 4 préconisations que le gabarit", len(D["states"]) > len(G["cloture-detail"]["states"]), f"{len(D['states'])} / {len(G['cloture-detail']['states'])}")

# 2. passe finale : montants issus de montants_leviers / du JSON, jamais recalculés
cf = copy.deepcopy(c); cf["rdv"]["passe"] = "final"
dkf, df = fabriquer(cf)
Df = slides(dkf)["cloture-detail"]["preconisations"]
verifie("final : PER initial + programmé en objet", Df[0]["montant"] == {"initial": model.eur(cf["per"]["initial"]).replace("\u202f", " ").replace("\u00a0", " "), "programme": model.eur(cf["per"]["mensuel"]).replace("\u202f", " ").replace("\u00a0", " ")}, str(Df[0]["montant"]))
verifie("final : financement = effort du simulateur", Df[3]["montant"] == f"{model.eur(df['fin']['effort']).replace(chr(0x202f), ' ').replace(chr(0xa0), ' ')}/mois", str(Df[3]["montant"]))
verifie("final : questions de la réflexion inchangées", slides(dkf)["cloture-reflexion"]["preconisations"] == R["preconisations"])
verifie("meta.source final", dkf["meta"]["source"]["passe"] == "final")
verifie("brouillon = final : mêmes montants de clôture (seul le pied de page du PDF et meta.source distinguent la passe)", [p["montant"] for p in D["preconisations"]] == [p["montant"] for p in Df])

# slides pédagogiques au tutoiement (décision du 20/12/2026) : conversion exacte, rien d'autre ne change
SG = slides(dk)
verifie("tutoiement : lead av-pourquoi et av-synthese", SG["av-pourquoi"]["lead"] == SG["av-synthese"]["lead"] == "Ton épargne reste disponible à tout moment, elle n'est jamais bloquée.", SG["av-pourquoi"]["lead"])
for i in ("per-mecanisme", "per-mecanisme-tmi45"):
    verifie(f"tutoiement : principe {i}", [SG[i]["principe"][k] for k in ("a", "b", "resultat")] == ["Montant de ton versement", "Ta TMI", "Ton économie d'impôt"], str(SG[i]["principe"]))
verifie("tutoiement : aucun vouvoiement dans tout le deck généré", not deck.VOUVOIEMENT.search(json.dumps(dk, ensure_ascii=False)), "")
verifie("tutoiement : seules les 4 slides pédagogiques diffèrent du gabarit hors slides client", all(
    SG[i] == G[i] or i in deck.SLIDES_PEDAGOGIQUES_TU or i in ("constat-demo", "av-resilience", "av-resilience-covid", "av-impact-40", "cloture-reflexion", "cloture-detail") for i in G), "")
try:
    gabarit_casse = copy.deepcopy(json.load(open(deck.ensure_gabarit(), encoding="utf-8")))
    [s for s in gabarit_casse["slides"] if s["id"] == "per-mecanisme"][0]["principe"]["a"] = "Votre nouvelle formule"
    tmp = tempfile.mkdtemp(); gp = os.path.join(tmp, "g.json"); json.dump(gabarit_casse, open(gp, "w", encoding="utf-8"))
    old = deck.GABARIT; deck.GABARIT = gp
    try:
        deck.construire(c, model.prepare(c), "2026-12-03"); refus = False
    except ValueError:
        refus = True
    finally:
        deck.GABARIT = old
    verifie("tutoiement : vouvoiement résiduel dans le gabarit → refus (pas de deck silencieusement faux)", refus)
except Exception as e:
    verifie("tutoiement : test du refus", False, repr(e))

# 3. compositions des KPI
c2 = avec_terme(spec("client_sans_financement_sans_per_exemple.json"))
k2 = slides(fabriquer(c2)[0])["constat-demo"]["kpis"]
prec = c2["situation"]["precaution"]; prec = prec["montant"] if isinstance(prec, dict) else prec
verifie("kpis sans impôt ni financement : précaution, disponible, mensuelle", [x["label"] for x in k2] == ["Épargne de précaution", "Épargne disponible", "Capacité d'épargne mensuelle"]
        and k2[1]["valeur"].replace(" ", "") == f"{prec + c2['situation']['investir']}€", str(k2))
c3 = avec_terme(spec("client_sans_per_exemple.json"))
k3 = slides(fabriquer(c3)[0])["constat-demo"]["kpis"]
verifie("kpis avec financement seul : 3 KPI", [x["label"] for x in k3] == ["Épargne disponible\n(hors épargne de précaution)", "Capacité d'épargne mensuelle", "Capacité de financement"], str(k3))
c4 = avec_terme(spec("client_sans_financement_exemple.json"))
S4 = slides(fabriquer(c4)[0])
verifie("kpis avec impôt seul : 3 KPI", [x["label"] for x in S4["constat-demo"]["kpis"]] == ["Épargne disponible\n(hors épargne de précaution)", "Capacité d'épargne mensuelle", "Impôt sur le revenu 2026"], str(S4["constat-demo"]["kpis"]))
verifie("sans financement : pas de préconisation de financement", "SCPI en financement" not in [p["nom"] for p in S4["cloture-reflexion"]["preconisations"]])

# 4. contrats d'assurance-vie multiples : une préconisation par contrat, rôle en seul bullet
c5 = avec_terme(spec("client_av_contrats_exemple.json"))
S5 = slides(fabriquer(c5)[0])
ct = c5["av"]["contrats"]
noms = [p["nom"] for p in S5["cloture-reflexion"]["preconisations"] if p["nom"].startswith("Assurance-vie")]
verifie("contrats AV : un par contrat", noms == [f"Assurance-vie {k['nom'].strip()}" for k in ct], str(noms))
verifie("contrats AV : un seul bullet de rôle", all(len(p["bullets"]) == 1 for p in S5["cloture-reflexion"]["preconisations"] if p["nom"].startswith("Assurance-vie")))

# 5. déjà en place : statut en tête, sur les deux slides, à la place des questions et du montant
c6 = avec_terme(spec("client_signature_enveloppe_exemple.json"))
S6 = slides(fabriquer(c6)[0])
for sid in ("cloture-reflexion", "cloture-detail"):
    ps = S6[sid]["preconisations"]
    avec = [p for p in ps if "statut" in p]
    verifie(f"déjà en place ({sid}) : en tête", avec and ps[:len(avec)] == avec and all(p["statut"]["label"] == "Déjà en place" and "questions" not in p and "montant" not in p for p in avec), str([p["nom"] for p in ps]))

# 6. jeux de valeurs de av-impact-40 selon le versement mensuel total
mens = model.montants_leviers(d)[1]
verifie("impact : seuil", slides(fabriquer(c)[0])["av-impact-40"]["verse"] == (240000 if mens >= 1000 else 48000), f"mensuel {mens}")
for inv, attendu in ((27000, 25000), (6000, 5000), (4999, 1000), (1500, 1000), (20000, 20000), (22000, 20000)):
    c7 = copy.deepcopy(c); c7["situation"]["investir"] = inv
    verifie(f"montantInitial {inv}", deck._montant_initial_resilience(c7) == attendu, str(deck._montant_initial_resilience(c7)))
verifie("montantInitial posé sur les deux slides", S["av-resilience"]["montantInitial"] == S["av-resilience-covid"]["montantInitial"] == 25000, str(S["av-resilience"].get("montantInitial")))

# 7. refus
c8 = copy.deepcopy(c); c8["situation"]["composition"].append({"libelle": "Bitcoin", "montant": 1000})
verifie("support inconnu refusé", any("Bitcoin" in e for e in erreurs(c8)), str(erreurs(c8)))
c9 = copy.deepcopy(c); c9["leviers"].pop("tmi", None)
verifie("TMI absente refusée avec un PER", any("leviers.tmi" in e for e in erreurs(c9)), str(erreurs(c9)))
c10 = copy.deepcopy(c); c10["budget_fiscalite"] = "x"
verifie("budget_fiscalite invalide refusé", any("budget_fiscalite" in e for e in erreurs(c10)), str(erreurs(c10)))
c11 = copy.deepcopy(c); c11["budget_fiscalite"] = "Impôt sur les revenus de 2026 : +7 500 €"
verifie("budget_fiscalite en 2e ligne", slides(fabriquer(c11)[0])["cloture-reflexion"]["budget"][1] == "Impôt sur les revenus de 2026 : +7 500 €")
c12 = copy.deepcopy(c); c12["situation"]["composition"].append({"libelle": "Résidence principale", "montant": 300000}); c12["situation"]["composition"].insert(0, {"libelle": "Compte courant", "montant": 100})
sup = slides(fabriquer(c12)[0])["constat-demo"]["supports"]
verifie("résidence principale en dernier, sans horizon", sup[-1]["nom"] == "Résidence principale" and sup[-1]["horizon"] == "", str(sup))

# 8. génération complète : le deck est écrit à côté du PDF, JSON valide ; sans a_terme, deck sans « À terme »
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c, tmp)
    sortie = os.path.join(tmp, "out")
    fichier = os.path.join(sortie, "martin-alex.json")
    verifie("génération : deck écrit", r.returncode == 0 and os.path.exists(fichier), r.stdout[-300:] + r.stderr[-300:])
    if os.path.exists(fichier):
        verifie("génération : deck valide", len(json.load(open(fichier, encoding="utf-8"))["slides"]) == len(gabarit["slides"]))
with tempfile.TemporaryDirectory() as tmp:
    c13 = spec("client_exemple.json")
    r, pdf = lancer_gen(c13, tmp)
    f13 = os.path.join(tmp, "out", "martin-alex.json")
    verifie("sans a_terme (cas normal) : PDF et deck écrits, aucun avertissement a_terme", r.returncode == 0 and pdf and os.path.exists(f13) and "a_terme" not in r.stdout, r.stdout[-300:])
    if os.path.exists(f13):
        S13 = slides(json.load(open(f13, encoding="utf-8")))
        verifie("sans a_terme : pas de bloc « À terme » sur les deux clôtures", all("aTerme" not in S13[i] for i in ("cloture-reflexion", "cloture-detail")))
        verifie("sans a_terme : états sans le dernier clic « À terme »", all(len(S13[i]["states"]) == deck.nb_etats(i, S13[i]["preconisations"], False) for i in ("cloture-reflexion", "cloture-detail")),
                str([len(S13[i]["states"]) for i in ("cloture-reflexion", "cloture-detail")]))

if ko:
    for n, v in ko.items():
        print(f"ÉCART {n} : {v}")
    sys.exit(1)
print("OK deck Prez-R2 : structure, KPI, supports, préconisations, clôture, impact, résilience, refus, génération")
