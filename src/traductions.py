"""
traductions.py — Dictionnaire français -> anglais du tableau de bord.

    TEXTES  : textes de l'interface (titres, cartes, notes, graphiques)
    DONNEES : valeurs issues des calculs (régions, secteurs, profils, scénarios...)
    MOTIFS  : données qui contiennent un nombre variable ("Progressif (12 mois)")

Pour ajouter une traduction : copier le texte français EXACT utilisé dans
le code (dans t("...")) et écrire sa version anglaise. Les {noms} entre
accolades doivent être conservés à l'identique.
"""

TEXTES = {
    'Achat : −(quantité × prix + frais) ; vente : quantité × prix − frais ; dividende : net reçu ; versement + ; retrait et frais −': 'Purchase: −(quantity × price + fees) ; sale: quantity × price − fees ; dividend: net received ; deposit + ; withdrawal and fees −',
    'Titres cotés hors zone euro. Effet change total {change}, effet marché {marche}': 'Securities listed outside the euro area. Total currency effect {change}, market effect {marche}',
    'Les 20 plus gros contributeurs au risque. Une ligne dont la part du risque dépasse sa part de la valeur est plus volatile ou plus corrélée au reste': 'The 20 largest risk contributors. A position whose share of risk exceeds its share of value is more volatile or more correlated with the rest',
    'Titres regroupés par blocs qui évoluent ensemble. En rouge, ils évoluent ensemble ; en bleu, en sens inverse.': 'Securities grouped into blocks that move together. Red: they move together; blue: in opposite directions.',
    'Actions : bêta × choc ; Dollar : part investie en dollars ; Taux : duration': 'Equities: beta × shock ; Dollar: share invested in dollars ; Rates: duration',
    "Hypothèse : {taux} par an. Sauts : 5 ans pour le PEA, 8 ans pour l'assurance-vie": 'Assumption: {taux} per year. Steps: 5 years for the PEA, 8 years for life insurance',
    "Les plus récents d'abord. Le lien ouvre l'article sur le site de l'éditeur": "Most recent first. The link opens the article on the publisher's site",
    'Nets, après {retenues} de retenues (brut {brut})': 'Net, after {retenues} withheld (gross {brut})',
    '{n} scénarios affichés : rouge défavorable, gris central, bleu favorable. Survolez un point pour le détail.': '{n} scenarios shown: red adverse, grey central, blue favourable. Hover over a dot for details.',
    '{n} scénarios simulés ; les zones couvrent 50 % et 90 % des scénarios': '{n} simulated scenarios; the bands cover 50% and 90% of scenarios',
    'Poids de chaque pays dans la poche actions. Plus la couleur est foncée, plus le pays pèse ; survolez un pays pour le détail.': 'Weight of each country in the equity allocation. The darker the colour, the larger the weight; hover over a country for details.',
    'Chaque compte analysé séparément. Les espèces sont la somme des soldes des comptes': 'Each account analysed separately. Cash is the sum of the account balances',
    'Jours observés comparés à la loi normale de même moyenne et même volatilité, sur {n} jours': 'Observed days compared with a normal distribution of the same mean and volatility, over {n} days',
    "Performance des titres et de l'indice. Année en cours : à date": 'Performance of the securities and the index. Current year: to date',
    "Base 100 à la première date commune. Variation des cours, sans l'effet des versements": 'Base 100 at the first common date. Price change, without the effect of deposits',
    'Données de marché : Yahoo Finance. Taux sans risque : BCE. Outil pédagogique réalisé dans le cadre du Master G2C, qui ne constitue pas un conseil en investissement.': 'Market data: Yahoo Finance. Risk-free rate: ECB. Educational tool developed as part of the Master G2C, not investment advice.',
    # Refonte du 22/12/2026 : grand bloc avec courbe, tuiles, « Où est votre argent », principales lignes
    'Période': 'Period',
    'Actualiser': 'Refresh',
    'Poche actions par région': 'Equities by region',
    'depuis le début': 'since inception',
    'sur {periode}': 'over {periode}',
    '1 mois': '1 month', '6 mois': '6 months', '1 an': '1 year', '3 ans': '3 years', '3A': '3Y',
    '{gain} {duree}, hors versements': '{gain} {duree}, excluding deposits',
    'Valeur du portefeuille': 'Portfolio value',
    'Quantité × dernier cours, pour chaque ligne détenue. Le pourcentage : performance de la période hors versements '
    'et retraits (méthode TWR)': 'Quantity × last price for each holding. The percentage: performance over the period '
    'excluding deposits and withdrawals (TWR method)',
    "{pct} du coût d'achat": '{pct} of purchase cost',
    "Au prix de revient, frais d'achat compris": 'At cost price, purchase fees included',
    'TRI annuel': 'Annual IRR',
    'Rendement de votre argent, par an': 'Return on your money, per year',
    'Taux de rendement interne : tient compte de la date et du montant de chaque versement':
        'Internal rate of return: takes the date and amount of each deposit into account',
    'Plus-values latentes': 'Unrealised gains', 'Plus-values réalisées': 'Realised gains', 'Frais de compte': 'Account fees',
    '{pct} du compte': '{pct} of the account',
    'Écart-type des rendements quotidiens × √252. Courbe : volatilité sur 3 mois glissants':
        'Standard deviation of daily returns × √252. Curve: rolling 3-month volatility',
    'Ratio de Sharpe': 'Sharpe ratio',
    '(Rendement − taux sans risque) / volatilité. Courbe : Sharpe sur 12 mois glissants':
        '(Return − risk-free rate) / volatility. Curve: rolling 12-month Sharpe',
    'Pire baisse': 'Worst decline',
    'Plus forte baisse depuis un plus haut (max drawdown). Courbe : écart au plus haut':
        'Largest fall from a peak (max drawdown). Curve: distance from the peak',
    'Où est votre argent': 'Where your money is',
    "Par classe d'actifs, ETF répartis selon leur indice": 'By asset class, ETFs broken down by their index',
    'Première région': 'Top region', 'premier secteur': 'top sector',
    '{libelle} : {nom}, {part} des actions': '{libelle}: {nom}, {part} of equities',
    'Principales lignes': 'Top holdings',
    'Poids dans le portefeuille et plus-value latente': 'Weight in the portfolio and unrealised gain',
    'Ligne': 'Holding', 'Poids': 'Weight', 'Plus-value': 'Gain',
    "{n} autres lignes : {part} de la valeur, détail dans l'onglet Positions":
        '{n} other holdings: {part} of the value, details in the Positions tab',
    '{n} groupes, en % de la poche actions': '{n} groups, as % of equities',
    '5 plus grosses : {poids} de la valeur': 'Top 5: {poids} of the value',
    'Plus ce chiffre est élevé, plus le portefeuille dépend de quelques lignes': 'The higher this figure, the more the portfolio depends on a few holdings',
    'Cours en direct (sources de secours : Yahoo Finance injoignable)': 'Live prices (backup sources: Yahoo Finance unreachable)',
    'Cours en direct (Yahoo Finance)': 'Live prices (Yahoo Finance)',
    'Hors ligne : cours du {date}': 'Offline: prices of {date}',
    # Refonte du 21/12/2026 : boutons commençant par un verbe (skill verbs)
    'Créer le rapport PDF': 'Create PDF report',
    'Exporter en Excel': 'Export to Excel',
    'Masquer ce guide': 'Hide this guide',
    'Télécharger le modèle': 'Download template',
    # Revue du 26/11/2026 : onglet Actualités, liste de surveillance, alertes de cours, événements sur la courbe
    'Actualités': 'News',
    'Valeur de marché, capital investi (apports nets) et opérations': 'Market value, capital invested (net contributions) and transactions',
    "{nom} : {variation} aujourd'hui (seuil {seuil})": '{nom}: {variation} today (threshold {seuil})',
    '{nom} : cours {cours} ({regle} {seuil})': '{nom}: price {cours} ({regle} {seuil})',
    'Google Actualités': 'Google News',
    'Ajouter une société': 'Add a company',
    'Société': 'Company',
    'Données Yahoo Finance (en anglais pour la description).': 'Yahoo Finance data.',
    'Aucun article pour cette sélection.': 'No article for this selection.',
    'Ce qui se passe sur vos lignes': 'What is happening with your holdings',
    'Articles récents, prochains rendez-vous et fiches des sociétés que vous détenez ou suivez': 'Recent articles, upcoming events and profiles of the companies you hold or follow',
    'Langue des articles': 'Language of the articles',
    'Flux public et gratuit de Google Actualités, en plus de Yahoo Finance. Google voit alors le nom des sociétés recherchées.': 'Free public Google News feed, in addition to Yahoo Finance. Google then sees the names of the companies searched.',
    'Mettre à jour les actualités': 'Update the news',
    'Dernière mise à jour : {quand}. Sans Internet, ce fil reste consultable.': 'Last update: {quand}. Without Internet, this feed can still be read.',
    'Pas encore dans le fil : {liste} (mettez à jour).': 'Not yet in the feed: {liste} (update).',
    'Articles · 7 derniers jours': 'Articles · last 7 days',
    'Seuls le titre, la source, la date et le lien sont affichés. Sources : Yahoo Finance et, si la case est cochée, Google Actualités.': 'Only the title, source, date and link are shown. Sources: Yahoo Finance and, if the box is ticked, Google News.',
    'Ma liste de surveillance': 'My watchlist',
    "Vos lignes y sont ajoutées automatiquement ; ajoutez d'autres sociétés à suivre sans les acheter": 'Your holdings are added automatically; add other companies to follow without buying them',
    'Vue « Tous mes comptes » : la liste se modifie depuis chaque compte.': '"All my accounts" view: the list is edited from each account.',
    'Nom, ticker ou ISIN…': 'Name, ticker or ISIN…',
    'Masquées (les ETF et fonds le sont au départ)': 'Hidden (ETFs and funds are hidden at first)',
    'Réafficher': 'Show again',
    'Alertes de cours': 'Price alerts',
    "Vérifiées à chaque ouverture du logiciel et signalées en haut de la page ; rien n'est envoyé": 'Checked each time the software opens and shown at the top of the page; nothing is sent',
    'Nouvelle alerte': 'New alert',
    'Condition': 'Condition',
    'Seuil (cours dans la devise de cotation, ou %)': 'Threshold (price in the trading currency, or %)',
    "Ajouter l'alerte": 'Add the alert',
    'Fiche société': 'Company profile',
    'Fiche non encore téléchargée : cliquez sur « Mettre à jour les actualités ».': 'Profile not downloaded yet: click "Update the news".',
    'Agenda du portefeuille': 'Portfolio calendar',
    'Résultats et dividendes à venir (lignes détenues et suivies)': 'Upcoming results and dividends (holdings and followed companies)',
    'Aucun rendez-vous connu. Mettez à jour les actualités (Yahoo Finance ne connaît pas toutes les dates).': 'No known event. Update the news (Yahoo Finance does not know every date).',
    ' · ≈ {montant} par an pour vous': ' · ≈ {montant} a year for you',
    "Aujourd'hui": 'Today',
    'Hier': 'Yesterday',
    'Télécharge les articles, fiches et rendez-vous (Internet nécessaire)': 'Downloads articles, profiles and events (Internet needed)',
    "Cliquez sur « Mettre à jour les actualités » pour charger les articles de vos lignes (Internet nécessaire). Rien n'est téléchargé tant que vous ne le demandez pas.": 'Click "Update the news" to load the articles about your holdings (Internet needed). Nothing is downloaded until you ask.',
    'sur {n} sociétés surveillées': 'on {n} watched companies',
    'Forte variation · dernière séance': 'Big move · last session',
    "Fil d'actualité": 'News feed',
    "Les plus récents d'abord · le lien ouvre l'article sur le site de l'éditeur": "Most recent first · the link opens the article on the publisher's site",
    'Mot du titre…': 'Word in the title…',
    'Détenue': 'Held',
    'Suivie': 'Followed',
    '+ Ajouter « {ticker} » (ticker Yahoo Finance)': '+ Add "{ticker}" (Yahoo Finance ticker)',
    'Capitalisation': 'Market cap',
    'PER': 'P/E',
    'Rendement du dividende': 'Dividend yield',
    'Variation sur 1 an': '1-year change',
    'Poids dans votre portefeuille': 'Weight in your portfolio',
    "La liste n'a pas pu être enregistrée dans votre espace : elle vaut pour cette session.": 'The list could not be saved in your space: it applies to this session.',
    'au-dessus de': 'above',
    'en dessous de': 'below',
    '(onglet Actualités)': '(News tab)',
    'Téléchargement des actualités...': 'Downloading the news...',
    'Sans réponse : {liste}.': 'No answer: {liste}.',
    'Aucune ligne au-delà de ± 5 %': 'No holding beyond ± 5%',
    'Votre plus-value latente': 'Your unrealised gain',
    'Site de la société': 'Company website',
    'Date inconnue': 'Unknown date',
    'au-delà de ± 5 %': 'beyond ± 5%',
    'Le {date} · dans {n} jours': 'On {date} · in {n} days',
    'Rien de connu': 'Nothing known',
    'Toute la liste': 'Whole list',
    "{nom} {variation} à la dernière séance{effet}. Les articles récents peuvent l'expliquer (ci-dessous).": '{nom} {variation} in the last session{effet}. Recent articles may explain it (below).',
    'Retirer du fil': 'Remove from the feed',
    'Retirer de la liste': 'Remove from the list',
    'Indiquez un seuil supérieur à 0.': 'Enter a threshold above 0.',
    'Alertes de cours atteintes :': 'Price alerts reached:',
    ' (votre ligne : {montant})': ' (your holding: {montant})',
    '+ {n} autres': '+ {n} more',
    'Achats': 'Purchases',
    'Ventes': 'Sales',
    'Versements et retraits': 'Deposits and withdrawals',
    'Dividende': 'Dividend',
    'Coupon': 'Coupon',
    'Versement': 'Deposit',
    'Retrait': 'Withdrawal',
    'Français': 'French',
    'Anglais': 'English',
    'Prochains résultats': 'Next results',
    'Prochain dividende': 'Next dividend',
    'Dividende (détachement)': 'Dividend (ex-date)',
    'Cours au-dessus de': 'Price above',
    'Cours en dessous de': 'Price below',
    "Baisse du jour d'au moins (%)": 'Daily fall of at least (%)',
    "Hausse du jour d'au moins (%)": 'Daily rise of at least (%)',
    # Revue visuelle du 23/11/2026 : performance réelle, grand bloc, barre latérale, simulateur, saisie
    '{indice} · taux sans risque {taux}': '{indice} · risk-free rate {taux}',
    'Détails du fichier': 'File details',
    '{n} opérations · {debut} → {fin}': '{n} transactions · {debut} → {fin}',
    'Importer un relevé': 'Import a statement',
    'ou glisser ici · PDF, CSV, Excel, photo': 'or drop here · PDF, CSV, Excel, photo',
    'Rechercher': 'Search',
    'Titres contre {indice}': 'Securities vs {indice}',
    '{n} pts': '{n} pts',
    "Coût d'achat des titres": 'Cost of the securities',
    "au PRU, frais d'achat compris": 'at average cost, purchase fees included',
    "Ce que vous ont coûté les titres détenus aujourd'hui : quantité × prix de revient unitaire (PRU)": 'What the securities held today cost you: quantity × average unit cost (PRU)',
    "Plus-values latentes (titres détenus) + réalisées (titres vendus) + dividendes − frais de compte. Le pourcentage : gain ÷ coût d'achat des titres": 'Unrealised gains (securities held) + realised gains (securities sold) + dividends − account fees. The percentage: gain ÷ cost of the securities',
    'Négatif : versements manquants ?': 'Negative: missing deposits?',
    'Nom ou ticker…': 'Name or ticker…',
    'Gain total {montant}': 'Total gain {montant}',
    "Gain total ÷ coût d'achat des titres détenus": 'Total gain ÷ cost of the securities held',
    'Rendement de votre argent, par an': 'Return on your money, per year',
    'Taux de rendement interne : tient compte des dates et des montants de vos versements': 'Internal rate of return: takes into account the dates and amounts of your deposits',
    'Comparé à {indice}': 'Compared with {indice}',
    "Variation des cours depuis le {date}, sans l'effet des versements": 'Price change since {date}, without the effect of deposits',
    "Performance des titres − performance de l'indice, sur la même période (méthode pondérée par le temps, celle des gérants)": 'Performance of the securities − performance of the index, over the same period (time-weighted method, the one fund managers use)',
    'Performance des titres comparée à {indice}': 'Performance of the securities compared with {indice}',
    "Base 100 à la première date commune · variation des cours, sans l'effet des versements": 'Base 100 at the first common date · price change, without the effect of deposits',
    "Performance des titres et de l'indice · année en cours : à date": 'Performance of the securities and the index · current year: to date',
    'Rendement annuel supposé': 'Assumed annual return',
    'Avec les espèces : {montant}': 'Including cash: {montant}',
    'Quantité × dernier cours de chaque ligne': 'Quantity × last price of each holding',
    'Saisi le {date}': 'Entered on {date}',
    "Valeur du portefeuille − valeur du même argent placé dans l'indice, aux mêmes dates": 'Portfolio value − value of the same money placed in the index, on the same dates',
    '{nom} · exemple': '{nom} · sample',
    "Calculé d'après les versements": 'Calculated from deposits',
    'À saisir avec le crayon': 'To be entered with the pencil',
    'Lignes détenues': 'Holdings',
    'Meilleure ligne': 'Best holding',
    'Moins bonne ligne': 'Weakest holding',
    "{n} classe(s) d'actifs": '{n} asset class(es)',
    'Part de la ligne dans la valeur des titres': 'Share of the holding in the value of the securities',
    'Plus-value latente en % du prix de revient': 'Unrealised gain as a % of cost',
    "mieux que l'indice": 'better than the index',
    "moins bien que l'indice": 'worse than the index',
    'Jours extrêmes (> 3 σ)': 'Extreme days (> 3 σ)',
    'Actuel (%)': 'Current (%)',
    'Cible (%)': 'Target (%)',
    'Pour atteindre exactement la cible sans rien vendre, il faudrait verser {montant}.': 'To reach the target exactly without selling anything, you would need to pay in {montant}.',
    'Votre portefeuille est déjà sur la cible.': 'Your portfolio is already on target.',
    'Le même argent ailleurs': 'The same money elsewhere',
    'Mêmes versements et retraits, aux mêmes dates, placés dans {indice} ou sur un Livret A': 'Same deposits and withdrawals, on the same dates, placed in {indice} or in a Livret A',
    "Valeur des titres aujourd'hui": 'Value of the securities today',
    'Dans {indice}': 'In {indice}',
    "Chaque versement achète des parts de l'indice le même jour ; chaque retrait en revend": 'Each deposit buys units of the index on the same day; each withdrawal sells some',
    'Reçus depuis le 1er janvier': 'Received since 1 January',
    "l'indice": 'the index',
    '+{montant} pour mon portefeuille': '+{montant} for my portfolio',
    '{montant} pour mon portefeuille': '{montant} for my portfolio',
    'Trouver un titre': 'Find a security',
    'Ex. LVMH, MSCI World, FR0000121014…': 'E.g. LVMH, MSCI World, FR0000121014…',
    "Aucun titre connu sur cet ordinateur pour « {texte} » : il sera cherché sur Yahoo Finance à l'ajout.": 'No security known on this computer for "{texte}": it will be looked up on Yahoo Finance when added.',
    "Rendement (gain ÷ coût d'achat des titres)": 'Return (gain ÷ cost of the securities)',
    'Nom, ticker ou montant…': 'Name, ticker or amount…',
    '{annee} (à date)': '{annee} (to date)',
    '+ {n} autres lignes : {poids} de la valeur': '+ {n} other holdings: {poids} of the value',
    'Le même argent dans {indice}': 'The same money in {indice}',
    '12 mois à venir': 'Next 12 months',
    "Portefeuille récent : gain actuel {gain} ({rendement} du coût d'achat des titres) ; la comparaison sera significative après quelques semaines.": 'Recent portfolio: current gain {gain} ({rendement} of the cost of the securities); the comparison will be meaningful after a few weeks.',
    "Votre portefeuille a rapporté {gain} ({rendement} du coût d'achat des titres), autant que le même argent placé dans {indice}.": 'Your portfolio has earned {gain} ({rendement} of the cost of the securities), as much as the same money placed in {indice}.',
    "Votre portefeuille a rapporté {gain} ({rendement} du coût d'achat des titres), soit {ecart} de plus que le même argent placé dans {indice}.": 'Your portfolio has earned {gain} ({rendement} of the cost of the securities), i.e. {ecart} more than the same money placed in {indice}.',
    "Votre portefeuille a rapporté {gain} ({rendement} du coût d'achat des titres), soit {ecart} de moins que le même argent placé dans {indice}.": 'Your portfolio has earned {gain} ({rendement} of the cost of the securities), i.e. {ecart} less than the same money placed in {indice}.',
    "Votre portefeuille a rapporté {gain} ({rendement} du coût d'achat des titres).": 'Your portfolio has earned {gain} ({rendement} of the cost of the securities).',
    # Revue utilisateur du 14/11/2026 : prise en main, comptes, allocation, dividendes, Livret A, sauvegardes
    'Télécharger le PDF': 'Download the PDF',
    'Excel': 'Excel',
    'Tous mes comptes': 'All my accounts',
    'Positions, performance mensuelle, transactions, dividendes et diagnostic': 'Holdings, monthly performance, transactions, dividends and diagnosis',
    'Tous mes comptes ({n})': 'All my accounts ({n})',
    'Outils et paramètres': 'Tools and settings',
    'Vue en lecture seule : pour ajouter ou corriger des opérations, choisissez le compte concerné dans la liste des portefeuilles.': 'Read-only view: to add or correct transactions, choose the account concerned in the list of portfolios.',
    'Mes comptes': 'My accounts',
    'Chaque compte analysé séparément · les espèces sont la somme des soldes des comptes': 'Each account analysed separately · cash is the sum of the account balances',
    "Lancer l'optimisation": 'Run the optimization',
    "L'optimisation compare des milliers de répartitions : elle prend quelques secondes et n'est donc lancée que si vous le demandez.": 'The optimization compares thousands of allocations: it takes a few seconds, so it only runs when you ask for it.',
    'Compte': 'Account',
    'Investi au PRU': 'Invested at average cost',
    'Espèces': 'Cash',
    'Part': 'Share',
    'Montant (€)': 'Amount (€)',
    'Simuler': 'Simulate',
    'Achat fictif de {q} × {nom} au dernier cours, le {date}.': 'Hypothetical purchase of {q} × {nom} at the last price, on {date}.',
    'Allocation cible': 'Target allocation',
    "Fixez votre répartition idéale par grande poche : l'application calcule comment investir votre prochain versement pour vous en rapprocher, sans rien vendre.": 'Set your ideal allocation by broad bucket: the app works out how to invest your next contribution to get closer to it, without selling anything.',
    'Proposition de départ : votre répartition actuelle, arrondie à 5 points. Modifiez la colonne « Cible ». Une ligne MSCI World compte dans « Actions Monde ».': 'Starting proposal: your current allocation, rounded to 5 points. Edit the "Target" column. An MSCI World holding counts as "World equities".',
    'Montant du prochain versement (€)': 'Amount of the next contribution (€)',
    "Et si j'achetais…": 'What if I bought…',
    "Testez un achat avant de passer l'ordre : effet sur le risque, les expositions et le diagnostic. Rien n'est enregistré.": 'Test a purchase before placing the order: effect on risk, exposures and the diagnosis. Nothing is saved.',
    "Cours introuvable pour {ticker} (ticker mal écrit, ou pas d'Internet).": 'No price found for {ticker} (misspelt ticker, or no Internet).',
    'Indicateur': 'Indicator',
    'Avant': 'Before',
    "Après l'achat": 'After the purchase',
    "Volatilité de la répartition : celle qu'aurait eue la nouvelle répartition sur les 3 dernières années. L'achat n'a pas d'histoire : la volatilité passée du portefeuille ne bougerait pas.": "Allocation volatility: what the new allocation would have had over the last 3 years. The purchase has no history: the portfolio's past volatility would not move.",
    "Rééquilibrage par les apports : on renforce les poches en retard au lieu de vendre celles en avance (pas de frais de vente, pas d'impôt sur une plus-value). Exercice pédagogique, pas un conseil en investissement.": 'Rebalancing with new money: the buckets that are behind are topped up instead of selling those ahead (no selling costs, no tax on a capital gain). Educational exercise, not investment advice.',
    "Simulation de l'achat...": 'Simulating the purchase...',
    'Simulation impossible : {erreur}': 'Simulation not possible: {erreur}',
    'Nouveau : {texte}': 'New: {texte}',
    'Réglé par cet achat : {texte}': 'Solved by this purchase: {texte}',
    'Cet achat ne change aucun constat du diagnostic.': 'This purchase does not change any finding of the diagnosis.',
    'Total des cibles : {total} (il faut 100 %).': 'Total of the targets: {total} (it must be 100%).',
    'Enregistrer ces objectifs': 'Save these targets',
    'Où investir les {montant}': 'Where to invest the {montant}',
    'Autre titre (ticker Yahoo Finance)…': 'Other security (Yahoo Finance ticker)…',
    'Valeur des titres': 'Value of the securities',
    'Volatilité de la répartition (3 ans)': 'Allocation volatility (3 years)',
    'Plus grosse ligne': 'Largest holding',
    'Premier pays (actions)': 'Top country (equities)',
    'Premier secteur (actions)': 'Top sector (equities)',
    'Alertes du diagnostic': 'Diagnosis alerts',
    "Points d'attention": 'Points to watch',
    'Poche': 'Bucket',
    'Cible': 'Target',
    'À investir': 'To invest',
    'Après': 'After',
    'Par exemple via': 'For example via',
    'Écart à la cible': 'Gap to target',
    '{n} points': '{n} points',
    'Écart après le versement': 'Gap after the contribution',
    'Somme des écarts des poches au-dessus de leur cible': 'Sum of the gaps of the buckets above their target',
    '(aucune ligne détenue : à choisir)': '(no holding yet: to be chosen)',
    'aligné': 'on target',
    'à rééquilibrer': 'to rebalance',
    'Taux officiels du Livret A depuis 2008 ({source}). Intérêts comptés au jour près et ajoutés au capital le 31 décembre ; plafond de 22 950 € ignoré. Le Livret A est sans risque : la différence rémunère le risque pris en bourse.': 'Official Livret A rates since 2008 ({source}). Interest counted daily and added to the capital on 31 December; the €22,950 ceiling is ignored. The Livret A is risk-free: the difference rewards the risk taken on the stock market.',
    'Montants nets reçus chaque année, et estimation des 12 prochains mois': 'Net amounts received each year, and estimate for the next 12 months',
    "Aucun dividende enregistré pour l'instant (ETF capitalisants, ou dividendes absents du fichier).": 'No dividends recorded yet (accumulating ETFs, or dividends missing from the file).',
    "Estimation prudente : rien n'est deviné pour une ligne qui n'a pas versé de dividende depuis un an. Les dividendes futurs ne sont jamais garantis.": 'Cautious estimate: nothing is guessed for a holding that has paid no dividend for a year. Future dividends are never guaranteed.',
    'Comparé au Livret A': 'Compared with a Livret A',
    'Le même argent, versé et retiré aux mêmes dates, placé sur un Livret A': 'The same money, paid in and taken out on the same dates, placed in a Livret A savings account',
    'Reçus en {annee}': 'Received in {annee}',
    "Total depuis l'origine": 'Total since inception',
    'Estimation sur 12 mois': '12-month estimate',
    'Sur un Livret A': 'In a Livret A',
    'Différence': 'Difference',
    'Rendement {taux} sur la valeur actuelle': 'Yield {taux} on the current value',
    "Dividendes reçus ces 12 derniers mois, par part, × quantité détenue aujourd'hui. Une ligne qui n'a rien versé depuis un an compte pour 0.": 'Dividends received over the last 12 months, per share, × quantity held today. A holding that has paid nothing for a year counts as 0.',
    'Taux actuel {taux}': 'Current rate {taux}',
    'Par part (12 mois)': 'Per share (12 months)',
    'Estimation': 'Estimate',
    'mieux que le Livret A': 'better than the Livret A',
    'moins bien que le Livret A': 'worse than the Livret A',
    'Résumé': 'Summary',
    'Performance mensuelle': 'Monthly performance',
    'Année': 'Year',
    'Dividendes nets': 'Net dividends',
    'Diagnostic': 'Diagnosis',
    'Mois': 'Month',
    'Rendement du mois': 'Monthly return',
    'Prix (€)': 'Price (€)',
    'Niveau': 'Level',
    'Constat': 'Finding',
    'Piste': 'Suggestion',
    "Ce portefeuille est enregistré comme {enveloppe} : c'est la carte « Sortie {enveloppe} » qui s'applique. Les autres enveloppes sont données pour comparaison.": 'This portfolio is saved as a {enveloppe}: the "Exit {enveloppe}" card is the one that applies. The other wrappers are shown for comparison.',
    'Vue « Tous mes comptes » : chaque carte suppose que tout le portefeuille est dans la même enveloppe. Pour la fiscalité réelle, ouvrez chaque compte séparément.': '"All my accounts" view: each card assumes the whole portfolio is in the same wrapper. For the actual taxation, open each account separately.',
    'Astuce : indiquez le type de ce compte (PEA, CTO, assurance-vie) dans « Mon compte » pour mettre sa fiscalité en avant.': 'Tip: set the type of this account (PEA, CTO, life insurance) in "My account" to highlight its taxation.',
    'votre compte': 'your account',
    'Type de compte': 'Account type',
    'Sauvegarder maintenant': 'Back up now',
    'PEA, compte-titres (CTO), assurance-vie : utilisé par la fiscalité et la vue « Tous mes comptes »': 'PEA, securities account (CTO), life insurance: used by the taxation and the "All my accounts" view',
    'Sauvegardes': 'Backups',
    'Une copie chiffrée de tout votre espace chaque semaine, à la connexion ; les {n} dernières sont gardées': 'An encrypted copy of your whole space every week, when you log in; the last {n} are kept',
    "Aucune sauvegarde pour l'instant.": 'No backup yet.',
    '**{date}** · {n} portefeuille(s)': '**{date}** · {n} portfolio(s)',
    'Restaurer': 'Restore',
    "Les sauvegardes restent sur cet ordinateur, dans le dossier de votre compte. Pour vous protéger d'une panne du disque, téléchargez aussi vos portefeuilles (bouton « Télécharger »).": 'Backups stay on this computer, in your account folder. To protect yourself against a disk failure, also download your portfolios ("Download" button).',
    "Remet votre espace dans cet état. L'état actuel est d'abord sauvegardé : vous pourrez revenir en arrière.": 'Puts your space back in this state. The current state is backed up first: you can go back.',
    'Sauvegarde du {date} restaurée.': 'Backup of {date} restored.',
    'Sauvegarde automatique de votre espace effectuée (« Mon compte » › « Sauvegardes »).': 'Automatic backup of your space done ("My account" › "Backups").',
    '— (à préciser plus tard)': '— (to be set later)',
    'Journal des modifications ({n})': 'Change log ({n})',
    '— (à préciser)': '— (to be set)',
    'Affichage des onglets': 'Tabs shown',
    "Essentiel : les onglets du quotidien (vue d'ensemble, positions, expositions, allocation, transactions). Expert : tous les onglets et tous les espaces.": 'Essential: the everyday tabs (overview, holdings, exposures, allocation, transactions). Expert: all tabs and all workspaces.',
    "J'ai compris": 'Got it',
    'Lire le manuel': 'Read the manual',
    "Ce qu'il faut retenir": 'Key takeaways',
    'Bienvenue dans Portfolio Tracker': 'Welcome to Portfolio Tracker',
    "Trois étapes pour analyser votre propre portefeuille. En attendant, un portefeuille d'exemple est affiché ci-dessous.": 'Three steps to analyse your own portfolio. In the meantime, a sample portfolio is shown below.',
    "Vous regardez un portefeuille d'exemple. Pour analyser le vôtre : glissez votre relevé dans la zone « Importer un relevé » de la barre latérale.": 'You are looking at a sample portfolio. To analyse yours: drop your statement in the "Import a statement" area of the sidebar.',
    'Importer vos opérations': 'Import your transactions',
    'Glissez votre relevé de courtier (PDF, CSV, Excel ou photo) dans la zone « Importer un relevé » de la barre latérale, à gauche. Il est lu automatiquement.': 'Drop your broker statement (PDF, CSV, Excel or photo) in the "Import a statement" area of the sidebar, on the left. It is read automatically.',
    'Vérifier le solde espèces': 'Check the cash balance',
    'Sous la carte « Solde espèces », le crayon ✏️ permet de recopier le solde de votre relevé.': 'Under the "Cash balance" card, the ✏️ pencil lets you copy the balance from your statement.',
    "Lire la Vue d'ensemble": 'Read the Overview',
    "L'encadré « Ce qu'il faut retenir » résume la performance, le principal risque et une piste. Connectez-vous pour enregistrer vos portefeuilles (chiffrés).": 'The "Key takeaways" box sums up the performance, the main risk and a suggestion. Log in to save your portfolios (encrypted).',
    "« Annuler la dernière modification » peut être répété : jusqu'à {n} versions précédentes sont gardées (chiffrées).": '"Undo the last change" can be repeated: up to {n} previous versions are kept (encrypted).',
    'Vue « Tous mes comptes » : choisissez le compte concerné pour le modifier.': '"All my accounts" view: choose the account concerned to edit it.',
    'Modification': 'Change',
    'Opérations après': 'Transactions after',
    'Après le versement': 'After the contribution',
    'Reçus': 'Received',
    'Le même argent sur un Livret A': 'The same money in a Livret A',
    '12 prochains mois': 'Next 12 months',
    'Expert': 'Expert',
    'Essentiel': 'Essential',
    'PEA': 'PEA',
    'CTO': 'CTO (securities account)',
    'Assurance-vie': 'Life insurance',
    'Point de vigilance :': 'Point to watch:',
    'Piste :': 'Suggestion:',
    'À faire :': 'To do:',
    'Alerte': 'Alert',
    'Attention': 'Caution',
    'OK': 'OK',
    'Portefeuille récent : gain actuel {gain} ; la performance annualisée sera significative après quelques semaines.': 'Recent portfolio: current gain {gain}; the annualised performance will be meaningful after a few weeks.',
    'Votre portefeuille rapporte {perf} par an, au même rythme que {indice} sur la même période.': 'Your portfolio returns {perf} a year, at the same pace as {indice} over the same period.',
    'Votre portefeuille rapporte {perf} par an, mieux que {indice} ({ecart} sur la même période).': 'Your portfolio returns {perf} a year, better than {indice} ({ecart} over the same period).',
    'Votre portefeuille rapporte {perf} par an, moins que {indice} ({ecart} sur la même période).': 'Your portfolio returns {perf} a year, less than {indice} ({ecart} over the same period).',
    'Aucun point de vigilance dans le diagnostic des expositions.': 'No point to watch in the exposure diagnosis.',
    'Le solde espèces est négatif, ajoutez vos versements (« Ajouter des opérations ») ou saisissez le solde au crayon ✏️.': 'The cash balance is negative: add your deposits ("Add transactions") or enter the balance with the ✏️ pencil.',
    "Rien d'urgent : continuez vos versements réguliers et revenez après vos prochains achats.": 'Nothing urgent: keep up your regular contributions and come back after your next purchases.',
    'Création ({operations} opérations)': 'Created ({operations} transactions)',
    'Ajout de {n} opération(s)': '{n} transaction(s) added',
    'Suppression de {n} opération(s)': '{n} transaction(s) deleted',
    "Correction d'opérations": 'Transactions corrected',
    'Annulation de la dernière modification': 'Last change undone',
    "Restauration d'une sauvegarde": 'Backup restored',
    'Lecture des opérations': 'Reading the transactions',
    'Téléchargement des cours (Yahoo Finance)': 'Downloading prices (Yahoo Finance)',
    'Conversion en euros': 'Converting to euros',
    'Classement des titres (pays, secteurs)': 'Classifying the securities (countries, sectors)',
    'Calcul des indicateurs de performance et de risque': 'Computing performance and risk indicators',
    'Type de compte inconnu.': 'Unknown account type.',
    'Sauvegarde introuvable.': 'Backup not found.',
    # Retours du 14/11/2026 : courbe par ligne, expositions
    "Courbe d'une ligne": 'Chart of one holding',
    "Choisissez un ETF ou une action : valeur, cours et PRU, ou comparaison à l'indice": 'Choose an ETF or a share: value, price and average cost, or comparison with the index',
    "Évolution d'une ligne": 'Change in one holding',
    "Valeur, cours et PRU, ou comparaison à l'indice": 'Value, price and average cost, or comparison with the index',
    'Courbe': 'Chart',
    'Cours et PRU': 'Price and average cost',
    'Tout le portefeuille': 'Whole portfolio',
    'Pas de cours pour cette ligne.': 'No prices for this holding.',
    'Vue': 'View',
    "Comparée à l'indice": 'Compared with the index',
    'vendue': 'sold',
    'Latente': 'Unrealized',
    'Réalisée': 'Realized',
    'Achat': 'Purchase',
    'Vente': 'Sale',
    'Le titre': 'The security',
    'Investi dans la ligne (au PRU)': 'Invested in the holding (at average cost)',
    'Valeur de la ligne': 'Value of the holding',
    'PRU (prix de revient)': 'Average cost (PRU)',
    'Plus grosse action : {nom} {poids}': 'Largest share: {nom} {poids}',
    'Aucune action en direct (ETF diversifiés)': 'No shares held directly (diversified ETFs)',
    'Biais domestique : la France représente {poids} de la poche actions ({monde} dans le marché mondial).': 'Home bias: France accounts for {poids} of the equity portion ({monde} in the world market).',
    'Latentes': 'Unrealized',
    'Réalisées': 'Realized',
    'Frais compte': 'Account fees',
    'Modifier': 'Edit',
    'À saisir ✏️ ci-dessous': 'To enter ✏️ below',
    'Négatif : versements manquants ? ✏️ ci-dessous': 'Negative: missing deposits? ✏️ below',
    # Retours du 10/11/2026 : gain total, solde saisi, solde insuffisant, titres à vérifier, signalement
    "Déjà dans le portefeuille (mis de côté) : {noms}. Vous pouvez les retirer de la zone d'envoi.": 'Already in the portfolio (set aside): {noms}. You can remove them from the upload area.',
    'Plus-values latentes (titres détenus, non encaissées) + plus-values réalisées (titres vendus) + dividendes − frais de compte': 'Unrealized gains (securities held, not cashed in) + realized gains (securities sold) + dividends − account fees',
    'Négatif : des versements manquent sans doute — corrigez-le avec le crayon ✏️ ci-dessous': 'Negative: some deposits are probably missing — correct it with the pencil ✏️ below',
    'Saisi le {date} · compte : {montant}': 'Entered on {date} · account: {montant}',
    'Inconnu : saisissez-le avec le crayon ✏️': 'Unknown: enter it with the pencil ✏️',
    'dont latentes': 'of which unrealized',
    '  · effet change': '  · currency effect',
    'dont réalisées': 'of which realized',
    'dividendes': 'dividends',
    'frais de compte': 'account fees',
    'Le solde des espèces est déjà négatif dans ce portefeuille (des versements manquent sans doute) : indiquez le solde disponible pour que le contrôle reprenne.': 'The cash balance is already negative in this portfolio (some deposits are probably missing): enter the available balance so the check can resume.',
    'Annuler cette opération': 'Cancel this transaction',
    "Indiquer le solde disponible avant l'opération": 'Enter the available balance before the transaction',
    'Solde disponible (€)': 'Available balance (€)',
    'à la date du': 'as of',
    'Enregistrer le solde': 'Save the balance',
    'Mettre ces fichiers de côté et revenir au portefeuille': 'Set these files aside and return to the portfolio',
    'Ce document est déjà dans votre portefeuille « {nom} » : rien à ajouter.': 'This document is already in your portfolio « {nom} »: nothing to add.',
    'Il faut au moins {montant} sur le compte le {date} pour couvrir les opérations suivantes.': 'At least {montant} is needed in the account on {date} to cover the following transactions.',
    'Indiquer le solde disponible (facultatif)': 'Enter the available balance (optional)',
    '(montants en devise convertis au taux du jour)': "(foreign-currency amounts converted at today's rate)",
    'Solde insuffisant : {nature} {titre} le {date} ({montant}) laisserait {solde} sur le compte.': 'Insufficient balance: {nature} {titre} on {date} ({montant}) would leave {solde} in the account.',
    "l'opération": 'the transaction',
    '{n} opération(s) écrites avec un code ISIN : ticker et nom du titre corrigés dans le portefeuille.': '{n} transaction(s) written with an ISIN code: ticker and security name corrected in the portfolio.',
    'Recopiez le solde disponible de votre relevé. Les achats, ventes, versements, retraits, dividendes et frais POSTÉRIEURS à cette date le feront varier automatiquement.': 'Copy the available balance from your statement. Purchases, sales, deposits, withdrawals, dividends and fees AFTER this date will update it automatically.',
    "Annulez cette modification ou indiquez d'abord le solde disponible avec le crayon ✏️ « Solde espèces ».": 'Cancel this change or first enter the available balance with the pencil ✏️ « Cash balance ».',
    'Indiquer vous-même le solde disponible sur le compte': 'Enter the available balance in the account yourself',
    'Solde espèces enregistré : {montant} au {date}.': 'Cash balance saved: {montant} as of {date}.',
    'Revenir au calcul automatique': 'Back to automatic calculation',
    "Solde saisi retiré : calcul d'après les versements et retraits.": 'Entered balance removed: calculated from deposits and withdrawals.',
    "l'achat de": 'the purchase of',
    'le retrait': 'the withdrawal',
    'les frais': 'the fees',
    'Titres à vérifier ({n})': 'Securities to check ({n})',
    'Mal reconnus : la région, le nom ou la diversification peuvent être faux': 'Poorly recognized: the region, name or diversification may be wrong',
    'Corriger': 'Correct',
    'Ticker Yahoo Finance (facultatif)': 'Yahoo Finance ticker (optional)',
    'Indice suivi (ETF)': 'Index tracked (ETF)',
    'Ex. ESE.PA, CACC.PA, AAPL : le code du titre sur Yahoo Finance (finance.yahoo.com)': "E.g. ESE.PA, CACC.PA, AAPL: the security's code on Yahoo Finance (finance.yahoo.com)",
    "Il donne la région et la composition de l'ETF": "It gives the ETF's region and composition",
    '{titre} corrigé.': '{titre} corrected.',
    '— (action, ou inconnu)': '— (share, or unknown)',
    'Écrivez votre question ou votre problème : il arrivera par e-mail au créateur du logiciel.': "Write your question or problem: it will reach the software's creator by e-mail.",
    'Sujet': 'Subject',
    'Votre message': 'Your message',
    'Joindre le diagnostic anonymisé': 'Attach the anonymized diagnostic',
    'Ouvrir dans ma messagerie': 'Open in my mail app',
    'Ouvrir dans Gmail': 'Open in Gmail',
    "Rien ne s'ouvre ? Copiez le message (icône en haut à droite du cadre) et envoyez-le à {contact}.": 'Nothing opens? Copy the message (icon at the top right of the box) and send it to {contact}.',
    "Que s'est-il passé ? Quel fichier, quel écran ? Ce que vous attendiez…": 'What happened? Which file, which screen? What you expected…',
    'Version du logiciel, erreurs affichées et fichier envoyé, sans données personnelles (nom, adresse, e-mail, téléphone, numéros de compte masqués).': 'Software version, errors shown and file uploaded, with no personal data (name, address, e-mail, phone, account numbers masked).',
    "Écrivez d'abord votre message.": 'Write your message first.',
    'Voir le diagnostic joint': 'See the attached diagnostic',
    'Télécharger le diagnostic complet': 'Download the full diagnostic',
    "Problème d'import (PDF, Excel, CSV)": 'Import problem (PDF, Excel, CSV)',
    "Erreur de calcul ou d'affichage": 'Calculation or display error',
    'Question': 'Question',
    "Suggestion d'amélioration": 'Improvement suggestion',
    'Autre': 'Other',
    'Titre non reconnu : code ISIN au lieu du ticker': 'Security not recognized: ISIN code instead of the ticker',
    'Nom du titre inconnu': 'Unknown security name',
    'Indice suivi inconnu : région à préciser': 'Tracked index unknown: region to be specified',
    'Titre non classé': 'Unclassified security',
    "Ajouté(s) au portefeuille : {noms}. Vous pouvez les retirer de la zone d'envoi.": 'Added to the portfolio: {noms}. You can remove them from the upload area.',
    'Ajouter à « {nom} »': 'Add to « {nom} »',
    "{n} mouvement(s) d'espèces ajouté(s) à « {nom} ».": '{n} cash movement(s) added to « {nom} ».',
    "Mouvements d'espèces": 'Cash movements',
    '{n} opération(s) : versements, retraits ou frais, sans achat ni vente de titres': '{n} transaction(s): deposits, withdrawals or fees, with no purchase or sale of securities',
    "Ces documents ne contiennent aucun achat ni vente : il n'y a pas de portefeuille de titres à analyser. Ajoutez-les au portefeuille qui contient vos achats et ventes : ils compteront dans son solde en espèces et ses frais.": 'These documents contain no purchase or sale: there is no portfolio of securities to analyze. Add them to the portfolio that holds your purchases and sales: they will count in its cash balance and fees.',
    '{n} mouvement(s) déjà dans ce portefeuille : non ajouté(s) une deuxième fois.': '{n} movement(s) already in this portfolio: not added a second time.',
    "Choisissez d'abord votre portefeuille dans la liste de la barre latérale (ou envoyez-le en même temps que ces documents).": 'First choose your portfolio in the sidebar list (or upload it together with these documents).',
    'Libellé': 'Label',
    'Négatif : des versements manquent sans doute': 'Negative: some deposits are probably missing',
    "Un solde en espèces négatif signifie qu'il manque des versements : importez les relevés ou avis d'opération de vos versements (ou ajoutez-les dans « Ajouter des opérations »).": 'A negative cash balance means some deposits are missing: import the statements or transaction notices of your deposits (or add them in « Add transactions »).',
    # Espèces, plus-values réalisées / latentes, frais, montant total (retours du 09/11/2026)
    '+/- value latente': 'Unrealized +/-',
    '+/- value latente %': 'Unrealized +/- %',
    '+/- value réalisée': 'Realized +/-',
    'Aucun versement importé': 'No deposit imported',
    'Courtage des achats et ventes': 'Brokerage on purchases and sales',
    "Courtage et frais payés sur les achats et ventes de ce titre, depuis l'origine": 'Brokerage and fees paid on purchases and sales of this security, since inception',
    'Droits de garde, prélèvements sociaux…': 'Custody fees, social levies…',
    'Encaissée sur les ventes déjà faites de ce titre (frais de vente déduits)': 'Cashed in on the sales already made of this security (selling fees deducted)',
    'Espèces : {solde} sur le compte (versements {v}, retraits {r}, frais de compte {f}).': 'Cash: {solde} in the account (deposits {v}, withdrawals {r}, account fees {f}).',
    'Frais de compte et prélèvements': 'Account fees and levies',
    'Frais de transaction': 'Transaction fees',
    'Latentes + réalisées (hors dividendes)': 'Unrealized + realized (excluding dividends)',
    "Lignes FRAIS : débits d'espèces sans titre (relevés du compte)": 'FEES lines: cash debits with no security (account statements)',
    'Non encaissée : quantité détenue × (cours − PRU)': 'Not cashed in: quantity held × (price − average cost)',
    'Plus-values latentes + plus-values réalisées + dividendes − frais de compte': 'Unrealized gains + realized gains + dividends − account fees',
    'Plus-values réalisées sur les lignes entièrement vendues': 'Realized gains on fully sold positions',
    'Pour chaque vente : quantité vendue × (prix de vente − PRU) − frais de vente': 'For each sale: quantity sold × (sale price − average cost) − selling fees',
    "Quantité détenue × (cours − PRU) : ce que rapporterait une vente aujourd'hui": 'Quantity held × (price − average cost): what selling today would bring',
    'Solde espèces': 'Cash balance',
    'Titres vendus': 'Sold securities',
    'Total des plus-values': 'Total gains',
    'Valeur du compte : {montant}': 'Account value: {montant}',
    "Versements − retraits − achats + ventes + dividendes − frais. Connu seulement si les versements d'espèces sont dans le fichier (relevés ou avis d'opération du compte).": 'Deposits − withdrawals − purchases + sales + dividends − fees. Known only if the cash deposits are in the file (account statements or transaction notices).',
    'titres détenus · non encaissées': 'securities held · not cashed in',
    'titres vendus · encaissées': 'securities sold · cashed in',
    'Indiquez le montant dans « prix ».': 'Enter the amount in « price ».',
    "Versement, retrait, frais : mouvements d'espèces du compte (sans titre : le montant va dans « prix »)": 'Deposit, withdrawal, fees: cash movements of the account (no security: the amount goes in « price »)',
    'Analyser le portefeuille sans ce fichier': 'Analyze the portfolio without this file',
    'Fichiers non lus, laissés de côté : {noms}.': 'Unread files, set aside: {noms}.',
    'Laisser ce fichier de côté': 'Set this file aside',
    'Les fichiers non lus sont laissés de côté ; vous pourrez y revenir depuis la barre latérale.': 'Unread files are set aside; you can come back to them from the sidebar.',
    'Revenir aux fichiers non lus': 'Back to unread files',
    '{nom} : laissé de côté.': '{nom}: set aside.',
    'Achat : −(quantité × prix + frais) · vente : quantité × prix − frais · dividende : net reçu · versement + · retrait et frais −': 'Purchase: −(quantity × price + fees) · sale: quantity × price − fees · dividend: net received · deposit + · withdrawal and fees −',
    'Montant total (€)': 'Total amount (€)',
    "Prix d'un titre ; pour un dividende, un versement, un retrait ou des frais : le montant de l'opération": 'Price of one security; for a dividend, a deposit, a withdrawal or fees: the amount of the transaction',
    'Prix unitaire (€)': 'Unit price (€)',
    "Actions, obligations, or… depuis l'ouverture, titres vendus compris": 'Equities, bonds, gold… since inception, sold securities included',
    'Ancienneté : PEA {pea} ans · assurance-vie {av} ans': 'Age: PEA {pea} years · life insurance {av} years',
    "C'est elle qui compte pour les 5 ans du PEA, pas la date du premier ordre": "This is the date that counts for the PEA's 5 years, not the date of the first order",
    "C'est elle qui compte pour les 8 ans de l'assurance-vie, pas la date du premier versement en bourse": "This is the date that counts for the life insurance's 8 years, not the date of the first investment",
    'Classement des titres indisponible.': 'Classification of securities unavailable.',
    'Contribution': 'Contribution',
    "Date d'ouverture du PEA": 'PEA opening date',
    "Date de souscription de l'assurance-vie": 'Life insurance subscription date',
    'Depuis le {date} · Dietz modifiée': 'Since {date} · modified Dietz',
    'Gain rapporté au capital moyen engagé dans le groupe (méthode de Dietz modifiée)': 'Gain relative to the average capital invested in the group (modified Dietz method)',
    "Lecture : le rendement d'un groupe rapporte son gain au capital moyen qui y a été engagé ; sa contribution est la part de la performance du portefeuille qu'il a apportée. Un groupe peut avoir un bon rendement mais une petite contribution s'il pèse peu.": "How to read: a group's return relates its gain to the average capital invested in it; its contribution is the share of the portfolio's performance it brought. A group can have a good return but a small contribution if it weighs little.",
    'Les ETF sont classés selon leur indice suivi (« ETF diversifié » pour un indice large)': 'ETFs are classified by the index they track (« Diversified ETF » for a broad index)',
    'Meilleur secteur': 'Best sector',
    'Meilleure classe': 'Best asset class',
    "Par secteur d'activité": 'By business sector',
    "Part de la performance du portefeuille apportée par le groupe : les contributions s'additionnent": "Share of the portfolio's performance brought by the group: contributions add up",
    'Performance par classe et secteur': 'Performance by asset class and sector',
    'Plus-values latentes et réalisées, dividendes nets, frais déduits': 'Unrealised and realised gains, net dividends, fees deducted',
    'Premier ordre le {date} · taux 2026': 'First order on {date} · 2026 rates',
    'Rendement': 'Return',
    'Rendement du portefeuille': 'Portfolio return',
    'Secteur le plus pénalisant': 'Most penalising sector',
    "Somme des contributions de toutes les classes d'actifs": 'Sum of the contributions of all asset classes',
    "{ticker} : le cours fait un bond de ×{f} le {date} sans que Yahoo Finance l'ait ajusté (regroupement d'actions). Les cours d'avant cette date ont été ramenés dans les nouvelles unités pour les calculs.": '{ticker}: the price jumps ×{f} on {date} without Yahoo Finance adjusting it (reverse split). Prices before that date were brought into the new units for the calculations.',
    'Annuler': 'Cancel',
    "Portefeuille récent : moins de 20 jours de cotation. La projection part d'hypothèses par défaut (rendement 6 %, volatilité 15 % par an), à ajuster ci-dessous.": 'Recent portfolio: fewer than 20 trading days. The projection starts from default assumptions (6% return, 15% volatility per year), to be adjusted below.',
    "L'optimisation s'appuie sur les rendements passés des titres : elle sera disponible après au moins 20 jours de cotation depuis le premier achat.": "Optimisation relies on the securities' past returns: it will be available after at least 20 trading days since the first purchase.",
    "Portefeuille récent ({n} jour(s) de cotation depuis le premier achat) : la valeur et les plus-values sont à jour, mais la performance annualisée, la volatilité, la VaR et les ratios ne seront significatifs qu'après quelques semaines.": 'Recent portfolio ({n} trading day(s) since the first purchase): value and gains are up to date, but annualised performance, volatility, VaR and ratios will only be meaningful after a few weeks.',
    "Relevé d'activité Interactive Brokers reconnu : achats, ventes et dividendes (retenue à la source en frais).": 'Interactive Brokers activity statement recognised: purchases, sales and dividends (withholding tax as fees).',
    'Lignes ignorées : {detail}.': 'Lines ignored: {detail}.',
    'annulée': 'cancelled',
    'change (Forex)': 'currency exchange (Forex)',
    'correction de dividende (déduite)': 'dividend correction (deducted)',
    "{part} du portefeuille est investi via des ETF éligibles au PEA par réplication synthétique (swap) : juridiquement, ils détiennent des actions européennes, mais un contrat d'échange leur donne la performance de leur indice. L'analyse retient donc l'exposition réelle à l'indice (États-Unis, Asie, émergents…) : un PEA plus exposé aux États-Unis ou à l'Asie qu'à l'Europe est normal avec ces ETF, et reste conforme au PEA. Risque propre : la contrepartie du swap, limitée à 10 % de l'actif du fonds par la réglementation européenne (UCITS).": "{part} of the portfolio is invested through PEA-eligible ETFs using synthetic replication (swap): legally they hold European shares, but a swap contract gives them the performance of their index. The analysis therefore uses the real exposure to the index (United States, Asia, emerging markets…): a PEA more exposed to the United States or Asia than to Europe is normal with these ETFs, and remains PEA-compliant. Specific risk: the swap counterparty, capped at 10% of the fund's assets by European rules (UCITS).",
    'Cours en direct · sources de secours (Yahoo Finance injoignable)': 'Live prices · backup sources (Yahoo Finance unreachable)',
    'Sources de secours : {sources}': 'Backup sources: {sources}',
    'Signaler un problème': 'Report a problem',
    "Un fichier texte qui dit ce qui a coincé, sans données personnelles (nom, adresse, e-mail, téléphone, numéros de compte masqués). Relisez-le, puis envoyez-le au créateur du logiciel : rien n'est envoyé automatiquement.": 'A text file that says what went wrong, without personal data (name, address, e-mail, phone and account numbers are masked). Read it, then send it to the creator of the software: nothing is sent automatically.',
    'Préparer le diagnostic': 'Prepare the diagnostic',
    'Télécharger le diagnostic': 'Download the diagnostic',
    'suite dans le fichier': 'continued in the file',
    'À envoyer à : {contact}': 'Send it to: {contact}',
    "À envoyer à la personne qui vous a transmis l'application.": 'Send it to the person who gave you the application.',
    'Version {version}': 'Version {version}',
    'Abattement assurance-vie, couple (€)': 'Life insurance allowance, couple (€)',
    'Abattement assurance-vie, personne seule (€)': 'Life insurance allowance, single person (€)',
    'Impôt assurance-vie après 8 ans': 'Life insurance tax after 8 years',
    'Impôt sur le revenu (flat tax)': 'Income tax (flat tax)',
    "Modifier les taux d'imposition": 'Change the tax rates',
    "Pour une simulation, ou si la loi a changé avant la prochaine version de l'application.": 'For a simulation, or if the law changed before the next version of the application.',
    'Prélèvements sociaux (CTO, PEA)': 'Social contributions (CTO, PEA)',
    'Prélèvements sociaux (assurance-vie)': 'Social contributions (life insurance)',
    'Revenir aux taux légaux': 'Back to the legal rates',
    'Taux en vigueur au {date} (source : {source}) : {taux}.': 'Rates in force on {date} (source: {source}): {taux}.',
    'loi n° 2025-1403 du 30 décembre 2025 de financement de la sécurité sociale pour 2026': 'French social security financing act for 2026 (law no. 2025-1403 of 30 December 2025)',
    'Taux personnalisés (simulation) : {taux}. Les taux légaux sont rétablis avec « Revenir aux taux légaux ».': 'Custom rates (simulation): {taux}. The legal rates are restored with "Back to the legal rates".',
    "Cette version de l'application a plus d'un an : les taux d'imposition ont peut-être changé. Vérifiez-les sur impots.gouv.fr, installez la dernière version, ou modifiez-les ci-dessus.": 'This version of the application is more than a year old: tax rates may have changed. Check them on impots.gouv.fr, install the latest version, or change them above.',
    'Casino Guichard-Perrachon : regroupement de 100 actions anciennes en 1 nouvelle, le 14/06/2024': 'Casino Guichard-Perrachon: reverse split of 100 old shares into 1 new share on 14/06/2024',
    'Atos : regroupement de 10 000 actions anciennes en 1 nouvelle, le 24/04/2025': 'Atos: reverse split of 10,000 old shares into 1 new share on 24/04/2025',
    'ORPEA (devenu emeis) : regroupement de 1 000 actions anciennes en 1 nouvelle, le 22/03/2024': 'ORPEA (now emeis): reverse split of 1,000 old shares into 1 new share on 22/03/2024',
    "{nom} : {k} opération(s) d'avant cette date ramenée(s) dans les nouvelles unités pour les calculs (quantité × {f}, prix ÷ {f}). Votre fichier n'est pas modifié.": '{nom}: {k} transaction(s) before that date brought into the new units for the calculations (quantity × {f}, price ÷ {f}). Your file is not changed.',
    "{nom} ({ticker}) vaut {multiple:.0f} fois son prix de revient ({valeur} € pour {investi} € investis). C'est presque toujours un regroupement ou une division d'actions non appliqué, pas une vraie hausse : vérifiez la quantité détenue (avis d'opération sur titres de votre courtier) et corrigez-la avec « Modifier les opérations » dans l'onglet « Transactions ».": '{nom} ({ticker}) is worth {multiple:.0f} times its cost ({valeur} € for {investi} € invested). This is almost always a split or reverse split that was not applied, not a real rise: check the quantity held (your broker\'s corporate action notice) and correct it with "Edit transactions" in the "Transactions" tab.',
    'Abandonner la lecture de ce fichier et revenir au portefeuille affiché avant': 'Give up reading this file and go back to the portfolio shown before',
    'Lecture annulée : {nom}': 'Reading cancelled: {nom}',
    'Reprendre': 'Resume',
    'Relire ce fichier': 'Read this file again',
    "{nature} constaté d'après les cours (date exacte inconnue) : {parite} — {n} opération(s) à convertir, jusqu'au {date}.": '{nature} found from the prices (exact date unknown): {parite} — {n} transaction(s) to convert, up to {date}.',
    "Division ou regroupement d'actions détecté": 'Stock split or reverse split detected',
    'Dividendes bruts': 'Gross dividends',
    'Retenues sur dividendes': 'Amounts withheld on dividends',
    'Dont effet change': 'Of which currency effect',
    'Cache local (Yahoo Finance injoignable)': 'Local cache (Yahoo Finance unavailable)',
    'Cache local du {date} (Yahoo Finance injoignable)': 'Local cache of {date} (Yahoo Finance unavailable)',
    "Effet change : ce que la variation des devises a fait gagner ou perdre sur les titres cotés hors de la zone euro (détail dans l'onglet « Positions »)": 'Currency effect: what exchange-rate moves have gained or lost on securities listed outside the euro area (details in the « Positions » tab)',
    "Montant net = brut − retenue à la source et prélèvements (colonne « frais » d'une ligne DIVIDENDE)": 'Net amount = gross − withholding tax and levies (« frais » column of a DIVIDENDE line)',
    'Montants perçus': 'Amounts received',
    'Nets · brut {brut} · retenues {retenues}': 'Net · gross {brut} · withheld {retenues}',
    'Yahoo Finance (en direct)': 'Yahoo Finance (live)',
    'dont effet change {montant}': 'of which currency effect {montant}',
    'Hors ligne · cours du {date}': 'Offline · prices of {date}',
    '1 € en devise : taux moyen des achats encore détenus': '€1 in currency: average rate of the purchases still held',
    "1 € en devise aujourd'hui": '€1 in currency today',
    "1 € en devise, le jour de l'opération (taux utilisé pour la conversion en euros)": '€1 in currency on the transaction date (rate used for the conversion into euros)',
    'Ajuster les opérations de {ticker}': 'Adjust the {ticker} transactions',
    "Division d'actions détectée": 'Stock split detected',
    'Effet change': 'Currency effect',
    "Effet change = quantité × cours en devise × (1 / taux actuel − 1 / taux à l'achat). Une devise qui baisse face à l'euro (taux qui monte) donne un effet change négatif.": 'Currency effect = quantity × price in currency × (1 / current rate − 1 / purchase rate). A currency falling against the euro (rising rate) gives a negative currency effect.',
    'Effet marché': 'Market effect',
    'Effet marché et effet change': 'Market effect and currency effect',
    "Gain du titre dans sa devise, compté au taux d'achat (frais d'achat déduits)": 'Gain of the security in its currency, valued at the purchase rate (purchase fees deducted)',
    "Gain ou perte dû à la variation de la devise depuis l'achat": "Gain or loss due to the currency's move since purchase",
    "Pour un calcul juste, répartissez le prix de revient de la société d'origine entre les deux titres selon la clé publiée par l'émetteur, avec « Modifier les opérations » dans l'onglet « Transactions ».": 'For a correct calculation, split the cost price of the original company between the two securities using the ratio published by the issuer, with « Edit transactions » in the « Transactions » tab.',
    'Taux actuel': 'Current rate',
    'Taux de change': 'Exchange rate',
    "Taux à l'achat": 'Purchase rate',
    'Titres cotés hors zone euro · effet change total {change}, effet marché {marche}': 'Securities listed outside the euro area · total currency effect {change}, market effect {marche}',
    "Titres reçus sans prix d'achat (scission, attribution gratuite ?)": 'Securities received without a purchase price (spin-off, free allotment?)',
    'Téléchargez le fichier mis à jour pour le garder.': 'Download the updated file to keep it.',
    "Vos prix d'achat d'avant cette date sont dans les anciennes unités, alors que les cours de Yahoo Finance sont ajustés : quantités, valeur et plus-values sont faussées. Ajuster convertit ces opérations (quantité × facteur, prix ÷ facteur) ; le montant investi ne change pas.": 'Your purchase prices before this date are in the old units, whereas Yahoo Finance prices are adjusted: quantities, value and gains are distorted. Adjusting converts these transactions (quantity × factor, price ÷ factor); the amount invested does not change.',
    '{nature} le {date} : {parite} ({n} opération(s) antérieure(s)).': '{nature} on {date}: {parite} ({n} earlier transaction(s)).',
    '{nom} ({ticker}) : vente de {q:g} titre(s) le {date} sans achat enregistré — comptés reçus à un prix de revient nul.': '{nom} ({ticker}): sale of {q:g} share(s) on {date} with no purchase recorded — counted as received at a zero cost price.',
    "{nom} ({ticker}) : {q:g} titre(s) détenu(s) sans prix d'achat (PRU de 0) — toute sa valeur compte comme plus-value.": '{nom} ({ticker}): {q:g} share(s) held without a purchase price (cost price of 0) — its whole value counts as a gain.',
    "{n} opération(s) de {ticker} ajustée(s) (division d'actions).": '{n} {ticker} transaction(s) adjusted (stock split).',
    "Photo ou capture d'écran : redressement puis lecture par reconnaissance de caractères (environ 10 à 30 secondes)...": 'Photo or screenshot: straightening then character recognition (about 10 to 30 seconds)...',
    "Photo redressée d'après les 4 coins que vous avez indiqués.": 'Photo straightened using the 4 corners you indicated.',
    'Photo : feuille trouvée et redressée automatiquement.': 'Photo: sheet found and straightened automatically.',
    'Photo mal lue ? Indiquez les 4 coins de la feuille': 'Photo misread? Indicate the 4 corners of the sheet',
    "Dans l'ordre : haut gauche, haut droit, bas droit, bas gauche. La photo sera remise à plat puis relue.": 'In this order: top left, top right, bottom right, bottom left. The photo will be flattened then read again.',
    'Cliquez sur le coin {coin}.': 'Click the {coin} corner.',
    'haut gauche': 'top left',
    'haut droit': 'top right',
    'bas droit': 'bottom right',
    'bas gauche': 'bottom left',
    'Horizontal (%)': 'Horizontal (%)',
    'Vertical (%)': 'Vertical (%)',
    'Recommencer': 'Start again',
    'Redresser et relire': 'Straighten and read again',
    # ------------------------------------------------------------------
    # Barre latérale et en-tête
    # ------------------------------------------------------------------
    "Suivi de portefeuille": "Portfolio tracking",
    "Outil de suivi de portefeuille": "Portfolio tracking tool",
    "Gestion de portefeuille": "Portfolio management",
    "Espace de travail": "Workspace",
    "Analyse du portefeuille": "Portfolio analysis",
    "Conseil patrimonial": "Wealth advisory",
    "Gestion d'actifs": "Asset management",
    "Performance, risque, optimisation, projection": "Performance, risk, optimisation, projection",
    "Profil client, fiscalité, stress tests": "Client profile, taxation, stress tests",
    "Attribution, budget de risque, backtest": "Attribution, risk budget, backtest",
    "Données": "Data",
    "Portefeuille": "Portfolio",
    "Mon portefeuille": "My portfolio",
    "Portefeuille actions monde": "Global equity portfolio",
    "Portefeuille diversifié (multi-actifs)": "Diversified portfolio (multi-asset)",
    "Fichiers data/transactions*.csv du projet": "Project files data/transactions*.csv",
    "Ou envoyer un autre fichier (CSV ou Excel)": "Or upload another file (CSV or Excel)",
    "Colonnes : date, type (ACHAT, VENTE, DIVIDENDE), ticker (code Yahoo Finance), nom, quantite, prix, frais. "
    "CSV à virgules ou à points-virgules, ou fichier Excel. Prioritaire sur le portefeuille choisi ci-dessus.":
        "Columns: date, type (ACHAT/BUY, VENTE/SELL, DIVIDENDE/DIVIDEND), ticker (Yahoo Finance code), nom (name), "
        "quantite (quantity), prix (price), frais (fees). Comma- or semicolon-separated CSV, or Excel file. "
        "Takes priority over the portfolio selected above.",
    "Télécharger un modèle de fichier": "Download a template file",
    "Paramètres d'analyse": "Analysis settings",
    "Indice de référence": "Benchmark index",
    "MSCI World (ETF CW8, dividendes réinvestis)": "MSCI World (CW8 ETF, dividends reinvested)",
    "S&P 500 (ETF ESE, dividendes réinvestis)": "S&P 500 (ESE ETF, dividends reinvested)",
    "CAC 40 (hors dividendes)": "CAC 40 (price index, excl. dividends)",
    "Euro Stoxx 50 (hors dividendes)": "Euro Stoxx 50 (price index, excl. dividends)",
    "Taux sans risque (% par an)": "Risk-free rate (% per year)",
    "Taux de la facilité de dépôt de la BCE : 2,50 % depuis le 16/09/2026":
        "ECB deposit facility rate: 2.50% since 16 Sep 2026",
    "Niveau de confiance de la VaR": "VaR confidence level",
    "Actualiser les cours": "Refresh prices",
    "Aucun fichier de transactions : envoyez un fichier CSV depuis la barre latérale.":
        "No transactions file: upload a CSV file from the sidebar.",
    "Récupération des cours et calcul des indicateurs...": "Fetching prices and computing indicators...",
    "Impossible d'analyser le portefeuille : {erreur}": "Unable to analyse the portfolio: {erreur}",
    "Informations": "Information",
    "Fichier": "File",
    "Opérations": "Transactions",
    "Période": "Period",
    "Cours": "Prices",
    "1 € en {devise}": "€1 in {devise}",
    "Taux de change ({n})": "Exchange rates ({n})",
    "Parcourir": "Browse",
    "Aide": "Help",
    "PDF image : lecture par reconnaissance de caractères ({n} page(s), environ 10 à 30 secondes par page)...": "Image PDF: reading by character recognition ({n} page(s), about 10 to 30 seconds per page)...",
    "Colonnes : date, type (ACHAT, VENTE, DIVIDENDE), ticker (code Yahoo Finance), nom, quantite, prix, frais. CSV à virgules ou à points-virgules, fichier Excel, ou PDF (relevé d'opérations, avis d'opéré, relevé de portefeuille), ou photo / capture d'écran d'un avis (JPG, PNG). Plusieurs fichiers à la fois : leurs opérations sont réunies. Prioritaire sur le portefeuille choisi ci-dessus.":
        "Columns: date, type (ACHAT/BUY, VENTE/SELL, DIVIDENDE/DIVIDEND), ticker (Yahoo Finance code), nom (name), quantite (quantity), prix (price), frais (fees). Comma- or semicolon-separated CSV, Excel file, or PDF (transaction statement, trade confirmation, portfolio statement), or photo / screenshot of a trade confirmation (JPG, PNG). Several files at once: their transactions are combined. Takes priority over the portfolio selected above.",
    "1 ancienne → {n} nouvelles": "1 old → {n} new",
    "Analyser les {n} opération(s) déjà lues": "Analyse the {n} transaction(s) already read",
    "Appliquer aux opérations antérieures": "Apply to earlier transactions",
    "Aucune opération de ce titre avant cette date : rien à ajuster.": "No transaction in this security before that date: nothing to adjust.",
    "Avis d'opéré PDF lu avec le modèle appris lors d'une saisie précédente : vérifiez l'opération (onglet « Transactions »).": "PDF trade confirmation read with the model learned from a previous entry: please check the transaction (\"Transactions\" tab).",
    "Cours de clôture de {ticker} le {date} : {cours} (Yahoo Finance) — le prix unitaire doit en être proche.": "Closing price of {ticker} on {date}: {cours} (Yahoo Finance) — the unit price should be close to it.",
    "Division": "Split",
    "Regroupement": "Reverse split",
    "En attente : {noms}.": "Waiting: {noms}.",
    "Envoyez ce fichier seul pour ouvrir l'assistant d'import.": "Send this file on its own to open the import assistant.",
    "Fichiers envoyés": "Files sent",
    "Les {n} opération(s) antérieures seront converties (quantité × {f}, prix ÷ {f}), comme les cours de Yahoo Finance, déjà ajustés.": "The {n} earlier transaction(s) will be converted (quantity × {f}, price ÷ {f}), like Yahoo Finance prices, which are already adjusted.",
    "Mot de passe du PDF": "PDF password",
    "Opération sur titres": "Corporate action",
    "Ouvrir le PDF": "Open the PDF",
    "PDF protégé": "Protected PDF",
    "PDF protégé par un mot de passe : saisissez-le pour l'ouvrir (souvent indiqué dans le courriel de la banque : date de naissance, identifiant client…). Il n'est pas enregistré.": "Password-protected PDF: enter the password to open it (often given in the bank's e-mail: date of birth, customer ID…). It is not stored.",
    "Préparer un rapport anonymisé": "Prepare an anonymised report",
    "Relevé de portefeuille PDF : chaque position est reprise comme un achat au prix de revient (PRU), à la date du relevé ; la performance est donc mesurée à partir de cette date.": "PDF portfolio statement: each holding is entered as a purchase at its cost price (PRU), on the statement date; performance is therefore measured from that date.",
    "Texte lu, sans nom, adresse, e-mail, téléphone ni numéro de compte : à envoyer au créateur du logiciel pour qu'il améliore la lecture de ce type de document": "Text read, without name, address, e-mail, phone or account number: send it to the software's author so they can improve the reading of this type of document",
    "{isin} : le montant écrit ({montant}) ne correspond pas à quantité × cours ± frais ({calcul}) : vérifiez la quantité et le cours.": "{isin}: the amount written ({montant}) does not match quantity × price ± fees ({calcul}): check the quantity and the price.",
    "{nature} de {titre} ({ticker}) le {date} : {parite}.": "{nature} of {titre} ({ticker}) on {date}: {parite}.",
    "{n} anciennes → 1 nouvelle": "{n} old → 1 new",
    "{n} fichiers": "{n} files",
    "{n} fichiers : chacun est lu, puis toutes les opérations sont réunies dans un même portefeuille": "{n} files: each one is read, then all the transactions are combined into one portfolio",
    "{n} opération(s) de {ticker} ajustée(s).": "{n} transaction(s) of {ticker} adjusted.",
    "{n} opération(s) présente(s) dans deux fichiers comptée(s) une seule fois.": "{n} transaction(s) found in two files counted only once.",
    "{ticker} ({date}) : cours lu {ancien} remplacé par {nouveau}, la lecture qui correspond au cours de clôture du jour ({marche}).": "{ticker} ({date}): price read {ancien} replaced by {nouveau}, the reading that matches the day's closing price ({marche}).",
    "{ticker} : frais de {frais} pour un montant de {montant} (plus de 3 %) : vérifiez les frais.": "{ticker}: fees of {frais} for an amount of {montant} (more than 3%): check the fees.",
    "{ticker} : la même opération apparaît deux fois ({date}) : avis envoyé en double ?": "{ticker}: the same transaction appears twice ({date}): confirmation sent twice?",
    "{ticker} : opération datée d'un {jour} ({date}), jour sans bourse : vérifiez la date d'exécution.": "{ticker}: transaction dated on a {jour} ({date}), a non-trading day: check the execution date.",
    "lundi": "Monday",
    "mardi": "Tuesday",
    "mercredi": "Wednesday",
    "jeudi": "Thursday",
    "vendredi": "Friday",
    "samedi": "Saturday",
    "dimanche": "Sunday",
    "VaR à 95 % : perte qu'on ne dépasse pas 95 jours sur 100. Le niveau choisi vaut aussi pour le rapport PDF.":
        "95% VaR: the loss not exceeded on 95 days out of 100. The chosen level also applies to the PDF report.",
    "Texte lu dans le document": "Text read in the document",
    "Montant total reçu": "Total amount received",
    "Code ISIN trouvé dans le document, ou tapez un ticker (ex. MC.PA), un ISIN ou un nom": "ISIN code found in the document, or type a ticker (e.g. MC.PA), an ISIN or a name",
    "Courtage et taxes ; laissez vide s'il n'y en a pas": 'Brokerage and taxes; leave empty if there are none',
    "Contrôle : {q} × {p} = {m}": "Check: {q} × {p} = {m}",
    "La date est dans le futur.": "The date is in the future.",
    "Compléter l'opération": 'Complete the transaction',
    "Nombre de titres achetés ou vendus": "Number of securities bought or sold",
    "Date d'exécution": 'Execution date',
    "Indiquez le montant reçu.": "Enter the amount received.",
    "Ajouter cette opération": "Add this transaction",
    "{nom} : valeurs trouvées dans le document, à vérifier": "{nom}: values found in the document, to be checked",
    "Lecture du document...": "Reading the document...",
    "Indiquez la quantité et le cours.": "Enter the quantity and the price.",
    "Montant brut du dividende ou du coupon": "Gross amount of the dividend or coupon",
    "Choisir ou saisir": "Choose or type",
    "{n} opération(s) prête(s) pour ce fichier.": "{n} transaction(s) ready for this file.",
    "Analyser ces opérations": "Analyse these transactions",
    "Dates trouvées dans le document : {dates}": "Dates found in the document: {dates}",
    "Aucun texte lisible dans ce document : saisissez l'opération à la main.": 'No readable text in this document: enter the transaction by hand.',
    "Prix d'un titre, dans sa devise de cotation (trouvée : {devise})": 'Price of one security, in its trading currency (found: {devise})',
    "Opération non reconnue automatiquement dans ce PDF : complétez-la dans le formulaire « Compléter l'opération » (les valeurs trouvées sont proposées).":
        "Transaction not recognised automatically in this PDF: complete it in the \"Complete the transaction\" form (the values found are suggested).",
    "Le texte de ce PDF est « codé » (il s'affiche correctement mais ne peut pas être extrait) et aucun moteur de reconnaissance de caractères n'est installé. Complétez l'opération dans le formulaire, ou installez la reconnaissance de caractères (requirements-ocr.txt).":
        "The text of this PDF is \"encoded\" (it displays correctly but cannot be extracted) and no character recognition engine is installed. Complete the transaction in the form, or install character recognition (requirements-ocr.txt).",
    "Avis d'opéré PDF lu d'après son contenu (quantité × cours = montant) : vérifiez l'opération (onglet « Transactions »).":
        "PDF trade confirmation read from its content (quantity × price = amount): please check the transaction (\"Transactions\" tab).",
    "Poser une question sur le logiciel": "Ask a question about the software",
    "Une question ?": "Any question?",
    "Réponses tirées du manuel · hors connexion": "Answers from the manual · offline",
    "Votre question": "Your question",
    "Envoyer": "Send",
    "Vos questions précédentes": "Your previous questions",
    "Lire la fiche complète": "Read the full article",
    "Aller à l'écran": "Go to the screen",
    "Je n'ai pas trouvé de réponse sûre dans le manuel. Essayez d'autres mots ou une des fiches proches. Votre question est notée (sur cet ordinateur uniquement).": "I could not find a reliable answer in the manual. Try other words or one of the closest articles. Your question has been noted (on this computer only).",
    "ou glisser un fichier ici": "or drop a file here",
    "Rapport": "Report",
    "Préparer le rapport PDF": "Prepare the PDF report",
    "Le rapport PDF est rédigé en français.": "The PDF report is written in French.",
    "Génération du rapport...": "Generating the report...",
    "Installer reportlab : python -m pip install reportlab": "Install reportlab: python -m pip install reportlab",
    "Télécharger le rapport": "Download the report",
    "Méthodologie": "Methodology",
    "- **TWR** : rendement pondéré par le temps, neutre vis-à-vis des apports.\n"
    "- **TRI** : taux de rendement interne des flux de l'investisseur.\n"
    "- **Volatilité** : écart-type quotidien × √252.\n"
    "- **VaR / CVaR** : méthode historique, horizon 1 jour.\n"
    "- **Markowitz** : optimisation SLSQP, sans vente à découvert.\n\n"
    "Détails dans le fichier README.md du projet.":
        "- **TWR**: time-weighted return, neutral to cash flows.\n"
        "- **IRR**: internal rate of return of the investor's cash flows.\n"
        "- **Volatility**: daily standard deviation × √252.\n"
        "- **VaR / CVaR**: historical method, 1-day horizon.\n"
        "- **Markowitz**: SLSQP optimisation, no short selling.\n\n"
        "Details in the project's README.md file (in French).",
    "Du {debut} au {fin}  ·  {n} lignes  ·  Référence : {indice}":
        "From {debut} to {fin}  ·  {n} holdings  ·  Benchmark: {indice}",
    "Cours en direct · Yahoo Finance": "Live prices · Yahoo Finance",
    "Cours en cache (hors ligne)": "Cached prices (offline)",
    "Données au {date}": "Data as of {date}",
    "Données de marché : Yahoo Finance · Taux sans risque : BCE · "
    "Outil pédagogique réalisé dans le cadre du Master G2C — ne constitue pas un conseil en investissement.":
        "Market data: Yahoo Finance · Risk-free rate: ECB · "
        "Educational tool developed as part of the Master G2C — not investment advice.",

    # ------------------------------------------------------------------
    # Chiffres clés
    # ------------------------------------------------------------------
    "Valeur actuelle": "Current value",
    "Investi au PRU : {montant}": "Invested at average cost: {montant}",
    "Quantité × dernier cours, pour chaque ligne détenue": "Quantity × last price, for each holding",
    "Gain total": "Total gain",
    " sur le capital investi": " on invested capital",
    "Plus-values latentes + plus-values réalisées + dividendes": "Unrealised gains + realised gains + dividends",
    "Perf. annualisée": "Annualised return",
    "TWR total {valeur}": "Total TWR {valeur}",
    "Rendement pondéré par le temps (TWR) : mesure la qualité des choix, hors effet des apports":
        "Time-weighted return (TWR): measures the quality of decisions, excluding the effect of cash flows",
    "Volatilité": "Volatility",
    "Écart-type des rendements quotidiens × √252": "Standard deviation of daily returns × √252",
    "Ratio de Sharpe : (rendement − taux sans risque) / volatilité":
        "Sharpe ratio: (return − risk-free rate) / volatility",
    "Le {date}": "On {date}",
    "Pire baisse depuis un plus haut": "Worst decline from a peak",

    # ------------------------------------------------------------------
    # Onglets de l'analyse
    # ------------------------------------------------------------------
    "Vue d'ensemble": "Overview",
    "Positions": "Holdings",
    "Performance": "Performance",
    "Risque": "Risk",
    "Optimisation": "Optimisation",
    "Projection": "Projection",
    "Transactions": "Transactions",

    # Vue d'ensemble
    "Évolution du portefeuille": "Portfolio value over time",
    "Valeur de marché et capital investi (apports nets)": "Market value and invested capital (net contributions)",
    "Répartition": "Allocation",
    "Poids de chaque ligne dans la valeur totale": "Weight of each holding in total value",
    "Par classe d'actifs": "By asset class",
    "Par région": "By region",
    "Par secteur": "By sector",
    "{n} groupes · poids en % de la valeur": "{n} groups · weight in % of value",
    "Plus-values latentes": "Unrealised gains",
    "non réalisées": "unrealised",
    "Plus-values réalisées": "Realised gains",
    "encaissées": "realised",
    "Dividendes et coupons": "Dividends and coupons",
    "Montants bruts perçus": "Gross amounts received",
    "Frais de courtage": "Brokerage fees",
    "Depuis l'origine": "Since inception",

    # Positions
    "Positions détenues": "Current holdings",
    "Cliquer sur un titre de colonne pour trier": "Click a column header to sort",
    "Titre": "Security",
    "Classe": "Asset class",
    "Région": "Region",
    "Secteur": "Sector",
    "Devise": "Currency",
    "Devise de cotation (montants convertis en euros)": "Trading currency (amounts converted into euros)",
    "Quantité": "Quantity",
    "PRU": "Avg. cost",
    "Valeur": "Value",
    "+/- value": "Gain / loss",
    "+/- value %": "Gain / loss %",
    "Poids": "Weight",
    "Dividendes": "Dividends",
    "Plus-values latentes par ligne": "Unrealised gains by holding",
    "En euros, au dernier cours connu": "In euros, at the last known price",

    # Performance
    "TWR total": "Total TWR",
    "Depuis le {date}": "Since {date}",
    "TWR annualisé": "Annualised TWR",
    "Base 365 jours": "365-day basis",
    "TRI annuel": "Annual IRR",
    "Rendement de l'argent investi": "Money-weighted return",
    "Taux de rendement interne : dépend du calendrier des apports":
        "Internal rate of return: depends on the timing of contributions",
    "Écart avec {indice}": "Difference vs {indice}",
    "surperformance": "outperformance",
    "sous-performance": "underperformance",
    "TWR du portefeuille − TWR de l'indice, sur la même période":
        "Portfolio TWR − index TWR, over the same period",
    "Portefeuille et {indice}": "Portfolio and {indice}",
    "Base 100 à la première date commune": "Rebased to 100 at the first common date",
    "Rendement par année civile": "Calendar-year returns",
    "TWR du portefeuille et de l'indice": "TWR of the portfolio and the index",
    "Du plus haut du {sommet} au plus bas du {creux} · ": "From the peak on {sommet} to the trough on {creux} · ",
    "plus haut non retrouvé": "peak not yet recovered",
    "retrouvé le {date}": "recovered on {date}",
    "Bêta": "Beta",
    "1 = comme l'indice": "1 = same as the index",
    "Sensibilité du portefeuille aux mouvements de l'indice": "Sensitivity of the portfolio to index movements",
    "Alpha de Jensen": "Jensen's alpha",
    "annuel": "annual",
    "Performance non expliquée par l'exposition au marché (MEDAF)":
        "Performance not explained by market exposure (CAPM)",
    "Corrélation": "Correlation",
    "Avec {indice}": "With {indice}",
    "Annualisée": "Annualised",
    "Volatilité de l'écart de rendement avec l'indice": "Volatility of the return difference with the index",
    "Ratio d'information": "Information ratio",
    "Écart / tracking error": "Excess return / tracking error",

    # Risque
    "Ratio de Sharpe": "Sharpe ratio",
    "(Rendement − taux sans risque) / volatilité": "(Return − risk-free rate) / volatility",
    "Ratio de Sortino": "Sortino ratio",
    "Ne pénalise que les baisses": "Only penalises downside moves",
    "VaR {niveau} · 1 jour": "VaR {niveau} · 1 day",
    " méthode historique": " historical method",
    "Dans {niveau} des jours, la perte ne dépasse pas ce montant":
        "On {niveau} of days, the loss does not exceed this amount",
    " au-delà de la VaR": " beyond the VaR",
    "Perte moyenne les jours où la VaR est dépassée": "Average loss on days when the VaR is exceeded",
    "Distribution des rendements quotidiens": "Distribution of daily returns",
    "VaR paramétrique (loi normale) : {valeur}": "Parametric VaR (normal distribution): {valeur}",
    "Si la VaR historique dépasse la VaR paramétrique, les pertes extrêmes sont plus fréquentes "
    "que ne le prévoit la loi normale (« queues épaisses »).":
        "If the historical VaR exceeds the parametric VaR, extreme losses are more frequent than the "
        "normal distribution predicts (\"fat tails\").",
    "Corrélations": "Correlations",
    "Rendements quotidiens des titres détenus": "Daily returns of the securities held",

    # Optimisation
    "Poids maximal par titre": "Maximum weight per security",
    "sans limite": "no limit",
    "Sans limite, l'optimiseur concentre souvent tout sur 2 ou 3 titres.":
        "Without a limit, the optimiser often concentrates everything on 2 or 3 securities.",
    "Optimisation en cours...": "Optimising...",
    "Optimisation impossible : {erreur}": "Optimisation failed: {erreur}",
    "Variance minimale": "Minimum variance",
    "Sharpe maximal": "Maximum Sharpe",
    "Rendement {r} · Volatilité {v}": "Return {r} · Volatility {v}",
    "Frontière efficiente": "Efficient frontier",
    "Frontière efficiente (approchée)": "Efficient frontier (approximate)",
    "L'optimisation compare plusieurs répartitions entre titres : il faut au moins 2 titres dans le portefeuille.":
        "Optimisation compares allocations across holdings: the portfolio needs at least 2 holdings.",
    "Chaque point bleu est un portefeuille tiré au hasard : aucun ne dépasse la frontière":
        "Each blue dot is a randomly drawn portfolio: none lies beyond the frontier",
    "Répartitions comparées": "Allocations compared",
    "Poids actuels et poids optimaux": "Current and optimal weights",
    "Ajustements vers le Sharpe maximal": "Trades towards the maximum Sharpe portfolio",
    "À valeur totale inchangée, hors frais": "Same total value, excluding fees",
    "Actuel": "Current",
    "Optimal": "Optimal",
    "Acheter / vendre": "Buy / sell",
    "Exercice académique, pas un conseil en investissement. Les rendements espérés sont estimés sur "
    "le passé : l'optimiseur surexploite les titres qui ont le mieux marché, sans garantie pour l'avenir.":
        "Academic exercise, not investment advice. Expected returns are estimated from the past: the "
        "optimiser over-weights the best past performers, with no guarantee for the future.",

    # Projection
    "Hypothèses de la simulation": "Simulation assumptions",
    "Valeurs historiques du portefeuille : rendement {r}, volatilité {v}":
        "Historical portfolio values: return {r}, volatility {v}",
    "Horizon (années)": "Horizon (years)",
    "Versement mensuel (€)": "Monthly contribution (€)",
    "Objectif (€, facultatif)": "Target (€, optional)",
    "0 = pas d'objectif": "0 = no target",
    "Méthode": "Method",
    "Loi normale": "Normal distribution",
    "Historique (bootstrap)": "Historical (bootstrap)",
    "Historique : tire au hasard de vrais jours de bourse du portefeuille, ce qui conserve les krachs réels.":
        "Historical: randomly draws actual trading days of the portfolio, which preserves real crashes.",
    "Rendement annuel supposé (%)": "Assumed annual return (%)",
    "Par défaut : rendement historique. Le réduire donne une projection plus prudente.":
        "Default: historical return. Lowering it gives a more conservative projection.",
    "Volatilité annuelle (%)": "Annual volatility (%)",
    "Avec la méthode historique, la volatilité réelle est utilisée.":
        "With the historical method, the actual volatility is used.",
    "Simulation de Monte-Carlo...": "Running the Monte Carlo simulation...",
    "Scénario défavorable": "Adverse scenario",
    "1 chance sur 20 de faire pire": "1 in 20 chance of doing worse",
    "Scénario médian": "Median scenario",
    "1 chance sur 2 de faire mieux": "1 in 2 chance of doing better",
    "Scénario favorable": "Favourable scenario",
    "1 chance sur 20 de faire mieux": "1 in 20 chance of doing better",
    "Probabilité de perte": "Probability of loss",
    "Sous {montant} investis": "Below {montant} invested",
    "Part des scénarios qui finissent sous la valeur de départ + versements":
        "Share of scenarios ending below the starting value + contributions",
    "Objectif atteint": "Target reached",
    "Objectif : {montant}": "Target: {montant}",
    "Affichage": "Display",
    "Éventail": "Fan chart",
    "Nuage de points": "Scatter plot",
    "Les deux": "Both",
    "Nuage de points : chaque point est un scénario, coloré selon sa tranche de probabilité.":
        "Scatter plot: each dot is a scenario, coloured by probability band.",
    "Projection sur {n} ans": "{n}-year projection",
    "{n} scénarios simulés · zones : 50 % et 90 % des scénarios":
        "{n} simulated scenarios · bands: 50% and 90% of scenarios",
    "Scénarios par tranche de probabilité": "Scenarios by probability band",
    "{n} scénarios affichés · rouge = défavorable, gris = central, bleu = favorable · "
    "survoler un point pour le détail":
        "{n} scenarios shown · red = adverse, grey = central, blue = favourable · hover over a dot for details",
    "Distribution de la valeur finale": "Distribution of the final value",
    "Comment lire cette projection ?": "How to read this projection",
    "- Chaque scénario est un **futur possible**, tiré au hasard mais cohérent avec le rendement et "
    "le risque choisis.\n"
    "- La **médiane** n'est pas une prévision : c'est le milieu des possibles.\n"
    "- L'écart entre scénarios défavorable et favorable **grandit avec l'horizon** : c'est "
    "l'incertitude qui s'accumule.\n"
    "- La méthode **historique** conserve les vrais krachs du portefeuille ; la **loi normale** "
    "les sous-estime.":
        "- Each scenario is a **possible future**, drawn at random but consistent with the chosen "
        "return and risk.\n"
        "- The **median** is not a forecast: it is the middle of the possible outcomes.\n"
        "- The gap between adverse and favourable scenarios **widens with the horizon**: "
        "uncertainty accumulates.\n"
        "- The **historical** method preserves the portfolio's real crashes; the **normal "
        "distribution** underestimates them.",
    "Une projection n'est pas une prévision : elle suppose que les hypothèses se vérifient, ce qui "
    "n'est jamais garanti.":
        "A projection is not a forecast: it assumes the assumptions hold, which is never guaranteed.",

    # Transactions
    "Historique des opérations": "Transaction history",
    "Type": "Type",
    "Titres": "Securities",
    "Tous les titres": "All securities",
    "{n} opération(s) affichée(s) sur {total}": "{n} of {total} transaction(s) shown",
    "Prix / montant (€)": "Price / amount (€)",
    "Frais": "Fees",
    "Prix en devise": "Price in currency",
    "Prix saisi, avant conversion en euros": "Price entered, before conversion into euros",
    "Télécharger la sélection (CSV)": "Download the selection (CSV)",

    # ------------------------------------------------------------------
    # Briques visuelles (interface.py)
    # ------------------------------------------------------------------
    "Risque plus faible": "Lower risk",
    "Risque plus élevé": "Higher risk",
    "Critère": "Criterion",
    "Limite du profil": "Profile limit",
    "Statut": "Status",
    "Conforme": "Compliant",
    "Dépassé": "Exceeded",

    # ------------------------------------------------------------------
    # Graphiques (graphiques_interactifs.py)
    # ------------------------------------------------------------------
    "1A": "1Y",
    "Tout": "All",
    "Argent investi (apports nets)": "Money invested (net contributions)",
    "Valeur du portefeuille": "Portfolio value",
    "Investi": "Invested",
    "Autres ({n} lignes)": "Others ({n} holdings)",
    "Indice": "Index",
    "Max drawdown : {valeur}": "Max drawdown: {valeur}",
    "Rendement %{x:.2%}<br>%{y} jours": "Return %{x:.2%}<br>%{y} days",
    "Jours": "Days",
    "Rendement quotidien": "Daily return",
    "Nombre de jours": "Number of days",
    "Portefeuilles aléatoires": "Random portfolios",
    "Volatilité %{x:.1%}<br>Rendement %{y:.1%}": "Volatility %{x:.1%}<br>Return %{y:.1%}",
    "Droite de marché des capitaux": "Capital market line",
    "Frontière": "Frontier",
    "Titres seuls": "Individual securities",
    "Volatilité annuelle": "Annual volatility",
    "Rendement annuel espéré": "Expected annual return",
    "90 % des scénarios": "90% of scenarios",
    "50 % des scénarios": "50% of scenarios",
    "Argent investi": "Money invested",
    "Médiane {v}<br>Fourchette 90 % : {bas} – {haut}": "Median {v}<br>90% range: {bas} – {haut}",
    "Objectif": "Target",
    "%{y} scénarios": "%{y} scenarios",
    "Médiane": "Median",
    "Valeur finale": "Final value",
    "Nombre de scénarios": "Number of scenarios",
    "Scénario n° %{customdata[1]} · %{customdata[0]}": "Scenario no. %{customdata[1]} · %{customdata[0]}",
    "Seuil des 95 %": "95% threshold",
    "95e percentile : {v}": "95th percentile: {v}",
    "Médiane : {v}": "Median: {v}",
    "Seuil des 5 %": "5% threshold",
    "5e percentile : {v}": "5th percentile: {v}",
    "Investi : {v}": "Invested: {v}",
    "Sortie dans %{{x}} an(s) : {v}": "Exit in %{{x}} year(s): {v}",
    "Années avant la sortie": "Years until exit",
    "Gain net d'impôts": "Gain net of tax",
    "Part de la valeur": "Share of value",
    "%{y} : %{x:.1%} de la valeur": "%{y}: %{x:.1%} of value",
    "Part du risque": "Share of risk",
    "%{y} : %{x:.1%} du risque": "%{y}: %{x:.1%} of risk",
    "Allocation": "Allocation",
    "Sélection": "Selection",
    "Interaction": "Interaction",

    # ------------------------------------------------------------------
    # Espace "Conseil patrimonial" (vues_conseil.py)
    # ------------------------------------------------------------------
    "Profil client": "Client profile",
    "Fiscalité": "Taxation",
    "Stress tests": "Stress tests",
    "Questionnaire client": "Client questionnaire",
    "Inspiré du test d'adéquation MiFID II · 7 questions": "Based on the MiFID II suitability test · 7 questions",
    "Profil du client": "Client profile",
    "Risque du portefeuille": "Portfolio risk",
    "Volatilité {valeur}": "Volatility {valeur}",
    "Le score correspond au profil « {profil} », mais la perte maximale acceptée plafonne le profil : "
    "le critère le plus prudent l'emporte.":
        "The score corresponds to the \"{profil}\" profile, but the maximum acceptable loss caps the "
        "profile: the most prudent criterion prevails.",
    "Portefeuille adapté au profil": "Portfolio suitable for this profile",
    "Portefeuille trop risqué pour ce profil": "Portfolio too risky for this profile",
    "Pour respecter le profil, conserver environ {part} du capital sur ce portefeuille et placer "
    "{reste} sur un support sans risque (fonds en euros, monétaire).":
        "To comply with the profile, keep about {part} of the capital in this portfolio and invest "
        "{reste} in a risk-free asset (capital-guaranteed fund, money market).",
    "Indicateur de risque (SRI)": "Summary risk indicator (SRI)",
    "Échelle PRIIPs de 1 à 7, estimée à partir de la volatilité": "PRIIPs scale from 1 to 7, estimated from volatility",
    "Test d'adéquation": "Suitability test",
    " (le reste : obligations, or)": " (the rest: bonds, gold)",
    "Part investie en actions (ETF actions compris) : {part}{reste}. Le SRI réglementaire se calcule "
    "à partir de la VaR (Cornish-Fisher) : la volatilité en donne ici une approximation.":
        "Share invested in equities (including equity ETFs): {part}{reste}. The regulatory SRI is "
        "computed from the VaR (Cornish-Fisher): volatility gives an approximation here.",
    "Hypothèses": "Assumptions",
    "Portefeuille ouvert le {date} (ancienneté : {n} ans) · taux 2026":
        "Portfolio opened on {date} (age: {n} years) · 2026 rates",
    "Situation familiale (abattement assurance-vie)": "Marital status (life insurance allowance)",
    "Rendement annuel supposé pour les sorties futures (%)": "Assumed annual return for future exits (%)",
    "Pas d'avantage lié à la durée": "No holding-period advantage",
    "Avantage fiscal acquis": "Tax advantage reached",
    "Avantage fiscal dans {n} an(s)": "Tax advantage in {n} year(s)",
    "Sortie {enveloppe}": "Exit {enveloppe}",
    "impôts {taux}": "tax {taux}",
    "Si tout était vendu aujourd'hui": "If everything were sold today",
    "Gain brut : {montant}": "Gross gain: {montant}",
    "Enveloppe": "Account type",
    "Gain brut": "Gross gain",
    "Impôt sur le revenu": "Income tax",
    "Prélèvements sociaux": "Social contributions",
    "Gain net": "Net gain",
    "Performance brute": "Gross return",
    "Performance nette": "Net return",
    "Gain net selon l'année de sortie": "Net gain by exit year",
    "Hypothèse : {taux} par an · sauts : 5 ans pour le PEA, 8 ans pour l'assurance-vie":
        "Assumption: {taux} per year · steps: 5 years for the PEA, 8 years for life insurance",
    "Éligibilité au PEA": "PEA eligibility",
    "Actions européennes (UE / EEE) et fonds éligibles": "European equities (EU / EEA) and eligible funds",
    "Part éligible au PEA": "PEA-eligible share",
    "{n} ligne(s) non éligible(s)": "{n} ineligible holding(s)",
    "Seule la part éligible peut être logée dans un PEA ; le reste irait sur un compte-titres ou en "
    "unités de compte d'assurance-vie.":
        "Only the eligible share can be held in a PEA; the rest would go into a securities account or "
        "unit-linked life insurance.",
    "Le montant investi dépasse le plafond de versements du PEA (150 000 €) et le seuil de 150 000 € "
    "de primes au-delà duquel l'assurance-vie est taxée à 12,8 % au lieu de 7,5 % après 8 ans (non modélisé).":
        "The amount invested exceeds the PEA contribution cap (€150,000) and the €150,000 premium "
        "threshold above which life insurance is taxed at 12.8% instead of 7.5% after 8 years (not modelled).",
    "Taux 2026 : flat tax de 31,4 % (12,8 % + 18,6 % de prélèvements sociaux) ; assurance-vie : "
    "prélèvements sociaux maintenus à 17,2 %.":
        "2026 rates: 31.4% flat tax (12.8% income tax + 18.6% social contributions); life insurance: "
        "social contributions kept at 17.2%.",
    "Rejeu des crises passées (historique depuis 2008)...": "Replaying past crises (history since 2008)...",
    "Stress tests indisponibles : {erreur}": "Stress tests unavailable: {erreur}",
    "Pire scénario historique": "Worst historical scenario",
    "Perte correspondante": "Corresponding loss",
    "Sur {montant} aujourd'hui": "On {montant} today",
    "Bêta du portefeuille": "Portfolio beta",
    "Sensibilité aux marchés actions": "Sensitivity to equity markets",
    "Crises passées rejouées sur le portefeuille actuel": "Past crises replayed on the current portfolio",
    "Variation du plus haut au plus bas du marché": "Change from market peak to trough",
    "Chocs hypothétiques": "Hypothetical shocks",
    "Actions : bêta × choc · Dollar : part investie en dollars · Taux : duration":
        "Equities: beta × shock · Dollar: share invested in dollars · Rates: duration",
    "Détail des scénarios historiques": "Historical scenarios in detail",
    "Scénario": "Scenario",
    "Variation": "Change",
    "Gain / perte": "Gain / loss",
    "Part estimée par un indice": "Share estimated with an index",
    "Voir le détail ligne par ligne": "Show the detail by holding",
    "Source": "Source",
    "Quand un titre n'était pas encore coté, l'indice boursier de sa région (ou un fonds obligataire "
    "de même catégorie) sert d'approximation. Variations en devise locale, hors dividendes. "
    "Données : {source}.":
        "When a security was not yet listed, its regional stock index (or a bond fund of the same "
        "category) is used as a proxy. Changes in local currency, excluding dividends. Data: {source}.",

    # ------------------------------------------------------------------
    # Espace "Gestion d'actifs" (vues_gestion.py)
    # ------------------------------------------------------------------
    "Attribution de performance": "Performance attribution",
    "Budget de risque": "Risk budget",
    "Backtest de stratégies": "Strategy backtest",
    "Attribution de performance (téléchargement des indices régionaux)...":
        "Performance attribution (downloading regional indices)...",
    "Attribution indisponible : {erreur}": "Attribution unavailable: {erreur}",
    "Rendement des positions (composé)": "Return of the holdings (compounded)",
    "MSCI ACWI (poids régionaux)": "MSCI ACWI (regional weights)",
    "Écart": "Difference",
    "Effet allocation": "Allocation effect",
    "Choix des régions": "Choice of regions",
    "Effet sélection": "Selection effect",
    "Choix des titres": "Choice of securities",
    "Effet interaction": "Interaction effect",
    "Effet croisé": "Cross effect",
    "Portefeuille diversifié : l'attribution porte sur la poche actions ({part} du portefeuille "
    "aujourd'hui), comparée à un indice actions. Les obligations et l'or sont exclus du calcul.":
        "Diversified portfolio: the attribution covers the equity sleeve ({part} of the portfolio today), "
        "compared with an equity index. Bonds and gold are excluded from the calculation.",
    "{part} du portefeuille n'est pas classé dans une région de l'indice (ETF monde, titres absents du "
    "référentiel) : l'attribution est surtout pertinente pour un portefeuille de lignes directes comme "
    "le fonds actions monde.":
        "{part} of the portfolio is not assigned to an index region (global ETF, securities missing from "
        "the reference file): attribution is mostly relevant for a portfolio of direct holdings such as "
        "the global equity fund.",
    "Effets par région": "Effects by region",
    "La somme de tous les effets est égale à l'écart avec l'indice":
        "The sum of all effects equals the difference with the index",
    "Effets cumulés dans le temps": "Cumulative effects over time",
    "Lissage de Cariño": "Cariño smoothing",
    "Détail par région": "Detail by region",
    "Poids portefeuille": "Portfolio weight",
    "Poids indice": "Index weight",
    "Rendement portefeuille": "Portfolio return",
    "Rendement indice": "Index return",
    "Lecture : un effet d'allocation positif signifie que le portefeuille a surpondéré des régions qui "
    "ont fait mieux que l'indice ; un effet de sélection positif, qu'il a choisi dans une région des "
    "titres qui ont fait mieux que l'indice de cette région. Indices régionaux hors dividendes, "
    "convertis en euros.":
        "How to read: a positive allocation effect means the portfolio overweighted regions that beat the "
        "index; a positive selection effect means it picked securities that beat their regional index. "
        "Regional price indices (excluding dividends), converted into euros.",
    "Calcul du budget de risque...": "Computing the risk budget...",
    "Budget de risque indisponible : {erreur}": "Risk budget unavailable: {erreur}",
    "Estimée sur l'historique": "Estimated from history",
    "Ratio de diversification": "Diversification ratio",
    "1 = aucune diversification": "1 = no diversification",
    "Nombre effectif de paris": "Effective number of bets",
    "pour {n} lignes": "for {n} holdings",
    "Plus gros contributeur": "Largest contributor",
    "{nom} ({part} de la valeur)": "{nom} ({part} of value)",
    "Part de la valeur et part du risque": "Share of value and share of risk",
    "Les 20 plus gros contributeurs au risque": "The 20 largest risk contributors",
    "Une ligne dont la part du risque dépasse sa part de la valeur est plus volatile ou plus corrélée "
    "au reste du portefeuille que la moyenne.":
        "A holding whose share of risk exceeds its share of value is more volatile, or more correlated "
        "with the rest of the portfolio, than average.",
    "Quatre façons de répartir les mêmes titres": "Four ways to allocate the same securities",
    "La parité des risques égalise la contribution de chaque ligne au risque":
        "Risk parity equalises each holding's contribution to risk",
    "Rendement espéré": "Expected return",
    "Contribution maximale": "Largest contribution",
    "Voir les poids de chaque allocation": "Show the weights of each allocation",
    "Paramètres": "Settings",
    "Mêmes titres et mêmes poids de départ que le portefeuille actuel":
        "Same securities and same starting weights as the current portfolio",
    "Frais de transaction (%)": "Transaction costs (%)",
    "Capital pour la comparaison DCA (€)": "Capital for the DCA comparison (€)",
    "Durée de l'investissement progressif (mois)": "Length of the gradual investment (months)",
    "Backtest des stratégies...": "Backtesting strategies...",
    "Backtest indisponible : {erreur}": "Backtest unavailable: {erreur}",
    "Rééquilibrer ou non ?": "Rebalance or not?",
    "Base 100 · frais de {frais} par transaction": "Rebased to 100 · {frais} cost per transaction",
    "Résultats": "Results",
    "Stratégie": "Strategy",
    "Rendement annualisé": "Annualised return",
    "Rotation / an": "Turnover / year",
    "Rééquilibrer revient à vendre ce qui a monté pour acheter ce qui a baissé : cela maintient le "
    "risque voulu, mais coûte des frais et peut freiner la performance quand une tendance dure.":
        "Rebalancing means selling what has risen to buy what has fallen: it keeps the intended risk "
        "level, but costs fees and can hold back performance when a trend persists.",
    "Investir en une fois ou progressivement ?": "Invest all at once or gradually?",
    "{montant} investis dès le premier jour ou en {n} versements mensuels":
        "{montant} invested on day one or in {n} monthly instalments",
    "Comparaison": "Comparison",
    "Gain": "Gain",
    "Valeur la plus basse": "Lowest value",
    "Sur un marché haussier, investir en une fois rapporte en général davantage ; l'investissement "
    "progressif réduit le risque d'investir juste avant une baisse. L'argent en attente est rémunéré "
    "au taux sans risque.":
        "In a rising market, investing all at once usually earns more; investing gradually reduces the "
        "risk of investing just before a fall. Cash waiting to be invested earns the risk-free rate.",
    # ------------------------------------------------------------------
    # Assistant d'import (vues_import.py)
    # ------------------------------------------------------------------
    "Ouvrir l'assistant d'import": "Open the import assistant",
    "Pour indiquer vous-même comment lire le fichier envoyé": "To specify yourself how to read the uploaded file",
    "Assistant d'import": "Import assistant",
    "Fichier : {nom}": "File: {nom}",
    "Ce fichier n'est pas au format du projet, ou il contient des codes ISIN. Indiquez ci-dessous comment le "
    "lire : l'outil propose une correspondance, il suffit de la vérifier.":
        "This file is not in the project format, or it contains ISIN codes. Specify below how to read it: "
        "the tool suggests a mapping, you just need to check it.",
    "Pourquoi l'assistant s'ouvre-t-il ?": "Why is the assistant opening?",
    "Fichier illisible : {erreur}": "Unreadable file: {erreur}",
    "1. Le fichier": "1. The file",
    "Choisir la feuille et la ligne qui contient les titres de colonnes":
        "Choose the sheet and the row that contains the column headers",
    "Feuille Excel": "Excel sheet",
    "Ligne des titres de colonnes": "Header row",
    # Détection automatique et devises
    "Lecture du fichier et vérification des prix avec les cours du marché...":
        "Reading the file and checking prices against market data...",
    "Vérification des prix avec les cours du marché...": "Checking prices against market data...",
    "montants en euros convertis": "amounts in euros converted",
    "prix en {devise} convertis dans l'unité de cotation": "prices in {devise} converted to the quotation unit",
    "Fichier reconnu automatiquement : {n} opération(s), {titres} titre(s).":
        "File recognised automatically: {n} transaction(s), {titres} security(ies).",
    "Prix non vérifiés avec les cours du marché (pas de connexion).":
        "Prices not checked against market data (no connection).",
    "{ticker} : {n} prix éloigné(s) du cours du jour (écart médian {ecart}) — ticker, devise ou division "
    "d'actions à vérifier.":
        "{ticker}: {n} price(s) far from that day's market price (median gap {ecart}) — check the ticker, "
        "currency or a stock split.",
    "Colonnes identifiées d'après leur contenu (pas de ligne de titres).":
        "Columns identified from their content (no header row).",
    "{n} code(s) ISIN, Bloomberg ou nom(s) convertis en tickers.":
        "{n} ISIN, Bloomberg code(s) or name(s) converted into tickers.",
    "{n} ticker(s) sans place de cotation identifié(s) grâce aux cours.":
        "{n} ticker(s) without an exchange identified from market prices.",
    "converti (Bloomberg, Google, Reuters)": "converted (Bloomberg, Google, Reuters)",
    "Place de cotation": "Exchange",
    "Dates lues au format jour/mois (JJ/MM).": "Dates read as day/month (DD/MM).",
    "Dates lues au format américain (MM/JJ).": "Dates read in US format (MM/DD).",
    "{n} ligne(s) ignorée(s) (frais de garde, virements...).": "{n} row(s) ignored (custody fees, transfers...).",
    "Devise des prix du fichier": "Currency of the prices in the file",
    "Détection automatique (recommandé)": "Automatic detection (recommended)",
    "Devise de cotation de chaque titre": "Trading currency of each security",
    "Tout est en euros": "Everything is in euros",
    "La détection compare chaque prix au vrai cours de clôture du jour, en dollars, livres, euros... et garde "
    "la lecture la plus proche.":
        "Detection compares each price with that day's actual closing price, in dollars, pounds, euros... and "
        "keeps the closest reading.",
    "Numéro de la ligne du fichier où se trouvent les noms des colonnes (détecté automatiquement). 0 = le "
    "fichier n'a pas de ligne de titres.":
        "Row number in the file where the column names are (detected automatically). 0 = the file has no "
        "header row.",
    "Aperçu des premières lignes ({n} lignes au total)": "Preview of the first rows ({n} rows in total)",
    "2. Correspondance des colonnes": "2. Column mapping",
    "Pour chaque information, la colonne de votre fichier qui la contient (* = obligatoire)":
        "For each item, the column of your file that contains it (* = required)",
    "— aucune —": "— none —",
    "Date de l'opération": "Transaction date",
    "Type d'opération": "Transaction type",
    "Titre (ticker, ISIN ou nom)": "Security (ticker, ISIN or name)",
    "Nom du titre": "Security name",
    "Prix unitaire": "Unit price",
    "Montant total": "Total amount",
    "Le montant total inclut les frais (montant net débité ou crédité)":
        "The total amount includes fees (net amount debited or credited)",
    "Sert à retrouver le prix unitaire quand il n'est pas donné : achat = quantité × prix + frais ; "
    "vente = quantité × prix − frais.":
        "Used to work out the unit price when it is not given: buy = quantity × price + fees; "
        "sell = quantity × price − fees.",
    "À indiquer : {champs}. Pour le prix, une colonne « Prix unitaire » ou « Montant total » suffit.":
        "Still needed: {champs}. For the price, either a \"Unit price\" or a \"Total amount\" column is enough.",
    "Sans colonne « Type d'opération » : une quantité négative est lue comme une vente, une quantité "
    "positive comme un achat.":
        "Without a \"Transaction type\" column: a negative quantity is read as a sale, a positive quantity "
        "as a purchase.",
    "3. Types d'opération et titres": "3. Transaction types and securities",
    "Vérifier l'interprétation proposée ; les cellules modifiables sont en blanc":
        "Check the suggested interpretation; editable cells are white",
    "Dans le fichier": "In the file",
    "Lignes": "Rows",
    "Interprétation": "Interpretation",
    "Ignorer la ligne": "Ignore the row",
    "Recherche des tickers Yahoo Finance...": "Looking up Yahoo Finance tickers...",
    "Ticker Yahoo Finance": "Yahoo Finance ticker",
    "Modifiable : par exemple MC.PA pour LVMH à Paris": "Editable: for example MC.PA for LVMH in Paris",
    "Nom trouvé": "Name found",
    "tel quel": "as is",
    "trouvé": "found",
    "introuvable": "not found",
    "Titres introuvables : saisir leur ticker à la main (recherche sur finance.yahoo.com), sinon leurs "
    "lignes seront ignorées.":
        "Securities not found: enter their ticker manually (search on finance.yahoo.com), otherwise their "
        "rows will be ignored.",
    "4. Résultat": "4. Result",
    "Transactions au format du projet": "Transactions in the project format",
    "{n} ligne(s) ignorée(s) : opérations d'un autre type (frais de garde, virements...)":
        "{n} row(s) ignored: other kinds of operations (custody fees, transfers...)",
    "{n} ligne(s) avec {motif} (lignes {lignes}) : ignorée(s)": "{n} row(s) with {motif} (rows {lignes}): ignored",
    "date illisible": "an unreadable date",
    "prix ou montant manquant": "a missing price or amount",
    "quantité nulle": "a zero quantity",
    "titre manquant": "a missing security",
    "{n} transaction(s) · {titres} titre(s)": "{n} transaction(s) · {titres} security(ies)",
    "Analyser ce portefeuille": "Analyse this portfolio",
    "Télécharger le fichier converti (format du projet)": "Download the converted file (project format)",

    # ------------------------------------------------------------------
    # Espace personnel et comptes (vues_compte.py, comptes.py)
    # ------------------------------------------------------------------
    "Vos portefeuilles enregistrés, puis les portefeuilles d'exemple du projet":
        "Your saved portfolios, then the project's sample portfolios",
    "Mon espace · {nom}": "My space · {nom}",
    "Déconnexion automatique après 30 minutes d'inactivité.": "Automatically signed out after 30 minutes of inactivity.",
    "Mon espace": "My space",
    "Connecté : {identifiant}": "Signed in: {identifiant}",
    "Mon compte": "My account",
    "Déconnexion": "Sign out",
    "Se connecter ou créer un compte": "Sign in or create an account",
    "Action": "Action",
    "Enregistrer dans mon espace": "Save to my space",
    "Nom du portefeuille": "Portfolio name",
    "Enregistrer": "Save",
    "« {nom} » est enregistré dans votre espace (chiffré).": "\"{nom}\" has been saved to your space (encrypted).",
    "Vos portefeuilles sont chiffrés avec une clé tirée de votre mot de passe : personne d'autre (ni les autres "
    "utilisateurs, ni l'administrateur) ne peut les lire.":
        "Your portfolios are encrypted with a key derived from your password: nobody else (neither other users "
        "nor the administrator) can read them.",
    "Identifiant": "Username",
    "Mot de passe": "Password",
    "Mes portefeuilles": "My portfolios",
    "Aucun portefeuille enregistré pour l'instant : ajoutez-en un ci-dessus.":
        "No saved portfolio yet: add one above.",
    "Pour garder ce fichier, connectez-vous ou créez un compte (« Mon espace », en haut de la barre latérale).":
        "To keep this file, log in or create an account (\"My space\", at the top of the sidebar).",
    "Ajouter un portefeuille": "Add a portfolio",
    "Fichier CSV ou Excel, de n'importe quel format": "CSV or Excel file, in any layout",
    "Fichier à enregistrer": "File to save",
    "{n} opération(s) reconnue(s).": "{n} transaction(s) recognised.",
    "Ce fichier n'a pas pu être lu automatiquement. Envoyez-le depuis la barre latérale (« Envoyer un fichier (CSV, Excel, PDF ou image) ») : l'assistant d'import vous guidera, puis le bouton « Enregistrer dans mon espace » apparaîtra sous l'envoi.":
        "This file could not be read automatically. Upload it from the sidebar (\"Upload a file (CSV, Excel, PDF or image)\"): the "
        "import assistant will guide you, then the \"Save to my space\" button will appear below the upload.",
    "Nom": "Name",
    "{n} opération(s) · modifié le {date}": "{n} transaction(s) · updated on {date}",
    "Télécharger": "Download",
    "Confirmer": "Confirm",
    "Supprimer": "Delete",
    "Changer de mot de passe": "Change password",
    "Vos portefeuilles sont rechiffrés avec le nouveau": "Your portfolios are re-encrypted with the new one",
    "Mot de passe actuel": "Current password",
    "Nouveau mot de passe": "New password",
    "Confirmer le mot de passe": "Confirm password",
    "Supprimer mon compte": "Delete my account",
    "Efface définitivement le compte et tous ses portefeuilles (droit à l'effacement, RGPD)":
        "Permanently erases the account and all its portfolios (right to erasure, GDPR)",
    "Supprimer définitivement mon compte": "Permanently delete my account",
    "Version en ligne de démonstration : les comptes et portefeuilles enregistrés ici peuvent être effacés au "
    "redémarrage du site. Pour les conserver, utilisez l'application sur votre ordinateur.":
        "Online demo version: accounts and portfolios saved here may be erased when the site restarts. To keep "
        "them, use the application on your computer.",
    "Vos portefeuilles seront chiffrés avec votre mot de passe. S'il est oublié, ils seront définitivement "
    "illisibles, y compris pour l'administrateur.":
        "Your portfolios will be encrypted with your password. If you forget it, they will be permanently "
        "unreadable, including for the administrator.",
    "Se connecter": "Sign in",
    "Créer mon compte": "Create my account",
    "Créer un compte": "Create an account",
    "Vérification...": "Checking...",
    "Mot de passe modifié.": "Password changed.",
    "Compte et données supprimés.": "Account and data deleted.",
    "Identifiant invalide : 3 à 30 caractères parmi lettres minuscules, chiffres, « . », « _ » et « - ».":
        "Invalid username: 3 to 30 characters among lowercase letters, digits, \".\", \"_\" and \"-\".",
    "Le mot de passe doit contenir au moins {n} caractères.": "The password must be at least {n} characters long.",
    "Les deux mots de passe ne sont pas identiques.": "The two passwords do not match.",
    "Cet identifiant est déjà utilisé.": "This username is already taken.",
    "Identifiant ou mot de passe incorrect.": "Incorrect username or password.",
    "Trop d'essais ratés : réessayez dans {n} secondes.": "Too many failed attempts: try again in {n} seconds.",
    "Portefeuille introuvable.": "Portfolio not found.",
    "Mot de passe actuel incorrect.": "Current password is incorrect.",
    "Mot de passe incorrect.": "Incorrect password.",
}

