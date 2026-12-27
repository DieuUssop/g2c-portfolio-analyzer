"""
annuaire.py — Annuaire mondial des titres, hors connexion : plus de 155 000 cotations d'actions et d'ETF.

Un avis d'opéré désigne souvent une société peu connue par son seul code ISIN, un export de courtier par son seul
ticker, un relevé par son seul nom. L'annuaire (assets/annuaire.csv.gz, construit par construire_annuaire.py à partir
de FinanceDatabase, licence MIT) retrouve le titre dans les trois cas, sans Internet : une ligne par cotation (ticker
Yahoo Finance, ISIN, nom, pays, secteur). Certificats américains et internationaux (ADR, GDR) compris.

Les lignes d'un même code ISIN se suivent, la cotation principale en premier. Il est consulté après les tables du
projet (src/base_titres.py) et avant le moteur de recherche de Yahoo Finance.
"""

import collections
import functools
import re
import unicodedata
from pathlib import Path

import pandas as pd

from . import places
from .cryptos import plat

FICHIER = Path(__file__).resolve().parent.parent / "assets" / "annuaire.csv.gz"
# origine : ISIN de l'action derrière un certificat (ADR) ; taille : 6 pour une très grande capitalisation, 1 pour une très petite
COLONNES = ["ticker", "isin", "nom", "pays", "secteur", "genre", "devise", "radie", "origine", "taille"]

# Pays du siège (en anglais) -> nom du projet (src/composition_etf.PAYS)
PAYS_ANGLAIS = {
    "United States": "États-Unis", "Canada": "Canada", "Japan": "Japon", "United Kingdom": "Royaume-Uni", "Switzerland": "Suisse",
    "France": "France", "Germany": "Allemagne", "Netherlands": "Pays-Bas", "Spain": "Espagne", "Italy": "Italie", "Belgium": "Belgique",
    "Finland": "Finlande", "Ireland": "Irlande", "Austria": "Autriche", "Portugal": "Portugal", "Greece": "Grèce", "Slovakia": "Slovaquie",
    "Slovenia": "Slovénie", "Luxembourg": "Luxembourg", "Sweden": "Suède", "Denmark": "Danemark", "Norway": "Norvège", "Poland": "Pologne",
    "Hungary": "Hongrie", "Czech Republic": "Tchéquie", "Israel": "Israël", "Australia": "Australie", "New Zealand": "Nouvelle-Zélande",
    "Hong Kong": "Hong Kong", "Singapore": "Singapour", "China": "Chine", "Macau": "Chine", "Taiwan": "Taïwan", "South Korea": "Corée du Sud",
    "India": "Inde", "Brazil": "Brésil", "Mexico": "Mexique", "South Africa": "Afrique du Sud", "Saudi Arabia": "Arabie saoudite",
    "United Arab Emirates": "Émirats arabes unis", "Qatar": "Qatar", "Kuwait": "Koweït", "Indonesia": "Indonésie", "Malaysia": "Malaisie",
    "Thailand": "Thaïlande", "Philippines": "Philippines", "Turkey": "Turquie", "Chile": "Chili", "Peru": "Pérou", "Colombia": "Colombie",
    "Egypt": "Égypte", "Argentina": "Argentine", "Venezuela": "Venezuela", "Vietnam": "Vietnam", "Sri Lanka": "Sri Lanka", "Romania": "Roumanie",
    "Russia": "Russie", "Kazakhstan": "Kazakhstan", "Morocco": "Maroc", "Iceland": "Islande", "Estonia": "Estonie", "Latvia": "Lettonie",
    "Lithuania": "Lituanie", "Cyprus": "Chypre", "Liechtenstein": "Suisse", "Monaco": "France", "Isle of Man": "Royaume-Uni",
    "Jersey": "Royaume-Uni", "Guernsey": "Royaume-Uni",
}


# ======================================================================
# Lecture
# ======================================================================
@functools.lru_cache(maxsize=1)
def cotations():
    """Toutes les cotations, indexées par ticker (lues une seule fois, à la première recherche)."""
    if not FICHIER.exists():
        return pd.DataFrame(columns=COLONNES).set_index("ticker")
    return pd.read_csv(FICHIER, dtype=str, keep_default_na=False).set_index("ticker")


