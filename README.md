# Support « Stratégie patrimoniale » — générateur

Dépôt **privé** : code uniquement, jamais de données client (dossier `clients/` ignoré par git).

## Utilisation
    python3 gen.py chemin/client.json --out dossier_sortie [--version AAAA-MM-JJ]

- Entrées : un JSON par client (modèle : `spec/client_exemple.json`).
- Calculs : exécutés par le JavaScript des simulateurs de Victor, tel quel, depuis le dépôt `victorkieny/site-internet`
  (`une-pierre-deux-coups.html`, `projection.html`) — cloné automatiquement si absent. Le modèle n'assemble que les résultats.
- Contrôles : entrées avant génération, PDF après (pages, mots interdits, autofinancement).
- Sorties : le PDF et le fichier compagnon `strategie-<slug>.txt` pour Prez-R2 (voir « Fichier compagnon »).
- Tests : `python3 tests/run_all.py` lance tous les `tests/test_*.py` et doit afficher `OK n/n` (seule référence : aucun nombre de tests n'est écrit ailleurs).

## Référence des champs du JSON
Source unique de ce que lit le générateur (état de `main` au 04/12/2026). Légende de la colonne « Contrôles » :
- **refus** : `gen.py` s'arrête avant tout rendu, avec un message lisible (`valider()`, ou `main()` quand c'est précisé) ;
- **avertissement** : `gen.py` affiche `  ! …` et continue ;
- **KeyError** : champ lu directement, sans message lisible : Python s'arrête avec une trace (à la validation ou à la préparation du modèle) ;
- **aucun** : accepté tel quel, jamais vérifié par `gen.py` (le contrôle éventuel est manuel, côté skill).

Aucun contrôle de type hors ceux indiqués : un montant écrit en texte (par exemple `av.initial`) provoque une erreur Python (`TypeError`), pas un message lisible. Un champ inconnu est ignoré sans avertissement (sauf `declare` et `hypotheses`).

