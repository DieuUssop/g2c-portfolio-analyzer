"""
import_fichier.py — Importer un fichier de transactions dans (presque) n'importe quel format.

Un fichier exporté par une banque ou un courtier ne ressemble pas au format du
projet : colonnes nommées autrement, lignes de titre avant le tableau, codes
ISIN au lieu des tickers, montant total au lieu du prix unitaire, ventes
notées avec une quantité négative... Ce module traite ces cas en 4 étapes :

    1. lire_tableau_brut()        : lire le fichier tel quel (CSV, Excel ou PDF),
                                    trouver la ligne des titres de colonnes ;
    2. proposer_correspondance()  : deviner quelle colonne est la date, la
                                    quantité, le prix... (l'utilisateur peut corriger) ;
    3. appliquer_correspondance() : produire le tableau standard du projet
                                    (date, type, ticker, nom, quantite, prix, frais) ;
    4. resoudre_identifiants()    : trouver le ticker Yahoo Finance d'un code ISIN
                                    ou d'un nom de société ;
    5. harmoniser_devises()       : vérifier chaque prix avec le vrai cours du jour
                                    et le reconvertir dans la devise du titre si le
                                    fichier donne des montants en euros.

La correspondance des colonnes s'appuie sur leur NOM quand il est parlant, mais
aussi sur leur CONTENU (des dates, des codes ISIN, des nombres entiers...) et sur
la COHÉRENCE des chiffres (quantité × prix ± frais = montant) : un fichier sans
titres de colonnes ou aux colonnes mal nommées est donc compris quand même.
importer_automatiquement() enchaîne toutes les étapes et dit si le résultat est sûr.

Les étapes 1 à 3 n'ont besoin d'aucune connexion ; les étapes 4 et 5 interrogent
Yahoo Finance.
"""

import itertools
import math

import csv
import functools
import io
import re
import unicodedata

import pandas as pd

from . import places

COLONNES = ["date", "type", "ticker", "nom", "quantite", "prix", "frais"]

# Champs que l'utilisateur fait correspondre à une colonne de son fichier
# (clé interne : libellé affiché). "identifiant" = ticker, code ISIN ou nom du titre.
CHAMPS = {
    "date": "Date de l'opération",
    "type": "Type d'opération",
    "identifiant": "Titre (ticker, ISIN ou nom)",
    "nom": "Nom du titre",
    "quantite": "Quantité",
    "prix": "Prix unitaire",
    "montant": "Montant total",
    "frais": "Frais",
    "devise": "Devise",
    "place": "Place de cotation",
}
OBLIGATOIRES = ["date", "identifiant", "quantite"]          # + prix OU montant

# Noms de colonnes reconnus pour chaque champ (sans accents, en minuscules).
# L'ordre compte : le premier nom trouvé l'emporte.
NOMS_RECONNUS = {
    "date": ["date", "date operation", "date d'operation", "date de l'operation", "date execution",
             "date d'execution", "date de valeur", "date valeur", "trade date", "transaction date",
             "execution date", "jour"],
    "type": ["type", "type d'operation", "type operation", "operation", "sens", "nature",
             "nature de l'operation", "transaction type", "side", "action", "mouvement"],
    "identifiant": ["ticker", "symbole", "symbol", "code", "isin", "code isin", "isin code", "ticker bloomberg",
                    "bloomberg", "bloomberg ticker", "code bloomberg", "bbg", "bbg ticker", "ticker bbg",
                    "ric", "code reuters",
                    "valeur", "titre", "instrument", "produit", "product", "security", "libelle valeur"],
    "nom": ["nom", "name", "libelle", "designation", "nom du titre", "security name", "description",
            "produit", "product", "titre", "valeur"],
    "quantite": ["quantite", "qte", "qty", "quantity", "nombre", "nombre de titres", "nb titres",
                 "nb de titres", "parts", "shares", "units"],
    "prix": ["prix", "prix unitaire", "cours", "cours d'execution", "cours execute", "price",
             "unit price", "execution price", "prix d'execution", "prix d'exe", "prix exe", "cours d'exe"],
    "montant": ["montant", "montant net", "montant brut", "montant total", "total", "amount",
                "net amount", "valeur totale", "montant en eur", "montant eur", "total eur"],
    "frais": ["frais", "frais de courtage", "courtage", "commission", "commissions", "fees", "fee",
              "frais totaux"],
    "devise": ["devise", "currency", "monnaie", "devise de cotation", "ccy", "cur"],
    "place": ["place", "place de cotation", "marche", "marche de cotation", "bourse", "exchange", "market",
              "mic", "venue", "lieu d'execution", "place d'execution", "listing"],
}
# Colonnes à ne jamais interpréter (notes libres)
NOMS_EXCLUS = {"commentaire", "commentaires", "remarque", "remarques", "note", "notes", "observation",
               "observations", "comment", "comments", "memo", "info", "infos", "information"}
DEVISES = set(places.DEVISES_CONNUES)        # table unique des places (revue du 26/11/2026 : KRW, TWD, INR… manquaient)
MOTIF_DATE = re.compile(r"^\d{1,4}[/\-.]\d{1,2}[/\-.]\d{1,4}")

# Types d'opération reconnus (mots-clés, sans accents, en minuscules)
MOTS_TYPES = {
    "ACHAT": ["achat", "buy", "bought", "purchase", "souscription", "acquisition", "achete",
              "kauf", "zeichnung", "compra", "acquisto", "aankoop",
              "sparplan", "savings plan", "round up", "saveback", "investissement programme", "piano d", "plan de inversion"],
    "VENTE": ["vente", "sell", "sold", "sale", "cession", "vendu", "rachat",
              "verkauf", "venta", "vendita", "verkoop", "reprise sicav", "reprise fcp", "reprise f.c.p", "reprise opc"],
    "DIVIDENDE": ["dividende", "dividend", "coupon", "distribution", "detachement", "revenu",
                  "ausschuttung", "dividendo"],
    # Mouvements d'espèces du compte (pas des titres) : versements, retraits, frais de compte
    "VERSEMENT": ["versement", "depot", "apport", "alimentation", "virement recu", "virement entrant",
              "virement en votre faveur", "remise de cheque", "deposit", "cash in", "einzahlung", "ingreso",
              "versamento", "storting"],
    "RETRAIT": ["retrait", "virement emis", "virement sortant", "virement en faveur de", "withdrawal",
                "cash out", "auszahlung", "retirada", "prelievo", "opname"],
    "FRAIS": ["frais", "droits de garde", "droit de garde", "tenue de compte", "cotisation", "abonnement",
              "custody", "account fee", "other fee", "fees", "gebuhr", "depotgebuhr", "comision", "commissione"],
    "VIREMENT": ["virement", "transfert d'especes", "transfert especes", "cash transfer", "uberweisung",
                 "transferencia", "bonifico"],
}
# un seul motif compilé par type (même règle qu'avant : « \b » devant chaque mot)
_MOTIFS_TYPES = {type_: re.compile("|".join(rf"\b{mot}" for mot in mots)) for type_, mots in MOTS_TYPES.items()}
IGNORER = "IGNORER"
TYPES_ESPECES = ["VERSEMENT", "RETRAIT", "FRAIS", "SOLDE"]       # SOLDE : solde saisi à la main
TICKER_ESPECES = "ESPECES"
TYPES_POSSIBLES = ["ACHAT", "VENTE", "DIVIDENDE"] + TYPES_ESPECES + [IGNORER]

MOTIF_ISIN = re.compile(r"^[A-Z]{2}[A-Z0-9]{9}[0-9]$")
MOTIF_TICKER = re.compile(r"^[A-Z0-9^][A-Z0-9\-=&]{0,11}(\.[A-Z]{1,3})?$")

# ----------------------------------------------------------------------
# Tickers "globaux" : les autres façons d'écrire le code d'une action
# ----------------------------------------------------------------------
# Suffixes de Yahoo Finance (déjà utilisables tels quels)
SUFFIXES_YAHOO = {".PA", ".DE", ".F", ".AS", ".BR", ".MC", ".MI", ".LS", ".L", ".SW", ".T", ".TO", ".V", ".AX",
                  ".HK", ".CO", ".ST", ".HE", ".OL", ".VI", ".IR", ".NZ", ".SI", ".KS", ".SA", ".MX", ".JO",
                  ".TW", ".SS", ".SZ", ".NS", ".BO", ".WA", ".PR", ".AT", ".IS", ".TA", ".BK", ".JK", ".KL"}
SUFFIXES_YAHOO |= {s for s in places.PLACES_COTATION if s}       # .KQ (KOSDAQ), .TWO… : table unique
# Codes de place -> suffixe Yahoo ("" = États-Unis). Valent pour :
#   Bloomberg  "MC FP", "AAPL US Equity"      Google Finance "EPA:MC", "NASDAQ:AAPL"
#   Reuters    "LVMH.PA", "AAPL.O", "NESN.S"  codes MIC "XPAR", "XNAS" et noms "Euronext Paris"
PLACES = {
    # Bloomberg
    "FP": ".PA", "GY": ".DE", "GR": ".DE", "GF": ".F", "NA": ".AS", "BB": ".BR", "SM": ".MC", "IM": ".MI",
    "PL": ".LS", "LN": ".L", "SW": ".SW", "SE": ".SW", "VX": ".SW", "US": "", "UN": "", "UW": "", "UQ": "",
    "UR": "", "UA": "", "UP": "", "JP": ".T", "JT": ".T", "CN": ".TO", "CT": ".TO", "AU": ".AX", "AT": ".AX",
    "HK": ".HK", "DC": ".CO", "SS": ".ST", "FH": ".HE", "NO": ".OL", "AV": ".VI", "ID": ".IR",
    "SQ": ".MC", "UV": "", "UF": "", "KS": ".KS", "TT": ".TW", "IN": ".NS", "IS": ".NS", "IB": ".BO",
    "BZ": ".SA", "MM": ".MX", "SP": ".SI", "NZ": ".NZ", "SJ": ".JO", "PW": ".WA", "LI": ".IL",       # LI = Londres international (GDR : SMSN LI)
    # Google Finance
    "EPA": ".PA", "ETR": ".DE", "FRA": ".F", "AMS": ".AS", "EBR": ".BR", "BME": ".MC", "BIT": ".MI",
    "ELI": ".LS", "LON": ".L", "SWX": ".SW", "VTX": ".SW", "NASDAQ": "", "NYSE": "", "NYSEARCA": "",
    "NYSEAMERICAN": "", "BATS": "", "TYO": ".T", "TSE": ".TO", "ASX": ".AX", "HKG": ".HK", "CPH": ".CO",
    "STO": ".ST", "HEL": ".HE", "OSL": ".OL", "VIE": ".VI",
    # Codes MIC (norme ISO 10383)
    "XPAR": ".PA", "XETR": ".DE", "XFRA": ".F", "XAMS": ".AS", "XBRU": ".BR", "XMAD": ".MC", "XMIL": ".MI",
    "MTAA": ".MI", "XLIS": ".LS", "XLON": ".L", "XSWX": ".SW", "XVTX": ".SW", "XNAS": "", "XNYS": "",
    "ARCX": "", "XASE": "", "XTKS": ".T", "XTSE": ".TO", "XASX": ".AX", "XHKG": ".HK", "XCSE": ".CO",
    "XSTO": ".ST", "XHEL": ".HE", "XOSL": ".OL", "XWBO": ".VI", "XDUB": ".IR",
    # Codes de place d'Interactive Brokers (relevés et exports Flex : colonne Exchange / ListingExchange)
    "SBF": ".PA", "IBIS": ".DE", "IBIS2": ".DE", "FWB": ".F", "FWB2": ".F", "GETTEX": ".DE", "AEB": ".AS",
    "ENEXT.BE": ".BR", "BVME": ".MI", "BVME.ETF": ".MI", "BM": ".MC", "BVL": ".LS", "LSEETF": ".L", "EBS": ".SW",
    "VSE": ".VI", "SFB": ".ST", "OSE": ".OL", "HEX": ".HE", "SEHK": ".HK", "TSEJ": ".T", "ARCA": "",
    "ISLAND": "", "NYSENAT": "", "AMEX": "", "PINK": "", "IEX": "",
    # Codes de place de DEGIRO
    "XET": ".DE", "TDG": ".DE", "EAM": ".AS", "MIL": ".MI", "MAD": ".MC", "LIS": ".LS", "NSY": "", "NDQ": "",
    "NYA": "", "ASE": "", "OMX": ".ST", "OMXCO": ".CO", "OMXHE": ".HE", "OSL.": ".OL",
    # Noms usuels (sans accents, en majuscules)
    "EURONEXT PARIS": ".PA", "PARIS": ".PA", "EURONEXT": ".PA", "XETRA": ".DE", "FRANCFORT": ".F",
    "FRANKFURT": ".F", "EURONEXT AMSTERDAM": ".AS", "AMSTERDAM": ".AS", "EURONEXT BRUXELLES": ".BR",
    "EURONEXT BRUSSELS": ".BR", "BRUXELLES": ".BR", "MADRID": ".MC", "MILAN": ".MI", "BORSA ITALIANA": ".MI",
    "LISBONNE": ".LS", "LONDRES": ".L", "LONDON": ".L", "LSE": ".L", "SIX": ".SW", "ZURICH": ".SW",
    "NEW YORK": "", "NYSE ARCA": "", "TOKYO": ".T", "TORONTO": ".TO", "SYDNEY": ".AX", "HONG KONG": ".HK",
    "COPENHAGUE": ".CO", "STOCKHOLM": ".ST", "HELSINKI": ".HE", "OSLO": ".OL", "VIENNE": ".VI",
}
# Places d'Asie, d'Amérique latine, d'Europe de l'Est, d'Afrique (revue du 26/11/2026) : codes MIC, Google,
# Interactive Brokers, Bloomberg et noms usuels ; setdefault : un code déjà connu garde son sens.
for _code, _suffixe in {
        "XKRX": ".KS", "XKOS": ".KQ", "XTAI": ".TW", "ROCO": ".TWO", "XNSE": ".NS", "XBOM": ".BO", "XSHG": ".SS",
        "XSHE": ".SZ", "XJSE": ".JO", "XTAE": ".TA", "BVMF": ".SA", "XMEX": ".MX", "XWAR": ".WA", "XPRA": ".PR",
        "XATH": ".AT", "XIST": ".IS", "XSES": ".SI", "XKLS": ".KL", "XIDX": ".JK", "XBKK": ".BK", "XNZE": ".NZ",
        "XTSX": ".V",
        "KRX": ".KS", "KOSDAQ": ".KQ", "TPE": ".TW", "NSE": ".NS", "BOM": ".BO", "SHA": ".SS", "SHE": ".SZ",
        "JSE": ".JO", "TLV": ".TA", "BMV": ".MX", "WSE": ".WA", "SGX": ".SI", "NZE": ".NZ", "TSXV": ".V",
        "KSE": ".KS", "TWSE": ".TW", "SEHKNTL": ".SS", "SEHKSZSE": ".SZ", "MEXI": ".MX", "BOVESPA": ".SA",
        "KQ": ".KQ", "GA": ".AT", "TI": ".IS", "MK": ".KL", "IJ": ".JK", "TB": ".BK", "CP": ".PR", "IT": ".TA",
        "SEOUL": ".KS", "COREE": ".KS", "TAIPEI": ".TW", "TAIWAN": ".TW", "BOMBAY": ".BO", "MUMBAI": ".NS",
        "SHANGHAI": ".SS", "SHENZHEN": ".SZ", "SINGAPOUR": ".SI", "SINGAPORE": ".SI", "JOHANNESBURG": ".JO",
        "TEL AVIV": ".TA", "SAO PAULO": ".SA", "MEXICO": ".MX", "VARSOVIE": ".WA", "WARSAW": ".WA",
        "PRAGUE": ".PR", "ATHENES": ".AT", "ATHENS": ".AT", "ISTANBUL": ".IS", "WELLINGTON": ".NZ",
        "KUALA LUMPUR": ".KL", "JAKARTA": ".JK", "BANGKOK": ".BK"}.items():
    PLACES.setdefault(_code, _suffixe)
