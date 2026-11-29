# Support « Stratégie patrimoniale » — générateur

Dépôt **privé** : code uniquement, jamais de données client (dossier `clients/` ignoré par git).

## Utilisation
    python3 gen.py chemin/client.json --out dossier_sortie [--version AAAA-MM-JJ]

- Entrées : un JSON par client (modèle : `spec/client_exemple.json`).
- Calculs : exécutés par le JavaScript des simulateurs de Victor, tel quel, depuis le dépôt `victorkieny/site-internet`
  (`une-pierre-deux-coups.html`, `projection.html`) — cloné automatiquement si absent. Le modèle n'assemble que les résultats.
- Contrôles : entrées avant génération, PDF après (pages, mots interdits, autofinancement).
- Tests : `python3 tests/run_all.py` lance tous les `tests/test_*.py` et doit afficher `OK n/n` (seule référence : aucun nombre de tests n'est écrit ailleurs).

## Dépendances
Python 3, Node 22, Playwright (Chromium via `/usr/bin/google-chrome`), poppler (`pdfinfo`, `pdftotext`), git.

## Limites connues
Registres « vous » et « couple » : refusés par `gen.py` (non encore réalisés).
Variante sans financement (`financement.retenu = false`) : réalisée, 7 pages (page 6 supprimée, pieds « x/7 »), aucun levier ni mot de financement ; 2 leviers (versement initial, mensuel) + l'impôt si PER ; 2 ou 3 enveloppes ; page « mise en place » avec une seule flèche vers la SCPI en direct. `gen.py` échoue si un mot de financement subsiste dans le PDF (objectif du client à reformuler). Exemples : `spec/client_sans_financement_exemple.json` (avec PER) et `spec/client_sans_financement_sans_per_exemple.json`, test : `tests/test_sans_financement.py`.
Variante sans PER (PER initial et mensuel à 0) : réalisée, 3 enveloppes, `leviers.tmi` et `leviers.impot_annee` facultatifs, `financement.logement = "heberge"` pour un client hébergé (attestation d'hébergement à la place du bail). Exemple : `spec/client_sans_per_exemple.json`, test : `tests/test_sans_per.py`. Page 4 (« effort réel ») : sans PER et avec peu de SCPI en direct au départ, elle perd son message (écart de quelques euros) : à arbitrer par Victor.
Page 4 (effort réel) : avec au moins une SCPI (en direct ou financée), graphique dans le temps (1er mois, 5, 10, 15 ans) ; PER seul, cascade du 1er mois sans « de plus en plus » (`spec/client_per_seul_exemple.json`) ; ni PER ni SCPI, la page n'existe pas (6 pages de base + financement + effort réel, pieds « x/N » recalculés ; `spec/client_av_seule_exemple.json`). Limite connue : un client sans SCPI voit encore « SCPI en direct » à 0 € sur les pages 2 et 3, la frise et les hypothèses, à traiter.

Réinvestissement des loyers de la SCPI en direct : `scpi.reinvestir_loyers` (true/false) est obligatoire dès qu'il y a une SCPI en direct (gen.py refuse sinon : poser la question à Victor avant chaque client, QCM). À true, le simulateur projection.html (`reinvestir`) donne le patrimoine, la SCPI et la « poche » (aucun loyer perçu) ; la page 4 montre une somme investie croissante pour un effort stable (`spec/client_reinvest_exemple.json`). Le simulateur réinvestit une fois par an, les montants mensuels affichés en sont l'équivalent. La comparaison avec/sans financement (page 6) vient de une-pierre-deux-coups.html, qui ne réinvestit jamais les loyers : elle est inchangée.

Mode `scpi.reinvestir_loyers = "apres_autofinancement"` (exige un financement retenu et une SCPI en direct) : les loyers de la SCPI en direct sont perçus jusqu'à l'année N où ils couvrent, avec ceux de la SCPI financée, la mensualité du financement ; les versements suivants réinvestissent leurs propres loyers, le capital déjà constitué continuant de verser les siens. N et les deux poches viennent de l'option « Réinvestir les loyers après l'autofinancement » de une-pierre-deux-coups.html (`engine.run_direct_apres_equilibre`). Page 4 : segment « Loyers réinvestis » au-dessus du versement mensuel à partir de N ; N jamais atteint pendant le financement : l'option est sans effet (avertissement de gen.py). La comparaison avec/sans financement (page 6) est inchangée. Exemple : `spec/client_reinvest_apres_exemple.json`, test : `tests/test_reinvest_apres.py`. L'option du simulateur « Réinvestir les loyers une fois le financement terminé » n'est pas reprise (à décider).

## Polices
Bodoni Moda et Inter, embarquées dans `fonts/` (licence SIL Open Font License) pour que le rendu ne dépende pas des polices installées.

## Page 1 : situation initiale
`situation.composition` (obligatoire) : patrimoine actuel du client tel que relevé, un poste par ligne `{libelle, montant}` (1 à 8, dans l'ordre d'affichage, par exemple Livret A, LDD, PEA). `situation.origine` (obligatoire) : d'où vient l'épargne à investir, poste par poste (libellés identiques à la composition ; total = `situation.investir`). La page affiche la barre de composition avec, sous chaque poste, son nom et son montant (ni pourcentage ni précision de disponibilité), puis dans le levier « Versement initial » la provenance des fonds. `gen.py` refuse un dossier sans ces deux blocs : ils se demandent, ils ne se déduisent pas.

Page optionnelle « Quand tes loyers prennent le relais » (champ `page_relais: true`, financement retenu obligatoire, absente par défaut) : après la page 6, elle compare année par année la mensualité du financement aux loyers perçus (SCPI en financement + SCPI en direct), avec l'année où ils la couvrent (N). Les chiffres viennent de la jambe « SCPI en direct » de `une-pierre-deux-coups.html` (avec l'option « après autofinancement » si le dossier la retient) ; SCPI en direct réinvestie en totalité : seule la SCPI en financement compte. Le document passe à 9 pages (pieds « x/9 »). Modèle : `spec/client_relais_exemple.json` ; test : `tests/test_page_relais.py`. « Loyers perçus à terme » après la fin du financement : à décider (fiscalité des loyers de la SCPI financée après remboursement, absente du simulateur).

Loyers après le financement (simulateur du site, commit 011804b, branche `pierre2coups-post-financement`) : une fois le prêt remboursé, les loyers de la SCPI financée sont imposés au taux effectif (20 %) et, en mode `"apres_autofinancement"`, la poche B perçoit ses loyers au lieu de les réinvestir (tous les loyers sont perçus). Le générateur passe `fiscaliserLoyersFinancesApresPret` et `percevoirLoyersApresFinancement` et refuse de tourner (message explicite) si le simulateur du site ne contient pas ces champs. Page 5 : « Revenu passif (loyers SCPI) » sous chaque barre ; avec financement, « Financement en cours » tant que le prêt n'est pas remboursé. Conséquences au recalage : effort réel cumulé à 30 ans plus haut (loyers financés imposés), couverture et loyers perçus recalculés ; mode `"apres_autofinancement"` : patrimoine plus bas (la poche B ne réinvestit plus après le prêt), loyers perçus plus hauts. Test : `tests/test_apres_financement.py`.
