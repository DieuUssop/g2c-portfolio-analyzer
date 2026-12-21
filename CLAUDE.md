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
  performance, risque, expositions, fiscalité, optimisation, et produit un rapport PDF.
- Distribution : installateurs Windows (.exe) et Mac (.dmg) fabriqués par GitHub Actions
  (`.github/workflows/installateurs.yml`, bouton « Run workflow »).

## Règles impératives

1. **Gratuit et local.** Pas d'IA en ligne, pas d'API payante, pas de service avec clé ou compte.
   Les sources de cours sont gratuites : Yahoo Finance (yfinance), puis BCE et Stooq en secours.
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
5. **Tout doit passer les tests** : `python -m pytest` (391 tests au 22/12/2026). Toute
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
| `app.py` | Tableau de bord Streamlit : barre latérale, 4 espaces, aiguillage vers les vues |
| `main.py` | Analyse complète en ligne de commande (terminal, graphiques, rapport PDF) |
| `lanceur.py` | Ouvre le tableau de bord dans une fenêtre d'application (utilisé par l'installateur) ; `options_fenetre` : fenêtre agrandie sous Windows (le bouton Aide n'est plus caché par la barre des tâches) |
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
| `metrics.py` | Indicateurs de performance et de risque (TWR, TRI, volatilité, VaR, Sharpe…) |
| `market_data.py` | Cours de bourse (yfinance), caches, mode hors connexion |
| `sources_secours.py` | Cours de secours BCE et Stooq si Yahoo ne répond pas |
| `devises.py` | Titres en devises : conversion, effet marché / effet change |
| `mouvements.py` | Ajout d'opérations, doublons, divisions et regroupements (`OPERATIONS_CONNUES`) |
| `optimisation.py` | Markowitz : frontière efficiente, Sharpe max, variance min |
| `simulation.py` | Projection Monte-Carlo |
| `stress.py` | Stress tests (crises historiques, chocs) |
| `attribution.py` | Attribution de Brinson-Fachler, performance par classe et secteur |
| `budget_risque.py` | Budget de risque, parité des risques |
| `backtest.py` | Backtest de stratégies de rééquilibrage |
| `fiscalite.py` | Fiscalité CTO / PEA / assurance-vie, taux légaux et personnalisés |
| `expositions.py` | Diagnostic d'exposition (pays, secteurs, devises, concentration) |
| `extensions.py` | Calcul groupé des analyses complémentaires |
| `consolidation.py` | Vue « Tous mes comptes » : portefeuilles réunis, espèces = somme des soldes de chaque compte |
| `dividendes.py` | Dividendes par année et estimation des 12 prochains mois (dernier an × quantité détenue) |
| `allocation.py` | Allocation cible par poche (classe et zone), répartition du prochain versement sans vente, `versement_necessaire` pour atteindre la cible |
| `simulation_achat.py` | Simulateur « Et si j'achetais… » : achat fictif, volatilité ex ante, constats avant / après ; `res_avec_achat` = simulation instantanée d'un titre déjà détenu |
| `livret_a.py` | Le même argent sur un Livret A (taux officiels depuis 2008, `TAUX_LIVRET_A` à compléter) et dans l'indice (`dans_indice`, `comparer_tout`) |
| `synthese.py` | Les trois phrases de « Ce qu'il faut retenir » (règles simples, sans IA ; performance réelle comparée au même argent dans l'indice) |
| `actualites.py` | Articles (Yahoo Finance, Google Actualités RSS), fiche société, rendez-vous, variations du jour, cache `data/cache_actualites.json` |
| `surveillance.py` | Liste de surveillance (lignes détenues + sociétés suivies) et alertes de cours |
| `export_excel.py` | Bouton « Excel » : classeur Résumé, Positions, Performance mensuelle, Transactions, Dividendes, Diagnostic |
| `indices.py` | Indices de référence (dont composites 20/80, 60/40, 80/20) |
| `version.py` | Numéro de version (date) |
| `config.py` | Réglages du projet |

### `src/` — titres et classement

| Fichier | Rôle |
|---|---|
| `base_titres.py` | Base locale des titres (ISIN, ticker, nom, classement), mémoire des titres reconnus |
| `base_officielle.py` | Lecture des listes officielles Euronext et Xetra |
| `classement.py` | Classe d'actifs, région, pays, secteur de chaque titre ; ETF PEA par swap |
| `places.py` | TABLE UNIQUE des places de cotation : suffixe Yahoo → devise, pays, région, préfixes ISIN ; sous-unités (pence, cents ZAc, agorot ILA) |
| `composition_etf.py` | Composition des indices et des ETF (pays, secteurs), libellés abrégés, ETF connus |

### `src/` — import des fichiers

| Fichier | Rôle |
|---|---|
| `import_fichier.py` | Import universel CSV / Excel / PDF : colonnes, tickers, places (`PLACES`), symboles de courtiers |
| `lecture_pdf.py` | Lecture des avis d'opéré PDF par leur contenu, anonymisation, modèles appris |
| `releves_courtiers.py` | Relevé d'activité CSV d'Interactive Brokers (plusieurs tableaux) |
| `ocr.py` | Reconnaissance de caractères (RapidOCR ou Tesseract) pour les PDF image |
| `images.py` | Photos et captures d'écran (redressement OpenCV) |

