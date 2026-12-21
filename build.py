"""Maquette — document « Stratégie patrimoniale » (HTML -> PDF). Données fictives, charte des slides de Victor."""
import sys
from model import DATA, montants_leviers, eur, num, simulate, vases, evolution, evolution_reinv, revenu_passif_horizon, relais, est_livret, LIVRETS_AGREGE, ROLES_AV

C = dict(bg="#2a251f", card="#332d26", card2="#3b352d", line="#4a4339", text="#f1eee7", muted="#8e8a83",
         gold="#b49868", tan="#c3af8d", blue="#758aa4", prec="#9aa3ad", sage="#86a08a", lev="#5b9a6b")

CSS = """
@font-face{font-family:'Bodoni Moda';font-weight:400;src:url('fonts/bodoni-moda-latin-400-normal.woff2') format('woff2');}
@font-face{font-family:'Bodoni Moda';font-weight:500;src:url('fonts/bodoni-moda-latin-500-normal.woff2') format('woff2');}
@font-face{font-family:'Bodoni Moda';font-weight:600;src:url('fonts/bodoni-moda-latin-600-normal.woff2') format('woff2');}
@font-face{font-family:'Inter';font-weight:400;src:url('fonts/Inter-Regular.otf') format('opentype');}
@font-face{font-family:'Inter';font-weight:500;src:url('fonts/Inter-Medium.otf') format('opentype');}
@font-face{font-family:'Inter';font-weight:600;src:url('fonts/Inter-SemiBold.otf') format('opentype');}
@font-face{font-family:'Inter';font-weight:700;src:url('fonts/Inter-Bold.otf') format('opentype');}
@page{size:794px 1123px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#2a251f;--card:#332d26;--card2:#3b352d;--line:#4a4339;--text:#f1eee7;--muted:#8e8a83;--gold:#b49868;--tan:#c3af8d;--blue:#758aa4;--prec:#9aa3ad;--sage:#86a08a;--lev:#5b9a6b}
html,body{background:var(--bg)}
body{font-family:'Inter',sans-serif;color:var(--text);-webkit-font-smoothing:antialiased}
.page{width:794px;height:1123px;position:relative;background:var(--bg);overflow:hidden;page-break-after:always;break-after:page}
.hdr{position:absolute;top:30px;left:48px;right:48px;height:52px;display:flex;align-items:center;border-bottom:1px solid var(--line)}
.hdr img{height:40px;margin-right:18px}
.hdr .sep{width:1px;height:26px;background:var(--line);margin-right:20px}
.nav{display:flex;gap:22px;flex:1}
.nav span{font-size:8.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);font-weight:600}
.nav span b{font-family:'Bodoni Moda',serif;font-weight:400;font-size:13px;letter-spacing:0;color:var(--muted);margin-right:6px}
.nav span.on{color:var(--text)}
.nav span.on b{color:var(--gold)}
.who{font-size:11px;color:var(--gold)}
.main{position:absolute;top:104px;left:48px;right:48px;bottom:64px}
.ftr{position:absolute;bottom:26px;left:48px;right:48px;display:flex;justify-content:space-between;align-items:center;font-size:8px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.ftr .mq{border:1px solid var(--gold);color:var(--gold);padding:2px 8px;border-radius:10px}
.eyebrow{font-size:9.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--gold);font-weight:600}
h1{font-family:'Bodoni Moda',serif;font-weight:400;font-size:54px;line-height:1.04;margin:14px 0 16px}
h2{font-family:'Bodoni Moda',serif;font-weight:400;font-size:29px;line-height:1.12;margin:8px 0 8px}
.lead{font-size:13.5px;line-height:1.5;color:rgba(241,238,231,.74)}
.rule{width:56px;height:2px;background:var(--gold);margin:12px 0 0}
p,li{font-size:11px;line-height:1.52;color:rgba(241,238,231,.8)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:15px 17px}
.card.top{border-top:3px solid var(--c,var(--gold))}
.pill{display:inline-block;font-size:8px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;padding:3px 9px;border-radius:10px;color:#2a251f;background:var(--c,var(--gold))}
.big{font-family:'Bodoni Moda',serif;font-size:31px;line-height:1;color:var(--text)}
.big small{font-family:'Inter',sans-serif;font-size:11px;color:var(--muted);margin-left:3px}
.lbl{font-size:8.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--muted);font-weight:600}
.sec{display:flex;align-items:baseline;gap:10px;margin:0 0 9px}
.sec .n{font-family:'Bodoni Moda',serif;font-size:17px;color:var(--gold)}
.sec .t{font-size:9.5px;letter-spacing:.2em;text-transform:uppercase;font-weight:600;color:var(--text)}
.sbar{display:flex;gap:3px;height:15px;margin:2px 0 11px}
.sbar div{border-radius:8px}
.cols3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px}
.cols4{display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:11px}
.darrow{display:flex;align-items:center;justify-content:center;gap:14px;height:62px}
.darrow .dpill{display:flex;align-items:center;gap:10px}
.darrow .dpill span{font-size:9px;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);font-weight:600}
.darrow .hl{flex:1;height:1px}
.darrow .hl.l{background:linear-gradient(90deg,rgba(180,152,104,0),rgba(180,152,104,.55))}
.darrow .hl.r{background:linear-gradient(90deg,rgba(180,152,104,.55),rgba(180,152,104,0))}
.obj{display:grid;grid-template-columns:1fr 1fr;gap:12px 30px}
.obj li{list-style:none;padding:13px 16px 13px 28px;position:relative;font-size:13px;color:var(--text);background:var(--card);border:1px solid var(--line);border-radius:12px}
.obj li:before{content:'';position:absolute;left:13px;top:19px;width:5px;height:5px;border-radius:50%;background:var(--gold)}
.obj li:last-child:nth-child(odd):not(:first-child){grid-column:1/-1}
.nb{position:absolute;border-radius:13px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:6px 8px}
.nb .a{font-family:'Bodoni Moda',serif;font-size:22px;line-height:1.05}
.nb .b{font-size:9px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;margin-top:4px}
.nb .c{font-size:9.5px;margin-top:3px;opacity:.9}
table{border-collapse:collapse;width:100%}
th{font-size:8px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);font-weight:600;text-align:right;padding:6px 8px;border-bottom:1px solid var(--line)}
th:first-child,td:first-child{text-align:left}
td{font-size:11px;padding:7px 8px;border-bottom:1px solid rgba(74,67,57,.6);text-align:right;color:rgba(241,238,231,.88)}
tr.tot td{font-weight:700;color:var(--text);background:rgba(180,152,104,.12);border-bottom:none}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin:0 2px;background:var(--c)}
.dot.o{background:transparent;border:1.4px solid var(--line)}
.dc{width:9px;height:9px;border-radius:50%;display:inline-block;margin-right:7px;vertical-align:middle}
.lim{font-size:9.5px;line-height:1.4;color:var(--muted);border-top:1px solid var(--line);padding-top:7px;margin-top:9px}
.lim b{color:var(--tan);font-weight:600}
.banner{background:#1f1b16;border:1px solid var(--line);border-radius:14px;padding:16px 22px;display:flex;justify-content:space-between;align-items:center}
.banner .k{font-size:10.5px;color:var(--muted)}
.banner .v{font-family:'Bodoni Moda',serif;font-size:30px}
.note{font-size:9px;line-height:1.45;color:var(--muted)}
.todo{color:var(--gold);font-style:italic}
"""

LOGO = "assets/logo_vk_placeholder.png"
NAV = ["Constat", "Stratégie", "Projection", "Mise en place"]



def titre_html(lignes):
    """Titre de la page 1 (1 ou 2 lignes fournies dans le JSON) : échappé, espace insécable avant : ; ? !"""
    import html, re
    return "<br>".join(re.sub(r" ([:;?!])", "&nbsp;\\1", html.escape(l.strip(), quote=False)) for l in lignes)

def shell(idx, nav_on, inner, d, total=None):
    # numérotation « x/N » posée à l'assemblage (pages facultatives : financement, effort réel)
    navs = NAV[:-1] if d.get("sans_mise_en_place") else NAV      # page « mise en place » retirée : pas d'onglet qui n'y mène pas
    nav = "".join(f'<span class="{"on" if i == nav_on else ""}"><b>0{i+1}</b>{n}</span>' for i, n in enumerate(navs))
    # pastille centrale du pied de page : données fictives (exemples) > « Brouillon » > rien (version finale)
    mq = "Maquette · données fictives" if d.get("fictif") else ("Brouillon" if d.get("passe") == "brouillon" else "")
    mq_html = f'<span class="mq">{mq}</span>' if mq else "<span></span>"
    return f"""
<section class="page">
  <div class="hdr"><img src="{LOGO}"><div class="sep"></div><div class="nav">{nav}</div><div class="who">{d['client']['nom']}</div></div>
  <div class="main">{inner}</div>
  <div class="ftr"><span>Victor Kieny</span>{mq_html}<span>Version du {d['version']} · @@IDX@@/@@TOTAL@@</span></div>
</section>"""