# ----------------------------------------------------------------------
# Données issues des calculs (traduites à l'affichage avec td())
# ----------------------------------------------------------------------
DONNEES = {
    # Poches de l'allocation cible (14/11/2026)
    'Actions Monde': 'World equities',
    'Actions Amérique du Nord': 'North American equities',
    'Actions Europe': 'European equities',
    'Actions Asie-Pacifique': 'Asia-Pacific equities',
    'Actions émergentes': 'Emerging-market equities',
    'Actions autres': 'Other equities',
    'Or et matières premières': 'Gold and commodities',
    'Autres': 'Other',
    # Classes d'actifs
    "Actions": "Equities", "Obligations": "Bonds", "Or": "Gold",
    # Régions
    "États-Unis": "United States", "Europe": "Europe", "Royaume-Uni": "United Kingdom",
    "Suisse": "Switzerland", "Japon": "Japan", "Asie-Pacifique": "Asia-Pacific", "Canada": "Canada",
    "Émergents": "Emerging markets", "Monde (ETF)": "World (ETF)", "Monde": "World",
    "Non classé": "Unclassified",
    # Secteurs
    "Technologie": "Technology", "Consommation discrétionnaire": "Consumer discretionary",
    "Communication": "Communication services", "Finance": "Financials", "Santé": "Health care",
    "Consommation de base": "Consumer staples", "Énergie": "Energy", "Industrie": "Industrials",
    "Services publics": "Utilities", "Matériaux": "Materials", "Immobilier": "Real estate",
    "ETF diversifié": "Diversified ETF", "Obligations d'État": "Government bonds",
    "Obligations indexées sur l'inflation": "Inflation-linked bonds",
    "Obligations d'entreprises": "Corporate bonds", "Obligations à haut rendement": "High-yield bonds",
    "Obligations émergentes": "Emerging-market bonds",
    # Types d'opérations
    "ACHAT": "BUY", "VENTE": "SELL", "DIVIDENDE": "DIVIDEND",
    "VERSEMENT": "DEPOSIT", "RETRAIT": "WITHDRAWAL", "FRAIS": "FEES", "SOLDE": "BALANCE", "À préciser (ETF)": "To be specified (ETF)",
    # Profils de risque
    "Sécuritaire": "Conservative", "Prudent": "Cautious", "Équilibré": "Balanced",
    "Dynamique": "Dynamic", "Offensif": "Aggressive",
    "Priorité absolue à la préservation du capital.": "Capital preservation comes first.",
    "Recherche de régularité, faible tolérance aux baisses.": "Seeks steady returns, low tolerance for declines.",
    "Compromis entre rendement et sécurité.": "A balance between return and safety.",
    "Recherche de performance, accepte des baisses marquées.": "Seeks performance, accepts significant declines.",
    "Rendement maximal sur le long terme, forte tolérance au risque.":
        "Maximum long-term return, high risk tolerance.",
    # Critères du test d'adéquation
    "Volatilité annuelle": "Annual volatility", "Pire baisse historique": "Worst historical decline",
    "Part d'actions": "Equity share", "Indicateur de risque (SRI)": "Risk indicator (SRI)",
    # Questionnaire client
    "Horizon de placement": "Investment horizon",
    "Moins de 2 ans": "Less than 2 years", "2 à 5 ans": "2 to 5 years", "5 à 8 ans": "5 to 8 years",
    "8 à 15 ans": "8 to 15 years", "Plus de 15 ans": "More than 15 years",
    "Objectif principal": "Main objective",
    "Préserver le capital": "Preserve capital", "Obtenir des revenus réguliers": "Earn regular income",
    "Croissance modérée": "Moderate growth", "Croissance du capital": "Capital growth",
    "Rendement maximal": "Maximum return",
    "Si vos placements baissaient de 20 % en 3 mois, vous…": "If your investments fell by 20% in 3 months, you would…",
    "Vendez tout": "Sell everything", "Vendez une partie": "Sell part of them",
    "Attendez sans rien faire": "Wait and do nothing", "Conservez sans inquiétude": "Hold without worrying",
    "Rachetez à bon prix": "Buy more at a good price",
    "Perte maximale acceptable sur une année": "Maximum acceptable loss over one year",
    "0 à 5 %": "0 to 5%", "5 à 10 %": "5 to 10%", "10 à 20 %": "10 to 20%", "20 à 30 %": "20 to 30%",
    "Plus de 30 %": "More than 30%",
    "Connaissance et expérience des marchés actions": "Knowledge and experience of equity markets",
    "Aucune": "None", "Notions générales": "General notions",
    "Placements en fonds (OPCVM, ETF)": "Investments in funds (mutual funds, ETFs)",
    "Investissement régulier en actions": "Regular investment in equities",
    "Expérience professionnelle": "Professional experience",
    "Part de votre patrimoine financier placée ici": "Share of your financial wealth invested here",
    "Plus de 75 %": "More than 75%", "50 à 75 %": "50 to 75%", "25 à 50 %": "25 to 50%",
    "10 à 25 %": "10 to 25%", "Moins de 10 %": "Less than 10%",
    "Épargne de précaution (3 à 6 mois de dépenses) disponible par ailleurs":
        "Emergency savings (3 to 6 months of expenses) available elsewhere",
    "Non": "No", "En partie": "Partly", "Oui": "Yes",
    # Fiscalité
    "CTO": "Securities account (CTO)", "PEA": "PEA (equity savings plan)", "Assurance-vie": "Life insurance",
    "célibataire": "single", "couple": "couple",
    # Stress tests
    "Crise financière (2008-2009)": "Financial crisis (2008-2009)",
    "Crise de la dette européenne (2011)": "European debt crisis (2011)",
    "Krach du Covid (2020)": "Covid crash (2020)",
    "Inflation et hausse des taux (2022)": "Inflation and rate hikes (2022)",
    "Mini-krach d'août 2024": "August 2024 mini-crash",
    "titre": "security",
    # Backtest et budget de risque
    "Achat-conservation": "Buy and hold", "Rééquilibrage mensuel": "Monthly rebalancing",
    "Rééquilibrage trimestriel": "Quarterly rebalancing", "Rééquilibrage annuel": "Annual rebalancing",
    "En une fois": "All at once",
    "Portefeuille actuel": "Current portfolio", "Équipondéré": "Equal weight",
    "Parité des risques": "Risk parity", "Variance minimale": "Minimum variance",
    # Tranches de probabilité (Monte-Carlo)
    "5 % les plus défavorables": "Worst 5%", "Défavorable (5 à 25 %)": "Adverse (5 to 25%)",
    "Central (25 à 75 %)": "Central (25 to 75%)", "Favorable (75 à 95 %)": "Favourable (75 to 95%)",
    "5 % les plus favorables": "Best 5%",
}

