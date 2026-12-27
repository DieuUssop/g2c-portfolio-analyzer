# Portfolio Tracker — Outil de suivi et d'analyse de portefeuille

Projet réalisé dans le cadre du Master G2C (Gestion d'actifs, Contrôle des risques et Conformité) · IAE Caen, Université de Caen Normandie · Année universitaire 2026-2027
Destiné à tous les étudiants de l'IAE Caen (et à leurs enseignants), pas seulement au Master G2C.


Le logiciel lit l'historique des opérations d'un portefeuille (relevés et avis d'opéré de n'importe
quel courtier, fichier CSV ou Excel, photo), le valorise aux cours de marché et répond à cinq
questions : combien ai-je gagné, où est mon argent, est-il bien réparti, combien puis-je perdre, et
que faire du prochain versement ? Tout se passe sur l'ordinateur : rien n'est envoyé en ligne, hormis
la demande des cours de bourse.

## Fonctionnalités

| Domaine | Ce que fait le logiciel |
|---|---|
| **Gain réel** | Ce que l'investisseur a vraiment gagné, en euros et en pourcentage de l'argent qu'il a mis, le même chiffre partout : depuis le début, sur la période choisie, mois par mois, année par année, par titre, par classe d'actifs et par secteur |
| **Lecture des documents** | Avis d'opéré de n'importe quelle banque lus par leur contenu, sans règle par banque : vocabulaire en neuf langues ou familles de langues, puis vérification par le calcul (quantité × cours = brut, brut ± frais = net). Relevés de compte DEGIRO et Trade Republic, relevés de coupons, taxe sur les transactions ; relevés PDF, exports CSV et Excel sans modèle imposé, PDF scannés, photos et captures d'écran (reconnaissance de caractères). Au moindre doute, un formulaire pré-rempli s'ouvre : rien n'est enregistré en silence. Voir docs/GUIDE_IMPORT.md |
| **Titres** | Annuaire mondial de 155 000 cotations d'actions et d'ETF fourni avec le logiciel (certificats ADR et GDR compris), sur une soixantaine de bourses avec leur devise ; un titre se trouve par son ticker, son code ISIN, son nom (même abrégé par la banque) ou son code Bloomberg, Google ou Reuters. Si un code désigne plusieurs titres, le logiciel propose la liste au lieu de deviner, puis retient la réponse. Bitcoin, Ether et une quarantaine d'autres cryptoactifs ; titres non cotés suivis à un prix saisi |
| **Positions** | Liste triable avec la courbe de chaque titre, PRU, plus-value, poids ; titres vendus, dividendes reçus et attendus, effet du change séparé de l'effet des marchés |
| **Performance** | Le même argent placé dans l'indice ou sur un Livret A, aux mêmes dates ; calendrier des gains ; opérations posées sous la courbe ; mesures de gérant (bêta, alpha de Jensen, tracking error, ratio d'information) |
| **Diversification** | Chaque ETF réparti selon l'indice qu'il suit : carte du monde, pays, secteurs, monnaies ; repères comparés à une zone de confort et au marché mondial, avec la somme qu'il faudrait pour y revenir ; répartition du prochain versement ; corrélations. Voir docs/GUIDE_EXPOSITIONS.md |
| **Risque** | VaR historique, loi normale et Cornish-Fisher, CVaR, Sharpe, Sortino, distribution des rendements, cent jours de bourse du pire au meilleur |
| **Décider** | Allocation cible et simulateur « Et si j'achetais… », projection de Monte-Carlo, optimisation de Markowitz |
| **Analyses avancées** | Cinq crises rejouées et chocs hypothétiques, attribution de Brinson-Fachler, budget de risque et parité des risques, comparaison de stratégies, éligibilité au PEA |
| **Actualités** | Articles sur les sociétés détenues ou suivies (titre et lien seulement), liste de surveillance, alertes de cours vérifiées à l'ouverture, agenda des résultats et des dividendes |
| **Comptes** | Portefeuilles chiffrés avec le mot de passe (PBKDF2 et AES), plusieurs comptes réunis dans « Tous mes comptes », journal des modifications, annulations successives, sauvegardes hebdomadaires |
| **Exports** | Rapport PDF, classeur Excel, opérations en CSV |
| **Hors connexion** | Base locale de plusieurs milliers de titres avec leurs cours depuis 2015 : voir docs/GUIDE_HORS_CONNEXION.md |
| **Aide** | Manuel de 13 chapitres (écran, Word et PDF) et assistant hors connexion, sans IA générative, depuis toutes les pages |
| **Affichage** | Français et anglais, mode nuit (par défaut) et mode clair, pages essentielles ou toutes les pages |
| **Fiabilité** | 734 tests automatiques ; le gain est calculé par deux méthodes indépendantes |