# Suffixes Reuters (RIC) qui diffèrent de ceux de Yahoo
SUFFIXES_REUTERS = {".O": "", ".N": "", ".OQ": "", ".A": "", ".P": "", ".K": "", ".S": ".SW", ".VX": ".SW",
                    ".MA": ".MC", ".I": ".IR"}
# Places essayées pour un ticker "nu" (MC, AIR, TSLA...) : on garde celle dont le cours colle au prix
PLACES_A_ESSAYER = ["", ".PA", ".DE", ".AS", ".MI", ".MC", ".L", ".SW", ".TO"]
MOTIF_COURT = re.compile(r"^[A-Z0-9][A-Z0-9\-]{0,5}$")


MOTIF_SUFFIXE_MINUSCULE = re.compile(r"^([A-Z0-9]{2,6})[a-z]$")          # IBKR « ESEd », « PAEEMd »
MOTIF_CLASSE_ACTION = re.compile(r"^([A-Z]{1,5})[ ./]([A-C])$")         # « BRK B », « BRK.B », « BF/B »
MOTIF_SYMBOLE_PLACE = re.compile(r"^([A-Z0-9.\-]{1,12})(?:\s+|@)([A-Z0-9.]{2,9})$")  # « ESE SBF », « SAP@IBIS »


def normaliser_symbole_courtier(valeur):
    """Symbole écrit à la façon d'un courtier -> symbole de bourse (ou ticker Yahoo) :
        « ESEd » (Interactive Brokers : lettre minuscule ajoutée pour distinguer deux cotations) -> « ESE » ;
        « BRK B », « BRK.B », « BRK/B » (classe d'actions) -> « BRK-B » ;
        « ESE SBF », « SAP@IBIS » (symbole + code de place IBKR / DEGIRO) -> « ESE.PA », « SAP.DE ».
    Un ISIN, un nom ou un ticker ordinaire est rendu tel quel."""
    texte = str(valeur or "").strip()
    m = MOTIF_SUFFIXE_MINUSCULE.match(texte)
    if m:
        return m.group(1)
    haut = texte.upper()
    if MOTIF_ISIN.match(haut):
        return texte
    m = MOTIF_CLASSE_ACTION.match(haut)
    if m and "." + m.group(2) not in SUFFIXES_YAHOO:
        return f"{m.group(1)}-{m.group(2)}"
    m = MOTIF_SYMBOLE_PLACE.match(haut)
    if m and m.group(2) in PLACES and len(m.group(2)) >= 3 and not convertir_code_global(haut):
        racine = m.group(1)
        return _code_avec_place(racine, PLACES[m.group(2)]) if "." not in racine else racine
    return texte


# Places dont les codes sont des chiffres de longueur fixe : un tableur retire souvent les zéros du début
# (005930 -> 5930) ; on les remet (revue du 26/11/2026).
LONGUEUR_CODES = {".HK": 4, ".KS": 6, ".KQ": 6, ".SS": 6, ".SZ": 6}


def _code_avec_place(racine, suffixe):
    """« 5930 » + « .KS » -> « 005930.KS » ; « 700 » + « .HK » -> « 0700.HK »."""
    if racine.isdigit() and suffixe in LONGUEUR_CODES:
        racine = racine.zfill(LONGUEUR_CODES[suffixe])
    return racine + suffixe


def suffixe_de_place(place):
    """'Euronext Paris', 'XPAR', 'FP', 'EPA' -> '.PA' ; place inconnue -> None."""
    return PLACES.get(normaliser(place).upper())


def convertir_code_global(code):
    """Traduit un ticker écrit à la façon de Bloomberg, Google Finance ou Reuters en
    ticker Yahoo Finance. Ex. 'MC FP' -> 'MC.PA', 'EPA:MC' -> 'MC.PA', 'AAPL US Equity' -> 'AAPL',
    'NESN.S' -> 'NESN.SW', 'NASDAQ:AAPL' -> 'AAPL'. Renvoie None si le code n'a pas ces formes."""
    texte = re.sub(r"\s+(EQUITY|EQ)$", "", re.sub(r"\s+", " ", str(code).strip().upper()))
    m = re.match(r"^.+?\(([^()]+)\)$", texte)                           # « SAMSUNG ELECTRONICS (005930 KRX) »
    if m:
        interieur = m.group(1).strip()
        if "." in interieur and interieur[interieur.rfind("."):] in SUFFIXES_YAHOO and MOTIF_TICKER.match(interieur):
            return interieur                                             # « LVMH (MC.PA) »
        return convertir_code_global(interieur)
    m = re.match(r"^(\d[0-9A-Z\-]{2,11})\s+([A-Z]{3,14})$", texte)        # code chiffré + place : « 005930 KRX »
    if m and m.group(2) in PLACES:                       # (pas « EURONEXT PARIS » ni « ESE SBF » : déjà traités)
        return _code_avec_place(m.group(1), PLACES[m.group(2)])
    m = re.match(r"^([A-Z0-9\-/]{1,12})\s+([A-Z]{2})$", texte)            # Bloomberg "MC FP"
    if m and m.group(2) in PLACES:
        return _code_avec_place(m.group(1).replace("/", "-"), PLACES[m.group(2)])   # "700 HK" -> "0700.HK"
    m = re.match(r"^([A-Z]{2,14}):([A-Z0-9.\-]{1,12})$", texte)           # Google "EPA:MC"
    if m and m.group(1) in PLACES:
        return _code_avec_place(m.group(2), PLACES[m.group(1)])
    m = re.match(r"^([A-Z0-9.\-]{1,12}):([A-Z]{2,14})$", texte)           # "MC:EPA", "MC:FP"
    if m and m.group(2) in PLACES:
        return m.group(1) + PLACES[m.group(2)]
    m = re.match(r"^([A-Z0-9\-]{1,12})(\.[A-Z]{1,2})$", texte)            # Reuters "AAPL.O", "NESN.S"
    if m and m.group(2) in SUFFIXES_REUTERS and m.group(2) not in SUFFIXES_YAHOO:
        return m.group(1) + SUFFIXES_REUTERS[m.group(2)]
    return None


# Place de cotation préférée selon le pays de l'ISIN (suffixe Yahoo Finance)
SUFFIXE_PAR_PAYS = {
    "FR": [".PA"], "DE": [".DE", ".F"], "NL": [".AS"], "BE": [".BR"], "ES": [".MC"], "IT": [".MI"],
    "PT": [".LS"], "GB": [".L"], "CH": [".SW"], "US": [""], "JP": [".T"], "CA": [".TO"],
    "AU": [".AX"], "DK": [".CO"], "SE": [".ST"], "FI": [".HE"], "NO": [".OL"], "HK": [".HK"],
    "AT": [".VI"], "IE": [".PA", ".DE", ".AS", ".MI", ".L", ""], "LU": [".PA", ".DE", ".AS", ".MI", ".L", ""],
}
for _pays, _places in places.suffixes_par_pays_isin().items():     # Corée (KR -> .KS), Taïwan, Inde… (26/11/2026)
    SUFFIXE_PAR_PAYS.setdefault(_pays, _places)


# ======================================================================
# Outils
# ======================================================================
def isin_valide(code):
    """Vrai si le code est un ISIN correct : format ET clé de contrôle (algorithme de Luhn).
    Ex. FR0000121014 (LVMH) -> vrai ; FR0000121015 -> faux (dernier chiffre erroné)."""
    code = str(code).strip().upper()
    if not MOTIF_ISIN.match(code):
        return False
    chiffres = "".join(str(int(c, 36)) for c in code[:-1])     # lettres : A = 10 ... Z = 35
    total = 0
    for i, c in enumerate(reversed(chiffres)):
        n = int(c) * (2 if i % 2 == 0 else 1)
        total += n - 9 if n > 9 else n
    return (10 - total % 10) % 10 == int(code[-1])

def normaliser(texte):
    """'  Quantité ' -> 'quantite' (sans accents, minuscules, espaces simples)."""
    texte = "".join(c for c in unicodedata.normalize("NFKD", str(texte)) if not unicodedata.combining(c))
    texte = texte.replace("﻿", "").replace("_", " ").replace("’", "'").strip().strip('"').lower()
    return re.sub(r"\s+", " ", texte)


def convertir_nombres(serie):
    """'1 234,50 €', '1.234,50', '1,234.50', '(12,5)' -> nombres. Cases vides -> NaN."""
    def un(valeur):
        if valeur is None or (isinstance(valeur, float) and pd.isna(valeur)):
            return float("nan")
        texte = str(valeur).strip()
        for caractere in [" ", " ", " ", "€", "$", "£", "EUR", "USD", "'"]:
            texte = texte.replace(caractere, "")
        if texte in ("", "-", "nan", "None"):
            return float("nan")
        negatif = texte.startswith("(") and texte.endswith(")")
        texte = texte.strip("()")
        if texte.endswith("-"):                          # "12,50-" (certains relevés)
            negatif, texte = True, texte[:-1]
        if "," in texte and "." in texte:                # le dernier séparateur est le décimal
            if texte.rfind(",") > texte.rfind("."):
                texte = texte.replace(".", "").replace(",", ".")
            else:
                texte = texte.replace(",", "")
        elif "," in texte:
            texte = texte.replace(",", ".") if texte.count(",") == 1 else texte.replace(",", "")
        elif texte.count(".") > 1:                       # "1.234.567"
            texte = texte.replace(".", "")
        try:
            nombre = float(texte)
        except ValueError:
            return float("nan")
        return -nombre if negatif else nombre
    return serie.map(un).astype(float)


def ordre_des_dates(serie):
    """Pour des dates écrites 03/04/2024 : jour d'abord (France) ou mois d'abord (États-Unis) ?
    Une seule date dont le premier nombre dépasse 12 (13/04) tranche pour "jour" ;
    une date dont le deuxième dépasse 12 (04/13) tranche pour "mois".
    Renvoie ("jour" ou "mois", ambigu : vrai si aucune date ne permet de trancher)."""
    parties = serie.astype(str).str.strip().str.extract(r"^(\d{1,2})[/\-.](\d{1,2})[/\-.]\d{2,4}")
    parties = parties.dropna().astype(int)
    if parties.empty:
        return "jour", False
    if (parties[0] > 12).any():
        return "jour", False
    if (parties[1] > 12).any():
        return "mois", False
    return "jour", bool((parties[0] != parties[1]).any())


def convertir_dates(serie, ordre=None):
    """'2024-01-15', '15/01/2024', '01/15/2024', '15.01.2024', '2024-01-15 00:00:00' -> dates.
    L'ordre jour/mois est déduit de l'ensemble de la colonne. Illisible -> NaT."""
    ordre = ordre or ordre_des_dates(serie)[0]
    brut = serie.astype(str).str.strip()
    texte = brut.str.replace(".", "/", regex=False).str.replace("T", " ", regex=False)
    iso = pd.to_datetime(texte.str[:10], format="%Y-%m-%d", errors="coerce")
    # date Excel enregistrée comme un nombre (45291 = 31/12/2023 ; jours depuis le 30/12/1899)
    numero = pd.to_numeric(brut.where(brut.str.fullmatch(r"\d{5}(?:\.0+)?")), errors="coerce")
    excel = iso.isna() & numero.between(25000, 80000)
    if excel.any():
        iso[excel] = pd.Timestamp("1899-12-30") + pd.to_timedelta(numero[excel].round(), unit="D")
    reste = iso.isna() & serie.notna() & ~excel
    if reste.any():
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            iso[reste] = pd.to_datetime(texte[reste].str.split(" ").str[0], dayfirst=(ordre == "jour"),
                                        errors="coerce")
    return iso.astype("datetime64[ns]")


# ======================================================================
# 1. Lecture brute
# ======================================================================
def _texte(brut):
    if bytes(brut[:2]) in (b"\xff\xfe", b"\xfe\xff"):          # Excel « Texte Unicode » (UTF-16)
        return brut.decode("utf-16")
    try:
        return brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        return brut.decode("cp1252")


def _lignes_csv(texte):
    """Découpe un texte CSV en lignes de cellules, quel que soit le séparateur."""
    lignes = []
    for ligne in texte.splitlines():
        ligne = ligne.strip()
        # Ligne entière entre guillemets (tout était dans la colonne A d'Excel)
        if len(ligne) > 1 and ligne[0] == ligne[-1] == '"' and ligne.count('"') % 2 == 0 \
                and '","' not in ligne and '";"' not in ligne:
            ligne = ligne[1:-1].replace('""', '"')
        lignes.append(ligne)
    echantillon = [l for l in lignes if l][:40]
    separateur = max([";", ",", "\t", "|"], key=lambda s: sum(l.count(s) for l in echantillon))
    return [ligne for ligne in csv.reader(lignes, delimiter=separateur)], separateur


def feuilles_excel(brut):
    """Noms des feuilles d'un fichier Excel (liste vide pour un CSV ou un PDF)."""
    if brut[:2] != b"PK":
        return []
    return list(pd.ExcelFile(io.BytesIO(brut)).sheet_names)


def meilleure_feuille(brut):
    """La feuille Excel qui contient le plus de cellules remplies (le tableau des
    opérations plutôt qu'une feuille de notes). None pour un CSV."""
    feuilles = feuilles_excel(brut)
    if len(feuilles) <= 1:
        return feuilles[0] if feuilles else None
    toutes = pd.read_excel(io.BytesIO(brut), sheet_name=None, header=None, dtype=object)
    return max(feuilles, key=lambda f: int(toutes[f].notna().sum().sum()))


# ----------------------------------------------------------------------
# PDF : relevé d'opérations (tableau) ou avis d'opéré (texte)
# ----------------------------------------------------------------------
class PdfIllisible(ValueError):
    """PDF scanné (image) : pas de texte à lire."""


class PdfProtege(ValueError):
    """PDF protégé par un mot de passe : il faut le demander à l'utilisateur (dechiffrer_pdf)."""


MESSAGE_PROTEGE = ("PDF protégé par un mot de passe : saisissez-le pour l'ouvrir (souvent indiqué dans le courriel "
                   "de la banque : date de naissance, identifiant client…). Il n'est pas enregistré.")


def dechiffrer_pdf(brut, mot_de_passe):
    """Copie du PDF sans protection (bibliothèque pypdfium2). ValueError si le mot de passe est faux."""
    import pypdfium2
    try:
        document = pypdfium2.PdfDocument(io.BytesIO(brut), password=mot_de_passe)
    except Exception:
        raise ValueError("Mot de passe incorrect.")
    sortie = io.BytesIO()
    document.save(sortie, flags=getattr(pypdfium2.raw, "FPDF_REMOVE_SECURITY", 3))
    return sortie.getvalue()


def message_attente(brut):
    """Message d'attente adapté : un PDF image est lu par reconnaissance de caractères, ce qui
    prend du temps (environ 10 à 30 secondes par page selon l'ordinateur)."""
    from . import images
    if images.est_image(brut):
        return ("Photo ou capture d'écran : redressement puis lecture par reconnaissance de caractères "
                "(environ 10 à 30 secondes)...", {})
    if brut[:5] == b"%PDF-" and not est_protege(brut):
        try:
            import pdfplumber
            with pdfplumber.open(io.BytesIO(brut)) as pdf:
                texte = "".join((page.extract_text() or "") for page in pdf.pages[:3])
                pages = len(pdf.pages)
            from .lecture_pdf import texte_illisible
            if len(texte.strip()) < 20 or texte_illisible(texte):
                return ("PDF image : lecture par reconnaissance de caractères ({n} page(s), environ 10 à 30 "
                        "secondes par page)...", {"n": pages})
        except Exception:
            pass
    return ("Lecture du fichier et vérification des prix avec les cours du marché...", {})