@functools.lru_cache(maxsize=1)
def table():
    """La cotation principale de chaque code ISIN, indexée par ISIN."""
    t = cotations()
    t = t[t["isin"] != ""].reset_index()
    return t.drop_duplicates("isin").set_index("isin")


@functools.lru_cache(maxsize=1)
def _lignes_par_isin():
    lignes, certificats = {}, {}
    for ticker, isin, origine in zip(cotations().index, cotations()["isin"], cotations()["origine"]):
        if isin:
            lignes.setdefault(isin, []).append(ticker)
        if origine:
            certificats.setdefault(origine, []).append(ticker)
    return {**certificats, **lignes}                                  # action cotée seulement par son certificat : c'est lui qui est trouvé


@functools.lru_cache(maxsize=1)
def _lignes_par_racine():
    """{« MC » : [« MC.PA », « MC »…]} : toutes les places où un même symbole est coté."""
    racines = {}
    for ticker in cotations().index:
        racines.setdefault(ticker.rsplit(".", 1)[0], []).append(ticker)
    return racines


# ======================================================================
# Noms
# ======================================================================
_FORMES = re.compile(
    r"\b(?:PUBLIC (?:LIMITED COMPANY|COMPANY LIMITED|JOINT STOCK COMPANY)|JOINT STOCK COMPANY|SOCIETE (?:ANONYME|EUROPEENNE|EN COMMANDITE PAR ACTIONS)|SOCIETA PER AZIONI|SPOLKA AKCYJNA|ANONIM SIRKETI|AKTIENGESELLSCHAFT|"
    r"KOMMANDITGESELLSCHAFT AUF AKTIEN|AKTIEBOLAG(?:ET)?|AKTIESELSKAB|NAAMLOZE VENNOOTSCHAP|"
    r"S A B DE C V|P L C|L L C|SAB DE CV|S A DE C V|SA DE CV|S A P I|S P A|S A A|S A S|S C A|S A|S E|N V|A S|A B|B V|"
    r"SA|SE|AG|NV|PLC|INC|INCORPORATED|CORP|CORPORATION|LTD|LIMITED|LTDA|CO|COMPANY|SPA|AB|ASA|OYJ|OY|KGAA|"
    r"TBK|PUBL|BERHAD|BHD|PJSC|QPSC|JSC|NYRT|SCA|HF|PCL|LLC|LP|PT|"
    r"SPONSORED|UNSPONSORED|SPONS?|ADR|ADS|GDR|ADRS|DEPOSITARY RECEIPTS?|(?:CLASS|CL|SERIES|SERIE|SER) [A-C]|"
    r"(?:REGISTERED|ORDINARY|COMMON|BEARER|REG|ORD|VOTING) (?:SHARES?|STOCK|SHS)|REG SHS?|ORD|NAMENS AKTIEN|INHABER AKTIEN|NAMENS|INHABER|O N|"
    r"ACT(?:IONS?)?(?: AU)?(?: (?:PORT(?:EUR)?|NOM(?:INATIVES?)?|ORD(?:INAIRES?)?|[A-C]))?|AU PORTEUR|PORT|NOM|SHS|THE|AS$)\b")
_ENSEMBLES = re.compile(r"\b(?:HOLDINGS?|HLDGS?|HLDG|GROUP|GROUPE|GRUPPE|GROEP|GRUPPO|GRP|KONINKLIJKE)\b")                       # « Tencent » pour « Tencent Holdings »
_VALEUR_NOMINALE = re.compile(r"\b(?:DL|EO|LS|SF|SK|YN|HD|AD|CD|RC|NK|DK|ZY|SP|IR|RB|TR|EUR) ?\d*(?: \d+)*$")          # « SAP SE O.N. », « APPLE DL-,00001 »


def _cle_nom(nom):
    """Nom comparable : majuscules, sans accent, ponctuation ni forme juridique (« L'Oréal S.A. » -> « L OREAL »)."""
    nom = str(nom).replace("’", "'").replace("€", " EURO ").replace("£", " GBP ")
    nom = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode().upper()
    nom = re.sub(r"^(.*?)\s*\((L'?|LA|LE|LES|THE)\)", r"\2 \1", nom).replace("(CGDE)", " ")                # « OREAL (L') », « MICHELIN (CGDE) »
    nom = re.sub(r"\bEURO ?STOXX", "EURO STOXX", re.sub(r"\bS ?[&+]? ?P ?(?=\d{3})", "S&P ", nom))              # « SP500 », « S+P 500 », « EUROSTOXX »
    nom = " ".join(re.sub(r"[^A-Z0-9 ]", " ", nom.replace("&", " AND ").replace("$", " USD ")).split())
    court = " ".join(_FORMES.sub(" ", _VALEUR_NOMINALE.sub(" ", nom)).split())
    return court or nom


