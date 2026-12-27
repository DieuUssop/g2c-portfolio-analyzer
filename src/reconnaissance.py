"""
reconnaissance.py — Quel titre se cache derrière ce code ou ce nom ?

Un relevé désigne un titre par son ISIN, par son ticker (avec ou sans place de cotation), à la façon de son courtier ou par
son nom. reconnaitre() essaie sans Internet d'abord : les choix déjà faits par l'utilisateur, les tables du projet, l'annuaire
mondial (src/annuaire.py) et la base locale ; puis le moteur de recherche de Yahoo Finance, puis OpenFIGI.

Règle : un titre n'est jamais choisi en silence. Quand un code désigne plusieurs titres (« AC » : Accor à Paris, Associated
Capital à New York ; « BP » : l'action à Londres, le certificat de six actions à New York), le nom et la devise écrits dans le
fichier départagent. S'ils ne suffisent pas, le statut est « à vérifier » et les titres possibles sont proposés.

Résultat : {"identifiant", "nature", "ticker", "nom", "statut", "choix"} ; statuts : "tel quel", "converti" (autre écriture du
même code), "trouvé", "à vérifier" (choix : les titres possibles, le plus probable en premier), "introuvable".
"""

import re

from . import annuaire, base_titres, cryptos, places

# Bourses où un épargnant français achète le plus souvent, dans l'ordre : un symbole écrit sans place de cotation y est cherché d'abord
PLACES_PROBABLES = [".PA", ".AS", ".BR", ".DE", ".MI", ".MC", ".LS", "", ".L", ".SW", ".CO", ".ST", ".HE", ".OL", ".IR", ".TO"]
ZONE_EURO_ET_NEW_YORK = PLACES_PROBABLES[:8]
MAX_CHOIX = 6

# Société renommée ou symbole changé, à nombre d'actions égal : ancien ticker -> ticker actuel
RENOMMES = {
    "FB": "META", "SQ": "XYZ", "TOT": "TTE", "FP.PA": "TTE.PA", "RDSA.AS": "SHELL.AS", "RDSA.L": "SHEL.L", "RDSB.L": "SHEL.L", "RDS-A": "SHEL",
    "RDS-B": "SHEL", "DAI.DE": "MBG.DE", "FCA.MI": "STLAM.MI", "FCAU": "STLA", "GSZ.PA": "ENGI.PA", "FTE.PA": "ORA.PA", "EAD.PA": "AIR.PA",
    "EI.PA": "EL.PA", "PP.PA": "KER.PA", "DSM.AS": "DSFIR.AS", "LHN.SW": "HOLN.SW", "GAS.MC": "NTGY.MC", "EXO.MI": "EXO.AS",
    "CNHI": "CNH", "CNHI.MI": "CNH", "GVC.L": "ENT.L", "SLA.L": "ABDN.L", "UTX": "RTX", "ANTM": "ELV", "WLTW": "WTW", "NLOK": "GEN", "SYMC": "GEN",
    "BLL": "BALL", "PKI": "RVTY", "RE": "EG", "FLT": "CPAY", "PEAK": "DOC", "HCP": "DOC", "CDAY": "DAY", "GPS": "GAP", "FBHS": "FBIN", "COG": "CTRA",
    "LB": "BBWI", "HFC": "DINO", "BBT": "TFC", "KORS": "CPRI", "COH": "TPR", "PCLN": "BKNG", "CTL": "LUMN", "ADS": "BFH", "ABC": "COR", "DISCA": "WBD",
    "ROG.SW": "ROP.SW", "FDJ.PA": "FDJU.PA", "DUFN.SW": "AVOL.SW", "ROSE.SW": "DOCM.SW", "GUR.SW": "GURN.SW", "JEC": "J", "HRS": "LHX", "TMK": "GL", "BHGE": "BKR", "MMC": "MRSH", "FI": "FISV", "CCIV": "LCID", "IPOE": "SOFI",
    "KORI.PA": "CLARI.PA", "POM.PA": "OPM.PA", "EO.PA": "FRVIA.PA", "NEO.PA": "QDT.PA", "FDR.PA": "COV.PA", "ALD.PA": "AYV.PA", "CGG.PA": "VIRI.PA", "URW.AS": "URW.PA", "UL.AS": "URW.PA",
}
# Code ISIN remplacé (nouvelle entité, regroupement) -> ticker actuel ; les avis anciens portent encore l'ancien code
ISIN_REMPLACES = {
    "GB00B03MLX29": "SHELL.AS", "GB00B03MM408": "SHEL.L", "GB00B10RZP78": "ULVR.L", "US9047677045": "UL", "US38259P5089": "GOOGL", "NL0000009827": "DSFIR.AS",
    "NL0010877643": "STLAM.MI", "US6315121003": "NPSNY", "FR0010242511": "EDF.PA", "CH0012032048": "ROP.SW",
}
# Noms d'usage qui ne figurent pas dans le nom officiel (nom comparable de src/annuaire.py) -> ticker
SURNOMS = {
    "TSMC": "2330.TW", "GOOGLE": "GOOGL", "FACEBOOK": "META", "TWITTER": "TWTR", "SQUARE": "XYZ", "TOTAL": "TTE.PA", "BIC": "BB.PA", "BMW": "BMW.DE", "VW": "VOW3.DE",
    "SOCGEN": "GLE.PA", "BNP": "BNP.PA", "EADS": "AIR.PA", "GDF SUEZ": "ENGI.PA", "FRANCE TELECOM": "ORA.PA", "ELECTRICITE DE FRANCE": "EDF.PA", "ESSILOR": "EL.PA",
    "ROYAL DUTCH SHELL": "SHELL.AS", "DAIMLER": "MBG.DE", "MERCEDES": "MBG.DE", "UNITED TECHNOLOGIES": "RTX", "ANTHEM": "ELV", "ARAMCO": "2222.SR", "SAUDI ARAMCO": "2222.SR",
    "PETROBRAS": "PETR4.SA", "ERICSSON": "ERIC-B.ST", "MAERSK": "MAERSK-B.CO", "PORSCHE": "P911.DE", "HERMES": "RMS.PA", "CATL": "300750.SZ", "SLB": "SLB", "SCHLUMBERGER": "SLB",
    "INDITEX": "ITX.MC", "HP": "HPQ", "3M": "MMM", "TOYOTA": "7203.T", "HONDA": "7267.T", "NISSAN": "7201.T", "HYUNDAI": "005380.KS", "BOFA": "BAC", "PEPSI": "PEP", "J AND J": "JNJ", "SUPERMICRO": "SMCI", "DISNEY": "DIS", "GENERAL ELECTRIC": "GE", "NUBANK": "NU",
    "GLAXOSMITHKLINE": "GSK.L", "GLAXO": "GSK.L", "LLOYDS": "LLOY.L", "MUNICH RE": "MUV2.DE", "LUFTHANSA": "LHA.DE", "NORDEA": "NDA-FI.HE", "UBS": "UBSG.SW", "RICHEMONT": "CFR.SW",
    "PHILIPS": "PHIA.AS", "PHILIPS ELECTRONICS": "PHIA.AS", "DSM": "DSFIR.AS", "ICBC": "1398.HK", "PLASTIC OMNIUM": "OPM.PA", "KORIAN": "CLARI.PA", "NEOPOST": "QDT.PA", "EUROTUNNEL": "GET.PA", "GROUPE EUROTUNNEL": "GET.PA", "ACCORHOTELS": "AC.PA", "PAGESJAUNES": "LOCAL.PA",
    "PAGES JAUNES": "LOCAL.PA", "FONCIERE DES REGIONS": "COV.PA", "CGG": "VIRI.PA", "MGI COUTIER": "AKW.PA", "LAFARGEHOLCIM": "HOLN.SW", "RAYTHEON TECHNOLOGIES": "RTX", "PRICELINE": "BKNG", "MICHAEL KORS": "CPRI",
    "PINDUODUO": "PDD", "FIAT CHRYSLER": "STLAM.MI", "FIAT CHRYSLER AUTOMOBILES": "STLAM.MI", "FCA": "STLAM.MI", "ROCHE": "ROP.SW", "M6": "MMT.PA", "METROPOLE TV": "MMT.PA", "SANTANDER": "SAN.MC",
    "ING": "INGA.AS", "INBEV": "ABI.BR", "CAMPARI": "CPR.MI", "PPR": "KER.PA", "BYD": "1211.HK", "LA FRANCAISE DES JEUX": "FDJU.PA", "FRANCAISE DES JEUX": "FDJU.PA", "OVHCLOUD": "OVH.PA", "HENNES AND MAURITZ": "HM-B.ST", "STE GENERALE": "GLE.PA", "SOCIETE GLE": "GLE.PA", "MICRON": "MU", "JP MORGAN": "JPM", "JPMORGAN": "JPM", "P AND G": "PG", "COCA": "KO", "GTT": "GTT.PA", "REE": "RED.MC", "CEMIG": "CIG", "UNIBAIL": "URW.PA", "SAFRAN": "SAF.PA", "ST GOBAIN": "SGO.PA", "SAINT GOBAIN": "SGO.PA",
}
# Mots d'un relevé qui ne nomment aucun titre : sens de l'opération, genre du titre, compte, bourse, secteur
_MOTS_VAGUES = frozenset("""
    ACHAT ACHATS VENTE VENTES BUY BOUGHT SELL SOLD PURCHASE SALE SALES DIVIDENDE DIVIDENDES DIVIDEND DIVIDENDS COUPON COUPONS ORDER ORDERS ORDRE ORDRES TRADE TRADES TRADING MARKET MARCHE
    LIMIT LIMITE STOP EXECUTE EXECUTED FILLED OPEN CLOSE LONG SHORT SPOT COMPTANT SRD REGLEMENT LIVRAISON SETTLEMENT TRANSFER TRANSFERT VIREMENT VERSEMENT RETRAIT DEPOT DEPOSIT WITHDRAWAL
    COMMISSION COMMISSIONS FRAIS FEE FEES TAX TAXE IMPOT SOUSCRIPTION RACHAT ARBITRAGE OPERATION OPERATIONS TRANSACTION TRANSACTIONS MOUVEMENT MOUVEMENTS AVIS OPERE
    ACTION ACTIONS STOCK STOCKS SHARE SHARES EQUITY EQUITIES COMMON ORDINARY ORDINAIRE ORDINAIRES ORD ETF ETFS ETP ETC FUND FUNDS FONDS OPCVM FCP SICAV TRACKER TRACKERS UCITS TITRE TITRES VALEUR VALEURS
    SECURITY SECURITIES INSTRUMENT INSTRUMENTS PRODUCT PRODUIT PRODUITS POSITION POSITIONS OBLIGATION OBLIGATIONS BOND BONDS CERTIFICAT CERTIFICATS WARRANT WARRANTS CASH ESPECES CRYPTO DEVISE CURRENCY FOREX
    COMPTE ACCOUNT PEA PME CTO PORTEFEUILLE PORTFOLIO CLIENT INVESTMENT INVESTMENTS INVEST INVESTISSEMENT INVESTISSEMENTS
    BOURSE EXCHANGE EURONEXT NYSE NASDAQ AMEX XETRA LSE PARIS LONDRES LONDON AMSTERDAM BRUXELLES MILAN MADRID FRANCFORT FRANKFURT NEW YORK TOKYO ZURICH FRANCE USA US UK EUROPE USD EUR EURO EUROS GBP CHF DOLLAR DOLLARS
    TECHNOLOGIE TECHNOLOGIES TECHNOLOGY TECH INFORMATION FINANCE FINANCES FINANCIAL FINANCIALS SANTE HEALTH HEALTHCARE CARE ENERGIE ENERGY INDUSTRIE INDUSTRIES INDUSTRY INDUSTRIAL INDUSTRIALS LUXE LUXURY
    CONSOMMATION CONSUMER DISCRETIONARY STAPLES BASE CYCLIQUE CYCLICAL DEFENSIVE AUTOMOBILE BANQUE BANQUES BANK BANKS ASSURANCE ASSURANCES INSURANCE IMMOBILIER REAL ESTATE MATERIAUX MATERIALS UTILITIES
    SERVICE SERVICES PUBLIC PUBLICS COMMUNICATION COMMUNICATIONS TELECOM TELECOMS MEDIA MEDIAS INTERNATIONAL MONDE WORLD GLOBAL DIVERS AUTRE AUTRES OTHER RETAIL STANDARD
    NONE NAN NULL NA N INCONNU UNKNOWN DE DU DES LA LE LES L D A AU AUX EN SUR ET OF THE TO IN ON FOR AND""".split())