def est_protege(brut):
    """Vrai si le PDF ne s'ouvre pas sans mot de passe."""
    if brut[:5] != b"%PDF-":
        return False
    try:
        import pypdfium2
        pypdfium2.PdfDocument(io.BytesIO(brut))
        return False
    except Exception as erreur:
        return "password" in str(erreur).lower()


class PdfNonReconnu(ValueError):
    """PDF lisible, mais aucune opération reconnue avec certitude : le formulaire de secours
    (src/vues_pdf.py) propose les dates, codes et nombres trouvés."""


MESSAGE_SCAN = ("PDF scanné (image) : impossible à lire automatiquement. Exportez le relevé en PDF depuis "
                "votre espace bancaire, ou en Excel / CSV, ou saisissez l'opération à la main.")
MESSAGE_SCAN_OCR = ("PDF image (scan, photo ou page imprimée avec « Imprimer en PDF ») : le texte a été lu par "
                    "reconnaissance de caractères, mais aucune opération n'a été reconnue. Utilisez le bouton "
                    "« Format PDF » de votre banque, un export Excel / CSV, ou la saisie manuelle.")
MESSAGE_TEXTE_CODE = ("Le texte de ce PDF est « codé » (il s'affiche correctement mais ne peut pas être extrait) et "
                      "aucun moteur de reconnaissance de caractères n'est installé. Complétez l'opération dans le "
                      "formulaire, ou installez la reconnaissance de caractères (requirements-ocr.txt).")
COLONNES_AVIS = ["Date", "Sens", "ISIN", "Libellé", "Quantité", "Cours", "Devise", "Frais", "Montant"]
_NOMBRE = r"([+\-]?\d[\d \u00a0\u202f.,']*\d|[+\-]?\d)"
_DEVISE = (r"(EUR|USD|GBP|GBX|CHF|JPY|CAD|AUD|HKD|DKK|SEK|NOK|KRW|TWD|INR|CNY|SGD|NZD|ZAR|BRL|MXN|PLN|CZK|ILS|HUF"
           r"|€|\$|£|₩)")
MOTIFS_AVIS = {
    "date": re.compile(r"(?:date\s*(?:d['’]\s*ex[ée]cution|d['’]\s*op[ée]ration|de\s*n[ée]gociation|"
                       r"d['’]\s*ex[ée]c\.?|de\s*l['’]\s*op[ée]ration)|ex[ée]cut[ée]e?\s*le|trade\s*date|"
                       r"execution\s*date)[ \t]*:?[ \t]*(\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}|\d{4}-\d{2}-\d{2})",
                       re.IGNORECASE),
    "date_simple": re.compile(r"date[ \t]*:?[ \t]*(\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}|\d{4}-\d{2}-\d{2})",
                              re.IGNORECASE),
    "quantite": re.compile(r"(?:quantit[ée]\s*(?:ex[ée]cut[ée]e)?|qt[ée]|nombre\s*de\s*titres|nombre|quantity|"
                           r"nominal)[ \t]*:?[ \t]*" + _NOMBRE, re.IGNORECASE),
    "cours": re.compile(r"(?:cours\s*(?:d['’]\s*ex[ée]cution|ex[ée]cut[ée]|net|brut|unitaire)?|prix\s*(?:unitaire|"
                        r"d['’]\s*ex[ée]cution|d['’]\s*achat|de\s*vente)?|price|execution\s*price)[ \t]*:?[ \t]*"
                        + _DEVISE + r"?[ \t]*" + _NOMBRE + r"[ \t]*" + _DEVISE + "?", re.IGNORECASE),
    "frais": re.compile(r"(?:courtage|commission|frais(?:\s*de\s*(?:bourse|courtage|transaction))?|"
                        r"taxe\s*sur\s*les\s*transactions\s*financi[èe]res|ttf|fees|brokerage)[ \t]*:?[ \t]*"
                        + _DEVISE + r"?[ \t]*" + _NOMBRE, re.IGNORECASE),
    "montant": re.compile(r"(?:montant\s*net|net\s*[àa]\s*(?:d[ée]biter|cr[ée]diter|payer|recevoir)|"
                          r"total\s*net|net\s*amount)[ \t]*:?[ \t]*" + _DEVISE + r"?[ \t]*" + _NOMBRE, re.IGNORECASE),
    "montant_simple": re.compile(r"(?:montant\s*total|montant\s*brut|montant|brut)[ \t]*:?[ \t]*" + _DEVISE + r"?[ \t]*"
                                 + _NOMBRE, re.IGNORECASE),
    "libelle": re.compile(r"(?:valeur|libell[ée]|titre|d[ée]signation|instrument|security|produit)[ \t]*:[ \t]*([^\n]+)",
                          re.IGNORECASE),
}
# Pas de limite de mot à droite : la reconnaissance de caractères colle parfois les mots
# (« VENTECOMPTANT », « FR0013380607AM.C.C.40 ») ; la clé de contrôle trie les vrais ISIN.
# un ISIN est un mot à lui seul : « DE3050110801955678932 » (un IBAN) n'en contient pas
MOTIF_ISIN_TEXTE = re.compile(r"(?<![A-Z0-9])(?=([A-Z]{2}[A-Z0-9]{9}[0-9])(?![A-Z0-9]))")
MOTIF_SENS = re.compile(r"(?<![a-zà-ÿ])(rachat|achat|vente|souscription|buy|sell|bought|sold|dividende|dividend|"
                        r"coupon)", re.IGNORECASE)
SYMBOLES = {"€": "EUR", "$": "USD", "£": "GBP"}


def _pages_pdf(brut):
    """Texte et tableaux de chaque page d'un PDF (bibliothèque pdfplumber)."""
    try:
        import pdfplumber
    except ImportError:
        raise ValueError("Pour lire un PDF, installer pdfplumber : python -m pip install pdfplumber")
    if est_protege(brut):
        raise PdfProtege(MESSAGE_PROTEGE)
    pages = []
    with pdfplumber.open(io.BytesIO(brut)) as pdf:
        for page in pdf.pages:
            tableaux = []
            for reglage in ({}, {"vertical_strategy": "text", "horizontal_strategy": "text"}):
                try:
                    tableaux = [t for t in page.extract_tables(reglage) if t and len(t) >= 2 and len(t[0]) >= 3]
                except Exception:
                    tableaux = []
                if tableaux:
                    break
            try:
                bruts = [t for t in page.extract_tables() if t]
            except Exception:
                bruts = []
            texte = page.extract_text() or ""
            try:                                  # intitulés au-dessus des valeurs (colonnes sans traits)
                from .lecture_pdf import texte_par_colonnes
                paires = texte_par_colonnes(page.extract_words(keep_blank_chars=False))
            except Exception:
                paires = ""
            # « paires » : intitulé : valeur reconstitués d'après la position des mots ; utilisés par la
            # lecture par intitulés (pas par la lecture par le contenu, pour ne pas compter deux fois)
            pages.append({"texte": texte, "paires": paires, "tableaux": tableaux, "tableaux_bruts": bruts})
    return pages


# Date proche d'un mot « exécution / négociation / opération » (ex. « Date/heure d'exécution :
# 05/02/2025 09:01 », « Exécuté le 05/02/2025 ») ; les dates d'édition ou de règlement sont écartées.
_UNE_DATE = r"(\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}|\d{4}-\d{2}-\d{2})"
MOTIF_DATE_EXECUTION = re.compile(r"(?:ex[ée]cut\w*|n[ée]goci\w*|op[ée]ration|trade|transaction)[^\n\d]{0,40}?"
                                  + _UNE_DATE, re.IGNORECASE)
# Ligne d'opération « 28/09/2026  VENTE COMPTANT  FR0013380607 … » (relevé en tableau)
MOTIF_DATE_OPERATION = re.compile(_UNE_DATE + r"\s*(?:achat|vente|souscription|rachat|buy|sell|dividende|coupon)",
                                  re.IGNORECASE)
MOTIF_DATE_ECARTEE = re.compile(r"(?:[ée]dit\w*|[ée]mi[st]\w*|r[èe]glement|valeur|livraison|imprim\w*)[^\n\d]{0,25}$",
                                re.IGNORECASE)


def _champs_des_tableaux(tableaux):
    """Avis d'opéré présentés en tableau : « intitulé | valeur » sur une ligne, ou
    intitulés sur une ligne et valeurs sur la ligne du dessous. Renvoie {intitulé normalisé: valeur}."""
    champs = {}
    for t in tableaux or []:
        lignes = [["" if c is None else " ".join(str(c).split()) for c in l] for l in t]
        for i, ligne in enumerate(lignes):
            remplies = [c for c in ligne if c]
            if len(remplies) == 2 and not any(ch.isdigit() for ch in remplies[0]):
                champs.setdefault(normaliser(remplies[0]).rstrip(" :"), remplies[1])
            if i + 1 < len(lignes):
                dessous = lignes[i + 1]
                for etiquette, valeur in zip(ligne, dessous):
                    if etiquette and valeur and not any(ch.isdigit() for ch in etiquette):
                        champs.setdefault(normaliser(etiquette).rstrip(" :"), valeur)
    return champs


def _champ(champs, *mots, sauf=()):
    for etiquette, valeur in champs.items():
        if any(m in etiquette for m in mots) and not any(x in etiquette for x in sauf):
            return valeur
    return None


# Préfixes possibles d'un ISIN : codes pays ISO 3166 (et XS, XC, XD, EU des émetteurs internationaux)
PAYS_ISIN = set((
    "AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW BY "
    "BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK "
    "FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR "
    "IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK "
    "ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM "
    "PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF "
    "TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW "
    "XS XC XD EU ANN").split())


def isin_plausible(code):
    """ISIN valide ET d'allure réaliste : préfixe pays existant et au moins 4 chiffres. Écarte
    les faux ISIN qu'une lecture approximative peut fabriquer à partir de mots (« EURONEXT
    PARIS » lu « EUR0NEXPAR15 », dont la clé de contrôle tombe juste par hasard), sans écarter
    les vrais ISIN riches en lettres (IE00B3XXRP09, Vanguard S&P 500)."""
    code = str(code)
    return isin_valide(code) and code[:2] in PAYS_ISIN and sum(ch.isdigit() for ch in code) >= 4


def _nom_apres_isin(texte, isin):
    """Le nom du titre écrit juste après l'ISIN, sur la même ligne, sans le montant final
    ni les rubriques qui suivent (« QUANTITE : … »)."""
    m = re.search(re.escape(isin) + r"[ \t]+([^\n]+)", texte or "")
    if not m:
        return ""
    nom = re.split(r"\s+(?:QUANTIT|QTE|COURS|BRUT|COURTAGE|MONTANT)\w*\s*:", m.group(1), flags=re.IGNORECASE)[0]
    nom = re.sub(r"\s+[+\-]?\d[\d ,.]*$", "", re.sub(r"\s{2,}", " ", nom)).strip()
    return nom


def lire_avis_opere(texte, tableaux=()):
    """Lit un avis d'opéré (confirmation d'un ordre exécuté) : texte « intitulé : valeur »,
    ou intitulés et valeurs rangés dans un tableau. Renvoie une ligne (liste de textes,
    dans l'ordre de COLONNES_AVIS) ou None."""
    champs = _champs_des_tableaux(tableaux)
    isin = next((c for c in MOTIF_ISIN_TEXTE.findall(texte) if isin_plausible(c)), None)
    # Quantité
    m = MOTIFS_AVIS["quantite"].search(texte)
    quantite = m.group(1).strip() if m else _champ(champs, "quantite", "qte", "nombre de titres", "nominal")
    # Date d'exécution (pas la date d'édition)
    date = None
    m = MOTIFS_AVIS["date"].search(texte) or MOTIF_DATE_EXECUTION.search(texte) or MOTIF_DATE_OPERATION.search(texte)
    if m:
        date = m.group(1)
    else:
        valeur = _champ(champs, "execution", "negociation", "operation", "date", sauf=("edition", "reglement",
                                                                                        "valeur", "livraison"))
        trouve = re.search(_UNE_DATE, valeur or "")
        if trouve:
            date = trouve.group(1)
        else:
            for t in re.finditer(_UNE_DATE, texte):               # première date qui n'est pas une date d'édition
                if not MOTIF_DATE_ECARTEE.search(texte[max(0, t.start() - 40):t.start()]):
                    date = t.group(1)
                    break
    if not (isin and quantite and date):
        return None
    sens = MOTIF_SENS.search(texte)
    sens = sens.group(1) if sens else (_champ(champs, "sens", "operation", "nature") or "ACHAT")
    m = MOTIFS_AVIS["cours"].search(texte)
    cours, devise = (m.group(2).strip(), m.group(1) or m.group(3) or "") if m else \
        (_champ(champs, "cours", "prix", sauf=("devise",)) or "", _champ(champs, "devise") or "")
    devise = SYMBOLES.get(devise, devise.upper())
    m = MOTIFS_AVIS["montant"].search(texte) or MOTIFS_AVIS["montant_simple"].search(texte)
    montant = m.group(2).strip() if m else (_champ(champs, "montant net", "net a", "montant") or "")
    # Libellé : 1) intitulé explicite « Libellé : … » ; 2) le nom qui suit l'ISIN sur la même ligne
    # (« … FR0013380607 AM.C.C.40 UC.ETF C 2 473,90 ») ; 3) une case de tableau « Désignation ».
    m = MOTIFS_AVIS["libelle"].search(texte)
    libelle = m.group(1).strip() if m else _nom_apres_isin(texte, isin)
    if not libelle:
        case = _champ(champs, "libelle", "valeur", "titre", "designation", "instrument", sauf=("date", "code")) or ""
        libelle = _nom_apres_isin(case, isin) or case.split("\n")[0].strip()
    textes_frais = [x.group(2) for x in MOTIFS_AVIS["frais"].finditer(texte)]
    if not textes_frais:
        textes_frais = [v for k, v in champs.items() if any(x in k for x in ("courtage", "commission", "frais",
                                                                            "ttf", "taxe"))]
    frais = sum(v for v in convertir_nombres(pd.Series(textes_frais, dtype=object)) if v == v)
    if classer_type(sens) == "DIVIDENDE":
        montant, frais = _dividende_brut_et_retenues(texte, montant, frais)
    return [date, sens, isin, libelle[:60], quantite, cours, devise, f"{frais:.2f}" if frais else "", montant]


# Dividende : brut − retenues (retenue à la source, prélèvements) − frais = net
MOTIF_RETENUE = re.compile(
    r"(?:retenue\s*(?:[àa]\s*la\s*source)?|pr[ée]l[èe]vements?\s*(?:sociaux|forfaitaires?|[àa]\s*la\s*source|"
    r"obligatoires?|non\s*lib[ée]ratoires?)?|imp[ôo]ts?\s*(?:[ée]tranger|retenus?)?|withholding\s*tax|"
    r"tax\s*withheld|quellensteuer|kapitalertrags?steuer|solidarit[äa]tszuschlag|kirchensteuer|"
    r"csg|crds|\bps\b|pfu)\s*(?:\([^)]*\)\s*)?(?:\d+(?:[.,]\d+)?\s*%\s*)?[:=]?\s*-?\s*"
    r"(\d[\d\s .,]*\d|\d)", re.IGNORECASE)
