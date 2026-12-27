"""
places.py — UNE table des places de cotation (revue du 26/11/2026).

Avant, chaque module avait sa propre liste (devise de repli dans devises.py, pays dans
classement.py, préfixe ISIN dans import_fichier.py) : une place ajoutée à l'une était oubliée
dans les autres (Séoul, Taïwan, Johannesburg… : devise « EUR » par défaut, pays inconnu).
Tout part maintenant d'ici ; tests/test_places.py vérifie qu'aucune place n'est incomplète.

Pour ajouter une place : une ligne dans PLACES_COTATION (suffixe Yahoo Finance, devise telle
que Yahoo l'écrit, pays, région, préfixes ISIN du pays). Les sous-unités (pence de Londres,
cents de Johannesburg, agorot de Tel-Aviv, fils de Koweït) sont dans SOUS_UNITES. La liste des places
suivies par Yahoo Finance : https://help.yahoo.com/kb/SLN2310.html
"""

import re

# suffixe Yahoo : (devise de cotation selon Yahoo, pays, région, préfixes ISIN de ce pays)
PLACES_COTATION = {
    # Zone euro
    ".PA": ("EUR", "France", "Europe", ("FR",)),
    ".DE": ("EUR", "Allemagne", "Europe", ("DE",)),
    ".F": ("EUR", "Allemagne", "Europe", ()),
    ".AS": ("EUR", "Pays-Bas", "Europe", ("NL",)),
    ".BR": ("EUR", "Belgique", "Europe", ("BE",)),
    ".MC": ("EUR", "Espagne", "Europe", ("ES",)),
    ".MI": ("EUR", "Italie", "Europe", ("IT",)),
    ".LS": ("EUR", "Portugal", "Europe", ("PT",)),
    ".IR": ("EUR", "Irlande", "Europe", ()),
    ".VI": ("EUR", "Autriche", "Europe", ("AT",)),
    ".HE": ("EUR", "Finlande", "Europe", ("FI",)),
    ".AT": ("EUR", "Grèce", "Émergents", ("GR",)),
    # Reste de l'Europe
    ".L": ("GBp", "Royaume-Uni", "Royaume-Uni", ("GB",)),
    ".SW": ("CHF", "Suisse", "Suisse", ("CH",)),
    ".CO": ("DKK", "Danemark", "Europe", ("DK",)),
    ".ST": ("SEK", "Suède", "Europe", ("SE",)),
    ".OL": ("NOK", "Norvège", "Europe", ("NO",)),
    ".WA": ("PLN", "Pologne", "Émergents", ("PL",)),
    ".PR": ("CZK", "Tchéquie", "Émergents", ("CZ",)),
    ".IS": ("TRY", "Turquie", "Émergents", ("TR",)),
    ".BD": ("HUF", "Hongrie", "Émergents", ("HU",)),
    ".RO": ("RON", "Roumanie", "Émergents", ("RO",)),
    ".IC": ("ISK", "Islande", "Europe", ("IS",)),
    ".TL": ("EUR", "Estonie", "Europe", ("EE",)),
    ".RG": ("EUR", "Lettonie", "Europe", ("LV",)),
    ".VS": ("EUR", "Lituanie", "Europe", ("LT",)),
    # Amériques
    "": ("USD", "États-Unis", "États-Unis", ("US",)),
    ".TO": ("CAD", "Canada", "Canada", ("CA",)),
    ".V": ("CAD", "Canada", "Canada", ()),
    ".CN": ("CAD", "Canada", "Canada", ()),
    ".SA": ("BRL", "Brésil", "Émergents", ("BR",)),
    ".MX": ("MXN", "Mexique", "Émergents", ("MX",)),
    ".BA": ("ARS", "Argentine", "Émergents", ("AR",)),
    ".SN": ("CLP", "Chili", "Émergents", ("CL",)),
    ".CL": ("COP", "Colombie", "Émergents", ("CO",)),
    ".CR": ("VES", "Venezuela", "Émergents", ("VE",)),
    # Asie-Pacifique
    ".T": ("JPY", "Japon", "Japon", ("JP",)),
    ".HK": ("HKD", "Hong Kong", "Asie-Pacifique", ("HK",)),
    ".AX": ("AUD", "Australie", "Asie-Pacifique", ("AU",)),
    ".NZ": ("NZD", "Nouvelle-Zélande", "Asie-Pacifique", ("NZ",)),
    ".SI": ("SGD", "Singapour", "Asie-Pacifique", ("SG",)),
    ".KS": ("KRW", "Corée du Sud", "Émergents", ("KR",)),
    ".KQ": ("KRW", "Corée du Sud", "Émergents", ()),
    ".TW": ("TWD", "Taïwan", "Émergents", ("TW",)),
    ".TWO": ("TWD", "Taïwan", "Émergents", ()),
    ".SS": ("CNY", "Chine", "Émergents", ("CN",)),
    ".SZ": ("CNY", "Chine", "Émergents", ()),
    ".NS": ("INR", "Inde", "Émergents", ("IN",)),
    ".BO": ("INR", "Inde", "Émergents", ()),
    ".KL": ("MYR", "Malaisie", "Émergents", ("MY",)),
    ".JK": ("IDR", "Indonésie", "Émergents", ("ID",)),
    ".BK": ("THB", "Thaïlande", "Émergents", ("TH",)),
    ".PS": ("PHP", "Philippines", "Émergents", ("PH",)),
    ".VN": ("VND", "Vietnam", "Émergents", ("VN",)),
    # Afrique et Moyen-Orient
    ".JO": ("ZAc", "Afrique du Sud", "Émergents", ("ZA",)),
    ".TA": ("ILA", "Israël", "Asie-Pacifique", ("IL",)),
    ".SR": ("SAR", "Arabie saoudite", "Émergents", ("SA",)),
    ".AE": ("AED", "Émirats arabes unis", "Émergents", ("AE",)),
    ".QA": ("QAR", "Qatar", "Émergents", ("QA",)),
    ".KW": ("KWF", "Koweït", "Émergents", ("KW",)),
    ".CA": ("EGP", "Égypte", "Émergents", ("EG",)),
    # Yahoo Finance ne donne plus de cours pour Moscou et Colombo : titre reconnu, suivi au prix de l'opération
    ".ME": ("RUB", "Russie", "Émergents", ("RU",)),
    ".CM": ("LKR", "Sri Lanka", "Émergents", ("LK",)),
}