# Société absorbée, ou nom porté par plusieurs : l'échange d'actions n'était pas d'une pour une, l'utilisateur doit choisir
SUCCESSEURS = {
    "PEUGEOT": ["STLAP.PA", "PEUG.PA"], "PEUGEOT CITROEN": ["STLAP.PA"], "PSA": ["STLAP.PA"], "FIAT": ["STLAM.MI"], "LAFARGE": ["HOLN.SW"], "RAYTHEON": ["RTX"], "TECHNIP": ["TE.PA", "FTI"],
    "ALCATEL": ["NOKIA.HE"], "ALCATEL LUCENT": ["NOKIA.HE"], "MEDIASET": ["MFEB.MI", "MFEA.MI"], "INGENICO": ["WLN.PA"], "INGENICO GROUP": ["WLN.PA"], "GEMALTO": ["HO.PA"], "ZODIAC AEROSPACE": ["SAF.PA"],
}
JUMELLES = {"KQ": "KS", "KS": "KQ", "TWO": "TW", "TW": "TWO", "SS": "SZ", "SZ": "SS"}              # deux bourses d'un pays, codes chiffrés uniques
# Pays des sociétés qui portent cette forme juridique : « HENKEL AG CO KGAA » n'est pas la ligne « HENKEL » de Budapest
_PAYS_DES_FORMES = {"KGAA": {"Allemagne"}, "AG": {"Allemagne", "Suisse", "Autriche", "Liechtenstein"}, "SPA": {"Italie", "Chili", "Algérie"}, "ASA": {"Norvège"}, "OYJ": {"Finlande"}, "OY": {"Finlande"},
                    "AB": {"Suède", "Lituanie", "Finlande"}, "NV": {"Pays-Bas", "Belgique", "Curaçao"}, "TBK": {"Indonésie"}, "BHD": {"Malaisie"}, "NYRT": {"Hongrie"}, "PJSC": {"Russie", "Émirats arabes unis"}}
# Suffixes à la fois code de place (Bloomberg) et forme juridique : « SAP SE » est SAP, pas un titre coté à Zurich
_FORMES_AMBIGUES = re.compile(r"\s(?:SE|AB|AS|SA|AG|NV|SP|PL|CI|LI|IS|IN|NO|ID|IT|PM|RE|CP|CT|AT|AR)$")
# Produits qui reprennent le symbole ou le nom d'une société sans être son action (« Mastercard CDR », « Leverage Shares 3x Tesla »)
_SUIVEURS = re.compile(r"\bCDR\b|\bLEVERAGE|\b[1-5]X\b|-[1-5]X\b|\bCEDEAR|\bYIELD(?:MAX|SHARES)|\bGRANITESHARES|\bDIREXION DAILY|\bDRN\b|\bINCOME SHARES\b|\bADRHEDGED\b|\bCDI\b", re.IGNORECASE)
_DERIVES = re.compile(r"\b(?:CALL|PUT|TURBO|WARRANTS?|BONUS|CAPPED|DISCOUNT|LEVERAGED?|FACTOR|KNOCK|MINI|OBLIG\w*|BOND|NOTES?|EMTN|OAT|TREASURY|CERTIFICAT\w*|BSA|DPS)\b|%")


# ======================================================================
# Ce que l'on sait d'un ticker
# ======================================================================
def _tables():
    """[(isin, ticker, nom)] des tables du projet : ETF courants, grandes valeurs."""
    return [(isin, *v) for t in (base_titres.ISIN_ETF, base_titres.ISIN_ACTIONS) for isin, v in t.items()]


def existe(ticker):
    """Vrai si la cotation est connue sans Internet (tables du projet, annuaire, base locale), encore cotée ou non."""
    return ticker in annuaire.cotations().index or ticker in {tk for _, tk, _ in _tables()} or ticker in base_titres.lire_titres().index


def remplace(ticker):
    """Vrai si ce ticker n'est plus celui du titre (société renommée, symbole changé) : à convertir."""
    return ticker in RENOMMES or retire(ticker)


def nom_du_titre(ticker):
    """Nom d'un ticker connu sans Internet, ou ""."""
    for _, tk, nom in _tables():
        if tk == ticker:
            return nom
    if ticker in annuaire.cotations().index:
        return annuaire.cotations().at[ticker, "nom"]
    titres = base_titres.lire_titres()
    return titres.at[ticker, "nom"] if ticker in titres.index else cryptos.nom(ticker)


def code_isin(ticker):
    """Code ISIN d'un ticker connu sans Internet, ou ""."""
    t = annuaire.cotations()
    return (t.at[ticker, "isin"] if ticker in t.index else "") or next((isin for isin, tk, _ in _tables() if tk == ticker), "")


def cotations_a_reunir(tickers):
    """{ticker: ticker à garder} quand un même titre figure sous deux tickers (Shopify acheté à Toronto, puis à New York) : même code
    ISIN, donc la même action. La cotation principale est gardée."""
    par_isin = {}
    for tk in tickers:
        par_isin.setdefault(code_isin(tk), []).append(tk)
    vers = {}
    for isin, membres in par_isin.items():
        if isin and len(membres) > 1:
            garde = next((tk for tk in annuaire.cotations_de(isin) if tk in membres), membres[0])
            vers |= {tk: garde for tk in membres if tk != garde}
    return vers


def un_choix(ticker, nom=""):
    """Un titre possible : ticker, nom, pays de la bourse, devise de cotation, et s'il n'est plus coté."""
    return {"ticker": ticker, "nom": nom or nom_du_titre(ticker) or ticker, "pays": places.pays(ticker), "devise": _devise(ticker), "radie": retire(ticker)}


def _taille(ticker):
    return int(annuaire.cotations().at[ticker, "taille"] or 0) if ticker in annuaire.cotations().index else 0


def _lointain(ticker):
    """Vrai pour une petite société d'une bourse où un épargnant français n'achète guère (« ALCATEL », à Istanbul)."""
    return places.suffixe(ticker) not in PLACES_PROBABLES and _taille(ticker) < 5


def _dans_la_devise(ticker, devise):
    """La cotation du même titre dans la devise écrite par le relevé : Shopify en dollars est SHOP à New York, pas SHOP.TO ; Shell en euros
    est à Amsterdam. Une ligne américaine cotée en euros à Francfort ou Milan garde New York, les euros du relevé seront convertis."""
    t = annuaire.cotations()
    if not devise or ticker not in t.index or not t.at[ticker, "isin"] or _devise(ticker) == devise:
        return ticker
    bourses = [".PA", ".AS", ".BR", ".LS", ".IR"] if devise == "EUR" else None
    return next((tk for tk in annuaire.cotations_de(t.at[ticker, "isin"]) if _devise(tk) == devise and not t.at[tk, "radie"] and not annuaire._marche_secondaire(tk, t.at[tk, "isin"])
                 and (places.suffixe(tk) in bourses if bourses else True)), ticker)


def retire(ticker):
    """Vrai si la cotation a été retirée de la bourse (rachat, changement de symbole)."""
    return ticker in annuaire.cotations().index and bool(annuaire.cotations().at[ticker, "radie"])