MOTIF_DIV_BRUT = re.compile(r"(?:montant\s*brut|dividende\s*brut|brut|gross\s*amount|gross|bruttobetrag)"
                            r"\s*[:=]?\s*(\d[\d\s .,]*\d|\d)", re.IGNORECASE)
MOTIF_DIV_NET = re.compile(r"(?:net\s*(?:cr[ée]dit[ée]|[àa]\s*cr[ée]diter|per[çc]u|vers[ée]|pay[ée])|montant\s*net|"
                           r"net\s*amount|net\s*credited|nettobetrag|ausmachender\s*betrag)"
                           r"\s*[:=]?\s*(\d[\d\s .,]*\d|\d)", re.IGNORECASE)


def _premier_nombre(motif, texte):
    m = motif.search(texte)
    if not m:
        return None
    valeur = convertir_nombres(pd.Series([m.group(1).strip()])).iloc[0]
    return None if valeur != valeur else abs(float(valeur))


def _dividende_brut_et_retenues(texte, montant, frais):
    """Avis de dividende : (montant BRUT, retenues + frais). Les retenues sont lues à leurs
    intitulés (retenue à la source, prélèvements sociaux, Quellensteuer…) ; sinon, si le brut et le
    net sont écrits, la différence. Contrôle : brut − retenues − frais = net, au centime près ;
    si le contrôle échoue, la retenue « déduite » n'est pas inventée."""
    brut = _premier_nombre(MOTIF_DIV_BRUT, texte)
    net = _premier_nombre(MOTIF_DIV_NET, texte)
    retenues = 0.0
    for m in MOTIF_RETENUE.finditer(texte):
        valeur = convertir_nombres(pd.Series([m.group(1).strip()])).iloc[0]
        if valeur == valeur and 0 < valeur < (brut or float("inf")):
            retenues += float(valeur)
    if brut is None and net is not None and retenues:
        brut = net + retenues + (frais or 0)
    if brut is not None and net is not None:
        ecart = round(brut - net - (frais or 0), 2)
        if not retenues and 0 < ecart < 0.6 * brut:
            retenues = ecart                          # retenue non détaillée : brut − net
        elif retenues and abs(brut - retenues - (frais or 0) - net) > 0.02:
            retenues = ecart if 0 <= ecart < 0.6 * brut else retenues
    if brut is None:
        return montant, frais
    return f"{brut:.2f}", round((frais or 0) + retenues, 2)


_GRILLES_PDF = {}


def grille_pdf(brut):
    """Cellules d'un PDF : les tableaux qu'il contient (relevé d'opérations), sinon
    un avis d'opéré par page ; PDF image : reconnaissance de caractères.
    Lève PdfIllisible si rien n'est lisible. Résultat gardé en mémoire (la lecture
    d'un PDF image prend plusieurs secondes)."""
    import hashlib
    from . import images
    cle = hashlib.md5(brut).hexdigest()
    if cle not in _GRILLES_PDF:
        try:
            # photo ou capture d'écran : préparée (sens, perspective, éclairage, taille) puis mise
            # dans un PDF d'une page, lu comme un scan (src/images.py)
            _GRILLES_PDF[cle] = _grille_pdf(images.image_en_pdf(brut)[0] if images.est_image(brut) else brut)
        except Exception as erreur:
            _GRILLES_PDF[cle] = erreur
    resultat = _GRILLES_PDF[cle]
    if isinstance(resultat, Exception):
        raise resultat
    return [list(l) for l in resultat[0]], resultat[1]


def _grille_pdf(brut):
    from . import lecture_pdf
    pages = _pages_pdf(brut)
    texte_total = "".join(p["texte"] for p in pages)
    try:                       # mémorise toutes les lectures cohérentes (départage par le marché ensuite)
        for p in pages:
            lecture_pdf.lire_par_le_contenu(p["texte"])
    except Exception:
        pass
    texte_code = lecture_pdf.texte_illisible(texte_total)
    if len(texte_total.strip()) < 20 or texte_code:
        # PDF « image » (scan), ou texte « codé » illisible une fois extrait : reconnaissance de
        # caractères sur l'image des pages (src/ocr.py), si un moteur est installé
        from . import ocr
        if not ocr.disponible():
            raise PdfIllisible(MESSAGE_TEXTE_CODE if texte_code else MESSAGE_SCAN)
        lignes = []
        # 1re lecture rapide ; si rien de sûr : image redressée, contrastée, en plus haute résolution
        # seules les pages sans texte lisible passent par la reconnaissance ; les autres gardent leur texte
        a_lire = [i for i, p in enumerate(pages)
                  if len(p["texte"].strip()) < 20 or lecture_pdf.texte_illisible(p["texte"])] or None
        # (le coup d'œil en basse résolution sert seulement à choisir les pages, leur sens et la bande
        #  utile : ses chiffres ne sont jamais retenus, car une date mal lue, « 28/09/2028 » au lieu de
        #  « 28/09/2026 », n'est pas contrôlée par quantité × cours = montant)
        for reglage in ({}, {"echelle": 4, "pretraitement": True}):
            textes = ocr.texte_pdf(brut, pages=a_lire, **reglage)
            if a_lire:
                textes = [t if i in a_lire else pages[i]["texte"] for i, t in enumerate(textes)]
            texte_ocr = "\n".join(textes)
            lignes = _par_lignes(textes)            # relevé « une ligne par opération » (plusieurs opérations)
            if not lignes:
                lignes = [l for l in (lire_avis_opere(t) for t in textes) if l and _ligne_complete(l, texte_ocr)]
            if not lignes:
                lignes = _par_le_contenu(textes) or _par_un_modele(textes)
            if lignes:
                break
        especes = lecture_pdf.lire_mouvements_especes([{"texte": t} for t in textes]) if "textes" in dir() else []
        if not lignes:
            if especes:
                return [COLONNES_AVIS] + lecture_pdf.especes_en_lignes_avis(especes), "pdf_especes"
            raise PdfIllisible(MESSAGE_SCAN_OCR)
        return [COLONNES_AVIS] + lignes + lecture_pdf.especes_en_lignes_avis(especes), "pdf_ocr"
    return _lire_pages_texte(pages, texte_total)


def grille_depuis_textes(textes):
    """Même lecture qu'un PDF texte, à partir du texte déjà extrait de chaque page (sert au banc
    d'essai des textes de vrais documents, tests/donnees/portfolio_performance)."""
    from . import lecture_pdf
    pages = [{"texte": t, "paires": "", "tableaux": [], "tableaux_bruts": []} for t in textes]
    for p in pages:
        lecture_pdf.lire_par_le_contenu(p["texte"])
    return _lire_pages_texte(pages, "".join(textes))


def _tableau_fidele(tableau, texte_page, seuil=0.15):
    """Un « tableau » dessiné par des cadres décoratifs (avis Crédit Agricole fait avec Canva…)
    coupe les mots au milieu : « ACHAT COMPT » | « ANT ». Si plus de 15 % des mots des cellules
    n'existent pas tels quels dans le texte de la page, le tableau est écarté et le document
    est lu par son contenu."""
    mots_page = set(re.findall(r"\w+", texte_page or ""))
    mots = [m for ligne in tableau for c in ligne for m in re.findall(r"\w+", str(c or ""))
            if not m.isdigit()]
    if len(mots) < 10:
        return True
    return sum(m not in mots_page for m in mots) / len(mots) <= seuil


def _lire_pages_texte(pages, texte_total):
    """Lectures d'un PDF texte : les opérations sur titres (_lire_pages_titres), puis les mouvements
    d'espèces (versements, retraits, frais : lecture_pdf.lire_mouvements_especes), ajoutés aux lignes lues
    ou lus seuls quand le document ne contient aucune opération sur titres."""
    from . import lecture_pdf as _lp
    especes = _lp.lire_mouvements_especes(pages)
    try:
        grille, source = _lire_pages_titres(pages, texte_total)
    except PdfNonReconnu:
        if especes:
            return [COLONNES_AVIS] + _lp.especes_en_lignes_avis(especes), "pdf_especes"
        raise
    if especes and source == "pdf_tableau":
        # le tableau trouvé est le relevé d'espèces lui-même (Date | Désignation | Débit | Crédit, sans
        # quantité ni ISIN) : ses lignes sont les mouvements d'espèces déjà lus
        entete = " ".join(normaliser(c) for l in grille[:3] for c in l)
        if re.search(r"debit|credit|montant", entete) and not re.search(r"quantit|isin|cours|nombre", entete):
            return [COLONNES_AVIS] + _lp.especes_en_lignes_avis(especes), "pdf_especes"
    if especes and grille and grille[0] == COLONNES_AVIS:
        deja = {(l[0], l[1], l[8]) for l in grille[1:]}
        grille = grille + [l for l in _lp.especes_en_lignes_avis(especes) if (l[0], l[1], l[8]) not in deja]
    return grille, source


def _lire_pages_titres(pages, texte_total):
    """Les lectures successives d'un PDF texte (voir _grille_pdf)."""
    # 0. Relevé de portefeuille (positions et prix de revient) : un portefeuille de départ
    from . import lecture_pdf as _lp
    if _lp.est_un_releve_de_positions(texte_total):
        positions = _lp.lire_releve_positions(texte_total)
        if positions and all(p["date"] for p in positions):
            return [COLONNES_AVIS] + _lp.positions_en_lignes_avis(positions), "pdf_positions"
    # 1. Relevé : les tableaux (le plus large d'abord ; lignes de même largeur mises bout à bout)
    # (un vrai tableau d'opérations contient des dates sur plusieurs lignes)
    tableaux = [t for p in pages for t in p["tableaux"]
                if sum(any(MOTIF_DATE.match(str(c or "").strip()) for c in ligne) for ligne in t) >= 2
                and _tableau_fidele(t, p["texte"])]
    # plusieurs titres sur une même page (relevé d'opérations Bourse Direct…) : la lecture par
    # intitulés n'en verrait qu'un ; la lecture par le contenu les sépare
    nb_titres = len({code for code, _ in _lp.isins(texte_total)})
    if nb_titres == 1:
        # un seul titre mais exécuté en plusieurs fois (« Exécution fractionnée ») : autant d'opérations
        nb_titres = max(1, sum(1 for o in _lp.lire_par_le_contenu(texte_total) if o["sur"]))
    est_un_avis = re.search(r"avis\s*d['’]\s*op[ée]r|confirmation\s*d['’]\s*(?:ex[ée]cution|ordre)|"
                            r"avis\s*d['’]\s*ex[ée]cution|trade\s*confirmation", texte_total, re.IGNORECASE)
    if est_un_avis:
        lignes = [l for l in (lire_avis_opere(_avec_paires(p), p["tableaux_bruts"]) for p in pages) if l]
        if lignes and all(_ligne_complete(l, texte_total) for l in lignes) and len(lignes) >= nb_titres:
            return [COLONNES_AVIS] + lignes, "pdf_avis"
    if tableaux:
        largeur = max((len(t[0]) for t in tableaux), key=lambda l: sum(len(t) for t in tableaux if len(t[0]) == l))
        grille = []
        for t in tableaux:
            if len(t[0]) != largeur:
                continue
            for ligne in t:
                cellules = ["" if c is None else " ".join(str(c).split()) for c in ligne]
                if grille and cellules == grille[0]:            # en-tête répété sur chaque page
                    continue
                grille.append(cellules)
        grille = _sans_executions_detaillees(grille)
        grille = _avec_instruments_ibkr(grille, texte_total)
        if len(grille) >= 2:
            return grille, "pdf_tableau"
    # 2. Avis d'opéré lu par ses intitulés : une opération par page (ou par fichier), à condition
    #    d'être complet (sens écrit, cours ou montant d'un dividende) ; sinon on passe à la suite
    lignes = [l for l in (lire_avis_opere(_avec_paires(p), p["tableaux_bruts"]) for p in pages) if l]
    if not lignes:
        ligne = lire_avis_opere("\n".join(_avec_paires(p) for p in pages),
                                [t for p in pages for t in p["tableaux_bruts"]])
        lignes = [ligne] if ligne else []
    if lignes and all(_ligne_complete(l, texte_total) for l in lignes) and len(lignes) >= nb_titres:
        return [COLONNES_AVIS] + lignes, "pdf_avis"
    # 2 bis. Cas particuliers : souscription lors d'une opération sur titres, assurance-vie
    #        (valeur liquidative × nombre d'unités de compte = montant)
    operations = _lp.lire_cas_particuliers("\n".join(p["texte"] for p in pages))
    if operations:
        return [COLONNES_AVIS] + [_lp.en_ligne_avis(o) for o in operations], "pdf_contenu"
    # 3. Relevé « une ligne par opération » sans tableau reconnu (code, date, sens, quantité × cours = montant)
    lignes = _par_lignes([p["texte"] for p in pages])
    if lignes:
        return [COLONNES_AVIS] + lignes, "pdf_lignes"
    # 4. Avis d'opéré lu par son contenu, quel que soit le courtier : ISIN, date, et
    #    quantité × cours = montant (src/lecture_pdf.py)
    lignes = _par_le_contenu([p["texte"] for p in pages])
    if lignes:
        return [COLONNES_AVIS] + lignes, "pdf_contenu"
    # 5. Modèle appris : ce type de document a déjà été complété dans le formulaire
    lignes = _par_un_modele([p["texte"] for p in pages])
    if lignes:
        return [COLONNES_AVIS] + lignes, "pdf_modele"
    raise PdfNonReconnu(MESSAGE_NON_RECONNU)


def _sans_executions_detaillees(grille):
    """Tableau d'un relevé Interactive Brokers : une ligne par ordre (colonne Bourse / Exchange « - »),
    suivie de ses exécutions détaillées par bourse (mêmes symbole, date et heure ; quantités dont la somme
    est celle de l'ordre) : les exécutions sont retirées, ainsi que les lignes « Total » (sinon les
    quantités seraient comptées deux fois)."""
    def colonne(entete, *mots):
        return next((j for j, c in enumerate(entete) if any(m in normaliser(c) for m in mots)), None)
    for h, entete in enumerate(grille[:10]):
        c_sym = colonne(entete, "symbole", "symbol")
        c_date = colonne(entete, "date/heure", "date/time", "transaction")
        c_q = colonne(entete, "quantite", "quantity")
        c_place = colonne(entete, "bourse", "exchange")
        if None not in (c_sym, c_date, c_q, c_place):
            break
    else:
        return grille
    def quantite(ligne):
        try:
            return abs(float(str(ligne[c_q]).replace(",", "").replace(" ", "")))
        except (ValueError, IndexError):
            return None
    resultat, i = grille[:h + 1], h + 1
    while i < len(grille):
        ligne = grille[i]
        if str(ligne[0]).strip().lower().startswith("total"):
            i += 1
            continue
        resultat.append(ligne)
        q = quantite(ligne)
        suivant = i + 1
        if q and str(ligne[c_place]).strip() in ("-", "—", "–"):
            total, k = 0.0, i + 1
            while k < len(grille):
                autre = grille[k]
                if (autre[c_sym], autre[c_date]) != (ligne[c_sym], ligne[c_date]) or quantite(autre) is None:
                    break
                total += quantite(autre)
                if abs(total - q) < 1e-9:
                    suivant = k + 1
                    break
                if total > q:
                    break
                k += 1
        i = suivant
    return resultat