# Données contenant un nombre variable : (expression régulière, remplacement)
MOTIFS = [
    (r"Progressif \((\d+) mois\)", r"Gradual (\1 months)"),
    (r"Baisse des actions de (\d+) ?%", r"Equities fall by \1%"),
    (r"Baisse du dollar de (\d+) ?%", r"Dollar falls by \1%"),
    (r"Hausse des taux de (\d+) points?", r"Interest rates rise by \1 point"),
    (r"indice (.+)", r"index \1"),
]


# ======================================================================
# Ajouts : expositions, carte du monde, indices, PDF, nouvelles opérations
# ======================================================================
TEXTES.update({
    # --- Manuel et aide ---
    "Manuel et aide": "Manual and help",
    "Mode d'emploi, formules, questions": "How-to, formulas, questions",
    "Posez une question ou parcourez le manuel. Tout fonctionne hors connexion : les réponses viennent du manuel, rien n'est envoyé sur Internet.":
        "Ask a question or browse the manual. Everything works offline: answers come from the manual, nothing is sent over the Internet.",
    "Poser une question": "Ask a question",
    "Par exemple : comment supprimer une opération ?": "For example: how do I delete a transaction?",
    "Comment supprimer une opération ?": "How do I delete a transaction?",
    "Que veut dire le ratio de Sharpe ?": "What does the Sharpe ratio mean?",
    "D'où viennent les cours ?": "Where do prices come from?",
    "Je n'ai pas trouvé de réponse sûre dans le manuel. Essayez d'autres mots, ou consultez les fiches les plus proches ci-dessous. Votre question est notée (sur cet ordinateur uniquement) pour compléter le manuel.":
        "I could not find a reliable answer in the manual. Try other words, or see the closest entries below. Your question is recorded (on this computer only) to improve the manual.",
    "Ce n'est pas la réponse que je cherchais": "This is not the answer I was looking for",
    "Note la question (sur cet ordinateur) pour améliorer le manuel": "Records the question (on this computer) to improve the manual",
    "Merci : la question est notée pour compléter le manuel.": "Thank you: the question is recorded to improve the manual.",
    "Sommaire du manuel": "Manual contents",
    "{c} chapitres · {f} fiches": "{c} chapters · {f} entries",
    "Le manuel est introuvable (dossier docs/manuel).": "The manual cannot be found (docs/manuel folder).",
    "Chapitre": "Chapter",
    "Voir aussi": "See also",
    "Fiches les plus proches": "Closest entries",
    "Pour votre portefeuille : {valeurs}": "For your portfolio: {valeurs}",
    "Aller à « {espace} »": "Go to \"{espace}\"",
    ", onglet « {onglet} »": ", \"{onglet}\" tab",
    "Ouvrez l'onglet « {onglet} ».": "Open the \"{onglet}\" tab.",
    "Manuel complet ({format})": "Full manual ({format})",
    "Questions restées sans réponse ({n})": "Unanswered questions ({n})",
    "Notées sur cet ordinateur uniquement. Envoyez ce fichier au créateur du logiciel pour compléter le manuel : chaque question ajoutée améliore l'assistant.":
        "Recorded on this computer only. Send this file to the software's author to improve the manual: each question added makes the assistant better.",
    "Exporter les questions (CSV)": "Export the questions (CSV)",
    "Max drawdown": "Max drawdown",
    "Tracking error": "Tracking error",
    "CVaR (Expected Shortfall)": "CVaR (Expected Shortfall)",
    "Titres en portefeuille": "Holdings in the portfolio",
    "Clair": "Light",
    "Nuit": "Dark",
    # --- Barre latérale épurée ---
    "Envoyer un fichier (CSV, Excel, PDF ou image)": "Upload a file (CSV, Excel, PDF or image)",
    "Espace personnel chiffré": "Encrypted personal space",
    "Modèle de fichier": "File template",
    "Fichier CSV vide avec les bonnes colonnes, à remplir": "Empty CSV file with the right columns, to fill in",
    "Performance, risque, optimisation": "Performance, risk, optimisation",
    "Pour garder ce fichier, connectez-vous (« Se connecter », en haut de la barre latérale).":
        "To keep this file, sign in (\"Sign in\", at the top of the sidebar).",
    "Paramètres": "Settings",
    "Rapport PDF": "PDF report",
    "Télécharger le rapport PDF": "Download the PDF report",
    "Prépare le rapport complet (rédigé en français), puis propose de le télécharger.":
        "Prepares the full report (written in French), then offers it for download.",
    "Télécharge à nouveau les cours (Internet nécessaire)": "Downloads prices again (Internet required)",
    "Fermer": "Close",
    # --- Modifier / supprimer des opérations (onglet Transactions) ---
    "Terminer": "Done",
    "Modifier les opérations": "Edit transactions",
    "Supprimer ou corriger n'importe quelle opération du portefeuille": "Delete or correct any transaction in the portfolio",
    "Les modifications seront enregistrées dans votre espace (chiffré). La version actuelle est conservée : vous pourrez revenir en arrière.":
        "Changes will be saved in your (encrypted) space. The current version is kept: you can go back.",
    "Portefeuille hors de votre espace : les modifications valent pour cette session. Le fichier corrigé pourra être téléchargé.":
        "Portfolio outside your space: changes apply to this session. The corrected file can be downloaded.",
    "Cochez « Supprimer » ou modifiez directement la date, la quantité, le prix ou les frais. Le prix est celui de la devise de cotation du titre.":
        "Tick \"Delete\" or edit the date, quantity, price or fees directly. The price is in the holding's trading currency.",
    "Prix (devise de cotation)": "Price (trading currency)",
    "Aucune modification pour l'instant.": "No changes yet.",
    "Récapitulatif": "Summary",
    "{s} suppression(s) · {c} correction(s)": "{s} deletion(s) · {c} correction(s)",
    "Supprimée": "Deleted",
    "Corrigée": "Corrected",
    "date": "date",
    "quantité": "quantity",
    "prix": "price",
    "frais": "fees",
    "{champ} : {avant} → {apres}": "{champ}: {avant} → {apres}",
    "Opération": "Transaction",
    "Si vous supprimez un achat, supprimez aussi la ou les ventes qui en dépendent (même titre, date postérieure).":
        "If you delete a purchase, also delete the sale(s) that depend on it (same holding, later date).",
    "Après cette modification, ces titres ne sont plus détenus : {titres}.": "After this change, these holdings are no longer held: {titres}.",
    "Le portefeuille ne peut pas être vide : gardez au moins une opération.": "The portfolio cannot be empty: keep at least one transaction.",
    "Je confirme ces modifications": "I confirm these changes",
    "Enregistrer les modifications": "Save changes",
    "Tout annuler": "Cancel all",
    "Portefeuille « {nom} » modifié : {s} suppression(s), {c} correction(s). « Annuler la dernière modification » permet de revenir en arrière.":
        "Portfolio \"{nom}\" updated: {s} deletion(s), {c} correction(s). \"Undo last change\" lets you go back.",
    "Modifications appliquées pour cette session : {s} suppression(s), {c} correction(s). Téléchargez le fichier mis à jour pour le garder.":
        "Changes applied for this session: {s} deletion(s), {c} correction(s). Download the updated file to keep it.",
    # --- Distribution de la valeur finale (Monte-Carlo) ---
    "Montant investi": "Amount invested",
    "Moyenne": "Mean",
    "Scénarios": "Scenarios",
    "90 % des scénarios (P5 à P95)": "90% of scenarios (P5 to P95)",
    "Valeur finale (échelle logarithmique)": "Final value (log scale)",
    "Valeur du portefeuille dans {n} ans, pour chacun des {s} scénarios": "Portfolio value in {n} years, for each of the {s} scenarios",
    "Échelle logarithmique": "Log scale",
    "La valeur finale suit une loi log-normale (rendements composés) : en échelle logarithmique, elle redevient une cloche symétrique.":
        "The final value follows a log-normal distribution (compounded returns): on a log scale it becomes a symmetrical bell curve again.",
    "Dans 90 % des scénarios, la valeur dans {n} ans se situe entre {bas} et {haut}.":
        "In 90% of scenarios, the value in {n} years lies between {bas} and {haut}.",
    "Probabilité de finir sous le montant investi ({investi}) : {p}.": "Probability of ending below the amount invested ({investi}): {p}.",
    "Probabilité de doubler le montant investi : {p}.": "Probability of doubling the amount invested: {p}.",
    "La moyenne ({moyenne}) dépasse la médiane ({mediane}) : quelques scénarios très favorables tirent la moyenne vers le haut (distribution asymétrique, dite log-normale). La médiane est le repère le plus représentatif.":
        "The mean ({moyenne}) is above the median ({mediane}): a few very favourable scenarios pull the mean up (skewed, so-called log-normal distribution). The median is the more representative benchmark.",
    # --- Répartitions comparées (optimisation) ---
    "Ce qu'il faudrait changer pour passer du portefeuille actuel au portefeuille choisi, à valeur totale inchangée et hors frais":
        "What would need to change to move from the current portfolio to the chosen one, same total value, before fees",
    "Comparer mon portefeuille à": "Compare my portfolio with",
    "Poids actuel": "Current weight",
    "À renforcer": "To increase",
    "À alléger": "To reduce",
    "À vendre entièrement": "To sell entirely",
    "Actuel %{x:.1%} → conseillé %{customdata[0]:.1%}": "Current %{x:.1%} → suggested %{customdata[0]:.1%}",
    "Conseillé %{x:.1%} (actuel %{customdata[0]:.1%})": "Suggested %{x:.1%} (current %{customdata[0]:.1%})",
    "À acheter / vendre : {montant}": "To buy / sell: {montant}",
    "Plafond {p} par titre": "Cap {p} per holding",
    "Poids dans le portefeuille": "Weight in the portfolio",
    " et ": " and ",
    " ; ": "; ",
    "renforcer {noms}": "increase {noms}",
    "alléger {noms}": "reduce {noms}",
    "Le portefeuille actuel est déjà très proche du portefeuille « {cible} ».":
        "The current portfolio is already very close to the \"{cible}\" portfolio.",
    "Pour atteindre le portefeuille « {cible} » : {actions}": "To reach the \"{cible}\" portfolio: {actions}",
    "{n} titre(s) sortent entièrement du portefeuille.": "{n} holding(s) leave the portfolio entirely.",
    "Au total, {part} du portefeuille change de place.": "In total, {part} of the portfolio is reallocated.",
    "La part en {classe} passe de {avant} à {apres}.": "The {classe} share goes from {avant} to {apres}.",
    "{n} titre(s) inchangé(s) (écart inférieur à 0,25 point) ne sont pas affichés.":
        "{n} unchanged holding(s) (difference below 0.25 point) are not shown.",
    "{n} autre(s) petit(s) ajustement(s) dans le détail ci-dessous.": "{n} other small adjustment(s) in the detail below.",
    "Détail des ajustements (montants à acheter / vendre)": "Adjustment details (amounts to buy / sell)",
    "Renforcer": "Increase",
    "Alléger": "Reduce",
    "Vendre entièrement": "Sell entirely",
    "Inchangé": "Unchanged",
    "Conseillé": "Suggested",
    "Action": "Action",
    "n.d.": "n/a",
    "Cornish-Fisher n.d. : asymétrie ou kurtosis trop fortes, la correction n'est plus fiable.":
        "Cornish-Fisher n/a: skewness or kurtosis too large, the adjustment is no longer reliable.",
    # --- Distribution des rendements (loi normale, moments, VaR comparées) ---
    "Jours observés": "Observed days",
    "Loi normale (même moyenne et volatilité)": "Normal distribution (same mean and volatility)",
    "Loi normale : %{y:.0f} jours attendus": "Normal distribution: %{y:.0f} expected days",
    "VaR historique {niveau}": "Historical VaR {niveau}",
    "VaR loi normale {niveau}": "Normal VaR {niveau}",
    "VaR Cornish-Fisher {niveau}": "Cornish-Fisher VaR {niveau}",
    "Jours observés comparés à la loi normale de même moyenne et même volatilité · {n} jours":
        "Observed days compared with a normal distribution of the same mean and volatility · {n} days",
    "Asymétrie": "Skewness",
    "Kurtosis en excès": "Excess kurtosis",
    "0 pour une loi normale": "0 for a normal distribution",
    "Skewness. Négative : les fortes baisses sont plus fréquentes que les fortes hausses.":
        "Negative: large falls are more frequent than large rises.",
    "Positive : « queues épaisses », davantage de journées extrêmes que prévu.":
        "Positive: \"fat tails\", more extreme days than expected.",
    "Jours à plus de 3 écarts-types": "Days beyond 3 standard deviations",
    "{theo} selon la loi normale": "{theo} under a normal distribution",
    "Test de Jarque-Bera": "Jarque-Bera test",
    "Normalité rejetée": "Normality rejected",
    "Normalité non rejetée": "Normality not rejected",
    "JB = n/6 × (S² + K²/4). Sous la loi normale, p-value = exp(−JB/2).":
        "JB = n/6 × (S² + K²/4). Under normality, p-value = exp(−JB/2).",
    "VaR historique": "Historical VaR",
    "VaR loi normale": "Normal VaR",
    "VaR Cornish-Fisher": "Cornish-Fisher VaR",
    "Perte d'un mauvais jour ({niveau})": "Loss on a bad day ({niveau})",
    "Cornish-Fisher : VaR de la loi normale corrigée de l'asymétrie et de la kurtosis. Corrélations et diversification : onglet « Expositions ».":
        "Cornish-Fisher: normal VaR adjusted for skewness and kurtosis. Correlations and diversification: \"Exposures\" tab.",
    "Asymétrie de {s} : les fortes baisses sont plus fréquentes ou plus violentes que les fortes hausses.":
        "Skewness of {s}: large falls are more frequent or more severe than large rises.",
    "Asymétrie de {s} : les fortes hausses l'emportent sur les fortes baisses.":
        "Skewness of {s}: large rises outweigh large falls.",
    "Asymétrie de {s} : la distribution est à peu près symétrique.":
        "Skewness of {s}: the distribution is roughly symmetrical.",
    "Kurtosis en excès de {k} : « queues épaisses ». Les journées à plus de 3 écarts-types représentent {obs} des jours, contre {theo} selon la loi normale (×{ratio}).":
        "Excess kurtosis of {k}: \"fat tails\". Days beyond 3 standard deviations make up {obs} of days, versus {theo} under a normal distribution (×{ratio}).",
    "Kurtosis en excès de {k} : queues légèrement plus épaisses que la loi normale.":
        "Excess kurtosis of {k}: tails slightly fatter than a normal distribution.",
    "Kurtosis en excès de {k} : pas plus de journées extrêmes que ne le prévoit la loi normale.":
        "Excess kurtosis of {k}: no more extreme days than a normal distribution predicts.",
    "Le test de Jarque-Bera rejette la loi normale (p-value {p}) : les VaR calculées avec la loi normale sont à prendre avec prudence.":
        "The Jarque-Bera test rejects normality (p-value {p}): VaRs based on the normal distribution should be used with caution.",
    "Le test de Jarque-Bera ne rejette pas la loi normale (p-value {p}).":
        "The Jarque-Bera test does not reject normality (p-value {p}).",
    "La VaR historique ({h}) dépasse la VaR de la loi normale ({n}) : la loi normale sous-estime ici la perte d'un mauvais jour.":
        "Historical VaR ({h}) exceeds normal VaR ({n}): the normal distribution underestimates the loss on a bad day here.",
    "La VaR historique ({h}) est inférieure à la VaR de la loi normale ({n}) à ce niveau de confiance : les pertes extrêmes se concentrent sur quelques jours, que la CVaR mesure mieux.":
        "Historical VaR ({h}) is below normal VaR ({n}) at this confidence level: extreme losses are concentrated on a few days, which CVaR captures better.",
    "VaR historique et VaR de la loi normale sont proches ({h} et {n}).":
        "Historical and normal VaR are close ({h} and {n}).",
    "Les seuils d'alerte (devises, concentration, secteurs...) sont plus stricts pour un profil prudent que pour un profil dynamique.":
        "Alert thresholds (currencies, concentration, sectors...) are stricter for a cautious profile than for a dynamic one.",
    "Fiscalité, stress tests": "Taxation, stress tests",
    # --- Diagnostic d'exposition (src/expositions.py) ---
    "{poids} du portefeuille est exposé à des devises étrangères, dont {devise} pour {poids_devise}.":
        "{poids} of the portfolio is exposed to foreign currencies, including {devise} for {poids_devise}.",
    "Une baisse de ces devises face à l'euro réduit la performance, même si les titres montent : une baisse de 10 % du dollar coûterait environ {perte} au portefeuille.":
        "A fall of these currencies against the euro reduces performance even if the securities rise: a 10% "
        "drop in the dollar would cost the portfolio about {perte}.",
    "Pour une partie de la poche, choisir des ETF couverts en euros (« EUR Hedged »).":
        "For part of the allocation, choose euro-hedged ETFs (\"EUR Hedged\").",
    "Le risque de change diversifie aussi : le dollar monte souvent en période de crise. Couvrir partiellement est un compromis courant.":
        "Currency risk also diversifies: the dollar often rises in a crisis. Partial hedging is a common compromise.",
    "Risque de change limité : {poids} hors euro.": "Limited currency risk: {poids} outside the euro.",
    "Une seule action, {nom}, représente {poids} du portefeuille.": "A single stock, {nom}, makes up {poids} of the portfolio.",
    "Le risque propre à une entreprise (résultats, procès, scandale) n'est pas diversifié : une chute de 30 % de ce titre coûterait {perte} au portefeuille.":
        "Company-specific risk (earnings, lawsuits, scandals) is not diversified: a 30% fall in this stock would "
        "cost the portfolio {perte}.",
    "Réduire la ligne progressivement ou la compléter par des titres du même secteur.":
        "Reduce the position gradually or complement it with other stocks from the same sector.",
    "Repère réglementaire : un fonds UCITS ne peut pas dépasser 10 % sur un émetteur.":
        "Regulatory benchmark: a UCITS fund may not exceed 10% in a single issuer.",
    "Les {n} actions de plus de 5 % totalisent {poids} (règle 5/10/40 dépassée).":
        "The {n} stocks above 5% add up to {poids} (5/10/40 rule exceeded).",
    "Règle des fonds UCITS : les lignes de plus de 5 % ne doivent pas dépasser 40 % au total. Au-delà, le portefeuille dépend de quelques entreprises.":
        "UCITS rule: positions above 5% must not exceed 40% in total. Beyond that, the portfolio depends on a "
        "few companies.",
    "Ramener certaines lignes sous 5 % ou ajouter des ETF diversifiés.":
        "Bring some positions below 5% or add diversified ETFs.",
    "{noms} : détenu(s) en direct ET probablement aussi via votre ETF {indice}.":
        "{noms}: held directly AND probably also through your {indice} ETF.",
    "L'exposition réelle à ces entreprises est plus forte que leur seule ligne ne le laisse penser.":
        "Your real exposure to these companies is higher than their own position suggests.",
    "En tenir compte avant de renforcer ces lignes.": "Take this into account before adding to these positions.",
    "Aucune ligne trop concentrée ({n} lignes, équivalent à {eff} lignes de même poids).":
        "No overly concentrated position ({n} positions, equivalent to {eff} equal-weight positions).",
    "Duration moyenne des obligations : {duration} ans. Une hausse des taux de 1 point coûterait environ {perte} au portefeuille.":
        "Average bond duration: {duration} years. A 1-point rise in interest rates would cost the portfolio "
        "about {perte}.",
    "Plus la duration est longue, plus le prix des obligations baisse quand les taux montent (et monte quand ils baissent).":
        "The longer the duration, the more bond prices fall when rates rise (and rise when they fall).",
    "Raccourcir la duration (obligations 1-3 ans) pour réduire la sensibilité aux taux.":
        "Shorten duration (1-3 year bonds) to reduce interest-rate sensitivity.",
    "Biais domestique : la France représente {poids} de la poche actions.":
        "Home bias: France makes up {poids} of the equity allocation.",
    "Les investisseurs surpondèrent souvent leur propre pays : le patrimoine (emploi, immobilier) est alors déjà exposé à la même économie.":
        "Investors often overweight their own country, while their wealth (job, real estate) is already exposed "
        "to the same economy.",
    "Un ETF monde éligible au PEA permet de garder l'enveloppe tout en diversifiant.":
        "A PEA-eligible world ETF keeps the tax wrapper while diversifying.",
    "Les pays émergents représentent {poids} de la poche actions.": "Emerging markets make up {poids} of the equity allocation.",
    "Marchés plus volatils, avec des risques politiques, de gouvernance et de change plus élevés.":
        "More volatile markets, with higher political, governance and currency risks.",
    "Limiter cette poche selon le profil, ou la faire porter par un ETF large plutôt que par quelques titres.":
        "Limit this allocation according to the profile, or hold it through a broad ETF rather than a few stocks.",
    "Répartition géographique proche du marché mondial (premier pays : {pays}, {poids}).":
        "Geographic allocation close to the world market (largest country: {pays}, {poids}).",
    "Le secteur {secteur} pèse {poids} de la poche actions ({monde} dans le marché mondial).":
        "The {secteur} sector makes up {poids} of the equity allocation ({monde} in the world market).",
    "Le portefeuille dépend d'un seul cycle économique : un retournement du secteur (valorisations, taux, réglementation) pèserait lourd sur la performance.":
        "The portfolio depends on a single economic cycle: a sector downturn (valuations, rates, regulation) "
        "would weigh heavily on performance.",
    "Équilibrer avec des secteurs peu représentés, notamment défensifs (santé, consommation de base, services publics).":
        "Balance with under-represented sectors, especially defensive ones (health care, consumer staples, utilities).",
    "Un ETF monde équipondéré ou sectoriel peut corriger le biais.": "An equal-weight world ETF or a sector ETF can correct the bias.",
    "Peu de secteurs défensifs : {poids} (santé, consommation de base, services publics).":
        "Few defensive sectors: {poids} (health care, consumer staples, utilities).",
    "Ces secteurs amortissent généralement les baisses de marché : sans eux, le portefeuille souffre davantage en récession.":
        "These sectors usually cushion market falls: without them, the portfolio suffers more in a recession.",
    "Ajouter une poche défensive pour lisser les baisses.": "Add a defensive allocation to smooth out declines.",
    "Répartition sectorielle équilibrée (premier secteur : {secteur}, {poids}).":
        "Balanced sector allocation (largest sector: {secteur}, {poids}).",
    "{n} lignes très corrélées entre elles ({rho} en moyenne) pèsent {poids} : {noms}. {n} lignes, mais en pratique un seul pari.":
        "{n} highly correlated positions ({rho} on average) weigh {poids}: {noms}. {n} positions, but in "
        "practice a single bet.",
    "La diversification n'est qu'apparente : ces titres baissent ensemble.":
        "The diversification is only apparent: these securities fall together.",
    "Remplacer une partie de ce bloc par des actifs peu corrélés (autres secteurs, obligations, or).":
        "Replace part of this block with weakly correlated assets (other sectors, bonds, gold).",
    "Ou regrouper ces lignes dans un seul ETF du même thème, moins risqué.":
        "Or combine these positions into a single, less risky ETF on the same theme.",
    "Corrélation moyenne élevée entre les lignes : {rho}.": "High average correlation between positions: {rho}.",
    "Les lignes évoluent dans le même sens : le portefeuille se comporte presque comme un seul actif.":
        "The positions move together: the portfolio behaves almost like a single asset.",
    "Ajouter des classes d'actifs différentes (obligations, or) ou d'autres zones.":
        "Add different asset classes (bonds, gold) or other regions.",
    "Les jours de forte baisse, la corrélation moyenne monte à {crise} (contre {rho} en temps normal).":
        "On days of sharp declines, the average correlation rises to {crise} (versus {rho} normally).",
    "La diversification protège moins quand on en a le plus besoin : c'est typique des crises.":
        "Diversification protects less when it is needed most: this is typical of crises.",
    "Voir les stress tests (espace « Conseil patrimonial ») pour mesurer l'impact d'une crise.":
        "See the stress tests (\"Wealth advisory\" workspace) to measure the impact of a crisis.",
    "Amortisseurs présents : {noms} ({poids}) évoluent peu avec le reste du portefeuille.":
        "Shock absorbers present: {noms} ({poids}) move little with the rest of the portfolio.",
    "Diversification réelle satisfaisante : {blocs} blocs indépendants pour {n} lignes, ratio de diversification {ratio}.":
        "Satisfactory real diversification: {blocs} independent blocks for {n} positions, diversification "
        "ratio {ratio}.",
    "{pays} pèse {poids} de la poche actions ({monde} dans le marché mondial).":
        "{pays} makes up {poids} of the equity allocation ({monde} in the world market).",
    "Votre performance dépend fortement de l'économie, de la politique et de la monnaie d'un seul pays. Un choc local (récession, élection, réglementation) toucherait une grande partie du portefeuille.":
        "Your performance depends heavily on the economy, politics and currency of a single country. A local "
        "shock (recession, election, regulation) would hit a large part of the portfolio.",
    "Diversifier une partie de cette poche avec un ETF monde (MSCI World ou ACWI).":
        "Diversify part of this allocation with a world ETF (MSCI World or ACWI).",
    "Renforcer les zones sous-représentées plutôt que de vendre, si la fiscalité l'impose.":
        "Add to under-represented regions rather than selling, if taxes make selling costly.",
    "Surpondération marquée d'un pays par rapport au marché mondial.": "Marked overweight of one country versus the world market.",
    "Vérifier que ce choix est volontaire (conviction, biais domestique).": "Check that this choice is deliberate (conviction, home bias).",
    "très forte": "very strong", "forte": "strong", "modérée": "moderate", "faible": "weak",
    "Bon": "Good", "À surveiller": "To monitor", "À corriger": "To fix", "Non concerné": "Not applicable",
    "Géographie": "Geography", "Secteurs": "Sectors", "Devises": "Currencies", "Concentration": "Concentration",
    "Taux": "Interest rates", "Diversification réelle": "Real diversification",
    # --- Graphiques ---
    "Autres ({n})": "Other ({n})",
    "%{customdata[2]} titre(s)": "%{customdata[2]} security(ies)",
    "%{z:.1%} de la poche actions": "%{z:.1%} of the equity allocation",
    "… et {n} autre(s)": "… and {n} more",
    # --- Indices de référence (src/indices.py) ---
    "Actions": "Equities", "Obligations": "Bonds", "Monétaire": "Money market", "Mixtes": "Multi-asset",
    "MSCI World": "MSCI World", "MSCI ACWI": "MSCI ACWI", "S&P 500": "S&P 500", "Nasdaq-100": "Nasdaq-100",
    "Stoxx Europe 600": "Stoxx Europe 600", "Euro Stoxx 50": "Euro Stoxx 50", "CAC 40": "CAC 40",
    "MSCI ACWI, monde avec émergents (ETF, dividendes réinvestis)":
        "MSCI ACWI, world including emerging markets (ETF, dividends reinvested)",
    "Nasdaq-100 (ETF, dividendes réinvestis)": "Nasdaq-100 (ETF, dividends reinvested)",
    "Stoxx Europe 600 (ETF, dividendes réinvestis)": "Stoxx Europe 600 (ETF, dividends reinvested)",
    "MSCI Marchés émergents (ETF, dividendes réinvestis)": "MSCI Emerging Markets (ETF, dividends reinvested)",
    "MSCI Émergents": "MSCI Emerging",
    "Emprunts d'État zone euro (ETF, coupons réinvestis)": "Euro area government bonds (ETF, coupons reinvested)",
    "Emprunts d'État €": "€ government bonds",
    "Obligations d'entreprises en euros (ETF, hors coupons)": "Euro corporate bonds (ETF, excluding coupons)",
    "Oblig. entreprises €": "€ corporate bonds",
    "Monétaire €STR (ETF, intérêts réinvestis)": "Money market €STR (ETF, interest reinvested)",
    "€STR": "€STR",
    "Mixte prudent : 20 % actions monde / 80 % obligations €": "Conservative mix: 20% world equities / 80% € bonds",
    "Mixte équilibré : 60 % actions monde / 40 % obligations €": "Balanced mix: 60% world equities / 40% € bonds",
    "Mixte dynamique : 80 % actions monde / 20 % obligations €": "Growth mix: 80% world equities / 20% € bonds",
    "Mixte 20/80": "Mix 20/80", "Mixte 60/40": "Mix 60/40", "Mixte 80/20": "Mix 80/20",
    "Actions, obligations, monétaire, ou indice mixte actions / obligations recalculé chaque mois":
        "Equities, bonds, money market, or a multi-asset equity / bond index rebalanced monthly",
    "Indice {famille} : le bêta, l'alpha et la corrélation mesurent la sensibilité à un marché d'actions ; face à cet indice, ils ont peu de sens. Comparez surtout les rendements et les volatilités.":
        "{famille} index: beta, alpha and correlation measure sensitivity to an equity market; against this "
        "index they make little sense. Compare returns and volatilities instead.",
    # --- Tableau de bord ---
    "Portefeuille d'exemple": "Sample portfolio",
    "Portefeuille actuel": "Current portfolio",
    "Régions (poche actions)": "Regions (equity allocation)",
    "Secteurs (poche actions)": "Sectors (equity allocation)",
    "Ou envoyer un autre fichier (CSV, Excel ou PDF)": "Or upload another file (CSV, Excel or PDF)",
    "Colonnes : date, type (ACHAT, VENTE, DIVIDENDE), ticker (code Yahoo Finance), nom, quantite, prix, frais. CSV à virgules ou à points-virgules, fichier Excel, ou PDF (relevé d'opérations, avis d'opéré). Prioritaire sur le portefeuille choisi ci-dessus.":
        "Columns: date, type (ACHAT = buy, VENTE = sell, DIVIDENDE = dividend), ticker (Yahoo Finance code), "
        "name, quantity, price, fees. Comma or semicolon CSV, Excel file, or PDF (transaction statement, trade "
        "confirmation). Takes priority over the portfolio selected above.",
    "Expositions": "Exposures",
    "Si la VaR historique dépasse la VaR paramétrique, les pertes extrêmes sont plus fréquentes que ne le prévoit la loi normale (« queues épaisses »). Corrélations et diversification : onglet « Expositions ».":
        "If historical VaR exceeds parametric VaR, extreme losses are more frequent than the normal distribution "
        "predicts (\"fat tails\"). Correlations and diversification: \"Exposures\" tab.",
    "Présence dans le monde": "Worldwide presence",
    "Poids de chaque pays dans la poche actions · plus la couleur est foncée, plus le pays pèse · survoler un pays pour le détail":
        "Weight of each country in the equity allocation · the darker the colour, the larger the weight · hover "
        "over a country for details",
    "ETF répartis selon la composition de leur indice (approximation au {date}).":
        "ETFs allocated according to the composition of their index (approximation as of {date}).",
    "Hors carte : {detail}.": "Not on the map: {detail}.",
    "{n} groupes · en % de la valeur": "{n} groups · as % of value",
    "{n} groupes · en % de la poche actions": "{n} groups · as % of the equity allocation",
    "Mettre à jour ce portefeuille avec de nouveaux mouvements : avis d'opéré PDF, export Excel / CSV ou saisie manuelle":
        "Update this portfolio with new transactions: PDF trade confirmation, Excel / CSV export or manual entry",
    "Télécharger le fichier mis à jour": "Download the updated file",
    "{nom} (mis à jour)": "{nom} (updated)",
    # --- Onglet Expositions (src/vues_expositions.py) ---
    "Seuils adaptés au profil": "Thresholds for profile",
    "Hors euro : {poids}": "Outside the euro: {poids}",
    "Plus grosse ligne : {poids}": "Largest position: {poids}",
    "Corrélation moyenne : {rho}": "Average correlation: {rho}",
    "Par titre": "By security",
    "Analyse des expositions...": "Analysing exposures...",
    "Profil défini dans l'espace « Conseil patrimonial » (questionnaire), ou choisi ici.":
        "Profile set in the \"Wealth advisory\" workspace (questionnaire), or chosen here.",
    "1er pays : {pays} {poids}": "Top country: {pays} {poids}",
    "1er secteur : {secteur} {poids}": "Top sector: {secteur} {poids}",
    "Duration : {d} ans": "Duration: {d} years",
    "Pas d'obligations": "No bonds",
    "Géographie et secteurs": "Geography and sectors",
    "Devises et taux": "Currencies and rates",
    "Au moins deux lignes sont nécessaires.": "At least two positions are needed.",
    "Expositions et diversification": "Exposures and diversification",
    "Analyse en transparence : chaque ETF est réparti selon la composition de son indice (approximation au {date})":
        "Look-through analysis: each ETF is allocated according to the composition of its index (approximation "
        "as of {date})",
    "Constats et pistes": "Findings and suggestions",
    "Analyse pédagogique fondée sur des règles simples et des données passées : elle ne constitue pas un conseil en investissement.":
        "Educational analysis based on simple rules and past data: it is not investment advice.",
    "Afficher": "Show",
    "Corrélations historiques des rendements quotidiens ({n} jours) : elles ne sont pas garanties à l'avenir.":
        "Historical correlations of daily returns ({n} days): they are not guaranteed in the future.",
    "{n} point(s) à surveiller ou à corriger": "{n} point(s) to monitor or fix",
    "Aucun point d'attention": "Nothing to flag",
    "Points positifs ({n})": "Strengths ({n})",
    "Exposition réelle aux devises": "Real currency exposure",
    "Tout le portefeuille, ETF répartis selon les pays de leur indice":
        "Whole portfolio, ETFs allocated according to the countries in their index",
    "Un ETF coté en euros reste exposé aux devises des actions qu'il contient, sauf s'il est couvert (« EUR Hedged »). L'or, coté en dollars, est compté à part.":
        "A euro-listed ETF remains exposed to the currencies of the stocks it holds, unless it is hedged "
        "(\"EUR Hedged\"). Gold, priced in dollars, is shown separately.",
    "Sensibilité aux taux": "Interest-rate sensitivity",
    "Poche obligataire": "Bond allocation",
    "Le portefeuille ne contient pas d'obligations.": "The portfolio holds no bonds.",
    "Les plus grosses lignes": "Largest positions",
    "Poids et poids cumulé": "Weight and cumulative weight",
    "Corrélation moyenne": "Average correlation",
    "Blocs indépendants": "Independent blocks",
    "Les jours de forte baisse": "On sharp-decline days",
    "Corrélations entre les titres": "Correlations between securities",
    "Titres regroupés par blocs qui évoluent ensemble · rouge = évoluent ensemble, bleu = en sens inverse":
        "Securities grouped into blocks that move together · red = move together, blue = move in opposite directions",
    "Corrélations entre groupes": "Correlations between groups",
    "Rendement de chaque groupe (lignes pondérées par leur poids)": "Return of each group (positions weighted by size)",
    "Paires les plus corrélées": "Most correlated pairs",
    "Lignes qui diversifient le mieux": "Best diversifiers",
    "Corrélation avec le reste du portefeuille": "Correlation with the rest of the portfolio",
    "Pas de poche actions à analyser.": "No equity allocation to analyse.",
    "Principaux écarts par pays": "Main differences by country",
    "Sur- et sous-pondérations de la poche actions face à {indice}":
        "Over- and underweights of the equity allocation versus {indice}",
    "Part de la valeur et part du risque par région": "Share of value and share of risk by region",
    "Une région qui apporte plus de risque que de valeur est plus volatile ou plus corrélée au reste":
        "A region that brings more risk than value is more volatile or more correlated with the rest",
    "Approximation : variation du prix ≈ − duration × variation des taux. Les obligations retrouvent ensuite un rendement plus élevé.":
        "Approximation: price change ≈ − duration × change in rates. Bonds then earn a higher yield.",
    "5 premières lignes": "Top 5 positions", "10 premières lignes": "Top 10 positions",
    "Actions de plus de 5 %": "Stocks above 5%", "Cumul": "Cumulative",
    "pondérée par les poids": "weighted by position size",
    "Corrélation typique entre deux euros investis dans deux lignes différentes":
        "Typical correlation between two euros invested in two different positions",
    "Somme des volatilités pondérées / volatilité du portefeuille": "Sum of weighted volatilities / portfolio volatility",
    "Groupes de titres corrélés à plus de 0,7 : chacun ne compte que pour un pari":
        "Groups of securities correlated above 0.7: each counts as a single bet",
    "corrélation moyenne (10 % pires jours)": "average correlation (worst 10% of days)",
    "Les corrélations montent pendant les crises : la diversification protège alors moins":
        "Correlations rise during crises: diversification then protects less",
    "Lien": "Strength", "Blocs de titres corrélés": "Blocks of correlated securities",
    "Corrélation moyenne supérieure à 0,7": "Average correlation above 0.7",
    "**{poids}** · {noms} (corrélation {rho})": "**{poids}** · {noms} (correlation {rho})",
    "Pays": "Country",
    "équivalent à {n} lignes de même poids": "equivalent to {n} equal-weight positions",
    "Nombre effectif = 1 / Σ poids² (inverse de l'indice de Herfindahl)":
        "Effective number = 1 / Σ weight² (inverse of the Herfindahl index)",
    "Limite UCITS : 40 %": "UCITS limit: 40%",
    "Règle 5/10/40 des fonds : une ligne ≤ 10 %, et les lignes > 5 % ≤ 40 % au total":
        "Fund 5/10/40 rule: one position ≤ 10%, and positions > 5% ≤ 40% in total",
    "Duration moyenne": "Average duration", "{d} ans": "{d} years",
    "Si les taux montent de 1 point": "If rates rise by 1 point",
    "Durée de vie moyenne pondérée des flux : mesure la sensibilité aux taux":
        "Weighted average life of cash flows: measures interest-rate sensitivity",
    "≈ {montant}": "≈ {montant}",
    # --- Gestion d'actifs ---
    "Le diagnostic de diversification (régions, secteurs, devises, corrélations, ratio de diversification) se trouve dans « Analyse du portefeuille » › onglet « Expositions ».":
        "The diversification diagnosis (regions, sectors, currencies, correlations, diversification ratio) is in "
        "\"Portfolio analysis\" › \"Exposures\" tab.",
    "Les 20 plus gros contributeurs au risque · une ligne dont la part du risque dépasse sa part de la valeur est plus volatile ou plus corrélée au reste":
        "The 20 largest risk contributors · a position whose share of risk exceeds its share of value is more "
        "volatile or more correlated with the rest",
    "Volatilité actuelle": "Current volatility",
    "Volatilité en parité des risques": "Risk-parity volatility",
    "Mêmes titres, risque réparti également": "Same securities, risk spread equally",
    # --- Mon compte et nouvelles opérations ---
    "Fichier CSV, Excel ou PDF, de n'importe quel format": "CSV, Excel or PDF file, in any layout",
    "Ajouter des opérations": "Add transactions",
    "Annuler la dernière modification": "Undo last change",
    "Revenir à la version du {date}": "Go back to the version of {date}",
    "Aucun ajout à annuler.": "Nothing to undo.",
    "Retour au tableau de bord": "Back to the dashboard",
    "Titre introuvable : {titre}. Indiquez son ticker Yahoo Finance (ex. MC.PA).":
        "Security not found: {titre}. Enter its Yahoo Finance ticker (e.g. MC.PA).",
    "Portefeuille : {nom}": "Portfolio: {nom}",
    "Envoyez seulement les nouveaux mouvements : un avis d'opéré (PDF), un export des dernières opérations (Excel, CSV ou PDF), ou saisissez un ordre à la main. Les opérations déjà présentes sont reconnues et ne sont pas ajoutées deux fois.":
        "Upload only the new transactions: a trade confirmation (PDF), an export of recent transactions (Excel, "
        "CSV or PDF), or enter an order manually. Transactions already present are recognised and not added twice.",
    "Depuis un fichier": "From a file", "Saisie manuelle": "Manual entry",
    "Fichiers (CSV, Excel, PDF ou image)": "Files (CSV, Excel, PDF or image)",
    "{n} opération(s) ajoutée(s) · {total} au total ({avant} avant)":
        "{n} transaction(s) added · {total} in total ({avant} before)",
    "Enregistrer les opérations": "Save transactions", "Tout effacer": "Clear all",
    "Date": "Date",
    "Prix unitaire (devise du titre) ou montant du dividende": "Unit price (security currency) or dividend amount",
    "Frais (€)": "Fees (€)", "Ajouter à la liste": "Add to the list",
    "Vérification avant enregistrement": "Check before saving",
    "Décochez une ligne pour ne pas l'ajouter. Les cellules sont modifiables.":
        "Untick a row to leave it out. Cells can be edited.",
    "{n} opération(s) ajoutée(s) à « {nom} ». Vous pouvez annuler cet ajout depuis « Mon compte ».":
        "{n} transaction(s) added to \"{nom}\". You can undo this from \"My account\".",
    "{n} opération(s) ajoutée(s) pour cette session. Téléchargez le fichier mis à jour pour le garder.":
        "{n} transaction(s) added for this session. Download the updated file to keep it.",
    "Lecture de {nom}...": "Reading {nom}...",
    "{nom} : {n} opération(s) lue(s).": "{nom}: {n} transaction(s) read.",
    "{nom} : {raison}": "{nom}: {raison}",
    "Ticker, ISIN, nom ou code Bloomberg": "Ticker, ISIN, name or Bloomberg code",
    "Pour un format inhabituel, envoyez le fichier depuis la barre latérale : l'assistant d'import vous guidera.":
        "For an unusual layout, upload the file from the sidebar: the import assistant will guide you.",
    "Ajouter": "Add", "Prix": "Price", "Indiquez le titre.": "Enter the security.",
    "Recherche du titre...": "Looking up the security...",
    "déjà dans le portefeuille": "already in the portfolio", "nouvelle": "new",
    "Opération datée dans le futur : {titre}, le {date}.": "Transaction dated in the future: {titre}, on {date}.",
    "Quantité ou prix nul pour {titre}, le {date}.": "Zero quantity or price for {titre}, on {date}.",
    "Vente de {quantite} {titre} le {date}, mais seulement {detenu} détenu(s) à cette date.":
        "Sale of {quantite} {titre} on {date}, but only {detenu} held on that date.",
    "PDF scanné (image) : impossible à lire automatiquement. Exportez le relevé en PDF depuis votre espace bancaire, ou en Excel / CSV, ou saisissez l'opération à la main.":
        "Scanned PDF (image): it cannot be read automatically. Export the statement as a PDF from your online "
        "banking, or as Excel / CSV, or enter the transaction manually.",
    "PDF image (scan, photo ou page imprimée avec « Imprimer en PDF ») : le texte a été lu par reconnaissance de caractères, mais aucune opération n'a été reconnue. Utilisez le bouton « Format PDF » de votre banque, un export Excel / CSV, ou la saisie manuelle.":
        "Image PDF (scan, photo or page printed with \"Print to PDF\"): the text was read by character "
        "recognition, but no transaction was recognised. Use your bank's \"PDF format\" button, an Excel / CSV "
        "export, or manual entry.",
    "PDF image lu par reconnaissance de caractères : vérifiez les opérations (onglet « Transactions »).":
        "Image PDF read by character recognition: please check the transactions (\"Transactions\" tab).",
    "Avis d'opéré PDF lu.": "PDF trade confirmation read.",
    "Pour lire un PDF, installer pdfplumber : python -m pip install pdfplumber":
        "To read a PDF, install pdfplumber: python -m pip install pdfplumber",
})