def _devise(ticker):
    if cryptos.est_une_crypto(ticker):
        return ticker.rsplit("-", 1)[1]
    from .devises import normaliser
    return normaliser(annuaire.devise(ticker))[0]


def _reponse(nature, statut, choix):
    """Résultat à partir d'une liste de choix (le premier est retenu)."""
    choix = choix[:MAX_CHOIX]
    premier = choix[0] if choix else {"ticker": "", "nom": ""}
    return {"nature": nature, "ticker": premier["ticker"], "nom": premier["nom"], "statut": statut if choix else "introuvable",
            "choix": choix if statut == "à vérifier" else []}


def _depuis_yahoo(resultats):
    """Résultats de la recherche Yahoo -> choix (symbole et nom seulement)."""
    return [un_choix(r["symbol"], r.get("longname") or r.get("shortname") or "") for r in resultats if r.get("symbol")]


def _demander(chercher, requete):
    try:
        return list(chercher(requete) or [])
    except Exception:
        return []


# ======================================================================
# Écritures particulières
# ======================================================================
def ecriture_yahoo(code):
    """Le symbole tel que Yahoo Finance l'écrit, pour une écriture d'un autre courtier ; None si le code n'a pas ces formes.
        « RCI.B.TO » -> RCI-B.TO (classe d'actions)      « BAC PRL », « BAC/PRL », « BAC.PR.L » -> BAC-PL (action de préférence)
        « REI.UN.TO », « REI.UN » -> REI-UN.TO (parts)   « OXY.WS », « OXY/WS » -> OXY-WT (bon de souscription)"""
    code = " ".join(str(code).strip().upper().split())
    m = re.fullmatch(r"([A-Z0-9]{1,6})[. ](?:PR[. ]?([A-Z])|([A-Z]{1,2}))\.(TO|V|CN|NE)", code)
    if m:
        return f"{m[1]}-{'P' + m[2] if m[2] else m[3]}.{m[4]}"
    m = re.fullmatch(r"([A-Z]{1,5})(?:[ ./\-]PR?[ .]?|\^)([A-Z])", code)
    if m and (re.search(r"PR|\^", code) or f"{m[1]}-P{m[2]}" in annuaire.cotations().index):
        return f"{m[1]}-P{m[2]}"
    m = re.fullmatch(r"([A-Z]{1,5})[ ./\-](?:WS|WT|W)[ .]?([A-Z])?", code)
    if m:
        return f"{m[1]}-WT{m[2] or ''}"
    m = re.fullmatch(r"([A-Z]{1,5})[ ./](UN|U)", code)
    if m:
        return next((tk for tk in (f"{m[1]}-UN.TO", f"{m[1]}-U.TO", f"{m[1]}-UN", f"{m[1]}-U") if tk in annuaire.cotations().index), f"{m[1]}-{m[2]}")
    m = re.fullmatch(r"([A-Z0-9]{1,8})[ ./]([A-Z])\.([A-Z]{1,3})", code)                    # « VOLV.B.ST », « NOVO B.CO »
    if m and "." + m[3] in places.PLACES_COTATION:
        return f"{m[1]}-{m[2]}.{m[3]}"
    return None


# ======================================================================
# Comparer des noms
# ======================================================================
def _mots(nom):
    return [m for m in annuaire._cle_nom(nom).split() if len(m) > 1]


def noms_compatibles(a, b):
    """Vrai si deux libellés peuvent désigner la même société : même premier mot significatif, ou la moitié des mots en commun, dont
    un au moins qui distingue (« GOSSAN RESOURCES » n'est pas « GOLDEN STAR RESOURCES »)."""
    a, b = _mots(a), _mots(b)
    if not a or not b:
        return False
    communs = [x for x in a if any(x == y or min(len(x), len(y)) >= 4 and (x.startswith(y) or y.startswith(x)) for y in b)]
    return a[0] == b[0] and (len(communs) > 1 or min(len(a), len(b)) == 1 or not annuaire.mot_courant(a[0])) \
        or len(communs) * 2 >= min(len(a), len(b)) and any(len(x) > 3 and not annuaire.mot_courant(x) for x in communs)


def noms_muets(a, b):
    """Vrai si l'un des deux libellés est trop abrégé pour contredire l'autre (« AM.C.C.40 UC.ETF C »)."""
    return any(not [m for m in _mots(x) if len(m) >= 4 and not m.isdigit()] for x in (a, b))


def _ressemblance(libelle, officiel):
    """4 : le même nom ; 3 : ce nom, coupé par le relevé (« COUNTRY GARDEN SERVICE ») ; entre 1 et 2 : des noms compatibles, selon la part
    des mots du libellé qui s'y trouvent ; 0 : un autre titre."""
    a, b = annuaire._cle_nom(libelle), annuaire._cle_nom(officiel)
    if annuaire._colle(a) == annuaire._colle(b) or annuaire._colle(annuaire._cle_large(a)) == annuaire._colle(annuaire._cle_large(b)) or cryptos.plat(libelle) == cryptos.plat(officiel):
        return 4
    if len(a) >= 8 and (b.startswith(a) or cryptos.plat(officiel).startswith(cryptos.plat(libelle))):
        return 3
    if not noms_compatibles(libelle, officiel):
        return 0
    return 1 + sum(m in b.split() for m in a.split()) / len(a.split())


def _designes(libelle, choix):
    """Les titres que le libellé du fichier désigne le mieux ; [] s'il n'en désigne aucun."""
    notes = [_ressemblance(libelle, c["nom"]) for c in choix]
    return [c for c, note in zip(choix, notes) if note and note == max(notes)]


def vague(libelle):
    """Vrai si un libellé ne nomme aucun titre : « Vente au comptant », « ACTIONS », « Euronext Paris », « Santé »."""
    mots = cryptos.plat(libelle).split()
    return all(m in _MOTS_VAGUES or m.isdigit() for m in mots) and (len(mots) < 2 or not annuaire.par_nom(libelle))


def _sans_doublon(choix):
    """Un choix par titre : deux cotations d'un même ISIN (ou d'une même société, sans ISIN) n'en font qu'un."""
    gardes, tickers = [], []
    t = annuaire.cotations()
    for c in [un_choix(RENOMMES[c["ticker"]]) if "." in c["ticker"] and c["ticker"] in RENOMMES else c for c in choix]:
        connus = [tk for tk in tickers if tk in t.index]
        if c["ticker"] in tickers:
            continue
        if c["ticker"] in t.index and any(_meme_titre(c["ticker"], tk) for tk in connus):
            continue
        gardes.append(c)
        tickers.append(c["ticker"])
    return gardes


def _meme_titre(a, b):
    """Deux cotations du même titre. L'action et son certificat (ADR) sont deux titres : un certificat vaut parfois plusieurs actions."""
    memes_symboles = a.rsplit(".", 1)[0] == b.rsplit(".", 1)[0] and "." in a and "." in b
    a, b = annuaire.cotations().loc[a], annuaire.cotations().loc[b]
    if a["isin"] and b["isin"]:
        return a["isin"] == b["isin"]
    if a["genre"] == b["genre"] == "E" and memes_symboles:                          # fonds européen coté sur plusieurs bourses, ISIN absent d'une ligne
        return noms_compatibles(a["nom"], b["nom"])
    return annuaire._cle_nom(a["nom"]) == annuaire._cle_nom(b["nom"]) and (not a["pays"] or not b["pays"] or a["pays"] == b["pays"])


# ======================================================================
# 1. Code ISIN
# ======================================================================
def _par_isin(isin, nom, chercher, en_ligne):
    from . import import_fichier as imp
    for code, ticker, titre in _tables():
        if code == isin:
            return _reponse("isin", "trouvé", [un_choix(ticker, titre)])
    if isin in ISIN_REMPLACES:
        return _reponse("isin", "trouvé", [un_choix(ISIN_REMPLACES[isin])])
    connus = annuaire.cotations_de(isin)
    titres = base_titres.lire_titres()
    base = [tk for tk in (titres.index[titres["isin"].str.upper() == isin] if len(titres) else []) if tk not in connus]
    if connus or base:
        t = annuaire.cotations()
        genre = t.at[connus[0], "genre"] if connus else "E" if re.search(r"\bETF|UCITS|\bETP|\bETC\b", str(titres.at[base[0], "nom"]).upper()) else "A"
        pays = t.at[connus[0], "pays"] if connus else ""
        meilleur = min(connus + base, key=lambda tk: annuaire.rang(tk, isin, pays, genre, t.at[tk, "radie"] if tk in t.index else ""))
        # connu seulement par la liste officielle de Francfort (ETF récent) : Yahoo donne la cotation de Paris
        if not connus and not imp._place_preferee(meilleur, isin):
            en_ligne_ = imp._meilleur_resultat(_demander(chercher, isin), isin)
            if en_ligne_ and imp._place_preferee(en_ligne_["symbol"], isin):
                return _reponse("isin", "trouvé", [un_choix(en_ligne_["symbol"], en_ligne_.get("longname") or nom_du_titre(meilleur))])
        return _reponse("isin", "trouvé", [un_choix(meilleur)])
    trouve = imp._meilleur_resultat(_demander(chercher, isin), isin)
    if trouve is None and en_ligne:
        from . import sources_secours
        trouve = imp._meilleur_resultat(sources_secours.identifier(isin), isin)
    if trouve:
        return {**_reponse("isin", "trouvé", _depuis_yahoo([trouve])), "en_ligne": not trouve.get("local")}
    # code inconnu partout : le libellé peut nommer une société connue (ancien ISIN), à confirmer par l'utilisateur
    proposes = [] if not nom or _DERIVES.search(nom.upper()) else _sans_doublon(_noms_exacts(nom))
    return _reponse("isin", "à vérifier", proposes)