def _avec_instruments_ibkr(grille, texte):
    """Relevé IBKR : le symbole (« PAEJ ») devient le ticker Yahoo (« PAEJ.PA », d'après la place SBF du
    tableau « Informations instrument financier »), et une colonne « Libellé » reçoit la description
    (« AM P AP M AC AP EX JAP ETF-C »), utile pour classer l'ETF."""
    from . import lecture_pdf
    instruments = lecture_pdf.instruments_ibkr(texte)
    if not instruments:
        return grille
    for h, entete in enumerate(grille[:10]):
        c_sym = next((j for j, c in enumerate(entete) if normaliser(c) in ("symbole", "symbol")), None)
        if c_sym is not None:
            break
    else:
        return grille
    resultat = [list(l) for l in grille[:h]] + [list(grille[h]) + ["Libellé"]]
    for ligne in grille[h + 1:]:
        ligne = list(ligne)
        symbole = str(ligne[c_sym]).strip()
        info = instruments.get(symbole)
        if info:
            ligne[c_sym] = lecture_pdf.ticker_ibkr(symbole, instruments)
        resultat.append(ligne + [info["libelle"] if info else ""])
    return resultat


def _par_lignes(textes):
    """Relevé où chaque ligne porte une opération : retenu seulement si TOUTES les lignes
    d'opération (au moins deux) sont cohérentes."""
    from . import lecture_pdf
    texte = "\n".join(textes)
    operations = lecture_pdf.lire_lignes_operations(texte)
    if operations and all(o["sur"] for o in operations):
        instruments = lecture_pdf.instruments_ibkr(texte)        # relevé IBKR : ticker et libellé
        for o in operations:
            if o["isin"] in instruments:
                o["libelle"] = instruments[o["isin"]]["libelle"] or o["libelle"]
                o["isin"] = lecture_pdf.ticker_ibkr(o["isin"], instruments)
        return [lecture_pdf.en_ligne_avis(o) for o in operations]
    return []


def _par_un_modele(textes):
    from . import lecture_pdf
    operation = lecture_pdf.lire_avec_modele("\n".join(textes))
    return [lecture_pdf.en_ligne_avis(operation)] if operation and operation["sur"] else []


def _avec_paires(page):
    return page["texte"] + ("\n" + page["paires"] if page.get("paires") else "")


def _ligne_complete(ligne, texte):
    """Une opération lue par ses intitulés est retenue si son sens est écrit dans le document et
    si elle a un cours (ou, pour un dividende, un montant)."""
    date, sens, isin, libelle, quantite, cours, devise, frais, montant = ligne
    if not MOTIF_SENS.search(texte):
        return False
    from .lecture_pdf import date_plausible
    if not date_plausible(date) or pd.isna(pd.to_datetime(str(date).replace(".", "/").replace("-", "/"),
                                                          dayfirst=True, errors="coerce")):
        return False                              # date illisible ou dans le futur : mal lue
    # quantité × cours très loin du montant (obligation : nominal × cours en % ; lecture de travers) :
    # la lecture par le contenu, qui vérifie l'équation, prend le relais
    q, c, m = convertir_nombres(pd.Series([quantite, cours, montant]))
    if q == q and c == c and m == m and q and c and m and abs(abs(q) * abs(c) / abs(m) - 1) > 0.1:
        return False
    return bool(str(cours).strip()) or (classer_type(sens) == "DIVIDENDE" and bool(str(montant).strip()))


def _par_le_contenu(textes):
    """Opérations sûres lues par le contenu, page par page puis sur tout le document."""
    from . import lecture_pdf
    for morceaux in ([t for t in textes if t.strip()], ["\n".join(textes)]):
        operations = [o for t in morceaux for o in lecture_pdf.lire_par_le_contenu(t)]
        if operations and all(o["sur"] for o in operations):
            return [lecture_pdf.en_ligne_avis(o) for o in operations]
    return []


MESSAGE_NON_RECONNU = ("Opération non reconnue automatiquement dans ce PDF : complétez-la dans le formulaire "
                       "« Compléter l'opération » (les valeurs trouvées sont proposées).")


def nature_fichier(brut):
    """"pdf", "excel" ou "csv". Une photo ou capture d'écran (JPG, PNG…) est lue comme un PDF image."""
    from . import images
    if brut[:5] == b"%PDF-" or images.est_image(brut):
        return "pdf"
    return "excel" if brut[:2] == b"PK" else "csv"


def _grille(brut, feuille=None):
    """Toutes les cellules du fichier, sous forme de liste de lignes (textes)."""
    from . import images
    if brut[:5] == b"%PDF-" or images.est_image(brut):
        return grille_pdf(brut)
    if brut[:2] == b"PK":                                # .xlsx = archive ZIP
        try:
            feuille = feuille if feuille is not None else meilleure_feuille(brut)
            tableau = pd.read_excel(io.BytesIO(brut), sheet_name=feuille, header=None, dtype=object)
        except ImportError:
            raise ValueError("Pour lire un fichier Excel (.xlsx), installer openpyxl : "
                             "python -m pip install openpyxl. Ou l'enregistrer au format CSV.")
        grille = [["" if pd.isna(v) else str(v) for v in ligne] for ligne in tableau.itertuples(index=False)]
        return grille, "excel"
    texte = _texte(brut)
    from . import releves_courtiers
    if releves_courtiers.est_releve_ibkr(texte):          # relevé d'activité Interactive Brokers (CSV)
        return releves_courtiers.grille_ibkr(texte)
    return _lignes_csv(texte)


def detecter_ligne_entete(grille, limite=30):
    """Numéro (à partir de 0) de la ligne qui contient les titres de colonnes :
    parmi les premières lignes, la plus remplie qui contient surtout du texte."""
    meilleure, score_max = 0, -1
    for i, ligne in enumerate(grille[:limite]):
        cellules = [c.strip() for c in ligne if str(c).strip()]
        if len(cellules) < 2:
            continue
        textes = sum(1 for c in cellules if pd.isna(convertir_nombres(pd.Series([c]))[0]))
        if textes < len(cellules) * 0.6:
            continue                                     # plutôt une ligne de données
        if _ressemble_a_des_donnees(cellules) and score_max >= 0:
            continue                    # date ou ISIN : une ligne de données, même riche en texte (DEGIRO)
        if len(cellules) > score_max:
            meilleure, score_max = i, len(cellules)
    return meilleure


def _ressemble_a_des_donnees(ligne):
    """Une ligne qui contient une date ou un code ISIN n'est pas une ligne de titres."""
    return any(MOTIF_DATE.match(str(c).strip()) or isin_valide(c) for c in ligne)


def lire_tableau_brut(brut, feuille=None, ligne_entete=None):
    """Lit le fichier sans rien interpréter. Renvoie (tableau de textes, ligne d'en-tête utilisée).
    ligne_entete = -1 : le fichier n'a pas de ligne de titres (colonnes "Colonne 1", "Colonne 2"...)."""
    grille, _ = _grille(brut, feuille)
    if not any(any(str(c).strip() for c in ligne) for ligne in grille):
        raise ValueError("Le fichier est vide.")
    if ligne_entete is None:
        ligne_entete = detecter_ligne_entete(grille)
        premiere = next(i for i, l in enumerate(grille) if any(str(c).strip() for c in l))
        if _ressemble_a_des_donnees(grille[ligne_entete]) or \
                (ligne_entete == 0 and _ressemble_a_des_donnees(grille[premiere])):
            ligne_entete = -1
    if ligne_entete < 0:
        largeur = max(len(l) for l in grille)
        grille = [[f"Colonne {j + 1}" for j in range(largeur)]] + grille
        ligne_entete_effective = 0
    else:
        ligne_entete_effective = min(ligne_entete, len(grille) - 1)
    entete = [str(c).strip() or f"Colonne {j + 1}" for j, c in enumerate(grille[ligne_entete_effective])]
    vus = {}
    for j, nom in enumerate(entete):                     # noms en double : "Montant", "Montant (2)"
        vus[nom] = vus.get(nom, 0) + 1
        if vus[nom] > 1:
            entete[j] = f"{nom} ({vus[nom]})"
    largeur = len(entete)
    donnees = [(list(l) + [""] * largeur)[:largeur] for l in grille[ligne_entete_effective + 1:]]
    tableau = pd.DataFrame(donnees, columns=entete, dtype=object)
    tableau = _garder_le_bloc_principal(tableau)
    tableau = tableau[tableau.apply(lambda l: any(str(v).strip() for v in l), axis=1)]
    return tableau.reset_index(drop=True), ligne_entete


def _garder_le_bloc_principal(tableau):
    """Si la feuille contient un autre petit tableau à côté (résumé, notes), séparé
    par une colonne entièrement vide, on ne garde que le bloc le plus rempli."""
    remplies = tableau.apply(lambda c: c.astype(str).str.strip().ne("").sum())
    vides = [i for i, n in enumerate(remplies) if n == 0 and str(tableau.columns[i]).startswith("Colonne ")]
    if not vides:
        return tableau
    blocs, debut = [], 0
    for i in vides + [len(tableau.columns)]:
        if i > debut:
            blocs.append(list(range(debut, i)))
        debut = i + 1
    principal = max(blocs, key=lambda b: int(remplies.iloc[b].sum()))
    return tableau.iloc[:, principal]


# ======================================================================
# 2. Correspondance des colonnes
# ======================================================================
def _score_nom(nom_colonne, champ):
    """4 si le nom de la colonne est un nom reconnu pour ce champ, 3 s'il commence par lui, sinon 0."""
    n = normaliser(nom_colonne)
    for nom in NOMS_RECONNUS[champ]:
        if n == nom:
            return 4.0
    for nom in NOMS_RECONNUS[champ]:
        if n.startswith(nom + " "):
            return 3.0
    return 0.0


def _codes_numeriques(serie):
    """Vrai si la colonne contient des codes de titres numériques (005930, 2330, 0700) : 4 à 6 chiffres,
    sans décimale ni séparateur (revue du 26/11/2026 : la colonne Symbol de Samsung était prise pour les frais)."""
    valeurs = serie.astype(str).str.strip()
    valeurs = valeurs[(valeurs != "") & (valeurs.str.lower() != "nan")]
    return bool(len(valeurs)) and float(valeurs.str.fullmatch(r"\d{4,6}").mean()) >= 0.8


def profil_colonne(serie):
    """Ce que contient une colonne : part de dates, d'ISIN, de nombres, d'entiers..."""
    valeurs = serie.astype(str).str.strip()
    valeurs = valeurs[(valeurs != "") & (valeurs.str.lower() != "nan")]
    if valeurs.empty:
        return {"vide": True}
    nombres = convertir_nombres(valeurs)
    part = lambda masque: float(masque.mean()) if len(masque) else 0.0
    majuscules = valeurs.str.upper()
    avec_date = valeurs.str.match(MOTIF_DATE.pattern)
    dates = convertir_dates(valeurs[avec_date]) if avec_date.any() else pd.Series(dtype="datetime64[ns]")
    types = _par_valeur(valeurs, classer_type) != IGNORER
    devises = majuscules.isin(DEVISES)
    tickers = majuscules.str.match(MOTIF_TICKER.pattern) & nombres.isna() & ~types & ~devises
    return {
        "vide": False,
        "remplissage": len(valeurs) / max(len(serie), 1),
        "dates": part(dates.notna()) * part(avec_date),
        "isin": part(_par_valeur(valeurs, isin_valide)),
        "globaux": part(_par_valeur(valeurs, lambda v: convertir_code_global(v) is not None)),
        "tickers": part(tickers),
        "types": part(types),
        "devises": part(devises),
        "nombres": part(nombres.notna()),
        "entiers": part((nombres.dropna() % 1 == 0)),
        "moyenne": float(nombres.abs().mean()) if nombres.notna().any() else 0.0,
        "distincts": valeurs.nunique() / len(valeurs),
        "longueur": float(valeurs.str.len().mean()),
    }


def _score_contenu(p, champ):
    """Vraisemblance (0 à 5) qu'une colonne de profil p corresponde au champ, d'après son contenu."""
    if p.get("vide"):
        return 0.0
    texte = (1 - p["nombres"]) * (1 - p["dates"])
    if champ == "date":
        return 5 * p["dates"]
    if champ == "identifiant":
        return 6 * p["isin"] + 6 * p["globaux"] + 3 * p["tickers"] * texte
    if champ == "type":
        return 5 * p["types"] * (1 if p["distincts"] < 0.5 else 0.5)
    if champ == "devise":
        return 5 * p["devises"]
    if champ == "nom":
        return (3 * texte * (1 - p["isin"]) * (1 - p["globaux"]) * (1 - p["types"]) * (1 - p["devises"])
                * (1 - 0.4 * p["tickers"]) * min(1, p["longueur"] / 6) * p["remplissage"])
    return 0.0


def _coherence(tableau, q, prix, montant, frais):
    """Part des lignes où quantité × prix ± frais ≈ montant (écart < 1 %)."""
    Q = convertir_nombres(tableau[q]).abs()
    P = convertir_nombres(tableau[prix]).abs()
    M = convertir_nombres(tableau[montant]).abs()
    F = convertir_nombres(tableau[frais]).abs().fillna(0) if frais else 0.0
    valides = Q.notna() & P.notna() & M.notna() & (Q > 0) & (M > 0)
    if valides.sum() == 0:
        return 0.0
    brut = Q * P
    ok = ((brut - M).abs() <= 0.01 * M + 0.02) | ((brut + F - M).abs() <= 0.01 * M + 0.02) | \
         ((brut - F - M).abs() <= 0.01 * M + 0.02)
    return float(ok[valides].mean())


def proposer_correspondance(tableau_ou_colonnes):
    """Devine, pour chaque champ, la colonne du fichier qui lui correspond.

    - avec une simple liste de noms de colonnes : d'après les noms seulement ;
    - avec le tableau lu (lire_tableau_brut) : d'après les noms ET le contenu,
      puis la cohérence des nombres (quantité × prix ± frais = montant).

    Renvoie {champ: nom de colonne ou None}. Une colonne n'est utilisée qu'une fois.
    """
    if isinstance(tableau_ou_colonnes, pd.DataFrame):
        tableau = tableau_ou_colonnes
        colonnes = list(tableau.columns)
        profils = {c: profil_colonne(tableau[c]) for c in colonnes}
    else:
        tableau, colonnes, profils = None, list(tableau_ou_colonnes), None
    numeriques = ["quantite", "prix", "montant", "frais"]

    # 1. Les champs "texte" (date, titre, type, devise, nom) : nom de colonne + contenu
    candidats = []
    colonnes_utiles = [c for c in colonnes if normaliser(c) not in NOMS_EXCLUS]
    for champ in CHAMPS:
        for c in colonnes_utiles:
            nom = _score_nom(c, champ)
            if profils is None:
                score = nom
            elif champ in numeriques:
                p = profils[c]
                score = nom * (p.get("nombres", 0) >= 0.6) if not p.get("vide") else nom * 0.5
            else:
                p = profils[c]
                plausible = 1.0 if p.get("vide") else {
                    "date": p.get("dates", 0), "devise": p.get("devises", 0),
                    "type": 1.0,
                }.get(champ, 1 - p.get("nombres", 0))
                if champ == "identifiant" and nom >= 3 and _codes_numeriques(tableau[c]):
                    plausible = 1.0            # « Symbol » = 005930 (Séoul), 2330 (Taïwan), 0700 (Hong Kong)
                score = nom * max(plausible, 0.2) + _score_contenu(p, champ)
            if score >= 2:
                candidats.append((score, champ, c))
    proposition, prises = {champ: None for champ in CHAMPS}, set()
    for score, champ, c in sorted(candidats, key=lambda x: -x[0]):
        if proposition[champ] is None and c not in prises:
            proposition[champ] = c
            prises.add(c)
    if proposition["identifiant"] is None and proposition["nom"] is not None:
        proposition["identifiant"] = proposition["nom"]    # seul le nom du titre est donné (Fortuneo)
    if tableau is None:
        return proposition

    # 2. Les nombres sans nom parlant : on essaie les combinaisons et on garde
    #    celle où quantité × prix ± frais = montant tombe juste le plus souvent.
    restants = [f for f in numeriques if proposition[f] is None]
    libres = [c for c in colonnes_utiles if c not in prises and not profils[c].get("vide")
              and profils[c]["nombres"] >= 0.8 and profils[c]["dates"] < 0.5
              and _score_nom(c, "identifiant") < 3][:6]           # « Symbol » 005930 n'est pas un montant
    if restants and libres:
        meilleur, score_max = None, -math.inf
        for choix in itertools.product(libres + [None], repeat=len(restants)):
            utilises = [c for c in choix if c]
            if len(utilises) != len(set(utilises)):
                continue
            essai = dict(proposition, **dict(zip(restants, choix)))
            q, p_, m, f = (essai[k] for k in numeriques)
            score = 0.0
            if not q:
                score -= 5
            else:
                score += 2 * profils[q]["entiers"]
            if not p_ and not m:
                score -= 5
            if q and p_ and m:
                score += 6 * _coherence(tableau, q, p_, m, f)
            if f and (p_ or m):
                reference = profils[m]["moyenne"] if m else profils[p_]["moyenne"] * max(profils[q]["moyenne"] if q else 1, 1)
                score += 1 if profils[f]["moyenne"] < 0.05 * max(reference, 1e-9) else -2
            if q and p_ and not m and profils[p_]["entiers"] > profils[q]["entiers"]:
                score -= 1                               # le prix est rarement plus "entier" que la quantité
            score += 0.3 * len(utilises)
            if score > score_max:
                meilleur, score_max = dict(zip(restants, choix)), score
        proposition.update(meilleur or {})
    return proposition