# Places « secondaires » : un titre étranger y est coté dans une autre devise que sa place d'origine.
# Pas de pays (celui de la société est donné par Yahoo ou par le référentiel), devise de repli seulement.
PLACES_SECONDAIRES = {
    ".IL": "USD",         # Londres, carnet international (certificats GDR : SMSN.IL = Samsung, en dollars)
    ".XC": "EUR", ".XD": "EUR", ".SG": "EUR", ".DU": "EUR", ".MU": "EUR", ".BE": "EUR",
    ".HM": "EUR", ".HA": "EUR", ".TI": "EUR", ".NE": "CAD", ".AQ": "GBp", ".BM": "EUR", ".NX": "EUR", ".XA": "AUD",
}

PAYS_DES_SECONDAIRES = {".IL": "Royaume-Uni", ".AQ": "Royaume-Uni", ".XC": "Royaume-Uni", ".XD": "Pays-Bas", ".NX": "France", ".TI": "Italie", ".NE": "Canada",
                        ".XA": "Australie"}               # les autres sont des bourses régionales allemandes

# Ville de la bourse, telle qu'elle est montrée à l'utilisateur
VILLES = {
    "": "New York", ".PA": "Paris", ".AS": "Amsterdam", ".BR": "Bruxelles", ".LS": "Lisbonne", ".IR": "Dublin", ".DE": "Xetra", ".F": "Francfort", ".MC": "Madrid",
    ".MI": "Milan", ".VI": "Vienne", ".HE": "Helsinki", ".AT": "Athènes", ".L": "Londres", ".IL": "Londres", ".AQ": "Londres", ".XC": "Londres", ".SW": "Zurich",
    ".CO": "Copenhague", ".ST": "Stockholm", ".OL": "Oslo", ".WA": "Varsovie", ".PR": "Prague", ".IS": "Istanbul", ".BD": "Budapest", ".RO": "Bucarest", ".IC": "Reykjavik",
    ".TL": "Tallinn", ".RG": "Riga", ".VS": "Vilnius", ".TO": "Toronto", ".V": "Toronto", ".CN": "Toronto", ".NE": "Toronto", ".SA": "São Paulo", ".MX": "Mexico",
    ".BA": "Buenos Aires", ".SN": "Santiago", ".CL": "Bogota", ".CR": "Caracas", ".T": "Tokyo", ".HK": "Hong Kong", ".AX": "Sydney", ".XA": "Sydney", ".NZ": "Wellington",
    ".SI": "Singapour", ".KS": "Séoul", ".KQ": "Séoul", ".TW": "Taipei", ".TWO": "Taipei", ".SS": "Shanghai", ".SZ": "Shenzhen", ".NS": "Mumbai", ".BO": "Mumbai",
    ".KL": "Kuala Lumpur", ".JK": "Jakarta", ".BK": "Bangkok", ".PS": "Manille", ".VN": "Hô Chi Minh-Ville", ".JO": "Johannesburg", ".TA": "Tel-Aviv", ".SR": "Riyad",
    ".AE": "Dubaï", ".QA": "Doha", ".KW": "Koweït", ".CA": "Le Caire", ".ME": "Moscou", ".CM": "Colombo", ".SG": "Stuttgart", ".MU": "Munich", ".BE": "Berlin",
    ".DU": "Düsseldorf", ".HM": "Hambourg", ".HA": "Hanovre", ".BM": "Brême", ".TI": "Milan", ".XD": "Amsterdam", ".NX": "Paris",
}