# ======================================================================
# 2. Ticker avec sa place de cotation
# ======================================================================
def _par_ticker(ticker, nature, nom, chercher):
    """Ticker complet (« RIO.L », « 2222.SR »). S'il a été remplacé ou si rien ne le connaît, le titre actuel est cherché :
    ancien symbole (« ROG.SW »), code Reuters (« LVMH.PA »), autre écriture (« RCI.B.TO »)."""
    tel_quel = "tel quel" if nature == "ticker" else "converti"
    if ticker in RENOMMES:
        return _reponse(nature, "converti", [un_choix(RENOMMES[ticker])])
    if retire(ticker):
        t = annuaire.cotations()
        isin = t.at[ticker, "isin"]
        actives = [tk for tk in annuaire.cotations_de(isin) if not t.at[tk, "radie"]] if isin else []
        ici = [tk for tk in actives if places.suffixe(tk) == places.suffixe(ticker)]
        if ici or actives and not annuaire._marche_secondaire(actives[0], isin):              # même code ISIN, autre symbole (« DBXN.DE » -> XGLE.DE)
            return _reponse(nature, "converti", [un_choix((ici or actives)[0])])
        societe = _mieux([c for c in _noms_exacts(t.at[ticker, "nom"]) if not c["radie"]], seulement=True)
        if societe:                                                                       # même société, autre action : à confirmer
            return _reponse(nature, "à vérifier", societe + [un_choix(ticker)])
    if existe(ticker):
        return _reponse(nature, tel_quel, [un_choix(ticker)])
    racine, _, suffixe = ticker.rpartition(".")
    if racine:
        jumelle = f"{racine}.{JUMELLES.get(suffixe)}"                             # « 035720.KQ » : Kakao a quitté le KOSDAQ pour la bourse principale
        if racine[:1].isdigit() and existe(jumelle):
            return _reponse(nature, "converti", [un_choix(jumelle)])
        autre = ecriture_yahoo(ticker)
        if autre and existe(autre):
            return _reponse(nature, "converti", [un_choix(autre)])
        if len(racine) >= 3 and not racine.isdigit():                             # « LVMH.PA » : le nom de la société au lieu de son symbole
            ici = [c for c in _sans_doublon(_noms_exacts(racine) + _noms_commencant(racine)) if places.suffixe(c["ticker"]) == places.suffixe(ticker)]
            if len(ici) == 1:
                return _reponse(nature, "converti", ici)
    resultats = _demander(chercher, ticker)
    exact = [r for r in resultats if str(r.get("symbol", "")).upper() == ticker]
    if exact:
        return _reponse(nature, tel_quel, _depuis_yahoo(exact[:1]))
    if resultats:                                                # Yahoo répond, mais ne connaît pas ce ticker
        return _reponse(nature, "à vérifier", _depuis_yahoo(resultats))
    return _reponse(nature, tel_quel, [un_choix(ticker, nom)])                     # cotation trop récente pour l'annuaire, hors connexion


# ======================================================================
# 3. Symbole sans place de cotation
# ======================================================================
def _par_symbole(symbole, nom, devise, connus, chercher, place=None):
    """« MC », « AC », « BP », « 700 » : tous les titres cotés sous ce symbole, puis la société qui porte ce nom."""
    probable = {s: i for i, s in enumerate(PLACES_PROBABLES)}
    t = annuaire.cotations()
    prefere = {tk for _, tk, _ in _tables()} | set(connus)
    tickers = [tk for groupe in annuaire.par_symbole(symbole) for tk in groupe]
    tickers += [tk for tk in [*prefere, *base_titres.lire_titres().index] if tk not in t.index and tk.rsplit(".", 1)[0] == symbole]
    tickers = [RENOMMES[tk] if tk in RENOMMES and "." in tk else tk for tk in tickers]                 # « ROG » : ROG.SW est devenu ROP.SW
    if symbole in RENOMMES:
        tickers.append(RENOMMES[symbole])

    def ordre(tk):
        f = t.loc[tk] if tk in t.index else {"isin": "", "pays": "", "genre": "A", "radie": ""}
        suffixe = places.suffixe(tk)
        return (bool(devise) and _devise(tk) != devise, tk not in prefere, bool(f["radie"]), suffixe not in probable,
                suffixe != annuaire.places_d_origine(f["isin"], f["pays"], f["genre"])[0], probable.get(suffixe, 99), len(tk), tk)

    connu = any(tk in prefere for tk in tickers)

    def serieux(c):
        """Vrai si l'épargnant peut avoir voulu dire ce titre : zone euro et New York ; ailleurs, une société cotée dans son pays, grande si la
        bourse est lointaine. Ni produit dérivé, ni titre retiré de la cote (sauf une société connue de la zone euro : EDF)."""
        tk = c["ticker"]
        if tk in prefere or tk in remplacants or cryptos.est_une_crypto(tk) or tk not in t.index:
            return True
        suffixe, taille, pays = places.suffixe(tk), int(t.at[tk, "taille"] or 3), t.at[tk, "pays"]
        if tk != symbole and re.fullmatch(r"[A-Z]{4}[FY]", tk) or _suiveur(c) or annuaire._marche_secondaire(tk, t.at[tk, "isin"]) or c["radie"] and (suffixe not in [*ZONE_EURO_ET_NEW_YORK, ".TO"] or taille < (4 if suffixe or connu else 1)):
            return False
        suffixes = {suffixe} | {places.suffixe(x) for x in tickers if x in t.index and t.at[tk, "isin"] and t.at[x, "isin"] == t.at[tk, "isin"]}                 # BAM : à Toronto et à New York
        chez_elle = not pays or pays == c["pays"] or pays == "Chine" and c["pays"] == "Hong Kong"
        return bool(suffixes & set(ZONE_EURO_ET_NEW_YORK)) or suffixe in probable and taille >= 4 or chez_elle and taille >= (3 if suffixe in probable else 5)

    def affichage(c):
        """Ordre des titres proposés : ceux du projet, les cryptoactifs, la zone euro et New York, puis les plus grandes sociétés."""
        suffixe = places.suffixe(c["ticker"])
        geante = _taille(c["ticker"]) >= 6 and c["ticker"].rsplit(".", 1)[0] != symbole                       # trouvée par son nom : « TOYOTA »
        return (bool(c["radie"]) and suffixe not in PLACES_PROBABLES[:7], c["ticker"] not in prefere, not cryptos.est_une_crypto(c["ticker"]), not geante, probable[suffixe] if suffixe in ZONE_EURO_ET_NEW_YORK else 50, -_taille(c["ticker"]),
                not re.search(r"-B(?:\.|$)", c["ticker"]))

    actuels = {tk: _actuel(un_choix(tk)) for tk in sorted(dict.fromkeys(tickers), key=ordre)}
    remplacants = {c["ticker"] for tk, c in actuels.items() if c["ticker"] != tk and places.suffixe(tk) in ZONE_EURO_ET_NEW_YORK}
    choix = _sans_doublon(list(actuels.values()))
    choix = [_cotation_principale(c, devise) if annuaire._cle_nom(c["nom"]).split()[:1] == [symbole] else c for c in choix]        # « LVMH », « AXA » : c'est le nom
    noms = [] if symbole.isdigit() or len(symbole) < 3 else _noms_exacts(symbole)                          # « SEB » : aussi le nom d'une autre société
    if len(symbole) >= 4 and noms and noms[0]["ticker"] not in prefere and not any(serieux(c) and annuaire._cle_nom(c["nom"]).split()[:1] == [symbole] for c in choix):
        noms = _homonymes(symbole, annuaire._cle_nom(symbole), noms)[0]                                   # « MERCK » : Darmstadt, New York ou Jakarta
    if symbole in SURNOMS:
        noms.insert(0, un_choix(SURNOMS[symbole]))
        prefere.add(SURNOMS[symbole])
    if not noms and len(symbole) >= 3 and not any(c["ticker"] in prefere for c in choix):                          # « LVMH » : le début d'un nom
        noms = _du_projet(symbole, debut=True)
    choix = _sans_doublon(choix + noms)
    if symbole in cryptos.NOMS:
        choix.append(un_choix(cryptos.ticker(symbole, devise or "EUR"), cryptos.NOMS[symbole]))
    designes, contredit = _designes(nom, choix) if nom else [], False                # le libellé du fichier départage
    if nom and not designes and (symbole.isdigit() and _noms_exacts(nom) or not any(noms_muets(nom, c["nom"]) for c in choix)):
        par_nom = _par_nom(nom, devise, lambda q: [])                               # code propre au courtier, ou titre d'une bourse lointaine : le libellé seul
        sans_rival = symbole.isdigit() or not any(serieux(c) for c in choix)
        if par_nom["statut"] == "trouvé" and (not choix or sans_rival and (len(_mots(nom)) > 1 or _ressemblance(nom, par_nom["nom"]) == 4) or par_nom["ticker"] in [c["ticker"] for c in choix]):
            return {**par_nom, "nature": "court"}
        contredit = True                                                            # le code dit une chose, le libellé une autre : à l'utilisateur de dire
        choix = _sans_doublon(choix + (par_nom["choix"] or [un_choix(par_nom["ticker"], par_nom["nom"])] * bool(par_nom["ticker"])))
    choix = designes or choix
    noms = [c for c in noms if c in choix]
    if devise:
        choix = [c for c in choix if c["devise"] == devise] or choix
    choix = _sur_la_place(choix, place)
    if designes and len(choix) == 1:                                                # le code et le libellé disent la même chose
        return _reponse("court", "trouvé", choix)
    if choix:
        if designes:                                                                # plusieurs titres de ce nom : l'action et son certificat, deux bourses
            retenus = _mieux([c for c in choix if not c["radie"]] or choix)
        else:
            retenus = [c for c in choix if serieux(c)] or [c for c in choix if places.suffixe(c["ticker"]) in ZONE_EURO_ET_NEW_YORK and not c["radie"]]
        if len(retenus) == 1 and not designes and retenus[0]["ticker"] not in prefere:                              # « SEEK » : un symbole de New York, mais le nom d'une société bien plus grande
            retenus += [c for c in noms if c not in retenus and not c["radie"] and _taille(c["ticker"]) >= max(3, _taille(retenus[0]["ticker"]) - 1)]
        retenus = sorted(retenus, key=affichage)
        choix = [c for c in choix if c in retenus or places.suffixe(c["ticker"]) not in annuaire.SECONDAIRES] or choix
        certain = not contredit and (len(retenus) == 1 or not retenus and len(choix) == 1 and places.suffixe(choix[0]["ticker"]) not in annuaire.SECONDAIRES
                                     and (nom or symbole.isdigit() or not _noms_commencant(symbole)))               # « LG » : un symbole de Toronto, ou LG Electronics ?
        premier = (retenus or choix)[0]
        if retenus and not contredit and premier["ticker"] in prefere and _taille(premier["ticker"]) >= 6 and all(_taille(c["ticker"]) < 4 for c in retenus[1:]):
            retenus, certain = retenus[:1], True                                    # « META » : le géant, pas un fonds de Milan ni une petite société de Stockholm
        if certain and nom and not designes and not noms_muets(nom, premier["nom"]):
            certain = False
        if not retenus and noms and not contredit:                                  # rien de probable sous ce symbole, mais une société porte ce nom (Essity)
            anciens = [c for c in choix if c["radie"] and places.suffixe(c["ticker"]) in ZONE_EURO_ET_NEW_YORK and c not in noms]                     # mais une autre l'a porté
            noms = _affiner(noms, symbole, devise) + anciens
            return _reponse("court", "trouvé" if len(noms) == 1 else "à vérifier", noms)
        if not retenus and not certain and not symbole.isdigit():
            choix = _sans_doublon(_mieux([un_choix(r["symbol"]) for r in annuaire.suggerer(symbole, 4)]) + choix)
        autres = [c for c in choix if c not in retenus and (not retenus or _taille(c["ticker"]) >= 4 and not _suiveur(c) and not c["radie"]
                                                                     and t.at[c["ticker"], "pays"] in ("", c["pays"]))]                # les plus grandes des autres bourses
        return _reponse("court", "trouvé" if certain else "à vérifier", retenus + autres)
    if symbole in SURNOMS:
        return _reponse("court", "trouvé", [un_choix(SURNOMS[symbole])])
    debut = [] if symbole.isdigit() or len(symbole) < 4 else _affiner(_noms_commencant(symbole), symbole, devise)          # « XILAM » : Xilam Animation
    debut = [c for c in debut if not nom or _ressemblance(nom, c["nom"]) or noms_muets(nom, c["nom"])]
    if len(debut) == 1:
        return _reponse("court", "trouvé", debut)
    resultats = _demander(chercher, symbole)
    exacts = [r for r in resultats if str(r.get("symbol", "")).upper().rsplit(".", 1)[0] == symbole]
    from . import import_fichier as imp
    meilleur = imp._meilleur_resultat(exacts or resultats)
    if meilleur:
        autres = [r for r in exacts or resultats if r is not meilleur]
        seul = bool(exacts) and all(noms_compatibles(_nom_yahoo(meilleur), _nom_yahoo(r)) for r in autres)
        if nom and _nom_yahoo(meilleur) and not _ressemblance(nom, _nom_yahoo(meilleur)) and not noms_muets(nom, _nom_yahoo(meilleur)):
            seul = False
        return {**_reponse("court", "trouvé" if seul else "à vérifier", _depuis_yahoo([meilleur] + autres)), "en_ligne": not meilleur.get("local")}
    return _reponse("court", "à vérifier", debut or _sans_doublon(_mieux([un_choix(r["symbol"]) for r in annuaire.suggerer(symbole, MAX_CHOIX)])))


