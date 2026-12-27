"""
traductions.py — Dictionnaire français -> anglais du tableau de bord.

    TEXTES  : textes de l'interface, rangés par fichier où ils apparaissent d'abord ;
    DONNEES : valeurs issues des calculs (régions, secteurs, scénarios, pays…), traduites par td() ;
    MOTIFS  : données qui contiennent un nombre variable (« Progressif (12 mois) »).

Pour ajouter une traduction : copier le texte français EXACT utilisé dans le code (dans t("...")) et écrire sa version
anglaise. Les {noms} entre accolades restent identiques ; « (s) », « y(ies) » s'accordent avec le nombre qui précède (langues.t).
Un texte oublié reste en français ; tests/test_traductions.py en donne la liste.
"""

TEXTES = {
    # --- app.py
    "Exemple simple": "Simple sample", "Exemple : actions du monde": "Sample: global stocks", "Exemple : diversifié": "Sample: diversified",
    "Données de marché : Yahoo Finance. Taux sans risque : BCE. Outil pédagogique réalisé dans le cadre du Master G2C, qui ne constitue pas un conseil en investissement.":
        "Market data: Yahoo Finance. Risk-free rate: ECB. Educational tool developed as part of the Master G2C, not investment advice.",
    "Suivi de portefeuille": "Portfolio tracking", "Importer un relevé": "Import a statement", "ou glisser ici : PDF, CSV, Excel, photo": "or drop here: PDF, CSV, Excel, photo",
    "Parcourir": "Browse", "Tous mes comptes ({n})": "All my accounts ({n})", "Portefeuille": "Portfolio",
    "Envoyer un fichier (CSV, Excel, PDF ou image)": "Upload a file (CSV, Excel, PDF or image)",
    "Déjà dans le portefeuille (mis de côté) : {noms}. Vous pouvez les retirer de la zone d'envoi.":
        "Already in the portfolio (set aside): {noms}. You can remove them from the upload area.",
    "Lecture annulée : {nom}": "Reading cancelled: {nom}", "Reprendre": "Resume", "Relire ce fichier": "Read this file again",
    "Pour garder ce fichier, connectez-vous (« Se connecter », en bas de la barre latérale).": "To keep this file, sign in (\"Sign in\", at the bottom of the sidebar).",
    "Réglages": "Settings", "Indice de référence": "Benchmark index",
    "Actions, obligations, monétaire, ou indice mixte actions / obligations recalculé chaque mois": "Equities, bonds, money market, or a multi-asset equity / bond index rebalanced monthly",
    "Taux sans risque (% par an)": "Risk-free rate (% per year)",
    "Taux de la facilité de dépôt de la BCE : 2,50 % depuis le 16/09/2026": "ECB deposit facility rate: 2.50% since 16 Sep 2026", "Télécharger le modèle": "Download template",
    "Fichier CSV vide avec les bonnes colonnes, à remplir": "Empty CSV file with the right columns, to fill in", "Ouvrir l'assistant d'import": "Open the import assistant",
    "Pour indiquer vous-même comment lire le fichier envoyé": "To specify yourself how to read the uploaded file", "Afficher l'application en anglais": "Show the app in English",
    "Afficher l'application en français": "Show the app in French", "Passer en mode clair": "Switch to light mode", "Passer en mode nuit": "Switch to dark mode",
    "Version {version}": "Version {version}", "Ajouter des opérations": "Add transactions",
    "{nom} est vide : enregistrez-le de nouveau depuis le site de votre courtier, puis envoyez-le.": "{nom} is empty: save it again from your broker's website, then upload it.",
    "{n} opération(s) prête(s) pour ce fichier.": "{n} transaction(s) ready for this file.", "Analyser ces opérations": "Analyse these transactions",
    "Aucun fichier de transactions : envoyez un fichier CSV depuis la barre latérale.": "No transactions file: upload a CSV file from the sidebar.", "{nom} (mis à jour)": "{nom} (updated)",
    "Choisissez d'abord un seul compte dans la liste": "First pick a single account in the list",
    "Mettre à jour ce portefeuille avec de nouveaux mouvements : avis d'opéré PDF, export Excel / CSV ou saisie manuelle":
        "Update this portfolio with new transactions: PDF trade confirmation, Excel / CSV export or manual entry",
    "Télécharger le fichier mis à jour": "Download the updated file", "Impossible d'analyser le portefeuille : {erreur}": "Unable to analyse the portfolio: {erreur}",
    "Sources de secours : {sources}": "Backup sources: {sources}", "Yahoo Finance (en direct)": "Yahoo Finance (live)",
    "Cache local du {date} (Yahoo Finance injoignable)": "Local cache of {date} (Yahoo Finance unavailable)",
    "Cache local (Yahoo Finance injoignable)": "Local cache (Yahoo Finance unavailable)", "Fichier": "File", "Période": "Period", "Opérations": "Transactions", "Cours": "Prices",
    "Taux de change ({n})": "Exchange rates ({n})", "1 € en {devise}": "€1 in {devise}", "Télécharger le rapport PDF": "Download the PDF report", "Créer le rapport PDF": "Create PDF report",
    "Prépare le rapport complet (rédigé en français), puis propose de le télécharger.": "Prepares the full report (written in French), then offers it for download.",
    "Génération du rapport...": "Generating the report...", "Installer reportlab : python -m pip install reportlab": "Install reportlab: python -m pip install reportlab",
    "Exporter en Excel": "Export to Excel",
    "Positions, performance mensuelle, transactions, dividendes et diagnostic": "Holdings, monthly performance, transactions, dividends and diagnosis",
    "Mes opérations (CSV)": "My transactions (CSV)",
    "Le fichier de votre portefeuille, au format du logiciel : à garder ou à rouvrir plus tard": "Your portfolio file, in the app's format: keep it or open it again later",
    "Tous mes comptes": "All my accounts", "Dernière séance": "Last session", "Du {debut} au {fin}": "From {debut} to {fin}", "Exporter": "Export",
    "Actualiser les cours (Internet nécessaire)": "Refresh prices (Internet required)",
    # --- navigation.py
    "Vue d'ensemble": "Overview", "Positions": "Holdings", "Chaque titre détenu, ce qu'il vaut et ce qu'il vous a rapporté": "Every holding, what it is worth and what it has earned you",
    "Transactions": "Transactions", "Achats, ventes, dividendes et mouvements d'espèces": "Purchases, sales, dividends and cash movements", "Performance": "Performance",
    "Ce que vous avez gagné, comparé à l'indice et au Livret A": "What you have earned, compared with the index and a Livret A savings account", "Comprendre": "Understand",
    "Diversification": "Diversification",
    "Où va chaque euro, ETF compris, et comment mieux répartir les suivants": "Where each euro goes, ETFs included, and how to spread the next ones better", "Risque": "Risk",
    "Ce que vous pourriez perdre un mauvais jour, d'après l'historique": "What you could lose on a bad day, based on past prices", "Actualités": "News",
    "Les nouvelles de vos entreprises et vos alertes de cours": "News about your companies and your price alerts", "Allocation cible": "Target allocation",
    "Votre répartition idéale, et le prochain versement pour vous en rapprocher": "Your ideal split, and the next deposit to get closer to it", "Décider": "Decide",
    "Projection": "Projection", "Ce que le portefeuille pourrait valoir dans quelques années": "What the portfolio could be worth in a few years", "Optimisation": "Optimisation",
    "Le meilleur couple rendement et risque avec les mêmes titres": "The best return for the risk, with the same holdings", "Analyses avancées": "Advanced analysis",
    "Crises rejouées, origine de la performance et du risque, stratégies comparées": "Past crises replayed, sources of return and risk, strategies compared",
    "Manuel et aide": "Manual and help", "Posez une question, ou parcourez le manuel ; tout fonctionne hors connexion": "Ask a question or browse the manual; everything works offline",
    "Aide": "Help", "Page": "Page",
    # --- vues_bienvenue.py
    "Expert": "Expert", "Essentiel": "Essential", "Pages affichées": "Pages shown",
    "Essentiel : les pages du quotidien (vue d'ensemble, positions, transactions, diversification, actualités, allocation cible). Expert : toutes les pages.":
        "Essential: everyday pages (overview, holdings, transactions, diversification, news, target allocation). Expert: every page.",
    "Bienvenue dans Portfolio Tracker": "Welcome to Portfolio Tracker",
    "Trois étapes pour analyser votre propre portefeuille. En attendant, un portefeuille d'exemple est affiché ci-dessous.":
        "Three steps to analyse your own portfolio. In the meantime, a sample portfolio is shown below.",
    "Importer vos opérations": "Import your transactions",
    "Glissez votre relevé de courtier (PDF, CSV, Excel ou photo) dans la zone « Importer un relevé » de la barre latérale, à gauche. Il est lu automatiquement.":
        "Drop your broker statement (PDF, CSV, Excel or photo) in the \"Import a statement\" area of the sidebar, on the left. It is read automatically.",
    "Vérifier le solde espèces": "Check the cash balance",
    "Dans la case « Solde espèces », le crayon permet de recopier le solde de votre relevé.":
        "In the \"Cash balance\" box, the pencil lets you copy the balance from your statement.",
    "Lire la Vue d'ensemble": "Read the Overview",
    "L'encadré « Ce qu'il faut retenir » résume la performance, le principal risque et une piste. Connectez-vous pour enregistrer vos portefeuilles (chiffrés).":
        "The \"Key takeaways\" box sums up the performance, the main risk and a suggestion. Log in to save your portfolios (encrypted).",
    "Masquer ce guide": "Hide this guide", "Lire le manuel": "Read the manual",
    "Vous regardez un portefeuille d'exemple. Pour analyser le vôtre : glissez votre relevé dans la zone « Importer un relevé » de la barre latérale.":
        "You are looking at a sample portfolio. To analyse yours: drop your statement in the \"Import a statement\" area of the sidebar.",
    "Ce qu'il faut retenir": "Key takeaways",
    # --- vues_ensemble.py
    "Voir toutes les positions": "See all holdings", "Fermer": "Close",
    "Portefeuille récent ({n} jour(s) de cotation depuis le premier achat) : la valeur et les plus-values sont à jour, mais la performance annualisée, la volatilité, la VaR et les ratios ne seront significatifs qu'après quelques semaines.":
        "Recent portfolio ({n} trading day(s) since the first purchase): value and gains are up to date, but annualised performance, volatility, VaR and ratios will only be meaningful after a few weeks.",
    "Où est votre argent": "Where your money is", "Par classe d'actifs, ETF répartis selon leur indice": "By asset class, ETFs broken down by their index", "Actions": "Equities",
    "Poche actions par région": "Equities by region", "Voir la diversification": "See diversification", "Solde espèces": "Cash balance",
    "Négatif : versements manquants ?": "Negative: missing deposits?", "{pct} du compte": "{pct} of the account", "À saisir dans chaque compte": "To be entered in each account",
    "À saisir avec le crayon": "Enter it with the pencil",
    "Versements − retraits − achats + ventes + dividendes − frais. Connu seulement si les versements d'espèces sont dans le fichier (relevés ou avis d'opération du compte).":
        "Deposits − withdrawals − purchases + sales + dividends − fees. Known only if the cash deposits are in the file (account statements or transaction notices).",
    "Dividendes attendus": "Expected dividends", "Sur un an, {pct} de la valeur": "Over a year, {pct} of the value", "Aucun reçu depuis un an": "None received for a year",
    "Dividendes reçus ces 12 derniers mois, par part, × quantité détenue aujourd'hui. Courbe : reçus sur 12 mois glissants":
        "Dividends received over the last 12 months, per share, × quantity held today. Curve: received over a rolling 12 months",
    "Volatilité": "Volatility",
    "Ampleur habituelle des variations sur un an. Courbe : volatilité sur 3 mois glissants": "Usual size of the swings over a year. Curve: rolling 3-month volatility",
    "Pire baisse": "Worst decline", "Le {date}": "On {date}",
    "Plus forte baisse depuis un plus haut, hors versements. Courbe : écart au plus haut": "Largest fall from a high, excluding deposits. Curve: gap to the high",
    "Mes comptes": "My accounts",
    "Chaque compte analysé séparément. Les espèces sont la somme des soldes des comptes": "Each account analysed separately. Cash is the sum of the account balances", "Compte": "Account",
    "Type": "Type", "Valeur": "Value", "Argent investi": "Money invested", "Gain total": "Total gain", "Gain en %": "Gain in %", "Espèces": "Cash", "Part": "Share",
    "Vue en lecture seule : pour ajouter ou corriger des opérations, choisissez le compte concerné dans la liste des portefeuilles.":
        "Read-only view: to add or correct transactions, choose the account concerned in the list of portfolios.",
    # --- synthese.py
    "l'indice": "the index",
    "Portefeuille récent : {gain} de gain, soit {rendement} de l'argent investi. La comparaison avec l'indice aura un sens après quelques semaines.":
        "Recent portfolio: {gain} gain, i.e. {rendement} of the money invested. Comparing with the index will make sense after a few weeks.",
    "{gain} depuis le début, soit {rendement} de l'argent investi : autant qu'avec le même argent placé dans l'indice {indice}.":
        "{gain} since the start, i.e. {rendement} of the money invested: the same as with that money in the {indice} index.",
    "{gain} depuis le début, soit {rendement} de l'argent investi : {ecart} de plus qu'avec le même argent placé dans l'indice {indice}.":
        "{gain} since the start, i.e. {rendement} of the money invested: {ecart} more than with the same money in the {indice} index.",
    "{gain} depuis le début, soit {rendement} de l'argent investi : {ecart} de moins qu'avec le même argent placé dans l'indice {indice}.":
        "{gain} since the start, i.e. {rendement} of the money invested: {ecart} less than with the same money in the {indice} index.",
    "{gain} depuis le début, soit {rendement} de l'argent investi.": "{gain} since the start, i.e. {rendement} of the money invested.", "À regarder :": "Worth a look:",
    "Rien à signaler dans la répartition du portefeuille.": "Nothing to report in the way the portfolio is spread.", "À faire :": "To do:",
    "Le solde espèces est négatif, ajoutez vos versements (« Ajouter des opérations ») ou saisissez le solde de votre relevé.":
        "The cash balance is negative: add your deposits (\"Add transactions\") or enter the balance from your statement.",
    "Piste :": "Idea:",
    "Rien d'urgent : continuez vos versements réguliers et revenez après vos prochains achats.": "Nothing urgent: keep up your regular deposits and come back after your next purchases.",
    # --- composants.py
    "1M": "1M", "6M": "6M", "1A": "1Y", "3A": "3Y", "sur 1 mois": "over 1 month", "sur 6 mois": "over 6 months", "sur 1 an": "over 1 year", "sur 3 ans": "over 3 years",
    "en {annee}": "in {annee}", "Tout": "All", "depuis le début": "since inception", "Titres détenus": "Current holdings", "Titres vendus": "Sold securities",
    "Dividendes et coupons": "Dividends and coupons", "dividendes": "dividends", "Frais de compte": "Account fees", "Valeur aujourd'hui": "Value today", "Déjà récupéré": "Already taken out",
    "Valeur du portefeuille": "Portfolio value", "Valeur le {date}": "Value on {date}", "Argent encore engagé": "Money still committed",
    "soit {pct} de l'argent investi": "i.e. {pct} of the money invested", "soit {pct} {duree}, sans compter vos versements": "i.e. {pct} {duree}, not counting your deposits",
    "soit {pct} depuis le {date}": "i.e. {pct} since {date}",
    "Courbe de la valeur du portefeuille. Flèches gauche et droite pour lire une date.": "Portfolio value over time. Left and right arrows to read a date.",
    "Gain depuis le début": "Gain since the start", "{pct} de l'argent investi": "{pct} of the money invested",
    "Ce que votre portefeuille vous a fait gagner : ce qu'il vaut, plus ce que vous en avez déjà retiré (ventes et dividendes), moins ce que vous y avez mis. Frais compris.":
        "What your portfolio has earned you: what it is worth, plus what you have already taken out (sales and dividends), minus what you put in. Fees included.",
    "Rendement par an": "Return per year", "en moyenne": "on average",
    "Taux de rendement interne (TRI) : il tient compte de la date et du montant de chacun de vos versements":
        "Internal rate of return (IRR): it takes into account the date and amount of each deposit",
    "D'où vient ce gain": "Where this gain comes from", "{pct} du total": "{pct} of the total", "Aujourd'hui": "Today",
    "Courbe. Flèches gauche et droite pour lire une date.": "Curve. Left and right arrows to read a date.",
    "Cliquer pour masquer ou afficher cette courbe": "Click to hide or show this curve", "{ecart} de plus pour vous": "{ecart} more for you",
    "{ecart} d'avance pour vous": "{ecart} ahead for you", "{ecart} de moins pour vous": "{ecart} less for you", "{ecart} de retard pour vous": "{ecart} behind for you", "pts": "pts",
    "{bas} à {haut}": "{bas} to {haut}", "au": "to", "et {n} autres": "and {n} more",
    "Les barres sous la courbe sont vos achats (vers le haut) et vos ventes (vers le bas). Survolez-les pour les lire.":
        "The bars under the curve are your purchases (up) and your sales (down). Hover to read them.",
    "Courbes": "Curves", "Barres": "Bars", "date": "date", "prix": "price", "achat de {nom}, {montant}": "purchase of {nom}, {montant}",
    "vente de {nom}, {montant}": "sale of {nom}, {montant}", "Meilleur mois :": "Best month:", "pire mois :": "worst month:", "Année": "Year", "Unité": "Unit",
    "de ce que vous aviez en début de mois": "of what you had at the start of the month", "Gain mois par mois": "Gain month by month",
    "Sur 100 jours de bourse, {n} font perdre |plus de {var}|, et {cvar} en moyenne. Survolez un jour pour lire ce qu'il représente.":
        "Out of 100 trading days, {n} lose |more than {var}|, and {cvar} on average. Hover over a day to read what it stands for.",
    "Le {n}plus mauvais jour sur 100": "The {n}worst day out of 100", "Le {n}meilleur jour sur 100": "The {n}best day out of 100", "entre {a} et {b}": "between {a} and {b}", "soit": "i.e.",
    "Les pires jours": "Worst days", "Les meilleurs": "Best days",
    "Cent jours de bourse, du pire au meilleur. Flèches gauche et droite pour lire chaque jour.": "One hundred trading days, from worst to best. Left and right arrows to read each day.",
    "Cent jours de bourse, du pire au meilleur": "One hundred trading days, from worst to best", "Chiffres clés": "Key figures", "Classe": "Asset class", "Région": "Region",
    "Secteur": "Sector", "Devise": "Currency", "Coût d'achat": "Cost", "Déjà gagné sur les ventes": "Already earned on sales", "Dividendes reçus": "Dividends received",
    "Frais payés": "Fees paid", "{n} titre": "{n} share", "{n} titres": "{n} shares", "{pct} de la valeur": "{pct} of the value", "Principales lignes": "Top holdings",
    "{n} lignes détenues": "{n} holdings", "Toutes": "All", "Chercher une ligne": "Find a holding", "Ligne": "Holding", "Sur 1 an": "Over 1 year", "Plus-value": "Gain", "Poids": "Weight",
    "PRU {pru}": "Avg cost {pru}", "Cours sur un an : {pct}": "Price over one year: {pct}", "Cours sur un an :": "Price over one year:",
    "{pct} par rapport à votre PRU": "{pct} against your average cost", "Pas assez de cours pour tracer une courbe.": "Not enough prices to draw a curve.",
    "Aucune ligne ne correspond à « {texte} ».": "No holding matches \"{texte}\".", "Effacer la recherche": "Clear the search",
    "Afficher les {n} autres lignes": "Show the other {n} holdings", "Réduire la liste": "Shorten the list", "Lignes détenues": "Holdings", "achats": "purchases", "Achats": "Purchases",
    "achat": "purchase", "ventes": "sales", "Ventes": "Sales", "vente": "sale", "Dividendes": "Dividends", "dividende": "dividend", "mouvements d'espèces": "cash movements",
    "mouvement d'espèces": "cash movement", "frais": "fees", "frais de compte": "account fees", "Achat": "Purchase", "Vente": "Sale", "Dividende": "Dividend", "Versement": "Deposit",
    "Retrait": "Withdrawal", "Solde saisi": "Balance entered", "Nature": "Kind", "Toutes les années": "All years", "Nom, code ou montant": "Name, code or amount",
    "Télécharger ces opérations (CSV)": "Download these transactions (CSV)", "{q} × {prix}": "{q} × {prix}", "{frais} de frais": "{frais} in fees",
    "{prix}, 1 € = {taux}": "{prix}, €1 = {taux}", "Encaissé moins payé, ce mois-ci": "Received minus paid, this month", "Aucune opération ne correspond.": "No transaction matches.",
    "Effacer les filtres": "Clear the filters", "Afficher {n} opérations de plus (il en reste {reste})": "Show {n} more transactions ({reste} left)",
    "Journal des opérations": "Transaction log", "Avec {noms} et {n} autres": "Through {noms} and {n} others", "Avec {noms}": "Through {noms}",
    "Carte du monde : part de vos actions par pays. Les premiers pays sont dans la liste.": "World map: share of your stocks by country. The top countries are in the list.",
    "de vos actions": "of your stocks", "Aucune exposition": "No exposure", "{pct} du marché mondial": "{pct} of the world market", "Premiers pays": "Top countries",
    "Poids dans le marché mondial": "Weight in the world market", "{n} autres pays": "{n} other countries", "1 autre pays": "1 other country", "Rapprocher": "Zoom", "Amériques": "Americas",
    "Asie": "Asia", "Carte du monde": "World map",
    # --- vues_positions.py
    "Tableau complet, avec toutes les colonnes": "Full table, with every column", "Plus-values latentes par ligne, en graphique": "Unrealised gains by holding, as a chart",
    "Coût d'achat des titres détenus": "Cost of current holdings", "Coût des titres détenus": "Cost of holdings", "Ils valent {montant} aujourd'hui": "Worth {montant} today",
    "Quantité × prix de revient (PRU), frais d'achat compris. Les gains réinvestis y sont comptés : il peut dépasser l'argent que vous avez sorti de votre poche":
        "Quantity × average cost, purchase fees included. Reinvested gains are counted, so it can exceed the money you took out of your pocket",
    "Plus grosse ligne": "Largest holding", "Les 5 plus grosses pèsent {poids} de la valeur": "The 5 largest make up {poids} of the value", "Meilleure ligne": "Best holding",
    "Plus-value latente en % du prix de revient": "Unrealised gain as a % of cost", "Moins bonne ligne": "Weakest holding", "Titre": "Security",
    "Devise de cotation (montants convertis en euros)": "Trading currency (amounts converted into euros)", "Quantité": "Quantity", "PRU": "Avg. cost", "+/- value latente": "Unrealized +/-",
    "Non encaissée : quantité détenue × (cours − PRU)": "Not cashed in: quantity held × (price − average cost)", "+/- value latente %": "Unrealized +/- %",
    "+/- value réalisée": "Realized +/-",
    "Encaissée sur les ventes déjà faites de ce titre (frais de vente déduits)": "Cashed in on the sales already made of this security (selling fees deducted)",
    "Frais de transaction": "Transaction fees",
    "Courtage et frais payés sur les achats et ventes de ce titre, depuis l'origine": "Brokerage and fees paid on purchases and sales of this security, since inception",
    "Titres vendus : {n}, {gain} de plus-values réalisées": "Sold holdings: {n}, {gain} of realised gains", "Frais": "Fees",
    "Espèces : {solde} sur le compte (versements {v}, retraits {r}, frais de compte {f}).": "Cash: {solde} in the account (deposits {v}, withdrawals {r}, account fees {f}).",
    "Un solde en espèces négatif signifie qu'il manque des versements : importez les relevés ou avis d'opération de vos versements (ou ajoutez-les dans « Ajouter des opérations »).":
        "A negative cash balance means some deposits are missing: import the statements or transaction notices of your deposits (or add them in \"Add transactions\").",
    # --- vues_revenus.py
    "Montants nets reçus chaque année, et estimation des 12 prochains mois": "Net amounts received each year, and estimate for the next 12 months",
    "Aucun dividende enregistré pour l'instant (ETF capitalisants, ou dividendes absents du fichier).": "No dividends recorded yet (accumulating ETFs, or dividends missing from the file).",
    "{annee}, à ce jour": "{annee} to date", "À venir": "Next", "Montant net": "Net amount",
    "Estimation des 12 prochains mois : {taux} de la valeur": "Estimate for the next 12 months: {taux} of the value",
    "Dividendes reçus chaque année et estimation": "Dividends received each year and estimate", "Total depuis l'origine": "Total since inception",
    "Estimation sur 12 mois": "12-month estimate",
    "Dividendes reçus ces 12 derniers mois, par part, × quantité détenue aujourd'hui. Une ligne qui n'a rien versé depuis un an compte pour 0.":
        "Dividends received over the last 12 months, per share, × quantity held today. A holding that has paid nothing for a year counts as 0.",
    "Qui les verse : {n} titres": "Who pays them: {n} holdings", "Par part": "Per share", "Rendement": "Return", "Sur 12 mois": "Over 12 months",
    "Estimation prudente : rien n'est deviné pour une ligne qui n'a pas versé de dividende depuis un an. Les dividendes futurs ne sont jamais garantis.":
        "Cautious estimate: nothing is guessed for a holding that has paid no dividend for a year. Future dividends are never guaranteed.",
    # --- vues_transactions.py
    "Modifier les opérations": "Edit transactions", "Supprimer ou corriger n'importe quelle opération du portefeuille": "Delete or correct any transaction in the portfolio",
    "Terminer": "Done", "Tous les types": "All types", "Titres": "Securities", "Tous les titres": "All securities",
    "Les modifications seront enregistrées dans votre espace (chiffré). La version actuelle est conservée : vous pourrez revenir en arrière.":
        "Changes will be saved in your (encrypted) space. The current version is kept: you can go back.",
    "Portefeuille hors de votre espace : les modifications valent pour cette session. Le fichier corrigé pourra être téléchargé.":
        "Portfolio outside your space: changes apply to this session. The corrected file can be downloaded.",
    "Cochez « Supprimer » ou modifiez directement la date, la quantité, le prix ou les frais. Le prix est celui de la devise de cotation du titre.":
        "Tick \"Delete\" or edit the date, quantity, price or fees directly. The price is in the holding's trading currency.",
    "Supprimer": "Delete", "Date": "Date", "Prix": "Price", "Dans la devise de cotation du titre": "In the security's trading currency",
    "Aucune modification pour l'instant.": "No changes yet.", "Récapitulatif": "Summary", "{s} suppression(s), {c} correction(s)": "{s} deletion(s), {c} correction(s)",
    "Supprimée": "Deleted", "quantité": "quantity", "Corrigée": "Corrected", " ; ": "; ", "{champ} : {avant} → {apres}": "{champ}: {avant} → {apres}", "Action": "Action",
    "Opération": "Transaction",
    "Si vous supprimez un achat, supprimez aussi la ou les ventes qui en dépendent (même titre, date postérieure).":
        "If you delete a purchase, also delete the sale(s) that depend on it (same holding, later date).",
    "Annulez cette modification ou indiquez d'abord le solde disponible avec le crayon de la case « Solde espèces ».":
        "Undo this change, or first enter the available balance with the pencil of the \"Cash balance\" box.",
    "Après cette modification, ces titres ne sont plus détenus : {titres}.": "After this change, these holdings are no longer held: {titres}.",
    "Le portefeuille ne peut pas être vide : gardez au moins une opération.": "The portfolio cannot be empty: keep at least one transaction.",
    "Je confirme ces modifications": "I confirm these changes", "Enregistrer les modifications": "Save changes", "Tout annuler": "Cancel all",
    "Portefeuille « {nom} » modifié : {s} suppression(s), {c} correction(s). « Annuler la dernière modification » permet de revenir en arrière.":
        "Portfolio \"{nom}\" updated: {s} deletion(s), {c} correction(s). \"Undo last change\" lets you go back.",
    "Modifications appliquées pour cette session : {s} suppression(s), {c} correction(s). Téléchargez le fichier mis à jour pour le garder.":
        "Changes applied for this session: {s} deletion(s), {c} correction(s). Download the updated file to keep it.",
    "Création ({operations} opérations)": "Created ({operations} transactions)", "Ajout de {n} opération(s)": "{n} transaction(s) added",
    "Suppression de {n} opération(s)": "{n} transaction(s) deleted", "Correction d'opérations": "Transactions corrected", "Annulation de la dernière modification": "Last change undone",
    "Restauration d'une sauvegarde": "Backup restored", "Journal des modifications ({n})": "Change log ({n})", "Modification": "Change", "Opérations après": "Transactions after",
    "« Annuler la dernière modification » peut être répété : jusqu'à {n} versions précédentes sont gardées (chiffrées).":
        "\"Undo the last change\" can be repeated: up to {n} previous versions are kept (encrypted).",
    "Annuler la dernière modification": "Undo last change", "Revenir à la version du {date}": "Go back to the version of {date}",
    "Titres en devise : effet du change {change}, effet des marchés {marche}": "Foreign-currency holdings: currency effect {change}, market effect {marche}",
    "Taux à l'achat": "Purchase rate", "Taux actuel": "Current rate", "Effet marché": "Market effect", "Effet change": "Currency effect", "+/- value": "Gain / loss",
    "Effet change = quantité × cours en devise × (1 / taux actuel − 1 / taux à l'achat). Une devise qui baisse face à l'euro (taux qui monte) donne un effet change négatif.":
        "Currency effect = quantity × price in currency × (1 / current rate − 1 / purchase rate). A currency falling against the euro (rising rate) gives a negative currency effect.",
    "Vue « Tous mes comptes » : choisissez le compte concerné pour le modifier.": "\"All my accounts\" view: choose the account concerned to edit it.",
    "Téléchargez le fichier mis à jour pour le garder.": "Download the updated file to keep it.", "Division ou regroupement d'actions détecté": "Stock split or reverse split detected",
    "1 ancienne → {n} nouvelles": "1 old → {n} new", "{n} anciennes → 1 nouvelle": "{n} old → 1 new",
    "{nature} constaté d'après les cours (date exacte inconnue) : {parite}, {n} opération(s) à convertir, jusqu'au {date}.":
        "{nature} found from prices (exact date unknown): {parite}, {n} transaction(s) to convert, up to {date}.",
    "Division": "Split", "Regroupement": "Reverse split", "{nature} le {date} : {parite} ({n} opération(s) antérieure(s)).": "{nature} on {date}: {parite} ({n} earlier transaction(s)).",
    "Vos prix d'achat d'avant cette date sont dans les anciennes unités, alors que les cours de Yahoo Finance sont ajustés : quantités, valeur et plus-values sont faussées. Ajuster convertit ces opérations (quantité × facteur, prix ÷ facteur) ; le montant investi ne change pas.":
        "Your purchase prices before this date are in the old units, whereas Yahoo Finance prices are adjusted: quantities, value and gains are distorted. Adjusting converts these transactions (quantity × factor, price ÷ factor); the amount invested does not change.",
    "Ajuster les opérations de {ticker}": "Adjust the {ticker} transactions",
    "{n} opération(s) de {ticker} ajustée(s) (division d'actions).": "{n} {ticker} transaction(s) adjusted (stock split).",
    "{nom} ({ticker}) : {q} titre(s) détenu(s) sans prix d'achat (PRU de 0) : toute sa valeur compte comme plus-value.":
        "{nom} ({ticker}): {q} share(s) held without a purchase price (average cost of 0): its whole value counts as a gain.",
    "{nom} ({ticker}) : vente de {q} titre(s) le {date} sans achat enregistré, comptés reçus à un prix de revient nul.":
        "{nom} ({ticker}): sale of {q} share(s) on {date} with no purchase recorded, counted as received at zero cost.",
    "Titres reçus sans prix d'achat (scission, attribution gratuite ?)": "Securities received without a purchase price (spin-off, free allotment?)",
    "Pour un calcul juste, répartissez le prix de revient de la société d'origine entre les deux titres selon la clé publiée par l'émetteur, avec « Modifier les opérations » dans la page « Transactions ».":
        "For a correct figure, split the cost of the original company between the two securities using the ratio published by the issuer, with \"Edit transactions\" on the \"Transactions\" page.",
    "{ticker} : le cours fait un bond de ×{f} le {date} sans que Yahoo Finance l'ait ajusté (regroupement d'actions). Les cours d'avant cette date ont été ramenés dans les nouvelles unités pour les calculs.":
        "{ticker}: the price jumps ×{f} on {date} without Yahoo Finance adjusting it (reverse split). Prices before that date were brought into the new units for the calculations.",
    "{nom} : {k} opération(s) d'avant cette date ramenée(s) dans les nouvelles unités pour les calculs (quantité × {f}, prix ÷ {f}). Votre fichier n'est pas modifié.":
        "{nom}: {k} transaction(s) before that date brought into the new units for the calculations (quantity × {f}, price ÷ {f}). Your file is not changed.",
    "{nom} ({ticker}) vaut {multiple:.0f} fois son prix de revient ({valeur} € pour {investi} € investis). C'est presque toujours un regroupement ou une division d'actions non appliqué, pas une vraie hausse : vérifiez la quantité détenue (avis d'opération sur titres de votre courtier) et corrigez-la avec « Modifier les opérations » dans la page « Transactions ».":
        "{nom} ({ticker}) is worth {multiple:.0f} times its cost (€{valeur} for €{investi} invested). This is almost always a reverse split or stock split that was not applied, not a real rise: check the quantity held (your broker's corporate action notice) and correct it with \"Edit transactions\" on the \"Transactions\" page.",
    "Modifier": "Edit", "Indiquer vous-même le solde disponible sur le compte": "Enter the available balance in the account yourself",
    "Recopiez le solde disponible de votre relevé. Les achats, ventes, versements, retraits, dividendes et frais POSTÉRIEURS à cette date le feront varier automatiquement.":
        "Copy the available balance from your statement. Purchases, sales, deposits, withdrawals, dividends and fees AFTER this date will update it automatically.",
    "Solde disponible (€)": "Available balance (€)", "à la date du": "as of", "Enregistrer le solde": "Save the balance",
    "Solde espèces enregistré : {montant} au {date}.": "Cash balance saved: {montant} as of {date}.", "Revenir au calcul automatique": "Back to automatic calculation",
    "Solde saisi retiré : calcul d'après les versements et retraits.": "Entered balance removed: calculated from deposits and withdrawals.", "l'achat de": "the purchase of",
    "le retrait": "the withdrawal", "les frais": "the fees", "l'opération": "the transaction",
    "Solde insuffisant : {nature} {titre} le {date} ({montant}) laisserait {solde} sur le compte.":
        "Insufficient balance: {nature} {titre} on {date} ({montant}) would leave {solde} in the account.",
    "Titres sans cotation ({n})": "Unlisted securities ({n})",
    "Aucun cours de bourse trouvé : ils comptent au dernier prix connu, que vous pouvez mettre à jour": "No market price found: they count at the last known price, which you can update",
    "**{nom}** compte à {cours} {devise}, {origine} du {date}": "**{nom}** counts at {cours} {devise}, {origine} of {date}", "cours saisi": "price entered",
    "prix de l'opération": "transaction price", "Mettre à jour le cours": "Update the price", "Cours d'un titre ({devise})": "Price of one share ({devise})",
    "Enregistrer le cours": "Save the price", "Cours de {titre} enregistré.": "Price of {titre} saved.", "Titres à vérifier ({n})": "Securities to check ({n})",
    "Mal reconnus : la région, le nom ou la diversification peuvent être faux": "Poorly recognized: the region, name or diversification may be wrong", "Corriger": "Correct",
    "Nom du titre": "Security name", "Ticker Yahoo Finance (facultatif)": "Yahoo Finance ticker (optional)",
    "Ex. ESE.PA, CACC.PA, AAPL : le code du titre sur Yahoo Finance (finance.yahoo.com)": "E.g. ESE.PA, CACC.PA, AAPL: the security's code on Yahoo Finance (finance.yahoo.com)",
    "Pays": "Country", "Non précisé": "Not specified", "Indice suivi, pour un ETF": "Index tracked, for an ETF",
    "Il donne la région et la composition de l'ETF": "It gives the ETF's region and composition", "Enregistrer": "Save", "{titre} corrigé.": "{titre} corrected.",
    "{n} opération(s) écrites avec un code ISIN : ticker et nom du titre corrigés dans le portefeuille.":
        "{n} transaction(s) written with an ISIN code: ticker and security name corrected in the portfolio.",
    # --- vues_mouvements.py
    "Trouver un titre": "Find a security", "Ex. LVMH, MSCI World, FR0000121014…": "E.g. LVMH, MSCI World, FR0000121014…",
    "Aucun titre connu sur cet ordinateur pour « {texte} » : il sera cherché sur Yahoo Finance à l'ajout.":
        "No security known on this computer for \"{texte}\": it will be looked up on Yahoo Finance when added.",
    "Opération sur titres": "Corporate action",
    "Titre introuvable : {titre}. Indiquez son ticker Yahoo Finance (ex. MC.PA).": "Security not found: {titre}. Enter its Yahoo Finance ticker (e.g. MC.PA).",
    "{nature} de {titre} ({ticker}) le {date} : {parite}.": "{nature} of {titre} ({ticker}) on {date}: {parite}.",
    "Aucune opération de ce titre avant cette date : rien à ajuster.": "No transaction in this security before that date: nothing to adjust.",
    "Les {n} opération(s) antérieures seront converties (quantité × {f}, prix ÷ {f}), comme les cours de Yahoo Finance, déjà ajustés.":
        "The {n} earlier transaction(s) will be converted (quantity × {f}, price ÷ {f}), like Yahoo Finance prices, which are already adjusted.",
    "Appliquer aux opérations antérieures": "Apply to earlier transactions", "{n} opération(s) de {ticker} ajustée(s).": "{n} transaction(s) of {ticker} adjusted.",
    "Celles que votre portefeuille contient déjà sont reconnues : rien n'est compté deux fois": "Those your portfolio already holds are recognised: nothing is counted twice",
    "Dans « {nom} »": "In \"{nom}\"",
    "Retour au tableau de bord": "Back to the dashboard", "Depuis un fichier": "From a file", "Saisie manuelle": "Manual entry",
    "Fichiers (CSV, Excel, PDF ou image)": "Files (CSV, Excel, PDF or image)", "{nom} : {n} opération(s) lue(s).": "{nom}: {n} transaction(s) read.", "{nom} : {raison}": "{nom}: {raison}",
    "Pour un format inhabituel, envoyez le fichier depuis la barre latérale : l'assistant d'import vous guidera.":
        "For an unusual layout, upload the file from the sidebar: the import assistant will guide you.",
    "Versement, retrait et frais : mouvements d'espèces du compte, sans titre": "Deposit, withdrawal and fees: cash movements of the account, with no security",
    "Ticker, ISIN, nom ou code Bloomberg": "Ticker, ISIN, name or Bloomberg code",
    "Prix unitaire ou montant": "Unit price or amount",
    "Prix d'un titre dans sa devise de cotation ; pour un dividende, un versement, un retrait ou des frais : le montant total":
        "Price of one security in its trading currency; for a dividend, a deposit, a withdrawal or fees: the total amount", "Frais (€)": "Fees (€)", "Ajouter à la liste": "Add to the list",
    "Indiquez le montant.": "Enter the amount.", "Indiquez le titre.": "Enter the security.", "Recherche du titre...": "Looking up the security...",
    "Vérification avant enregistrement": "Check before saving",
    "Décochez une ligne pour ne pas l'ajouter. Les cellules sont modifiables.": "Untick a row to leave it out. Cells can be edited.", "Ajouter": "Add", "Statut": "Status",
    "{n} opération(s) ajoutée(s), {total} au total ({avant} avant)": "{n} transaction(s) added, {total} in total ({avant} before)", "Enregistrer les opérations": "Save transactions",
    "{n} opération(s) ajoutée(s) à « {nom} ». Vous pouvez annuler cet ajout depuis « Mon compte ».": "{n} transaction(s) added to \"{nom}\". You can undo this from \"My account\".",
    "{n} opération(s) ajoutée(s) pour cette session. Téléchargez le fichier mis à jour pour le garder.": "{n} transaction(s) added for this session. Download the updated file to keep it.",
    "Tout effacer": "Clear all", "Mouvements d'espèces": "Cash movements",
    "{n} opération(s) : versements, retraits ou frais, sans achat ni vente de titres": "{n} transaction(s): deposits, withdrawals or fees, with no purchase or sale of securities",
    "Libellé": "Label", "Montant total (€)": "Total amount (€)",
    "Ces documents ne contiennent aucun achat ni vente : il n'y a pas de portefeuille de titres à analyser. Ajoutez-les au portefeuille qui contient vos achats et ventes : ils compteront dans son solde en espèces et ses frais.":
        "These documents contain no purchase or sale: there is no portfolio of securities to analyze. Add them to the portfolio that holds your purchases and sales: they will count in its cash balance and fees.",
    "Choisissez d'abord votre portefeuille dans la liste de la barre latérale (ou envoyez-le en même temps que ces documents).":
        "First choose your portfolio in the sidebar list (or upload it together with these documents).",
    "Ce document est déjà dans votre portefeuille « {nom} » : rien à ajouter.": "This document is already in your portfolio \"{nom}\": nothing to add.",
    "{n} mouvement(s) déjà dans ce portefeuille : non ajouté(s) une deuxième fois.": "{n} movement(s) already in this portfolio: not added a second time.", "nouvelle": "new",
    "Indiquer le solde disponible avant l'opération": "Enter the available balance before the transaction",
    "Il faut au moins {montant} sur le compte le {date} pour couvrir les opérations suivantes.": "At least {montant} is needed in the account on {date} to cover the following transactions.",
    "Ajouter à « {nom} »": "Add to \"{nom}\"", "{n} mouvement(s) d'espèces ajouté(s) à « {nom} ».": "{n} cash movement(s) added to \"{nom}\".",
    "Le solde des espèces est déjà négatif dans ce portefeuille (des versements manquent sans doute) : indiquez le solde disponible pour que le contrôle reprenne.":
        "The cash balance is already negative in this portfolio (some deposits are probably missing): enter the available balance so the check can resume.",
    "Indiquer le solde disponible (facultatif)": "Enter the available balance (optional)",
    "(montants en devise convertis au taux du jour)": "(foreign-currency amounts converted at today's rate)", "Annuler cette opération": "Cancel this transaction",
    "Mettre ces fichiers de côté et revenir au portefeuille": "Set these files aside and return to the portfolio",
    # --- mouvements.py
    "Opération datée dans le futur : {titre}, le {date}.": "Transaction dated in the future: {titre}, on {date}.",
    "Quantité ou prix nul pour {titre}, le {date}.": "Zero quantity or price for {titre}, on {date}.",
    "Vente de {quantite} {titre} le {date}, mais seulement {detenu} détenu(s) à cette date.": "Sale of {quantite} {titre} on {date}, but only {detenu} held on that date.",
    "déjà dans le portefeuille": "already in the portfolio",
    "ORPEA (devenu emeis) : regroupement de 1 000 actions anciennes en 1 nouvelle, le 22/03/2024": "ORPEA (now emeis): reverse split of 1,000 old shares into 1 new share on 22/03/2024",
    "Casino Guichard-Perrachon : regroupement de 100 actions anciennes en 1 nouvelle, le 14/06/2024":
        "Casino Guichard-Perrachon: reverse split of 100 old shares into 1 new share on 14/06/2024",
    "Atos : regroupement de 10 000 actions anciennes en 1 nouvelle, le 24/04/2025": "Atos: reverse split of 10,000 old shares into 1 new share on 24/04/2025",
    # --- vues_performance.py
    "Le même argent ailleurs": "The same money elsewhere", "Vos opérations": "Your transactions",
    "Ce que vos placements ont gagné ou perdu, versements retirés": "What your investments gained or lost, deposits taken out",
    "Année par année, face à l'indice": "Year by year, against the index",
    "Votre gain réel, et celui du même argent placé dans l'indice ; {annee} n'est pas finie": "Your actual gain, and that of the same money in the index; {annee} is not over",
    "Votre portefeuille": "Your portfolio", "Gain de chaque année : votre portefeuille et l'indice": "Gain of each year: your portfolio and the index",
    "Baisses depuis le plus haut": "Falls from the highest point", "La pire : du {sommet} au {creux}, ": "The worst: from {sommet} to {creux}, ",
    "plus haut pas encore retrouvé": "high not yet recovered", "plus haut retrouvé le {date}": "high recovered on {date}", "Écart au plus haut": "Gap to the high",
    "Au plus bas, le {date}": "At the lowest, on {date}", "Baisse depuis le dernier plus haut, jour par jour": "Fall from the last high, day by day",
    "Mesures de gérant : bêta, alpha, corrélation avec l'indice": "Fund manager measures: beta, alpha, correlation with the index", "Gain réel": "Actual gain",
    "Valeur aujourd'hui {valeur} + déjà récupéré {recupere} − argent investi {investi}": "Value today {valeur} + already taken out {recupere} − money invested {investi}",
    "En moyenne, selon la date de vos versements": "On average, given the dates of your deposits", "Face à l'indice": "Against the index", "mieux que l'indice": "better than the index",
    "moins bien que l'indice": "worse than the index",
    "Valeur du portefeuille − valeur du même argent placé dans l'indice {indice}, aux mêmes dates":
        "Portfolio value − value of the same money placed in the {indice} index, on the same dates",
    "{courtage} de courtage": "{courtage} in trading fees", ", {compte} de frais de compte": ", {compte} in account fees",
    "Depuis le premier achat ; déjà déduits du gain réel": "Since the first purchase; already deducted from the actual gain", "Courbe à afficher": "Chart to show",
    "Mêmes versements et retraits, aux mêmes dates": "Same deposits and withdrawals, on the same dates",
    "Chaque versement achète des parts de l'indice le même jour ; chaque retrait en revend": "Each deposit buys units of the index on the same day; each withdrawal sells some",
    "Sur un Livret A": "In a Livret A", "Taux actuel {taux}": "Current rate {taux}", "Versements moins retraits": "Deposits minus withdrawals",
    "Votre portefeuille, le même argent dans l'indice et sur un Livret A": "Your portfolio, the same money in the index and in a Livret A",
    "Taux officiels du Livret A depuis 2008 ({source}), intérêts ajoutés au capital le 31 décembre, plafond de 22 950 € ignoré. Le Livret A est sans risque : la différence rémunère le risque pris en bourse.":
        "Official Livret A rates since 2008 ({source}), interest added to the capital on 31 December, €22,950 ceiling ignored. The Livret A is risk-free: the difference pays for the risk taken on the stock market.",
    "Achats et ventes posés sous la courbe, pour tout le portefeuille ou une ligne": "Purchases and sales shown under the curve, for the whole portfolio or one holding",
    "Valeur du portefeuille, argent engagé et opérations": "Portfolio value, money committed and transactions",
    "Ces mesures jugent le choix des titres, sans l'effet de la date de vos versements : leurs pourcentages diffèrent donc de votre gain réel.":
        "These measures judge the choice of holdings, without the effect of your deposit dates: their percentages therefore differ from your actual gain.",
    "Obligations": "Bonds", "Monétaire": "Money market",
    "Indice {famille} : le bêta, l'alpha et la corrélation mesurent la sensibilité à un marché d'actions ; face à cet indice, ils ont peu de sens. Comparez surtout les rendements et les volatilités.":
        "{famille} index: beta, alpha and correlation measure sensitivity to an equity market; against this index they make little sense. Compare returns and volatilities instead.",
    "Écart avec l'indice": "Gap with the index", "{x} pts": "{x} pts", "Depuis le début, en points": "Since the start, in points",
    "Performance des titres − performance de l'indice, sur la même période (méthode pondérée par le temps, celle des gérants)":
        "Performance of the securities − performance of the index, over the same period (time-weighted method, the one fund managers use)",
    "Bêta": "Beta", "1 = comme l'indice": "1 = same as the index", "Sensibilité du portefeuille aux mouvements de l'indice": "Sensitivity of the portfolio to index movements",
    "Alpha de Jensen": "Jensen's alpha", "Par an": "Per year", "Performance non expliquée par l'exposition au marché (MEDAF)": "Performance not explained by market exposure (CAPM)",
    "Corrélation": "Correlation", "Tracking error": "Tracking error", "Annualisée": "Annualised",
    "Volatilité de l'écart de rendement avec l'indice": "Volatility of the return difference with the index", "Ratio d'information": "Information ratio",
    "Écart / tracking error": "Excess return / tracking error", "Vos titres": "Your holdings", "Depuis le début de la période": "Since the start of the period",
    "Performance de vos titres et de l'indice, sans les versements": "Return of your holdings and of the index, without deposits",
    # --- vues_ligne.py
    "Cours et PRU": "Price and average cost", "Courbe": "Chart", "Tout le portefeuille": "Whole portfolio", "vendue": "sold", "Pas de cours pour cette ligne.": "No prices for this holding.",
    "Vue": "View", "Votre prix de revient, frais compris": "Your average cost, fees included", "Cours du titre et prix de revient": "Share price and average cost",
    "Le titre": "The security", "Cours du titre et de l'indice": "Price of the holding and of the index", "Valeur de la ligne": "Value of the holding",
    "Investi dans la ligne": "Invested in this holding", "Quantité × PRU, frais compris": "Quantity × average cost, fees included",
    "Valeur de la ligne et argent investi": "Value of the holding and money invested", "Plus-value latente": "Unrealised gain", "Ligne vendue": "Sold holding",
    # --- vues_diversification.py
    "Premier pays": "Top country", "Premier secteur": "Top sector", "Plus grosse entreprise": "Largest company", "Monnaies étrangères": "Foreign currencies",
    "Lignes qui bougent ensemble": "Holdings that move together", "Sensibilité aux taux": "Interest-rate sensitivity", "Carte": "Map", "Secteurs": "Sectors", "Monnaies": "Currencies",
    "Classes d'actifs": "Asset classes", "Lignes": "Rows", "Sensibles": "Sensitive", "Cycliques": "Cyclical", "Défensifs": "Defensive", "Face au marché mondial": "Against the world market",
    "Monnaies et taux": "Currencies and rates", "Plus grosses lignes": "Largest holdings", "Corrélations": "Correlations",
    "Lecture de ce que contiennent vos ETF...": "Looking inside your ETFs...", "Repères pour un profil": "Benchmarks for a profile", "Profil": "Profile",
    "Un profil prudent supporte moins bien les écarts : sa zone de confort est plus étroite.": "A cautious profile tolerates gaps less well: its comfort zone is narrower.",
    "Ces repères décrivent des usages, pas des règles. Ils s'appuient sur la composition approchée des indices et sur des données passées : ce n'est pas un conseil en investissement.":
        "These benchmarks describe common practice, not rules. They rely on the approximate make-up of the indices and on past data: this is not investment advice.",
    "{n} lignes, {k} paris différents": "{n} holdings, {k} different bets", "{n} lignes qui bougent chacune à leur façon": "{n} holdings that each move their own way",
    "Une seule ligne": "A single holding",
    "En regardant dans vos ETF, votre argent est placé dans {n} pays. Des lignes qui montent et baissent ensemble ne comptent que pour un pari : c'est ce second chiffre qui dit si vous êtes vraiment diversifié.":
        "Looking inside your ETFs, your money is invested in {n} countries. Holdings that rise and fall together count as one bet: that second figure tells you whether you are really diversified.",
    "Rien de ce que vous détenez n'est rattaché à un pays (or, cryptoactifs, titres non classés).": "Nothing you hold is tied to a country (gold, crypto-assets, unclassified securities).",
    "{n} repère(s) sur {total} dans la zone de confort": "{n} benchmark(s) out of {total} within the comfort zone", "Ce qui va bien": "What works well",
    "Cryptoactifs : {poids} du portefeuille, au-delà de la zone de confort ({confort}).": "Crypto-assets: {poids} of the portfolio, beyond the comfort zone ({confort}).",
    "Le bitcoin a perdu plus de la moitié de sa valeur en 2018, puis en 2022 : une baisse de 50 % vous coûterait environ {perte}.":
        "Bitcoin lost more than half its value in 2018, then again in 2022: a 50% fall would cost you about {perte}.",
    "Cryptoactifs : {poids} du portefeuille, dans la zone de confort.": "Crypto-assets: {poids} of the portfolio, within the comfort zone.",
    "Sans compter {n} ligne(s) sans cours de bourse.": "Not counting {n} holding(s) with no market price.",
    "Pas encore assez d'historique": "Not enough history yet", "Voir les crises rejouées": "See the replayed crises",
    "Le risque se mesure sur les variations de chaque jour : il en faut au moins {minimum}, votre portefeuille en a {n}.": "Risk is measured on daily changes: at least {minimum} are needed, your portfolio has {n}.",
    "En attendant, « Analyses avancées » rejoue les crises passées sur vos titres d'aujourd'hui, et « Diversification » montre où vous êtes concentré.":
        "In the meantime, “Advanced analysis” replays past crises on the securities you hold today, and “Diversification” shows where you are concentrated.",
    "Où va chaque euro": "Where each euro goes", "ETF répartis selon leur indice, au {date}": "ETFs split by their index, as of {date}", "Afficher": "Show",
    "Poche actions seulement. Hors carte : {detail}.": "Stocks only. Not on the map: {detail}.", "Plus-value {pv}": "Gain {pv}", "Surtout : {noms}": "Mostly: {noms}",
    "Vos repères": "Your benchmarks",
    "La bande claire est la zone de confort. Ouvrez une ligne pour savoir d'où vient le chiffre, et combien il faudrait pour le changer.":
        "The light band is the comfort zone. Open a row to see where the figure comes from and how much it would take to change it.",
    "Dans la zone": "In the zone", "Un peu au-delà": "Slightly beyond", "Nettement au-delà": "Well beyond", "{n} ans": "{n} years", "dont {devise}": "including {devise}",
    "Cette part vient surtout de {sources}.": "This share mostly comes from {sources}.",
    "Une baisse de 20 % de cette seule bourse ferait perdre environ {perte}.": "A 20% fall in this market alone would cost about {perte}.",
    "Une baisse de 20 % de ce seul secteur ferait perdre environ {perte}.": "A 20% fall in this sector alone would cost about {perte}.",
    "Une chute de 30 % de ce titre coûterait environ {perte}.": "A 30% fall in this stock would cost about {perte}.",
    "Si le dollar perdait 10 % face à l'euro, vous perdriez environ {perte}.": "If the dollar lost 10% against the euro, you would lose about {perte}.",
    "Si les taux montent d'un point, vos obligations perdent environ {perte}.": "If rates rise by one point, your bonds lose about {perte}.",
    "0 : vos lignes bougent chacune de leur côté ; 1 : toutes ensemble. Une autre classe d'actifs ou une autre zone fait baisser ce chiffre.":
        "0: your holdings each move their own way; 1: all together. Another asset class or region lowers this figure.",
    "Un ETF coté en euros reste exposé aux monnaies de ce qu'il contient, sauf s'il est couvert (« EUR Hedged »).":
        "An ETF quoted in euros is still exposed to the currencies of what it holds, unless it is hedged (\"EUR Hedged\").",
    "Confort jusqu'à {x}": "Comfortable up to {x}", "Marché mondial {x}": "World market {x}", "Votre prochain versement": "Your next deposit",
    "Réparti vers les zones les plus en retard sur le marché mondial, sans rien vendre": "Spread across the regions furthest behind the world market, without selling anything",
    "Montant (€)": "Amount (€)",
    "{avant} de vos actions aujourd'hui, {apres} après ; {monde} dans le marché mondial": "{avant} of your stocks today, {apres} after; {monde} in the world market",
    "Vous y avez déjà une ligne : {nom}": "You already hold: {nom}", "Aucune de vos lignes n'est placée surtout dans cette zone": "None of your holdings is mainly invested in this region",
    "Côté secteurs, ce qui est le moins représenté : {liste}.": "On sectors, the least represented: {liste}.",
    "{nom}, {part} de vos actions contre {monde} dans le monde": "{nom}, {part} of your stocks against {monde} worldwide",
    "Vous visez une autre répartition que celle du marché mondial ? « Allocation cible » suit vos propres objectifs.":
        "Aiming for a different split from the world market? \"Target allocation\" follows your own goals.",
    "Fixer mes objectifs": "Set my goals", "Pourquoi un PEA peut être exposé aux États-Unis ou à l'Asie": "Why a PEA can be exposed to the United States or Asia",
    "{part} de votre portefeuille passe par des ETF « PEA » à réplication synthétique. Juridiquement, ils détiennent des actions européennes ; un contrat d'échange (swap) leur donne la performance de leur indice. Cette page retient donc l'exposition réelle, celle de l'indice, et votre PEA reste en règle. Le risque propre à ces fonds est celui de la banque qui signe le contrat, limité à 10 % de l'actif par la réglementation européenne.":
        "{part} of your portfolio goes through synthetic \"PEA\" ETFs. Legally they hold European shares; a swap contract gives them the return of their index. This page therefore uses the real exposure, that of the index, and your PEA stays compliant. The specific risk of these funds is the bank that signs the contract, capped at 10% of assets by European rules.",
    "Pour aller plus loin": "Going further", "Détail à afficher": "Detail to show", "Régions": "Regions", "Vos actions, et {indice}": "Your stocks, and {indice}",
    "Pas de poche actions à analyser.": "No equity allocation to analyse.", "Écarts par pays": "Gaps by country", "Écart": "Difference", "{n} pts": "{n} pts",
    "Part de la valeur et part du risque, par région": "Share of value and share of risk, by region",
    "Une région qui apporte plus de risque que de valeur est plus agitée que les autres, ou plus liée au reste.":
        "A region that brings more risk than value is more volatile than the others, or more tied to the rest.",
    "Part du risque": "Share of risk", "Part de la valeur": "Share of value",
    "Tout le portefeuille ; l'or, coté en dollars, est compté à part": "The whole portfolio; gold, quoted in dollars, is counted separately", "Poche obligataire": "Bond allocation",
    "Sensibilité moyenne": "Average duration", "Duration : durée de vie moyenne pondérée des flux": "Duration: weighted average life of the cash flows",
    "Si les taux montent d'un point": "If rates rise by one point", "{pct} du portefeuille": "{pct} of the portfolio",
    "Approximation : le prix varie d'environ − sensibilité × variation des taux. Les obligations offrent ensuite un meilleur rendement.":
        "Approximation: the price changes by about − duration × change in rates. Bonds then offer a better yield.",
    "Le portefeuille ne contient pas d'obligations.": "The portfolio holds no bonds.", "Comme {n} lignes de même poids": "Like {n} equal-weight holdings",
    "Nombre effectif = 1 / Σ poids² (inverse de l'indice de Herfindahl)": "Effective number = 1 / Σ weight² (inverse of the Herfindahl index)", "5 premières lignes": "Top 5 positions",
    "10 premières lignes": "Top 10 positions", "Actions de plus de 5 %": "Stocks above 5%", "Un fonds grand public s'arrête à 40 %": "A retail fund stops at 40%",
    "Règle 5/10/40 des fonds européens : une ligne ≤ 10 %, et les lignes de plus de 5 % ≤ 40 % au total":
        "5/10/40 rule for European funds: one holding ≤ 10%, and holdings above 5% ≤ 40% in total",
    "Les 15 premières lignes": "The top 15 holdings", "Cumul": "Cumulative", "Au moins deux lignes sont nécessaires.": "At least two positions are needed.",
    "Corrélation moyenne": "Average correlation", "Entre deux euros placés au hasard": "Between two euros picked at random",
    "Moyenne pondérée par les poids des lignes": "Average weighted by the size of the holdings", "Ratio de diversification": "Diversification ratio",
    "1 = aucune diversification": "1 = no diversification", "Somme des volatilités pondérées / volatilité du portefeuille": "Sum of weighted volatilities / portfolio volatility",
    "Paris différents": "Different bets", "Pour {n} lignes": "For {n} holdings",
    "Groupes de titres corrélés à plus de 0,7 : chacun compte pour un pari": "Groups of holdings with a correlation above 0.7: each counts as one bet",
    "Les jours de forte baisse": "On sharp-decline days", "Corrélation moyenne, 10 % pires jours": "Average correlation, worst 10% of days",
    "Les corrélations montent pendant les crises : la diversification protège alors moins": "Correlations rise during crises: diversification then protects less", "Par titre": "By security",
    "Par classe d'actifs": "By asset class", "Par région": "By region", "Par secteur": "By sector", "Qui bouge avec qui": "What moves with what",
    "En rouge, ils évoluent ensemble ; en bleu, en sens inverse. {n} jours de bourse": "In red they move together; in blue, in opposite directions. {n} trading days",
    "Les paires les plus liées": "The most closely linked pairs", "1 : elles montent et baissent toujours ensemble": "1: they always rise and fall together", "et {nom}": "and {nom}",
    "Les lignes qui diversifient le mieux": "The holdings that diversify best", "Corrélation avec le reste du portefeuille": "Correlation with the rest of the portfolio",
    # --- diversification.py
    "MSCI ACWI": "MSCI ACWI",
    "Pour revenir à {confort} : environ {verser} d'argent neuf investi ailleurs, ou {deplacer} à déplacer.":
        "To get back to {confort}: about {verser} of new money invested elsewhere, or {deplacer} to move.",
    "{sujet} : {poids} de vos actions, au-delà de la zone de confort ({confort}).": "{sujet}: {poids} of your stocks, beyond the comfort zone ({confort}).",
    "Premier pays : {sujet}, {poids} de vos actions ({monde} dans le marché mondial).": "Top country: {sujet}, {poids} of your stocks ({monde} in the world market).",
    "Premier secteur : {sujet}, {poids} de vos actions ({monde} dans le marché mondial).": "Top sector: {sujet}, {poids} of your stocks ({monde} in the world market).",
    "Peu de secteurs défensifs : {poids} de vos actions, contre {monde} dans le marché mondial.": "Few defensive sectors: {poids} of your stocks, against {monde} in the world market.",
    "La santé, la consommation de base et les services publics amortissent souvent les baisses.": "Health care, consumer staples and utilities often cushion falls.",
    "C'est un choix possible pour qui vise le long terme ; le savoir évite d'être surpris par une forte baisse.":
        "It can be a sound choice for the long term; knowing it avoids being surprised by a sharp fall.",
    "Pays émergents : {poids} de vos actions, contre {monde} dans le marché mondial.": "Emerging countries: {poids} of your stocks, against {monde} in the world market.",
    "Ces marchés varient davantage : politique, monnaies, règles pour les actionnaires étrangers.": "These markets vary more: politics, currencies, rules for foreign shareholders.",
    "Un ETF large y répartit le risque mieux que quelques titres.": "A broad ETF spreads the risk there better than a few stocks.",
    "{poids} du portefeuille dépend d'une autre monnaie que l'euro, d'abord le {devise}.": "{poids} of the portfolio depends on a currency other than the euro, first the {devise}.",
    "Si le dollar perdait 10 % face à l'euro, vous perdriez environ {perte}. Il monte aussi souvent pendant les crises : ce risque se compense en partie.":
        "If the dollar lost 10% against the euro, you would lose about {perte}. It also often rises during crises: this risk partly offsets itself.",
    "Des parts couvertes en euros (« EUR Hedged ») effacent ce risque ; en déplacer {deplacer} ramènerait à {confort}.":
        "Units hedged to the euro (\"EUR Hedged\") remove this risk; moving {deplacer} would bring you back to {confort}.",
    "Monnaies : {poids} hors euro, dans la zone de confort.": "Currencies: {poids} outside the euro, within the comfort zone.",
    "{sujet} : {poids} du portefeuille sur une seule entreprise (confort : {confort}).": "{sujet}: {poids} of the portfolio in a single company (comfort zone: {confort}).",
    "{n} actions de plus de 5 % totalisent {poids} du portefeuille.": "{n} stocks above 5% add up to {poids} of the portfolio.",
    "Le résultat dépend de quelques entreprises. À titre de comparaison, un fonds grand public s'arrête à 40 %.":
        "The result depends on a few companies. For comparison, a retail fund stops at 40%.",
    "{noms} : détenu(s) en direct, et sans doute aussi dans votre ETF {indice}.": "{noms}: held directly, and probably also inside your {indice} ETF.",
    "Votre exposition à ces entreprises est plus forte que leur seule ligne ne le montre.": "Your exposure to these companies is higher than their own line shows.",
    "À garder en tête avant de les renforcer.": "Worth remembering before adding to them.",
    "Aucune entreprise ne pèse trop : la plus grosse, {sujet}, fait {poids}.": "No company weighs too much: the largest, {sujet}, makes up {poids}.",
    "Aucune action détenue en direct : vos fonds répartissent déjà l'argent entre de nombreuses entreprises.":
        "No stock held directly: your funds already spread the money across many companies.",
    "Obligations : si les taux montent d'un point, elles perdent environ {perte} (sensibilité de {duration} ans).":
        "Bonds: if rates rise by one point, they lose about {perte} (duration of {duration} years).",
    "Plus cette sensibilité est longue, plus leur prix réagit aux taux, à la baisse comme à la hausse.": "The longer the duration, the more their price reacts to rates, down and up alike.",
    "Des obligations plus courtes (1 à 3 ans) réagissent moins.": "Shorter bonds (1 to 3 years) react less.",
    "{n} lignes évoluent presque ensemble et pèsent {poids} : {noms}.": "{n} holdings move almost together and make up {poids}: {noms}.",
    "Elles comptent pour un seul pari (corrélation de {rho}).": "They count as a single bet (correlation of {rho}).",
    "Les regrouper simplifierait le suivi sans changer le risque ; une autre zone ou une autre classe d'actifs le réduirait.":
        "Merging them would simplify tracking without changing the risk; another region or asset class would reduce it.",
    "Vos lignes évoluent souvent dans le même sens (corrélation moyenne de {rho}).": "Your holdings often move in the same direction (average correlation of {rho}).",
    "Le portefeuille se comporte presque comme un seul placement.": "The portfolio behaves almost like a single investment.",
    "Une autre classe d'actifs (obligations, or) ou une autre zone ferait baisser ce chiffre.": "Another asset class (bonds, gold) or another region would lower this figure.",
    "Les jours de forte baisse, vos lignes se suivent davantage (corrélation de {crise}, contre {rho} d'habitude).":
        "On days of sharp falls, your holdings follow each other more (correlation of {crise}, against {rho} usually).",
    "C'est fréquent : la répartition protège un peu moins au moment des crises.": "This is common: diversification protects a little less during crises.",
    "« Analyses avancées » rejoue 2008 et 2020 sur votre portefeuille.": "\"Advanced analysis\" replays 2008 and 2020 on your portfolio.",
    "Des amortisseurs : {noms} ({poids} du portefeuille) évoluent peu avec le reste.": "Shock absorbers: {noms} ({poids} of the portfolio) move little with the rest.",
    "{n} lignes, {blocs} paris différents : elles ne bougent pas toutes ensemble.": "{n} holdings, {blocs} different bets: they do not all move together.",
    # --- expositions.py
    "S&P 500": "S&P 500", "Nasdaq-100": "Nasdaq-100", "CAC 40": "CAC 40", "Euro Stoxx 50": "Euro Stoxx 50", "MSCI World": "MSCI World", "très forte": "very strong", "forte": "strong",
    "modérée": "moderate", "faible": "weak",
    # --- vues_risque.py
    "Niveau de confiance": "Confidence level",
    "VaR à 95 % : perte qu'on ne dépasse pas 95 jours sur 100. Le niveau choisi vaut aussi pour le rapport PDF.":
        "95% VaR: the loss not exceeded on 95 days out of 100. The chosen level also applies to the PDF report.",
    "Niveau de confiance de la VaR": "VaR confidence level", "{nom} : {valeur}": "{nom}: {valeur}", "Un mauvais jour": "A bad day", "VaR {niveau}, soit {pct}": "VaR {niveau}, i.e. {pct}",
    "Dans {niveau} des jours, la perte ne dépasse pas ce montant": "On {niveau} of days, the loss does not exceed this amount", "Un très mauvais jour": "A very bad day",
    "CVaR, soit {pct}": "CVaR, i.e. {pct}", "Expected shortfall : perte moyenne les jours où la VaR est dépassée": "Expected shortfall: average loss on days when the VaR is exceeded",
    "Ratio de Sharpe": "Sharpe ratio", "(Rendement − taux sans risque) / volatilité": "(Return − risk-free rate) / volatility", "Ratio de Sortino": "Sortino ratio",
    "Ne pénalise que les baisses": "Only penalises downside moves", "D'après {n} jours observés": "From {n} observed days",
    "Distribution des rendements quotidiens": "Distribution of daily returns",
    "Jours observés comparés à la loi normale de même moyenne et même volatilité": "Observed days compared with a normal distribution of same mean and volatility",
    "Quatre façons d'estimer la perte d'un mauvais jour": "Four ways to estimate a bad day's loss", "VaR historique": "Historical VaR", "VaR loi normale": "Normal VaR",
    "VaR Cornish-Fisher": "Cornish-Fisher VaR", "CVaR (Expected Shortfall)": "CVaR (Expected Shortfall)", "Perte d'un mauvais jour ({niveau})": "Loss on a bad day ({niveau})", "n.d.": "n/a",
    "Cornish-Fisher : VaR de la loi normale corrigée de l'asymétrie et de la kurtosis.": "Cornish-Fisher: normal VaR corrected for skewness and kurtosis.",
    "Non disponible ici : elles sont trop fortes, la correction n'est plus fiable.": "Not available here: they are too strong for the correction to be reliable.",
    "Forme de la distribution : asymétrie, kurtosis, test de normalité": "Shape of the distribution: skewness, kurtosis, normality test", "Asymétrie": "Skewness",
    "0 pour une loi normale": "0 for a normal distribution",
    "Skewness. Négative : les fortes baisses sont plus fréquentes que les fortes hausses.": "Negative: large falls are more frequent than large rises.",
    "Kurtosis en excès": "Excess kurtosis", "Positive : « queues épaisses », davantage de journées extrêmes que prévu.": "Positive: \"fat tails\", more extreme days than expected.",
    "Jours extrêmes (> 3 σ)": "Extreme days (> 3 σ)", "{theo} selon la loi normale": "{theo} under a normal distribution", "Test de Jarque-Bera": "Jarque-Bera test",
    "Normalité rejetée": "Normality rejected", "Normalité non rejetée": "Normality not rejected",
    "JB = n/6 × (S² + K²/4). Sous la loi normale, p-value = exp(−JB/2).": "JB = n/6 × (S² + K²/4). Under normality, p-value = exp(−JB/2).",
    # --- lecture.py
    "Asymétrie de {s} : les fortes baisses sont plus fréquentes ou plus violentes que les fortes hausses.": "Skewness of {s}: large falls are more frequent or more severe than large rises.",
    "Asymétrie de {s} : les fortes hausses l'emportent sur les fortes baisses.": "Skewness of {s}: large rises outweigh large falls.",
    "Asymétrie de {s} : la distribution est à peu près symétrique.": "Skewness of {s}: the distribution is roughly symmetrical.",
    "Kurtosis en excès de {k} : « queues épaisses ». Les journées à plus de 3 écarts-types représentent {obs} des jours, contre {theo} selon la loi normale (×{ratio}).":
        "Excess kurtosis of {k}: \"fat tails\". Days beyond 3 standard deviations make up {obs} of days, versus {theo} under a normal distribution (×{ratio}).",
    "Kurtosis en excès de {k} : queues légèrement plus épaisses que la loi normale.": "Excess kurtosis of {k}: tails slightly fatter than a normal distribution.",
    "Kurtosis en excès de {k} : pas plus de journées extrêmes que ne le prévoit la loi normale.": "Excess kurtosis of {k}: no more extreme days than a normal distribution predicts.",
    "Le test de Jarque-Bera rejette la loi normale (p-value {p}) : les VaR calculées avec la loi normale sont à prendre avec prudence.":
        "The Jarque-Bera test rejects normality (p-value {p}): VaRs based on the normal distribution should be used with caution.",
    "Le test de Jarque-Bera ne rejette pas la loi normale (p-value {p}).": "The Jarque-Bera test does not reject normality (p-value {p}).",
    "La VaR historique ({h}) dépasse la VaR de la loi normale ({n}) : la loi normale sous-estime ici la perte d'un mauvais jour.":
        "Historical VaR ({h}) exceeds normal VaR ({n}): the normal distribution underestimates the loss on a bad day here.",
    "La VaR historique ({h}) est inférieure à la VaR de la loi normale ({n}) à ce niveau de confiance : les pertes extrêmes se concentrent sur quelques jours, que la CVaR mesure mieux.":
        "Historical VaR ({h}) is below normal VaR ({n}) at this confidence level: extreme losses are concentrated on a few days, which CVaR captures better.",
    "VaR historique et VaR de la loi normale sont proches ({h} et {n}).": "Historical and normal VaR are close ({h} and {n}).", " et ": " and ", "renforcer {noms}": "increase {noms}",
    "alléger {noms}": "reduce {noms}",
    "Le portefeuille actuel est déjà très proche du portefeuille « {cible} ».": "The current portfolio is already very close to the \"{cible}\" portfolio.",
    "Pour atteindre le portefeuille « {cible} » : {actions}": "To reach the \"{cible}\" portfolio: {actions}", "{n} titre(s) à vendre entièrement.": "{n} holding(s) to sell entirely.",
    "Au total, {part} du portefeuille change de place.": "In total, {part} of the portfolio is reallocated.",
    "La part en {classe} passe de {avant} à {apres}.": "The {classe} share goes from {avant} to {apres}.",
    "Dans 90 % des scénarios, la valeur dans {n} ans se situe entre {bas} et {haut}.": "In 90% of scenarios, the value in {n} years lies between {bas} and {haut}.",
    "Probabilité de finir sous le montant investi ({investi}) : {p}.": "Probability of ending below the amount invested ({investi}): {p}.",
    "Probabilité de doubler le montant investi : {p}.": "Probability of doubling the amount invested: {p}.",
    "La moyenne ({moyenne}) dépasse la médiane ({mediane}) : quelques scénarios très favorables tirent la moyenne vers le haut (distribution asymétrique, dite log-normale). La médiane est le repère le plus représentatif.":
        "The mean ({moyenne}) is above the median ({mediane}): a few very favourable scenarios pull the mean up (skewed, so-called log-normal distribution). The median is the more representative benchmark.",
    # --- vues_actualites.py
    "Résultats": "Results",
    "La liste n'a pas pu être enregistrée dans votre espace : elle vaut pour cette session.": "The list could not be saved in your space: it applies to this session.",
    "{nom} : cours {cours} ({regle} {seuil})": "{nom}: price {cours} ({regle} {seuil})", "au-dessus de": "above", "en dessous de": "below",
    "{nom} : {variation} aujourd'hui (seuil {seuil})": "{nom}: {variation} today (threshold {seuil})", "Alertes de cours atteintes :": "Price alerts reached:",
    "Langue et sources des articles": "Language and sources of the articles", "Langue des articles": "Language of the articles", "Français": "French", "Anglais": "English",
    "Google Actualités": "Google News",
    "Flux public et gratuit de Google Actualités, en plus de Yahoo Finance. Google voit alors le nom des sociétés recherchées.":
        "Free public Google News feed, in addition to Yahoo Finance. Google then sees the names of the companies searched.",
    "Mettre à jour les actualités": "Update the news", "Télécharge les articles, fiches et rendez-vous (Internet nécessaire)": "Downloads articles, profiles and events (Internet needed)",
    "Téléchargement des actualités...": "Downloading the news...", "Articles cette semaine": "Articles this week", "Sur {n} société(s) surveillée(s)": "Out of {n} company(ies) followed",
    "Plus forte variation du jour": "Biggest move of the day", "Dernière séance connue, et son effet sur votre ligne": "Last known session, and its effect on your holding",
    "Prochains résultats": "Next results", "Prochain dividende": "Next dividend", "Le {date}, dans {n} jours": "On {date}, in {n} days",
    "Connu après une mise à jour": "Known after an update", "Mis à jour le {date} à {heure}": "Updated on {date} at {heure}", "Fil d'actualité": "News feed",
    "Pas encore téléchargé": "Not downloaded yet", "Sans réponse : {liste}.": "No answer: {liste}.",
    "Cliquez sur « Mettre à jour les actualités » pour lire les articles sur {n} société(s), les prochains résultats et les dividendes (Internet nécessaire). Rien n'est téléchargé tant que vous ne le demandez pas ; ensuite, le fil se relit hors connexion.":
        "Click \"Update the news\" to read articles about {n} company(ies), the next results and dividends (Internet required). Nothing is downloaded until you ask; the feed can then be read offline.",
    "Pas encore dans le fil : {liste} (mettez à jour).": "Not yet in the feed: {liste} (update).", "Société": "Company", "Toute la liste": "Whole list", "Rechercher": "Search",
    "Mot du titre…": "Word in the title…",
    "{nom} {variation} à la dernière séance{effet} : les articles récents peuvent l'expliquer.": "{nom} {variation} in the last session{effet}: recent articles may explain it.",
    " (votre ligne : {montant})": " (your holding: {montant})",
    "Seuls le titre, la source, la date et le lien sont affichés. Sources : Yahoo Finance et, si la case est cochée, Google Actualités.":
        "Only the title, source, date and link are shown. Sources: Yahoo Finance and, if the box is ticked, Google News.",
    "Aucun article pour cette sélection.": "No article for this selection.", "Hier": "Yesterday", "Date inconnue": "Unknown date", "Liste de surveillance": "Watchlist",
    "Vos lignes y sont d'office ; les plus agitées du jour d'abord": "Your holdings are there by default; the day's biggest movers first", "suivie": "followed",
    "Vue « Tous mes comptes » : la liste se modifie depuis chaque compte.": "\"All my accounts\" view: the list is edited from each account.", "Modifier la liste": "Edit the list",
    "Ajouter une société": "Add a company", "Nom, ticker ou ISIN…": "Name, ticker or ISIN…",
    "Décochez une société pour ne plus voir ses nouvelles ; les ETF et fonds sont décochés au départ.": "Untick a company to stop seeing its news; ETFs and funds start unticked.",
    "Suivre": "Follow", "Alertes de cours": "Price alerts",
    "Vérifiées à l'ouverture du logiciel et signalées dans la Vue d'ensemble ; rien n'est envoyé": "Checked when the app opens and shown in the Overview; nothing is sent",
    "Supprimer cette alerte": "Delete this alert", "Ajouter une alerte": "Add an alert", "Condition": "Condition",
    "Seuil (cours dans la devise de cotation, ou %)": "Threshold (price in the trading currency, or %)", "Enregistrer l'alerte": "Save the alert",
    "Indiquez un seuil supérieur à 0.": "Enter a threshold above 0.", "Fiche société": "Company profile",
    "Fiche non encore téléchargée : cliquez sur « Mettre à jour les actualités ».": "Profile not downloaded yet: click \"Update the news\".", "Capitalisation": "Market cap", "PER": "P/E",
    "Rendement du dividende": "Dividend yield", "Variation sur 1 an": "1-year change", "Poids dans votre portefeuille": "Weight in your portfolio",
    "Votre plus-value latente": "Your unrealised gain", "Données Yahoo Finance (en anglais pour la description).": "Yahoo Finance data.",
    "Ouvrir le site de la société": "Open the company's website", "Agenda": "Calendar", "Résultats et dividendes à venir": "Upcoming results and dividends",
    ", environ {montant} par an pour vous": ", about {montant} a year for you",
    # --- vues_allocation.py
    "Vos objectifs": "Your goals",
    "Modifiez la colonne « Cible » ; un ETF MSCI World compte dans « Actions Monde »": "Edit the \"Target\" column; an MSCI World ETF counts in \"Global stocks\"",
    "Au départ : votre répartition actuelle, arrondie à 5 points. Modifiez la colonne « Cible » ; un ETF MSCI World compte dans « Actions Monde »":
        "To start: your current split, rounded to 5 points. Edit the \"Target\" column; an MSCI World ETF counts in \"Global stocks\"",
    "Poche": "Bucket", "Cible (%)": "Target (%)", "Total des cibles : {total}. Retirez {n} points pour revenir à 100 %.": "Targets add up to {total}. Remove {n} points to get back to 100%.",
    "Total des cibles : {total}. Ajoutez {n} points pour arriver à 100 %.": "Targets add up to {total}. Add {n} points to reach 100%.",
    "{montant} de trop": "{montant} too much", "il manque {montant}": "{montant} short", "sur la cible": "on target",
    "Trait : votre cible. Survolez une ligne pour lire l'écart en euros.": "Mark: your target. Hover over a row to read the gap in euros.", "Enregistrer ces objectifs": "Save these targets",
    "Réparti vers les poches en retard sur leur cible, sans rien vendre": "Spread across the pockets behind their target, without selling anything",
    "Montant du prochain versement (€)": "Amount of the next contribution (€)",
    "{avant} aujourd'hui, {apres} après ; votre cible est {cible}": "{avant} today, {apres} after; your target is {cible}",
    "Aucune ligne détenue dans cette poche": "No holding in this pocket", "Votre portefeuille est déjà sur la cible.": "Your portfolio is already on target.",
    "Écart à la cible : {avant} points, {apres} après ce versement. Pour l'atteindre exactement sans rien vendre, il faudrait verser {montant}.":
        "Gap to target: {avant} points, {apres} after this deposit. To reach it exactly without selling, you would need to deposit {montant}.",
    "Renforcer les poches en retard évite de vendre celles en avance : ni frais de vente, ni impôt sur une plus-value. Exercice pédagogique, pas un conseil en investissement.":
        "Topping up the pockets that lag avoids selling those that are ahead: no selling fees, no capital gains tax. An educational exercise, not investment advice.",
    "Et si j'achetais…": "What if I bought…",
    "Testez un achat avant de passer l'ordre : effet sur le risque, les expositions et le diagnostic. Rien n'est enregistré.":
        "Test a purchase before placing the order: effect on risk, exposures and the diagnosis. Nothing is saved.",
    "Autre titre…": "Other security…", "Nom, ticker ou ISIN": "Name, ticker or ISIN", "Ticker Yahoo Finance": "Yahoo Finance ticker", "Simuler": "Simulate",
    "Simulation impossible : {erreur}": "Simulation not possible: {erreur}",
    "Cours introuvable pour {ticker} (ticker mal écrit, ou pas d'Internet).": "No price found for {ticker} (misspelt ticker, or no Internet).",
    "Simulation de l'achat...": "Simulating the purchase...",
    "Achat fictif de {q} × {nom} au dernier cours, le {date}.": "Hypothetical purchase of {q} × {nom} at the last price, on {date}.", "Indicateur": "Indicator", "Avant": "Before",
    "Après l'achat": "After the purchase", "Variation": "Change", "Valeur des titres": "Value of the securities", "Volatilité de la répartition (3 ans)": "Allocation volatility (3 years)",
    "Premier pays (actions)": "Top country (equities)", "Premier secteur (actions)": "Top sector (equities)", "Alertes du diagnostic": "Diagnosis alerts",
    "Points d'attention": "Points to watch", "Nouveau : {texte}": "New: {texte}", "Réglé par cet achat : {texte}": "Solved by this purchase: {texte}",
    "Cet achat ne change aucun constat du diagnostic.": "This purchase does not change any finding of the diagnosis.",
    "Volatilité de la répartition : celle qu'aurait eue la nouvelle répartition sur les 3 dernières années. L'achat n'a pas d'histoire : la volatilité passée du portefeuille ne bougerait pas.":
        "Allocation volatility: what the new allocation would have had over the last 3 years. The purchase has no history: the portfolio's past volatility would not move.",
    # --- vues_projection.py
    "Portefeuille récent : moins de 20 jours de cotation. La projection part d'hypothèses par défaut (rendement 6 %, volatilité 15 % par an), à ajuster ci-dessous.":
        "Recent portfolio: fewer than 20 trading days. The projection starts from default assumptions (6% return, 15% volatility per year), to be adjusted below.",
    "Horizon (années)": "Horizon (years)", "Versement mensuel (€)": "Monthly contribution (€)", "Objectif (€, facultatif)": "Target (€, optional)", "0 = pas d'objectif": "0 = no target",
    "Hypothèses de marché : rendement {r}, volatilité {v} par an, d'après votre historique": "Market assumptions: return {r}, volatility {v} per year, from your history",
    "Méthode": "Method", "Loi normale": "Normal distribution", "Historique (bootstrap)": "Historical (bootstrap)",
    "Historique : tire au hasard de vrais jours de bourse du portefeuille, ce qui conserve les krachs réels.":
        "Historical: randomly draws actual trading days of the portfolio, which preserves real crashes.",
    "Rendement annuel supposé": "Assumed annual return",
    "Par défaut : rendement historique. Le réduire donne une projection plus prudente.": "Default: historical return. Lowering it gives a more conservative projection.",
    "Volatilité annuelle": "Annual volatility", "Avec la méthode historique, la volatilité réelle est utilisée.": "With the historical method, the actual volatility is used.",
    "Simulation de Monte-Carlo...": "Running the Monte Carlo simulation...", "Scénario défavorable": "Adverse scenario", "1 chance sur 20 de faire pire": "1 in 20 chance of doing worse",
    "Scénario médian": "Median scenario", "1 chance sur 2 de faire mieux": "1 in 2 chance of doing better", "Scénario favorable": "Favourable scenario",
    "1 chance sur 20 de faire mieux": "1 in 20 chance of doing better", "Probabilité de perte": "Probability of loss", "Sous {montant} investis": "Below {montant} invested",
    "Part des scénarios qui finissent sous la valeur de départ + versements": "Share of scenarios ending below the starting value + contributions", "Objectif atteint": "Target reached",
    "Objectif : {montant}": "Target: {montant}", "Projection sur {n} ans": "{n}-year projection",
    "{n} scénarios simulés ; les zones couvrent 50 % et 90 % des scénarios": "{n} simulated scenarios; the bands cover 50% and 90% of scenarios", "Affichage": "Display",
    "Éventail": "Fan chart", "Nuage de points": "Scatter plot",
    "Nuage de points : chaque point est un scénario, coloré selon sa tranche de probabilité.": "Scatter plot: each dot is a scenario, coloured by probability band.",
    "{n} scénarios affichés : rouge défavorable, gris central, bleu favorable. Survolez un point pour le détail.":
        "{n} scenarios shown: red adverse, grey central, blue favourable. Hover over a dot for details.",
    "Une projection n'est pas une prévision : elle suppose que les hypothèses se vérifient, ce qui n'est jamais garanti. La médiane est le milieu des possibles, et l'écart entre les scénarios grandit avec l'horizon.":
        "A projection is not a forecast: it assumes the hypotheses hold, which is never guaranteed. The median is the middle of what is possible, and the gap between scenarios grows with time.",
    "Distribution de la valeur finale dans {n} ans": "Distribution of the final value in {n} years", "Échelle logarithmique": "Log scale",
    "La valeur finale suit une loi log-normale (rendements composés) : en échelle logarithmique, elle redevient une cloche symétrique.":
        "The final value follows a log-normal distribution (compounded returns): on a log scale it becomes a symmetrical bell curve again.",
    "Une chance sur deux de faire mieux": "One chance in two of doing better", "Argent versé": "Money paid in", "Objectif": "Target", "9 scénarios sur 10": "9 scenarios out of 10",
    "1 scénario sur 2": "1 scenario out of 2", "Dans {n} ans": "In {n} years", "Dans 1 an": "In 1 year",
    "Éventail des valeurs possibles, mois par mois": "Range of possible values, month by month",
    # --- vues_optimisation.py
    "L'optimisation compare plusieurs répartitions entre titres : il faut au moins 2 titres dans le portefeuille.":
        "Optimisation compares allocations across holdings: the portfolio needs at least 2 holdings.",
    "L'optimisation s'appuie sur les rendements passés des titres : elle sera disponible après au moins 20 jours de cotation depuis le premier achat.":
        "Optimisation relies on the securities' past returns: it will be available after at least 20 trading days since the first purchase.",
    "Exercice académique, pas un conseil en investissement. Les rendements espérés sont estimés sur le passé : l'optimiseur surexploite les titres qui ont le mieux marché, sans garantie pour l'avenir.":
        "Academic exercise, not investment advice. Expected returns are estimated from the past: the optimiser over-weights the best past performers, with no guarantee for the future.",
    "Poids maximal par titre": "Maximum weight per security", "sans limite": "no limit",
    "Sans limite, l'optimiseur concentre souvent tout sur 2 ou 3 titres.": "Without a limit, the optimiser often concentrates everything on 2 or 3 securities.",
    "Comparaison de milliers de répartitions...": "Comparing thousands of splits...", "Optimisation impossible : {erreur}": "Optimisation failed: {erreur}",
    "Rendement {r}, volatilité {v}": "Return {r}, volatility {v}", "Portefeuille actuel": "Current portfolio", "Variance minimale": "Minimum variance", "Sharpe maximal": "Maximum Sharpe",
    "Frontière efficiente": "Efficient frontier",
    "Chaque point gris est un portefeuille tiré au hasard : aucun ne dépasse la frontière": "Each grey dot is a random portfolio: none goes beyond the frontier",
    "Répartitions comparées": "Allocations compared",
    "Ce qu'il faudrait changer pour passer du portefeuille actuel au portefeuille choisi, à valeur totale inchangée et hors frais":
        "What would need to change to move from the current portfolio to the chosen one, same total value, before fees",
    "Comparer mon portefeuille à": "Compare my portfolio with",
    "{n} titre(s) inchangé(s) (écart inférieur à 0,25 point) ne sont pas affichés.": "{n} unchanged holding(s) (difference below 0.25 point) are not shown.",
    "{n} autre(s) petit(s) ajustement(s) dans le détail ci-dessous.": "{n} other small adjustment(s) in the detail below.",
    "Détail des écarts, titre par titre": "Differences, holding by holding", "Renforcer": "Increase", "Alléger": "Reduce", "Vendre entièrement": "Sell entirely", "Inchangé": "Unchanged",
    "Actuel": "Current", "Calculé": "Computed", "Écart en euros": "Difference in euros", "Sens de l'écart": "Direction",
    # --- vues_analyses.py
    "Crises et chocs": "Crises and shocks",
    "Ce que votre portefeuille actuel aurait perdu en 2008, en 2020, ou si le dollar chutait": "What today's portfolio would have lost in 2008, in 2020, or if the dollar fell",
    "Classes et secteurs": "Classes and sectors",
    "Quelle partie du portefeuille a fait gagner de l'argent, laquelle en a fait perdre": "Which part of the portfolio made money and which part lost it",
    "Origine de la performance": "Sources of return",
    "L'écart avec l'indice vient-il du choix des régions ou du choix des titres (attribution de Brinson)":
        "Does the gap with the index come from the regions or from the stocks you picked (Brinson attribution)",
    "Origine du risque": "Sources of risk",
    "Quelles lignes font varier le portefeuille, et à quoi ressemblerait un risque réparti également": "Which holdings move the portfolio, and what an evenly spread risk would look like",
    "Comparer des stratégies": "Compare strategies", "Rééquilibrer ou laisser courir, investir en une fois ou progressivement": "Rebalance or let it run, invest all at once or gradually",
    "Éligibilité au PEA": "PEA eligibility", "La part de vos titres qui peut être logée dans un PEA": "The share of your holdings that can be held in a French PEA account",
    "Analyse": "Analysis", "{part} de vos titres peuvent être logés dans un PEA": "{part} of your holdings can be held in a PEA",
    "Actions de sociétés de l'Union européenne ou de l'Espace économique européen, et fonds éligibles":
        "Shares of companies based in the European Union or the European Economic Area, and eligible funds",
    "Éligible au PEA": "Eligible for a PEA", "Compte-titres ou assurance-vie": "Brokerage account or life insurance", "Éligibles au PEA": "Eligible for a PEA",
    "À garder ailleurs": "To be held elsewhere", "{n} lignes": "{n} holdings", "{n} ligne": "{n} holding",
    "Et {n} autres lignes, {part} du portefeuille": "And {n} other holdings, {part} of the portfolio",
    "Vous avez investi plus que le plafond de versements du PEA (150 000 €) : tout ne pourrait pas y entrer.":
        "You have invested more than the PEA deposit limit (€150,000): not everything could fit.",
    "Rejeu des crises passées (historique depuis 2008)...": "Replaying past crises (history since 2008)...", "Stress tests indisponibles : {erreur}": "Stress tests unavailable: {erreur}",
    "Pire crise rejouée": "Worst crisis replayed", "Perte correspondante": "Corresponding loss", "Sur {montant} aujourd'hui": "On {montant} today", "Bêta du portefeuille": "Portfolio beta",
    "1 = bouge comme le marché actions": "1 = moves like the stock market", "Crises rejouées sur votre portefeuille": "Past crises replayed on your portfolio",
    "Du plus haut au plus bas du marché, avec vos lignes d'aujourd'hui": "From the market's peak to its low, with today's holdings", "Et si demain…": "What if tomorrow…",
    "Actions : bêta × choc ; dollar : part investie en dollars ; taux : duration": "Stocks: beta × shock; dollar: share invested in dollars; rates: duration",
    "{part} du portefeuille (obligations, or ou cryptoactifs) n'a pas pu être rejoué et compte pour 0 : aucun fonds comparable à cette date, ou cours non téléchargés.":
        "{part} of the portfolio (bonds, gold or crypto-assets) could not be replayed and counts as 0: no comparable fund at that date, or prices not downloaded.",
    "Ligne par ligne": "Holding by holding", "Crise": "Crisis", "son propre cours": "its own price", "inconnue, comptée 0": "unknown, counted as 0", "D'après": "Based on",
    "Quand un titre n'était pas encore coté, l'indice boursier de sa région (ou un fonds obligataire de même catégorie) sert d'approximation : {part} du portefeuille ici. Variations en devise locale, hors dividendes. Données : {source}.":
        "When a security was not listed yet, the stock index of its region (or a bond fund of the same category) is used instead: {part} of the portfolio here. Changes in local currency, excluding dividends. Data: {source}.",
    "{lignes}, {part} du portefeuille": "{lignes}, {part} of the portfolio", "{lignes}, tout est vendu": "{lignes}, all sold",
    "Classement des titres indisponible.": "Classification of securities unavailable.", "Classe qui a le plus rapporté": "Class that earned the most",
    "Secteur qui a le plus rapporté": "Sector that earned the most", "Secteur qui a fait perdre le plus": "Sector that lost the most",
    "Secteur qui a le moins rapporté": "Sector that earned the least",
    "Titres vendus, dividendes et frais compris. Au survol, le gain rapporté à l'argent investi":
        "Sold holdings, dividends and fees included. Hover to see the gain as a share of the money invested",
    "Les montants s'additionnent : leur total est le gain affiché en haut de la page, {gain}.": "The amounts add up: their total is the gain shown at the top of the page, {gain}.",
    "Voir le tableau": "Show the table", "Investi": "Invested", "Gain": "Gain", "En %": "In %", "Par secteur d'activité": "By business sector",
    "Un ETF est rangé selon l'indice qu'il suit (« ETF diversifié » pour un indice large)": "An ETF is filed under the index it tracks (\"Diversified ETF\" for a broad index)",
    "Attribution de performance (téléchargement des indices régionaux)...": "Performance attribution (downloading regional indices)...",
    "Attribution indisponible : {erreur}": "Attribution unavailable: {erreur}", "{moi} contre {indice} pour le MSCI ACWI": "{moi} against {indice} for the MSCI ACWI",
    "Rendements composés mois par mois, sans l'effet de la date de vos versements : la seule façon de comparer à un indice. Ils diffèrent donc de votre gain réel.":
        "Returns compounded month by month, without the effect of your deposit dates: the only way to compare with an index. They therefore differ from your actual gain.",
    "Choix des régions": "Choice of regions", "Effet allocation": "Allocation effect", "Choix des titres": "Choice of securities", "Effet sélection": "Selection effect",
    "Les deux à la fois": "Both at once", "Effet interaction": "Interaction effect",
    "Portefeuille diversifié : l'attribution porte sur la poche actions ({part} du portefeuille aujourd'hui), comparée à un indice actions. Les obligations et l'or sont exclus du calcul.":
        "Diversified portfolio: the attribution covers the equity sleeve ({part} of the portfolio today), compared with an equity index. Bonds and gold are excluded from the calculation.",
    "{part} du portefeuille n'est pas classé dans une région de l'indice (ETF monde, titres non reconnus) : l'attribution est surtout parlante pour des actions détenues en direct.":
        "{part} of the portfolio is not assigned to an index region (world ETF, unrecognised securities): this breakdown is mostly meaningful for stocks held directly.",
    "Allocation": "Allocation", "Sélection": "Selection", "Interaction": "Interaction", "Effets par région": "Effects by region",
    "La somme de tous les effets est égale à l'écart avec l'indice": "The sum of all effects equals the difference with the index",
    "Effets cumulés dans le temps": "Cumulative effects over time", "Chaque mois s'ajoute aux précédents (lissage de Cariño)": "Each month adds to the previous ones (Cariño smoothing)",
    "Détail par région": "Detail by region", "Votre poids": "Your weight", "Poids indice": "Index weight", "Indice": "Index", "Total": "Total",
    "Lecture : un effet d'allocation positif signifie que le portefeuille a surpondéré des régions qui ont fait mieux que l'indice ; un effet de sélection positif, qu'il a choisi dans une région des titres qui ont fait mieux que l'indice de cette région. Indices régionaux hors dividendes, convertis en euros.":
        "How to read: a positive allocation effect means the portfolio overweighted regions that beat the index; a positive selection effect means it picked securities that beat their regional index. Regional price indices (excluding dividends), converted into euros.",
    "Calcul du budget de risque...": "Computing the risk budget...", "Budget de risque indisponible : {erreur}": "Risk budget unavailable: {erreur}",
    "Volatilité actuelle": "Current volatility", "Estimée sur l'historique": "Estimated from history", "Plus gros contributeur": "Largest contributor",
    "{nom} ({part} de la valeur)": "{nom} ({part} of value)", "Volatilité en parité des risques": "Risk-parity volatility",
    "Mêmes titres, risque réparti également": "Same securities, risk spread equally", "Part de la valeur et part du risque": "Share of value and share of risk",
    "Quand la barre dépasse le trait, la ligne pèse plus dans le risque que dans la valeur : elle bouge plus fort, ou en même temps que les autres":
        "When the bar passes the mark, the holding weighs more in the risk than in the value: it moves more, or moves with the others",
    "{x} fois son poids": "{x} times its weight", "{part} de la valeur": "{part} of the value",
    "Barre : part du risque. Trait : part de la valeur.": "Bar: share of the risk. Mark: share of the value.", "Voir les {n} autres lignes": "Show the other {n} holdings",
    "Quatre façons de répartir les mêmes titres": "Four ways to allocate the same securities",
    "La parité des risques égalise la contribution de chaque ligne au risque": "Risk parity equalises each holding's contribution to risk", "Répartition": "Allocation",
    "Rendement espéré": "Expected return", "Paris indépendants": "Independent bets", "Plus gros risque": "Largest risk",
    "Diversification : volatilité moyenne des lignes divisée par celle du portefeuille. Paris indépendants : nombre de lignes de même risque qui donneraient la même concentration. Plus gros risque : part du risque qui vient de la ligne la plus risquée.":
        "Diversification: average volatility of the holdings divided by the portfolio's. Independent bets: number of equal-risk holdings that would give the same concentration. Largest risk: share of the risk that comes from the riskiest holding.",
    "Voir les poids de chaque répartition": "Show the weights of each split", "Hypothèses": "Assumptions",
    "Mêmes titres et mêmes poids de départ que le portefeuille actuel": "Same securities and same starting weights as the current portfolio", "Frais par transaction": "Fee per trade",
    "Somme à investir (€)": "Amount to invest (€)", "Étaler l'investissement sur (mois)": "Spread the investment over (months)", "Backtest des stratégies...": "Backtesting strategies...",
    "Backtest indisponible : {erreur}": "Backtest unavailable: {erreur}", "Rééquilibrer ou non ?": "Rebalance or not?",
    "Rééquilibrer, c'est vendre un peu de ce qui a monté pour racheter ce qui a baissé": "Rebalancing means selling a little of what went up to buy what went down",
    "Stratégies de rééquilibrage comparées": "Rebalancing strategies compared", "Stratégie": "Strategy", "Rotation par an": "Turnover per year",
    "Rééquilibrer maintient le risque voulu, mais coûte des frais et peut freiner la performance quand une tendance dure.":
        "Rebalancing keeps the risk you want, but it costs fees and can slow returns when a trend lasts.",
    "Investir en une fois ou progressivement ?": "Invest all at once or gradually?",
    "{montant} investis dès le premier jour ou en {n} versements mensuels": "{montant} invested on day one or in {n} monthly instalments",
    "Investir en une fois ou progressivement": "Invest all at once or gradually", "Valeur finale": "Final value", "Valeur la plus basse": "Lowest value",
    "Quand le marché monte, investir en une fois rapporte en général davantage ; étaler réduit le risque d'investir juste avant une baisse. L'argent en attente est rémunéré au taux sans risque.":
        "When the market rises, investing all at once usually earns more; spreading reduces the risk of investing right before a fall. Waiting cash earns the risk-free rate.",
    # --- graphiques_interactifs.py
    "Autres ({n})": "Other ({n})", "Jours observés": "Observed days", "Rendement %{x:.2%}<br>%{y} jours": "Return %{x:.2%}<br>%{y} days",
    "Loi normale (même moyenne et volatilité)": "Normal distribution (same mean and volatility)", "Loi normale : %{y:.0f} jours attendus": "Normal distribution: %{y:.0f} expected days",
    "VaR historique {niveau}": "Historical VaR {niveau}", "VaR loi normale {niveau}": "Normal VaR {niveau}", "VaR Cornish-Fisher {niveau}": "Cornish-Fisher VaR {niveau}",
    "Rendement quotidien": "Daily return", "Nombre de jours": "Number of days", "Portefeuilles aléatoires": "Random portfolios",
    "Volatilité %{x:.1%}<br>Rendement %{y:.1%}": "Volatility %{x:.1%}<br>Return %{y:.1%}", "Droite de marché des capitaux": "Capital market line",
    "Frontière efficiente (approchée)": "Efficient frontier (approximate)", "Frontière": "Frontier", "Titres seuls": "Individual securities", "Mon portefeuille": "My portfolio",
    "Rendement annuel espéré": "Expected annual return", "Poids actuel": "Current weight",
    "Actuel %{x:.1%} → conseillé %{customdata[0]:.1%}": "Current %{x:.1%} → suggested %{customdata[0]:.1%}", "À acheter / vendre : {montant}": "To buy / sell: {montant}",
    "À renforcer": "To increase", "À alléger": "To reduce", "À vendre entièrement": "To sell entirely",
    "Conseillé %{x:.1%} (actuel %{customdata[0]:.1%})": "Suggested %{x:.1%} (current %{customdata[0]:.1%})", "Plafond {p} par titre": "Cap {p} per holding",
    "Poids dans le portefeuille": "Weight in the portfolio", "Médiane": "Median", "Moyenne": "Mean", "Scénarios": "Scenarios", "%{y} scénarios": "%{y} scenarios",
    "90 % des scénarios (P5 à P95)": "90% of scenarios (P5 to P95)", "Valeur finale (échelle logarithmique)": "Final value (log scale)", "Nombre de scénarios": "Number of scenarios",
    "Scénario n° %{customdata[1]}, %{customdata[0]}": "Scenario no. %{customdata[1]}, %{customdata[0]}", "Seuil des 95 %": "95% threshold", "95e percentile : {v}": "95th percentile: {v}",
    "Médiane : {v}": "Median: {v}", "Seuil des 5 %": "5% threshold", "5e percentile : {v}": "5th percentile: {v}", "Investi : {v}": "Invested: {v}",
    # --- vues_manuel.py
    "Valeur actuelle": "Current value", "Gain en % de l'argent investi": "Gain as % of the money invested", "Dividendes bruts": "Gross dividends",
    "Retenues sur dividendes": "Amounts withheld on dividends", "Plus-values latentes": "Unrealised gains", "Dont effet change": "Of which currency effect",
    "Frais de courtage": "Brokerage fees", "TWR total": "Total TWR", "TWR annualisé": "Annualised TWR", "Rendement par an (TRI)": "Return per year (IRR)",
    "Titres en portefeuille": "Holdings in the portfolio", "Comment supprimer une opération ?": "How do I delete a transaction?",
    "Que veut dire le ratio de Sharpe ?": "What does the Sharpe ratio mean?", "D'où viennent les cours ?": "Where do prices come from?", "Poser une question": "Ask a question",
    "Par exemple : comment supprimer une opération ?": "For example: how do I delete a transaction?", "Ce n'est pas la réponse que je cherchais": "This is not the answer I was looking for",
    "Note la question (sur cet ordinateur) pour améliorer le manuel": "Records the question (on this computer) to improve the manual",
    "Merci : la question est notée pour compléter le manuel.": "Thank you: the question is recorded to improve the manual.",
    "Je n'ai pas trouvé de réponse sûre dans le manuel. Essayez d'autres mots, ou consultez les fiches les plus proches ci-dessous. Votre question est notée (sur cet ordinateur uniquement) pour compléter le manuel.":
        "I could not find a reliable answer in the manual. Try other words, or see the closest entries below. Your question is recorded (on this computer only) to improve the manual.",
    "Fiches les plus proches": "Closest entries", "Sommaire du manuel": "Manual contents", "{c} chapitres, {f} fiches": "{c} chapters, {f} topics",
    "Le manuel est introuvable (dossier docs/manuel).": "The manual cannot be found (docs/manuel folder).", "Chapitre": "Chapter",
    "Questions restées sans réponse ({n})": "Unanswered questions ({n})",
    "Notées sur cet ordinateur uniquement. Envoyez ce fichier au créateur du logiciel pour compléter le manuel : chaque question ajoutée améliore l'assistant.":
        "Recorded on this computer only. Send this file to the software's author to improve the manual: each question added makes the assistant better.",
    "Exporter les questions (CSV)": "Export the questions (CSV)", "Pour votre portefeuille : {valeurs}": "For your portfolio: {valeurs}", "Ouvrir « {page} »": "Open \"{page}\"",
    "Voir aussi": "See also", "Manuel complet ({format})": "Full manual ({format})", "Poser une question sur le logiciel": "Ask a question about the software",
    "Une question ?": "Any question?", "Réponses tirées du manuel, hors connexion": "Answers taken from the manual, offline", "Votre question": "Your question", "Envoyer": "Send",
    "Je n'ai pas trouvé de réponse sûre dans le manuel. Essayez d'autres mots ou une des fiches proches. Votre question est notée (sur cet ordinateur uniquement).":
        "I could not find a reliable answer in the manual. Try other words or one of the closest articles. Your question has been noted (on this computer only).",
    "Vos questions précédentes": "Your previous questions", "Lire la fiche complète": "Read the full article", "Aller à l'écran": "Go to the screen",
    # --- vues_import.py
    "montants en euros convertis": "amounts in euros converted", "prix en {devise} convertis dans l'unité de cotation": "prices in {devise} converted to the quotation unit",
    "Prix non vérifiés avec les cours du marché (pas de connexion).": "Prices not checked against market data (no connection).",
    "{ticker} : {n} prix éloigné(s) du cours du jour (écart médian {ecart}) : ticker, devise ou division d'actions à vérifier.":
        "{ticker}: {n} price(s) far from that day's market price (median gap {ecart}): check the ticker, the currency or a stock split.",
    "Fichier reconnu automatiquement : {n} opération(s), {titres} titre(s).": "File recognised automatically: {n} transaction(s), {titres} security(ies).",
    "PDF image lu par reconnaissance de caractères : vérifiez les opérations (page « Transactions »).":
        "Image PDF read by character recognition: check the transactions (\"Transactions\" page).",
    "Relevé de portefeuille PDF : chaque position est reprise comme un achat au prix de revient (PRU), à la date du relevé ; la performance est donc mesurée à partir de cette date.":
        "PDF portfolio statement: each holding is entered as a purchase at its cost price (PRU), on the statement date; performance is therefore measured from that date.",
    "Avis d'opéré PDF lu avec le modèle appris lors d'une saisie précédente : vérifiez l'opération (page « Transactions »).":
        "PDF trade notice read with the model learned from an earlier entry: check the transaction (\"Transactions\" page).",
    "Avis d'opéré lu et vérifié par le calcul (quantité × cours = montant).": "Trade notice read and checked by arithmetic (quantity × price = amount).",
    "Sans cotation connue, suivi au prix de l'avis : {titres}.": "No known listing, tracked at the notice price: {titres}.",
    "{ticker} ({date}) : cours lu {ancien} remplacé par {nouveau}, la lecture qui correspond au cours de clôture du jour ({marche}).":
        "{ticker} ({date}): price read {ancien} replaced by {nouveau}, the reading that matches the day's closing price ({marche}).",
    "Relevé d'activité Interactive Brokers reconnu : achats, ventes et dividendes (retenue à la source en frais).":
        "Interactive Brokers activity statement recognised: purchases, sales and dividends (withholding tax as fees).",
    "Lignes ignorées : {detail}.": "Lines ignored: {detail}.",
    "Colonnes identifiées d'après leur contenu (pas de ligne de titres).": "Columns identified from their content (no header row).",
    "{n} ticker(s) sans place de cotation identifié(s) grâce aux cours.": "{n} ticker(s) without an exchange identified from market prices.",
    "{n} code(s) ISIN, Bloomberg ou nom(s) converti(s) en tickers.": "{n} ISIN or Bloomberg code(s) or name(s) converted into tickers.",
    "Dates lues au format jour/mois (JJ/MM).": "Dates read as day/month (DD/MM).", "Dates lues au format américain (MM/JJ).": "Dates read in US format (MM/DD).",
    "{n} ligne(s) ignorée(s) (frais de garde, virements...).": "{n} row(s) ignored (custody fees, transfers...).", "Ignorer la ligne": "Ignore the row",
    "Assistant d'import": "Import assistant",
    "{nom} : indiquez comment le lire. L'outil propose une correspondance, il suffit de la vérifier": "{nom}: tell the app how to read it. It suggests a mapping, you only have to check it",
    "Pourquoi l'assistant s'ouvre-t-il ?": "Why is the assistant opening?", "1. Le fichier": "1. The file",
    "Choisir la feuille et la ligne qui contient les titres de colonnes": "Choose the sheet and the row that contains the column headers",
    "Fichier illisible : {erreur}": "Unreadable file: {erreur}", "Feuille Excel": "Excel sheet", "Ligne des titres de colonnes": "Header row",
    "Numéro de la ligne du fichier où se trouvent les noms des colonnes (détecté automatiquement). 0 = le fichier n'a pas de ligne de titres.":
        "Row number in the file where the column names are (detected automatically). 0 = the file has no header row.",
    "Aperçu des premières lignes ({n} lignes au total)": "Preview of the first rows ({n} rows in total)", "2. Correspondance des colonnes": "2. Column mapping",
    "Pour chaque information, la colonne de votre fichier qui la contient (* = obligatoire)": "For each item, the column of your file that contains it (* = required)",
    "— aucune —": "— none —", "Le montant total inclut les frais (montant net débité ou crédité)": "The total amount includes fees (net amount debited or credited)",
    "Sert à retrouver le prix unitaire quand il n'est pas donné : achat = quantité × prix + frais ; vente = quantité × prix − frais.":
        "Used to work out the unit price when it is not given: buy = quantity × price + fees; sell = quantity × price − fees.",
    "À indiquer : {champs}. Pour le prix, une colonne « Prix unitaire » ou « Montant total » suffit.":
        "Still needed: {champs}. For the price, either a \"Unit price\" or a \"Total amount\" column is enough.",
    "Sans colonne « Type d'opération » : une quantité négative est lue comme une vente, une quantité positive comme un achat.":
        "Without a \"Transaction type\" column: a negative quantity is read as a sale, a positive quantity as a purchase.",
    "3. Types d'opération et titres": "3. Transaction types and securities",
    "Vérifier l'interprétation proposée ; les cellules modifiables sont en blanc": "Check the suggested interpretation; editable cells are white", "Dans le fichier": "In the file",
    "Interprétation": "Interpretation", "Recherche des tickers Yahoo Finance...": "Looking up Yahoo Finance tickers...", "tel quel": "as is", "trouvé": "found", "introuvable": "not found",
    "converti (Bloomberg, Google, Reuters)": "converted (Bloomberg, Google, Reuters)", "Modifiable : par exemple MC.PA pour LVMH à Paris": "Editable: for example MC.PA for LVMH in Paris",
    "Nom trouvé": "Name found",
    "4. Résultat": "4. Result", "Transactions au format du projet": "Transactions in the project format", "Devise des prix du fichier": "Currency of the prices in the file",
    "Détection automatique (recommandé)": "Automatic detection (recommended)", "Devise de cotation de chaque titre": "Trading currency of each security",
    "Tout est en euros": "Everything is in euros",
    "La détection compare chaque prix au vrai cours de clôture du jour, en dollars, livres, euros... et garde la lecture la plus proche.":
        "Detection compares each price with that day's actual closing price, in dollars, pounds, euros... and keeps the closest reading.",
    "Vérification des prix avec les cours du marché...": "Checking prices against market data...",
    "{n} ligne(s) avec {motif} (lignes {lignes}) : ignorée(s)": "{n} row(s) with {motif} (rows {lignes}): ignored",
    "{n} ligne(s) ignorée(s) : opérations d'un autre type (frais de garde, virements...)": "{n} row(s) ignored: other kinds of operations (custody fees, transfers...)",
    "{n} transaction(s), {titres} titre(s)": "{n} transaction(s), {titres} security(ies)", "Analyser ce portefeuille": "Analyse this portfolio",
    "Télécharger le fichier converti (format du projet)": "Download the converted file (project format)",
    # --- import_fichier.py
    "Date de l'opération": "Transaction date", "Type d'opération": "Transaction type", "Titre (ticker, ISIN ou nom)": "Security (ticker, ISIN or name)", "Prix unitaire": "Unit price",
    "Montant total": "Total amount", "Place de cotation": "Exchange",
    "PDF protégé par un mot de passe : saisissez-le pour l'ouvrir (souvent indiqué dans le courriel de la banque : date de naissance, identifiant client…). Il n'est pas enregistré.":
        "Password-protected PDF: enter the password to open it (often given in the bank's e-mail: date of birth, customer ID…). It is not stored.",
    "Mot de passe incorrect.": "Incorrect password.",
    "Photo ou capture d'écran : redressement puis lecture par reconnaissance de caractères (environ 10 à 30 secondes)...":
        "Photo or screenshot: straightening then character recognition (about 10 to 30 seconds)...",
    "PDF image : lecture par reconnaissance de caractères ({n} page(s), environ 10 à 30 secondes par page)...":
        "Image PDF: reading by character recognition ({n} page(s), about 10 to 30 seconds per page)...",
    "Lecture du fichier et vérification des prix avec les cours du marché...": "Reading the file and checking prices against market data...",
    "PDF scanné (image) : impossible à lire automatiquement. Exportez le relevé en PDF depuis votre espace bancaire, ou en Excel / CSV, ou saisissez l'opération à la main.":
        "Scanned PDF (image): it cannot be read automatically. Export the statement as a PDF from your online banking, or as Excel / CSV, or enter the transaction manually.",
    "PDF image (scan, photo ou page imprimée avec « Imprimer en PDF ») : le texte a été lu par reconnaissance de caractères, mais aucune opération n'a été reconnue. Utilisez le bouton « Format PDF » de votre banque, un export Excel / CSV, ou la saisie manuelle.":
        "Image PDF (scan, photo or page printed with \"Print to PDF\"): the text was read by character recognition, but no transaction was recognised. Use your bank's \"PDF format\" button, an Excel / CSV export, or manual entry.",
    "Le texte de ce PDF est « codé » (il s'affiche correctement mais ne peut pas être extrait) et aucun moteur de reconnaissance de caractères n'est installé. Complétez l'opération dans le formulaire, ou installez la reconnaissance de caractères (requirements-ocr.txt).":
        "The text of this PDF is \"encoded\" (it displays correctly but cannot be extracted) and no character recognition engine is installed. Complete the transaction in the form, or install character recognition (requirements-ocr.txt).",
    "Pour lire un PDF, installer pdfplumber : python -m pip install pdfplumber": "To read a PDF, install pdfplumber: python -m pip install pdfplumber",
    "Opération non reconnue automatiquement dans ce PDF : complétez-la dans le formulaire « Compléter l'opération » (les valeurs trouvées sont proposées).":
        "Transaction not recognised automatically in this PDF: complete it in the \"Complete the transaction\" form (the values found are suggested).",
    "Pour lire un fichier Excel (.xlsx), installer openpyxl : python -m pip install openpyxl. Ou l'enregistrer au format CSV.":
        "To read an Excel file (.xlsx), install openpyxl: python -m pip install openpyxl. Or save it as CSV.",
    "Le fichier est vide.": "The file is empty.", "date illisible": "an unreadable date", "prix ou montant manquant": "a missing price or amount", "quantité nulle": "a zero quantity",
    "titre manquant": "a missing security",
    "Colonnes reconnues, mais sans certitude sur les quantités, prix et montants.": "Columns recognised, but without certainty about quantities, prices and amounts.",
    "Aucune transaction lue.": "No transaction read.",
    # --- vues_pdf.py
    "Annuler": "Cancel", "Abandonner la lecture de ce fichier et revenir au portefeuille affiché avant": "Give up reading this file and go back to the portfolio shown before",
    "haut gauche": "top left", "haut droit": "top right", "bas droit": "bottom right", "bas gauche": "bottom left",
    "Photo redressée d'après les 4 coins que vous avez indiqués.": "Photo straightened using the 4 corners you indicated.",
    "Photo : feuille trouvée et redressée automatiquement.": "Photo: sheet found and straightened automatically.",
    "Photo mal lue ? Indiquez les 4 coins de la feuille": "Photo misread? Indicate the 4 corners of the sheet",
    "Dans l'ordre : haut gauche, haut droit, bas droit, bas gauche. La photo sera remise à plat puis relue.":
        "In this order: top left, top right, bottom right, bottom left. The photo will be flattened then read again.",
    "Cliquez sur le coin {coin}.": "Click the {coin} corner.", "Horizontal (%)": "Horizontal (%)", "Vertical (%)": "Vertical (%)", "Recommencer": "Start again",
    "Redresser et relire": "Straighten and read again", "PDF protégé": "Protected PDF", "Mot de passe du PDF": "PDF password", "Ouvrir le PDF": "Open the PDF",
    # Relevés de compte, coupons, taxe sur les transactions
    "Relevé de compte {courtier} reconnu : achats, ventes, dividendes, versements, retraits et frais.":
        "{courtier} account statement recognised: purchases, sales, dividends, deposits, withdrawals and fees.",
    "Avis de taxe sur les transactions financières : enregistrée en frais.": "Financial transaction tax notice: recorded as fees.",
    "Avis de versement lu : l'argent déposé est ajouté au solde espèces.": "Deposit notice read: the money paid in is added to the cash balance.",
    "Relevé de coupons lu : la somme des montants nets correspond au total écrit.": "Coupon statement read: the net amounts add up to the total written.",
    "Relevé de compte reconnu, mais certaines lignes restent à vérifier (quantité absente du relevé, total qui ne correspond pas…).":
        "Account statement recognised, but some lines still need checking (quantity missing from the statement, total that does not match…).",
    "virement interne ou fonds monétaire": "internal transfer or money market fund", "opération de change": "currency exchange", "division d'actions": "stock split",
    "changement de fiche du titre": "change of security record", "dividende annulé": "cancelled dividend", "écrite deux fois : à vérifier": "written twice: to check",
    "solde de départ {montant}": "opening balance {montant}", "{n} entrée(s) d'argent ({montant})": "{n} deposit(s) ({montant})",
    "{n} sortie(s) d'argent ({montant})": "{n} withdrawal(s) ({montant})", "{n} frais ({montant})": "{n} fee(s) ({montant})",
    "la quantité": "the quantity", "retenue {montant}": "tax withheld {montant}", "Montant": "Amount", "à saisir": "to fill in",
    "Ce relevé n'écrit pas la quantité de {n} opération(s) : saisissez-la, le prix unitaire s'en déduit. Décochez les lignes que vous préférez laisser de côté.":
        "This statement does not give the quantity of {n} transaction(s): type it in and the unit price follows. Untick the rows you would rather leave out.",
    "Pour un dividende, un versement ou des frais : le montant total": "For a dividend, a deposit or fees: the total amount",
    "Montant écrit dans le document ; le prix s'en déduit quand vous saisissez la quantité": "Amount written in the document; the price follows once you type the quantity",
    "Le document semble contenir une autre opération, qui n'a pas été lue : ajoutez-la ensuite à la main.":
        "The document seems to contain another transaction that was not read: add it by hand afterwards.",
    "Les montants lus ne retombent pas sur le total écrit dans le relevé : une ligne manque ou est mal lue. Comparez avant d'ajouter.":
        "The amounts read do not add up to the total written in the statement: a line is missing or misread. Compare before adding.",
    "Choisir ou saisir": "Choose or type", "les montants": "the amounts", "le sens (achat ou vente)": "the direction (buy or sell)", "la date": "the date", "et": "and",
    "Dividende de {titre} : {montant}": "Dividend from {titre}: {montant}", "Achat de {n} {titre} à {cours}": "Purchase of {n} {titre} at {cours}",
    "Vente de {n} {titre} à {cours}": "Sale of {n} {titre} at {cours}", "frais {montant}": "fees {montant}", "et {n} autre(s) opération(s)": "and {n} other transaction(s)",
    "Lu dans {nom}": "Read in {nom}", "Lecture du document...": "Reading the document...", "Vérifier les opérations lues": "Check the transactions read",
    "{nom} : {n} opération(s) trouvée(s), {m} à relire": "{nom}: {n} transaction(s) found, {m} to review", "le titre": "the security", "À vérifier": "To check",
    "Ce que le document ne prouve pas entièrement": "What the document does not fully prove", "Code": "Code",
    "ISIN, ticker ou nom ; terminez par .NC pour un titre non coté": "ISIN, ticker or name; end with .NC for an unlisted security",
    "Ajouter ces {n} opérations": "Add these {n} transactions",
    "Il manque la date, le code, la quantité ou le prix à la ligne {lignes}.": "Row {lignes}: the date, code, quantity or price is missing.",
    "Il manque la date, le code, la quantité ou le prix aux lignes {lignes}.": "Rows {lignes}: the date, code, quantity or price is missing.",
    "Recherche des titres...": "Looking up the securities...", "Texte lu dans le document": "Text read in the document", "Préparer un rapport anonymisé": "Prepare an anonymised report",
    "Texte lu, sans nom, adresse, e-mail, téléphone ni numéro de compte : à envoyer au créateur du logiciel pour qu'il améliore la lecture de ce type de document":
        "Text read, without name, address, e-mail, phone or account number: send it to the software's author so they can improve the reading of this type of document",
    "Vérifier l'opération lue": "Check the transaction read", "Compléter l'opération": "Complete the transaction",
    "{nom} : valeurs trouvées dans le document, à vérifier": "{nom}: values found in the document, to be checked", "Trouvé dans le document : {calcul}": "Found in the document: {calcul}",
    "À vérifier : {champs}.": "To check: {champs}.",
    "Aucun texte lisible dans ce document : saisissez l'opération à la main.": "No readable text in this document: enter the transaction by hand.",
    "Cours de clôture de {ticker} le {date} : {cours} (Yahoo Finance). Le prix unitaire doit en être proche.":
        "Closing price of {ticker} on {date}: {cours} (Yahoo Finance). The unit price should be close to it.",
    "à vérifier": "to check", "Date d'exécution": "Execution date", "Dates trouvées dans le document : {dates}": "Dates found in the document: {dates}",
    "Code ISIN trouvé dans le document, ou tapez un ticker (ex. MC.PA), un ISIN ou un nom": "ISIN code found in the document, or type a ticker (e.g. MC.PA), an ISIN or a name",
    "Montant total reçu": "Total amount received", "Montant brut du dividende ou du coupon": "Gross amount of the dividend or coupon",
    "Nombre de titres achetés ou vendus": "Number of securities bought or sold", "Prix d'un titre, dans la devise choisie à côté": "Price of one share, in the currency chosen next to it",
    "Devise du prix et des frais ; la conversion est faite au taux du jour de l'opération": "Currency of the price and fees; converted at the rate of the transaction day",
    "Courtage et taxes ; laissez vide s'il n'y en a pas": "Brokerage and taxes; leave empty if there are none", "Contrôle : {q} × {p} = {m}": "Check: {q} × {p} = {m}",
    "Ajouter cette opération": "Add this transaction", "Indiquez le montant reçu.": "Enter the amount received.", "Indiquez la quantité et le cours.": "Enter the quantity and the price.",
    "La date est dans le futur.": "The date is in the future.",
    "{titres} : aucune cotation connue. Corrigez le code (ISIN ou ticker Yahoo Finance, ex. MC.PA), ou suivez ce titre au prix de l'opération ; vous mettrez son cours à jour quand vous voudrez.":
        "{titres}: no known listing. Correct the code (ISIN or Yahoo Finance ticker, e.g. MC.PA), or track this security at the transaction price; you can update its price whenever you like.",
    "Suivre ce titre sans cotation": "Track this unlisted security", "Suivre sans cotation, au prix de l'opération": "Track without a quote, at the trade price",
    "« {titre} » désigne plusieurs titres. Lequel est le vôtre ?": "“{titre}” matches several securities. Which one is yours?", "« {titre} » : est-ce bien ce titre ?": "“{titre}”: is this the right security?",
    "Précisez ces titres : un même code ou un même nom peut en désigner plusieurs.": "Clarify these securities: the same code or name can match several.", "Valider ces titres": "Confirm these securities",
    "Choisissez le titre, ou tapez son nom, son ticker ou son code ISIN": "Choose the security, or type its name, ticker or ISIN code", "Un autre titre": "Another security",
    "Quels sont ces titres ?": "Which securities are these?", "{quantite} à {prix} le {date}": "{quantite} at {prix} on {date}",
    "{nom} est lu. Il reste à dire quel titre se cache derrière ces codes ; la réponse est retenue pour les prochains fichiers.":
        "{nom} has been read. All that remains is to say which security is behind these codes; the answer is remembered for the next files.", "Chercher ce titre": "Find this security",
    "Aucun titre connu pour « {texte} ».": "No known security for “{texte}”.", "« {texte} » désigne plusieurs titres, tapez le ticker du bon : {titres}.": "“{texte}” matches several securities, type the ticker of the right one: {titres}.", "cryptoactif": "crypto-asset", "n'est plus coté": "delisted", "à préciser": "to clarify",
    "Fichiers non lus, laissés de côté : {noms}.": "Unread files, set aside: {noms}.", "Revenir aux fichiers non lus": "Back to unread files", "Fichiers envoyés": "Files sent",
    "{n} fichiers : chacun est lu, puis toutes les opérations sont réunies dans un même portefeuille":
        "{n} files: each one is read, then all the transactions are combined into one portfolio",
    "{nom} : laissé de côté.": "{nom}: set aside.", "Laisser ce fichier de côté": "Set this file aside",
    "Analyser le portefeuille sans ce fichier": "Analyze the portfolio without this file",
    "Envoyez ce fichier seul pour ouvrir l'assistant d'import.": "Send this file on its own to open the import assistant.", "En attente : {noms}.": "Waiting: {noms}.",
    "Analyser les {n} opération(s) déjà lues": "Analyse the {n} transaction(s) already read",
    "Les fichiers non lus sont laissés de côté ; vous pourrez y revenir depuis la barre latérale.": "Unread files are set aside; you can come back to them from the sidebar.",
    "{n} opération(s) présente(s) dans deux fichiers comptée(s) une seule fois.": "{n} transaction(s) found in two files counted only once.", "{n} fichiers": "{n} files",
    # --- lecture_pdf.py
    "lundi": "Monday", "mardi": "Tuesday", "mercredi": "Wednesday", "jeudi": "Thursday", "vendredi": "Friday", "samedi": "Saturday", "dimanche": "Sunday",
    "{isin} : le montant écrit ({montant}) ne correspond pas à quantité × cours ± frais ({calcul}) : vérifiez la quantité et le cours.":
        "{isin}: the amount written ({montant}) does not match quantity × price ± fees ({calcul}): check the quantity and the price.",
    "{ticker} : opération datée d'un {jour} ({date}), jour sans bourse : vérifiez la date d'exécution.":
        "{ticker}: transaction dated on a {jour} ({date}), a non-trading day: check the execution date.",
    "{ticker} : frais de {frais} pour un montant de {montant} (plus de 3 %) : vérifiez les frais.": "{ticker}: fees of {frais} for an amount of {montant} (more than 3%): check the fees.",
    "{ticker} : la même opération apparaît deux fois ({date}) : avis envoyé en double ?": "{ticker}: the same transaction appears twice ({date}): confirmation sent twice?",
    # --- vues_compte.py
    "Déconnexion automatique après 30 minutes d'inactivité.": "Automatically signed out after 30 minutes of inactivity.", "Mon compte": "My account", "Déconnexion": "Sign out",
    "Espace personnel": "Personal space", "Se connecter": "Sign in",
    "Version en ligne de démonstration : les comptes et portefeuilles enregistrés ici peuvent être effacés au redémarrage du site. Pour les conserver, utilisez l'application sur votre ordinateur.":
        "Online demo version: accounts and portfolios saved here may be erased when the site restarts. To keep them, use the application on your computer.",
    "J'ai un compte": "I have an account", "Créer un compte": "Create an account", "Identifiant": "Username", "Mot de passe": "Password", "Confirmer le mot de passe": "Confirm password",
    "Vos portefeuilles seront chiffrés avec votre mot de passe. S'il est oublié, ils seront définitivement illisibles, y compris pour l'administrateur.":
        "Your portfolios will be encrypted with your password. If you forget it, they will be permanently unreadable, including for the administrator.",
    "Créer mon compte": "Create my account", "Vérification...": "Checking...",
    "Sauvegarde automatique de votre espace effectuée (« Mon compte » › « Sauvegardes »).": "Automatic backup of your space done (\"My account\" › \"Backups\").",
    "« {nom} » est enregistré dans votre espace (chiffré).": "\"{nom}\" has been saved to your space (encrypted).", "Enregistrer dans mon espace": "Save to my space",
    "Nom du portefeuille": "Portfolio name", "Type de compte": "Account type", "— (à préciser plus tard)": "— (to be set later)",
    "PEA, compte-titres (CTO), assurance-vie : affiché dans la vue « Tous mes comptes »": "PEA, brokerage account (CTO), life insurance: shown in the \"All my accounts\" view",
    "Vos portefeuilles sont chiffrés avec votre mot de passe : personne d'autre ne peut les lire": "Your portfolios are encrypted with your password: nobody else can read them",
    "Ajouter un portefeuille": "Add a portfolio", "Fichier CSV, Excel ou PDF, de n'importe quel format": "CSV, Excel or PDF file, in any layout", "Fichier à enregistrer": "File to save",
    "{n} opération(s) reconnue(s).": "{n} transaction(s) recognised.",
    "Ce fichier n'a pas pu être lu automatiquement. Envoyez-le depuis la barre latérale (« Importer un relevé ») : l'assistant d'import vous guidera, puis le bouton « Enregistrer dans mon espace » apparaîtra sous l'envoi.":
        "This file could not be read automatically. Upload it from the sidebar (\"Import a statement\"): the import assistant will guide you, then the \"Save to my space\" button will appear below.",
    "Mes portefeuilles": "My portfolios", "Aucun portefeuille enregistré pour l'instant : ajoutez-en un ci-dessus.": "No saved portfolio yet: add one above.", "Sauvegardes": "Backups",
    "Une copie chiffrée de tout votre espace chaque semaine, à la connexion ; les {n} dernières sont gardées":
        "An encrypted copy of your whole space every week, when you log in; the last {n} are kept",
    "Sauvegarder maintenant": "Back up now", "Aucune sauvegarde pour l'instant.": "No backup yet.", "**{date}** : {n} portefeuille(s)": "**{date}**: {n} portfolio(s)",
    "Restaurer": "Restore", "Revenir à la sauvegarde du {date} ?": "Go back to the backup of {date}?",
    "Votre espace reprend l'état de ce jour-là. L'état actuel est d'abord sauvegardé : vous pourrez y revenir.":
        "Your space returns to that day's state. The current state is backed up first: you can come back to it.",
    "Les sauvegardes restent sur cet ordinateur, dans le dossier de votre compte. Pour vous protéger d'une panne du disque, téléchargez aussi vos portefeuilles (bouton « Télécharger »).":
        "Backups stay on this computer, in your account folder. To protect yourself against a disk failure, also download your portfolios (\"Download\" button).",
    "Changer de mot de passe": "Change password", "Vos portefeuilles sont rechiffrés avec le nouveau": "Your portfolios are re-encrypted with the new one",
    "Mot de passe actuel": "Current password", "Nouveau mot de passe": "New password", "Mot de passe modifié.": "Password changed.", "Supprimer mon compte": "Delete my account",
    "Le compte et tous ses portefeuilles sont effacés pour de bon (droit à l'effacement, RGPD)": "The account and all its portfolios are erased for good (right to erasure, GDPR)",
    "Compte et données supprimés.": "Account and data deleted.", "Nom": "Name", "À préciser": "To be specified",
    "{n} opération(s), modifié le {date}": "{n} transaction(s), changed on {date}", "Télécharger": "Download", "Supprimer « {nom} » ?": "Delete \"{nom}\"?",
    "Ses {n} opération(s) sont effacées de votre espace. Pour en garder une copie, téléchargez d'abord le portefeuille.":
        "Its {n} transaction(s) are erased from your space. To keep a copy, download the portfolio first.",
    "Supprimer le portefeuille": "Delete the portfolio", "Sauvegarde du {date} restaurée.": "Backup of {date} restored.",
    # --- comptes.py
    "PEA": "PEA", "CTO": "CTO (securities account)", "Assurance-vie": "Life insurance", "Autre": "Other",
    "Identifiant invalide : 3 à 30 caractères parmi lettres minuscules, chiffres, « . », « _ » et « - ».":
        "Invalid username: 3 to 30 characters among lowercase letters, digits, \".\", \"_\" and \"-\".",
    "Le mot de passe doit contenir au moins {n} caractères.": "The password must be at least {n} characters long.",
    "Les deux mots de passe ne sont pas identiques.": "The two passwords do not match.", "Cet identifiant est déjà utilisé.": "This username is already taken.",
    "Identifiant ou mot de passe incorrect.": "Incorrect username or password.", "Trop d'essais ratés : réessayez dans {n} secondes.": "Too many failed attempts: try again in {n} seconds.",
    "Portefeuille introuvable.": "Portfolio not found.", "Aucun ajout à annuler.": "Nothing to undo.", "Type de compte inconnu.": "Unknown account type.",
    "Sauvegarde introuvable.": "Backup not found.", "Mot de passe actuel incorrect.": "Current password is incorrect.",
    # --- vues_signalement.py
    "Signaler un problème": "Report a problem",
    "Écrivez votre question ou votre problème : il arrivera par e-mail au créateur du logiciel.": "Write your question or problem: it will reach the software's creator by e-mail.",
    "Sujet": "Subject", "Votre message": "Your message",
    "Que s'est-il passé ? Quel fichier, quel écran ? Ce que vous attendiez…": "What happened? Which file, which screen? What you expected…",
    "Joindre le diagnostic anonymisé": "Attach the anonymized diagnostic",
    "Version du logiciel, erreurs affichées et fichier envoyé, sans données personnelles (nom, adresse, e-mail, téléphone, numéros de compte masqués).":
        "Software version, errors shown and file uploaded, with no personal data (name, address, e-mail, phone, account numbers masked).",
    "Voir le diagnostic joint": "See the attached diagnostic", "Télécharger le diagnostic complet": "Download the full diagnostic",
    "À envoyer à la personne qui vous a transmis l'application.": "Send it to the person who gave you the application.", "Ouvrir dans ma messagerie": "Open in my mail app",
    "Ouvrir dans Gmail": "Open in Gmail", "Écrivez d'abord votre message.": "Write your message first.",
    "Rien ne s'ouvre ? Copiez le message (icône en haut à droite du cadre) et envoyez-le à {contact}.":
        "Nothing opens? Copy the message (icon at the top right of the box) and send it to {contact}.",
    # --- analyse.py
    "Lecture des opérations": "Reading the transactions", "Téléchargement des cours (Yahoo Finance)": "Downloading prices (Yahoo Finance)", "Conversion en euros": "Converting to euros",
    "Classement des titres (pays, secteurs)": "Classifying the securities (countries, sectors)",
    "Calcul des indicateurs de performance et de risque": "Computing performance and risk indicators",
    # --- classement.py
    "Titre non reconnu : code ISIN au lieu du ticker": "Security not recognized: ISIN code instead of the ticker", "Nom du titre inconnu": "Unknown security name",
    "Indice suivi inconnu : région à préciser": "Tracked index unknown: region to be specified",
    # --- export_excel.py
    "Déjà récupéré (ventes et dividendes)": "Already taken out (sales and dividends)", "Gain ÷ argent investi": "Gain ÷ money invested", "Plus-values réalisées": "Realised gains",
    "Max drawdown": "Max drawdown", "Résumé": "Summary", "Performance mensuelle": "Monthly performance", "Mois": "Month",
    "Argent encore engagé (apports nets)": "Money still committed (net contributions)", "Rendement du mois": "Monthly return", "Prix (€)": "Price (€)", "Dividendes nets": "Net dividends",
    "Diagnostic": "Diagnosis", "Niveau": "Level", "Alerte": "Alert", "Attention": "Caution", "OK": "OK", "Constat": "Finding", "Piste": "Suggestion",
    # --- graphiques.py
    "Argent investi (apports nets)": "Money invested (net contributions)", "Évolution du portefeuille": "Portfolio value over time", "Volatilité annuelle (%)": "Annual volatility (%)",
    "Montant investi": "Amount invested", "Distribution de la valeur finale": "Distribution of the final value",
    # --- indices.py
    "MSCI World (ETF CW8, dividendes réinvestis)": "MSCI World (CW8 ETF, dividends reinvested)",
    "MSCI ACWI, monde avec émergents (ETF, dividendes réinvestis)": "MSCI ACWI, world including emerging markets (ETF, dividends reinvested)",
    "S&P 500 (ETF ESE, dividendes réinvestis)": "S&P 500 (ESE ETF, dividends reinvested)", "Nasdaq-100 (ETF, dividendes réinvestis)": "Nasdaq-100 (ETF, dividends reinvested)",
    "Stoxx Europe 600 (ETF, dividendes réinvestis)": "Stoxx Europe 600 (ETF, dividends reinvested)", "Stoxx Europe 600": "Stoxx Europe 600",
    "Euro Stoxx 50 (hors dividendes)": "Euro Stoxx 50 (price index, excl. dividends)", "CAC 40 (hors dividendes)": "CAC 40 (price index, excl. dividends)",
    "MSCI Marchés émergents (ETF, dividendes réinvestis)": "MSCI Emerging Markets (ETF, dividends reinvested)", "MSCI Émergents": "MSCI Emerging",
    "Emprunts d'État zone euro (ETF, coupons réinvestis)": "Euro area government bonds (ETF, coupons reinvested)", "Emprunts d'État €": "€ government bonds",
    "Obligations d'entreprises en euros (ETF, hors coupons)": "Euro corporate bonds (ETF, excluding coupons)", "Oblig. entreprises €": "€ corporate bonds",
    "Monétaire €STR (ETF, intérêts réinvestis)": "Money market €STR (ETF, interest reinvested)", "€STR": "€STR",
    "Mixte prudent : 20 % actions monde / 80 % obligations €": "Conservative mix: 20% world equities / 80% € bonds", "Mixte 20/80": "Mix 20/80", "Mixtes": "Multi-asset",
    "Mixte équilibré : 60 % actions monde / 40 % obligations €": "Balanced mix: 60% world equities / 40% € bonds", "Mixte 60/40": "Mix 60/40",
    "Mixte dynamique : 80 % actions monde / 20 % obligations €": "Growth mix: 80% world equities / 20% € bonds", "Mixte 80/20": "Mix 80/20",
    # --- interface.py
    "Cours en direct (sources de secours : Yahoo Finance injoignable)": "Live prices (backup sources: Yahoo Finance unreachable)",
    "Cours en direct (Yahoo Finance)": "Live prices (Yahoo Finance)", "Hors ligne : cours du {date}": "Offline: prices of {date}", "Cours en cache (hors ligne)": "Cached prices (offline)",
    # --- langues.py
    "{date} à {heure}": "{date} at {heure}",
    # --- rapport.py
    "TRI annuel": "Annual IRR", "Frais de compte et prélèvements": "Account fees and levies", "Positions détenues": "Current holdings", "Géographie": "Geography", "Devises": "Currencies",
    "Concentration": "Concentration", "Taux": "Interest rates", "Diversification réelle": "Real diversification", "Non concerné": "Not applicable",
    "Analyse pédagogique fondée sur des règles simples et des données passées : elle ne constitue pas un conseil en investissement.":
        "Educational analysis based on simple rules and past data: it is not investment advice.",
    "Jours à plus de 3 écarts-types": "Days beyond 3 standard deviations", "Scénario": "Scenario", "Gain / perte": "Gain / loss", "Rendement annualisé": "Annualised return",
    "Rotation / an": "Turnover / year", "Méthodologie": "Methodology",
    # --- releves_courtiers.py
    "change (Forex)": "currency exchange (Forex)", "annulée": "cancelled", "correction de dividende (déduite)": "dividend correction (deducted)",
    # --- signalement.py
    "Problème d'import (PDF, Excel, CSV)": "Import problem (PDF, Excel, CSV)", "Erreur de calcul ou d'affichage": "Calculation or display error", "Question": "Question",
    "Suggestion d'amélioration": "Improvement suggestion",
    # --- surveillance.py
    "Cours au-dessus de": "Price above", "Cours en dessous de": "Price below", "Baisse du jour d'au moins (%)": "Daily fall of at least (%)",
    "Hausse du jour d'au moins (%)": "Daily rise of at least (%)",
    # --- theme.py
    "Clair": "Light", "Nuit": "Dark",
}