def confiance(tableau, correspondance):
    """La correspondance est-elle assez sûre pour analyser sans demander ?
    Oui si les colonnes de nombres ont un nom parlant, ou si les chiffres sont cohérents."""
    q, p, m = (correspondance.get(k) for k in ("quantite", "prix", "montant"))
    if correspondance_complete(correspondance):
        return False
    noms_ok = _score_nom(q, "quantite") > 0 and ((p and _score_nom(p, "prix") > 0) or (m and _score_nom(m, "montant") > 0))
    coherent = bool(q and p and m and _coherence(tableau, q, p, m, correspondance.get("frais")) >= 0.8)
    date_ok = _score_nom(correspondance["date"], "date") > 0 or profil_colonne(tableau[correspondance["date"]]).get("dates", 0) >= 0.9
    return bool((noms_ok or coherent) and date_ok)


@functools.lru_cache(maxsize=4096)
def _classer_texte(texte_brut):
    if texte_brut.strip().upper() == "SOLDE":        # code exact du format du projet (pas « Ancien solde »)
        return "SOLDE"
    texte = normaliser(texte_brut)
    for type_, motif in _MOTIFS_TYPES.items():
        if motif.search(texte):
            return type_
    return IGNORER


def _par_valeur(valeurs, fonction):
    """valeurs.map(fonction), calculée une seule fois par valeur distincte (un relevé répète « ACHAT »
    des milliers de fois : l'import est plusieurs fois plus rapide)."""
    return valeurs.map({v: fonction(v) for v in valeurs.unique()})


def classer_type(valeur):
    """'Achat Comptant' -> ACHAT, 'Coupons/Dividende' -> DIVIDENDE, 'Versement' -> VERSEMENT,
    'Frais de garde' -> FRAIS, 'Virement' -> VIREMENT (sens d'après le signe du montant), sinon IGNORER."""
    return _classer_texte(str(valeur))


def correspondance_complete(correspondance):
    """Liste des champs obligatoires qui ne sont pas encore associés à une colonne."""
    manquants = [c for c in OBLIGATOIRES if not correspondance.get(c)]
    if not correspondance.get("prix") and not correspondance.get("montant"):
        manquants.append("prix")
    return manquants


# ======================================================================
# 3. Application : production du tableau standard
# ======================================================================
def appliquer_correspondance(tableau, correspondance, types=None, identifiants=None,
                             montant_inclut_frais=True):
    """Transforme le tableau brut en transactions au format du projet.

    correspondance : {champ: colonne} (voir proposer_correspondance)
    types          : {valeur du fichier: ACHAT / VENTE / DIVIDENDE / IGNORER}
                     (par défaut : classer_type) ; sans colonne "type", le signe de
                     la quantité décide (négative = vente)
    identifiants   : {valeur du fichier: ticker Yahoo} (ISIN ou noms convertis)
    montant_inclut_frais : le montant total est-il net des frais ? (achat = quantité
                     × prix + frais ; vente = quantité × prix − frais)

    Renvoie (transactions, rapport) ; rapport = {"ignorees": n, "hors_tableau": n,
    "erreurs": [{"n", "motif", "lignes"}]}. Les lignes sans date ni titre (total, note sous le
    tableau...) sont écartées sans erreur ; les autres colonnes du fichier sont ignorées.
    """
    manquants = correspondance_complete(correspondance)
    if manquants:
        raise ValueError("Colonne(s) à indiquer : " + ", ".join(CHAMPS[m] for m in manquants))
    col = lambda champ: tableau[correspondance[champ]] if correspondance.get(champ) else None

    df = pd.DataFrame(index=tableau.index)
    df["date"] = convertir_dates(col("date"))
    if correspondance.get("devise"):
        df["devise_fichier"] = col("devise").astype(str).str.strip().str.upper().replace({"GBX": "GBP"})
    identifiant = col("identifiant").astype(str).str.strip()
    df["identifiant"] = identifiant
    df["ticker"] = identifiant.map(lambda x: (identifiants or {}).get(x, x)).str.strip().str.upper()
    if correspondance.get("place"):                      # ticker "nu" + colonne de place : MC + XPAR -> MC.PA
        suffixes = col("place").map(suffixe_de_place)
        nus = df["ticker"].str.match(MOTIF_COURT.pattern) & suffixes.notna() & \
            ~identifiant.isin(list((identifiants or {}).keys()))
        # assemblage case par case : avec pandas 3 + pyarrow (application installée), une colonne de
        # texte « Arrow » refuse d'être additionnée à une colonne mixte (suffixes, avec des cases vides)
        df.loc[nus, "ticker"] = [str(t) + str(x) for t, x in zip(df.loc[nus, "ticker"], suffixes[nus])]
    df["nom"] = col("nom").astype(str).str.strip() if correspondance.get("nom") else identifiant
    quantite = convertir_nombres(col("quantite"))
    prix = convertir_nombres(col("prix")) if correspondance.get("prix") else None
    montant = convertir_nombres(col("montant")) if correspondance.get("montant") else None
    frais = convertir_nombres(col("frais")).abs().fillna(0.0) if correspondance.get("frais") else 0.0

    # Type d'opération
    if correspondance.get("type"):
        valeurs = col("type").astype(str).str.strip()
        dictionnaire = types or {}
        df["type"] = valeurs.map(lambda v: dictionnaire.get(v, classer_type(v)))
    else:
        df["type"] = "ACHAT"
        df.loc[quantite < 0, "type"] = "VENTE"
        if montant is not None:
            df.loc[(quantite.fillna(0) == 0) & (montant.abs() > 0), "type"] = "DIVIDENDE"

    # Mouvements d'espèces : « Virement » sans sens -> versement (montant positif) ou retrait (négatif)
    signe = montant if montant is not None else (prix if prix is not None else pd.Series(0.0, index=df.index))
    df.loc[df["type"] == "VIREMENT", "type"] = ["VERSEMENT" if s >= 0 else "RETRAIT"
                                                 for s in signe[df["type"] == "VIREMENT"].fillna(0.0)]
    sans_titre = identifiant.str.lower().isin(["", "nan", "none", "-", TICKER_ESPECES.lower(), "cash", "eur"])
    if not correspondance.get("type"):
        # sans colonne « type » : une ligne sans titre avec un montant est un versement (+) ou un retrait (−)
        sans_qte = quantite.fillna(0) == 0
        df.loc[sans_titre & sans_qte & (signe.fillna(0) > 0), "type"] = "VERSEMENT"
        df.loc[sans_titre & sans_qte & (signe.fillna(0) < 0), "type"] = "RETRAIT"
    else:
        # « Versement » ou « Retrait » d'un TITRE (assurance-vie : versement investi en unités de compte, retrait
        # obligatoire d'une action…) : c'est un achat ou une vente de titres, pas un mouvement d'espèces
        avec_titre = ~sans_titre & (quantite.fillna(0).abs() > 0)
        df.loc[avec_titre & (df["type"] == "VERSEMENT"), "type"] = "ACHAT"
        df.loc[avec_titre & (df["type"] == "RETRAIT"), "type"] = "VENTE"
    est_especes = df["type"].isin(TYPES_ESPECES)

    q = quantite.abs().fillna(0.0)
    m = montant.abs() if montant is not None else None
    f = frais if isinstance(frais, pd.Series) else pd.Series(frais, index=df.index)

    # Prix unitaire : donné directement, ou déduit du montant total
    if prix is not None:
        p = prix.abs()
    else:
        p = pd.Series(float("nan"), index=df.index)
    if m is not None:
        a_deduire = p.isna() & (q > 0)
        brut = m.copy()
        if montant_inclut_frais:
            brut = brut.where(df["type"] != "ACHAT", m - f).where(df["type"] != "VENTE", m + f)
        p = p.where(~a_deduire, brut / q.where(q > 0))

    # Dividendes : montant TOTAL reçu dans la colonne prix, quantité 0
    est_div = df["type"] == "DIVIDENDE"
    if m is not None:
        total_div = m.where(m.notna(), p * q.where(q > 0, 1))
    else:
        total_div = p * q.where(q > 0, 1)
    p = p.where(~est_div, total_div)
    q = q.where(~est_div, 0.0)

    # Espèces : montant dans la colonne prix, quantité 0, pas de frais (pour des FRAIS de compte, le montant
    # est parfois seulement dans la colonne « frais »)
    if est_especes.any():
        f_brut = f.copy()
        total_esp = (m if m is not None else pd.Series(float("nan"), index=df.index))
        total_esp = total_esp.where(total_esp.notna() & (total_esp > 0), p * q.where(q > 0, 1))
        total_esp = total_esp.where(total_esp.notna() & (total_esp > 0), f_brut.where(f_brut > 0))
        solde = df["type"] == "SOLDE"                 # solde saisi : le montant tel quel, 0 € compris
        total_esp = total_esp.where(~solde, (m if m is not None else p).fillna(p).fillna(0.0))
        p = p.where(~est_especes, total_esp)
        q = q.where(~est_especes, 0.0)
        f = f.where(~est_especes, 0.0)
        df.loc[est_especes, "ticker"] = TICKER_ESPECES
        # libellé : la désignation du fichier, sinon le type écrit (« Droits de garde »), sinon le type
        par_defaut = df["type"].map({"VERSEMENT": "Versement", "RETRAIT": "Retrait", "FRAIS": "Frais"})
        ecrit = col("type").astype(str).str.strip() if correspondance.get("type") else par_defaut
        ecrit = ecrit.where(~ecrit.str.upper().isin(TYPES_ESPECES + ["", "NAN", "NONE"]), par_defaut)
        nom_fichier = (col("nom").astype(str).str.strip() if correspondance.get("nom")
                       else pd.Series("", index=df.index))
        vide = nom_fichier.str.upper().isin(["", "NAN", "NONE", "-"])
        df.loc[est_especes, "nom"] = nom_fichier.where(~vide, ecrit)[est_especes]

    df["quantite"], df["prix"], df["frais"] = q, p, f

    # Lignes qui ne sont pas des opérations (total, note, commentaire sous le tableau) :
    # ni date ni titre -> simplement écartées, sans erreur
    hors_tableau = df["date"].isna() & df["identifiant"].str.lower().isin(["", "nan", "none"])
    rapport = {"ignorees": int(((df["type"] == IGNORER) & ~hors_tableau).sum()), "erreurs": [],
               "hors_tableau": int(hors_tableau.sum())}
    df = df[(df["type"] != IGNORER) & ~hors_tableau]
    controles = [
        (lambda d: d["date"].isna(), "date illisible"),
        (lambda d: d["prix"].isna(), "prix ou montant manquant"),
        (lambda d: (d["quantite"] <= 0) & ~d["type"].isin(["DIVIDENDE"] + TYPES_ESPECES), "quantité nulle"),
        (lambda d: d["ticker"].isin(["", "NAN", "NONE"]), "titre manquant"),
    ]
    for controle, message in controles:
        masque = controle(df)                          # recalculé après chaque suppression
        if masque.any():
            lignes = ", ".join(str(i + 1) for i in df.index[masque][:5]) + ("…" if masque.sum() > 5 else "")
            rapport["erreurs"].append({"n": int(masque.sum()), "motif": message, "lignes": lignes})
            df = df[~masque]
    df["quantite"] = df["quantite"].round(6)
    colonnes = COLONNES + (["devise_fichier"] if "devise_fichier" in df.columns else [])
    resultat = df[colonnes].sort_values("date", kind="stable").reset_index(drop=True)
    return resultat, rapport


def message_erreur(erreur):
    """{"n": 2, "motif": "date illisible", "lignes": "3, 7"} -> phrase en français."""
    return f"{erreur['n']} ligne(s) avec {erreur['motif']} (lignes {erreur['lignes']}) : ignorée(s)"


def en_csv(transactions):
    """Tableau standard -> fichier CSV au format du projet (octets)."""
    sortie = transactions[COLONNES].copy()
    sortie["date"] = sortie["date"].dt.strftime("%Y-%m-%d")
    return sortie.to_csv(index=False, float_format="%.6g").encode("utf-8")


# ======================================================================
# 4. Des codes ISIN et des noms vers les tickers Yahoo Finance
# ======================================================================
def nature_identifiant(valeur, tickers_connus=()):
    """Nature d'un identifiant de titre :
        'isin'   : code ISIN (FR0000121014)
        'ticker' : déjà un ticker Yahoo Finance (MC.PA, ou connu du référentiel comme AAPL)
        'global' : ticker Bloomberg / Google Finance / Reuters, traduisible (MC FP, EPA:MC, AAPL.O)
        'court'  : ticker sans place de cotation (MC, AIR, TSLA) : à identifier
        'nom'    : nom de société (à rechercher)."""
    texte = str(valeur).strip().upper()
    if MOTIF_ISIN.match(texte):
        return "isin"
    if texte in tickers_connus:
        return "ticker"
    if "." in texte and MOTIF_TICKER.match(texte) and texte[texte.rfind("."):] in SUFFIXES_YAHOO:
        return "ticker"
    if convertir_code_global(texte):
        return "global"
    if MOTIF_COURT.match(texte):
        return "court"
    return "nom"


