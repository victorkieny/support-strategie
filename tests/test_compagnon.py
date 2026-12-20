"""Test du fichier compagnon strategie-<slug>.txt (contrat avec Prez-R2, README « Fichier compagnon »), clients fictifs de spec/ uniquement.
Contrôles : en-tête (FORMAT, PASSE, VERSION, CLIENT, NOM_AFFICHE) ; slug (accents, nom composé, client.slug, refus si indéterminé) ;
dérivation des blocs (montants = source unique montants_leviers, oui/non par enveloppe, variante SCPI A/B, contrats d'assurance-vie, déjà en place, A_TERME) ;
validation de a_terme ; une génération complète : le fichier est écrit à côté du PDF et chaque montant du fichier figure dans le texte du PDF.
Usage : python3 tests/test_compagnon.py"""
import copy, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _outils import spec, norm, lancer_gen, pages, conclure, RACINE   # noqa: E402
import compagnon, model                                                # noqa: E402

ko = {}


def fichier(c, version="2026-12-03"):
    d = model.prepare(c, version="03/12/2026")
    return compagnon.texte(c, d, version), d


def lignes(t):
    return t.splitlines()


def bloc(t, cle):
    """Lignes d'un bloc (de « CLE: » à la ligne vide suivante)."""
    L, out, dedans = lignes(t), [], False
    for l in L:
        if l.startswith(cle + ":"):
            dedans = True
        elif dedans and not l.strip():
            break
        if dedans:
            out.append(l)
    return out


def verifie(nom, cond, detail=""):
    if not cond:
        ko[nom] = detail or "écart"


# 1. dossier de référence : financement, PER, SCPI en direct, loyers perçus
c = spec("client_exemple.json")
t, d = fichier(c)
ini, mens = model.montants_leviers(d)
verifie("en-tête", lignes(t)[:6] == ["FORMAT: 2", "PASSE: brouillon", "VERSION: 2026-12-03", "CLIENT: martin-alex", "NOM_AFFICHE: Alex Martin", "TUTOIEMENT: oui"], "\n".join(lignes(t)[:6]))
eff = [l for l in lignes(t) if l.startswith("EFFORT_EPARGNE_MENSUEL_TOTAL:")]
verifie("effort", eff == [f"EFFORT_EPARGNE_MENSUEL_TOTAL: {norm(model.eur(mens))}/mois"], str(eff))
verifie("effort = financement compris", mens == 150 + 100 + 150 + d["fin"]["effort"] and d["fin"]["effort"] > 0, f"{mens}")
kp = bloc(t, "KPIS_CONSTAT")
verifie("kpis", kp == ["KPIS_CONSTAT:", "Épargne de précaution | 15 000 €", "Épargne disponible | 42 000 €", "Épargne à investir | 27 000 €", "Capacité d'épargne mensuelle | 700 €/mois",
                       "Impôt sur le revenu 2026 | 6 240 €", "Capacité de financement | 700 €/mois"], "\n".join(kp))
verifie("kpis : plafond déclaré, pas le montant retenu", mens != 700 and ini != 30000 and "Capacité d'épargne mensuelle | 700 €/mois" in kp, f"retenu {mens} / {ini}")
# lignes brutes optionnelles : impôt seulement avec un PER, capacité de financement seulement avec un financement retenu ; année de l'impôt = année des revenus (annee_impot - 1)
kps = bloc(fichier(spec("client_sans_per_exemple.json"))[0], "KPIS_CONSTAT")
verifie("kpis sans PER : pas de ligne impôt", not any(l.startswith("Impôt") for l in kps) and any(l.startswith("Capacité de financement") for l in kps), "\n".join(kps))
kpf = bloc(fichier(spec("client_sans_financement_exemple.json"))[0], "KPIS_CONSTAT")
verifie("kpis sans financement : pas de capacité de financement", not any(l.startswith("Capacité de financement") for l in kpf) and any(l.startswith("Impôt sur le revenu") for l in kpf), "\n".join(kpf))
kpn = bloc(fichier(spec("client_sans_financement_sans_per_exemple.json"))[0], "KPIS_CONSTAT")
verifie("kpis sans PER ni financement : 4 lignes", len(kpn) == 5, "\n".join(kpn))
verifie("supports (ordre du JSON)", bloc(t, "SUPPORTS_EXISTANTS") == ["SUPPORTS_EXISTANTS:", "- Livret A | 15 000 €", "- LDDS | 12 000 €", "- PEA | 15 000 €"])
verifie("objectifs mot pour mot", bloc(t, "OBJECTIFS") == ["OBJECTIFS:"] + [f"- {o}" for o in c["objectifs"]])
pr = bloc(t, "PRECONISATIONS")
verifie("préconisations", pr == ["PRECONISATIONS:", "- PER: oui", "  bullets: défaut", "  TMI: 30 %", "  annee_versements_complementaires: 2027", "- Assurance-vie: oui", "  bullets: défaut", "- SCPI en direct: oui", "  bullets: défaut",
                                  "  3e bullet (variante A)", "- SCPI en financement: oui", "  bullets: défaut", "- Déjà en place avant ce RDV: néant"], "\n".join(pr))