def arrow_down(label=""):
    """Séparateur de la page 1 : filets dorés dégradés de part et d'autre d'une pastille (chevron dans un cercle + libellé)."""
    g = C['gold']
    chev = (f'<svg width="20" height="20" viewBox="0 0 20 20"><circle cx="10" cy="10" r="9" fill="none" stroke="{g}" stroke-width="1"/>'
            f'<path d="M6.2 8.4 L10 12.4 L13.8 8.4" stroke="{g}" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    return f'<div class="darrow"><i class="hl l"></i><span class="dpill">{chev}<span>{label}</span></span><i class="hl r"></i></div>'


# ------------------------------------------------------------------ page 1
def page1(d):
    s = d["situation"]
    prec = s["precaution"]["montant"]
    inv = s["investir"]["montant"]
    tot = prec + inv
    # composition actuelle du patrimoine, telle que relevée (un poste = un libellé et un montant), dans l'ordre fourni
    comp = s["composition"]
    pal = ["#b49868", "#c3af8d", "#758aa4", "#9eb2c8", "#86a08a", "#9aa3ad", "#a98f8a", "#7e8f7f"]
    tot_c = sum(p["montant"] for p in comp)
    bar = "".join(f'<div style="flex:{p["montant"]};background:{pal[i]}"></div>' for i, p in enumerate(comp))
    def poste(i, p):
        return (f'<div><div style="height:2px;background:{pal[i]};margin-bottom:10px"></div>'
                f'<div style="font-size:12.5px">{p["libelle"]}</div>'
                f'<div class="big" style="font-size:22px;margin:5px 0 0">{eur(p["montant"])}</div></div>')
    corps = f'<div style="display:grid;grid-template-columns:repeat({min(len(comp), 4)},1fr);gap:18px 18px">{"".join(poste(i, p) for i, p in enumerate(comp))}</div>'
    prog = d["av"]["mensuel"] + d["scpi"]["mensuel"] + d["per"]["mensuel"]
    def col(c, t, m, sub):
        return f'<div><div style="height:2px;background:{c};margin-bottom:10px"></div><div class="lbl" style="color:{c}">{t}</div><div class="big" style="font-size:30px;margin:8px 0 6px">{eur(m)}</div><p style="font-size:10.5px;color:var(--muted)">{sub}</p></div>'
    def lev(c, t, big, sub, decl=""):
        # decl : montant communiqué par le client à l'audit, en gris comme le titre du levier et collé à ce titre (et non au montant) : c'est une donnée du client, pas un levier proposé par Victor
        decl_html = (f'<span style="position:absolute;left:0;top:100%;margin-top:1px;line-height:1.1;white-space:nowrap;text-transform:none">{decl}</span>') if decl else ""     # hérite du style du titre du levier (classe lbl : Inter, même graisse, même taille, même gris), mais sans les majuscules : seule la première lettre est en capitale
        return f'<div class="card top" style="--c:{c};padding:20px 14px 18px"><div class="lbl" style="{"position:relative;" if decl else ""}white-space:nowrap;letter-spacing:.1em">{t}{decl_html}</div><div class="big" style="margin:22px 0 10px;font-size:29px">{big}</div><p style="font-size:9.5px;color:var(--muted)">{sub}</p></div>'
    L = d["leviers"]
    hp = d.get("has_per", True)
    hf = bool(d.get("financement"))
    imp_lev = lev(C['blue'], 'Impôt sur le revenu', eur(L['impot_annee']), f"L’impôt que tu devrais payer en {L['annee_impot']} sur tes revenus {int(L['annee_impot']) - 1}. L’objectif : en rediriger une partie dans ta poche, au service de tes propres intérêts.") if hp else ""
    n_lev = 2 + (1 if hp else 0) + (1 if hf else 0)       # versement initial, versement mensuel, + impôt (PER), + capacité de financement
    ini, mens = montants_leviers(d)
    # montants communiqués par le client à l'audit : « jusqu'à X € » sous les deux leviers de versement (décision du 03/12/2026, tous les supports)
    dc = d.get("declare", {})
    decl_ini = ("Jusqu’à&nbsp;" + eur(dc["initial"])) if dc.get("initial") else ""
    decl_mens = ("Jusqu’à&nbsp;" + eur(dc["mensuel"]) + "/mois") if dc.get("mensuel") else ""
    if all(est_livret(p["libelle"]) for p in s["origine"]):
        # provenance = livrets seulement : jamais de montant par livret (le client choisit d'où il prélève, règle du 30/11/2026)
        noms = [p["libelle"] for p in s["origine"] if p["libelle"].strip().lower() != LIVRETS_AGREGE.lower()]
        agrege = len(noms) < len(s["origine"])
        ori_txt = "tes livrets bancaires" + (f" ({noms[0] if len(noms) == 1 else ', '.join(noms[:-1]) + ' et ' + noms[-1]})" if noms and not agrege else "")
    else:
        # provenance mixte (livret + PEA, compte courant...) : noms seuls, jamais de montants (décision du 03/12/2026, tous les supports)
        ori = [p["libelle"] for p in s["origine"]]
        ori_txt = ori[0] if len(ori) == 1 else ", ".join(ori[:-1]) + " et " + ori[-1]
    ini_sub = f"Ce que tu peux investir dès le départ, prélevé sur {ori_txt}."
    mens_sub = f"Investi chaque mois de façon automatique, dont {num(d['fin']['effort'])}&nbsp;€ pour le financement." if hf else "Investi chaque mois de façon automatique."
    if d.get("mensuel_texte"):
        mens_sub = d["mensuel_texte"]
    cap_lev = (lev(C['lev'], 'Capacité de financement', '<span style="position:relative;display:inline-block"><span style="position:absolute;top:-11px;left:1px;font-size:10px;letter-spacing:.04em;font-family:Inter,sans-serif;color:var(--text)">jusqu’à</span>' + eur(L['capacite_mensualite']) + '<span style="font-size:14px;letter-spacing:.02em">/mois</span></span>', 'Jusqu’où tu peux aller chaque mois. À toi de choisir, dans la limite de cette mensualité, ce que tu consacres au levier du financement.')) if hf else ""
    inner = f"""
<div class="eyebrow">Stratégie patrimoniale</div>
<h1 data-fit style="font-size:41px;white-space:nowrap">{titre_html(d['titre']) if d['titre'] else d['client']['prenom'] + '&nbsp;: ce que tu as, ce que tu veux,<br>et comment y arriver.'}</h1>
<p class="lead">{(d.get('sous_titre') or '').strip().replace('&', '&amp;').replace('<', '&lt;') or ('Ce qui a été défini lors de notre rendez-vous du ' + d['date_rdv'] + ', et ce que cela donne dans le temps.')}</p>
<div class="rule"></div>

<div style="margin-top:34px">
  <div class="sec"><span class="n">01</span><span class="t">Situation initiale</span></div>
  <div class="card" style="padding:24px 22px 22px">
    <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:12px"><span class="lbl">Composition actuelle de ton patrimoine</span><span class="big" style="font-size:24px">{eur(tot_c)}</span></div>
    <div class="sbar" style="height:20px;margin-bottom:16px">{bar}</div>
    {corps}
  </div>
</div>

{arrow_down('ce que tu veux atteindre')}

<div>
  <div class="sec"><span class="n">02</span><span class="t">Objectifs</span></div>
  <ul class="obj">{''.join(f'<li>{o}</li>' for o in d['objectifs'])}</ul>
</div>

{arrow_down('les leviers pour y arriver')}

<div>
  <div class="sec"><span class="n">03</span><span class="t">Les {n_lev} leviers</span></div>
  <div class="cols4" style="{'' if n_lev == 4 else 'grid-template-columns:' + ' '.join(['1fr'] * n_lev)}">
    {lev(C['gold'], 'Versement initial', eur(ini), ini_sub, decl_ini)}
    {lev(C['sage'], 'Versement mensuel', eur(mens) + '<span style="font-size:14px;letter-spacing:.02em">/mois</span>', mens_sub, decl_mens)}
    {imp_lev}
    {cap_lev}
  </div>
</div>
"""
    return shell(1, 0, inner, d)


# ------------------------------------------------------------------ page 2
def page2(d):
    s = d["situation"]
    prec, inv = s["precaution"]["montant"], s["investir"]["montant"]
    hp = d.get("has_per", True)
    hf = bool(d.get("financement"))
    n_env0 = 1 + int(d["has_sd"]) + (1 if hp else 0) + (1 if hf else 0)
    env_txt = {1: "Une enveloppe, un rôle", 2: "Deux enveloppes, deux rôles", 3: "Trois enveloppes, trois rôles", 4: "Quatre enveloppes, quatre rôles"}[n_env0]
    ae = d.get("av_exist")           # assurance-vie déjà constituée : comptée dans l'épargne disponible et l'épargne à investir
    tot = prec + inv + (ae["total"] if ae else 0)
    inv_aff = inv + (ae["total"] if ae else 0)
    W = 698
    cl, cr = 175, 523          # centres des deux blocs (épargne de précaution / épargne à investir)
    boxes = f"""
<div class="nb" style="left:249px;top:0;width:200px;height:68px;background:var(--text);color:#2a251f"><div class="a" style="font-size:23px">{eur(tot)}</div><div class="c" style="font-size:9px;letter-spacing:.14em;text-transform:uppercase;font-weight:600">{"ton épargne disponible" if ae else "ton épargne"}</div></div>
<div class="nb" style="left:{cl-135}px;top:150px;width:270px;height:96px;background:var(--card);border:1.5px solid {C['prec']}"><div class="a" style="color:{C['prec']}">{eur(prec)}</div><div class="b" style="color:{C['prec']}">Épargne de précaution</div><div class="c">{s["precaution"].get("texte") or "Pour les imprévus, vacances et envies à court terme"}</div></div>
<div class="nb" style="left:{cr-135}px;top:150px;width:270px;height:96px;background:rgba(180,152,104,.16);border:1.5px solid {C['gold']}"><div class="a" style="color:{C['gold']}">{eur(inv_aff)}</div><div class="b" style="color:{C['gold']}">Épargne à investir</div><div class="c">{env_txt}</div></div>
"""
    hsd = d["has_sd"]
    if ae:
        av_sub = "reste disponible<br>" + " · ".join(f"{p['libelle']}&nbsp;{eur(p['montant'])}" for p in ae["detail"])
        items = [(C["gold"], "Capitalisante", "Assurance-vie", eur(d["av"]["initial"] + ae["total"]), av_sub)]
    else:
        if d.get("av_contrats"):      # plusieurs contrats : un nœud et une flèche par contrat
            items = [(C["gold"], "Capitalisante", "Assurance-vie", eur(k["initial"]), f"reste disponible<br>contrat {k['nom']}") for k in d["av_contrats"]]
        else:
            items = [(C["gold"], "Capitalisante", "Assurance-vie", eur(d["av"]["initial"]), "reste disponible")]
    if hsd:
        items.append((C["sage"], "Distribuante", "SCPI en direct", eur(d["scpi"]["initial"]), "verse des loyers"))
    if hp:
        items.append((C["blue"], "Économie d’impôt", "PER", eur(d["per"]["initial"]), "réduit ton impôt"))
    if hf:
        items.append((C["lev"], "Démultiplicatrice", "SCPI en financement", f"{eur(d['fin']['apport'])} d’apport", f"{eur(d['fin']['emprunte'])} financés"))
    n_env = len(items)
    bw = 160 if n_env == 4 else (190 if n_env == 3 else 220)
    gap = (W - n_env * bw) / (n_env - 1) if n_env > 1 else 0
    xs = [i * (bw + gap) for i in range(n_env)] if n_env > 1 else [(W - bw) / 2]
    # titre : accord selon le nombre de fondations (2 premières enveloppes) et de leviers (les suivantes) actifs
    n_av = len(d["av_contrats"]) if (d.get("av_contrats") and not ae) else 1      # nœuds d'assurance-vie : plusieurs contrats = plusieurs fondations
    nf, nl = n_av + int(hsd), n_env - n_av - int(hsd)
    parts_t = ["une épargne de précaution"]
    if nf: parts_t.append("des fondations" if nf > 1 else "une fondation")
    if nl: parts_t.append("des leviers" if nl > 1 else "un levier")
    titre = (", ".join(parts_t[:-1]) + " et " + parts_t[-1] if len(parts_t) > 1 else parts_t[0])
    titre = titre[0].upper() + titre[1:] + "."
    row3 = ""
    for x, (col, tag, name, amt, sub) in zip(xs, items):
        row3 += f"""<div class="nb" style="left:{x:.1f}px;top:360px;width:{bw}px;height:140px;background:rgba({int(col[1:3],16)},{int(col[3:5],16)},{int(col[5:7],16)},.16);border:1.5px solid {col};justify-content:flex-start;padding-top:34px">
<div class="b" style="color:{col};margin:0 0 8px;line-height:1.3;height:12px">{tag}</div><div style="font-size:12.5px;font-weight:600;height:16px">{name}</div><div class="a" style="color:{col};margin-top:7px;font-size:19px;height:24px;line-height:24px;white-space:nowrap">{amt}</div><div class="c" style="color:var(--muted);margin-top:4px">{sub}</div></div>"""
    ar = f'<svg style="position:absolute;left:0;top:0" width="{W}" height="560" viewBox="0 0 {W} 560"><defs><marker id="ah2" markerWidth="9" markerHeight="9" refX="6" refY="4.5" orient="auto"><path d="M1 1 L7 4.5 L1 8" fill="none" stroke="{C["gold"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>'
    for tx in (cl, cr):
        ar += f'<path d="M349 68 C349 108 {tx} 104 {tx} 148" fill="none" stroke="{C["gold"]}" stroke-width="1.6" marker-end="url(#ah2)" opacity=".9"/>'
    for x in xs:
        cx = x + bw / 2
        ar += f'<path d="M{cr} 246 C{cr} 310 {cx:.1f} 306 {cx:.1f} 358" fill="none" stroke="{C["gold"]}" stroke-width="1.6" marker-end="url(#ah2)" opacity=".9"/>'
    def brace(x1, x2, label, col):
        y = 520
        return f'<path d="M{x1} {y-8} V{y} H{x2} V{y-8}" fill="none" stroke="{col}" stroke-width="1.3"/><text x="{(x1+x2)/2}" y="{y+17}" text-anchor="middle" fill="{col}" font-size="9.5" letter-spacing="2.2" font-weight="600" font-family="Inter">{label}</text>'
    poss, poss1 = ("VOS", "VOTRE") if d["client"].get("registre") in ("vous", "couple") else ("TES", "TON")
    ar += brace(xs[0], xs[nf - 1] + bw, f"{poss} FONDATIONS PATRIMONIALES" if nf > 1 else f"{'VOTRE' if poss == 'VOS' else 'TA'} FONDATION PATRIMONIALE", C["tan"])
    if nl > 0:
        ar += brace(xs[nf], xs[-1] + bw, f"{poss} LEVIERS" if nl > 1 else f"{poss1} LEVIER", C["tan"])
    ar += "</svg>"
    if nl > 0:
        lead2 = "Ton épargne de précaution couvre le court terme, " + ("tes fondations construisent" if nf > 1 else "ta fondation construit") + " un patrimoine qui rayonne sur le long terme, " + ("et les leviers l’amplifient." if nl > 1 else "et le levier l’amplifie.")
    else:
        lead2 = "Ton épargne de précaution couvre le court terme, et " + ("tes fondations construisent" if nf > 1 else "ta fondation construit") + " un patrimoine qui rayonne sur le long terme."
    if ae:
        ailleurs = " ailleurs" + (" en SCPI" if (hsd and d["av"]["initial"] == 0 and not hp and not hf) else "")
        ici_txt = f"Ici, {eur(prec)} sont épargnés, {eur(ae['total'])} restent investis en assurance-vie et {eur(inv)} sont investis{ailleurs}."
    else:
        ici_txt = f"Ici, {eur(prec)} sont épargnés et {eur(inv)} sont investis."
    inner = f"""
<h2 style="font-size:41px;line-height:1.04;text-wrap:balance">{titre}</h2>
<p class="lead">{lead2}</p>
<div class="rule"></div>
<div style="position:relative;width:{W}px;height:565px;margin-top:22px">{ar}{boxes}{row3}</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:18px">
  <div class="card" style="--c:{C['prec']}"><div class="lbl" style="color:{C['prec']}">Épargne de précaution</div><p style="margin-top:6px">{eur(prec)} restent disponibles. C’est un matelas de sécurité, disponible tout de suite mais peu rémunéré.<br>C’est de l’épargne, pas un investissement.</p></div>
  <div class="card" style="--c:{C['gold']}"><div class="lbl" style="color:{C['gold']}">Épargner, puis investir</div><p style="margin-top:6px">Épargner, c’est mettre de côté. Investir, c’est donner un rôle précis à chaque euro, pour que ça rayonne sur ton quotidien, pour toi et tes proches.<br>{ici_txt}</p></div>
</div>
"""
    return shell(2, 1, inner, d)


# ------------------------------------------------------------------ page 3
def donut(parts, cx, cy, R, r, total):
    import math
    if len(parts) == 1:        # un seul poste : l'arc d'un tour complet n'existe pas, on trace l'anneau
        return f'<circle cx="{cx}" cy="{cy}" r="{(R + r) / 2}" fill="none" stroke="{parts[0][1]}" stroke-width="{R - r}"/>'
    out, ang = "", -math.pi / 2
    for val, col in parts:
        da = 2 * math.pi * val / total
        a2 = ang + da - (0.018 if len(parts) > 1 else 0)
        x1, y1, x2, y2 = cx + R * math.cos(ang), cy + R * math.sin(ang), cx + R * math.cos(a2), cy + R * math.sin(a2)
        x3, y3, x4, y4 = cx + r * math.cos(a2), cy + r * math.sin(a2), cx + r * math.cos(ang), cy + r * math.sin(ang)
        lg = 1 if da > math.pi else 0
        out += f'<path d="M{x1:.1f} {y1:.1f} A{R} {R} 0 {lg} 1 {x2:.1f} {y2:.1f} L{x3:.1f} {y3:.1f} A{r} {r} 0 {lg} 0 {x4:.1f} {y4:.1f} Z" fill="{col}"/>'
        ang += da
    return out


def page3(d):
    tmi = int(d["leviers"].get("tmi", 0) * 100)
    f = d["fin"]
    hf = bool(f)
    md = bool(d.get("mensuel_texte"))        # versements mensuels encore à définir (champ client) : pas de « + 0 €/mois », « à définir » dans le tableau
    _mois = lambda m: "" if (md and not m) else f" + {num(m)}\u00a0€/mois"
    av_cards = [(C["gold"], "Capitalisante", "Assurance-vie",
                 (f"{eur(d['av_exist']['total'])} déjà constitués" if d.get("av_cache") else f"{eur(d['av_exist']['total'] + d['av']['initial'])}{_mois(d['av']['mensuel'])}") if d.get("av_exist") else f"{eur(d['av']['initial'])}{_mois(d['av']['mensuel'])}",
                 ROLES_AV[d["av"].get("role", "rentabiliser")],
                 "Unités de compte : le capital n’est pas garanti.")]
    if d.get("av_contrats"):      # une carte par contrat : son nom dans la pastille, son montant, son rôle
        av_cards = [(C["gold"], "Capitalisante", f"Assurance-vie {k['nom']}", f"{eur(k['initial'])}{_mois(k['mensuel'])}", ROLES_AV[k["role"]],
                     "Unités de compte : le capital n’est pas garanti.") for k in d["av_contrats"]]
    cards = av_cards + [
        (C["sage"], "Distribuante", "SCPI en direct", f"{eur(d['scpi']['initial'])}{_mois(d['scpi']['mensuel'])}",
         ("Maximiser ton futur complément de revenus passifs en réinvestissant les loyers perçus chaque mois." if d["reinv"] else "Créer un complément de revenus passifs, grâce aux loyers perçus chaque mois.")
         + ("<br>Diversifier ton patrimoine immobilier en investissant dans différents pays d’Europe." if d["scpi"].get("diversification_europe") else ""),
         "Loyers non garantis ; placement long terme, peu liquide."),
        (C["blue"], "Économie d’impôt", "PER", f"{eur(d['per']['initial'])}{_mois(d['per']['mensuel'])}",
         f"Transformer ton impôt sur le revenu en un avantage&nbsp;: profiter d’une rentabilité instantanée de {tmi} %.",
         "Bloqué jusqu’à la retraite (cas de déblocage prévus) ; imposé à la sortie."),
    ]
    if hf:
        cards.append((C["lev"], "Démultiplicatrice", "SCPI en financement", f"{eur(f['apport'])} + {num(f['effort'])}\u00a0€/mois",
                      "Une partie de ton effort d’épargne mensuel dope ton patrimoine grâce au levier du financement.",
                      f"Financement sur {f['duree']} ans."))
    if not d.get("has_per", True):
        cards = [x for x in cards if x[2] != "PER"]
    if not d["has_sd"]:
        cards = [x for x in cards if x[2] != "SCPI en direct"]
    html = ""
    for i_c, (col, tag, name, key, role, lim) in enumerate(cards):
        span = ";grid-column:1/-1" if (len(cards) % 2 == 1 and i_c == len(cards) - 1) else ""
        html += f"""<div class="card top" style="--c:{col};padding:16px 20px 13px;display:flex;flex-direction:column{span}">
<div style="display:flex;justify-content:space-between;align-items:center"><span class="pill">{tag}</span><span style="font-family:'Bodoni Moda',serif;font-size:13px;color:{col}">{key}</span></div>
<div style="font-family:'Bodoni Moda',serif;font-size:{22 if len(name) > 21 else 25}px;margin:10px 0 6px;white-space:nowrap">{name}</div>
<p style="font-size:11.5px;line-height:1.55;color:var(--text);min-height:36px">{role}</p>
</div>"""
    # camembert : versement initial, mêmes montants que la colonne « Au départ » du tableau (apport du financement inclus)
    av0 = d["av"]["initial"] + (d["av_exist"]["total"] if d.get("av_exist") else 0)   # AV déjà constituée : photo de départ, comptée comme versement initial
    AV_TEINTES = [C["gold"], C["tan"], "#8c7a55"]      # un contrat par teinte (assurance-vie à plusieurs contrats)
    av_parts = ([(k["initial"], AV_TEINTES[i], f"Assurance-vie {k['nom']}") for i, k in enumerate(d["av_contrats"])]
                if d.get("av_contrats") else [(av0, C["gold"], "Assurance-vie")])
    parts = av_parts + [(d["scpi"]["initial"], C["sage"], "SCPI en direct"),
                        (d["per"]["initial"], C["blue"], "PER")]
    if hf:
        parts.append((f["apport"], C["lev"], "SCPI en financement"))
    parts = [p for p in parts if p[0] > 0]
    tot = sum(p[0] for p in parts)
    pie = f'<svg width="230" height="230" viewBox="0 0 260 260">{donut([(v, c) for v, c, _ in parts], 130, 130, 120, 70, tot)}' \
          f'<text x="130" y="139" text-anchor="middle" fill="{C["text"]}" font-size="25" font-family="Bodoni Moda">{num(tot)}\u00a0€</text></svg>'
    leg = "".join(f'<div style="display:flex;align-items:center;gap:8px;margin-top:7px"><span class="dc" style="background:{c};margin:0"></span><span style="font-size:11px;flex:1">{n}</span><span style="font-size:11px;color:var(--muted)">{eur(v)}</span></div>' for v, c, n in parts)
    av_rows = ([(f"Assurance-vie {k['nom']}", AV_TEINTES[i], k["initial"], k["mensuel"]) for i, k in enumerate(d["av_contrats"])]
               if d.get("av_contrats") else [("Assurance-vie", C["gold"], av0, d["av"]["mensuel"])])
    rows = av_rows + [("SCPI en direct", C["sage"], d["scpi"]["initial"], d["scpi"]["mensuel"]),
                      ("PER", C["blue"], d["per"]["initial"], d["per"]["mensuel"])]
    if hf:
        rows.append(("SCPI en financement", C["lev"], f["apport"], f["effort"]))
    if av0 == 0 and d["av"]["mensuel"] == 0:
        rows = [r for r in rows if r[0] != "Assurance-vie"]
    if not d.get("has_per", True):
        rows = [r for r in rows if r[0] != "PER"]
    if not d["has_sd"]:
        rows = [r for r in rows if r[0] != "SCPI en direct"]
    ti, tm = sum(r[2] for r in rows), sum(r[3] for r in rows)
    _m = lambda m: "à définir" if (md and not m) else eur(m)
    trs = "".join(f'<tr><td><span class="dc" style="background:{c}"></span>{n}</td><td>{eur(i)}</td><td>{_m(m)}</td></tr>' for n, c, i, m in rows)
    trs += f'<tr class="tot"><td>Total</td><td>{eur(ti)}</td><td>{_m(tm)}</td></tr>'
    note3 = (f"""  <div class="note" style="margin:10px 0 6px">Pour la SCPI en financement&nbsp;:
<ul style="margin:5px 0 0;padding-left:14px;list-style:disc;font-size:9px;line-height:1.45;color:var(--muted)">
<li class="note" style="margin-bottom:5px">Le montant mensuel est ta participation au financement au départ, qui pourra diminuer d’année en année du fait de la revalorisation des parts de SCPI financées.</li>
<li class="note">Tu possèdes {eur(f['emprunte'])} de SCPI, mais tu dois {eur(f['emprunte'])} à la banque. Au départ, ça s’annule, ça n’est donc pas compté comme un versement initial ici. À mesure que tu rembourses la banque, la part qui t’appartient réellement grandit, jusqu’à la totalité.</li>
</ul></div>""" if hf else "")
    inner = f"""
<h2 style="font-size:41px;line-height:1.04;text-wrap:balance">À chaque enveloppe son rôle, au service de tes objectifs.</h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:36px">{html}</div>
<div style="display:grid;grid-template-columns:290px 1fr;gap:30px;margin-top:40px;align-items:stretch">
  <div class="card" style="padding:16px 14px 14px"><div class="lbl" style="color:var(--gold);margin-bottom:6px">Répartition de ton versement initial</div><div style="display:flex;justify-content:center">{pie}</div>{leg}</div>
  <div class="card" style="padding:16px 18px 12px;display:flex;flex-direction:column;justify-content:space-between"><div class="lbl" style="color:var(--gold)">Ce que tu mets dans chaque enveloppe</div>
  <table style="{'margin-top:6px' if hf else 'margin:auto 0'}"><tr><th>Enveloppe</th><th>Au départ</th><th>Par mois</th></tr>{trs}</table>
{note3}</div>
</div>
"""
    return shell(3, 1, inner, d)


# ------------------------------------------------------------------ page 4
HMIN = 16      # hauteur minimale d'une case de la page 4 (le montant s'écrit dedans)


def evolution_chart(cols, hp=True):
    """Colonnes de même hauteur (versement programmé mensuel) : effort réel en bas, loyers perçus, puis économie d'impôt."""
    W, base, top = 620, (312 if hp else 372), 70
    n = len(cols)
    cw = 112
    gap = (W - n * cw) / (n - 1)
    xs = [i * (cw + gap) for i in range(n)]
    brut = cols[0]["brut"]
    # loyers réinvestis après l'équilibre du financement (colonnes « reinv » > 0) : segment supplémentaire au-dessus du versement mensuel ;
    # sans eux (reinv absent ou nul), l'échelle et le dessin sont strictement ceux d'avant
    mixte = any(c.get("reinv", 0) > 0.0001 for c in cols)
    S = (base - top) / (brut + max(c.get("reinv", 0) for c in cols))
    t = lambda x, y, s, col=C["text"], sz=11, w=600, a="middle": f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" fill="{col}" font-size="{sz}" font-weight="{w}" font-family="Inter">{s}</text>'
    out = f'<line x1="0" y1="{base}" x2="{W}" y2="{base}" stroke="{C["line"]}"/>'
    # légende
    leg = [(C["tan"], "Effort réel mensuel")] + [(C["sage"], "Loyers perçus (SCPI)")] + ([(C["blue"], "Économie d’impôt (PER)")] if hp else [])
    if mixte:
        leg.append(("reinv", "Loyers réinvestis (SCPI en direct)"))
    x, ly = 0, 4
    for col, lab in leg:
        larg = 16 + len(lab) * 6.1
        if x > 0 and x + larg > W:          # légende trop longue pour une ligne : retour à la ligne
            x, ly = 0, ly + 18
        fill = f'fill="{C["sage"]}" fill-opacity=".5" stroke="{C["sage"]}" stroke-dasharray="3 2"' if col == "reinv" else f'fill="{col}"'
        out += f'<rect x="{x}" y="{ly}" width="10" height="10" rx="2" {fill}/>' + t(x + 16, ly + 9, lab, C["text"], 10.5, 600, "start")
        x += larg + 18
    prev = None
    for i, c in enumerate(cols):
        x0 = xs[i]
        segs = [(c["reel"], C["tan"]), (c["loy"], C["sage"])] + ([(c["eco"], C["blue"])] if hp else [])
        # chaque case porte son montant : une petite case garde une hauteur minimale lisible, prise sur la case d'effort (colonne de hauteur constante)
        hs = [max(val * S, HMIN) if k and val > 0.0001 else val * S for k, (val, _) in enumerate(segs)]
        hs[0] = brut * S - sum(hs[1:])
        y = base
        for k, ((val, col), h) in enumerate(zip(segs, hs)):
            if val > 0.0001:
                y -= h
                out += f'<rect x="{x0:.1f}" y="{y:.1f}" width="{cw}" height="{h:.1f}" rx="4" fill="{col}"/>'
                out += t(x0 + cw / 2, y + h / 2 + (5 if k == 0 else 3.5), f"{num(val)} €", "#2a251f", 15 if k == 0 else 9.5, 700)
        top_y, rv = base - brut * S, c.get("reinv", 0)
        if rv > 0.0001:        # loyers réinvestis : segment au-dessus du versement mensuel, le total de la colonne devient « ce que tu investis »
            h = max(rv * S, HMIN)
            top_y -= h
            out += f'<rect x="{x0:.1f}" y="{top_y:.1f}" width="{cw}" height="{h:.1f}" rx="4" fill="{C["sage"]}" fill-opacity=".5" stroke="{C["sage"]}" stroke-dasharray="3 2"/>'
            out += t(x0 + cw / 2, top_y + h / 2 + 3.5, f"{num(rv)} €", "#2a251f", 9.5, 700)
        out += t(x0 + cw / 2, top_y - 8, eur(brut + rv), C["text"], 15, 700)
        y_t = base - c["reel"] * S
        if prev is not None:
            out += f'<line x1="{xs[i-1]+cw:.1f}" y1="{prev:.1f}" x2="{x0:.1f}" y2="{y_t:.1f}" stroke="{C["tan"]}" stroke-dasharray="3 3"/>'
        prev = y_t
        out += t(x0 + cw / 2, base + 22, c["label"], C["text"], 11.5, 700)
        if i > 0 and cols[0]["reel"] > 0:
            baisse = round((1 - c["reel"] / cols[0]["reel"]) * 100)
            out += t(x0 + cw / 2, base + 38, f"effort − {baisse} %", C["tan"], 10.5, 600)
    return f'<svg width="{W+16}" height="{base+46}" viewBox="-16 0 {W+16} {base+46}" style="margin-left:{(698-W)//2-16}px;overflow:visible">{out}</svg>'


def evolution_chart_reinv(cols, hp=True):
    """Loyers réinvestis : effort réel en bas (qui stagne), puis économie d'impôt, loyers réinvestis (croissants).
    La hauteur de colonne est la quantité investie par mois ; la première est la plus petite, la dernière la plus grande."""
    W, base, top = 620, (282 if hp else 372), 70
    n = len(cols)
    cw = 112
    gap = (W - n * cw) / (n - 1)
    xs = [i * (cw + gap) for i in range(n)]
    t = lambda x, y, s, col=C["text"], sz=11, w=600, a="middle": f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" fill="{col}" font-size="{sz}" font-weight="{w}" font-family="Inter">{s}</text>'
    out = f'<line x1="0" y1="{base}" x2="{W}" y2="{base}" stroke="{C["line"]}"/>'
    def cases(c):
        return [(c["effort"], C["tan"])] + ([(c["eco"], C["blue"])] if hp else []) + [(c["reinv"], C["sage"])]
    # échelle : la colonne la plus haute tient dans la place disponible, chaque case non nulle ayant au moins HMIN de hauteur (montant lisible dedans)
    S = (base - top) / max(c["total"] for c in cols)
    for _ in range(30):
        haut = max(sum(max(v * S, HMIN) if (k and v > 0.0001) else v * S for k, (v, _) in enumerate(cases(c))) for c in cols)
        if haut <= base - top + 0.01:
            break
        S *= (base - top) / haut
    vers = cols[0]["effort"] + cols[0].get("eco", 0)      # versement mensuel = effort réel + économie d'impôt du PER (constant)
    leg = [(C["tan"], "Effort réel mensuel")] + ([(C["blue"], "Économie d’impôt (PER)")] if hp else []) + [(C["sage"], "Loyers réinvestis (SCPI en direct)")] + ([(None, f"Versement mensuel ({eur(vers)})")] if hp else [])
    x, ly = 0, 4
    for col, lab in leg:
        larg = 16 + len(lab) * 6.1
        if x > 0 and x + larg > W:          # légende trop longue pour une ligne : retour à la ligne
            x, ly = 0, ly + 18
        if col is None:       # trait pointillé : le versement mensuel, au-dessus de l'effort réel (l'écart est l'économie d'impôt du PER)
            out += f'<line x1="{x}" y1="{ly+5}" x2="{x+10}" y2="{ly+5}" stroke="{C["text"]}" stroke-width="1.4" stroke-dasharray="3 2"/>' + t(x + 16, ly + 9, lab, C["text"], 10.5, 600, "start")
        else:
            out += f'<rect x="{x}" y="{ly}" width="10" height="10" rx="2" fill="{col}"/>' + t(x + 16, ly + 9, lab, C["text"], 10.5, 600, "start")
        x += larg + 18
    prev = prev_top = prev_v = None
    for i, c in enumerate(cols):
        x0 = xs[i]
        y = base
        y_v = None
        for k, (val, col) in enumerate(cases(c)):
            if val > 0.0001:
                h = max(val * S, HMIN) if k else val * S
                y -= h
                out += f'<rect x="{x0:.1f}" y="{y:.1f}" width="{cw}" height="{h:.1f}" rx="4" fill="{col}"/>'
                out += t(x0 + cw / 2, y + h / 2 + (5 if k == 0 else 3.5), f"{num(val)} €", "#2a251f", 15 if k == 0 else 9.5, 700)
                if hp and k == 1:
                    y_v = y       # sommet de la case « économie d'impôt » : niveau du versement mensuel
        if y_v is not None:
            out += f'<line x1="{x0:.1f}" y1="{y_v:.1f}" x2="{x0+cw:.1f}" y2="{y_v:.1f}" stroke="{C["text"]}" stroke-width="1.4" stroke-dasharray="4 3"/>'
            if prev_v is not None:
                out += f'<line x1="{xs[i-1]+cw:.1f}" y1="{prev_v:.1f}" x2="{x0:.1f}" y2="{y_v:.1f}" stroke="{C["text"]}" stroke-width="1.4" stroke-dasharray="4 3"/>'
        prev_v = y_v
        out += t(x0 + cw / 2, y - 8, eur(c["total"]), C["text"], 15, 700)
        y_t = base - c["effort"] * S
        if prev is not None:      # pointillés : l'effort stagne (ou baisse), la somme investie augmente
            if not hp:      # avec PER, ce pointillé longerait le bord entre l'effort réel et l'économie d'impôt, au niveau du versement mensuel : retiré
                out += f'<line x1="{xs[i-1]+cw:.1f}" y1="{prev:.1f}" x2="{x0:.1f}" y2="{y_t:.1f}" stroke="{C["tan"]}" stroke-dasharray="3 3"/>'
            out += f'<line x1="{xs[i-1]+cw:.1f}" y1="{prev_top:.1f}" x2="{x0:.1f}" y2="{y:.1f}" stroke="{C["sage"]}" stroke-dasharray="3 3"/>'
        prev, prev_top = y_t, y
        out += t(x0 + cw / 2, base + 22, c["label"], C["text"], 11.5, 700)
        if i > 0:
            hausse = round((c["total"] / cols[0]["total"] - 1) * 100)
            out += t(x0 + cw / 2, base + 38, f"investi + {hausse} %", C["sage"], 10.5, 600)
    return f'<svg width="{W+16}" height="{base+46}" viewBox="-16 0 {W+16} {base+46}" style="margin-left:{(698-W)//2-16}px;overflow:visible">{out}</svg>'


def waterfall(v, hp=True):
    """Cascade du 1er mois sans SCPI (PER seul, éventuellement avec assurance-vie) : versement programmé, économie d’impôt du PER, effort réel."""
    W, base = 620, 340
    S = 280 / v["brut"]
    cw = 112
    ncol = 3 if hp else 2
    gap = (W - ncol * cw) / (ncol - 1)
    xs = [i * (cw + gap) for i in range(ncol)]
    t = lambda x, y, s, col=C["text"], sz=11, w=600, a="middle", ff="Inter": f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" fill="{col}" font-size="{sz}" font-weight="{w}" font-family="{ff}">{s}</text>'
    out = f'<line x1="0" y1="{base}" x2="{W}" y2="{base}" stroke="{C["line"]}"/>'
    def rect(x, a, b, col):
        return f'<rect x="{x:.1f}" y="{base-b*S:.1f}" width="{cw}" height="{(b-a)*S:.1f}" rx="4" fill="{col}"/>'
    # colonne 1 : versements programmés (AV, PER) empilés
    a = 0
    stack = [s for s in [("AV", v["av"], C["gold"]), ("PER", v["per"], C["blue"])] if s[1] > 0 and (hp or s[0] != "PER")]
    for lab, val, col in stack:
        out += rect(xs[0], a, a + val, col)
        out += t(xs[0] + cw / 2, base - (a + val / 2) * S + 3.5, f"{lab} {num(val)}", "#2a251f", 8.5, 700)
        a += val
    out += t(xs[0] + cw / 2, base - v["brut"] * S - 8, eur(v["brut"]), C["text"], 15, 700)
    levels, cur, k = [v["brut"]], v["brut"], 1
    if hp:                                   # économie d'impôt du PER
        nxt = cur - v["eco"]
        out += rect(xs[k], nxt, cur, C["blue"])
        out += t(xs[k] + cw / 2, base - (cur - v["eco"] / 2) * S + 4, eur(v["eco"]), "#2a251f", 12, 700)
        cur = nxt; levels.append(cur); k += 1
    out += rect(xs[k], 0, v["reel"], C["tan"])
    out += t(xs[k] + cw / 2, base - v["reel"] * S / 2 + 5, eur(v['reel']), "#2a251f", 15, 700)
    for i, lv in enumerate(levels):
        y = base - lv * S
        out += f'<line x1="{xs[i]+cw:.1f}" y1="{y:.1f}" x2="{xs[i+1]:.1f}" y2="{y:.1f}" stroke="{C["muted"]}" stroke-dasharray="3 3"/>'
    labs = [(["Versement", "mensuel"], C["text"])] + ([(["Économie d’impôt", "PER"], C["blue"])] if hp else []) + [(["Effort réel", "mensuel"], C["text"])]
    for x, (lines, col) in zip(xs, labs):
        for k2, ln in enumerate(lines):
            out += t(x + cw / 2, base + 24 + 16 * k2, ln, col, 11.5, 700)
    return f'<svg width="{W+16}" height="{base+50-34}" viewBox="-16 34 {W+16} {base+50-34}" style="margin-left:{(698-W)//2-16}px;overflow:visible">{out}</svg>'


def per_quand(d):
    """Libellé du moment du versement initial du PER : « avant le 31/12 » par défaut, « en AAAA » avec per.annee_versement."""
    a = d["per"].get("annee_versement")
    return f"en {int(a)}" if a else "avant le 31/12"


def page4(d):
    v = vases(d)
    per_i, per_m, tmi = d["per"]["initial"], d["per"]["mensuel"], d["leviers"].get("tmi", 0)
    te = d["per"]["taux_eco"]
    rows = f"""
<tr><td>Versement initial ({per_quand(d)})</td><td>{eur(per_i)}</td><td>{eur(per_i*te)}</td></tr>
<tr><td style="white-space:nowrap">Versements mensuels (12&nbsp;×&nbsp;{num(per_m)}&nbsp;€)</td><td>{eur(12*per_m)}</td><td>{eur(12*per_m*te)}</td></tr>
<tr class="tot"><td>Total 1<sup>re</sup> année</td><td>{eur(per_i+12*per_m)}</td><td>{eur((per_i+12*per_m)*te)}</td></tr>"""
    hp = d.get("has_per", True)
    hs = d["scpi"]["initial"] > 0 or d["scpi"]["mensuel"] > 0 or bool(d["fin"])    # au moins une SCPI (en direct ou financée)
    lead4 = "L’économie d’impôt du PER et les loyers perçus de tes SCPI financent une partie de ton versement mensuel, de plus en plus avec le temps." if hp else "Les loyers perçus de tes SCPI financent une partie de ton versement mensuel, de plus en plus avec le temps."
    if d.get("reinv_apres"):      # loyers perçus jusqu'à l'équilibre du financement, puis réinvestis pour les versements suivants (TEXTE À VALIDER par Victor)
        lead4 = ("L’économie d’impôt du PER et les loyers perçus de tes SCPI financent une partie de ton versement mensuel. Une fois ton financement couvert par les loyers, les loyers de tes versements suivants sont réinvestis : tu investis davantage, sans effort supplémentaire." if hp
                 else "Les loyers perçus de tes SCPI financent une partie de ton versement mensuel. Une fois ton financement couvert par les loyers, les loyers de tes versements suivants sont réinvestis : tu investis davantage, sans effort supplémentaire.")
    if d["reinv"]:      # loyers réinvestis (sous-titre validé par Victor) : ils ne sont pas perçus, donc ne financent pas les versements
        lead4 = ("D’une part, l’économie d’impôt du PER réduit ton effort réel. D’autre part, le réinvestissement de tes loyers SCPI augmente automatiquement ton investissement mensuel, sans effort supplémentaire de ta part." if hp
                 else "Le réinvestissement de tes loyers SCPI augmente automatiquement ton investissement mensuel, sans effort supplémentaire de ta part.")
    txt_per = (f"Tes versements sur le PER sont déductibles de ton revenu imposable. Tu les déclares au printemps suivant : l’économie d’impôt, "
               f"ici à {int(tmi*100)}&nbsp;%, arrive sur ton compte courant pendant l’été. La première année, tu avances donc les versements avant ce remboursement. "
               f"Le graphique raisonne en effort lissé, à tranche d’imposition constante.")
    txt_scpi = ("Les loyers de tes SCPI viennent d’abord de ton versement initial, puis de chaque versement mensuel. Ils augmentent aussi avec la revalorisation "
                "des parts déjà acquises. Chaque versement ne produit ses premiers loyers qu’après un délai de jouissance d’environ 6&nbsp;mois : la projection ne le déduit pas, "
                "ton effort des premiers mois sera donc un peu plus élevé que sur le graphique.")
    if d.get("reinv_apres"):      # (TEXTE À VALIDER par Victor)
        txt_scpi += f" À partir de la {d['bascule']}<sup>e</sup>&nbsp;année, tes loyers couvrent le financement : les versements suivants réinvestissent leurs loyers jusqu’à la fin du financement."
    sty_bloc = "background:rgba(180,152,104,.12);border-color:rgba(180,152,104,.45)"
    if hp:
        bas4 = f"""<div class="card" style="margin-top:20px;padding:13px 15px 8px"><div class="lbl" style="color:{C['blue']}">Le PER, première année (tranche à {int(tmi*100)} %)</div>
    <table style="margin-top:4px"><tr><th>Versement</th><th>Montant</th><th>Économie</th></tr>{rows}</table></div>
<div class="card" style="margin-top:14px;{sty_bloc}"><div class="lbl" style="color:var(--gold)">Comment ça marche</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:8px">
    <div><div class="lbl" style="color:{C['blue']};font-size:8.5px">PER</div><p style="margin-top:5px">{txt_per}</p></div>
    <div><div class="lbl" style="color:{C['sage']};font-size:8.5px">SCPI</div><p style="margin-top:5px">{txt_scpi}</p></div>
  </div></div>"""
    else:
        bas4 = f"""<div class="card" style="margin-top:20px;{sty_bloc}"><div class="lbl" style="color:var(--gold)">Comment ça marche</div>
    <div class="lbl" style="color:{C['sage']};font-size:8.5px;margin-top:8px">SCPI</div><p style="margin-top:5px">{txt_scpi}</p></div>"""
    if hs:      # au moins une SCPI : l'effort réel est montré dans le temps
        graphe4 = evolution_chart_reinv(evolution_reinv(d), hp) if d["reinv"] else evolution_chart(evolution(d), hp)
    else:       # PER seul : les loyers n'existent pas, l'économie d'impôt est constante : cascade du 1er mois
        lead4 = "L’économie d’impôt du PER finance une partie de ton versement mensuel."
        graphe4 = waterfall(v, hp)
        bas4 = f"""<div style="display:grid;grid-template-columns:1.45fr 1fr;gap:16px;margin-top:20px">
  <div class="card" style="padding:13px 15px 8px"><div class="lbl" style="color:{C['blue']}">Le PER, première année (tranche à {int(tmi*100)} %)</div>
    <table style="margin-top:4px"><tr><th>Versement</th><th>Montant</th><th>Économie</th></tr>{rows}</table></div>
  <div class="card" style="{sty_bloc}"><div class="lbl" style="color:var(--gold)">Comment ça marche</div><p style="margin-top:6px">{txt_per}</p></div>
</div>"""
    inner = f"""
<h2 style="font-size:41px;line-height:1.04;text-wrap:balance">Chaque mois, ton effort réel est inférieur à ce que tu investis.</h2>
<p class="lead">{lead4}</p>
<div class="rule"></div>
<div style="margin-top:22px">{graphe4}</div>
{bas4}
"""
    return shell(4, 1, inner, d)


# ------------------------------------------------------------------ page 5
def pctfr(x):
    return f"{x*100:.1f}".replace(".", ",").replace(",0", "")



MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def docs_rows(d):
    """Pièces à préparer : (libellé, clé, statut). Mois et années calculés d'après la date du RDV."""
    j, mois, an = d["date_rdv"].split()
    mi, y = MOIS.index(mois), int(an)
    # 3 derniers mois pleins avant le mois du RDV, du plus récent au plus ancien
    ms = [((mi - k) % 12, y - 1 if mi - k < 0 else y) for k in (1, 2, 3)]
    parts = []
    for n, (mm, yy) in enumerate(ms):
        suffixe = f" {yy}" if (n == len(ms) - 1 or ms[n + 1][1] != yy) else ""
        parts.append(MOIS[mm] + suffixe)
    mois_txt = f"{parts[0]}, {parts[1]} et {parts[2]}"
    # avis d'imposition : l'avis de l'année est émis en été (à vérifier : fin juillet / août)
    ya = y if mi >= 7 else y - 1
    rows = [
        ("Pièce d’identité en cours de validité (recto verso)", "identite"),
        ("RIB du compte sur lequel tu souhaites être prélevé", "rib"),
        ("Justificatif de domicile (type facture) de moins de 2 mois", "domicile"),
    ]
    heb = d.get("logement", {}).get("statut") == "heberge"
    par = d.get("logement", {}).get("par", "la personne qui t’héberge")
    if heb:
        rows[2] = (f"Justificatif de domicile de {par} (type facture) de moins de 2 mois", "domicile")
    if d.get("financement"):
        rows += [
            (f"Bulletin de paie de décembre {y - 1}", "paie_dec"),
            (f"3 derniers bulletins de paie ({mois_txt})", "paie3"),
            (f"3 derniers relevés bancaires de tous tes comptes ({mois_txt})", "releves3"),
            (f"Avis d’imposition {ya} sur les revenus {ya - 1}, ainsi que celui de {ya - 1} sur les revenus {ya - 2}", "impots"),
            (f"Attestation sur l’honneur d’hébergement, signée par {par}", "hebergement") if heb else ("Bail du logement", "bail"),
        ]
    fournis = set(d.get("docs_fournis", []))
    out = [(lib, "Reçu" if k in fournis else "À fournir") for lib, k in rows]
    if d.get("financement"):
        out.append(("Mandat de recherche", "Signé" if "mandat" in fournis else "À signer"))
    return out


def hyp_rows(d, compact=False):
    h, f = d["hyp"], d["fin"]
    pc = lambda x: str(round(x * 100, 1)).replace(".", ",").replace(",0", "")
    if compact:
        return [
            ("Assurance-vie et PER", f"{pc(h['taux_av_per'])} %/an"),
            ("Loyers des SCPI", f"Taux de distribution des SCPI en direct : {pc(h['scpi_brut'])} %/an de loyers, imposés à {int(h['fiscalite_comptant']*100)} % (fiscalité européenne), revalorisation des parts de {pc(h['scpi_reval'])}&nbsp;% par&nbsp;an<br>SCPI en financement : {pc(f['loyers_taux_simu'])} % par an, non imposés pendant le financement (grâce aux charges déductibles), puis imposés à {int(h['fiscalite_comptant']*100)} % une fois le financement remboursé ; revalorisation des parts de {pc(h['scpi_reval'])} % par an"),
            ("Financement", f"{eur(f['emprunte'])} sur {f['duree']} ans, TAEG {pc(f['taux'])} %" + (f", assurance {pc(f['assurance'])} %" if f['assurance'] else "") + "."),
            ("Impôt", f"Économie d’impôt du PER calculée avec une tranche marginale (TMI) de {int(d['leviers']['tmi']*100)} %"),
            ("Sans financement", "Le même effort réel est investi chaque mois en SCPI en direct ; les loyers, perçus et non réinvestis, sont comptés dans le total (page 6)."),
        ]
    return [
        ("Assurance-vie et PER", f"{pc(h['taux_av_per'])} % par an, net de frais de gestion du contrat et des supports, avant fiscalité de sortie"),
        ("Loyers des SCPI", f"SCPI en direct : {pc(h['scpi_brut'])} % par an de loyers, imposés à {int(h['fiscalite_comptant']*100)} % (fiscalité forfaitaire), soit {pc(h['scpi_distribution'])} % perçus ; SCPI en financement : {pc(f['loyers_taux_simu'])} % par an, non imposés pendant le financement (charges déductibles), puis imposés à {int(h['fiscalite_comptant']*100)} % une fois remboursé ; revalorisation des parts de {pc(h['scpi_reval'])} % par an ; hors frais d’entrée"),
        ("Financement", f"{eur(f['emprunte'])} sur {f['duree']} ans à {pc(f['taux'])} %, assurance {int(f['assurance']*100)} %"),
        ("Impôt", f"Tranche marginale à {int(d['leviers']['tmi']*100)} % ; économie d’impôt du PER dans la limite du plafond de déduction"),
    ]


def chart5(sim, d):
    W, base = 620, 300
    hzs = tuple(d.get("horizons", (10, 20, 30)))
    hz = {y: sim[y] for y in hzs}
    loyers = bool(d["has_sd"] or d.get("fin"))               # revenu passif par horizon : SCPI en direct, et SCPI financée une fois le prêt remboursé
    mx = max(v["total"] for v in hz.values())
    S = 250 / mx
    bw = 112
    step = 140 if len(hzs) >= 3 else 190
    xs = [30 + i * step for i in range(len(hzs))]
    t = lambda x, y, s, col=C["text"], sz=11, w=600, a="middle": f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" fill="{col}" font-size="{sz}" font-weight="{w}" font-family="Inter">{s}</text>'
    out = f'<line x1="0" y1="{base}" x2="{W}" y2="{base}" stroke="{C["line"]}"/>'
    if loyers:                                               # bandeau continu sous les barres : relie les montants à l'intitulé, aux couleurs de la SCPI en direct
        out += (f'<rect x="{xs[0]-12}" y="{base+28}" width="{W-xs[0]+6}" height="40" rx="9" fill="{C["sage"]}" fill-opacity=".12" stroke="{C["sage"]}" stroke-opacity=".45"/>'
                f'<line x1="452" y1="{base+36}" x2="452" y2="{base+60}" stroke="{C["sage"]}" stroke-opacity=".45"/>')
    for x, (y, v) in zip(xs, hz.items()):
        a = 0
        yp = base - v["poche"] * S
        for key, col in (("scpi", C["sage"]), ("fin", C["lev"]), ("per", C["blue"]), ("av", C["gold"])):
            if v[key] <= 0:
                continue                                 # enveloppe absente (sans PER, sans financement)
            h = v[key] * S
            out += f'<rect x="{x}" y="{base-(a+v[key])*S:.1f}" width="{bw}" height="{h:.1f}" fill="{col}" rx="2"/>'
            if h >= 9.5:
                ly = base - (a + v[key] / 2) * S + 3.5
                if abs(ly - 3 - yp) < 7:             # le trait pointillé de l'effort réel barrerait le montant : on le décale au-dessus ou au-dessous du trait
                    top, bot = base - (a + v[key]) * S, base - a * S
                    ly = yp - 4 if yp - 4 - 8 >= top else (yp + 13 if yp + 13 <= bot else ly)
                out += t(x + bw / 2, ly, eur(round(v[key], -2)), "#2a251f", 9.5 if h >= 14 else 8, 700)
            a += v[key]
        out += t(x + bw / 2, base - v["total"] * S - 9, f"{round(v['total']/1000):,} k€".replace(",", "\u202f"), C["text"], 13, 700)
        out += f'<line x1="{x-8}" y1="{yp:.1f}" x2="{x+bw+8}" y2="{yp:.1f}" stroke="{C["text"]}" stroke-width="1.6" stroke-dasharray="5 3"/>'
        out += t(x + bw / 2, base + 19, f"Dans {y} ans", C["text"], 11.5, 600)
        if loyers:                                           # loyer mensuel net de la SCPI en direct à cet horizon, dans la colonne de la barre
            rp = revenu_passif_horizon(v, d, y)
            if rp is None:                                   # financement en cours : les loyers servent à le rembourser
                out += t(x + bw / 2, base + 52, "Financement en cours", C["muted"], 11.5, 600)
            else:
                out += t(x + bw / 2, base + 52.5, f"+{eur(round(rp, -1))}/mois", C["sage"], 13, 700)
    lx = 468
    items = [("Assurance-vie", C["gold"]), ("PER", C["blue"]), ("SCPI en financement", C["lev"]), ("SCPI en direct", C["sage"])]
    if not d.get("has_per", True):
        items = [x for x in items if x[0] != "PER"]
    if not d.get("financement"):
        items = [x for x in items if x[0] != "SCPI en financement"]
    if not d["has_sd"]:
        items = [x for x in items if x[0] != "SCPI en direct"]
    for i, (n, col) in enumerate(items):
        yy = 34 + i * 30
        out += f'<rect x="{lx}" y="{yy}" width="11" height="11" rx="2" fill="{col}"/>' + t(lx + 19, yy + 9.5, n, C["text"], 11, 600, "start")
    yy = 34 + len(items) * 30
    out += f'<line x1="{lx}" y1="{yy+5}" x2="{lx+11}" y2="{yy+5}" stroke="{C["text"]}" stroke-width="1.6" stroke-dasharray="4 2"/>' + t(lx + 19, yy + 9.5, "Effort réel cumulé", C["text"], 11, 600, "start")
    if loyers:                                               # intitulé unique de la ligne de montants, dans la colonne de la légende
        out += (f'<rect x="{lx}" y="{base+37}" width="11" height="11" rx="2" fill="{C["sage"]}"/>'
                + t(lx + 19, base + 46.5, "Revenu passif", C["sage"], 13, 700, "start") + t(lx + 19, base + 61, "(loyers SCPI)", C["sage"], 13, 700, "start"))
    ha = base + 10 + (62 if loyers else 0)
    return f'<svg width="{W}" height="{ha}" viewBox="0 20 {W} {ha}">{out}</svg>'


def curve(sim, d):
    W, H = 620, 248 - (58 if d.get("fin") else 0)      # avec financement, la page porte aussi la note sur la fin du prêt : la courbe est plus basse
    L, R, T, B = 78, 20, 14, 30
    ser = sim["series"]
    yrs = sorted(ser)
    last = yrs[-1]
    top = max(ser[y]["total"] for y in yrs)
    gstep = next(g for g in (50000, 100000, 200000, 250000, 500000, 1000000, 2000000, 5000000, 10000000) if top * 1.12 / g <= 6)
    ymax = (int(top * 1.12 / gstep) + 1) * gstep
    X = lambda y: L + (y - 1) / (last - 1) * (W - L - R)
    Y = lambda v: T + (1 - v / ymax) * (H - T - B)
    def path(key):
        return " ".join(("M" if i == 0 else "L") + f"{X(y):.1f} {Y(ser[y][key]):.1f}" for i, y in enumerate(yrs))
    out = ""
    for v in range(0, ymax + 1, gstep):
        out += f'<line x1="{L}" y1="{Y(v):.1f}" x2="{W-R}" y2="{Y(v):.1f}" stroke="{C["line"]}" stroke-width="1"/>'
        if v:
            out += f'<text x="{L-10}" y="{Y(v)+4:.1f}" text-anchor="end" fill="{C["muted"]}" font-size="10" font-family="Inter">{num(v)}\u00a0€</text>'
    base = Y(0)
    out += f'<defs><linearGradient id="gA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["tan"]}" stop-opacity=".55"/><stop offset="1" stop-color="{C["tan"]}" stop-opacity=".08"/></linearGradient><linearGradient id="gB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["blue"]}" stop-opacity=".6"/><stop offset="1" stop-color="{C["blue"]}" stop-opacity=".1"/></linearGradient></defs>'
    out += f'<path d="{path("total")} L{X(last):.1f} {base:.1f} L{X(yrs[0]):.1f} {base:.1f} Z" fill="url(#gA)"/>'
    out += f'<path d="{path("poche")} L{X(last):.1f} {base:.1f} L{X(yrs[0]):.1f} {base:.1f} Z" fill="url(#gB)"/>'
    out += f'<path d="{path("total")}" fill="none" stroke="{C["tan"]}" stroke-width="2.6" stroke-linejoin="round"/>'
    out += f'<path d="{path("poche")}" fill="none" stroke="{C["blue"]}" stroke-width="2.2" stroke-linejoin="round"/>'
    tstep = 5 if last <= 50 else 10
    for y in [1] + list(range(tstep, last + 1, tstep)):
        out += f'<text x="{X(y):.1f}" y="{H-8}" text-anchor="middle" fill="{C["muted"]}" font-size="10.5" font-family="Inter">{y}\u00a0{"an" if y == 1 else "ans"}</text>'
    out += f'<text x="{X(last)-6:.1f}" y="{Y(ser[last]["total"])-10:.1f}" text-anchor="end" fill="{C["tan"]}" font-size="11" font-weight="600" font-family="Inter">Patrimoine estimé</text>'
    py = Y(ser[last]["poche"])
    ly = py + 22 if (base - py) > 40 else py - 9
    out += f'<text x="{X(last)-6:.1f}" y="{ly:.1f}" text-anchor="end" fill="{C["blue"]}" font-size="11" font-weight="600" font-family="Inter">Effort réel cumulé</text>'
    return f'<svg width="{W}" height="{H+6}" viewBox="0 0 {W} {H+6}">{out}</svg>'


def page5(d):
    hzs = tuple(d.get("horizons", (10, 20, 30)))
    hc = max(hzs[-1], d.get("horizon_courbe") or 0)          # la courbe peut aller plus loin que les barres
    sim = simulate(d, hzs, hc)
    sl = sim[hzs[-1]]
    fin = d["fin"]; duree = fin["duree"] if fin else None
    prog = d["av"]["mensuel"] + d["scpi"]["mensuel"] + d["per"]["mensuel"]
    effort_dernier = (fin["mensualite"] - fin["emprunte"] * (1 + d["hyp"]["scpi_reval"]) ** duree * fin["loyers_taux_simu"] / 12) if fin else 0
    extra = ""
    if fin and hc > duree:
        # première année où les loyers perçus couvrent l'intégralité du versement mensuel ET où l'effort réel cumulé cesse d'augmenter
        couv = next((y for y in range(duree + 1, hc + 1)
                     if sim["series"][y]["loyers_mois"] >= prog and sim["series"][y]["poche"] <= sim["series"][y - 1]["poche"]), None)
        extra = (f"<br>Passée la {duree}<sup>e</sup> année, le financement des parts de SCPI est entièrement remboursé. Ainsi, ton versement mensuel passe de {eur(round(prog + effort_dernier))} à {eur(prog)}."
                 + (f" À partir de la {couv}<sup>e</sup> année, tes loyers perçus (≈&nbsp;{eur(round(sim['series'][couv]['loyers_mois'], -1))}/mois) couvrent l’intégralité de ton versement mensuel&nbsp;: ton effort réel cumulé cesse d’augmenter, et ton patrimoine continue de croître." if couv else ""))
    note5 = (f'<div style="margin-top:18px"><div class="lbl" style="color:var(--gold);margin-bottom:5px">Pourquoi ton versement mensuel diminue-t-il à partir de la {duree}<sup style="text-transform:none">e</sup> année&nbsp;?</div><p class="note">{extra[4:]}</p></div>' if extra else "")
    hz_txt = ", ".join(str(h) for h in hzs[:-1]) + f" et {hzs[-1]}"
    num_st = "font-family:'Bodoni Moda',serif;font-size:32px;margin-top:5px;line-height:1.05"
    kpi = f"""<div style="display:grid;grid-template-columns:1.2fr 1fr 1fr;border:1px solid var(--line);border-radius:14px;background:linear-gradient(90deg,#34414f 0%,#3b3a36 55%,#5a4c34 100%);padding:13px 0;box-shadow:0 2px 14px rgba(0,0,0,.25)">
  <div style="padding:0 6px 0 22px"><div class="lbl" style="color:#d6c3a0;white-space:nowrap;letter-spacing:.12em">Patrimoine estimé dans {hzs[-1]} ans</div><div style="{num_st}">{eur(round(sl['total'],-3))}</div></div>
  <div style="padding:0 6px 0 22px;border-left:1px solid rgba(255,255,255,.16)"><div class="lbl" style="color:#a9bdd4">Ton effort réel cumulé</div><div style="{num_st}">{eur(round(sl['poche'],-3))}</div></div>
  <div style="padding:0 6px 0 22px;border-left:1px solid rgba(255,255,255,.16)"><div class="lbl" style="color:#e0c892">Écart</div><div style="{num_st};color:#e8d3a2">+{eur(round(sl['total'],-3) - round(sl['poche'],-3))}</div></div>
</div>"""
    inner = f"""
<h2 style="font-size:41px;line-height:1.04;text-wrap:balance">Ce que ton patrimoine peut devenir.</h2>
<p class="lead">Au-delà de ce que tu verses, la durée pendant laquelle tu restes investi joue un rôle central&nbsp;: voici ton patrimoine dans {hz_txt}&nbsp;ans, à&nbsp;versements identiques.</p>
<div class="rule"></div>
<div style="width:620px;margin:30px auto 0">{kpi}
<div style="margin-top:20px">{chart5(sim, d)}</div>
<div style="margin-top:26px"><div class="lbl" style="margin-bottom:6px;font-size:11px">Évolution de <span style="color:var(--tan)">ton patrimoine</span> et de <span style="color:var(--blue)">ton effort réel cumulé</span>&nbsp;:</div>{curve(sim, d)}</div></div>
{note5}
"""
    return shell(5, 2, inner, d)


# ------------------------------------------------------------------ page 6
def page6(d):
    f = d["fin"]
    P = d.get("pertinence", {})
    # blocs 1 et 2 dans le même paragraphe (pas de retour à la ligne entre eux) ; bloc 3 à part
    b12 = []
    if P.get("revenus_stables"):
        b12.append("Tes revenus sont stables et ton taux d’endettement très faible.")
    if P.get("dossier_banque"):
        b12.append("Les revenus SCPI que tu vas percevoir renforceront ton dossier auprès des banques, pour de futures opérations immobilières en financement.")
    blocs = [" ".join(b12)] if b12 else []
    if P.get("negociation"):
        blocs.append("Je m’occupe de la négociation&nbsp;: tu fournis les documents, et je reviens vers toi avec les meilleures conditions obtenues auprès de mes partenaires bancaires.")
    pert_titre = '<div style="font-size:13px;font-weight:700;color:var(--text);margin-bottom:6px">Pourquoi c’est pertinent pour toi</div>' if blocs else ""
    pert_blocs = "".join(f'<p style="font-size:10.5px;margin-top:{0 if i == 0 else 4}px">{t}</p>' for i, t in enumerate(blocs))
    pert_card = f'<div class="card" style="margin-top:10px;padding:16px 20px">{pert_titre}{pert_blocs}</div>' if blocs else ""
    W = 650
    sch = f"""
<div style="position:relative;width:{W}px;height:298px;margin:0 auto;zoom:.88">
<svg style="position:absolute;left:0;top:0" width="{W}" height="298" viewBox="0 0 {W} 298"><defs><marker id="ah6" markerWidth="9" markerHeight="9" refX="6" refY="4.5" orient="auto"><path d="M1 1 L7 4.5 L1 8" fill="none" stroke="{C['gold']}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<path d="M180 41 H216" stroke="{C['gold']}" stroke-width="1.8" marker-end="url(#ah6)"/>
<path d="M406 41 H442" stroke="{C['gold']}" stroke-width="1.8" marker-end="url(#ah6)"/>
<path d="M548 82 V172 H453" fill="none" stroke="{C['gold']}" stroke-width="1.8" marker-end="url(#ah6)"/>
<path d="M195 172 H90 V86" fill="none" stroke="{C['gold']}" stroke-width="1.8" stroke-dasharray="5 4" marker-end="url(#ah6)"/>
<path d="M325 232 V210" stroke="{C['gold']}" stroke-width="1.8" marker-end="url(#ah6)"/>
<text x="100" y="130" fill="{C['muted']}" font-size="9.5" font-family="Inter">rembourse la banque</text>
</svg>
<div class="nb" style="left:0;top:0;width:180px;height:82px;background:{C['text']};color:#2a251f"><div class="a">La banque</div><div class="c">te prête {eur(f['emprunte'])}</div></div>
<div class="nb" style="left:220px;top:0;width:186px;height:82px;background:{C['lev']};color:#fff"><div class="a">Tes SCPI</div><div class="c">à ton nom dès le départ</div></div>
<div class="nb" style="left:446px;top:0;width:204px;height:82px;background:var(--card2);border:1.5px solid {C['lev']}"><div class="a" style="color:{C['lev']}">Tes loyers</div><div class="c">≈ {eur(f['loyers'])} par mois</div></div>
<div class="nb" style="left:230px;top:234px;width:190px;height:50px;background:{C['tan']};color:#2a251f"><div class="a" style="font-size:19px">Ton effort</div><div class="c">{f['effort']} € par mois</div></div>
<div class="nb" style="left:196px;top:140px;width:258px;height:64px;background:rgba(91,154,107,.14);border:1.5px solid {C['lev']}"><div class="a" style="font-size:19px">Mensualité {eur(f['mensualite'])}</div></div>
</div>"""
    # barres : effort d'épargne complété par le levier du financement / par les loyers perçus
    mx = max(f["patrimoine_avec"], f["patrimoine_sans"])
    S = 260 / mx
    base = 310
    # échelle volontairement non proportionnelle : bas de colonne (effort, loyers + valorisation) compressé,
    # sommet (levier) étiré, pour que l'effet de levier se lise d'un coup d'œil
    _k = 0.72
    _avv = f["patrimoine_avec"]; _saa = f["patrimoine_sans"]
    _S2 = (260 - _saa * _k * S) / (_avv - _saa)
    Y = lambda v: v * _k * S if v <= _saa else _saa * _k * S + (v - _saa) * _S2
    t = lambda x, y, s, col=C["text"], sz=11, w=600, a="middle": f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" fill="{col}" font-size="{sz}" font-weight="{w}" font-family="Inter">{s}</text>'
    ax, b1x, b2x, bw = 172, 198, 376, 118
    eff = f["effort_total"]
    av = f["patrimoine_avec"]; sa = f["patrimoine_sans"]
    xr = b2x + bw
    ch = f'<line x1="{b1x-14}" y1="{base}" x2="{xr+12}" y2="{base}" stroke="{C["line"]}"/>'
    def seg(x, a0, a1, col, lab=""):
        o = f'<rect x="{x}" y="{base-Y(a1):.1f}" width="{bw}" height="{Y(a1)-Y(a0):.1f}" fill="{col}" rx="2"/>'
        if lab and Y(a1) - Y(a0) >= 13:
            o += t(x + bw / 2, base - (Y(a0) + Y(a1)) / 2 + 4, lab, "#2a251f", 12, 700)
        return o
    for x in (b1x, b2x):
        ch += seg(x, 0, eff, C["tan"], num(eff)) + seg(x, eff, sa, C["sage"], num(sa - eff))
    ch += seg(b1x, sa, av, C["lev"])
    # axe des ordonnées : niveaux « effort » et « loyers + valorisation », repérés par des pointillés
    for v, lab, col in ((eff, "Effort", C["tan"]), (sa, "Loyers + valorisation", C["sage"])):
        yy = base - Y(v)
        ch += f'<path d="M{ax} {yy:.1f} H{xr}" stroke="{C["text"]}" stroke-width="1" stroke-dasharray="4 3" opacity=".6"/>'
        ch += t(ax - 9, yy + 4, lab, col, 11, 700, "end")
    # flèche d'effet de levier : du sommet de la colonne « sans » au sommet de la colonne « avec »
    ya, ys = base - Y(av), base - Y(sa)
    xa = (b1x + bw + b2x) / 2
    lv = C["lev"]
    ch += f'<path d="M{xa:.1f} {ys:.1f} V{ya+2:.1f}" stroke="{lv}" stroke-width="2.4" stroke-linecap="round"/>'
    ch += f'<path d="M{xa-7:.1f} {ya+10:.1f} L{xa:.1f} {ya+1:.1f} L{xa+7:.1f} {ya+10:.1f}" fill="none" stroke="{lv}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    ch += f'<text x="{xa+13:.1f}" y="{ya+10:.1f}" fill="{lv}" font-size="9" font-weight="700" letter-spacing="1" font-family="Inter">EFFET DE LEVIER</text>'
    ch += f'<text x="{xa+13:.1f}" y="{ya+38:.1f}" fill="{C["text"]}" font-size="23" font-weight="700" font-family="Inter">+&#160;{eur(av-sa)}</text>'
    ch += f'<text x="{xa+13:.1f}" y="{ya+60:.1f}" fill="{lv}" font-size="15" font-weight="700" font-family="Inter">+&#160;{f["levier_pct"]}&#160;%</text>'
    ch += t(b1x + bw / 2, base - Y(av) - 10, eur(av), C["text"], 19, 700) + t(b2x + bw / 2, base - Y(sa) - 10, eur(sa), C["text"], 19, 700)
    ch += t(b1x + bw / 2, base + 20, "Avec financement", C["lev"], 11, 600) + t(b2x + bw / 2, base + 20, "Sans financement", C["sage"], 11, 600)
    chart = f'<svg width="540" height="{base+34-24}" viewBox="0 24 540 {base+34-24}">{ch}</svg>'
    facts = f"""
<div class="card" style="padding:18px 18px;border-color:{C['lev']}"><div class="lbl" style="color:{C['lev']}">Effet de levier</div><div class="big" style="margin:8px 0 5px;font-size:34px;line-height:1.1;color:{C['lev']}">+&nbsp;{num(f['levier'])}&nbsp;€<br>+&nbsp;{f['levier_pct']}&nbsp;%</div><p style="font-size:10px;color:var(--muted)">d’écart entre ce que tu atteins avec le financement et sans.</p></div>"""
    inner = f"""
<h2 style="font-size:41px;line-height:1.04;text-wrap:balance">Le même effort, avec ou sans financement.</h2>
<p class="lead">{num(f['effort'])}&nbsp;€ par mois au départ, dégressif ensuite&nbsp;: c’est l’effort que demande le financement. Voici ce que donnerait ce même montant investi au fil de l’eau.</p>
<div class="rule"></div>
<div style="margin-top:22px">{sch}</div>
<div style="display:flex;flex-direction:column;align-items:center;margin-top:12px"><div class="lbl" style="align-self:flex-start;margin-bottom:12px;font-size:12px;letter-spacing:.10em;white-space:nowrap">Ce que tu atteins après {f['duree']} ans, pour le même effort&nbsp;:</div>{chart}</div>
{pert_card}

"""
    return shell(6, 2, inner, d)



# ------------------------------------------------------------------ page « relais » (optionnelle, avec financement)
def relais_chart(R):
    """Mensualité du financement (ligne) face aux loyers perçus par mois : une colonne par année (le simulateur raisonne par année, aucune interpolation
    entre deux années). Bas : SCPI en financement ; empilé : SCPI en direct ; effort restant entre le total et la mensualité ; colonne de l'année N
    (première année où les loyers couvrent la mensualité) encadrée."""
    rows, mens, N, dep = R["rows"], R["mens"], R["N"], R.get("depart")
    W, H, L, B, T = 620, 430, 14, 34, 52
    X0, X1, Y0, Y1 = L, W - 14, H - B, T
    D = len(rows)
    off = 1.4 if dep else 0                                  # colonne « Départ » (1er mois) : une colonne + un intervalle avant l'année 1
    ymax = max([mens] + [r["produit"] for r in rows] + ([dep["produit"]] if dep else [])) * 1.10
    X = lambda t: X0 + t / (D + off) * (X1 - X0)             # t en largeurs de colonne ; année y = intervalle [off+y-1, off+y], « Départ » = [0, 1]
    Y = lambda v: Y0 - v / ymax * (Y0 - Y1)
    t = lambda x, y, s, col=C["text"], sz=11, w=600, a="middle": f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" fill="{col}" font-size="{sz}" font-weight="{w}" font-family="Inter">{s}</text>'
    out = f'<line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="{C["line"]}"/>'
    hsd = any(r["dir"] > 0.0001 for r in rows)
    hre = any(r["reinv"] > 0.0001 for r in rows)             # loyers réinvestis (produits, non perçus) : couche hachurée au-dessus des loyers perçus
    leg = ([(C["lev"], "Loyers de la SCPI en financement")] + ([(C["sage"], "Loyers de la SCPI en direct")] if hsd else [])
           + ([("hach", "Loyers réinvestis (non perçus)")] if hre else []) + [(C["tan"], "Effort restant (€/mois)"), ("mens", "Mensualité du financement")])
    out = (f'<defs><pattern id="hreinv" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           f'<rect width="5" height="5" fill="{C["sage"]}" fill-opacity=".14"/><line x1="0" y1="0" x2="0" y2="5" stroke="{C["sage"]}" stroke-width="2" stroke-opacity=".85"/></pattern></defs>') + out
    x, ly = X0, 4
    for col, lab in leg:
        larg = 16 + len(lab) * 6.1
        if x > X0 and x + larg > W:
            x, ly = X0, ly + 18
        if col == "mens":
            out += f'<line x1="{x}" y1="{ly+5}" x2="{x+10}" y2="{ly+5}" stroke="{C["text"]}" stroke-width="2" stroke-dasharray="4 2"/>'
        elif col == "hach":
            out += f'<rect x="{x}" y="{ly}" width="10" height="10" rx="2" fill="url(#hreinv)" stroke="{C["sage"]}" stroke-width=".8"/>'
        else:
            out += f'<rect x="{x}" y="{ly}" width="10" height="10" rx="2" fill="{col}" fill-opacity="{.45 if col == C["tan"] else .9}"/>'
        out += t(x + 16, ly + 9, lab, C["text"], 10.5, 600, "start")
        x += larg + 18
    ym = Y(mens)
    cols = ([(dep, X(0), X(1))] if dep else []) + [(r, X(off + r["annee"] - 1), X(off + r["annee"])) for r in rows]
    for r, xa, xb in cols:                                   # une colonne par année (précédée de « Départ ») : loyers financés, loyers directs, effort restant
        h_fin = Y0 - Y(r["fin"]); h_tot = Y0 - Y(r["total"])
        out += f'<rect x="{xa:.1f}" y="{Y(r["fin"]):.1f}" width="{xb - xa + .4:.1f}" height="{h_fin:.1f}" fill="{C["lev"]}" fill-opacity=".85"/>'
        if r["dir"] > 0.0001:
            out += f'<rect x="{xa:.1f}" y="{Y(r["total"]):.1f}" width="{xb - xa + .4:.1f}" height="{h_tot - h_fin:.1f}" fill="{C["sage"]}" fill-opacity=".9"/>'
        if r["total"] < mens:
            out += f'<rect x="{xa:.1f}" y="{ym:.1f}" width="{xb - xa + .4:.1f}" height="{Y(r["total"]) - ym:.1f}" fill="{C["tan"]}" fill-opacity=".38"/>'
        if r["reinv"] > 0.0001:                              # loyers réinvestis : empilés sur les loyers perçus (au-dessus de la mensualité tant qu'elle n'est pas couverte)
            base = max(r["total"], mens)
            out += f'<rect x="{xa:.1f}" y="{Y(base + r["reinv"]):.1f}" width="{xb - xa + .4:.1f}" height="{Y(base) - Y(base + r["reinv"]):.1f}" fill="url(#hreinv)"/>'
    out += f'<line x1="{X0}" y1="{ym:.1f}" x2="{X1}" y2="{ym:.1f}" stroke="{C["text"]}" stroke-width="1.6" stroke-dasharray="5 3"/>'
    efforts = [(r, xa, xb) for r, xa, xb in cols if round(r["effort"]) > 0]    # colonnes où il reste un effort (« Départ » et années avant N) : un montant au-dessus de chaque colonne (€/mois)
    halo = lambda x: x.replace("<text ", f'<text stroke="{C["card"]}" stroke-width="3" stroke-linejoin="round" paint-order="stroke" ', 1)    # lisible sur la couche hachurée
    out += halo(t(X1, ym - (20 if (efforts and efforts[-1][0] is rows[-1]) else 7), f"Mensualité {eur(round(mens))}", C["text"], 11, 700, "end"))
    rD = rows[-1]
    for r, xa, xb in efforts:
        out += halo(t((xa + xb) / 2, ym - 6, f"{round(r['effort'])}", C["tan"], 9.5 if D > 20 else 10.5, 700))
    out += t(X1, Y(max(rD["total"], mens) + rD["reinv"]) - 8, eur(round(rD["produit"])), C["text"], 11, 700, "end")
    if N:                                                    # colonne de l'année N : première année où les loyers couvrent la mensualité
        xa, xb = X(off + N - 1), X(off + N)
        out += f'<rect x="{xa:.1f}" y="{Y(rows[N - 1]["total"]):.1f}" width="{xb - xa:.1f}" height="{Y0 - Y(rows[N - 1]["total"]):.1f}" fill="none" stroke="{C["text"]}" stroke-width="1.8"/>'
        out += t((xa + xb) / 2, Y0 + 30, f"{N}<tspan dy='-4' font-size='8'>e</tspan><tspan dy='4'> année</tspan>", C["text"], 11, 700)
    if dep:                                                  # axe : « Départ » sous sa colonne (l'étiquette « 1 an » serait collée : elle est omise)
        out += t((X(0) + X(1)) / 2, Y0 + 16, "Départ", C["muted"], 10.5)
    for y in sorted(set([1, D] + list(range(5, D, 5)))):     # axe : centre de l'année y
        if (N and abs(y - N) <= 1 and y not in (1, D)) or (dep and y == 1):
            continue
        out += t(X(off + y - 0.5), Y0 + 16, f"{y}\u00a0{'an' if y == 1 else 'ans'}", C["muted"], 10.5)
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">{out}</svg>'


def encart_relais(d, N):
    """Encart sous le graphique (décision du 21/12/2026) : ce montant est ce que produisent les parts tant qu'elles sont détenues ; usage des loyers de la SCPI en direct
    selon le choix du dossier (perçus / perçus puis réinvestis / tous réinvestis). Texte validé par Victor le 21/12/2026. Sans SCPI en direct : aucun choix à expliquer, pas d'encart."""
    if not d["has_sd"]:
        return ""
    if d["reinv"]:
        direct = "Ceux de ta SCPI en direct sont réinvestis en totalité, selon le choix retenu dans ce document&nbsp;: ils ne te sont pas versés."
    elif d["reinv_apres"] and N:
        direct = (f"Ceux de ta SCPI en direct te sont versés jusqu’à la {N}<sup>e</sup>&nbsp;année, puis, selon le choix retenu dans ce document, "
                  "ils sont réinvestis&nbsp;: ils font croître ton capital et tes loyers futurs.")
    else:
        direct = "Ceux de ta SCPI en direct te sont versés chaque mois, selon le choix retenu dans ce document."
    txt = ("Ce montant est ce que produisent chaque mois tes parts de SCPI&nbsp;: tant que tu les détiens, elles continuent de produire des loyers, sans date de fin. "
           "Pendant le financement, les loyers de la SCPI en financement servent à rembourser la mensualité. " + direct
           + " Tu peux choisir de percevoir ces loyers ou de les réinvestir.")
    return (f'<div class="card" style="margin-top:14px;padding:14px 18px"><div class="lbl" style="color:var(--gold);margin:0 0 6px">Ce que produisent tes SCPI</div>'
            f'<p class="lead" style="font-size:12.5px;line-height:1.55;margin:0">{txt}</p></div>')


def page_relais(d):
    R = relais(d)
    rows, mens, N = R["rows"], R["mens"], R["N"]
    D = len(rows)
    hsd = d["has_sd"] and any(r["dir"] > 0.0001 for r in rows)
    e1, eD = round((R.get("depart") or rows[0])["effort"]), round(rows[-1]["effort"])     # effort de départ : celui du 1er mois (pages 3, 4, 6), pas celui de fin d'année 1
    scpi_pl = "tes SCPI" if d["has_sd"] else "ta SCPI"
    if N:
        lead = (f"Chaque année, les loyers de {scpi_pl} augmentent alors que la mensualité reste la même. À partir de la {N}<sup>e</sup>&nbsp;année, "
                f"ces loyers couvrent à eux seuls la mensualité&nbsp;: ton effort disparaît.")
        k2v, k2s = f"Dès la {N}<sup style='font-size:15px'>e</sup>&nbsp;année", "ton effort tombe à 0&nbsp;€"
    else:
        lead = (f"Chaque année, les loyers de {scpi_pl} augmentent alors que la mensualité reste la même&nbsp;: "
                f"ton effort passe de {eur(e1)} à {eur(eD)} par mois sur la durée du financement.")
        k2v, k2s = "Pas avant la fin", f"l’effort passe de {eur(e1)} à {eur(eD)} par mois"
    num_st = "font-family:'Bodoni Moda',serif;font-size:27px;margin-top:6px;line-height:1.1"
    def kpi(lbl, val, sub, col):
        return f'<div class="card" style="padding:14px 16px"><div class="lbl" style="color:{col}">{lbl}</div><div style="{num_st}">{val}</div><div class="note" style="margin-top:4px">{sub}</div></div>'
    kpis = ('<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:28px">'
            + kpi("Loyers perçus = mensualité du financement", k2v, k2s, C["lev"])
            + kpi(f"Loyers produits dans {D} ans", f"{eur(round(rows[-1]['produit']))}/mois", "au terme du financement", C["sage"]) + "</div>")
    inner = f"""
<h2 style="font-size:41px;line-height:1.04;text-wrap:balance">Quand tes loyers prennent le relais.</h2>
<p class="lead">{lead}</p>
<div class="rule"></div>
{kpis}
<div class="card" style="margin-top:20px;padding:16px 14px 6px"><div class="lbl" style="color:var(--gold);margin:0 0 8px 6px">Ta mensualité face à tes loyers, mois par mois</div>{relais_chart(R)}</div>
{encart_relais(d, N)}
"""
    return shell(6, 2, inner, d)


def savoir_html(d, marge=28, centre=False):
    """Bloc « À savoir » (simulation pédagogique, hypothèses, risques, souscription) : en bas de la page « mise en place »,
    ou en haut de la dernière page quand la page « mise en place » est retirée (mise_en_place.masquer_page)."""
    h = d["hyp"]
    f = d["fin"]
    hf = bool(f)
    hp = d.get("has_per", True)
    av_on = not d.get("av_cache")
    pc = lambda x: str(round(x * 100, 1)).replace(".", ",").replace(",0", "")
    pct = lambda x: pc(x)
    pc2 = lambda x: ("%g" % round(x * 100, 2)).replace(".", ",")
    fin_txt = (f"{eur(f['emprunte'])} sur {f['duree']} ans, " + (f"taux d’intérêt {pc2(f['taux'])}&nbsp;% (hors assurance), assurance {pc2(f['assurance'])}&nbsp;%/an" if f["assurance"] else f"TAEG {pc2(f['taux'])}&nbsp;%")) if hf else ""
    fin_h = f" SCPI en financement&nbsp;: {pct(f['loyers_taux_simu'])}&nbsp;%/an, non imposés pendant le financement (grâce aux charges déductibles), puis imposés à {int(h['fiscalite_comptant']*100)} % une fois le financement remboursé." if hf else ""
    fin_t = f" Financement&nbsp;: {fin_txt}." if hf else ""
    per_txt = f" Économie d’impôt du PER calculée avec une tranche marginale (TMI) de {int(d['leviers']['tmi']*100)}&nbsp;%." if hp else ""
    hsd = d["has_sd"]
    scpi_h = f" SCPI en direct&nbsp;: {pct(h['scpi_brut'])}&nbsp;%/an de loyers, imposés à {int(h['fiscalite_comptant']*100)}&nbsp;% (fiscalité européenne)" + (", puis réinvestis." if d["reinv"] else (f", perçus jusqu’à la {d['bascule']}<sup>e</sup>&nbsp;année (équilibre du financement), puis réinvestis pour les versements suivants jusqu’à la fin du financement, tous les loyers étant perçus ensuite." if d.get("reinv_apres") else ".")) if hsd else ""
    reval_h = f" Parts revalorisées de {pct(h['scpi_reval'])}&nbsp;%/an." if (hsd or hf) else ""
    scpi_r = " Les SCPI sont un placement immobilier de long terme&nbsp;: capital, revenus et liquidité non garantis." if (hsd or hf) else ""
    sav_items = [
        (None, "Ce document est une simulation pédagogique. Les rendements indiqués sont des hypothèses&nbsp;: ils ne sont pas garantis et les performances passées ne préjugent pas des performances futures."),
        ("Hypothèses", (f"Assurance-vie{' et PER' if hp else ''}&nbsp;: {pct(h['taux_av_per'])}&nbsp;%/an." if (av_on or d.get("av_exist")) else (f"PER&nbsp;: {pct(h['taux_av_per'])}&nbsp;%/an." if hp else "")) + f"{scpi_h}{fin_h}{reval_h}{fin_t}{per_txt}"),
        ("Risques", f"Les unités de compte de l’assurance-vie{' et du PER' if hp else ''} présentent un risque de perte en capital.{scpi_r}"),
        ("Financement et souscription", "Toute opération de crédit est soumise à l’acceptation du prêteur ; aucun engagement de financement n’est pris dans ce document. Aucune souscription n’est réalisée sans ta validation préalable et la remise des documents réglementaires (document d’entrée en relation, recueil d’informations, profil investisseur)."),
    ]
    if not hf:
        sav_items[-1] = ("Souscription", "Aucune souscription n’est réalisée sans ta validation préalable et la remise des documents réglementaires (document d’entrée en relation, recueil d’informations, profil investisseur).")
    sav = "".join(f'<p style="margin-top:{0 if k == 0 else 6}px;font-size:9.5px;line-height:1.5">' + (f'<b style="color:var(--tan);font-weight:600">{t} · </b>' if t else '') + f'{x}</p>' for k, (t, x) in enumerate(sav_items))
    if centre:      # dernière page : même largeur, même cadre et même alignement que le bloc « Confidentiel »
        return f"""<div style="width:560px;border:1px solid rgba(180,152,104,.45);background:rgba(180,152,104,.07);border-radius:16px;padding:22px 34px 20px;margin-bottom:{marge}px">
<div class="lbl" style="color:var(--gold);letter-spacing:.22em">À savoir</div>
<div style="margin-top:10px">{sav}</div></div>"""
    return f"""<div class="card" style="margin-top:{marge}px;padding:13px 20px;background:rgba(180,152,104,.08);border-color:rgba(180,152,104,.4)"><div class="lbl" style="color:var(--gold)">À savoir</div>
<div style="margin-top:8px">{sav}</div></div>"""


# ------------------------------------------------------------------ page 7
def page7(d):
    h = d["hyp"]
    f = d["fin"]
    hf = bool(f)
    W = 698
    # plusieurs contrats d'assurance-vie nouveaux : le chemin se scinde en deux étapes de même rang (un nœud par contrat), validation et enveloppes précédentes à mi-hauteur
    split = bool(d.get("av_contrats")) and not hf and not d.get("deja_souscrit") and not d.get("signe") and not d.get("av_cache")
    YB = 150                                     # hauteur de la ligne basse quand le chemin se scinde en deux (décision du 17/12/2026 : resserré, était 196)
    ys = (40 + YB) // 2 if (hf or split) else 40  # sans financement ni scission : une seule ligne, la validation est à sa hauteur
    pc = lambda x: str(round(x * 100, 1)).replace(".", ",").replace(",0", "")
    # --- frise : deux lignes parallèles après la validation
    nodes = []   # (x, y, num, couleur, titre, sous-titre)
    hp = d.get("has_per", True)
    # frise toujours centrée sur la page : la validation et la dernière souscription sont à égale distance des bords,
    # les étapes intermédiaires sont réparties à intervalles réguliers (3 ou 4 étapes selon le PER)
    ds = d.get("deja_souscrit") if not hf else None
    av_on = not d.get("av_cache")
    n_et = max(1 + int(d["has_sd"]) + int(hp) + int(av_on), 3 if hf else 2) + (1 if ds else 0)
    marge = 78
    px = [marge + k * (W - 2 * marge) / (n_et - 1) for k in range(n_et)]
    x1, xa = px[0], px[1:]
    nodes.append((x1, ys, 1, C["text"], "Validation", "de la stratégie<br>et des montants"))
    top = [(C["sage"], "SCPI en direct", f"{eur(d['scpi']['initial'])} + {num(d['scpi']['mensuel'])}\u00a0€/mois")] if d["has_sd"] else []
    if hp:
        top.append((C["blue"], "PER", f"{eur(d['per']['initial'])} + {num(d['per']['mensuel'])}\u00a0€/mois<br><b style='color:{C['blue']}'>{per_quand(d)}</b>"))
    if av_on and not split:
        top.append((C["gold"], "Assurance-vie", f"{eur(d['av']['initial'])} + {num(d['av']['mensuel'])}\u00a0€/mois"))
    tkeys = (["scpi"] if d["has_sd"] else []) + (["per"] if hp else []) + (["av"] if av_on else [])
    if ds:    # souscriptions déjà faites : mention « Signé » sous chaque enveloppe
        top = [(c_, t1_, t2_.replace(" + 0\u00a0€/mois", "") + f"<br><b style='color:#86a08a'>✓ Signé</b>") for c_, t1_, t2_ in top]
    elif d.get("signe"):    # signature par enveloppe (mise_en_place.signe) : « ✓ Signé » seulement sous les enveloppes listées, pas d'étape finale
        top = [(c_, t1_, t2_ + (f"<br><b style='color:#86a08a'>✓ Signé</b>" if k_ in d["signe"] else "")) for (c_, t1_, t2_), k_ in zip(top, tkeys)]
    n_top = len(top)
    for i_t, (col_t, t1_t, t2_t) in enumerate(top):
        nodes.append((xa[i_t], ys if split else 40, 2 + i_t, col_t, t1_t, t2_t))
    if split:    # deux étapes de même rang, l'une au-dessus de l'autre : un contrat chacune
        for (y_c, k_c) in zip((40, YB), d["av_contrats"]):
            nodes.append((xa[n_top], y_c, 2 + n_top, C["gold"], f"Assurance-vie<br>{k_c['nom']}", f"{eur(k_c['initial'])} + {num(k_c['mensuel'])}\u00a0€/mois"))
    if ds:    # étape finale : mise en place des versements mensuels
        nodes.append((xa[n_top], 40, 2 + n_top, C["tan"], "Versements mensuels", f"{ds.get('montant', 'montants à définir')}<br><b style='color:{C['tan']}'>{ds.get('date', '')}</b>"))
    if hf:
        nodes.append((xa[0], YB, 2, C["lev"], "Étude du financement", "étude personnalisée,<br>sans engagement" + ("<br><b style='color:#86a08a'>✓ Réalisée</b>" if d.get("etude_faite") else "")))
        nodes.append((xa[1], YB, 3, C["lev"], "SCPI en financement", f"{eur(f['emprunte'])} financés<br>si l’étude est retenue"))
    H7 = YB + 72 if (hf or split) else 120
    svg = f'<svg style="position:absolute;left:0;top:0" width="{W}" height="{H7}" viewBox="0 0 {W} {H7}"><defs><marker id="ah7" markerWidth="9" markerHeight="9" refX="6" refY="4.5" orient="auto"><path d="M1 1 L7 4.5 L1 8" fill="none" stroke="{C["gold"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>'
    if split:
        if n_top > 1:
            svg += f'<path d="M{xa[0]} {ys} H{xa[n_top - 1]}" stroke="{C["line"]}" stroke-width="3"/>'
    else:
        svg += f'<path d="M{xa[0]} 40 H{xa[len(top) - 1]}" stroke="{C["line"]}" stroke-width="3"/>'
    if ds:    # trait doré (sans flèche) de la validation à la dernière souscription, puis flèche vers la mise en place des versements
        svg += f'<path d="M{x1:g} 40 H{xa[len(top) - 1]:g}" stroke="{C["gold"]}" stroke-width="1.8"/>'
        svg += f'<path d="M{xa[len(top) - 1]+20:g} 40 H{xa[len(top)]-22:g}" fill="none" stroke="{C["gold"]}" stroke-width="1.6" marker-end="url(#ah7)"/>'
    # étapes réalisées : trait plein doré à la place de la flèche d'entrée et entre étapes faites, flèche juste avant la première étape à faire
    kd = 0 if ds else next((i_ for i_, k_ in enumerate(tkeys) if k_ not in (d.get("signe") or [])), len(tkeys))   # enveloppes signées en tête de ligne
    fd = hf and bool(d.get("etude_faite"))
    mk = lambda done: "" if done else ' marker-end="url(#ah7)"'
    def jalons(y, xs, nb, total):
        """trait doré entre les nb premières étapes, puis flèche vers l'étape suivante s'il en reste"""
        o = ""
        for i_ in range(nb - 1):
            o += f'<path d="M{xs[i_]:g} {y} H{xs[i_ + 1]:g}" stroke="{C["gold"]}" stroke-width="1.8"/>'
        if 0 < nb < total:
            o += f'<path d="M{xs[nb - 1] + 20:g} {y} H{xs[nb] - 22:g}" fill="none" stroke="{C["gold"]}" stroke-width="1.6" marker-end="url(#ah7)"/>'
        return o
    if hf:
        svg += f'<path d="M{xa[0]} {YB} H{xa[1]}" stroke="{C["line"]}" stroke-width="3"/>'
        svg += f'<path d="M{x1+18:g} {ys} C{x1+82:g} {ys} {x1+92:g} 40 {xa[0]-20:g} 40" fill="none" stroke="{C["gold"]}" stroke-width="1.6"{mk(kd > 0)}/>'
        svg += f'<path d="M{x1+18:g} {ys} C{x1+82:g} {ys} {x1+92:g} {YB} {xa[0]-20:g} {YB}" fill="none" stroke="{C["gold"]}" stroke-width="1.6"{mk(fd)}/>'
        svg += jalons(YB, xa, 1 if fd else 0, 2)
    elif split:                                               # la validation mène aux enveloppes précédentes, puis le chemin se scinde en deux contrats d'assurance-vie
        if n_top > 0:
            svg += f'<path d="M{x1+20:g} {ys} H{xa[0]-22:g}" fill="none" stroke="{C["gold"]}" stroke-width="1.6" marker-end="url(#ah7)"/>'
        ox = (xa[n_top - 1] if n_top > 0 else x1) + 18
        ex = xa[n_top] - 20
        dx = ex - ox
        for y_c in (40, YB):
            svg += f'<path d="M{ox:g} {ys} C{ox + .3 * dx:g} {ys} {ox + .4 * dx:g} {y_c} {ex:g} {y_c}" fill="none" stroke="{C["gold"]}" stroke-width="1.6" marker-end="url(#ah7)"/>'
    elif not ds:                                              # une seule flèche : de la validation vers la ligne des souscriptions
        svg += f'<path d="M{x1+20:g} 40 H{xa[0]-22:g}" fill="none" stroke="{C["gold"]}" stroke-width="1.6"{mk(kd > 0)}/>'
    if not ds and not split:
        svg += jalons(40, xa, kd, len(top))
    for x, y, n, col, t1, t2 in nodes:
        svg += f'<circle cx="{x}" cy="{y}" r="17" fill="{col}"/><text x="{x}" y="{y+5}" text-anchor="middle" fill="#2a251f" font-size="14" font-weight="700" font-family="Bodoni Moda">{n}</text>'
    svg += "</svg>"
    frise = f'<div style="position:relative;width:{W}px;height:{YB + 74 if (hf or split) else 150}px">{svg}'
    for x, y, n, col, t1, t2 in nodes:
        top = y + 26 if n != 1 else y + 26
        frise += f'<div style="position:absolute;left:{x-72}px;top:{top}px;width:144px;text-align:center"><div style="font-size:12px;font-weight:600">{t1}</div><div style="font-size:9.5px;color:var(--muted);line-height:1.45;margin-top:3px;white-space:nowrap">{t2}</div></div>'
    frise += "</div>"
    an_rdv = d["date_rdv"].split()[-1]
    if hp and d["per"].get("annee_versement"):      # PER versé une année donnée (TEXTE VALIDÉ par Victor le 17/12/2026)
        av_per = int(d["per"]["annee_versement"])
        per_lead = f" À retenir&nbsp;: le PER est à mettre en place en {av_per} pour compter dans tes impôts {av_per + 1} (revenus {av_per})."
    else:
        per_lead = f" À retenir&nbsp;: le PER est à mettre en place avant le 31&nbsp;décembre pour compter dès tes impôts {an_rdv}." if hp else ""
    lead_fin = ", tandis que la recherche de financement avance en parallèle" if hf and not d.get("etude_faite") else ""
    stcol = {"À fournir": "var(--gold)", "À signer": "var(--blue)", "Reçu": "#86a08a", "Signé": "#86a08a"}
    docs_html = "".join(f'<tr><td style="padding:3.5px 14px 3.5px 0;border-top:1px solid rgba(255,255,255,.08);font-size:10.5px">{a}</td><td style="padding:3.5px 0;border-top:1px solid rgba(255,255,255,.08);font-size:10px;font-weight:600;white-space:nowrap;color:{stcol[b]}">{"✓ " if b in ("Reçu", "Signé") else ""}{b}</td></tr>' for a, b in docs_rows(d))
    NOMS_ENV = {"scpi": "la SCPI en direct", "per": "le PER", "av": "l’assurance-vie"}
    sg7 = [k for k in tkeys if k in (d.get("signe") or [])] if not ds else []
    rest7 = [k for k in tkeys if k not in sg7]
    _liste = lambda ks: ks[0] if len(ks) == 1 else ", ".join(ks[:-1]) + " et " + ks[-1]
    ef7 = hf and bool(d.get("etude_faite"))     # étude du financement réalisée : la SCPI en financement rejoint les étapes restantes
    rest_n = [NOMS_ENV[k] for k in rest7] + (["la SCPI en financement"] if ef7 else [])
    lead_sg = ((f"Déjà signé&nbsp;: {_liste([NOMS_ENV[k] for k in sg7])}." if sg7 else "")
               + (" Étude du financement réalisée." if ef7 else "")
               + (f" Restent à faire&nbsp;: {_liste(rest_n)}{lead_fin}." if rest_n else "")
               + per_lead).strip() if (sg7 or ef7) else None
    lead7 = ("Les versements initiaux sont lancés. Prochaine étape, les versements mensuels." if ds
             else lead_sg if lead_sg
             else f"Tout commence par ta validation de la stratégie, puis viennent les souscriptions{lead_fin}.{per_lead}")
    inner = f"""
<h2 style="font-size:41px;line-height:1.04;text-wrap:balance">Les prochaines étapes, dans l’ordre.</h2>
<p class="lead">{lead7}</p>
<div class="rule"></div>
<div style="margin-top:18px">{frise}</div>
<div class="card" style="margin-top:30px;padding:14px 20px"><div class="lbl" style="color:var(--gold)">À préparer</div><table style="margin-top:6px;width:100%"><tr><td class="lbl" style="font-size:8.5px;padding-bottom:4px">Document</td><td class="lbl" style="font-size:8.5px;padding-bottom:4px;width:1%;white-space:nowrap">Statut</td></tr>{docs_html}</table></div>
{savoir_html(d)}
"""
    return shell(7 if hf else 6, 3, inner, d)



# ------------------------------------------------------------------ page 8
def page8(d):
    an = d["version"].split("/")[-1]
    conf = f"""<div style="width:560px;border:1px solid rgba(180,152,104,.45);background:rgba(180,152,104,.07);border-radius:16px;padding:26px 34px 24px">
<div class="lbl" style="color:var(--gold);letter-spacing:.22em">Confidentiel</div>
<p style="font-size:11px;line-height:1.7;color:rgba(241,238,231,.86);margin-top:14px">Ce document a été élaboré à partir de ta situation personnelle. Il est strictement confidentiel&nbsp;: il ne peut être communiqué à un tiers, notamment un établissement bancaire ou un autre conseiller, ni reproduit ou utilisé en tout ou partie, sans l’accord écrit préalable de son auteur.</p>
<p style="font-size:11px;line-height:1.7;color:rgba(241,238,231,.86);margin-top:8px">Les analyses, simulations et méthodes qu’il contient constituent un savoir-faire protégé au titre du droit d’auteur (art.&nbsp;L.111-1 et L.122-4 du Code de la propriété intellectuelle) et du secret des affaires (art.&nbsp;L.151-1 et suivants du Code de commerce).</p>
<p style="font-size:9px;line-height:1.5;color:var(--muted);margin-top:10px">© {an} Victor Kieny. Tous droits réservés.</p></div>"""
    g = lambda *lines, first=False: '<div style="margin-top:' + ('0' if first else '16') + 'px">' + "".join(f'<p style="font-size:{11.5 if (first and k == 0) else 10}px;line-height:1.7;color:{"var(--text)" if (first and k == 0) else "rgba(241,238,231,.74)"};{"font-weight:600;" if (first and k == 0) else ""}">{l}</p>' for k, l in enumerate(lines)) + '</div>'
    legal = (
        g("Victor Kieny – RSAC de Toulouse N°&nbsp;943277053",
          "Mécène de l’association EPIC – FinzzAct",
          "23 rue d’Amsterdam, 75008 Paris",
          "Inscrit à l’Orias n°&nbsp;25008348&nbsp;: <span style='color:var(--gold)'>https://www.orias.fr</span>", first=True)
        + g("Mandataire d’intermédiaire en opérations de banque et services de paiement",
            "Agent lié de prestataire de services d’investissement",
            "Mandataire d’intermédiaire d’assurance",
            "Transactions sur immeubles et fonds de commerce sans manipulation de fonds",
            "Carte Professionnelle Immobilières N°&nbsp;CPI31012015000001813 délivrée par la CCI de Toulouse")
        + g("Sous le contrôle de l’Autorité de Contrôle Prudentiel et de Résolution – 4 Place de Budapest 75436 PARIS",
            "Assurance Responsabilité Civile Professionnelle conforme au Code des Assurances&nbsp;: N°&nbsp;7400023129",
            "Compagnie ZURICH INSURANCE PLC – 112, avenue de Wagram 75017 PARIS")
    )
    if d.get("sans_mise_en_place"):     # le bloc « À savoir » de la page retirée passe au-dessus du bloc « Confidentiel » : même colonne centrée, même largeur
        inner = f"""
<div style="height:900px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
{savoir_html(d, 22, centre=True)}
{conf}
<div style="width:56px;height:1px;background:var(--gold);opacity:.7;margin:28px 0 24px"></div>
<div style="max-width:600px">{legal}</div>
</div>"""
    else:
        inner = f"""
<div style="height:900px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
{conf}
<div style="width:56px;height:1px;background:var(--gold);opacity:.7;margin:34px 0 28px"></div>
<div style="max-width:600px">{legal}</div>
</div>"""
    return shell(8 if d.get('financement') else 7, -1, inner, d)


def build(d=DATA, out="out/maquette.html"):
    pages = ([page1(d), page2(d), page3(d)] + ([page4(d)] if d["page_effort"] else []) + [page5(d)]
             + ([page6(d)] if d.get('financement') else []) + ([page_relais(d)] if d.get("page_relais") else []) + ([] if d.get('sans_mise_en_place') else [page7(d)]) + [page8(d)])
    pages = [p.replace("@@IDX@@", str(i + 1)).replace("@@TOTAL@@", str(len(pages))) for i, p in enumerate(pages)]
    # titres à ne pas laisser déborder (prénom long) : la taille se réduit à l'impression, sans effet si ça tient
    fit = "<script>document.fonts.ready.then(()=>document.querySelectorAll('[data-fit]').forEach(e=>{const m=e.parentElement.clientWidth;let f=parseFloat(getComputedStyle(e).fontSize);while(e.scrollWidth>m+4&&f>26){f-=0.5;e.style.fontSize=f+'px';}}));</script>"
    html = f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Stratégie patrimoniale</title><style>{CSS}</style></head><body>{"".join(pages)}{fit}</body></html>'
    open(out, "w", encoding="utf-8").write(html)
    return out


if __name__ == "__main__":
    print(build())