def _chercher_yahoo(requete):
    """Résultats du moteur de recherche de Yahoo Finance : liste de dicts
    (symbol, shortname, longname, quoteType)."""
    try:
        import yfinance as yf
        if hasattr(yf, "Search"):
            return list(yf.Search(requete, max_results=8, news_count=0).quotes)
    except Exception:
        pass
    import json
    import urllib.parse
    import urllib.request
    adresse = ("https://query2.finance.yahoo.com/v1/finance/search?quotesCount=8&newsCount=0&q="
               + urllib.parse.quote(requete))
    demande = urllib.request.Request(adresse, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(demande, timeout=10) as reponse:
        return json.loads(reponse.read().decode("utf-8")).get("quotes", [])


def _meilleur_resultat(resultats, isin=None):
    """Choisit la cotation la plus pertinente : action ou fonds, place du pays de l'ISIN,
    puis cotation en euros (Paris, Francfort, Amsterdam, Milan), puis la première."""
    utiles = [r for r in resultats if r.get("symbol") and r.get("quoteType", "EQUITY") in
              ("EQUITY", "ETF", "MUTUALFUND", "INDEX")]
    if not utiles:
        return None
    # places secondaires (Cboe Europe, Londres « IOB », bourses régionales allemandes, EuroTLX) : cours peu
    # fiables ou en d'autres devises, et le même titre se retrouverait sur deux lignes ; écartées s'il existe
    # une autre cotation
    principales = [r for r in utiles if _suffixe(r["symbol"]) not in SUFFIXES_SECONDAIRES]
    utiles = principales or utiles
    ordre = SUFFIXE_PAR_PAYS.get(isin[:2], []) if isin else []
    ordre = ordre + [".PA", ".DE", ".AS", ".MI", ""]
    def rang(r):
        symbole = r["symbol"]
        suffixe = symbole[symbole.rfind("."):] if "." in symbole else ""
        return ordre.index(suffixe) if suffixe in ordre else len(ordre)
    return min(utiles, key=rang)


SUFFIXES_SECONDAIRES = set(places.PLACES_SECONDAIRES)


def _suffixe(symbole):
    symbole = str(symbole)
    return symbole[symbole.rfind("."):].upper() if "." in symbole else ""


def regrouper_cotations(transactions):
    """Un même titre acheté sous deux tickers (« MSE.PA » et « MSE.XC », Paris et Cboe Europe) : les lignes de
    la place secondaire sont ramenées sur la place principale quand le nom (ou la racine du ticker) est le même.
    Renvoie (transactions, {ancien ticker: nouveau})."""
    t = transactions.copy()
    tickers = [tk for tk in t["ticker"].astype(str).unique() if tk != TICKER_ESPECES]
    noms = t.groupby("ticker")["nom"].first().astype(str).str.upper().str.split().str.join(" ").to_dict()
    remplacements = {}
    for tk in tickers:
        if _suffixe(tk) not in SUFFIXES_SECONDAIRES:
            continue
        racine = tk[:tk.rfind(".")].upper()
        candidats = [a for a in tickers if a != tk and _suffixe(a) not in SUFFIXES_SECONDAIRES
                     and (a[:a.rfind(".")].upper() == racine if "." in a else a.upper() == racine
                          or noms.get(a) == noms.get(tk))]
        if not candidats:
            candidats = [a for a in tickers if a != tk and _suffixe(a) not in SUFFIXES_SECONDAIRES
                         and noms.get(a) and noms.get(a) == noms.get(tk)]
        if len(candidats) == 1:
            remplacements[tk] = candidats[0]
    if remplacements:
        t["ticker"] = t["ticker"].replace(remplacements)
    return t, remplacements


def _place_preferee(symbole, isin):
    """Vrai si le ticker est coté sur la place préférée pour cet ISIN (Paris pour un ISIN français, ou pour
    un ETF irlandais / luxembourgeois)."""
    preferees = SUFFIXE_PAR_PAYS.get(isin[:2], [])
    if not preferees:
        return True
    suffixe = symbole[symbole.rfind("."):] if "." in symbole else ""
    return suffixe == preferees[0]


def resoudre_identifiants(valeurs, noms=None, tickers_connus=(), chercher=None, memoire=True):
    """Pour chaque identifiant du fichier, propose un ticker Yahoo Finance.

    valeurs : identifiants distincts (tickers, codes ISIN ou noms)
    noms    : {identifiant: nom du titre} si le fichier contient aussi le nom
    chercher: fonction de recherche (remplaçable dans les tests)
    memoire : consulter puis enrichir la mémoire locale (src/base_titres.py)

    Renvoie un tableau : identifiant, nature, ticker proposé, nom trouvé, statut
    ("tel quel", "converti" (format Bloomberg, Google...), "trouvé", "introuvable").
    """
    chercher = chercher or _chercher_yahoo
    lignes = []
    for identifiant in valeurs:
        identifiant = str(identifiant).strip()
        # « ESEd », « BRK B », « ESE SBF » : symboles écrits à la façon du courtier
        valeur = normaliser_symbole_courtier(identifiant)
        if noms and identifiant in noms and valeur not in noms:
            noms = {**noms, valeur: noms[identifiant]}
        nature = nature_identifiant(valeur, tickers_connus)
        nom = (noms or {}).get(valeur, "")
        # un « libellé » qui n'est que le code lui-même (avis d'opéré sans désignation : le libellé vaut
        # l'ISIN) n'est pas un nom : le nom trouvé dans la base ou chez Yahoo le remplace
        if str(nom).strip().upper() in (valeur.upper(), identifiant.upper()) or MOTIF_ISIN.match(str(nom).strip().upper()):
            nom = ""
        ticker, statut = valeur.upper(), "tel quel"
        if nature == "global":
            ticker, statut = convertir_code_global(valeur), "converti"
        elif nature != "ticker":
            requetes = [valeur] + ([noms[valeur]] if noms and noms.get(valeur) and nature == "isin" else [])
            resultat = None
            # 1. D'abord la mémoire et la base locale de titres (rapide, et marche hors connexion)
            if memoire:
                try:
                    from . import base_titres
                    resultat = _meilleur_resultat(base_titres.chercher_localement(valeur),
                                                  valeur.upper() if nature == "isin" else None)
                except Exception:
                    resultat = None
            # 1 bis. Trouvé localement, mais sur une autre place que celle du pays de l'ISIN (ETF français
            #        connu seulement par la liste de Xetra : ESEE.DE au lieu de ESE.PA) : on demande aussi à
            #        Yahoo (avec Internet) la cotation de Paris ; hors connexion, la fiche locale est gardée
            if resultat and nature == "isin" and not resultat.get("table") and not _place_preferee(
                    resultat["symbol"], valeur.upper()):
                try:
                    en_ligne = _meilleur_resultat(chercher(valeur), valeur.upper())
                except Exception:
                    en_ligne = None
                if en_ligne and _place_preferee(en_ligne["symbol"], valeur.upper()):
                    resultat = {**en_ligne, "longname": en_ligne.get("longname") or resultat.get("longname")}
            # 2. Sinon, le moteur de recherche de Yahoo Finance
            for requete in ([] if resultat else requetes):
                try:
                    resultat = _meilleur_resultat(chercher(requete), valeur.upper() if nature == "isin" else None)
                except Exception:
                    resultat = None
                if resultat:
                    break
            if resultat:
                ticker = resultat["symbol"]
                nom = nom or resultat.get("longname") or resultat.get("shortname") or ""
                statut = "trouvé"
                if memoire and not resultat.get("local"):
                    try:                                 # on retient la réponse pour la prochaine fois
                        from . import base_titres
                        base_titres.memoriser(valeur, ticker, nom)
                    except Exception:
                        pass
            else:
                ticker, statut = ("" if nature == "isin" else valeur.upper()), "introuvable"
        if statut == "tel quel" and valeur != identifiant:
            statut = "converti"
        lignes.append({"identifiant": identifiant, "nature": nature, "ticker": ticker, "nom": nom, "statut": statut})
    return pd.DataFrame(lignes, columns=["identifiant", "nature", "ticker", "nom", "statut"])


def marche_des_candidats(tickers, debut):
    """Devises (d'après le suffixe) et cours historiques d'une liste de tickers candidats."""
    from pathlib import Path

    from .devises import devise_par_suffixe, normaliser as normaliser_devise, ticker_change
    from .market_data import obtenir_historique
    info = {t: normaliser_devise(devise_par_suffixe(t)) for t in tickers}
    changes = sorted({ticker_change(d) for d, _ in info.values() if d != "EUR"})
    cache = Path(__file__).resolve().parent.parent / "data" / "cache_candidats.csv"
    historique, _ = obtenir_historique(list(tickers) + changes, debut, chemin_cache=cache)
    return info, historique


def _ecart_median(lignes, cours, devise, facteur, taux):
    """Plus petit écart médian (en log) entre les prix du fichier et les cours d'un candidat,
    parmi les trois lectures possibles du prix (cotation, devise principale, euros)."""
    meilleur = math.inf
    for lecture in ("cotation", "devise", "euros"):
        ecarts = []
        for _, l in lignes.iterrows():
            reference = _valeur_au(cours, l["date"])
            if lecture == "cotation":
                lu = l["prix"]
            elif lecture == "devise":
                lu = l["prix"] / facteur
            else:
                t = 1.0 if devise == "EUR" else (_valeur_au(taux, l["date"]) if taux is not None else float("nan"))
                lu = l["prix"] * t / facteur
            if reference > 0 and lu > 0 and not math.isnan(lu):
                ecarts.append(abs(math.log(lu / reference)))
        if ecarts:
            meilleur = min(meilleur, float(pd.Series(ecarts).median()))
    return meilleur


def reconnaitre_par_les_prix(transactions, codes, tickers_connus=(), chercher=None, marche=marche_des_candidats):
    """Retrouve la place de cotation d'un ticker "nu" (MC, AIR, TTE, TSLA) : on essaie
    plusieurs places (New York, Paris, Francfort...) et on garde celle dont le cours
    correspond le mieux aux prix d'achat et de vente du fichier, à la date de chaque opération.

    Exemple : "MC" à 740 € en janvier 2024 -> MC.PA (LVMH, 740 €) et non MC (Moelis, 50 $).
    Renvoie {code: ticker Yahoo} pour les codes reconnus avec un écart médian < 15 %.
    """
    chercher = chercher or _chercher_yahoo
    bases = {}
    for t in tickers_connus:
        bases.setdefault(str(t).split(".")[0].upper(), []).append(t)
    candidats = {}
    for code in codes:
        liste = list(bases.get(code, []))
        try:
            liste += [r["symbol"] for r in chercher(code)[:5]
                      if r.get("symbol") and r.get("quoteType", "EQUITY") in ("EQUITY", "ETF")]
        except Exception:
            pass
        liste += [code + suffixe for suffixe in PLACES_A_ESSAYER]
        candidats[code] = list(dict.fromkeys(x.upper() for x in liste))
    tous = sorted({c for liste in candidats.values() for c in liste})
    if not tous:
        return {}
    debut = (transactions["date"].min() - pd.Timedelta(days=10)).strftime("%Y-%m-%d")
    # Sans cours du marché (pas d'Internet) : un code qui ne correspond qu'à UN titre connu en
    # local (fiche des titres, tables d'ISIN intégrées) est pris tel quel (« ESE » -> ESE.PA)
    sans_marche = {code: bases[code][0] for code in codes if len(set(bases.get(code, []))) == 1}
    try:
        info, historique = marche(tous, debut)
    except Exception:
        return sans_marche
    if historique is None or getattr(historique, "empty", True):
        return sans_marche
    trouves = {}
    for code, liste in candidats.items():
        lignes = transactions[(transactions["ticker"] == code) & transactions["type"].isin(["ACHAT", "VENTE"])]
        if lignes.empty:
            continue
        scores = []
        for rang, candidat in enumerate(liste):
            if candidat not in historique.columns or historique[candidat].dropna().empty:
                continue
            devise, facteur = info.get(candidat, ("EUR", 1.0))
            taux = historique.get(f"EUR{devise}=X")
            scores.append((_ecart_median(lignes, historique[candidat], devise, facteur, taux), rang, candidat))
        if not scores:
            continue
        meilleur = min(scores)[0]
        # À écart presque égal (même titre coté à Paris et à Francfort), on garde l'ordre de préférence
        proches = [s for s in scores if s[0] <= meilleur + 0.02]
        ecart, _, candidat = min(proches, key=lambda s: s[1])
        if ecart < math.log(1.15):
            trouves[code] = candidat
    return trouves


# ======================================================================
# Lecture directe (fichier déjà au format du projet, ou presque)
# ======================================================================
def tickers_depuis_isin(transactions, chercher=None):
    """Fichier au format du projet dont la colonne « ticker » contient des codes ISIN (« FR0011550185 ») :
    chaque ISIN devient le ticker Yahoo Finance du titre (« ESE.PA »), trouvé dans la base locale (tables
    d'ISIN intégrées, base des titres, mémoire), sinon par la recherche de Yahoo Finance (avec Internet).
    Sans cela, le titre n'est pas reconnu : nom affiché = ISIN, région et secteur devinés. Un ISIN introuvable
    reste tel quel (Yahoo Finance donne parfois quand même son cours). Le nom vide ou égal au code est
    remplacé par le nom trouvé."""
    codes = sorted({tk for tk in transactions["ticker"].astype(str) if MOTIF_ISIN.match(tk.strip().upper())})
    if not codes:
        return transactions
    try:
        resolution = resoudre_identifiants(codes, chercher=chercher)
    except Exception:
        return transactions
    trouves = {r["identifiant"]: (r["ticker"], r["nom"]) for _, r in resolution.iterrows()
               if r["statut"] != "introuvable" and r["ticker"]}
    if not trouves:
        return transactions
    t = transactions.copy()
    anciens = t["ticker"].astype(str).str.strip().str.upper()
    t["nom"] = [trouves[a][1] if a in trouves and trouves[a][1] and _est_un_code(n, a) else n
                for a, n in zip(anciens, t["nom"])]
    t["ticker"] = [trouves[a][0] if a in trouves else tk for a, tk in zip(anciens, t["ticker"])]
    return t


def _est_un_code(nom, ticker):
    """Vrai si le « nom » d'un titre n'est en fait qu'un code : vide, ISIN ou le ticker lui-même."""
    texte = str(nom or "").strip().upper()
    return not texte or texte in ("NAN", "NONE") or bool(MOTIF_ISIN.match(texte)) or texte == str(ticker).upper()


def lire_directement(brut):
    """Essaie de lire le fichier sans aide : renvoie les transactions standard, ou
    lève ValueError si une colonne obligatoire n'est pas reconnue.
    Les fichiers qui contiennent des codes ISIN passent aussi par l'assistant."""
    tableau, _ = lire_tableau_brut(brut)
    correspondance = proposer_correspondance(tableau)
    manquants = correspondance_complete(correspondance)
    if manquants:
        raise ValueError(
            f"Colonne(s) manquante(s) ou non reconnue(s) : {', '.join(CHAMPS[m] for m in manquants)}. "
            f"Colonnes lues : {', '.join(map(str, tableau.columns))}. "
            "Le fichier doit contenir les colonnes date, type, ticker, nom, quantite, prix, frais "
            "(un modèle est téléchargeable dans la barre latérale du tableau de bord)."
        )
    transactions, rapport = appliquer_correspondance(tableau, correspondance, montant_inclut_frais=True)
    transactions = tickers_depuis_isin(transactions)
    if rapport["erreurs"] or rapport["ignorees"]:
        raise ValueError("Certaines lignes n'ont pas pu être lues : "
                         + " ; ".join(message_erreur(e) for e in rapport["erreurs"])
                         + (f" ; {rapport['ignorees']} ligne(s) d'un type non reconnu" if rapport["ignorees"] else ""))
    return transactions


# ======================================================================
# 5. Devises : vérifier les prix avec les vrais cours et les reconvertir
# ======================================================================
# Convention du projet : le prix d'un achat ou d'une vente est dans l'unité
# de cotation du titre (dollars pour Apple, pence pour Londres), les frais en
# euros. Beaucoup de relevés bancaires donnent au contraire des montants déjà
# convertis en euros. Pour chaque titre, on compare le prix du fichier au vrai
# cours de clôture du jour, selon trois lectures possibles :
#     "cotation" : prix dans l'unité de cotation (ex. 4 000 pence)
#     "devise"   : prix dans la devise principale (ex. 40,00 livres)
#     "euros"    : prix converti en euros (ex. 46,50 €)
# et on garde la lecture qui colle le mieux au marché.
ECART_TOLERE = 0.25            # au-delà de 25 % d'écart avec le cours du jour : alerte


def _valeur_au(serie, date):
    serie = serie.dropna()
    if serie.empty or date < serie.index[0] - pd.Timedelta(days=7):
        return float("nan")
    return float(serie.asof(date))


def harmoniser_devises(transactions, info_devises, historique, mode="auto"):
    """Ramène les prix dans l'unité de cotation de chaque titre.

    info_devises : {ticker: (devise, facteur)} (src/devises.py)
    historique   : cours de clôture (tickers) et taux de change (EURxxx=X), par date
    mode         : "auto" (d'après les cours), "cotation" (rien à convertir) ou "euros"
                   (tous les montants du fichier sont en euros)

    Renvoie (transactions corrigées, rapport) ; rapport = {"conversions": [{ticker, lecture}],
    "alertes": [{ticker, lignes, ecart}], "verifie": bool}.
    """
    t = transactions.copy()
    rapport = {"conversions": [], "alertes": [], "verifie": historique is not None}
    colonne_devise = "devise_fichier" in t.columns
    for ticker, lignes in t.groupby("ticker"):
        devise, facteur = info_devises.get(ticker, ("EUR", 1.0))
        change = f"EUR{devise}=X"
        if ticker == TICKER_ESPECES:                     # versements, retraits, frais : en euros
            continue
        echanges = lignes[lignes["type"].isin(["ACHAT", "VENTE"])]
        cours = historique[ticker] if historique is not None and ticker in historique.columns else None
        taux_serie = historique[change] if historique is not None and change in historique.columns else None

        def taux_du(date):
            if devise == "EUR":
                return 1.0
            return _valeur_au(taux_serie, date) if taux_serie is not None else float("nan")

        lectures = {"cotation": lambda p, d: p,
                    "devise": lambda p, d: p / facteur,
                    "euros": lambda p, d: p * taux_du(d) / facteur}
        possibles = ["cotation"] if devise == "EUR" and facteur == 1.0 else ["cotation", "devise", "euros"]
        if facteur == 1.0 and "devise" in possibles:
            possibles.remove("devise")                   # identique à "cotation"
        if mode == "cotation":
            possibles = ["cotation"]
        elif mode == "euros" and devise != "EUR":
            possibles = ["euros"]
        if colonne_devise and mode == "auto":            # la colonne "Devise" du fichier restreint les lectures
            devises_lignes = set(echanges["devise_fichier"].dropna())
            if devises_lignes == {"EUR"} and devise != "EUR":
                possibles = ["euros"]
            elif devises_lignes == {devise}:
                possibles = [x for x in possibles if x != "euros"]

        # Écart (en log) entre le prix lu et le cours du jour, pour chaque lecture
        ecarts = {}
        if cours is not None:
            for lecture in possibles:
                valeurs = []
                for _, l in echanges.iterrows():
                    reference = _valeur_au(cours, l["date"])
                    lu = lectures[lecture](l["prix"], l["date"])
                    if reference > 0 and lu > 0 and not math.isnan(lu):
                        valeurs.append(abs(math.log(lu / reference)))
                if valeurs:
                    ecarts[lecture] = float(pd.Series(valeurs).median())
        if ecarts:
            choix = min(ecarts, key=ecarts.get)
            if ecarts[choix] > math.log(1 + ECART_TOLERE):
                choix = "cotation" if "cotation" in possibles else possibles[0]
            # Par prudence, on ne convertit que si l'autre lecture est nettement meilleure (> 2 %)
            # (ex. le franc suisse vaut presque un euro : les deux lectures sont proches)
            elif choix != "cotation" and "cotation" in ecarts and ecarts["cotation"] - ecarts[choix] < 0.02:
                choix = "cotation"
        else:
            choix = possibles[0] if len(possibles) == 1 else "cotation"

        if choix != "cotation":
            index = lignes.index
            t.loc[index, "prix"] = [lectures[choix](p, d) for p, d in zip(lignes["prix"], lignes["date"])]
            rapport["conversions"].append({"ticker": ticker, "lecture": choix, "devise": devise})

        # Contrôle qualité : prix très éloignés du cours du jour (mauvais ticker, division d'actions...)
        if cours is not None:
            douteuses = []
            for i, l in t.loc[echanges.index].iterrows():
                reference = _valeur_au(cours, l["date"])
                if reference > 0 and l["prix"] > 0 and abs(math.log(l["prix"] / reference)) > math.log(1 + ECART_TOLERE):
                    douteuses.append((i + 1, l["prix"] / reference - 1))
            if douteuses:
                rapport["alertes"].append({"ticker": ticker, "lignes": len(douteuses),
                                           "ecart": float(pd.Series([e for _, e in douteuses]).median())})
    if colonne_devise:
        t = t.drop(columns="devise_fichier")
    return t, rapport


# Places « jumelles » : un même pays, deux marchés, et des relevés qui ne disent pas lequel (« KRX » = Séoul,
# KOSPI ou KOSDAQ). Si Yahoo n'a aucun cours pour l'un, on essaie l'autre (revue du 26/11/2026).
PLACES_JUMELLES = {".KS": ".KQ", ".KQ": ".KS", ".TW": ".TWO", ".TWO": ".TW"}


def _a_des_cours(ticker):
    try:
        import yfinance as yf
        return not yf.Ticker(ticker).history(period="1mo").empty
    except Exception:
        return False


def corriger_places_jumelles(transactions, historique, a_des_cours=_a_des_cours):
    """Remplace 247540.KS par 247540.KQ (KOSDAQ) quand Yahoo n'a aucun cours pour le premier mais en a pour le
    second. Sans Internet (historique None) : rien n'est changé. Renvoie (transactions, {ancien: nouveau})."""
    if historique is None or transactions.empty:
        return transactions, {}
    changes = {}
    for tk in transactions["ticker"].unique():
        suffixe = tk[tk.rfind("."):] if "." in str(tk) else ""
        if suffixe not in PLACES_JUMELLES:
            continue
        serie = historique[tk] if tk in getattr(historique, "columns", []) else None
        if serie is not None and serie.notna().any():
            continue
        autre = tk[: -len(suffixe)] + PLACES_JUMELLES[suffixe]
        if a_des_cours(autre):
            changes[tk] = autre
    if changes:
        transactions = transactions.assign(ticker=transactions["ticker"].replace(changes))
    return transactions, changes


def _ticker_par_code_chiffre(code):
    """« 005930 » (ou « 5930 ») -> « 005930.KS » si un seul titre connu (tables d'actions et d'ETF, base locale)
    a ce code ; sinon None."""
    code = str(code).strip()
    if not code.isdigit():
        return None
    try:
        from . import base_titres
        tickers = {t for t, _ in list(base_titres.ISIN_ACTIONS.values()) + list(base_titres.ISIN_ETF.values())}
        try:
            tickers |= set(base_titres.lire_titres().index)
        except Exception:
            pass
    except Exception:
        return None
    trouves = {t for t in tickers if "." in str(t) and str(t).split(".")[0].lstrip("0") == code.lstrip("0")
               and str(t).split(".")[0].isdigit()}
    principaux = {t for t in trouves if t[t.rfind("."):] not in SUFFIXES_SECONDAIRES}
    exacts = {t for t in principaux if t.split(".")[0] == code}
    for groupe in (exacts, principaux):
        if len(groupe) == 1:
            return groupe.pop()
    return None


def donnees_de_marche(transactions, chemin_cache=None):
    """Devises et cours historiques nécessaires à harmoniser_devises (connexion Internet)."""
    from pathlib import Path

    from .devises import detecter_devises, devises_etrangeres, ticker_change
    from .market_data import obtenir_historique
    tickers = sorted(tk for tk in transactions["ticker"].unique() if tk != TICKER_ESPECES)
    info = detecter_devises(tickers)
    changes = [ticker_change(d) for d in devises_etrangeres(info)]
    debut = (transactions["date"].min() - pd.Timedelta(days=10)).strftime("%Y-%m-%d")
    cache = chemin_cache or Path(__file__).resolve().parent.parent / "data" / "cache_import.csv"
    historique, _ = obtenir_historique(tickers + changes, debut, chemin_cache=cache)
    return info, historique


# ======================================================================
# Tout en une fois
# ======================================================================
def importer_automatiquement(brut, chercher=None, marche=donnees_de_marche):
    """Enchaîne toutes les étapes sans intervention.

    Renvoie un dictionnaire :
        "sur"          : vrai si le résultat est fiable (sinon ouvrir l'assistant)
        "transactions" : transactions au format du projet (ou None)
        "resume"       : ce que l'outil a compris (pour l'afficher)
        "raison"       : pourquoi ce n'est pas sûr (si "sur" est faux)
    """
    resume = {}
    try:
        tableau, ligne = lire_tableau_brut(brut)
    except Exception as erreur:
        return {"sur": False, "transactions": None, "resume": resume, "raison": str(erreur)}
    correspondance = proposer_correspondance(tableau)
    resume["correspondance"] = correspondance
    resume["sans_entete"] = ligne < 0
    if nature_fichier(brut) == "pdf":
        resume["source_pdf"] = grille_pdf(brut)[1]          # déjà lu : résultat gardé en mémoire
    else:
        from . import releves_courtiers
        if releves_courtiers.est_releve_ibkr(_texte(brut)) if nature_fichier(brut) == "csv" else False:
            resume["releve_ibkr"] = dict(releves_courtiers.IGNOREES)
    if not confiance(tableau, correspondance):
        manquants = correspondance_complete(correspondance)
        raison = ("Colonne(s) non reconnue(s) : " + ", ".join(CHAMPS[m] for m in manquants)) if manquants \
            else "Colonnes reconnues, mais sans certitude sur les quantités, prix et montants."
        return {"sur": False, "transactions": None, "resume": resume, "raison": raison}
    ordre, ambigu = ordre_des_dates(tableau[correspondance["date"]])
    resume["ordre_dates"], resume["dates_ambigues"] = ordre, ambigu

    # Codes ISIN et noms -> tickers
    colonne_id = correspondance["identifiant"]
    identifiants = [v for v in tableau[colonne_id].astype(str).str.strip().unique()
                    if v and v != "nan" and v.upper() not in (TICKER_ESPECES, "CASH", "-")]
    noms = {}
    if correspondance.get("nom"):
        for v, n in zip(tableau[colonne_id].astype(str).str.strip(), tableau[correspondance["nom"]].astype(str)):
            if v and n.strip() and n != "nan":
                noms.setdefault(v, n.strip())
    from .analyse import charger_referentiel
    connus = set(charger_referentiel().index)
    natures = {v: nature_identifiant(v, connus) for v in identifiants}
    if correspondance.get("nom") == colonne_id:          # colonne de libellés (Fortuneo) : « LVMH » est un nom
        natures = {v: n if n == "isin" else "nom" for v, n in natures.items()}
    a_chercher = [v for v in identifiants if natures[v] in ("isin", "nom", "global")]
    courts = [v for v in identifiants if natures[v] == "court"]
    correspondances_titres, noms_trouves = {}, {}

    # Tickers sans place de cotation (MC, AIR, TSLA) : identifiés grâce aux cours du marché
    # Codes chiffrés connus (005930 = Samsung à Séoul, 2330 = TSMC à Taïwan) : sans Internet et sans essayer
    # les places européennes (revue du 26/11/2026)
    for c in list(courts):
        connu = _ticker_par_code_chiffre(c)
        if connu:
            correspondances_titres[c] = connu
            courts.remove(c)
    if courts:
        provisoire, _ = appliquer_correspondance(tableau, correspondance)
        restants = [c for c in courts if (provisoire["ticker"] == c.upper()).any()]   # sans colonne "place"
        try:
            from . import base_titres
            racines = connus | set(base_titres.lire_titres().index) | \
                {t for t, _ in list(base_titres.ISIN_ETF.values()) + list(base_titres.ISIN_ACTIONS.values())}
        except Exception:
            racines = connus
        reconnus = reconnaitre_par_les_prix(provisoire, [c.upper() for c in restants], racines, chercher=chercher)
        for c in restants:
            if c.upper() in reconnus:
                correspondances_titres[c] = reconnus[c.upper()]
            else:
                a_chercher.append(c)                      # sinon : moteur de recherche
        resume["tickers_reconnus"] = sum(1 for c in restants if c.upper() in reconnus)

    if a_chercher:
        resolution = resoudre_identifiants(a_chercher, noms, connus, chercher=chercher)
        resume["titres_convertis"] = int(resolution["statut"].isin(["trouvé", "converti"]).sum())
        if (resolution["statut"] == "introuvable").any():
            return {"sur": False, "transactions": None, "resume": resume,
                    "raison": "Titre(s) introuvable(s) : " + ", ".join(resolution.loc[resolution["statut"] == "introuvable", "identifiant"])}
        correspondances_titres.update(dict(zip(resolution["identifiant"], resolution["ticker"])))
        noms_trouves = {tk: n for tk, n in zip(resolution["ticker"], resolution["nom"]) if n}

    transactions, rapport = appliquer_correspondance(tableau, correspondance, identifiants=correspondances_titres)
    if rapport["erreurs"] or transactions.empty:
        return {"sur": False, "transactions": None, "resume": resume,
                "raison": " ; ".join(message_erreur(e) for e in rapport["erreurs"]) or "Aucune transaction lue."}
    # Noms officiels (Yahoo Finance) à la place des libellés abrégés des avis d'opéré (« AM.C.C.40 UC.ETF C »)
    # (et dans tous les cas, un « nom » qui n'est que le code ISIN ou le ticker)
    if noms_trouves:
        tout_remplacer = not correspondance.get("nom") or resume.get("source_pdf") in (
            "pdf_avis", "pdf_ocr", "pdf_contenu", "pdf_modele", "pdf_lignes")
        transactions["nom"] = [noms_trouves.get(tk, n) if tout_remplacer or _est_un_code(n, tk) else n
                               for tk, n in zip(transactions["ticker"], transactions["nom"])]
    # « SAMSUNG ELECTRONICS CO LTD (005930 KRX) » -> nom « SAMSUNG ELECTRONICS CO LTD » (le code est devenu le ticker)
    transactions["nom"] = [re.sub(r"\s*\([^()]*\)\s*$", "", str(n)) if convertir_code_global(n) == tk else n
                           for tk, n in zip(transactions["ticker"], transactions["nom"])]
    resume["ignorees"] = rapport["ignorees"]

    # Devises : vérification avec les cours du marché (si Internet est disponible)
    try:
        info, historique = marche(transactions)
    except Exception:
        info, historique = {}, None
    transactions, resume["places_corrigees"] = corriger_places_jumelles(transactions, historique)
    if resume["places_corrigees"]:
        try:
            info, historique = marche(transactions)       # cours du bon marché (KOSDAQ au lieu de KOSPI…)
        except Exception:
            pass
    if resume.get("source_pdf") in ("pdf_contenu", "pdf_ocr", "pdf_avis"):
        # Avis d'opéré lu par son contenu : si plusieurs lectures étaient cohérentes, le cours du
        # marché ce jour-là départage (src/lecture_pdf.py)
        from . import lecture_pdf
        isin_par_ticker = {ticker: code for code, ticker in correspondances_titres.items() if isin_valide(code)}
        transactions, resume["arbitrages"] = lecture_pdf.arbitrer_par_le_marche(transactions, historique,
                                                                                isin_par_ticker)
    transactions, rapport_devises = harmoniser_devises(transactions, info, historique)
    if str(resume.get("source_pdf", "")).startswith("pdf"):
        from . import lecture_pdf
        resume["controles_pdf"] = lecture_pdf.controles(tableau if resume.get("source_pdf") != "pdf_tableau" else None,
                                                        transactions)
    resume["devises"] = rapport_devises
    resume["operations"] = len(transactions)
    resume["titres"] = int(transactions["ticker"].nunique())
    return {"sur": True, "transactions": transactions, "resume": resume, "raison": ""}