### Client, rendez-vous, titre
| Champ | Type | Obligatoire / défaut | Contrôles de `gen.py` |
|---|---|---|---|
| `fictif` | booléen | défaut `false` | aucun. Vrai : pied de page « Maquette · données fictives » (exemples et tests uniquement) |
| `client.registre` | `"tu"`, `"vous"` ou `"couple"` | obligatoire | refus hors de ces trois valeurs ; `main()` refuse en plus tout autre registre que `"tu"` (les textes « vous » et « couple » n'existent pas) ; KeyError si absent |
| `client.prenoms` | liste de textes | obligatoire | refus si le nombre n'est pas 2 pour `"couple"`, 1 sinon ; KeyError si absent. Affichés joints par « et » |
| `client.nom` | texte | obligatoire | KeyError à la préparation si absent. Nom complet : en-tête de chaque page et nom du fichier PDF (les caractères `\ / : * ? " < > \|` sont remplacés par une espace) |
| `client.slug` | texte (minuscules, chiffres, tirets) | absent : dérivé de `client.nom` (voir « Fichier compagnon ») | refus si le format n'est pas respecté, ou si `client.nom` ne commence pas par `client.prenoms[0]` et que le champ est absent. N'apparaît pas dans le PDF |
| `rdv.date` | texte `AAAA-MM-JJ` | obligatoire | refus si le format n'est pas une date ISO ; KeyError si absent. Affichée « J mois AAAA » ; fixe aussi les mois et années des pièces demandées (page de mise en place) |
| `rdv.passe` | `"brouillon"` ou `"final"` | obligatoire | refus hors de ces deux valeurs, absent compris. Pied de page « Brouillon » en brouillon, vide en final |
| `a_terme` | liste de 1 à 3 textes | absent : pas de bloc `A_TERME` dans le fichier compagnon (avertissement) | refus si ce n'est pas une liste de 1 à 3 textes de 3 à 80 caractères (1 seul item accepté depuis le 18/12/2026, à la demande de Victor). Futures préconisations, au tutoiement : jamais dans le PDF, uniquement dans le fichier compagnon ; parcouru comme les autres textes (SONCAS, « crédit »). Test : `tests/test_compagnon.py` |
| `titre` | liste de 1 ou 2 textes | absent : « <Prénom> : ce que tu as, ce que tu veux, et comment y arriver. » | refus si ce n'est pas une liste de 1 ou 2 textes de 8 à 42 caractères (après suppression des espaces de bord). Au rendu, la taille se réduit si le titre déborde (plancher 26 px) |
| `sous_titre` | texte | absent : « Ce qui a été défini lors de notre rendez-vous du J mois AAAA, et ce que cela donne dans le temps. » | refus hors de 20 à 240 caractères (après suppression des espaces de bord). `&` et `<` sont échappés. Test : `tests/test_sous_titre.py` |

### Situation (pages 1 et 2)
| Champ | Type | Obligatoire / défaut | Contrôles de `gen.py` |
|---|---|---|---|
| `situation.precaution.montant` | nombre (€) | obligatoire | KeyError si absent ; aucun contrôle propre, mais entre dans le contrôle de `situation.composition` |
| `situation.precaution.label` | texte | facultatif | jamais affiché, jamais contrôlé |
| `situation.precaution.texte` | texte | absent : « Pour les imprévus, vacances et envies à court terme » | aucun. Remplace la phrase sous l'épargne de précaution (page 2) ; la carte de détail de la précaution commence par « X € restent disponibles. ». La page 2 n'indique jamais où la précaution est détenue |
| `situation.investir` | nombre (€) | obligatoire | KeyError si absent ; refus si différent de `av.initial + scpi.initial + per.initial + apport` (apport compté 0 sans financement retenu ; `av_existante` exclue) |
| `situation.composition` | liste de 1 à 8 `{libelle, montant}` | obligatoire | refus si absente ou vide, hors de 1 à 8 postes, ou si un poste n'a pas de `libelle` ou de `montant` > 0. Refus si le total est inférieur à précaution + investir (+ AV existante) ; avertissement non bloquant s'il est supérieur (patrimoine relevé ni en précaution ni à investir). L'ordre du tableau est l'ordre d'affichage ; aucun tri, aucun contrôle de l'ordre. Tests : `tests/test_controle_composition.py` |
| `situation.origine` | liste de `{libelle, montant}` | obligatoire | refus si absente ; total différent de `situation.investir` ; `libelle` absent de la composition ; montant supérieur au montant détenu. Exception : le poste global « Livrets bancaires » est accepté sans correspondance dans la composition, à condition que les postes de livret prélevés ne dépassent pas le total des livrets détenus. Un libellé est un livret s'il commence par « livret », « LDD », « LDDS » ou « LEP » |
| `situation.av_existante.detail` | liste de 1 à 4 `{libelle, montant}` | absent : pas d'AV existante | refus si présent mais hors de 1 à 4 contrats ou si un contrat n'a pas de `libelle` ou de `montant` > 0. Comptée dans l'épargne disponible (page 2, pochette « assurance-vie » avec le détail par contrat) et comme versement initial dans la projection (`model.simulate`), donc incluse dans l'effort réel cumulé ; sans versement nouveau en AV (`av.initial` et `av.mensuel` à 0), l'enveloppe disparaît des étapes, des légendes et des hypothèses de projection. Test : `tests/test_av_existante.py` |
| `objectifs` | liste de textes | obligatoire | KeyError à la préparation si absent. **Aucun contrôle du nombre ni du contenu** (1 à 4 objectifs et leur rédaction : règle de jugement du skill). Avertissement si un objectif contient « impôt 20AA » (écrire « impôt sur tes revenus AAAA »). Textes soumis aux contrôles SONCAS et « crédit » ; sans financement retenu, les mots de financement sont permis dans les objectifs (voir plus bas). Test : `tests/test_objectifs_emprunt.py` |

Page 1, provenance du versement initial (`situation.origine`) : si tous les postes sont des livrets, « prélevé sur tes livrets bancaires » (suivi des noms entre parenthèses s'ils sont nommés, jamais de montant par livret) ; sinon, noms seuls sans montants (décision du 03/12/2026). Tests : `tests/test_livrets_bancaires.py`, `tests/test_provenance_mixte.py`.

### Enveloppes (pages 2 à 6)
| Champ | Type | Obligatoire / défaut | Contrôles de `gen.py` |
|---|---|---|---|
| `av.initial`, `av.mensuel` | nombres (€) | obligatoires | KeyError si absents ; participent au contrôle de `situation.investir` (initial) |
| `av.role` | `"rentabiliser"` ou `"diversifier"` | absent : `"rentabiliser"` (texte historique) | refus hors de ces deux valeurs. Test : `tests/test_av_role.py` |
| `av.contrats` | liste de 2 ou 3 `{nom, initial, mensuel, role}` | absent : une seule assurance-vie (rendu historique) | affichage seulement (pages 2, 3 et « mise en place ») : `av.initial` et `av.mensuel` restent les sommes des contrats et portent les calculs (même hypothèse de rendement, projection identique). Refus : somme ≠ `av.initial`/`av.mensuel`, moins de 2 ou plus de 3 contrats, nom hors 3 à 24 caractères ou en double, `role` inconnu (par contrat, `"rentabiliser"` par défaut), `av.role` donné en plus, combinaison avec `situation.av_existante`, un financement retenu, `mise_en_place.deja_souscrit` ou `mise_en_place.signe` (page « mise en place » non prévue pour ces cas). Modèle : `spec/client_av_contrats_exemple.json`. Test : `tests/test_av_contrats.py` |
| `scpi.initial`, `scpi.mensuel` | nombres (€) | obligatoires | KeyError si absents. Leur somme > 0 définit la présence d'une SCPI en direct |
| `scpi.reinvestir_loyers` | `true`, `false` ou `"apres_autofinancement"` | obligatoire dès qu'il y a une SCPI en direct | refus s'il manque ou si la valeur est autre. `"apres_autofinancement"` : refus sans SCPI en direct ou sans financement retenu ; avertissement de `main()` si l'équilibre n'est jamais atteint pendant le financement (l'option est alors sans effet, comme `false`). `true` et `false` sont sans effet sans SCPI en direct. Tests : `tests/test_reinvestissement.py`, `tests/test_reinvest_apres.py` |
| `scpi.diversification_europe` | booléen | absent : `false` | `true` : page 3, la carte « SCPI en direct » ajoute une ligne « Diversifier ton patrimoine immobilier en investissant dans différents pays d’Europe. ». Refus si ce n'est pas un booléen. Sans effet sans SCPI en direct. Test : `tests/test_av_contrats.py` |
| `per.initial`, `per.mensuel` | nombres (€) | obligatoires | KeyError si absents. Leur somme > 0 définit la présence d'un PER |
| `per.annee_versement` | entier (année) | facultatif ; absent : textes historiques (« avant le 31/12 » en page 4 et sur la carte du PER de la page « mise en place », phrase « à mettre en place avant le 31 décembre pour compter dès tes impôts <année du rendez-vous> ») | avec la valeur AAAA : « Versement initial (en AAAA) » (page 4), « en AAAA » sur la carte du PER, phrase « le PER est à mettre en place en AAAA pour compter dans tes impôts AAAA+1 (revenus AAAA) ». Refus : sans PER, valeur non entière ou hors 2000 à 2100, année antérieure à celle du rendez-vous. Avertissement si `leviers.annee_impot` ≠ AAAA+1. Test : `tests/test_per_annee_versement.py` |
| `per.economie_annee1` | nombre (€) | facultatif ; absent : `(initial + 12 × mensuel) × leviers.tmi` | refus s'il dépasse `leviers.impot_annee` (aussi sur la valeur calculée) ; avertissement « approximation » quand il est absent avec un PER |

### Leviers
| Champ | Type | Obligatoire / défaut | Contrôles de `gen.py` |
|---|---|---|---|
| `leviers.tmi` | 0, 0,11, 0,30, 0,41 ou 0,45 | obligatoire avec un PER ; facultatif sans | refus hors du barème `TMI_VALIDES` (à vérifier chaque année), dès qu'il y a un PER ou que le champ est présent |
| `leviers.impot_annee` | nombre (€) | obligatoire avec un PER | refus s'il manque avec un PER ; pas de contrôle de type |
| `leviers.annee_impot` | entier | obligatoire avec un PER | refus s'il manque avec un PER, ou hors de 2000 à 2100 (booléen refusé). Année de paiement de l'impôt : le levier affiche « l'impôt que tu devrais payer en `annee_impot` sur tes revenus `annee_impot` − 1 ». Test : `tests/test_controle_annee_impot.py` |
| `leviers.capacite_mensualite` | nombre (€) | obligatoire avec un financement retenu | KeyError au rendu s'il manque ; aucun contrôle de valeur |

### Financement (page 6 et levier de la page 1)
| Champ | Type | Obligatoire / défaut | Contrôles de `gen.py` |
|---|---|---|---|
| `financement.retenu` | booléen | obligatoire | KeyError si absent. `false` : variante sans financement (pas de page 6, pas de levier, pas d'enveloppe « Démultiplicatrice »). Test : `tests/test_sans_financement.py` |
| `financement.emprunte` | nombre (€) | obligatoire si retenu | refus hors de 10 000 à 500 000 € (plage du simulateur) ; KeyError si absent |
| `financement.duree` | entier (années) | obligatoire si retenu | refus hors de 5 à 25 ans (plage du simulateur) ; KeyError si absent |
| `financement.taux` | nombre (0,06 pour 6 %) | obligatoire si retenu | refus hors de 3 % à 7,5 % (plage du simulateur) ; KeyError si absent |
| `financement.assurance` | nombre (0,0015 pour 0,15 %/an) | défaut 0,0 | aucun |
| `financement.apport` | nombre (€) | défaut 750 | refus si inférieur à `APPORT_MIN` (750 €) quand le financement est retenu, ou si ce n'est pas un nombre (booléen refusé). Ignoré sans financement. Test : `tests/test_controle_apport.py` |
| `financement.logement` | `"locataire"` ou `"heberge"` | défaut `"locataire"` | aucun : toute valeur autre que `"heberge"` vaut `"locataire"`. Lu aussi sans financement retenu : `"heberge"` change la ligne « Justificatif de domicile » de la page de mise en place |
| `financement.heberge_par` | texte | défaut « la personne qui t’héberge » | aucun. Utilisé avec `"heberge"` (justificatif de domicile et attestation d'hébergement) |
| `financement.pertinence` | objet `{revenus_stables, dossier_banque, negociation}` | défaut `{}` | aucun : clés lues comme booléens, autres clés ignorées. La carte « Pourquoi c'est pertinent pour toi » (page 6) n'apparaît que si au moins une clé est vraie |

Sans financement retenu, `emprunte`, `duree`, `taux`, `assurance`, `pertinence` et `leviers.capacite_mensualite` sont ignorés par le modèle, mais `gen.py` ne refuse pas leur présence ; seuls les mots de financement dans le PDF sont refusés (voir « Contrôles du PDF »).

### Page 5 et page « relais »
| Champ | Type | Obligatoire / défaut | Contrôles de `gen.py` |
|---|---|---|---|
| `horizons` | liste de 2 ou 3 entiers (années) | défaut `[10, 20, 30]` | refus si la liste n'a pas 2 ou 3 valeurs strictement croissantes. Avertissement avec un financement retenu si le dernier horizon est inférieur ou égal à `financement.duree` (proposer durée + 5 ans). Test : `tests/test_horizon_apres_financement.py` |
| `horizon_courbe` | entier (années) | absent : la courbe s'arrête au dernier horizon | refus si ce n'est pas un entier compris entre le dernier horizon et 50. Test : `tests/test_horizon_courbe.py` |
| `page_relais` | booléen | absent : page affichée si le financement est retenu, jamais sinon | refus si ce n'est pas un booléen, ou si `true` sans financement retenu. `false` retire la page. Test : `tests/test_page_relais.py` |

**Mise en page de la page « mise en place » (décision du 17/12/2026)** : quand le chemin se scinde en deux lignes (financement retenu, ou plusieurs contrats d'assurance-vie), l'écart entre les deux lignes est resserré (ligne basse à 150 px au lieu de 196) pour que le bloc « À savoir » ne soit plus collé au pied de page. Aucun champ nouveau ; rendu seulement.

### Page de mise en place (`mise_en_place`, `docs_fournis`)
| Champ | Type | Obligatoire / défaut | Contrôles de `gen.py` |
|---|---|---|---|
| `mise_en_place.masquer_page` | booléen | défaut `false` | refus si ce n'est pas un booléen. `true` retire la page (bloc « À savoir » au-dessus du bloc « Confidentiel » de la dernière page, onglet retiré, pieds `x/N` recalculés). Test : `tests/test_sans_mise_en_place.py` |
| `mise_en_place.signe` | liste parmi `"scpi"`, `"per"`, `"av"` | absent : comportement standard | refus si la liste est vide, a un doublon ou une autre valeur ; refus avec `deja_souscrit` (exclusifs) ou `masquer_page` (sans objet) ; refus si une enveloppe listée a des montants à 0 |
| `mise_en_place.etude_financement_faite` | booléen | défaut `false` | refus si ce n'est pas un booléen, si `true` sans financement retenu, ou avec `masquer_page`. `true` : « ✓ Réalisée » sous l'étape « Étude du financement » de la page « mise en place », l'introduction ajoute « Étude du financement réalisée » et la SCPI en financement rejoint les étapes restantes. Ne modifie pas la ligne « Mandat de recherche » (voir `docs_fournis`, clé `mandat`). Test : `tests/test_etude_financement_faite.py` |
| `mise_en_place.deja_souscrit` | objet `{montant, date}` (textes affichés tels quels) | absent : comportement standard | aucun. Lu seulement sans financement retenu : étape finale « Versements mensuels » sous laquelle `montant` (défaut « montants à définir ») et `date` sont affichés ; marque toutes les enveloppes « ✓ Signé » |
| `mise_en_place.mensuel_texte` | texte | absent : phrase par défaut sous « Versement mensuel » | aucun. Remplace la phrase de la page 1 ; en page 3, retire les « + 0 €/mois » |
| `docs_fournis` | liste de clés | défaut `[]` | aucun : clés reconnues `mandat`, `identite`, `rib`, `domicile`, `paie_dec`, `paie3`, `releves3`, `impots`, `hebergement`, `bail` (statut « Reçu » ; les autres lignes sont « À fournir », et la ligne « Mandat de recherche » d'un financement retenu est « À signer », ou « ✓ Signé » avec la clé `mandat`) ; toute autre clé est ignorée |

### Montants indiqués à l'audit (`declare`)
Objet **obligatoire** depuis le 20/12/2026 (tous les supports) : `gen.py` refuse un dossier sans `declare.initial` ou `declare.mensuel`. Ces plafonds s'affichent en page 1 (voir le paragraphe `declare` plus bas) et sont repris tels quels dans le fichier compagnon (voir « Fichier compagnon »).

| Champ | Type | Contrôles de `gen.py` |
|---|---|---|
| `declare.initial` | nombre > 0 (€), obligatoire | refus si absent, ou si le versement initial retenu (AV + SCPI + PER + apport) le dépasse |
| `declare.mensuel` | nombre > 0 (€), obligatoire | refus si absent ; refus par `main()` après préparation si le versement mensuel affiché (financement compris) le dépasse |
| `declare.source` | texte, facultatif | jamais affiché, jamais contrôlé |

`declare` doit être un objet, sans autre clé ; un montant doit être un nombre strictement positif (booléen refusé). Les 14 modèles de `spec/` portent un `declare` fictif (`source` = « fictif »). Test : `tests/test_declare.py`.

### Hypothèses (`hypotheses`)
À ne jamais renseigner : les valeurs sont fixes (`model.HYP_DEFAUT`), jamais surchargées par client. Les écrire à l'identique est accepté.

| Clé | Valeur fixe | Contrôles de `gen.py` |
|---|---|---|
| `taux_av_per` | 5,5 %/an | refus de toute autre valeur |
| `scpi_brut` | 5,5 %/an de loyers (SCPI en direct) | refus de toute autre valeur |
| `fiscalite_comptant` | 20 % (loyers de la SCPI en direct) | refus de toute autre valeur |
| `scpi_reval` | 0,5 %/an (revalorisation des parts) | refus de toute autre valeur |
| `loyers_taux_simu` | 5,5 %/an (SCPI en financement) | refus de toute autre valeur |

Refus aussi pour une clé inconnue, une valeur non numérique (booléen compris) ou un champ qui n'est pas un objet. Test : `tests/test_controle_hypotheses.py`.

## Fichier compagnon (`strategie-<slug>.txt`)
Contrat entre ce générateur (qui l'écrit) et le moteur de présentation Prez-R2 (qui le lit à la place de l'entretien de création). **Cette section est la seule description de la syntaxe et des règles de dérivation** ; Prez-R2 ne décrit que ce qu'il fait de chaque bloc et garde ses propres textes (bullets par défaut, variantes A/B, questions, seuil de la simulation assurance-vie, disponibilité des supports). Implémentation : `compagnon.py`, appelé par `gen.py` après chaque génération réussie (brouillon comme finale). Test : `tests/test_compagnon.py`.

- **Où** : à côté du PDF, dans `--out`, sous le nom `strategie-<slug>.txt`. Donnée client : jamais dans git (`out/*.txt` et `strategie-*.txt` sont ignorés), jamais dans Notion.
- **Syntaxe** : texte brut UTF-8, blocs séparés par une ligne vide, chaque bloc introduit par `CLE:`. Montants en espaces simples (pas d'insécables), tout montant mensuel suffixé `/mois`, arrondis du PDF.
- **Version du format** : `FORMAT: 2`. Tout changement de syntaxe ou de sens d'une valeur incrémente `compagnon.FORMAT` ; un lecteur qui ne connaît pas la valeur s'arrête au lieu de deviner. Historique : 2 (20/12/2026) = les deux « capacités » (`KPIS_CONSTAT`, `BUDGET_CLOTURE`) deviennent les plafonds `declare` au lieu des montants retenus, et `KPIS_CONSTAT` porte les valeurs brutes de la slide constat ; 1 = version initiale (17/12/2026).

| Clé | Contenu et règle de dérivation |
|---|---|
| `FORMAT`, `PASSE`, `VERSION` | numéro de format ; `rdv.passe` (`brouillon` ou `final`) ; date `AAAA-MM-JJ` de `--version`, la même que le nom et le pied de page du PDF. Un brouillon porte des montants provisoires |
| `CLIENT` | slug : nom de famille puis prénom, minuscules, sans accents, tirets (« Alex Martin » devient `martin-alex`). Le nom de famille est ce qui suit `client.prenoms[0]` dans `client.nom` ; sinon, ou pour forcer une forme, `client.slug` ; refus si indéterminé |
| `NOM_AFFICHE` | `client.nom` tel quel (avec accents) : la forme à afficher sur les slides |
| `TUTOIEMENT` | `oui` (seul registre supporté) |
| `KPIS_CONSTAT` | lignes `libellé \| valeur`, valeurs brutes de la slide constat (Prez-R2 en compose 3 ou 4 KPI) : épargne de précaution (`situation.precaution`) ; **épargne disponible** = précaution + épargne à investir (définition du 20/12/2026 : ignore PEA, PER et assurance-vie existante) ; épargne à investir (`situation.investir`) ; capacité d'épargne mensuelle = `declare.mensuel`, le plafond communiqué par le client à l'audit, et non le versement mensuel retenu (voir `EFFORT_EPARGNE_MENSUEL_TOTAL`) ; **si PER** (initial + mensuel > 0) et `leviers.impot_annee` : `Impôt sur le revenu <leviers.annee_impot − 1> \| <leviers.impot_annee>` (année des revenus, comme le levier du PDF) ; **si financement retenu** : `Capacité de financement \| <leviers.capacite_mensualite>/mois`. Les deux dernières lignes sont absentes quand elles ne s'appliquent pas |
| `SUPPORTS_EXISTANTS` | `situation.composition`, une ligne `- libellé \| montant` par poste, dans l'ordre du JSON |
| `OBJECTIFS` | `objectifs`, mot pour mot, même ordre |
| `EFFORT_EPARGNE_MENSUEL_TOTAL` | `model.montants_leviers(d)[1]` : versements mensuels AV + SCPI + PER, plus l'effort du financement quand il est retenu ; carte « Versement mensuel » de la page 1. Ce n'est ni l'« effort réel mensuel » de la page 4, ni `leviers.capacite_mensualite` |
| `PRECONISATIONS` | quatre lignes fixes, dans l'ordre PER, Assurance-vie, SCPI en direct, SCPI en financement, chacune `oui` ou `non` : `oui` si initial + mensuel > 0 (SCPI en financement : `financement.retenu`). Sous un `oui` : `bullets: défaut` (textes de Prez-R2) ; PER : en plus `  TMI: <leviers.tmi en %>` (absent si `leviers.tmi` l'est) et `  annee_versements_complementaires: <année de rdv.date + 1>`, que les bullets par défaut du PER citent ; SCPI en direct : en plus `3e bullet (variante A\|B)`, B si `scpi.reinvestir_loyers` vaut `true`, A sinon (`false` ou `"apres_autofinancement"`) ; assurance-vie avec `av.contrats` : un sous-bloc `  - <nom du contrat> : <phrase de rôle>` par contrat (phrases de `model.ROLES_AV`), sans `bullets: défaut`. Dernière ligne : `Déjà en place avant ce RDV` : `néant`, ou la liste `  - <enveloppe> : <initial> de versement initial ; <mensuel>/mois` des enveloppes de `mise_en_place.signe`, ou de toutes les enveloppes à montants non nuls avec `mise_en_place.deja_souscrit` (plus `  - versements mensuels : <montant> ; <date>` si `deja_souscrit.montant` est renseigné) |
| `BUDGET_CLOTURE` | une ligne : `Capacité d'épargne mensuelle : <declare.mensuel> ; Capacité d'investissement initial : <declare.initial>`. Plafonds communiqués par le client à l'audit, ceux de « Jusqu'à X € » en page 1 (décision du 20/12/2026) ; les montants retenus (`montants_leviers`) restent dans `EFFORT_EPARGNE_MENSUEL_TOTAL` et `PRECONISATIONS` |
| `A_TERME` | `a_terme`, un item par ligne `- ...`. Bloc omis si le champ est absent |

Pas de calcul propre au fichier : chaque montant vient de `model.montants_leviers` ou du JSON (`declare` pour les deux « capacités »), et le test vérifie que chaque montant du fichier figure dans le texte du PDF. Les assurance-vie mono-contrat ne transmettent pas `av.role` (Prez-R2 applique ses bullets par défaut).

## Dépendances
Python 3, Node 22, Playwright (Chromium via `/usr/bin/google-chrome`), poppler (`pdfinfo`, `pdftotext`), git.

## Limites connues
Registres « vous » et « couple » : refusés par `gen.py` (non encore réalisés).
Variante sans financement (`financement.retenu = false`) : réalisée, 7 pages (page 6 supprimée, pieds « x/7 »), aucun levier ni mot de financement ; 2 leviers (versement initial, mensuel) + l'impôt si PER ; 2 ou 3 enveloppes ; page « mise en place » avec une seule flèche vers la SCPI en direct. `gen.py` échoue si un mot de financement (financement, Démultiplicatrice, emprunt) subsiste dans le PDF en plus de ceux des objectifs du client : un objectif peut parler d'emprunt ou de financement quand c'est le projet d'achat du client (règle du 30/11/2026), jamais le reste du document (un échec signale un reliquat du levier hors objectifs, à corriger à la source). Test : `tests/test_objectifs_emprunt.py`. Exemples : `spec/client_sans_financement_exemple.json` (avec PER) et `spec/client_sans_financement_sans_per_exemple.json`, test : `tests/test_sans_financement.py`.
Variante sans PER (PER initial et mensuel à 0) : réalisée, 3 enveloppes, `leviers.tmi` et `leviers.impot_annee` facultatifs, `financement.logement = "heberge"` pour un client hébergé (attestation d'hébergement à la place du bail). Exemple : `spec/client_sans_per_exemple.json`, test : `tests/test_sans_per.py`. Page 4 (« effort réel ») : sans PER et avec peu de SCPI en direct au départ, elle perd son message (écart de quelques euros) : à arbitrer par Victor.
Option `mise_en_place.masquer_page: true` (facultative, absente = comportement inchangé) : retire la page « mise en place » (utile quand tout est déjà signé et les pièces reçues). Le bloc « À savoir » passe au-dessus du bloc « Confidentiel » de la dernière page, à la même largeur et dans la même colonne centrée ; l'onglet « Mise en place » disparaît de l'en-tête ; pieds « x/N » recalculés (7 pages sans financement, 6 avec l'option). Exemple : `spec/client_sans_mise_en_place_exemple.json`, test : `tests/test_sans_mise_en_place.py`. Le contenu retiré (frise des étapes, tableau des pièces à fournir) n'apparaît plus nulle part.

Option `mise_en_place.signe` (facultative, absente = comportement inchangé) : liste parmi `"scpi"`, `"per"`, `"av"` des enveloppes déjà signées au moment où le support est montré. La page « mise en place » affiche « ✓ Signé » sous ces seules enveloppes et l'introduction devient « Déjà signé : … Restent à faire : … » ; aucune étape finale (elle reste propre à `deja_souscrit`, qui marque toutes les enveloppes). Exclusif avec `deja_souscrit` et `masquer_page`. Exemple : `spec/client_signature_enveloppe_exemple.json`, test : `tests/test_signature_enveloppe.py`.

Page 4 (effort réel) : avec au moins une SCPI (en direct ou financée), graphique dans le temps (1er mois, 5, 10, 15 ans) ; PER seul, cascade du 1er mois sans « de plus en plus » (`spec/client_per_seul_exemple.json`) ; ni PER ni SCPI, la page n'existe pas (6 pages de base + financement + effort réel, pieds « x/N » recalculés ; `spec/client_av_seule_exemple.json`). Limite connue : un client sans SCPI voit encore « SCPI en direct » à 0 € sur les pages 2 et 3, la frise et les hypothèses, à traiter.

Réinvestissement des loyers de la SCPI en direct : `scpi.reinvestir_loyers` (true/false) est obligatoire dès qu'il y a une SCPI en direct (gen.py refuse sinon : poser la question à Victor avant chaque client, QCM). À true, le simulateur projection.html (`reinvestir`) donne le patrimoine, la SCPI et la « poche » (aucun loyer perçu) ; la page 4 montre une somme investie croissante pour un effort stable ; la SCPI en financement n'y figure pas et ne modifie pas l'effort affiché (décision du 26/11/2026 : l'effort est légèrement surestimé avec un financement, la baisse figure en page 6) (`spec/client_reinvest_exemple.json`). Le simulateur réinvestit une fois par an, les montants mensuels affichés en sont l'équivalent. La comparaison avec/sans financement (page 6) vient de une-pierre-deux-coups.html, qui ne réinvestit jamais les loyers : elle est inchangée.

Mode `scpi.reinvestir_loyers = "apres_autofinancement"` (exige un financement retenu et une SCPI en direct) : les loyers de la SCPI en direct sont perçus jusqu'à l'année N où ils couvrent, avec ceux de la SCPI financée, la mensualité du financement ; les versements suivants réinvestissent leurs propres loyers, le capital déjà constitué continuant de verser les siens. N et les deux poches viennent de l'option « Réinvestir les loyers après l'autofinancement » de une-pierre-deux-coups.html (`engine.run_direct_apres_equilibre`). Page 4 : segment « Loyers réinvestis » au-dessus du versement mensuel à partir de N ; N jamais atteint pendant le financement : l'option est sans effet (avertissement de gen.py). La comparaison avec/sans financement (page 6) est inchangée. Exemple : `spec/client_reinvest_apres_exemple.json`, test : `tests/test_reinvest_apres.py`. L'option du simulateur « Réinvestir les loyers une fois le financement terminé » n'est pas reprise (à décider).

## Polices
Bodoni Moda et Inter, embarquées dans `fonts/` (licence SIL Open Font License) pour que le rendu ne dépende pas des polices installées.

## Page 1 : situation initiale
`situation.composition` (obligatoire) : patrimoine actuel du client tel que relevé, un poste par ligne `{libelle, montant}` (1 à 8, dans l'ordre d'affichage, par exemple Livret A, LDD, PEA). `situation.origine` (obligatoire) : d'où vient l'épargne à investir, poste par poste (libellés identiques à la composition ; total = `situation.investir`). La page affiche la barre de composition avec, sous chaque poste, son nom et son montant (ni pourcentage ni précision de disponibilité), puis dans le levier « Versement initial » la provenance des fonds. Règle du 30/11/2026 : quand la provenance ne vient que de livrets (Livret A, LDD/LDDS, LEP, livret jeune), le levier affiche « prélevé sur tes livrets bancaires » (suivi des noms de livrets entre parenthèses s'ils sont nommés), sans montant par livret ; le poste global `{"libelle": "Livrets bancaires", "montant": …}` est accepté sans répartition (il doit rester inférieur ou égal au total des livrets de la composition). Une provenance mêlant livret et autre poste (PEA, compte courant) affiche les noms seuls, sans montants (décision du 03/12/2026). Page 2 : l'épargne de précaution n'indique jamais où elle est détenue (« X € restent disponibles. » ; `situation.precaution.label` devient facultatif et n'est plus affiché). `gen.py` refuse un dossier sans ces deux blocs : ils se demandent, ils ne se déduisent pas.

`av.role` (optionnel, page 3) : rôle de l'assurance-vie, choisi par Victor pour chaque client. `"rentabiliser"` (valeur par défaut si le champ est absent) : « Rentabiliser ton capital, tout en le gardant disponible. » ; `"diversifier"` : « Diversifier ton patrimoine financier, à travers des moteurs de performance décorrélés les uns des autres. » Autre valeur : refus de `gen.py`. Les anciens supports gardent leur texte.

`av.contrats` (optionnel, pages 2, 3 et « mise en place ») : client qui ouvre plusieurs contrats d'assurance-vie nouveaux (ex. moyen terme et long terme). Page 3 : une carte par contrat (pastille « Capitalisante », titre « Assurance-vie <nom> », montant, rôle propre) ; donut et tableau scindés par contrat ; page 2 : un nœud et une flèche par contrat (les deux contrats forment les fondations avec la SCPI) ; « mise en place » : le chemin se scinde en une étape de même rang par contrat (titre « Assurance-vie » puis « <nom> » à la ligne, montant et versement mensuel du contrat, rien dessous), validation et autres enveloppes à mi-hauteur. **Les calculs ne changent pas** : les contrats partagent la même hypothèse de rendement, deux allocations différentes n'ont donc aucun effet chiffré sur la projection (la différence est qualitative). Les anciens supports gardent leur rendu.

Page « Quand tes loyers prennent le relais » (affichée par défaut dès qu'un financement est retenu, décision du 03/12/2026 ; `page_relais: false` la retire ; jamais produite sans financement retenu, `page_relais: true` y est refusé) : après la page 6, elle compare année par année la mensualité du financement aux loyers perçus (SCPI en financement + SCPI en direct), avec l'année où ils la couvrent (N) : une colonne par année, aucune interpolation entre deux années (N est la première année couverte, jamais un mois). Au-dessus de chaque colonne précédant N, le montant de l'effort restant (€/mois, arrondi, couleur sable) ; plus de libellé « Effort X € » unique (décision du 17/12/2026, test : `tests/test_relais_effort_par_annee.py`). Les chiffres viennent de la jambe « SCPI en direct » de `une-pierre-deux-coups.html` (avec l'option « après autofinancement » si le dossier la retient) ; SCPI en direct réinvestie en totalité : seule la SCPI en financement compte. Avec financement, le document compte donc 9 pages par défaut (pieds « x/9 »), 8 avec `page_relais: false`. Quand les loyers ne couvrent jamais la mensualité (ex. financement sans SCPI en direct), la page reste affichée avec « Pas avant la fin ». Modèle : `spec/client_relais_exemple.json` ; test : `tests/test_page_relais.py`. « Loyers perçus à terme » après la fin du financement : à décider (fiscalité des loyers de la SCPI financée après remboursement, absente du simulateur).

Loyers après le financement (simulateur du site, commit 011804b, branche `pierre2coups-post-financement`) : une fois le prêt remboursé, les loyers de la SCPI financée sont imposés au taux effectif (20 %) et, en mode `"apres_autofinancement"`, la poche B perçoit ses loyers au lieu de les réinvestir (tous les loyers sont perçus). Le générateur passe `fiscaliserLoyersFinancesApresPret` et `percevoirLoyersApresFinancement` et refuse de tourner (message explicite) si le simulateur du site ne contient pas ces champs. Page 5 : « Revenu passif (loyers SCPI) » sous chaque barre (valeur du simulateur arrondie à 10 €, la même que les loyers soient perçus ou réinvestis ; la page est serrée avec un PER, à contrôler au rendu) ; avec financement, « Financement en cours » tant que le prêt n'est pas remboursé. Conséquences au recalage : effort réel cumulé à 30 ans plus haut (loyers financés imposés), couverture et loyers perçus recalculés ; mode `"apres_autofinancement"` : patrimoine plus bas (la poche B ne réinvestit plus après le prêt), loyers perçus plus hauts. Test : `tests/test_apres_financement.py`.

`declare` (optionnel, page 1) : montants communiqués par le client à l'audit, affichés sous les leviers « Versement initial » (« Jusqu'à X € ») et « Versement mensuel » (« Jusqu'à X €/mois »), dans le style du titre du levier (même police, graisse, taille, gris) mais en minuscules, seule la première lettre en capitale, collés à ce titre (au-dessus du montant, la carte ne grandit pas), sans autre texte : c'est une donnée du client, pas un levier proposé, donc pas le style blanc du « jusqu'à » de la carte « Capacité de financement » (décision du 03/12/2026). Depuis le 20/12/2026, `declare` est obligatoire (`initial` et `mensuel` requis, tout client en a donné à l'audit) ; `source` (texte, non affiché, pour la traçabilité) reste facultatif. Ces plafonds alimentent aussi le fichier compagnon. Contrôles : versement initial retenu ≤ `initial`, versement mensuel affiché (financement compris) ≤ `mensuel` ; une égalité est acceptée et la ligne s'affiche quand même. Exemple : `spec/client_declare_exemple.json`, test : `tests/test_declare.py`.

## Contrôles transversaux de `gen.py`
Les contrôles propres à un champ sont dans la référence ci-dessus. Restent ici ceux qui portent sur l'ensemble du JSON ou sur le PDF.

Entrées, avant tout rendu (`valider()`, testable sans PDF) : les refus sont tous listés avant l'arrêt (`ÉCHEC — corriger avant génération`), les avertissements s'affichent sans bloquer. Un test par point : `tests/test_controle_*.py`.
- Tous les textes du JSON susceptibles d'apparaître dans le PDF (hors `declare.source` et `situation.precaution.label`) sont parcourus : refus de « SONCAS » ; refus de « crédit » (exceptions : « opération de crédit » et « crédit d'impôt », depuis le 04/12/2026). Tests : `tests/test_controle_soncas.py`, `tests/test_controle_credit.py`.
- `main()` ajoute deux refus (registre autre que `"tu"` ; `declare.mensuel` dépassé, après préparation du modèle) et deux messages (avertissement si l'option `"apres_autofinancement"` est sans effet ; information sur l'année de bascule quand elle s'applique).

Sortie, après rendu (`controles_pdf` et `controles_texte`, ce dernier testable sans PDF) :
- Nombre de pages : 6 + 1 (financement retenu) + 1 (page « effort réel » présente) + 1 (page « relais ») − 1 (`mise_en_place.masquer_page`) ; tout autre nombre est refusé.
- Mots interdits, refusés où qu'ils soient dans le PDF : « nous », « socle », « scénario(s) », « indépendant », « Prodémial », « de ta poche », « SONCAS », « programm- » (glossaire : « versement mensuel »).
- Horizon écrit comme un âge (« estimé à N ans », « patrimoine à N ans ») : refusé, écrire « dans N ans ».
- « PER » dans le PDF d'un dossier sans PER : refusé.
- « crédit » (mêmes exceptions que ci-dessus) : refusé.
- Sans financement retenu : tout mot « financement », « Démultiplicatrice » ou « emprunt » en plus de ceux des objectifs est refusé ; un objectif peut en parler quand c'est le projet d'achat du client (règle du 30/11/2026), le reste du document jamais (un échec signale un reliquat du levier hors objectifs, à corriger à la source).
- Avertissements : financement de moins de 15 ans (la participation au financement disparaît avant l'horizon de 15 ans, page 4) ; autofinancement atteint avant le terme (page 6 à relire).

Vocabulaire : « Versements mensuels » (étape finale de la page de mise en place, et phrase d'introduction) remplace « versements programmés » côté client (test : `tests/test_versements_mensuels.py`). Provenance du versement initial mêlant livret et autre poste : noms seuls, sans montants (test : `tests/test_provenance_mixte.py`).