def _actuel(choix):
    """Symbole remplacé sur la même bourse, même code ISIN : « STM.PA » -> STMPA.PA."""
    t, tk = annuaire.cotations(), choix["ticker"]
    if not choix["radie"] or not t.at[tk, "isin"]:
        return choix
    return next((un_choix(x) for x in annuaire.cotations_de(t.at[tk, "isin"]) if places.suffixe(x) == places.suffixe(tk) and not t.at[x, "radie"]), choix)


def _cotation_principale(choix, devise=""):
    """La cotation principale du même titre (LVMH à Milan -> LVMH à Paris), sauf si le fichier est écrit dans la devise de l'autre."""
    t = annuaire.cotations()
    if choix["ticker"] not in t.index or not t.at[choix["ticker"], "isin"] or choix["radie"] or choix["ticker"] in {*RENOMMES.values(), *SURNOMS.values()}:
        return choix
    principale = un_choix(annuaire.cotations_de(t.at[choix["ticker"], "isin"])[0])
    projet = next((un_choix(tk, nom) for isin, tk, nom in _tables() if isin == t.at[choix["ticker"], "isin"]), principale)
    return choix if devise and projet["devise"] != devise else projet


def _nom_yahoo(resultat):
    return resultat.get("longname") or resultat.get("shortname") or ""


# ======================================================================
# 4. Nom de société ou de fonds
# ======================================================================
def _du_projet(nom, debut=False):
    """Titres des tables du projet dont le nom contient tous ces mots (ou commence par eux)."""
    mots = annuaire._cle_nom(nom).split()
    if not mots:
        return []
    cles = [(tk, titre, annuaire._cle_nom(titre)) for _, tk, titre in _tables()]
    if debut:
        return _sans_doublon([un_choix(tk, titre) for tk, titre, cle in cles if (cle + " ").startswith(" ".join(mots) + " ")])
    return _sans_doublon([un_choix(tk, titre) for tk, titre, cle in cles if set(mots) <= set(cle.split())])


def _noms_exacts(nom):
    """Titres qui portent exactement ce nom, accents, espaces, ponctuation et forme juridique mis à part."""
    cle = annuaire._colle(annuaire._cle_nom(nom))
    if len(cle) < 2:
        return []
    choix = [un_choix(tk, titre) for _, tk, titre in _tables() if annuaire._colle(annuaire._cle_nom(titre)) == cle]
    choix += [un_choix(r["symbol"]) for r in annuaire.par_nom(nom) if not (r["radie"] and choix)]
    titres = base_titres.lire_titres()
    if not choix and len(titres):                                                    # ETF récents des listes officielles d'Euronext et de Francfort
        for tk in titres.index[titres["nom"].map(annuaire._cle_nom).map(annuaire._colle) == cle]:
            choix.append(un_choix(next(iter(annuaire.cotations_de(titres.at[tk, "isin"])), tk)))                  # la cotation principale du même titre
    return _sans_doublon(_mieux(choix))


def _suiveur(choix):
    """Vrai pour un produit qui suit une action étrangère : CDR de Toronto, CEDEAR de Buenos Aires, BDR de São Paulo, fonds à effet de levier."""
    if "." not in choix["ticker"]:                                                  # New York : le symbole est le sien (SPXS), pas celui d'une autre société
        return False
    if re.fullmatch(r"[A-Z0-9]{4}3[1-59]\.SA", choix["ticker"]):                      # « AAPL34.SA » : certificat brésilien
        return True
    isin = annuaire.cotations().at[choix["ticker"], "isin"] if choix["ticker"] in annuaire.cotations().index else ""
    etranger = choix["ticker"].endswith((".BA", ".SA")) and annuaire.cotations()["pays"].get(choix["ticker"]) not in (None, "", choix["pays"])
    return etranger or bool(_SUIVEURS.search(choix["nom"])) or isin.startswith("ARDEUT") or isin.startswith("BR") and "BDR" in isin


def _mieux(choix, seulement=False):
    """Sans les produits dérivés ni les marchés secondaires, dès qu'un autre titre est possible (toujours, si seulement)."""
    t = annuaire.cotations()
    directs = [c for c in choix if not _suiveur(c) and not _SUIVEURS.search(c["nom"]) and not annuaire._marche_secondaire(c["ticker"], t.at[c["ticker"], "isin"] if c["ticker"] in t.index else "")]
    return directs if seulement else directs or choix


def _noms_commencant(nom):
    """Titres dont le nom commence par ces mots (« Samsung », « LVMH ») : ceux du projet, puis ceux de l'annuaire."""
    cle = annuaire._cle_nom(nom)
    trouves = annuaire.suggerer(nom, MAX_CHOIX)
    trouves = [r for r in trouves if (annuaire._cle_nom(r["longname"]) + " ").startswith(cle + " ")] or \
        [r for r in trouves if len(cle) >= 5 and r["taille"] >= 5 and annuaire._cle_nom(r["longname"]).startswith(cle)]                                    # « EXXON » : Exxonmobil
    monde = [un_choix(x["symbol"]) for r in trouves for x in ([y for y in annuaire.par_nom(r["longname"]) if y["taille"] == r["taille"]] or [r])]              # toutes les classes d'actions
    projet = _du_projet(nom, debut=True) or (_du_projet(nom) if monde and " " in cle else [])              # « MSCI World » : les fonds courants d'abord
    return _sans_doublon(_mieux(projet + monde))