### `src/` — interface Streamlit

| Fichier | Rôle |
|---|---|
| `interface.py`, `theme.py`, `graphiques_interactifs.py`, `fond_de_carte.py` | Briques visuelles (dont `heros` : le grand bloc valeur / coût d'achat / gain, `sous_ligne`), mode clair / nuit, graphiques Plotly, carte du monde |
| `graphiques.py`, `rapport.py`, `lecture.py` | Graphiques matplotlib, rapport PDF, phrases de lecture des graphiques |
| `langues.py`, `traductions.py` | Français / anglais |
| `vues_conseil.py`, `vues_gestion.py`, `vues_expositions.py`, `vues_transactions.py` | Espaces et onglets du tableau de bord |
| `vues_import.py`, `vues_mouvements.py`, `vues_pdf.py` | Assistant d'import, ajout d'opérations, formulaire « Compléter l'opération » |
| `vues_ligne.py` | Courbe d'une seule ligne (valeur, cours et PRU, comparaison à l'indice) : `portfolio.suivi_ligne` ; Vue d'ensemble et Performance (`bloc` est un `st.fragment`) |
| `vues_bienvenue.py` | Carte « Bienvenue », bandeau d'exemple, « Ce qu'il faut retenir », mode Essentiel / Expert |
| `vues_allocation.py` | Onglet « Allocation cible » et simulateur « Et si j'achetais… » |
| `vues_actualites.py` | Onglet « Actualités » (fil, liste de surveillance, alertes, fiche, agenda) et bandeau des alertes en haut de page |
| `vues_revenus.py` | Encadrés « Dividendes et coupons » (Positions) et « Le même argent ailleurs » (indice et Livret A, Performance) ; `meme_argent` |
| `vues_compte.py`, `comptes.py`, `coffre.py` | Comptes utilisateurs, chiffrement (PBKDF2 + AES) ; type de compte (PEA, CTO…), versions et journal des modifications, sauvegardes hebdomadaires |
| `manuel.py`, `vues_manuel.py` | Manuel et assistant « Poser une question » (hors connexion, sans IA générative) |
| `signalement.py`, `vues_signalement.py` | « Signaler un problème » : diagnostic anonymisé (`CONTACT` = adresse du responsable) |

### Autres dossiers

- `tests/` : tests pytest ; `tests/donnees/` (avis fictifs, textes anonymisés, banc Portfolio
  Performance sous licence EPL-1.0 avec son README d'attribution).
- `docs/` : guides par thème, manuel FR/EN, `REPRISE.md`, `CHECKLIST_RENDU.md`.
- `assets/` : CSS (`style.css`, réécrit le 22/12/2026 : variables du mode nuit en tête), logo (`logo.svg`, `logo.png`, `favicon.png`, `icone.ico` pour l'installateur). `static/polices/` : police DM Sans (un seul woff2 variable, licence OFL), servie par Streamlit (`enableStaticServing`) pour marcher hors connexion. `data/` : portefeuille d'exemple, référentiel, base locale.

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
- **Titres saisis par leur ISIN** : `import_fichier.tickers_depuis_isin` les convertit en tickers Yahoo
  (sinon nom = ISIN et classement deviné) ; `analyse.analyse_complete` le refait par sécurité et
  `vues_transactions.reparer_isin` réécrit le fichier du portefeuille. Pour un ISIN français (ou un ETF
  IE / LU), la cotation de Paris est préférée (`import_fichier._place_preferee`).
- **Solde saisi** : type `SOLDE` (ticker `ESPECES`, montant dans `prix`) = solde disponible saisi au
  crayon, point de départ du calcul (`portfolio.cumul_especes`) ; une seule ligne (`mouvements.avec_solde_saisi`).
  `mouvements.controler_solde` bloque un ajout qui ferait passer les espèces sous 0 € (0 € permis), sauf si
  l'historique était déjà négatif.
- **ETF dont l'indice est inconnu** : région `classement.A_PRECISER` (« À préciser (ETF) »), jamais « Monde »
  deviné ; l'utilisateur corrige au crayon (« Titres à vérifier », `base_titres.corriger` →
  `data/base/corrections.csv`, prioritaire via `analyse.charger_fiches`).
- **Seuils du diagnostic** (`expositions.SEUILS`) : pays, secteurs, défensifs et doublons dépendent aussi
  du profil ; un même fait n'est signalé qu'une fois (biais domestique / surpondération de la France).
- **Même titre sur deux places** (Paris et Cboe Europe « .XC ») : `import_fichier.regrouper_cotations` ramène
  la place secondaire (`SUFFIXES_SECONDAIRES`) sur la principale si les cours concordent (analyse).
- **Vue « Tous mes comptes »** : lecture seule (`cible["type"] == "consolide"`) ; les versements, retraits et soldes
  saisis sont retirés du fichier réuni (un SOLDE remettrait à zéro les autres comptes) et le solde total est la
  somme des soldes de chaque compte (`consolidation.especes_totales`).
- **Versions d'un portefeuille** : `comptes.Session.enregistrer` garde toujours la version remplacée
  (`VERSIONS_MAX`) et note le journal ; un changement de mot de passe rechiffre TOUS les fichiers `.enc` du compte,
  sauvegardes comprises. Les sauvegardes ne contiennent pas les versions d'annulation.
- **Mode Essentiel / Expert** : `vues_bienvenue.ONGLETS_ESSENTIELS` ; un nouvel onglet s'ajoute à
  `TOUS_LES_ONGLETS` dans `app.py` (bloc `if "Nom" in onglets:`).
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
- **Plus de TWR à l'écran** (revue du 23/11/2026) : on affiche le rendement réel (gain ÷ coût d'achat des titres),
  le TRI et l'écart en euros avec le même argent dans l'indice ; le TWR ne sert plus qu'aux courbes et aux
  rendements annuels (« performance des titres »).