def _colle(cle):
    """La même clé sans espaces : « L OREAL » et « LOREAL », « AIR LIQUIDE » et « AIRLIQUIDE » se valent."""
    return cle.replace(" ", "")


def _cle_large(cle):
    """La clé sans « groupe », « holding », ni le « & » qui reste de « Henkel AG & Co. KGaA »."""
    return re.sub(r"(?: AND)+$", "", " ".join(_ENSEMBLES.sub(" ", cle).split())) or cle


def _sans_trema(colle):
    """« DRAEGERWERK », « MUENCHENER » : le tréma allemand écrit en deux lettres vaut la lettre seule."""
    return re.sub(r"([AOU])E", r"\1", colle)


@functools.lru_cache(maxsize=1)
def _cles():
    """{nom écrit dans l'annuaire : nom comparable}."""
    return {nom: _cle_nom(nom) for nom in cotations()["nom"].unique()}


@functools.lru_cache(maxsize=1)
def _par_nom():
    """({nom comparable : [tickers]}, {nom comparable collé : [noms comparables]}, {nom sans « groupe » ni « holding », collé, sans tréma : [noms comparables]})."""
    noms, colles, larges, cles = {}, {}, {}, _cles()
    for ticker, nom in zip(cotations().index, cotations()["nom"]):
        noms.setdefault(cles[nom], []).append(ticker)
    for cle in noms:
        colles.setdefault(_colle(cle), []).append(cle)
        larges.setdefault(_sans_trema(_colle(_cle_large(cle))), []).append(cle)
    return noms, colles, larges


@functools.lru_cache(maxsize=1)
def _taille_par_nom():
    """{nom comparable : taille de la plus grande société qui le porte}."""
    tailles, cles = {}, _cles()
    for nom, taille in zip(cotations()["nom"], cotations()["taille"]):
        tailles[cles[nom]] = max(tailles.get(cles[nom], 0), int(taille or 0))
    return tailles


@functools.lru_cache(maxsize=1)
def _noms_uniques():
    return pd.Series(list(_par_nom()[0]))


# Mots qui ne distinguent pas deux fonds : « Amundi MSCI World UCITS ETF C EUR » et « AMUNDI MSCI WORLD » sont le même nom
_MOTS_DE_FONDS = {"UCITS", "ETF", "ETFS", "ETC", "ETP", "FUND", "INDEX", "ACC", "ACCUMULATING", "DIST", "DIS", "DISTR", "DISTRIBUTING", "CAP", "CAPI", "INC", "EUR", "USD", "GBP",
                  "CHF", "UC", "FCP", "C", "D", "A", "I", "1C", "1D", "2C", "2D", "DR", "PART", "PLC", "SICAV", "OE", "OEND", "AND", "THE", "PARTS", "SHARES", "TRACKER"}


_MARQUES = {"AM": "AMUNDI", "BNPP": "BNP PARIBAS EASY", "BNPPE": "BNP PARIBAS EASY", "ISHS": "ISHARES", "ISH": "ISHARES", "LYX": "LYXOR", "XTR": "XTRACKERS", "VANG": "VANGUARD", "AMUN": "AMUNDI", "AMU": "AMUNDI",
            "BD": "BOND", "BDS": "BOND", "BONDS": "BOND", "GOVT": "GOVERNMENT", "GOV": "GOVERNMENT", "TRSY": "TREASURY", "TREAS": "TREASURY", "HY": "HIGH YIELD"}


@functools.lru_cache(maxsize=1)
def _frequences():
    return collections.Counter(mot for cle in _par_nom()[0] for mot in set(cle.split()))


def mot_courant(mot):
    """Vrai pour un mot présent dans trop de noms pour désigner une société : « RESOURCES », « GLOBAL », « BANK »."""
    return _frequences()[mot] > 150