def _affiner(choix, texte, devise, classe=""):
    """Garde, parmi des titres de même nom, celui que le libellé précise : certificat (« ADR »), classe d'actions (« CLASS B »), devise."""
    t = annuaire.cotations()
    if re.search(r"\b(?:ADR|ADS|GDR|DEPOSITARY)\b", texte):                            # « TOYOTA MOTOR CORP ADR » : le certificat de New York
        lignes = [tk for tk in annuaire._par_nom()[0].get(annuaire._cle_nom(texte), []) if t.at[tk, "isin"][:2] == "US" and places.suffixe(tk) in ("", ".IL")]
        choix = _sans_doublon([un_choix(tk) for tk in sorted(lignes, key=lambda tk: annuaire.rang(tk, "US", "", "A", t.at[tk, "radie"]))[:1]]) or choix
    m = re.search(r"\b(?:CL(?:ASS)?|SER(?:IE)?S?|ACT(?:IONS?)?)[. ]+([A-C])\b", texte)
    classe = classe or (m[1] if m else "")
    if classe and len(choix) > 1:
        ecrite = {c["ticker"]: (re.search(r"-([A-C])(?:\.|$)", c["ticker"]) or re.search(r"(?:CLASS |\()([A-C])\b", c["nom"].upper()) or [None, ""])[1] for c in choix}
        choix = [c for c in choix if ecrite[c["ticker"]] == classe] or [c for c in choix if not ecrite[c["ticker"]]] or choix
    choix = sorted(choix, key=lambda c: -int(bool(re.search(r"-B(?:\.|$)", c["ticker"]))))                     # à défaut, la classe B, la plus échangée
    choix = _sans_doublon([un_choix(tk) if tk != c["ticker"] else c for c in choix for tk in [_dans_la_devise(c["ticker"], devise)]])
    if devise == "USD" and choix and all(c["devise"] != devise for c in choix):                                # « ALIBABA » en dollars : l'action de Hong Kong, ou son certificat
        return _sans_doublon([un_choix(tk) for tk in dict.fromkeys(annuaire.certificat_de_new_york(c["ticker"]) for c in choix) if tk] + choix)
    return [c for c in choix if c["devise"] == devise] or choix if devise else choix


def _abrege(libelle, officiel):
    """Vrai si le libellé n'est que le nom officiel abrégé mot à mot : « HERMES INTL », « VEOLIA ENVIRON. »."""
    a, b = annuaire._cle_nom(libelle).split(), annuaire._cle_nom(officiel).split()
    if len(a) < 2 or len(a) > len(b) or a[0] != b[0]:
        return False

    def abreviation(court, long):
        lettres = iter(long)
        return court[0] == long[0] and len(court) >= 3 and all(c in lettres for c in court)
    return all(x == y or abreviation(x, y) or i == len(a) - 1 and y.startswith(x) for i, (x, y) in enumerate(zip(a, b)) if i)            # dernier mot parfois coupé


def _homonymes(texte, cle, exacts):
    """(titres, sûr) : complète les titres trouvés par les autres sociétés qu'un nom écrit seul peut désigner : « SOFTBANK » (SoftBank Corp.,
    mais aussi SoftBank Group), « MICRON » (Micron Solutions, minuscule, ou Micron Technology), « MERCK » (Darmstadt, New York, Jakarta).
    Forme juridique écrite (« SoftBank Corp. ») : rien, si c'est une forme du pays du titre trouvé."""
    t = annuaire.cotations()
    premier = exacts[0]["ticker"]
    pays = t.at[premier, "pays"] if premier in t.index and t.at[premier, "pays"] else places.pays(premier)
    formes = [_PAYS_DES_FORMES[m] for m in re.sub(r"[.]", "", texte.upper()).split() if m in _PAYS_DES_FORMES]
    d_ailleurs = any(pays not in f for f in formes)
    if re.sub(r"[^A-Z0-9]", "", texte.upper()) != annuaire._colle(cle) and not d_ailleurs:
        return exacts, True
    lointain = " " not in cle and _lointain(premier)
    peu_connu = d_ailleurs or lointain or premier not in t.index or not t.at[premier, "isin"] or annuaire._marche_secondaire(premier, t.at[premier, "isin"])           # « INFINEON », à Budapest
    memes = [un_choix(r["symbol"]) for r in annuaire.par_nom(texte, large=True) if not r["radie"]]
    memes = [c for c in memes if places.pays(c["ticker"]) == places.pays(premier) or _taille(c["ticker"]) > _taille(premier) or places.suffixe(c["ticker"]) in PLACES_PROBABLES and _taille(c["ticker"]) >= _taille(premier) - 1]
    if " " in cle:                                                                  # « NB PRIVATE EQUITY PART », nom coupé d'une bourse régionale
        longs = [un_choix(r["symbol"]) for r in annuaire.commencant_par(texte)] if peu_connu else []
        longs = longs or [un_choix(r["symbol"]) for r in annuaire.suggerer(texte)] if peu_connu else []               # « AHOLD DELHAIZE » : Koninklijke Ahold Delhaize
    else:
        longs = [c for c in _noms_commencant(texte) if peu_connu or not annuaire.par_nom(texte) or _taille(c["ticker"]) >= _taille(premier) + 2]
        longs = longs or [un_choix(r["symbol"]) for r in annuaire.suggerer(texte)] if peu_connu else longs                      # « LUFTHANSA » : Deutsche Lufthansa
    autres = [c for c in _mieux(longs, seulement=True) + _mieux(memes, seulement=True) if c["ticker"] != premier and not re.fullmatch(r"[A-Z]{4}[FY]", c["ticker"])]
    if peu_connu and autres:
        return _sans_doublon(autres + (_mieux(exacts, seulement=True) if lointain else [])), True
    return _sans_doublon(sorted(exacts + autres, key=lambda c: c["ticker"] not in {e["ticker"] for e in exacts} and _taille(c["ticker"]) <= _taille(premier))), not peu_connu or " " in cle and premier in t.index and bool(t.at[premier, "isin"])


def _plus_probables(choix, texte):
    """Parmi des sociétés homonymes : celle dont le nom complet est écrit à l'identique (« SIEMENS LIMITED », la filiale indienne), sinon
    celles des bourses où un épargnant français achète (« SIEMENS AG » : Francfort), sinon toutes."""
    identiques = [c for c in choix if cryptos.plat(c["nom"]).split() == cryptos.plat(texte).split()]
    if len(identiques) == 1:
        return identiques
    probables = [c for c in choix if places.suffixe(c["ticker"]) in PLACES_PROBABLES and not c["radie"]]
    return probables or sorted(choix, key=lambda c: -_taille(c["ticker"]))


def _parts(texte):
    """« capitalisation », « distribution » ou "" : la part d'un fonds que le libellé précise (« (C) », « Acc », « 1D », « Dist »)."""
    haut = texte.upper()
    if re.search(r"\b(?:DIST\w*|DIS|1D|2D)\b|\(D\)|\bETF D\b|-D$|\bD-(?:EUR|USD|GBP|CHF)\b", haut):
        return "distribution"
    return "capitalisation" if re.search(r"\b(?:ACC\w*|CAPI?|CAPITALI\w*|1C|2C)\b|\(C\)|\bETF C\b|-C$|\bC-(?:EUR|USD|GBP|CHF)\b", haut) else ""


def _monnaies_de_part(nom):
    """Monnaies de la part d'un fonds (« UCITS ETF USD (Acc) », « EUR Hedged »), sans celle de ses obligations (« Vanguard USD Corporate Bond »)."""
    ecrites = re.findall(r"\b(?:EUR|USD|GBP|CHF)\b", nom.upper())
    obligations = "" if re.search(r"[$€£]", nom) else annuaire.monnaie_des_obligations(nom).replace("EURO", "EUR")
    if obligations in ecrites:
        ecrites.remove(obligations)
    return set(ecrites)


def _par_fonds(texte, devise, place):
    """Fonds et ETF qui portent ce nom, aux mots près qui ne distinguent rien (« UCITS ETF », devise, part). Un épargnant français
    détient la cotation en euros quand elle existe. Vide si seule une bourse lointaine le connaît sous ce nom."""
    projet = {isin: (tk, titre) for isin, tk, titre in _tables()}
    choix = [un_choix(tk, titre) for tk, titre in projet.values() if annuaire.cle_fonds(titre) == annuaire.cle_fonds(texte)]
    choix += [un_choix(*projet.get(r["isin"], (r["symbol"], ""))) for r in annuaire.par_fonds(texte) if places.suffixe(r["symbol"]) in ("", place, *annuaire.PLACES_DES_FONDS)]
    choix = _sur_la_place(_sans_doublon(choix), place)
    cle = annuaire._cle_nom(texte)                                                 # au mot près : le bon fonds, la bonne part
    identiques = [c for c in choix if annuaire._cle_nom(c["nom"]) == cle] or [un_choix(tk) for tk in annuaire._par_nom()[0].get(cle, []) if not retire(tk)]
    if identiques:
        precis = [c for c in choix if any(c["ticker"] == i["ticker"] or _meme_titre(c["ticker"], i["ticker"]) for i in identiques if c["ticker"] in annuaire.cotations().index)]
        if precis and _parts(texte):
            choix = precis
        elif not any(c["ticker"] in {tk for tk, _ in projet.values()} for c in choix):                     # part non précisée : au choix, le nom identique en premier
            choix = _sans_doublon((precis or _mieux(identiques)) + choix) if precis else _sans_doublon(choix + _mieux(identiques))
    choix = _avec_les_europeens(choix, texte)
    part, monnaie = _parts(texte), _monnaies_de_part(texte)
    if part:
        choix = [c for c in choix if _parts(c["nom"]) == part] or [c for c in choix if not _parts(c["nom"])] or choix
    if monnaie:                                                                   # « … UCITS ETF USD (Acc) » : la part, pas la devise de cotation
        choix = [c for c in choix if monnaie & _monnaies_de_part(c["nom"])] or choix
    t, europeen = annuaire.cotations(), re.search(r"\bUCITS\b|\bUC\b", texte.upper())
    de_new_york = lambda c: c["ticker"] in t.index and "." not in c["ticker"] and t.at[c["ticker"], "isin"][:2] in ("US", "")
    americains = [] if europeen else [c for c in identiques if de_new_york(c)]     # « ARK Innovation ETF » : mot pour mot, c'est aussi un fonds de New York
    if americains and devise == "USD":
        return _sans_doublon(americains)
    if europeen:                                                                  # « Vanguard S&P 500 UCITS ETF » en dollars n'est jamais VOO, son cousin américain
        choix = [c for c in choix if not de_new_york(c)]
    if devise not in ("", "EUR"):
        choix = _sans_doublon([un_choix(tk) if tk != c["ticker"] else c for c in choix for tk in [_dans_la_devise(c["ticker"], devise)]])
    retenus = [c for c in choix if c["devise"] == (devise or "EUR")] or choix
    if devise:
        return retenus
    # le nom écrit est, mot pour mot, celui d'un autre fonds (de New York, ou d'une part non cotée en euros) : les deux sont proposés
    en_europe = lambda c: places.suffixe(c["ticker"]) in ("", *annuaire.PLACES_DES_FONDS)
    return _sans_doublon(retenus + americains + [c for c in identiques if en_europe(c) and not de_new_york(c) and not any(_meme_titre(c["ticker"], x["ticker"]) for x in retenus if x["ticker"] in t.index)])