verifie("budget (plafonds déclarés à l'audit, décision du 20/12/2026)", bloc(t, "BUDGET_CLOTURE")[1] == "Capacité d'épargne mensuelle : 700 €/mois ; Capacité d'investissement initial : 30 000 €", "\n".join(bloc(t, "BUDGET_CLOTURE")))
cd = copy.deepcopy(c); cd["declare"].update(initial=33000, mensuel=900)
verifie("plafonds suivent declare", bloc(fichier(cd)[0], "BUDGET_CLOTURE")[1] == "Capacité d'épargne mensuelle : 900 €/mois ; Capacité d'investissement initial : 33 000 €")
verifie("effort retenu inchangé par declare", [l for l in lignes(fichier(cd)[0]) if l.startswith("EFFORT_EPARGNE_MENSUEL_TOTAL:")] == eff)
verifie("sans a_terme, pas de bloc", "A_TERME" not in t)
verifie("aucun insécable", not re.search(r"[\u202f\u00a0]", t))

# 1 bis. declare obligatoire : gen.valider refuse un dossier sans les deux plafonds
for nom, modif in (("absent", lambda x: x.pop("declare")), ("sans initial", lambda x: x["declare"].pop("initial")), ("sans mensuel", lambda x: x["declare"].pop("mensuel"))):
    cx = copy.deepcopy(c); modif(cx)
    verifie(f"declare refusé ({nom})", any(e.startswith("declare") for e in __import__("gen").valider(cx)[0]))

# 2. a_terme
c2 = copy.deepcopy(c); c2["a_terme"] = ["Optimiser ta fiscalité", "Préparer la transmission"]
verifie("a_terme bloc", bloc(fichier(c2)[0], "A_TERME") == ["A_TERME:", "- Optimiser ta fiscalité", "- Préparer la transmission"])
c2b = copy.deepcopy(c); c2b["a_terme"] = ["Optimiser ta fiscalité"]
verifie("a_terme : 1 item accepté", not any(e.startswith("a_terme") for e in compagnon.verifier(c2b)))
verifie("a_terme : bloc à 1 item", bloc(fichier(c2b)[0], "A_TERME") == ["A_TERME:", "- Optimiser ta fiscalité"])
for nom, val in (("liste vide", []), ("4 items", ["aaaa"] * 4), ("pas un texte", ["Optimiser ta fiscalité", 3]), ("trop long", ["Optimiser ta fiscalité", "x" * 81]), ("pas une liste", "Optimiser ta fiscalité")):
    c3 = copy.deepcopy(c); c3["a_terme"] = val
    verifie(f"a_terme refusé ({nom})", any(e.startswith("a_terme") for e in compagnon.verifier(c3)))
c3 = copy.deepcopy(c); c3["a_terme"] = ["Optimiser ta crédit", "Préparer la transmission"]
verifie("a_terme passe par les mots interdits", any("a_terme" in e and "crédit" in e for e in __import__("gen").valider(c3)[0]))

# 3. variante SCPI : B seulement si les loyers sont réinvestis (true) ; false et apres_autofinancement donnent A
for valeur, attendu in ((False, "A"), (True, "B"), ("apres_autofinancement", "A")):
    c4 = copy.deepcopy(c); c4["scpi"]["reinvestir_loyers"] = valeur
    verifie(f"variante {valeur}", f"  3e bullet (variante {attendu})" in fichier(c4)[0])

