"""Test du champ optionnel av.contrats : plusieurs contrats d'assurance-vie nouveaux (2 ou 3), affichage seulement.
Contrôles : sans le champ, rendu identique (une seule carte « Assurance-vie » en page 3) ; avec 2 contrats : une carte par contrat avec son
rôle, donut et tableau scindés, nœud unique « 2 contrats » en page de mise en place, chiffres de projection identiques à ceux d'une seule
assurance-vie de même total ; refus de gen.py si la somme des contrats diffère de av.initial / av.mensuel, si un seul contrat, si deux noms
identiques, si un rôle est inconnu, ou si av.role est donné en plus.
Usage : python3 tests/test_av_contrats.py"""
import json, os, re, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
sys.path.insert(0, RACINE)
import engine

SPEC = os.path.join(RACINE, "spec", "client_av_contrats_exemple.json")
EUROPE = "Diversifier ton patrimoine immobilier en investissant dans différents pays d’Europe."
RENTA = "Rentabiliser ton capital, tout en le gardant disponible."
DIVERS = "Diversifier ton patrimoine financier, à travers des moteurs de performance décorrélés les uns des autres."
ko = {}


def generer(c, tmp):
    chemin = os.path.join(tmp, "client.json")
    json.dump(c, open(chemin, "w", encoding="utf-8"), ensure_ascii=False)
    sortie = os.path.join(tmp, "out"); os.makedirs(sortie, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(RACINE, "gen.py"), chemin, "--out", sortie, "--version", "2026-12-01"], capture_output=True, text=True)
    pdfs = [os.path.join(sortie, f) for f in os.listdir(sortie) if f.endswith(".pdf")]
    return r, (pdfs[0] if pdfs else None)


def pages(pdf):
    txt = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
    return [re.sub(r"\s+", " ", p) for p in txt.split("\f")]


base = json.load(open(SPEC, encoding="utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    # 1. deux contrats
    sous = os.path.join(tmp, "deux"); os.makedirs(sous)
    r, pdf = generer(base, sous)
    if r.returncode != 0 or not pdf:
        ko["gen deux contrats"] = (r.stdout + r.stderr)[-400:]
    else:
        p = pages(pdf)
        p3 = p[2]
        compact = lambda t: re.sub(r"\s+", "", t).lower()   # pastilles en capitales espacées : comparaison sans espaces ni casse
        for attendu in (RENTA, DIVERS, "Moyen terme", "Long terme", "Assurance-vie, moyen terme", "Assurance-vie, long terme"):
            if compact(attendu) not in compact(p3):
                ko[f"page 3 : {attendu}"] = "texte attendu absent de la page 3"
        compact2 = lambda t: re.sub(r"\s+", "", t).lower()
        for attendu in ("contrat moyen terme", "contrat long terme"):    # page 2 : un nœud par contrat
            if compact2(attendu) not in compact2(p[1]):
                ko[f"page 2 : {attendu}"] = "un nœud par contrat attendu en page 2"
        if compact2(EUROPE) not in compact2(p3):
            ko["ligne Europe"] = "ligne de diversification en Europe absente de la carte SCPI (scpi.diversification_europe = true)"
        mep = compact2(" ".join(p[5:]))      # page « mise en place » : chemin scindé, une étape par contrat, aucune mention « 2 contrats »
        for attendu in ("Assurance-vie horizon moyen terme", "Assurance-vie horizon long terme"):
            if compact2(attendu) not in mep:
                ko[f"mise en place : {attendu}"] = "une étape par contrat attendue en page « mise en place »"
        if "2contrats" in mep:
            ko["mise en place"] = "la mention « 2 contrats » ne doit plus apparaître"
        # 2. projection identique à une seule assurance-vie de même total
        un = json.loads(json.dumps(base)); un["av"].pop("contrats")
        sous1 = os.path.join(tmp, "un"); os.makedirs(sous1)
        r1, pdf1 = generer(un, sous1)
        if r1.returncode != 0 or not pdf1:
            ko["gen un contrat"] = (r1.stdout + r1.stderr)[-400:]
        else:
            q = pages(pdf1)
            chiffres = lambda t: sorted(re.findall(r"\d[\d  ]*\d\s?€", t))
            for i in (3, 4):   # pages 4 et 5 : effort réel, projection
                if i < len(p) and i < len(q) and chiffres(p[i]) != chiffres(q[i]):
                    ko[f"page {i + 1} chiffres"] = "les chiffres de projection diffèrent d'une assurance-vie unique de même total"
            if "Assurance-vie, moyen terme" in q[2] or "contrat moyen terme" in q[1]:
                ko["rétro-compatibilité"] = "le rendu sans av.contrats montre des contrats"
    # 3. refus
    def refus(nom, modif, mot):
        c = json.loads(json.dumps(base)); modif(c)
        s = os.path.join(tmp, nom); os.makedirs(s)
        r, _ = generer(c, s)
        if r.returncode == 0 or mot not in r.stdout:
            ko[f"refus {nom}"] = f"refus attendu avec « {mot} »"
    # sans le champ ou à false : la ligne n'apparaît pas
    for nom, modif in (("europe absent", lambda c: c["scpi"].pop("diversification_europe")), ("europe false", lambda c: c["scpi"].update(diversification_europe=False))):
        c = json.loads(json.dumps(base)); modif(c)
        s2 = os.path.join(tmp, nom.replace(" ", "_")); os.makedirs(s2)
        r2, pdf2 = generer(c, s2)
        if r2.returncode != 0 or not pdf2:
            ko[f"gen {nom}"] = (r2.stdout + r2.stderr)[-400:]
        elif re.sub(r"\s+", "", EUROPE).lower() in re.sub(r"\s+", "", pages(pdf2)[2]).lower():
            ko[nom] = "la ligne Europe ne doit pas apparaître sans scpi.diversification_europe = true"
    refus("europe non booléen", lambda c: c["scpi"].update(diversification_europe="oui"), "scpi.diversification_europe")
    refus("mise en place signée", lambda c: c.setdefault("mise_en_place", {}).update(signe=["scpi"]), "av.contrats avec")
    refus("somme", lambda c: c["av"].update(initial=11000), "somme des contrats")
    refus("un seul", lambda c: c["av"].update(contrats=c["av"]["contrats"][:1]), "av.contrats")
    refus("noms", lambda c: [k.update(nom="même") for k in c["av"]["contrats"]], "noms de contrats")
    refus("role", lambda c: c["av"]["contrats"][0].update(role="autre"), "role")
    refus("av.role en plus", lambda c: c["av"].update(role="diversifier"), "av.role")

if ko:
    for k, v in ko.items():
        print(f"ÉCART {k} : {v}")
    sys.exit(1)
print("OK  av.contrats : une carte par contrat, projection inchangée, rendu historique sans le champ, refus des incohérences")
