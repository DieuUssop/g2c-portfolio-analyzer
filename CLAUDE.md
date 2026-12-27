# CLAUDE.md — Instructions pour Claude (et pour tout développeur qui reprend le projet)

Ce fichier est lu automatiquement par Claude Code quand il ouvre le projet. Il dit ce qu'est le
projet, comment il est organisé, les règles à respecter et comment le faire évoluer.
Les étudiants trouveront un guide plus détaillé dans `docs/REPRISE.md`.

**Contact** pour toute question ou tout problème : Kévin Brulé (équipe 2026-2027),
Kevin.brule2004@gmail.com. Si une question dépasse ce qui est écrit ici, propose à
l'utilisateur de lui écrire.

## Le projet en bref

Portfolio Tracker : application de suivi et d'analyse de portefeuille boursier (actions, ETF,
obligations, fonds), en Python + Streamlit, réalisée par un groupe de 4 étudiants du Master G2C
(Gestion d'actifs, Contrôle des risques et Conformité) de l'IAE Caen, Université de Caen
Normandie (2026-2027). Elle est destinée à tous les étudiants de l'IAE et doit être reprise et
améliorée par les promotions suivantes.

- Langue du projet : **français** (code, commentaires, documentation, messages). L'interface
  existe aussi en anglais (`src/traductions.py`).
- L'utilisateur importe ses relevés de courtier (PDF, CSV, Excel, photo), l'application calcule
  gain réel, risque, diversification, optimisation, et produit un rapport PDF.
- Distribution : installateurs Windows (.exe) et Mac (.dmg) fabriqués par GitHub Actions
  (`.github/workflows/installateurs.yml`, bouton « Run workflow »).

## Règles impératives

1. **Gratuit et local.** Pas d'IA en ligne, pas d'API payante, pas de service avec clé ou compte.
   Les sources de cours sont gratuites : Yahoo Finance (yfinance), puis BCE et Stooq en secours.
   L'annuaire des titres est fourni avec le logiciel (`assets/annuaire.csv.gz`).
2. **Données personnelles.** Ne jamais ajouter au dépôt un vrai relevé, un vrai avis d'opéré ou
   un fichier contenant un nom, une adresse, un numéro de compte ou un IBAN. Les tests utilisent
   des données FICTIVES (ex. compte `U0000000`) ou des textes anonymisés
   (`lecture_pdf.anonymiser`). Les relevés restent sur l'ordinateur de l'utilisateur.
3. **Ne jamais écraser `data/transactions.csv`** (portefeuille d'exemple utilisé par `main.py` et
   les tests). Ne jamais publier `data/comptes/` (comptes chiffrés), les caches, le journal des
   questions sans réponse ni les fichiers de diagnostic (voir `.gitignore`). La base
   `data/base/` est construite par `construire_base_titres.py` et `mettre_a_jour_titres.py` :
   ne pas la remplacer par une base de test.
4. **Jamais de valeur fausse en silence.** En cas de doute à l'import, ouvrir le formulaire
   « Compléter l'opération » ou afficher un avertissement plutôt que deviner.
5. **Tout doit passer les tests** : `python -m pytest` (734 tests au 27/12/2026). Toute
   correction ou fonctionnalité ajoute au moins un test.
6. **Pas de code en double** : une amélioration de lecture doit profiter à tous les chemins
   (PDF texte, PDF image, photo, CSV, Excel).

## Règle de mise à jour de la documentation (à chaque modification)

Quand tu modifies le projet, mets à jour dans le même commit :

- ce fichier `CLAUDE.md` : la carte des fichiers ci-dessous si un fichier est ajouté, renommé ou
  supprimé, et les règles si une décision change ;
- le manuel FR **et** EN (`docs/manuel/fr/` et `docs/manuel/en/`, mêmes fiches), puis
  `python exporter_manuel.py` pour régénérer Word et PDF ; les questions de test de l'assistant
  (`tests/questions_assistant.csv`, `_en.csv`) si une fiche est ajoutée ;
- `src/traductions.py` pour tout nouveau texte affiché ;
- le README (fonctionnalités, nombre de tests) et `docs/CHECKLIST_RENDU.md` ;
- `src/version.py` (`VERSION = "AAAA.MM.JJ"`) avant de publier une nouvelle version.

Le test `tests/test_documentation.py` échoue si un fichier Python du projet n'est pas décrit
ici ou si un chapitre du manuel n'existe que dans une langue.

## Commandes

```bash
python -m pip install -r requirements.txt        # dépendances (une fois)
python -m pip install -r requirements-ocr.txt    # facultatif : PDF image (OCR)
python -m pip install -r requirements-photos.txt # facultatif : photos
python -m streamlit run app.py                   # tableau de bord
python main.py                                   # analyse en ligne de commande
python -m pytest                                 # tous les tests
python -m pytest tests/test_classement.py -q     # un fichier de tests
python exporter_manuel.py                        # manuel Word + PDF
python mettre_a_jour_titres.py                   # listes officielles Euronext / Xetra -> base locale
python construire_base_titres.py --mise-a-jour   # derniers cours de la base hors connexion
python diagnostic_pdf.py relevé.pdf --anonyme    # ce que l'application lit dans un PDF
```

## Carte des fichiers

### Racine

| Fichier | Rôle |
|---|---|
| `app.py` | Tableau de bord Streamlit : barre latérale, choix du portefeuille, analyse, puis UNE page à la fois (`VUES`) |
| `main.py` | Analyse complète en ligne de commande (terminal, graphiques, rapport PDF) |
| `lanceur.py` | Ouvre le tableau de bord dans une fenêtre d'application (utilisé par l'installateur) ; `options_fenetre` : fenêtre agrandie sous Windows (le bouton Aide n'est plus caché par la barre des tâches) |
| `construire_annuaire.py` | Refait l'annuaire mondial des titres (`assets/annuaire.csv.gz`, 155 000 cotations) à partir de FinanceDatabase (licence MIT) ; une ou deux fois par an. Les codes ISIN dont le CUSIP désigne une obligation sont écartés |
| `construire_base_titres.py` | Remplit la base locale hors connexion (`data/base/`) : titres et cours depuis 2015 |
| `mettre_a_jour_titres.py` | Télécharge les listes officielles Euronext et Xetra vers `data/base/titres.csv` |
| `diagnostic_pdf.py` | Montre ce que l'application lit dans un PDF (option `--anonyme`) |
| `exporter_manuel.py` | Fabrique le manuel Word et PDF à partir de `docs/manuel/<langue>/*.md` |
| `generer_transactions.py`, `generer_portefeuille_mondial.py`, `generer_portefeuille_diversifie.py` | Portefeuilles d'exemple |
| `*.bat`, `fabriquer_installateur.ps1`, `installateur/` | Lancement sous Windows et fabrication des installateurs (Inno Setup, script Mac) |

### `src/` — calculs

| Fichier | Rôle |
|---|---|
| `portfolio.py` | Classe `Portfolio` : positions, PRU, plus-values, dividendes, valorisation quotidienne |
| `analyse.py` | `analyse_complete` : toute l'analyse en une fonction (utilisée par app, main, rapport) |
| `gain.py` | GAIN RÉEL : argent investi (maximum des apports nets), déjà récupéré, gain et pourcentage ; par période, par mois (`sur_periode`, `par_mois`) |
| `metrics.py` | Indicateurs de performance et de risque (TWR, TRI, volatilité, VaR, Sharpe…) |
| `market_data.py` | Cours de bourse (yfinance), caches, mode hors connexion ; taux manquant : croisement par le dollar (`_completer_par_le_dollar`), parités officielles (`PARITES_FIXES`) |
| `sources_secours.py` | Cours de secours BCE et Stooq si Yahoo ne répond pas |
| `devises.py` | Titres en devises : conversion, effet marché / effet change |
| `mouvements.py` | Ajout d'opérations, doublons, divisions et regroupements (`OPERATIONS_CONNUES`) |
| `optimisation.py` | Markowitz : frontière efficiente, Sharpe max, variance min |
| `simulation.py` | Projection Monte-Carlo |
| `stress.py` | Stress tests (crises historiques, chocs) |
| `attribution.py` | Attribution de Brinson-Fachler ; gain réel par classe et par secteur (`performance_par_groupe`) |
| `budget_risque.py` | Budget de risque, parité des risques |
| `backtest.py` | Backtest de stratégies de rééquilibrage |
| `fiscalite.py` | Éligibilité au PEA (le calcul d'impôt a été retiré le 27/12/2026) |
| `expositions.py` | Mesures en transparence (chaque ETF réparti selon son indice) : pays, secteurs, devises, taux, corrélations, blocs |
| `diversification.py` | Repères et zones de confort par profil (`SEUILS`), constats chiffrés en euros, prochain versement |
| `extensions.py` | Calcul groupé des analyses complémentaires |
| `consolidation.py` | Vue « Tous mes comptes » : portefeuilles réunis, espèces = somme des soldes de chaque compte |
| `dividendes.py` | Dividendes par année et estimation des 12 prochains mois (dernier an × quantité détenue) |
| `allocation.py` | Allocation cible par poche (classe et zone), répartition du prochain versement sans vente, `versement_necessaire` pour atteindre la cible |
| `simulation_achat.py` | Simulateur « Et si j'achetais… » : achat fictif, volatilité ex ante, constats avant / après ; `res_avec_achat` = simulation instantanée d'un titre déjà détenu |
| `livret_a.py` | Le même argent sur un Livret A (taux officiels depuis 2008, `TAUX_LIVRET_A` à compléter) et dans l'indice (`dans_indice`, `comparer_tout`) |
| `synthese.py` | Les trois phrases de « Ce qu'il faut retenir » (règles simples, sans IA ; gain réel comparé au même argent dans l'indice) |
| `actualites.py` | Articles (Yahoo Finance, Google Actualités RSS), fiche société, rendez-vous, variations du jour, cache `data/cache_actualites.json` |
| `surveillance.py` | Liste de surveillance (lignes détenues + sociétés suivies) et alertes de cours |
| `export_excel.py` | Bouton « Excel » : classeur Résumé, Positions, Performance mensuelle, Transactions, Dividendes, Diagnostic |
| `indices.py` | Indices de référence (dont composites 20/80, 60/40, 80/20) |
| `version.py` | Numéro de version (date) |
| `config.py` | Réglages du projet |

### `src/` — titres et classement

| Fichier | Rôle |
|---|---|
| `reconnaissance.py` | RECONNAÎTRE UN TITRE : `reconnaitre(saisie, nom, devise)` → un titre sûr, ou les titres possibles (`choix`) ; noms remplacés (`RENOMMES`, `ISIN_REMPLACES`), surnoms, successeurs ; `retenir` garde la réponse de l'utilisateur |
| `annuaire.py` | Annuaire mondial hors connexion (155 000 cotations d'actions et d'ETF, ADR et GDR compris) : ISIN, ticker ou nom → cotations, nom, pays, secteur ; noms abrégés, coupés ou sans accents |
| `cryptos.py` | Cryptoactifs : « BTC », « Bitcoin », « ETH/EUR » → symbole de Yahoo ; classe « Cryptoactifs » |
| `base_titres.py` | Base locale des titres (ISIN, ticker, nom, classement), mémoire des titres trouvés en ligne ou choisis par l'utilisateur (`memoire.csv`) |
| `base_officielle.py` | Lecture des listes officielles Euronext et Xetra |
| `classement.py` | Classe d'actifs, région, pays, secteur de chaque titre ; ETF PEA par swap |
| `places.py` | TABLE UNIQUE des places de cotation : suffixe Yahoo → devise, pays, région, préfixes ISIN ; sous-unités (pence, cents ZAc, agorot ILA) |
| `composition_etf.py` | Composition des indices et des ETF (pays, secteurs), libellés abrégés, ETF connus |

### `src/` — import des fichiers

| Fichier | Rôle |
|---|---|
| `import_fichier.py` | Import universel CSV / Excel / PDF : colonnes, tickers, places (`PLACES`), symboles de courtiers |
| `lecture_pdf.py` | Lecture des PDF : texte et tableaux, avis d'opéré par intitulés, anonymisation, modèles appris |
| `lecteur_avis.py` | Lecture UNIVERSELLE d'un avis d'opéré, sans règle par banque : lexique en neuf langues ou familles, puis arithmétique (quantité × cours = brut, brut ± frais = net) ; chaque lecture a ses `preuves` et ses `doutes`. `sur` n'est vrai que si le montant payé est établi (`total_sur`) : au moindre doute, l'utilisateur relit |
| `releves_courtiers.py` | Documents qui ont leur propre lecture : activité CSV d'Interactive Brokers ; relevés de compte DEGIRO (PDF, CSV, Excel) et Trade Republic, prouvés par le solde ; relevés de coupons (BoursoBank) ; avis de TTF (Fortuneo) ; règlement d'un versement |
| `ocr.py` | Reconnaissance de caractères pour les PDF image. Les utilisateurs ont **RapidOCR** (il colle les mots : « Montantnet:3260,75EUR », `lecteur_avis.preparer` les sépare) ; Tesseract n'est qu'un repli. Toute modification de la lecture se teste AVEC RapidOCR (`pip install -r requirements-ocr.txt`) : le 27/12/2026, 4 tests de photos passaient avec Tesseract et échouaient chez Kévin |
| `images.py` | Photos et captures d'écran (redressement OpenCV) |

### `src/` — interface Streamlit

| Fichier | Rôle |
|---|---|
| `navigation.py` | Les pages (`PAGES` : clé, titre, résumé, groupe, présente en mode Essentiel), le menu, l'adresse `?page=`, les réglages gardés d'une page à l'autre (`REGLAGES`) |
| `affichage.py` | Écrire à l'écran : `html`, `graphique`, `cadre` (encadré), `choisir` (choix à boutons qui garde toujours une option), `tableau_a_remplir` et `colonne_nombre` (TOUT tableau où l'utilisateur tape un nombre : une colonne « nombre » de Streamlit oublie « 12,50 » sans rien dire) |
| `interface.py`, `theme.py` | Briques HTML (cartes, barres, `tableau`, `chocs`, réglettes…) ; mode nuit (de base) et mode clair |
| `composants.py` | Blocs interactifs (courbes, barres, carte, calendrier, positions, opérations) : HTML, CSS et JavaScript écrits à la main dans `assets/composants/`, sans bibliothèque |
| `graphiques_interactifs.py`, `fond_de_carte.py` | Graphiques Plotly restants et couleurs de tous les graphiques ; contours des pays |
| `graphiques.py`, `rapport.py`, `lecture.py` | Graphiques matplotlib, rapport PDF, phrases de lecture des graphiques |
| `langues.py`, `traductions.py` | Français / anglais ; accord automatique des pluriels « (s) », « (x) » (`_accorder`), dates (`date`, `moment`) |
| `vues_ensemble.py`, `vues_positions.py`, `vues_transactions.py` | Pages « Vue d'ensemble », « Positions », « Transactions » |
| `vues_performance.py`, `vues_risque.py`, `vues_diversification.py` | Pages « Performance », « Risque », « Diversification » |
| `vues_projection.py`, `vues_optimisation.py`, `vues_analyses.py` | Pages « Projection », « Optimisation », « Analyses avancées » (six analyses, `ANALYSES`) |
| `vues_import.py`, `vues_mouvements.py`, `vues_pdf.py` | Assistant d'import, ajout d'opérations, formulaire « Compléter l'opération » |
| `vues_titres.py` | « Lequel est le vôtre ? » : liste des titres possibles et champ « Un autre titre » (`choisir`, `choisir_plusieurs`) ; carte « Quels sont ces titres ? » quand un fichier est compris sauf ses titres (`preciser`) |
| `vues_ligne.py` | Courbe d'une seule ligne (valeur, cours et PRU, comparaison à l'indice) : `portfolio.suivi_ligne`, page Performance |
| `vues_bienvenue.py` | Carte « Bienvenue », portefeuille d'exemple, « Ce qu'il faut retenir » |
| `vues_allocation.py` | Page « Allocation cible » et simulateur « Et si j'achetais… » |
| `vues_actualites.py` | Page « Actualités » (fil, liste de surveillance, alertes, fiche, agenda) et alertes atteintes en haut de la Vue d'ensemble |
| `vues_revenus.py` | Bloc « Dividendes et coupons » (Positions) ; `meme_argent` : le même argent dans l'indice et sur un Livret A |
| `vues_compte.py`, `comptes.py`, `coffre.py` | Comptes utilisateurs, chiffrement (PBKDF2 + AES) ; type de compte (PEA, CTO…), versions et journal des modifications, sauvegardes hebdomadaires |
| `manuel.py`, `vues_manuel.py` | Manuel et assistant « Poser une question » (hors connexion, sans IA générative) |
| `signalement.py`, `vues_signalement.py` | « Signaler un problème » : diagnostic anonymisé (`CONTACT` = adresse du responsable) |