# 3 bis. PER : TMI du client et année des versements complémentaires (année du rendez-vous + 1)
c41 = copy.deepcopy(c); c41["leviers"]["tmi"] = 0.41; c41["rdv"]["date"] = "2027-01-05"
t41 = fichier(c41)[0]
verifie("PER TMI 41 %", "  TMI: 41 %" in t41 and "  annee_versements_complementaires: 2028" in t41, "\n".join(bloc(t41, "PRECONISATIONS")[:5]))

# 4. sans PER, sans financement : « non »
t5 = fichier(spec("client_sans_per_exemple.json"))[0]
verifie("sans PER", "- PER: non" in t5 and "  bullets: défaut" in t5 and "TMI:" not in t5 and "annee_versements" not in t5)
t6 = fichier(spec("client_sans_financement_exemple.json"))[0]
verifie("sans financement", "- SCPI en financement: non" in t6 and "- SCPI en financement: oui" not in t6)

# 5. assurance-vie à plusieurs contrats : un sous-bloc par contrat avec la phrase de rôle du README, pas de « bullets: défaut » sous l'AV
c7 = spec("client_av_contrats_exemple.json")
L7 = lignes(fichier(c7)[0])
i = L7.index("- Assurance-vie: oui")
verifie("contrats", L7[i + 1:i + 3] == ["  - moyen terme : " + model.ROLES_AV["rentabiliser"], "  - long terme : " + model.ROLES_AV["diversifier"]], "\n".join(L7[i:i + 4]))
verifie("contrats sans bullets défaut", "bullets" not in L7[i + 1] and "bullets" not in L7[i + 2])

# 6. déjà en place : enveloppes signées, avec leurs montants réels
t8 = fichier(spec("client_signature_enveloppe_exemple.json"))[0]
verifie("déjà en place (signe)", "- Déjà en place avant ce RDV:\n  - SCPI en direct : 12 000 € de versement initial ; 100 €/mois" in t8, t8[-300:])

# 7. slug
def slug_de(nom, prenoms, **plus):
    cc = {"client": {"nom": nom, "prenoms": prenoms, **plus}}
    try:
        return compagnon.slug(cc)
    except ValueError as e:
        return "ERREUR"

verifie("slug accents", slug_de("Éloïse Bérard", ["Éloïse"]) == "berard-eloise", slug_de("Éloïse Bérard", ["Éloïse"]))
verifie("slug nom composé", slug_de("Jean Le Gall", ["Jean"]) == "le-gall-jean")
verifie("slug prénom composé", slug_de("Jean-Pierre Dupont", ["Jean-Pierre"]) == "dupont-jean-pierre")
verifie("slug indéterminé", slug_de("Martin Alex", ["Alex"]) == "ERREUR")
verifie("slug forcé", slug_de("Martin Alex", ["Alex"], slug="martin-alex") == "martin-alex")
verifie("slug forcé invalide", slug_de("Alex Martin", ["Alex"], slug="Martin Alex") == "ERREUR")

# 8. génération complète : fichier à côté du PDF, montants cohérents avec le PDF
c9 = spec("client_exemple.json"); c9["a_terme"] = ["Optimiser ta fiscalité", "Préparer la transmission"]
with tempfile.TemporaryDirectory() as tmp:
    r, pdf = lancer_gen(c9, tmp)
    txt = os.path.join(tmp, "out", "strategie-martin-alex.txt")
    if r.returncode != 0 or not pdf or not os.path.exists(txt):
        ko["génération complète"] = (r.stdout + r.stderr)[-500:]
    else:
        contenu = open(txt, encoding="utf-8").read()
        pdf_txt = norm(" ".join(pages(pdf)))
        manquants = [m for m in sorted(set(re.findall(r"\d[\d ]* €(?:/mois)?", contenu))) if m.replace("/mois", "") not in pdf_txt]
        if manquants:
            ko["montants du fichier absents du PDF"] = ", ".join(manquants)
        if contenu != compagnon.texte(c9, model.prepare(c9, version="03/12/2026"), "2026-12-03"):
            ko["fichier écrit = texte()"] = "contenu différent"
        if "VERSION: 2026-12-03" not in contenu:
            ko["version = date du PDF"] = "VERSION absent ou différent de --version"

conclure(ko, "fichier compagnon : en-tête, slug, blocs, variantes A/B, contrats AV, déjà en place, a_terme, génération complète")