- **Keyence (6861.T)** : la division par 5 de 2024 est déjà appliquée dans `data/transactions_diversifie.csv`
  (quantités × 5, prix ÷ 5), pour ne pas afficher de division en attente.
- **Places de cotation** : une nouvelle place s'ajoute UNIQUEMENT dans `places.PLACES_COTATION` (devise, pays,
  région, préfixe ISIN) ; `tests/test_places.py` échoue si un suffixe de `import_fichier.SUFFIXES_YAHOO` ou un code
  de `import_fichier.PLACES` n'y figure pas. Johannesburg (ZAc) et Tel-Aviv (ILA) cotent en centièmes, comme Londres.
- **Actualités** : rien n'est téléchargé à l'ouverture (bouton « Mettre à jour ») ; seuls titre, source, date et lien
  sont affichés (droits d'auteur) ; tests avec des réponses fictives (`lire_yahoo`, `lire_texte`).
- **Refontes visuelles (21 et 22/12/2026), règles gardées par `tests/test_refonte.py`** : 3 graisses de police (400,
  500, 600), aucun texte sous 12 px (0,75 rem), animations sur `transform` / `opacity` seulement (100, 150, 200 ou
  300 ms, rien si « réduire les animations »), une seule couleur d'action (`--primaire`), vert et rouge réservés aux
  gains et pertes, l'or seulement sur le logo, l'avatar et « Ce qu'il faut retenir », pas d'intitulés en MAJUSCULES
  ni de méta-textes séparés par « · » dans les sous-titres, boutons commençant par un verbe, répartition de plus de
  4 parts en barres triées (`interface.barres_parts`), anneau seulement de 2 à 4.
- **Thème** : le thème de BASE de Streamlit est la nuit (`.streamlit/config.toml`, `base = "dark"`). Le mode clair
  est la surcharge (`theme.CSS_CLAIR` : variables + composants Streamlit ; tableaux inversés par filtre CSS).
  Graphiques dessinés en couleurs claires puis convertis en nuit (`theme.REMPLACEMENTS_NUIT`, `theme.couleur` pour
  les légendes HTML). `theme.nuit()` relit la session dans un fragment relancé seul. Streamlit ne marque pas les
  encadrés `st.container(border=True)` : leur fond L1 vient d'un sélecteur `:has(... .section)` (commencer
  l'encadré par `ui.titre_section`). Onglets : sélecteurs `[data-baseweb="tab"]` (anciens) ET `[data-testid="stTab"]`.
- **Vitesse (22/12/2026, `tests/test_vitesse.py`)** : hors connexion, `market_data.internet_disponible` (test d'une
  seconde, gardé une minute ; toujours vrai derrière un proxy) envoie directement au cache, sans attendre Yahoo ni
  la pause avant un nouvel essai (premier affichage : 48 s → 3 s). Import : `classer_type` en cache et un motif
  compilé par type, profil des colonnes calculé une fois par valeur distincte (analyse d'un relevé : 7,8 s → 1,9 s).
  Le haut de page (`courbe_heros`) est un fragment : changer de période ne recalcule que lui (0,4 s).
- **Livret A** : compléter `livret_a.TAUX_LIVRET_A` à chaque changement de taux (1er février, 1er août).
- **Mac, fenêtre du logiciel** : Chrome / Edge / Brave sont lancés avec un profil PROPRE au logiciel
  (`lanceur.dossier_profil_mac`, `--user-data-dir`) : avec le profil habituel, macOS refuse l'accès
  (« SingletonLock: Operation not permitted ») et rien ne s'ouvrait. Si le navigateur s'arrête aussitôt,
  `lanceur.ouvrir` se rabat sur le navigateur par défaut (Safari).
- **Mac** : `installateur/compatibilite_mac.py` (lancé par `fabriquer_mac.sh`) remplace les bibliothèques
  compilées pour un macOS > 12 ; l'application doit s'ouvrir sur macOS 12 et plus (puces Apple).