def _avec_les_europeens(choix, texte):
    """Fonds connu à New York seulement (« VANGUARD FTSE EMERGING » : VWO) : s'y ajoutent les fonds européens dont le nom commence ainsi."""
    t = annuaire.cotations()
    if not choix or any("." in c["ticker"] or c["ticker"] not in t.index or t.at[c["ticker"], "genre"] != "E" for c in choix):
        return choix
    europeens = [un_choix(r["symbol"]) for r in annuaire.commencant_par(texte) if places.suffixe(r["symbol"]) in annuaire.PLACES_DES_FONDS]
    return _sans_doublon(europeens + choix)


def _sur_la_place(choix, place):
    """Les titres cotés sur la bourse écrite dans le fichier (« Euronext Paris »), s'il y en a."""
    t = annuaire.cotations()

    def present(c):
        isin = t.at[c["ticker"], "isin"] if c["ticker"] in t.index else ""
        return places.suffixe(c["ticker"]) == place or any(places.suffixe(tk) == place for tk in annuaire.cotations_de(isin))
    return [c for c in choix if present(c)] or choix if place is not None else choix


def _par_nom(nom, devise, chercher, place=None):
    texte = " ".join(str(nom).split())
    cle, haut = annuaire._cle_nom(texte), texte.upper()
    if not cle:
        return _reponse("nom", "introuvable", [])
    if cle in SUCCESSEURS:
        return _reponse("nom", "à vérifier", [un_choix(tk) for tk in SUCCESSEURS[cle]])
    prefere = {tk for _, tk, _ in _tables()}
    from .classement import MOTIF_ETF
    t = annuaire.cotations()
    if MOTIF_ETF.search(texte) and not any(c["ticker"] in t.index and t.at[c["ticker"], "genre"] == "A" for c in _noms_exacts(texte)):              # « Amundi », « Invesco » : des sociétés aussi
        fonds = _par_fonds(texte, devise, place)
        if fonds:
            contraire = {_parts(texte), _parts(fonds[0]["nom"])} == {"capitalisation", "distribution"}                 # la seule part connue n'est pas celle du libellé
            freres = [] if re.search(r"\b(?:ETF|UCITS)\b", haut) or fonds[0]["ticker"] in prefere else [un_choix(r["symbol"]) for r in annuaire.commencant_par(texte)]
            if len(freres) >= 4:                                                   # « UBS (Lux) Fund Solutions » : la société de tous ces fonds
                fonds = _sans_doublon(fonds + freres)
            return _reponse("nom", "trouvé" if len(fonds) == 1 and not contraire else "à vérifier", fonds)
    exacts = _affiner(_sur_la_place(_noms_exacts(texte), place), haut, devise)
    certificat = re.search(r"\b(?:ADR|ADS|GDR|DEPOSITARY|CDR|CEDEAR|BDR)\b", haut)
    if exacts and certificat and not any(annuaire.cotations().at[c["ticker"], "isin"][:2] == "US" for c in exacts if c["ticker"] in annuaire.cotations().index):
        return _reponse("nom", "à vérifier", exacts)                              # le certificat n'est pas connu : il ne vaut pas forcément une action
    classe = re.fullmatch(r"(.*\w{4,}) ([ABC])", cle)                                 # « NOVO NORDISK A/S B », « INVESTOR AB B »
    if not exacts and classe:
        exacts = _affiner(_noms_exacts(classe[1]), haut, devise, classe[2])
    if SURNOMS.get(cle):
        exacts = _sans_doublon([un_choix(SURNOMS[cle])] + exacts)
    if exacts:
        projet = [] if exacts[0]["ticker"] in prefere else _du_projet(texte, debut=True)       # « iShares Core MSCI World » : le fonds courant avant son homonyme
        societe = exacts[0]["ticker"] in t.index and t.at[exacts[0]["ticker"], "genre"] == "A"                   # « Invesco » : la société avant ses fonds
        exacts = _affiner(_sans_doublon(exacts + projet if societe else projet + exacts), haut, devise) if projet else exacts
        if cle in SURNOMS:                                                         # « GOOGLE INC CLASS C » : la classe écrite
            exacts = exacts[:1] if not re.search(r"\bCL(?:ASS)?[. ]+[A-C]\b", haut) else _affiner(_noms_exacts(annuaire.fiche(exacts[0]["ticker"])["nom"]) or exacts, haut, devise)[:1]
        elif len(exacts) > 1:
            exacts = _plus_probables(exacts, haut)
        sur = True
        if cle not in SURNOMS and exacts[0]["ticker"] not in prefere:
            exacts, sur = _homonymes(texte, cle, _avec_les_europeens(exacts, texte))
        sur = sur or place is not None or devise == exacts[0]["devise"] and devise not in ("EUR", "USD")          # la bourse ou la devise du fichier le confirme
        if not (cle in SURNOMS or exacts[0]["ticker"] in prefere or _ressemblance(texte, exacts[0]["nom"])):       # société renommée : le nom actuel est montré
            sur = False
        return _reponse("nom", "trouvé" if len(exacts) == 1 and sur else "à vérifier", exacts)
    if " " not in cle and len(cle) >= 5:                                           # « HDFCBANK », « TATAMOTORS » : symbole long (Bombay)
        symboles = _sans_doublon([un_choix(annuaire._principale(groupe)) for groupe in annuaire.par_symbole(cle)])
        if len(symboles) == 1:
            return _reponse("nom", "trouvé", symboles)
    debut = _noms_commencant(texte)
    if " " in cle and len(cle) >= 10 and not _mieux(debut, seulement=True):         # libellé coupé par le relevé : « COUNTRY GARDEN SERVICE »
        debut = _mieux([un_choix(r["symbol"]) for r in annuaire.commencant_par(texte)], seulement=True) or debut
    debut = _affiner(_sur_la_place(_sans_doublon(debut), place), haut, devise)
    if debut:                                                                     # la fin du nom d'un fonds est souvent ce qui le distingue : jamais sûr
        fonds = MOTIF_ETF.search(texte) or any(c["ticker"] in t.index and t.at[c["ticker"], "genre"] == "E" for c in debut)
        if fonds:                                                                 # un épargnant français achète le fonds européen
            debut.sort(key=lambda c: places.suffixe(c["ticker"]) not in annuaire.PLACES_DES_FONDS)
        return _reponse("nom", "trouvé" if len(debut) == 1 and not fonds and (" " in cle or not _lointain(debut[0]["ticker"])) else "à vérifier", debut)
    mots = cle.split()
    amundi = _par_fonds(re.sub(r"\bLYXOR\b", "AMUNDI", haut), devise, place) if "LYXOR" in mots else []                # marque devenue Amundi : « LYXOR PEA MSCI EMERGING MARKETS »
    if amundi:
        return _reponse("nom", "à vérifier", amundi)
    # libellé plus long que le nom de la société : « LVMH MOET HENNESSY VUITTON ACT PORT »
    if not _DERIVES.search(haut):
        for n in range(len(mots) - 1, 0, -1):
            tete = " ".join(mots[:n])
            if len(tete) < 4 or tete.isdigit():
                break
            proposes = _noms_exacts(tete) or (_noms_commencant(tete) if n > 1 else _du_projet(tete, debut=True))
            if SURNOMS.get(tete):
                proposes = _sans_doublon([un_choix(SURNOMS[tete])] + proposes)
            if proposes:
                proposes = _affiner(proposes, haut, devise)
                return _reponse("nom", "trouvé" if len(proposes) == 1 and _abrege(texte, proposes[0]["nom"]) else "à vérifier", proposes)
    bruts = _demander(chercher, texte)
    if bruts:
        from . import import_fichier as imp
        memes = [r for r in bruts if noms_compatibles(texte, _nom_yahoo(r))]
        meilleur = imp._meilleur_resultat(memes or bruts)
        if meilleur:
            ordonnes = _depuis_yahoo([meilleur] + [r for r in memes or bruts if r is not meilleur])
            sur = bool(memes) and all(noms_compatibles(ordonnes[0]["nom"], c["nom"]) for c in ordonnes)
            return {**_reponse("nom", "trouvé" if sur or meilleur.get("local") else "à vérifier", ordonnes), "en_ligne": not meilleur.get("local")}
    longs = " ".join(m for m in mots if len(m) >= 5 and not m.isdigit())                  # « HM HENNES & MAURITZ » : les mots les plus distinctifs
    trouves = annuaire.suggerer(texte, MAX_CHOIX) or (annuaire.suggerer(longs, MAX_CHOIX) if len(longs.split()) > 1 else []) or annuaire.proches(texte)
    voisins = _du_projet(texte) + [un_choix(r["symbol"]) for r in trouves]
    return _reponse("nom", "à vérifier", _sans_doublon(voisins))