@functools.lru_cache(maxsize=1)
def _noms_plats():
    """Noms tels qu'ils sont écrits (sans accents, ponctuation ni tréma), et leur nom comparable."""
    return pd.Series({_sans_trema(plat(nom)): cle for nom, cle in _cles().items()})


def commencant_par(debut):
    """Titres dont le nom commence par ces caractères : libellé coupé par le relevé (« COUNTRY GARDEN SERVICE », « LYXOR MSCI WORLD INFOR »)."""
    plats, noms = _noms_plats(), _noms_uniques()
    noms = list(dict.fromkeys(plats[plats.index.str.startswith(_sans_trema(plat(debut)))])) or list(noms[noms.str.startswith(_cle_nom(debut))])
    noms = noms[:40]
    return [_resultat(tk) for tk in dict.fromkeys(_principale(g) for nom in noms for g in societes(_par_nom()[0][nom])) if not cotations().at[tk, "radie"]]


_OBLIGATAIRE = re.compile(r"\b(?:BONDS?|BDS?|TREASUR\w*|CREDIT|CORP\w*|GOVT?|GOVERNMENT|YIELD|HY|IG|AGG\w*|TIPS|INFLATION|FLOATING|FRN|OVERNIGHT|CASH|MONEY|DEBT|CLO|MBS|GILTS?)\b")


def monnaie_des_obligations(nom):
    """« EURO », « USD »… : la monnaie des obligations d'un fonds, écrite avant « UCITS ETF » (« iShares $ High Yield Corp Bond », « iShares €
    High Yield Corp Bond » : deux fonds). Celle d'une part (« EUR Hedged », « EUR (Acc) ») ne compte pas. "" sinon."""
    tete = re.split(r"\b(?:UCITS|ETFS?|UC)\b", _cle_nom(nom))[0]
    m = re.search(r"\b(USD|EURO?|GBP|CHF)\b(?! (?:HEDGED?|HDG|H|ACC\w*|DIST?\w*|CAPI?|[ACD])\b)", tete) if _OBLIGATAIRE.search(tete) else None
    return "EURO" if m and m[1] == "EUR" else m[1] if m else ""


def cle_fonds(nom):
    """Mots distinctifs d'un nom de fonds, sans la société qui l'abrite (« iShares VII PLC - iShares Core S&P 500 » -> iShares Core S&P 500)."""
    nom = str(nom)
    abri, _, fonds = nom.rpartition(" - ")
    if fonds and len(fonds) > 12 and re.search(r"\b(?:ETF|UCITS)\b", fonds.upper()) and not re.search(r"\bUCITS\b|\bETF\b", abri.upper()):
        nom = fonds
    nom = re.sub(r"(\d)(EUR|USD|GBP|CHF)\b", r"\1 \2", re.sub(r"\bC\.? ?C\.? ?40\b", "CAC 40", re.sub(r"[()]", " ", nom)))           # « AM.C.C.40 UC.ETF C », « BNPP S&P500EUR ETF »
    mots = " ".join(_MARQUES.get(m, m) for m in _cle_nom(nom).split()).split()
    marque = {"STATE", "STREET"} if "SPDR" in mots else set()                         # « State Street SPDR S&P 500 » : la marque a changé de nom en 2025
    entreprises = {"CORPORATE"} if "BOND" in mots and re.search(r"\bCORP\b", plat(nom)) else set()          # « Corp Bond » : ici, pas une forme juridique
    monnaie = {monnaie_des_obligations(nom)} - {""}
    return frozenset(m for m in mots if m not in _MOTS_DE_FONDS and m not in marque) | entreprises | monnaie


@functools.lru_cache(maxsize=1)
def _par_fonds():
    """{mots distinctifs : [tickers]} des fonds."""
    t = cotations()
    fonds = {}
    for ticker, nom in zip(t.index[t["genre"] == "E"], t.loc[t["genre"] == "E", "nom"]):
        fonds.setdefault(cle_fonds(nom), []).append(ticker)
    return fonds