# Données issues des calculs (traduites à l'affichage avec td())
DONNEES = {
    "Actions Monde": "World equities", "Actions Amérique du Nord": "North American equities", "Actions Europe": "European equities", "Actions Asie-Pacifique": "Asia-Pacific equities",
    "Actions émergentes": "Emerging-market equities", "Actions autres": "Other equities", "Or et matières premières": "Gold and commodities", "Autres": "Other", "Actions": "Equities",
    "Obligations": "Bonds", "Or": "Gold", "États-Unis": "United States", "Europe": "Europe", "Royaume-Uni": "United Kingdom", "Suisse": "Switzerland", "Japon": "Japan",
    "Asie-Pacifique": "Asia-Pacific", "Canada": "Canada", "Émergents": "Emerging markets", "Monde (ETF)": "World (ETF)", "Monde": "World", "Non classé": "Unclassified",
    "Technologie": "Technology", "Consommation discrétionnaire": "Consumer discretionary", "Communication": "Communication services", "Finance": "Financials", "Santé": "Health care",
    "Consommation de base": "Consumer staples", "Énergie": "Energy", "Industrie": "Industrials", "Services publics": "Utilities", "Matériaux": "Materials", "Immobilier": "Real estate",
    "ETF diversifié": "Diversified ETF", "Obligations d'État": "Government bonds", "Obligations indexées sur l'inflation": "Inflation-linked bonds",
    "Obligations d'entreprises": "Corporate bonds", "Obligations à haut rendement": "High-yield bonds", "Obligations émergentes": "Emerging-market bonds", "ACHAT": "BUY", "VENTE": "SELL",
    "DIVIDENDE": "DIVIDEND", "VERSEMENT": "DEPOSIT", "RETRAIT": "WITHDRAWAL", "FRAIS": "FEES", "SOLDE": "BALANCE", "À préciser (ETF)": "To be specified (ETF)", "Sécuritaire": "Conservative",
    "Prudent": "Cautious", "Équilibré": "Balanced", "Dynamique": "Dynamic", "Offensif": "Aggressive", "Priorité absolue à la préservation du capital.": "Capital preservation comes first.",
    "Recherche de régularité, faible tolérance aux baisses.": "Seeks steady returns, low tolerance for declines.",
    "Compromis entre rendement et sécurité.": "A balance between return and safety.",
    "Recherche de performance, accepte des baisses marquées.": "Seeks performance, accepts significant declines.",
    "Rendement maximal sur le long terme, forte tolérance au risque.": "Maximum long-term return, high risk tolerance.", "Volatilité annuelle": "Annual volatility",
    "Pire baisse historique": "Worst historical decline", "Part d'actions": "Equity share", "Indicateur de risque (SRI)": "Risk indicator (SRI)",
    "Horizon de placement": "Investment horizon", "Moins de 2 ans": "Less than 2 years", "2 à 5 ans": "2 to 5 years", "5 à 8 ans": "5 to 8 years", "8 à 15 ans": "8 to 15 years",
    "Plus de 15 ans": "More than 15 years", "Objectif principal": "Main objective", "Préserver le capital": "Preserve capital", "Obtenir des revenus réguliers": "Earn regular income",
    "Croissance modérée": "Moderate growth", "Croissance du capital": "Capital growth", "Rendement maximal": "Maximum return",
    "Si vos placements baissaient de 20 % en 3 mois, vous…": "If your investments fell by 20% in 3 months, you would…", "Vendez tout": "Sell everything",
    "Vendez une partie": "Sell part of them", "Attendez sans rien faire": "Wait and do nothing", "Conservez sans inquiétude": "Hold without worrying",
    "Rachetez à bon prix": "Buy more at a good price", "Perte maximale acceptable sur une année": "Maximum acceptable loss over one year", "0 à 5 %": "0 to 5%", "5 à 10 %": "5 to 10%",
    "10 à 20 %": "10 to 20%", "20 à 30 %": "20 to 30%", "Plus de 30 %": "More than 30%", "Connaissance et expérience des marchés actions": "Knowledge and experience of equity markets",
    "Aucune": "None", "Notions générales": "General notions", "Placements en fonds (OPCVM, ETF)": "Investments in funds (mutual funds, ETFs)",
    "Investissement régulier en actions": "Regular investment in equities", "Expérience professionnelle": "Professional experience",
    "Part de votre patrimoine financier placée ici": "Share of your financial wealth invested here", "Plus de 75 %": "More than 75%", "50 à 75 %": "50 to 75%", "25 à 50 %": "25 to 50%",
    "10 à 25 %": "10 to 25%", "Moins de 10 %": "Less than 10%",
    "Épargne de précaution (3 à 6 mois de dépenses) disponible par ailleurs": "Emergency savings (3 to 6 months of expenses) available elsewhere", "Non": "No", "En partie": "Partly",
    "Oui": "Yes", "CTO": "Securities account (CTO)", "PEA": "PEA (equity savings plan)", "Assurance-vie": "Life insurance", "célibataire": "single", "couple": "couple",
    "Crise financière (2008-2009)": "Financial crisis (2008-2009)", "Crise de la dette européenne (2011)": "European debt crisis (2011)", "Krach du Covid (2020)": "Covid crash (2020)",
    "Inflation et hausse des taux (2022)": "Inflation and rate hikes (2022)", "Mini-krach d'août 2024": "August 2024 mini-crash", "titre": "security", "Achat-conservation": "Buy and hold",
    "Rééquilibrage mensuel": "Monthly rebalancing", "Rééquilibrage trimestriel": "Quarterly rebalancing", "Rééquilibrage annuel": "Annual rebalancing", "En une fois": "All at once",
    "Portefeuille actuel": "Current portfolio", "Équipondéré": "Equal weight", "Parité des risques": "Risk parity", "Variance minimale": "Minimum variance",
    "5 % les plus défavorables": "Worst 5%", "Défavorable (5 à 25 %)": "Adverse (5 to 25%)", "Central (25 à 75 %)": "Central (25 to 75%)", "Favorable (75 à 95 %)": "Favourable (75 to 95%)",
    "5 % les plus favorables": "Best 5%", "France": "France", "Allemagne": "Germany", "Pays-Bas": "Netherlands", "Espagne": "Spain", "Italie": "Italy", "Belgique": "Belgium",
    "Finlande": "Finland", "Irlande": "Ireland", "Autriche": "Austria", "Portugal": "Portugal", "Grèce": "Greece", "Slovaquie": "Slovakia", "Slovénie": "Slovenia",
    "Luxembourg": "Luxembourg", "Suède": "Sweden", "Danemark": "Denmark", "Norvège": "Norway", "Pologne": "Poland", "Hongrie": "Hungary", "Tchéquie": "Czech Republic", "Israël": "Israel",
    "Australie": "Australia", "Nouvelle-Zélande": "New Zealand", "Hong Kong": "Hong Kong", "Singapour": "Singapore", "Chine": "China", "Taïwan": "Taiwan", "Corée du Sud": "South Korea",
    "Inde": "India", "Brésil": "Brazil", "Mexique": "Mexico", "Afrique du Sud": "South Africa", "Arabie saoudite": "Saudi Arabia", "Émirats arabes unis": "United Arab Emirates",
    "Qatar": "Qatar", "Koweït": "Kuwait", "Indonésie": "Indonesia", "Malaisie": "Malaysia", "Thaïlande": "Thailand", "Philippines": "Philippines", "Turquie": "Turkey", "Chili": "Chile",
    "Bruxelles": "Brussels", "Lisbonne": "Lisbon", "Francfort": "Frankfurt", "Vienne": "Vienna", "Athènes": "Athens", "Londres": "London", "Copenhague": "Copenhagen", "Varsovie": "Warsaw",
    "Bucarest": "Bucharest", "Mexico": "Mexico City", "Séoul": "Seoul", "Manille": "Manila", "Hô Chi Minh-Ville": "Ho Chi Minh City", "Riyad": "Riyadh", "Dubaï": "Dubai", "Le Caire": "Cairo",
    "Moscou": "Moscow", "Hambourg": "Hamburg", "Hanovre": "Hanover", "Brême": "Bremen",
    "Argentine": "Argentina", "Venezuela": "Venezuela", "Vietnam": "Vietnam", "Sri Lanka": "Sri Lanka", "Roumanie": "Romania", "Russie": "Russia", "Kazakhstan": "Kazakhstan",
    "Maroc": "Morocco", "Islande": "Iceland", "Estonie": "Estonia", "Lettonie": "Latvia", "Lituanie": "Lithuania", "Chypre": "Cyprus",
    "Pérou": "Peru", "Colombie": "Colombia", "Égypte": "Egypt", "Zone euro": "Euro area", "Monétaire": "Money market", "Sans pays": "No country", "Cryptoactifs": "Crypto-assets",
    "Autres pays": "Other countries",
}

# Données contenant un nombre variable : (expression régulière, remplacement)
MOTIFS = [
    (r"Progressif \((\d+) mois\)", r"Gradual (\1 months)"),
    (r"Baisse des actions de (\d+) ?%", r"Equities fall by \1%"),
    (r"Baisse du dollar de (\d+) ?%", r"Dollar falls by \1%"),
    (r"Hausse des taux de (\d+) points?", r"Interest rates rise by \1 point"),
    (r"indice (.+)", r"index \1"),
]