# Devises cotées en centièmes (en millièmes au Koweït) : code Yahoo -> (devise, facteur)
SOUS_UNITES = {"GBp": ("GBP", 0.01), "GBX": ("GBP", 0.01), "ZAc": ("ZAR", 0.01), "ZAC": ("ZAR", 0.01),
               "ILA": ("ILS", 0.01), "KWF": ("KWD", 0.001)}

# Devises reconnues dans une colonne « Devise » d'un fichier ou dans un PDF
DEVISES_CONNUES = sorted({v[0].upper() for v in PLACES_COTATION.values()}
                         | {"EUR", "USD", "GBX", "GBP", "ZAR", "ILS", "KWD", "CNH"})


def suffixe(ticker):
    """« 005930.KS » -> « .KS » ; « AAPL » -> « » (États-Unis)."""
    ticker = str(ticker)
    return ticker[ticker.rfind("."):].upper() if "." in ticker else ""


def devise(ticker):
    """Devise de cotation probable d'après la place (règle de repli, sans Internet)."""
    s = suffixe(ticker)
    paire = re.fullmatch(r"[A-Z0-9]+-(EUR|USD|GBP|CHF|CAD|JPY|AUD)", str(ticker))           # cryptoactif : « BTC-EUR »
    if paire:
        return paire[1]
    if s in PLACES_COTATION:
        return PLACES_COTATION[s][0]
    return PLACES_SECONDAIRES.get(s, "EUR")


def pays(ticker):
    """Pays de la bourse où ce ticker est coté (« MC.PA » -> France), ou "" pour un ticker sans bourse (crypto, titre non coté)."""
    s = suffixe(ticker)
    if s in PLACES_COTATION:
        return "" if re.fullmatch(r"[A-Z0-9]+-(?:EUR|USD|GBP|CHF|CAD|JPY|AUD)", str(ticker)) else PLACES_COTATION[s][1]
    return PAYS_DES_SECONDAIRES.get(s, "Allemagne") if s in PLACES_SECONDAIRES else ""


def suffixes_par_pays_isin():
    """{« KR » : [« .KS »], « FR » : [« .PA »]…} : places à essayer pour un ISIN de ce pays."""
    table = {}
    for s, (_, _, _, prefixes) in PLACES_COTATION.items():
        for p in prefixes:
            table.setdefault(p, []).append(s)
    return table