def par_fonds(nom):
    """Fonds dont le nom a les mêmes mots distinctifs : la cotation principale de chaque code ISIN."""
    t, cle, fonds = cotations(), cle_fonds(nom), _par_fonds()
    trouves = fonds.get(cle, [])
    if not trouves and _OBLIGATAIRE.search(_cle_nom(nom)):                            # « VANGUARD HIGH YIELD CORPORATE BOND » : en euros, en dollars ?
        trouves = [tk for monnaie in ("EURO", "USD", "GBP") for tk in fonds.get(cle | {monnaie}, [])]
    lignes = [tk for tk in trouves if not t.at[tk, "radie"]]
    principale = lambda tk: next((x for x in cotations_de(t.at[tk, "isin"])[:1] if monnaie_des_obligations(t.at[x, "nom"]) == monnaie_des_obligations(t.at[tk, "nom"])), tk) if t.at[tk, "isin"] else tk
    principales = list(dict.fromkeys(map(principale, lignes)))
    for critere in (lambda tk: t.at[tk, "isin"], lambda tk: places.suffixe(tk) in [*PLACES_DES_FONDS, ""] and not _marche_secondaire(tk, t.at[tk, "isin"])):
        principales = [tk for tk in principales if critere(tk)] or principales
    return [_resultat(tk) for tk in principales if not t.at[tk, "radie"]]


# ======================================================================
# Cotation principale
# ======================================================================
# Sociétés immatriculées dans un paradis fiscal (Tencent aux Caïmans, CK Hutchison…) : leur ISIN ne dit rien de leur bourse
ISIN_SANS_BOURSE = {"KY", "BM", "VG", "JE", "GG", "IM", "MH", "LR", "PA", "CW", "AN", "MU", "CY", "BS", "BZ", "AI", "GI", "MT", "LI"}
PLACES_PAR_PAYS = {}
for _suffixe, (_, _pays, _, _) in places.PLACES_COTATION.items():
    PLACES_PAR_PAYS.setdefault(_pays, []).append(_suffixe)
PLACES_PAR_PAYS["Chine"] = [".HK", ".SS", ".SZ"]
PLACES_PAR_PAYS["Canada"] = [".TO", ".V", ".CN", ".NE"]
PLACES_PAR_PAYS["Irlande"] = [".IR", ".L"]
PLACES_PAR_PREFIXE = {_prefixe: [_suffixe] for _suffixe, (_, _, _, _prefixes) in places.PLACES_COTATION.items() for _prefixe in _prefixes}
# plusieurs bourses pour un même pays
PLACES_PAR_PREFIXE |= {"CA": [".TO", ".V", ".CN", ".NE"], "CN": [".HK", ".SS", ".SZ"], "IN": [".NS", ".BO"], "KR": [".KS", ".KQ"], "TW": [".TW", ".TWO"],
                       "DE": [".DE", ".F"], "IE": [".IR", ".L"], "US": ["", ".IL"]}          # .IL : certificats (GDR) de Londres
# un ETF irlandais ou luxembourgeois se négocie à Paris pour un investisseur français
PLACES_DES_FONDS = [".PA", ".DE", ".AS", ".MI", ".L", ".SW"]
SECONDAIRES = set(places.PLACES_SECONDAIRES) | {".F"}


def places_d_origine(isin, pays="", genre="A"):
    """Suffixes des bourses où chercher la cotation principale d'un titre, dans l'ordre : celles de son pays, puis New York (Accenture,
    irlandaise, n'est vraiment cotée que là), puis la zone euro."""
    prefixe = isin[:2]
    if genre == "E" and prefixe in ("IE", "LU", "JE", "GB", "XS", ""):
        return PLACES_DES_FONDS + [""]
    par_isin = PLACES_PAR_PREFIXE.get(prefixe, [])
    du_pays = PLACES_PAR_PAYS.get(pays, [])
    ordre = du_pays + par_isin if prefixe in ISIN_SANS_BOURSE else par_isin + du_pays
    return list(dict.fromkeys(ordre + ["", ".PA", ".AS", ".BR", ".MI", ".L", ".DE"]))                  # Francfort cote presque tout : en dernier (Tenaris est à Milan)