# ======================================================================
# Point d'entrée
# ======================================================================
def _ou_certificat(reponse, texte, devise):
    """« TOYOTA MOTOR » : l'action de Tokyo, ou son certificat de New York, qui peut en valoir plusieurs ? Le nom seul ne le dit pas. Pour une
    société européenne, l'action va de soi. Le certificat vient en premier si la bourse du pays n'est guère ouverte aux épargnants français."""
    ticker = reponse["ticker"]
    if reponse["statut"] not in ("trouvé", "à vérifier") or places.suffixe(ticker) in PLACES_PROBABLES or devise == _devise(ticker) or re.search(r"\b(?:ADR|ADS|GDR|DEPOSITARY)\b", texte.upper()):
        return reponse
    certificat, autres = annuaire.certificat_de_new_york(ticker), reponse["choix"][1:]
    if not certificat or certificat in [c["ticker"] for c in autres]:
        return reponse
    choix = [un_choix(ticker, reponse["nom"]), un_choix(certificat)]
    return _reponse(reponse["nature"], "à vérifier", (choix if places.suffixe(ticker) in (".T", ".HK", ".AX", ".SI") else choix[::-1]) + autres)


def _normaliser(saisie, nom="", devise=""):
    """(saisie, code sans décor de courtier, libellé, devise), sans ce qui n'apprend rien : libellé qui répète le code ou ne nomme aucun titre."""
    from . import import_fichier as imp
    saisie, nom, devise = " ".join(str(saisie).split()), str(nom or "").strip(), str(devise or "").strip().upper()
    valeur = imp.normaliser_symbole_courtier(saisie)
    if nom.upper() in (valeur.upper(), saisie.upper()) or imp.MOTIF_ISIN.match(nom.upper()) or vague(nom):
        nom = ""
    return saisie, valeur, nom, {"GBX": "GBP", "GBPENCE": "GBP"}.get(devise, devise) if re.fullmatch(r"[A-Z]{3,7}", devise) else ""


def _cle_du_choix(saisie, nom, devise):
    return " | ".join(x for x in (saisie, nom, devise) if x)


def retenir(saisie, ticker, titre, nom="", devise=""):
    """Garde le titre choisi par l'utilisateur : pour ce code (« AC »), et pour ce code accompagné du même libellé et de la même devise
    (« AC | AIR CANADA | CAD »), que le nom du titre choisi leur ressemble ou non."""
    saisie, _, nom, devise = _normaliser(saisie, nom, devise)
    for cle in dict.fromkeys([saisie, _cle_du_choix(saisie, nom, devise)]):
        base_titres.memoriser(cle, ticker, titre, source="choix")


def _choix_retenu(saisie, nom, devise):
    """(ticker, nom) déjà choisi par l'utilisateur, ou None. Un choix fait pour le seul code ne vaut pas pour un fichier qui dit autre chose."""
    from . import import_fichier as imp
    exact = base_titres.choix_retenu(_cle_du_choix(saisie, nom, devise))
    retenu = exact or base_titres.choix_retenu(saisie)
    if exact or not retenu or retenu[0].endswith(imp.SUFFIXE_NON_COTE):
        return retenu
    return retenu if (not nom or _ressemblance(nom, retenu[1]) or noms_muets(nom, retenu[1])) and (not devise or _devise(retenu[0]) == devise) else None


def reconnaitre(saisie, nom="", devise="", connus=(), chercher=None, memoire=True, place=None):
    """Le titre désigné par une saisie (ISIN, ticker, code de courtier, nom). nom, devise, place : ce que le fichier écrit à côté
    (place : suffixe Yahoo de la bourse, « .PA » pour Euronext Paris).
    chercher : moteur de recherche (celui de Yahoo Finance par défaut, remplaçable dans les tests)."""
    from . import import_fichier as imp
    en_ligne = chercher is None or chercher is imp._chercher_yahoo
    moteur = chercher or imp._chercher_yahoo

    def chercher(requete):                                     # appelé quand rien n'est connu sans Internet : d'abord les recherches déjà faites
        deja = base_titres.recherche_retenue(saisie) if memoire else None
        return [{"symbol": deja[0], "longname": deja[1], "local": True}] if deja else moteur(requete)

    saisie, valeur, nom, devise = _normaliser(saisie, nom, devise)
    haut, nature = valeur.upper(), imp.nature_identifiant(valeur, connus)

    def rendre(reponse):
        en_ligne_ = reponse.pop("en_ligne", False)
        if memoire and en_ligne_ and reponse["statut"] == "trouvé":
            base_titres.memoriser(saisie, reponse["ticker"], reponse["nom"])                 # la prochaine fois, sans Internet
        if nom and reponse["statut"] in ("tel quel", "converti", "trouvé") and reponse["nom"] in ("", reponse["ticker"]):
            reponse["nom"] = nom
        if reponse["nom"] == reponse["ticker"] and reponse["statut"] in ("tel quel", "converti"):
            reponse["nom"] = nom
        return {"identifiant": saisie, **reponse}

    if memoire:
        retenu = _choix_retenu(saisie, nom, devise)
        if retenu:
            return rendre(_reponse(nature, "trouvé", [un_choix(*retenu)]))
    if haut.endswith(imp.SUFFIXE_NON_COTE):
        return rendre(_reponse("ticker", "tel quel", [un_choix(haut, nom)]))
    if "." in haut and nature != "ticker" and existe(haut):                          # ticker de forme inhabituelle, mais connu
        nature = "ticker"
    crypto = cryptos.reconnaitre(valeur, devise or "EUR")
    if crypto and re.fullmatch(r"[A-Z ]+", haut):                                    # « Cosmos », « Stellar » : parfois aussi le nom d'une société
        homonymes = [un_choix(annuaire._principale(g)) for g in annuaire.societes(annuaire._par_nom()[0].get(annuaire._cle_nom(haut), []))]
        homonymes = [c for c in _mieux(homonymes, seulement=True) if not c["radie"]]
        if homonymes:
            return rendre(_reponse("nom", "à vérifier", [un_choix(*crypto)] + homonymes))
    if crypto:
        return rendre(_reponse("ticker" if crypto[0] == haut else "global", "tel quel" if crypto[0] == haut else "converti", [un_choix(*crypto)]))
    if nature == "isin":
        reponse = _par_isin(haut, nom, chercher, en_ligne)
        la_bonne = _dans_la_devise(reponse["ticker"], devise) if reponse["statut"] == "trouvé" else reponse["ticker"]
        return rendre({**reponse, "ticker": la_bonne})
    if nature == "ticker":
        return rendre(_par_ticker(haut, "ticker", nom, chercher))
    if nature == "global":
        ticker = imp.convertir_code_global(valeur)
        forme = _FORMES_AMBIGUES.search(haut)                                       # « SCOR SE » : la société, pas le fonds coté à Zurich sous le code SCOR
        if not forme or (existe(ticker) or ticker in RENOMMES) and not any(c["ticker"] != ticker for c in _noms_exacts(valeur)):
            return rendre(_par_ticker(ticker, "global", nom, chercher))
        nature = "nom"                                                              # « SAP SE » : un nom, pas un code de place
    autre = ecriture_yahoo(valeur)
    if autre and (existe(autre) or "." not in autre and "-WT" in autre and existe(autre.split("-")[0])):
        return rendre(_reponse("global", "converti", [un_choix(autre, "" if existe(autre) else nom_du_titre(autre.split("-")[0]))]))
    if not nom and annuaire._cle_nom(valeur) in SUCCESSEURS:
        return rendre(_reponse("nom", "à vérifier", [un_choix(tk) for tk in SUCCESSEURS[annuaire._cle_nom(valeur)]]))
    if nature == "court" or re.fullmatch(r"[A-Z0-9]{1,6}(?:-[A-Z0-9]{1,3})?", valeur) or "&" in haut and annuaire.par_symbole(haut):          # « M&M » : Mahindra & Mahindra
        reponse = _par_symbole(haut, nom, devise, connus, chercher, place)
    else:
        reponse = _par_nom(valeur, devise, chercher, place)
    if reponse["statut"] == "trouvé" and vague(valeur) and not nom and reponse["ticker"].rsplit(".", 1)[0].lstrip("0") != haut.lstrip("0"):             # « Vente », « Santé » : un mot du relevé, ou un nom de société ?
        reponse = {**reponse, "statut": "à vérifier", "choix": [un_choix(reponse["ticker"], reponse["nom"])]}
    if place is None and reponse["ticker"].rsplit(".", 1)[0].lstrip("0") != haut.lstrip("0"):                     # trouvé par son nom
        reponse = _ou_certificat(reponse, nom or valeur, devise)
    return rendre(reponse)


def proposer(texte, combien=MAX_CHOIX):
    """Titres proposés pendant la saisie d'un nom, d'un ticker ou d'un ISIN, sans Internet : [{"ticker", "nom", "pays", "devise"}]."""
    texte = " ".join(str(texte).split())
    if len(texte) < 2:
        return []
    r, deja = reconnaitre(texte, chercher=lambda q: [], memoire=False), base_titres.choix_retenu(texte)                 # déjà choisi : en premier, sans cacher les autres
    premiers = r["choix"] or ([un_choix(r["ticker"], r["nom"])] if r["statut"] != "introuvable" and (existe(r["ticker"]) or cryptos.est_une_crypto(r["ticker"])) else [])
    premiers = _sans_doublon(([un_choix(*deja)] if deja else []) + premiers)
    if r["nature"] == "isin":
        return premiers[:combien]
    suites = _du_projet(texte) + [un_choix(x["symbol"]) for x in annuaire.suggerer(texte, combien)]
    return _sans_doublon(premiers + suites)[:combien] or [un_choix(x["symbol"]) for x in annuaire.proches(texte, combien)]