Retirés le 27/12/2026, à supprimer s'ils sont encore là : `src/vues_conseil.py`, `src/vues_gestion.py` et
`src/vues_expositions.py` (repris par `vues_analyses.py` et `vues_diversification.py`).

### Autres dossiers

- `tests/` : tests pytest ; `tests/donnees/` (avis fictifs, textes anonymisés, banc Portfolio
  Performance sous licence EPL-1.0 avec son README d'attribution).
- `docs/` : guides par thème, manuel FR/EN, `REPRISE.md`, `CHECKLIST_RENDU.md`.
- `assets/` : CSS (`style.css` : variables du mode nuit en tête), blocs interactifs (`composants/`), annuaire des titres (`annuaire.csv.gz`), contours des pays (`pays.geojson.gz`, Natural Earth), logo (`logo.svg`, `logo.png`, `favicon.png`, `icone.ico` pour l'installateur). `static/polices/` : police DM Sans (un seul woff2 variable, licence OFL), servie par Streamlit (`enableStaticServing`) pour marcher hors connexion. `data/` : portefeuille d'exemple, référentiel, base locale.

## Pièges connus

- **pandas 3 + pyarrow** (installé chez les utilisateurs) : les colonnes de texte sont au format
  Arrow ; ne pas additionner une colonne texte et une colonne `object` avec `+` (faire la
  concaténation élément par élément).
- **Streamlit** : chaque widget doit avoir une clé unique (un même bouton affiché à deux endroits
  a besoin de deux clés). Le CSS de `assets/style.css` vise des `data-testid` qui peuvent changer
  avec les versions de Streamlit : vérifier le rendu réel.
- **Tests hors ligne** : les tests ne doivent pas dépendre d'Internet ;
  `PORTFOLIO_SANS_SECOURS=1` coupe les sources de secours.
- **Regroupements d'actions** : Yahoo ne les signale pas toujours (ORPEA, Casino, Atos) ;
  les ajouter à `mouvements.OPERATIONS_CONNUES` avec la source officielle.
- **ETF PEA par swap** : l'exposition est celle de l'indice suivi (ex. S&P 500), pas celle du
  panier d'actions européennes détenu ; ne jamais alerter « hors Europe » pour ces ETF.
- Le pays d'un ETF n'est jamais déduit de sa place de cotation.
- **Espèces** : les types `VERSEMENT`, `RETRAIT`, `FRAIS` (ticker `ESPECES`, montant dans `prix`, quantité 0)
  ne sont pas des titres : `Portfolio` les range dans `self.especes`, à part de `self.transactions`.
  Tout code qui parcourt les tickers d'un fichier brut doit ignorer `ESPECES`. Les frais de compte
  diminuent le gain (flux d'apport sans valeur dans `historique`) ; le solde espèces n'est connu que
  si le fichier contient des versements (`Portfolio.solde_especes()` renvoie sinon `None`).
- **Un titre n'est jamais choisi en silence** (`reconnaissance.py`). Un code ou un nom qui désigne plusieurs titres se départage dans
  cet ordre : libellé du fichier, devise, bourse écrite, prix du jour ; s'il reste un doute, l'écran demande (`vues_titres.py`) et
  la réponse est retenue pour ce code (et ce libellé, cette devise). Tout écran qui reçoit un titre passe par `reconnaitre`
  et montre les `choix` au lieu d'une erreur. Un libellé vague (« Vente », « Stock », « Santé » : `vague`) ne départage rien. Action
  ou certificat de New York (ADR) : demandé, un ADR peut valoir plusieurs actions. Société absorbée (`SUCCESSEURS`) : toujours demandé.
  Une grande société change de nom ou de symbole : compléter `RENOMMES` ou `ISIN_REMPLACES`, avec un cas dans `tests/test_reconnaissance.py`.
- **Titres saisis par leur ISIN** : `import_fichier.tickers_depuis_isin` les convertit en tickers Yahoo
  (sinon nom = ISIN et classement deviné) ; `analyse.analyse_complete` le refait par sécurité et
  `vues_transactions.reparer_isin` réécrit le fichier du portefeuille. Pour un ISIN français (ou un ETF
  IE / LU), la cotation de Paris est préférée (`import_fichier._place_preferee`).
- **Solde saisi** : type `SOLDE` (ticker `ESPECES`, montant dans `prix`) = solde disponible saisi au
  crayon de la case « Solde espèces », point de départ du calcul (`portfolio.cumul_especes`) ; une seule ligne (`mouvements.avec_solde_saisi`).
  `mouvements.controler_solde` bloque un ajout qui ferait passer les espèces sous 0 € (0 € permis), sauf si
  l'historique était déjà négatif.
- **ETF dont l'indice est inconnu** : région `classement.A_PRECISER` (« À préciser (ETF) »), jamais « Monde »
  deviné ; l'utilisateur corrige avec « Corriger » (« Titres à vérifier », `base_titres.corriger` →
  `data/base/corrections.csv`, prioritaire via `analyse.charger_fiches`).
- **Zones de confort** (`diversification.SEUILS`) : elles dépendent du profil ; un pays ou un secteur peut aussi peser son
  poids mondial plus une tolérance (un ETF monde n'est pas un défaut). Les constats décrivent et chiffrent (somme à
  investir ailleurs ou à déplacer) ; ils ne disent jamais quel titre acheter ou vendre.
- **Même titre sur deux places** : deux tickers du même code ISIN (Shopify à New York et à Toronto) ne font qu'une ligne
  (`reconnaissance.cotations_a_reunir`, `devises.ramener_a_une_cotation` : prix convertis au taux du jour) ; `mouvements` cherche
  les doublons et les ventes non détenues par titre, pas par ticker. Cboe Europe (« .XC ») : `import_fichier.regrouper_cotations`
  ramène la place secondaire (`SUFFIXES_SECONDAIRES`) sur la principale si les cours concordent.
- **Vue « Tous mes comptes »** : lecture seule (`cible["type"] == "consolide"`) ; les versements, retraits et soldes
  saisis sont retirés du fichier réuni (un SOLDE remettrait à zéro les autres comptes) et le solde total est la
  somme des soldes de chaque compte (`consolidation.especes_totales`).
- **Versions d'un portefeuille** : `comptes.Session.enregistrer` garde toujours la version remplacée
  (`VERSIONS_MAX`) et note le journal ; un changement de mot de passe rechiffre TOUS les fichiers `.enc` du compte,
  sauvegardes comprises. Les sauvegardes ne contiennent pas les versions d'annulation.
- **Nouvelle page** : l'ajouter à `navigation.PAGES` (le dernier champ dit si elle existe en mode Essentiel) et à `VUES`
  dans `app.py`. Une seule page est calculée à la fois ; ses réglages à garder vont dans `navigation.REGLAGES`
  (Streamlit oublie un champ dès qu'il n'est plus affiché) et leurs valeurs de départ dans `st.session_state`.
- **Pas d'affichage dans une fonction `@st.cache_data`** (Streamlit refuse : « a streamlit element is called on some
  layout block created outside the function »). L'analyse principale est donc gardée en mémoire par
  `analyse.analyse_memorisee` (et non `@st.cache_data`), ce qui permet la barre de progression ; vider avec
  `analyse.oublier_resultats()` en même temps que `st.cache_data.clear()`.
- **Mode nuit et Streamlit récent** : les listes, cases, boutons segmentés et menus sont des composants
  react-aria (`.react-aria-ComboBox`, `stSelectboxVirtualDropdown`, `button[data-variant="segmented_control"]`
  avec `aria-checked`, `stPopoverButton`, `kind="secondary"`) : `theme.CSS_NUIT` les vise ; vérifier le rendu réel.
- **Pourcentages dans les tableaux** : le format `"percent"` de `st.column_config.NumberColumn`
  (`langues.pct_colonne`) attend une FRACTION (0,153 → 15,3 %) : ne pas multiplier par 100 avant.
- **Fragments** (`@st.fragment`) : allocation cible, simulateur, courbe d'une ligne et « Trouver un titre » se
  recalculent seuls ; un fragment ne doit pas écrire ailleurs que dans son propre bloc.
- **Un seul gain affiché : le gain réel** (`gain.py`, 27/12/2026), en euros et en pourcentage de l'argent investi, partout
  le même (Vue d'ensemble, calendrier, années, classes et secteurs, rapport). Le TWR ne sert qu'aux « Mesures de gérant »
  (page Performance) et à l'attribution, qui le disent à l'écran.
- **Blocs interactifs** (`composants.py`) : chacun est une page dans une iframe. Ne jamais y écrire un nom venu d'un fichier
  avec `innerHTML` (toujours `textContent`) ; pas de stockage navigateur ; textes déjà traduits par Python.
- **Versions de Streamlit** : l'application a été ouverte, page par page, avec les versions 1.50 à 1.69 (27/12/2026). Avant
  d'utiliser un paramètre récent, vérifier qu'il existe dans toutes (`composants.CADRE`, `affichage.TOUTE_LA_LARGEUR` montrent
  comment s'adapter) ; ne pas mettre d'antislash dans une f-string (refusé par Python 3.11).
- **Choix à boutons** : utiliser `affichage.choisir`, jamais `st.segmented_control` seul (un second clic retire le choix).
- **Tableaux** : `interface.tableau` (HTML) pour tout ce qui se lit ; `st.dataframe` et `st.data_editor` sont réservés au
  tableau complet des positions et à la saisie.
- **Choc du dollar** (`stress.scenarios_hypothetiques`) : la part en dollars est mesurée à travers les ETF, comme sur la page
  Diversification, pas d'après la devise de cotation.
- **PEA** : « P » juste après l'émetteur d'un ETF français abrégé veut dire « PEA » (`classement._PEA_ABREGE`), mais pas dans
  « J.P. Morgan ».
- **Keyence (6861.T)** : la division par 5 de 2024 est déjà appliquée dans `data/transactions_diversifie.csv`
  (quantités × 5, prix ÷ 5), pour ne pas afficher de division en attente.
- **Places de cotation** : une nouvelle place s'ajoute UNIQUEMENT dans `places.PLACES_COTATION` (devise, pays,
  région, préfixe ISIN) ; `tests/test_places.py` échoue si un suffixe de `import_fichier.SUFFIXES_YAHOO` ou un code
  de `import_fichier.PLACES` n'y figure pas. Johannesburg (ZAc) et Tel-Aviv (ILA) cotent en centièmes, comme Londres.
  Casablanca, Tunis, Lima ou Lagos ne sont pas sur Yahoo Finance : le titre se suit au prix de l'opération.
- **Week-ends** : un cryptoactif cote tous les jours ; Riyad, Doha ou Le Caire, le dimanche. `analyse.jours_de_bourse` ne garde que du
  lundi au vendredi (plus le tout dernier jour connu) : avec les samedis et dimanches, la volatilité annualisée sur 252 jours serait
  sous-estimée pour tout le portefeuille (13 % affichés au lieu de 16 % avec un seul euro de bitcoin).
- **Prix minuscules** (action de Jakarta à 0,003 €, 0,00012345 bitcoin) : `interface.decimales_prix` en Python, `prix` et `precision`
  dans `commun.js` ; jamais « 0,00 € ».
- **Portefeuille ouvert hier** : ce qui ne se calcule pas encore s'écrit « — » (`pct`, `nombre`, `euros` de `interface.py` et
  `rapport.py`), jamais « nan » ; la page Risque attend 20 jours de cotation (`synthese.JOURS_MIN`). `tests/test_pages.py`
  ouvre chaque page avec un portefeuille d'un jour.
- **Zone d'envoi** (`app.py`, clé `fichiers_envoyes`) : son libellé ne change pas tant qu'un fichier est là. Pour Streamlit, un
  champ dont le texte change est un autre champ : passer en anglais effaçait le fichier envoyé.
- **Actualités** : rien n'est téléchargé à l'ouverture (bouton « Mettre à jour ») ; seuls titre, source, date et lien
  sont affichés (droits d'auteur) ; tests avec des réponses fictives (`lire_yahoo`, `lire_texte`).
- **Refontes visuelles (21 et 22/12/2026), règles gardées par `tests/test_refonte.py`** : 3 graisses de police (400,
  500, 600), aucun texte sous 12 px (0,75 rem), animations sur `transform` / `opacity` seulement (100, 150, 200 ou
  300 ms, rien si « réduire les animations »), une seule couleur d'action (`--primaire`), vert et rouge réservés aux
  gains et pertes, l'or seulement sur le logo, l'avatar et « Ce qu'il faut retenir », pas d'intitulés en MAJUSCULES
  ni de méta-textes séparés par « · » dans les sous-titres, boutons commençant par un verbe, répartition de plus de
  4 parts en barres triées (`interface.barres_parts`), anneau seulement de 2 à 4.
- **Thème** : le thème de BASE de Streamlit est la nuit (`.streamlit/config.toml`, `base = "dark"`). Le mode clair
  est la surcharge (`theme.CSS_CLAIR` : variables + composants Streamlit ; tableaux de saisie inversés par filtre CSS).
  Graphiques dessinés en couleurs claires puis convertis en nuit (`theme.REMPLACEMENTS_NUIT`, `theme.couleur` pour
  les légendes HTML). `theme.nuit()` relit la session dans un fragment relancé seul. Encadrés : `affichage.cadre(nom)` (clé CSS
  `st-key-cadre_…`). Boutons qui effacent : dans un conteneur dont la clé commence par `danger` (rouge).
- **Vitesse (22/12/2026, `tests/test_vitesse.py`)** : hors connexion, `market_data.internet_disponible` (test d'une
  seconde, gardé une minute ; toujours vrai derrière un proxy) envoie directement au cache, sans attendre Yahoo ni
  la pause avant un nouvel essai (premier affichage : 48 s → 3 s). Import : `classer_type` en cache et un motif
  compilé par type, profil des colonnes calculé une fois par valeur distincte (analyse d'un relevé : 7,8 s → 1,9 s).
  Changer de période, survoler, trier ou filtrer se fait dans le navigateur, sans relancer Python.
- **Livret A** : compléter `livret_a.TAUX_LIVRET_A` à chaque changement de taux (1er février, 1er août).
- **Mac, fenêtre du logiciel** : Chrome / Edge / Brave sont lancés avec un profil PROPRE au logiciel
  (`lanceur.dossier_profil_mac`, `--user-data-dir`) : avec le profil habituel, macOS refuse l'accès
  (« SingletonLock: Operation not permitted ») et rien ne s'ouvrait. Si le navigateur s'arrête aussitôt,
  `lanceur.ouvrir` se rabat sur le navigateur par défaut (Safari).
- **Mac** : `installateur/compatibilite_mac.py` (lancé par `fabriquer_mac.sh`) remplace les bibliothèques
  compilées pour un macOS > 12 ; l'application doit s'ouvrir sur macOS 12 et plus (puces Apple).