def rang(ticker, isin="", pays="", genre="A", radie=""):
    """Ordre de préférence entre les cotations d'un même titre (la plus petite valeur l'emporte) : encore cotée, bourse
    d'origine, zone euro, puis le reste ; bourses régionales et marché de gré à gré américain en dernier."""
    suffixe = places.suffixe(ticker)
    ordre = places_d_origine(isin, pays, genre)
    position = ordre.index(suffixe) if suffixe in ordre else len(ordre)
    if suffixe == "" and re.fullmatch(r"[A-Z]{4}[FY]", ticker):                      # certificat de gré à gré (LVMUY) : après New York et Londres
        position += 1.5
    return (bool(radie), _marche_secondaire(ticker, isin), position, len(ticker), ticker)


def _marche_secondaire(ticker, isin=""):
    """Bourse régionale allemande, marché de gré à gré américain, cotation internationale de Londres (« 0LEA.L »), certificat thaïlandais (« PTT-R.BK »)."""
    if places.suffixe(ticker) == ".IL" and isin[:2] == "US":
        return False
    return places.suffixe(ticker) in SECONDAIRES or bool(re.fullmatch(r"0[A-Z0-9]{3}\.(?:L|IL)|.+-R\.BK", ticker)) or \
        "." not in ticker and isin[:2] != "US" and bool(re.fullmatch(r"[A-Z]{4}[FY]", ticker))


def _principale(tickers):
    """La cotation principale de la société à qui sont ces cotations (« RTX.MX », seule à porter encore l'ancien nom : RTX)."""
    return titres_d_une_societe(tickers)[0]


def certificat_de_new_york(ticker):
    """Le certificat (ADR) d'une société étrangère coté à New York (« 7203.T » -> TM), ou None. Il vaut parfois plusieurs actions."""
    t = cotations()
    if ticker not in t.index or t.at[ticker, "isin"][:2] in ("", "US"):
        return None
    freres = [tk for tk in _par_nom()[0][_cles()[t.at[ticker, "nom"]]] if places.suffixe(tk) == "" and not re.fullmatch(r"[A-Z]{4}[FY]", tk)]
    return next((tk for tk in freres if t.at[tk, "isin"][:2] == "US" and not t.at[tk, "radie"] and not _SERIE.search(tk)), None)


_SERIE = re.compile(r"-P[A-Z]?(?:\.[A-Z]+)?$|-WT[A-Z]?(?:\.[A-Z]+)?$|-UN?$|-RI?$|^\d{5}[1-9KLM]\.K[SQ]$|^[A-Z]{4}[PWURQOMNZ]$")              # action de préférence, bon, part, droit
_NOM_DE_SERIE = re.compile(r"\b(?:PREF|PREFERRED|PFD|VZO|VORZUG\w*|PREFERENCE|PREFERENTIELLES?|WARRANTS?|RIGHTS?|UNITS?|NOTES?|CDR|DRN)\b")


def titres_d_une_societe(tickers):
    """Une cotation par action ordinaire de la société, la principale en premier : une seule en général, deux pour Volvo (A et B)
    ou Berkshire Hathaway. Les cotations étrangères, les certificats et les actions de préférence n'en font pas partie."""
    t = cotations()
    fiches = {ticker: t.loc[ticker] for ticker in tickers}
    pays = [f["pays"] for f in fiches.values() if f["pays"]]
    pays = max(pays, key=pays.count) if pays else ""
    isins = [i for i in dict.fromkeys(f["isin"] for f in fiches.values()) if i]
    du_pays = [i for i in isins if set(PLACES_PAR_PREFIXE.get(i[:2], [])) & set(PLACES_PAR_PAYS.get(pays, [None]))]            # Rio Tinto : l'ISIN britannique, pas l'australien
    propre = next(iter(du_pays or [i for i in isins if i[:2] != "US"] or isins), "")
    ordre = {tk: (bool(_SERIE.search(tk) or _NOM_DE_SERIE.search(f["nom"].upper())), f["isin"][:2] == "US" != propre[:2], *rang(tk, propre, pays, f["genre"], f["radie"]))
             for tk, f in fiches.items()}
    classes = sorted(tickers, key=ordre.get)
    premier = classes[0]
    retenus, vus = [premier], {fiches[premier]["isin"]}
    for tk in classes[1:]:
        meme_rang = ordre[tk][:5] == ordre[premier][:5]                        # même bourse, encore cotée, ni préférence, ni certificat, ni marché secondaire
        if fiches[tk]["genre"] == "E":                                        # un fonds a parfois plusieurs parts du même nom (couverte en euros, en dollars)
            meme_rang = ordre[tk][:4] == ordre[premier][:4]
        elif pays == "Chine" and {places.suffixe(tk), places.suffixe(premier)} <= {".HK", ".SS", ".SZ"}:                # BYD : l'action de Hong Kong et celle de Shenzhen
            meme_rang = ordre[tk][:3] == ordre[premier][:3]
        if meme_rang and fiches[tk]["isin"] and fiches[tk]["isin"] not in vus:
            retenus.append(tk)
            vus.add(fiches[tk]["isin"])
    return [next(iter(cotations_de(fiches[tk]["isin"])), tk) for tk in retenus]          # la cotation principale de chacune (Investec plc : Londres, pas Johannesburg)