DONNEES.update({
    "France": "France", "Allemagne": "Germany", "Pays-Bas": "Netherlands", "Espagne": "Spain", "Italie": "Italy",
    "Belgique": "Belgium", "Finlande": "Finland", "Irlande": "Ireland", "Autriche": "Austria",
    "Portugal": "Portugal", "Grèce": "Greece", "Slovaquie": "Slovakia", "Slovénie": "Slovenia",
    "Luxembourg": "Luxembourg", "Suède": "Sweden", "Danemark": "Denmark", "Norvège": "Norway",
    "Pologne": "Poland", "Hongrie": "Hungary", "Tchéquie": "Czech Republic", "Israël": "Israel",
    "Australie": "Australia", "Nouvelle-Zélande": "New Zealand", "Hong Kong": "Hong Kong",
    "Singapour": "Singapore", "Chine": "China", "Taïwan": "Taiwan", "Corée du Sud": "South Korea",
    "Inde": "India", "Brésil": "Brazil", "Mexique": "Mexico", "Afrique du Sud": "South Africa",
    "Arabie saoudite": "Saudi Arabia", "Émirats arabes unis": "United Arab Emirates", "Qatar": "Qatar",
    "Koweït": "Kuwait", "Indonésie": "Indonesia", "Malaisie": "Malaysia", "Thaïlande": "Thailand",
    "Philippines": "Philippines", "Turquie": "Turkey", "Chili": "Chile", "Pérou": "Peru",
    "Colombie": "Colombia", "Égypte": "Egypt", "Zone euro": "Euro area", "Monétaire": "Money market",
    "Sans pays (or)": "No country (gold)", "Autres pays": "Other countries",
})