## Reprendre le projet (promotions suivantes)

Le projet est conçu pour être repris et amélioré d'année en année :

- `docs/REPRISE.md` : installer, comprendre le code, ajouter une fonctionnalité, publier une version ;
- `CLAUDE.md` : carte des fichiers, règles et commandes, lue automatiquement par Claude Code
  (aussi utile à un développeur humain). Un test vérifie que chaque fichier Python y est décrit.

Questions ou problèmes : Kévin Brulé, **Kevin.brule2004@gmail.com**.

## Démarrage rapide

**Pour les utilisateurs** : installer `Installer_Portfolio_Tracker.exe` (aucun Python nécessaire,
fonctionne hors connexion) — voir docs/GUIDE_INSTALLATEUR.md. Pour le fabriquer : double-cliquer sur
`fabriquer_installateur.bat`.

**Sous Windows**, double-cliquer sur :

- `lancer_tableau_de_bord.bat` : ouvre le tableau de bord dans le navigateur ;
- `lancer_analyse.bat` : analyse complète dans le terminal, graphiques et rapport PDF ;
- `construire_base.bat` : construit (≈ 1 h la première fois) ou met à jour la base locale de titres, pour travailler hors connexion.
- `mettre_a_jour_titres.bat` : ajoute à la base les listes officielles Euronext et Xetra (milliers d'ETF et d'actions, quelques minutes ; dans l'application installée : menu Démarrer → « Mettre à jour la base des titres »).

**En ligne de commande** (depuis le dossier du projet) :

```bash
python -m pip install -r requirements.txt           # une seule fois
python -m pip install -r requirements-ocr.txt       # facultatif : lire les PDF « image » (OCR)
python -m pip install -r requirements-photos.txt    # facultatif : clic sur les 4 coins d'une photo, photos HEIC
python -m streamlit run app.py                      # tableau de bord web
python main.py                                      # analyse de data/transactions.csv
python main.py data/transactions_mondial.csv        # analyse d'un autre portefeuille
python construire_annuaire.py                       # refait l'annuaire mondial des titres (une ou deux fois par an)
python generer_portefeuille_mondial.py              # crée le fonds actions monde (69 titres)
python generer_portefeuille_diversifie.py           # crée le portefeuille diversifié (50 lignes, depuis 2017)
python construire_base_titres.py                    # base locale hors connexion (≈ 1 h, une fois)
python construire_base_titres.py --mise-a-jour      # ajoute les derniers cours (quelques minutes)
python mettre_a_jour_titres.py                      # listes officielles Euronext et Xetra (quelques minutes)
python -m pytest                                    # lance les 734 tests
```

Python 3.11 ou plus récent est nécessaire, ainsi qu'une connexion Internet pour l'installation.
Une fois la base locale construite, l'application fonctionne entièrement hors connexion.

## Format du fichier de transactions

Fichier CSV, une ligne par opération :

```
date,type,ticker,nom,quantite,prix,frais
2024-01-15,ACHAT,CW8.PA,Amundi MSCI World,10,420.00,2.50
2024-05-22,DIVIDENDE,AI.PA,Air Liquide,0,26.40,0.00
2024-09-18,VENTE,TTE.PA,TotalEnergies,10,60.00,2.00
```

| Colonne | Signification |
|---|---|
| `date` | AAAA-MM-JJ (un jour non ouvré est rattaché au jour de bourse suivant) |
| `type` | `ACHAT`, `VENTE` ou `DIVIDENDE` |
| `ticker` | code Yahoo Finance (`MC.PA` pour LVMH à Paris, `AAPL` pour Apple, `ULVR.L` pour Unilever à Londres) |
| `quantite` | nombre de titres (0 pour un dividende) |
| `prix` | prix unitaire, ou montant total pour un dividende, **dans la devise de cotation** du titre (pence pour Londres) |
| `frais` | frais de courtage, **en euros** |

Le fichier `data/referentiel.csv` associe à chaque ticker sa région, son secteur et son pays
(répartitions affichées dans le tableau de bord et le rapport).

## Architecture

```
            app.py (tableau de bord)      main.py (terminal)      rapport.py (PDF)
                         \                     |                     /
                          +---------  src/analyse.py  --------------+
                                            |
      portfolio.py · gain.py · market_data.py · devises.py · metrics.py · expositions.py · diversification.py
```

Les modules de calcul ne dépendent ni de la source des données ni de l'affichage : ils sont
testés isolément. `app.py` et `main.py` ne font qu'**afficher** les résultats de `analyse.py`.

```
portfolio_tracker/
├── app.py                  # tableau de bord web (Streamlit) : une page affichée à la fois
├── main.py                 # version en ligne de commande et rapport PDF
├── src/
│   ├── analyse.py          # enchaînement complet de l'analyse
│   ├── portfolio.py        # opérations, PRU, plus-values, historique jour par jour
│   ├── gain.py             # gain réel, sur toute la durée ou par période
│   ├── lecteur_avis.py     # lecture universelle d'un avis d'opéré
│   ├── import_fichier.py   # lecture libre des fichiers CSV, Excel, PDF
│   ├── reconnaissance.py   # ticker, ISIN ou nom → le titre, ou la liste des titres possibles
│   ├── annuaire.py · cryptos.py · places.py   # annuaire mondial, cryptoactifs, bourses et devises
│   ├── expositions.py · diversification.py    # répartition réelle, repères, prochain versement
│   ├── metrics.py · stress.py · attribution.py · budget_risque.py · backtest.py
│   ├── navigation.py · vues_*.py              # le menu et une vue par page
│   ├── composants.py · interface.py · theme.py # ce qui se voit
│   └── ...                 # la carte complète est dans CLAUDE.md
├── assets/                 # feuille de style, blocs interactifs, annuaire, contours des pays, logo
├── data/                   # portefeuilles d'exemple, référentiel, base locale de cours
├── installateur/           # fabrication des versions Windows et Mac
├── tests/                  # tests automatiques (pytest)
└── docs/                   # guides ; docs/manuel/ : le manuel (français, anglais, Word, PDF)
```

## Tests

```bash
python -m pytest
```

Chaque formule est vérifiée sur un cas dont le résultat se calcule à la main : PRU avec frais,
rendement en présence d'apports, TWR indépendant des flux, TRI d'un placement simple, drawdown,
VaR, solution analytique de Markowitz à deux titres, médiane théorique du mouvement brownien
géométrique, conversion des devises, propriété d'Euler des contributions au risque, égalité des
effets de Brinson avec l'écart de performance, etc. Chaque page du tableau de bord est aussi ouverte
sur un marché simulé, en français et en anglais, en mode clair et en mode nuit. Un test croise deux méthodes indépendantes de calcul
du gain total (ligne par ligne et jour par jour).

## Choix méthodologiques

- **PRU** : moyenne pondérée des prix d'achat, **frais d'achat inclus**. Une vente ne modifie pas le PRU.
- **Plus-value réalisée** : `quantité vendue × (prix de vente − PRU) − frais de vente`.
- **Valorisation** : dernier cours de clôture **non ajusté** (le cours réellement affiché en bourse).
- **Plus-value latente** : `quantité × (cours − PRU)`, hors frais de vente éventuels.
- **Gain réel** : valeur + argent déjà récupéré − argent investi, où l'argent investi est le plus d'argent sorti de la poche de l'investisseur à un moment donné. Il est égal aux plus-values latentes + réalisées + dividendes, frais déduits ; son pourcentage est rapporté à l'argent investi. Sur une période : variation de la valeur − argent ajouté.
- **Historique** : chaque transaction est rattachée au premier jour de bourse suivant (ou égal à) sa date. Quantités cumulées × cours de clôture non ajustés = valeur quotidienne.
- **Flux** : un achat est un apport (+ montant + frais) ; une vente (− montant net de frais) et un dividende (− montant) sont des retraits. `gain = valeur − apports nets cumulés`.
- **Pourquoi des cours non ajustés ?** Les dividendes sont déjà comptés comme des flux. Utiliser des cours « ajustés des dividendes » les compterait deux fois.
- **Contrôle de cohérence** : le gain du dernier jour de l'historique est égal au gain calculé position par position (test automatique).
- **Rendement quotidien** : `r(t) = (valeur(t) − flux(t)) / valeur(t−1) − 1`. Les flux sont supposés faits au cours du jour, donc en fin de journée. Le premier jour : `valeur / flux − 1`.
- **TWR** : produit des `(1 + r)` − 1 ; mesure la qualité des choix de placement, indépendamment des apports (norme GIPS).
- **TRI** : taux annuel qui annule la valeur actuelle nette des flux (achats < 0, ventes et dividendes > 0, valeur finale > 0). Il est résolu par dichotomie.
- **Annualisation** : rendement `(1 + R)^(365 / jours) − 1` ; volatilité `σ quotidien × √252`.
- **Max drawdown** : calculé sur l'indice base 100 (TWR), et non sur la valeur, pour ne pas confondre un retrait avec une perte.
- **Indice de référence** : ETF Amundi MSCI World capitalisant (CW8.PA), pour comparer à dividendes réinvestis. Il est modifiable dans `src/config.py`.
- **Taux sans risque** : 2,50 % par an (facilité de dépôt de la BCE au 16/09/2026). Simplification : taux constant sur toute la période.
- **Sharpe / Sortino** : moyenne des rendements excédentaires × 252, divisée par l'écart-type (Sharpe) ou la semi-déviation (Sortino) × √252.
- **Bêta / alpha** : `β = cov(rp, rb) / var(rb)` ; alpha de Jensen annualisé `= [moy(rp − rf) − β · moy(rb − rf)] × 252`.
- **VaR 95 % à 1 jour** : historique (5e percentile) et paramétrique gaussienne (`μ + z·σ`, z = −1,645). La CVaR est la perte moyenne au-delà de la VaR historique.
- **Markowitz** : μ = moyenne des rendements quotidiens × 252, Σ = covariance × 252 (sur tout l'historique disponible). Optimisation SLSQP (SciPy) sans vente à découvert, poids ∈ [0 ; poids max] (30 % par défaut), somme des poids = 100 %.
- **Limite de Markowitz** : très sensible aux rendements espérés estimés sur le passé (« erreur d'estimation ») ; cours non ajustés, donc dividendes absents de μ.
- **Monte-Carlo** : pas mensuel ; loi normale (mouvement brownien géométrique, log-rendement ~ N((μ − σ²/2)·dt, σ·√dt)) ou bootstrap de 21 rendements quotidiens historiques par mois (recentrés sur le rendement supposé). 5 000 scénarios, graine fixe (résultats reproductibles).
- **Devises** : prix saisis dans la devise de cotation Yahoo (pence pour Londres), frais en euros. Conversion au taux EURxxx=X du jour de l'opération (transactions) ou du jour de cotation (historique, valorisation).
- **Rapport PDF** : reportlab, graphiques matplotlib intégrés ; généré par `python main.py` ou depuis le tableau de bord.
- **Exemple « actions du monde »** : allocation cible par région (États-Unis 55 %, Europe 18 %, Japon 6 %, Royaume-Uni 5 %, Émergents 5 %, Suisse 4 %, Asie-Pacifique 4 %, Canada 3 %), équipondération dans chaque région ; 2 M€ investis le 15/01/2024 ; souscription de 100 000 € et rééquilibrage chaque trimestre (bande de tolérance de 10 %) ; frais de 0,05 % (minimum 5 €).
- **Exemple « diversifié »** : allocation stratégique 60 % actions (39 sociétés, 8 régions, 11 secteurs, équipondérées dans chaque région), 35 % obligations (10 ETF : États zone euro et États-Unis, indexées sur l'inflation, entreprises, haut rendement, émergents), 5 % or physique ; 500 000 € investis le 16/01/2017 ; versement de 10 000 € et rééquilibrage chaque trimestre (bande de tolérance de 10 %) ; frais de 0,10 % (minimum 5 €).
- **Classes d'actifs** : le référentiel indique la classe (Actions, Obligations, Or) et la duration des fonds obligataires. Elles servent à l'éligibilité au PEA (actions uniquement), aux stress tests (fonds obligataire de même catégorie comme approximation, choc de taux ≈ −duration × 1 %) et à l'attribution (poche actions seulement).
- **Nuage de points Monte-Carlo** : 400 scénarios affichés tous les 6 mois, classés par tranche de probabilité (< 5 %, 5-25 %, 25-75 %, 75-95 %, > 95 %) selon les percentiles de l'ensemble des 5 000 scénarios.
- **Cache** : chaque récupération de cours est enregistrée dans `data/cache_prix.csv`. Si Yahoo Finance est injoignable, l'outil utilise ces derniers cours et l'indique.

- **Stress tests** : variation du plus haut au plus bas de 5 crises (2008, 2011, 2020, 2022, 2024) appliquée aux lignes actuelles ; indice régional (ou fonds obligataire de même catégorie) si le titre n'était pas coté ; chocs hypothétiques : actions via le bêta, baisse du dollar sur la part investie en dollars (mesurée à travers les ETF), hausse des taux via la duration.
- **Attribution** : Brinson-Fachler mensuel par région, poids de début de mois, lissage de Cariño ; référence : poids régionaux du MSCI ACWI IMI au 30/06/2026 et indices régionaux convertis en euros.
- **Budget de risque** : contributions d'Euler `wᵢ(Σw)ᵢ/σ` ; parité des risques par la méthode de Spinu ; nombre effectif de paris `1/Σ(CRᵢ/σ)²`.
- **Backtest** : mêmes titres et poids de départ que le portefeuille actuel ; rééquilibrage mensuel, trimestriel ou annuel avec frais de 0,1 % ; investissement progressif sur 12 mois, liquidités rémunérées au taux sans risque.

## Limites

- Historique court (depuis 2024) : estimations de rendement espéré, bêta et alpha fragiles.
- Taux sans risque constant ; ni impôts, ni frais de gestion des contrats.
- Hypothèse de normalité (VaR paramétrique, Monte-Carlo par loi normale) : risques extrêmes sous-estimés.
- Optimisation de Markowitz sensible à l'erreur d'estimation des rendements espérés.
- Données Yahoo Finance gratuites, sans garantie d'exactitude.
- Hors connexion, les cours ne sont pas plus récents que la dernière mise à jour de la base ; un titre absent de la base doit être importé par son ticker Yahoo.
- Sur la version en ligne (Streamlit Community Cloud), les comptes sont effacés à chaque redémarrage du site : l'espace personnel est fait pour l'application installée sur l'ordinateur ou sur un serveur privé. Mot de passe oublié = portefeuilles illisibles (aucune porte dérobée).
- Aucune lecture automatique ne comprend tous les documents : en cas de doute, l'opération est à vérifier dans un formulaire.
- La composition des ETF est celle de leur indice, à une date donnée : une approximation, pas l'inventaire du fonds.
- Stress tests et attribution calculés sur des indices hors dividendes et, pour les stress tests, en devise locale.

*Outil pédagogique : les résultats ne constituent pas un conseil en investissement.*