def societes(tickers):
    """Regroupe des cotations par société : même ISIN, ou même nom et même pays. Renvoie [[tickers]], dans l'ordre reçu."""
    groupes = []                                                      # [(isins, noms, pays, tickers)]
    t, cles = cotations(), _cles()
    for ticker in tickers:
        f = t.loc[ticker]
        nom = cles[f["nom"]]
        for isins, noms, pays, membres in groupes:
            if {f["isin"], f["origine"]} & isins or nom in noms and (not f["pays"] or not pays or f["pays"] in pays):
                membres.append(ticker)
                break
        else:
            isins, noms, pays, membres = set(), set(), set(), [ticker]
            groupes.append((isins, noms, pays, membres))
        isins |= {f["isin"], f["origine"]} - {""}
        noms.add(nom)
        pays |= {f["pays"]} - {""}
    return [g[3] for g in groupes]


# ======================================================================
# Recherche
# ======================================================================
def _resultat(ticker):
    """Une cotation au format de la recherche Yahoo Finance."""
    f = cotations().loc[ticker]
    return {"symbol": ticker, "longname": f["nom"], "quoteType": "ETF" if f["genre"] == "E" else "EQUITY", "local": True, "annuaire": True,
            "pays": f["pays"], "isin": f["isin"], "devise": devise(ticker), "radie": bool(f["radie"]), "taille": int(f["taille"] or 0)}


def cotations_de(isin):
    """Tickers de toutes les cotations d'un code ISIN, la principale en premier."""
    return list(_lignes_par_isin().get(str(isin).strip().upper(), []))


def chercher(identifiant):
    """Résultats pour un code ISIN (sa cotation principale), un ticker exact, ou un nom exact (une ligne par société). [] si inconnu."""
    cle = str(identifiant).strip().upper()
    if re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}\d", cle):
        return [_resultat(ticker) for ticker in cotations_de(cle)[:1]]
    if cle in cotations().index:
        return [_resultat(cle)]
    return par_nom(cle)


def par_nom(nom, large=False):
    """Titres dont la société ou le fonds porte exactement ce nom (forme juridique, accents, espaces et ponctuation mis à part) :
    une ligne par action ordinaire. À défaut (ou si large), « Tencent » trouve « Tencent Holdings »."""
    noms, colles, larges = _par_nom()
    cle = _cle_nom(nom)
    if len(cle) < 2:
        return []
    voisines = larges.get(_sans_trema(_colle(_cle_large(cle))), [])
    cles = voisines if large else [cle] if cle in noms else colles.get(_colle(cle)) or voisines
    tickers = [tk for c in cles for tk in noms[c]]
    # une société est parfois écrite autrement d'une bourse à l'autre (« ams AG » à Francfort, « ams-OSRAM AG » à Zurich) :
    # toutes les cotations du même code ISIN, puis celles qui portent ces autres noms
    for _ in range(0 if _DERIVE.search(cle) else 2):                                    # sauf un CDR ou un fonds couvert : ce n'est pas l'action
        meme_isin = [tk for isin in dict.fromkeys(cotations().at[tk, "isin"] for tk in tickers) if isin for tk in cotations_de(isin)]
        autres_noms = [tk for nom_ in dict.fromkeys(cotations().at[tk, "nom"] for tk in meme_isin) for tk in noms[_cles()[nom_]]]
        tickers = list(dict.fromkeys(tickers + meme_isin + autres_noms))
    groupes = [titres_d_une_societe(g) for g in societes(tickers) if set(g) & set(tickers[:1]) or any(_cles()[cotations().at[tk, "nom"]] in cles for tk in g)]
    groupes.sort(key=lambda g: bool(cotations().at[g[0], "radie"]))
    principaux = [g for g in groupes if not _marche_secondaire(g[0], cotations().at[g[0], "isin"]) and not re.fullmatch(r"[A-Z]{4}[FY]", g[0])]
    return [_resultat(tk) for g in principaux or groupes for tk in g]


def par_symbole(symbole):
    """Titres cotés sous ce symbole, sur n'importe quelle place (« MC » -> LVMH à Paris, Moelis à New York…) :
    une liste de cotations par société, celles qui ne sont plus cotées en dernier."""
    symbole = str(symbole).strip().upper()
    tickers = list(_lignes_par_racine().get(symbole, []))
    if symbole.isdigit():                                             # « 700 » -> 0700.HK, « 5930 » -> 005930.KS
        for longueur in range(len(symbole) + 1, 7):
            tickers += _lignes_par_racine().get(symbole.zfill(longueur), [])
    return societes(sorted(tickers, key=lambda tk: bool(cotations().at[tk, "radie"])))


@functools.lru_cache(maxsize=256)
def _noms_contenant(mots):
    noms = _noms_uniques()
    for mot in mots:
        noms = noms[noms.str.contains(r"\b" + re.escape(mot), regex=True)]
    return list(noms)


_DERIVE = re.compile(r"\b(?:CDR|LEVERAGE|LEVERAGED|YIELD|[23]X|CEDEAR|DRN|HEDGED|SHORT|INVERSE|ULTRA|WARRANTS?|UNITS?|PREFERRED|PREF|DAILY|BULL|BEAR)\b")


def suggerer(texte, combien=6):
    """Titres dont le nom contient tous les mots tapés (« air liq », « world »), au format de la recherche Yahoo : nom exact
    d'abord, puis les grandes sociétés et les noms qui commencent ainsi, les noms les plus courts ; produits dérivés en dernier."""
    mots = _cle_nom(texte).split()
    if len("".join(mots)) < 2:
        return []
    cle, t = " ".join(mots), cotations()
    tailles = _taille_par_nom()
    noms = sorted(_noms_contenant(tuple(mots)), key=lambda n: (bool(_DERIVE.search(n)), n != cle, not n.startswith(cle) and tailles[n] < 5, -tailles[n], not n.startswith(cle), len(n)))
    resultats, vus = [], set()
    for nom in noms[:60]:
        for groupe in societes(_par_nom()[0][nom]):
            ticker = _principale(groupe)
            f = t.loc[ticker]
            if f["radie"] and nom != cle or (f["isin"] or ticker) in vus:
                continue
            vus |= {f["isin"] or ticker}
            resultats.append(_resultat(ticker))
        if len(resultats) >= combien:
            break
    return resultats[:combien]


def proches(texte, combien=4):
    """Noms voisins d'un nom mal écrit ou mal lu (« Accenure » -> Accenture)."""
    import difflib

    cle = _cle_nom(texte)
    if len(cle) < 4 or cle.isdigit():
        return []
    noms = _noms_uniques()
    voisins = noms[noms.str.startswith(cle[:2]) & (noms.str.len() - len(cle)).abs().le(max(3, len(cle) // 3))]
    trouves = difflib.get_close_matches(cle, list(voisins), n=combien, cutoff=0.8)
    return [r for nom in trouves for r in (_resultat(_principale(g)) for g in societes(_par_nom()[0][nom])) if not r["radie"]][:combien]


# ======================================================================
# Fiche d'un ticker
# ======================================================================
def fiche(ticker):
    """{nom, pays, secteur, genre} d'un ticker Yahoo, ou None : classe une société que les tables du projet ignorent."""
    if ticker not in cotations().index:
        return None
    f = cotations().loc[ticker]
    return {"nom": f["nom"], "pays": f["pays"], "secteur": f["secteur"], "genre": f["genre"]}


def devise(ticker):
    """Devise de cotation telle que Yahoo l'écrit : celle de la fiche quand elle diffère de la devise habituelle de la place
    (CSPX.L cote en dollars à Londres), sinon celle de la place."""
    if ticker in cotations().index and cotations().at[ticker, "devise"]:
        return cotations().at[ticker, "devise"]
    return places.devise(ticker)
