"""
annuaire.py — Annuaire mondial des titres, hors connexion : plus de 60 000 actions et ETF.

Un avis d'opéré désigne souvent une société peu connue par son seul code ISIN. L'annuaire (assets/annuaire.csv.gz,
construit par construire_annuaire.py à partir de FinanceDatabase, licence MIT) donne son ticker Yahoo Finance, son
nom, son pays et son secteur sans Internet. Il est consulté après les tables du projet et la base locale
(src/base_titres.py), et avant le moteur de recherche de Yahoo Finance.
"""

import functools
import re
from pathlib import Path

import pandas as pd

FICHIER = Path(__file__).resolve().parent.parent / "assets" / "annuaire.csv.gz"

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
    "Egypt": "Égypte", "Monaco": "France", "Isle of Man": "Royaume-Uni", "Jersey": "Royaume-Uni", "Guernsey": "Royaume-Uni",
}


@functools.lru_cache(maxsize=1)
def table():
    """L'annuaire entier, indexé par code ISIN (lu une seule fois, à la première recherche)."""
    if not FICHIER.exists():
        return pd.DataFrame(columns=["ticker", "nom", "pays", "secteur", "genre"])
    return pd.read_csv(FICHIER, dtype=str, keep_default_na=False).set_index("isin")


@functools.lru_cache(maxsize=1)
def _par_ticker():
    t = table()
    return t[~t["ticker"].duplicated()].reset_index().set_index("ticker")


def _cle_nom(nom):
    """Nom comparable : sans ponctuation ni forme juridique (« Air Liquide S.A. » -> « AIR LIQUIDE »)."""
    nom = re.sub(r"[^A-Z0-9 ]", " ", str(nom).upper().replace("&", " AND "))
    nom = re.sub(r"\b(?:S A|SA|SE|AG|NV|N V|PLC|INC|CORP|CORPORATION|LTD|LIMITED|CO|COMPANY|HOLDINGS?|GROUP|GROUPE|SPA|S P A|AB|ASA|OYJ|KGAA|THE|"
                 r"REGISTERED SHARES?|REG SHS?|NAMENS AKTIEN|INHABER AKTIEN|ORDINARY SHARES?|COMMON STOCK|O N|PORT|NOM)\b", " ", nom)
    return " ".join(nom.split())


@functools.lru_cache(maxsize=1)
def _par_nom():
    noms = {}
    for isin, nom in zip(table().index, table()["nom"]):
        noms.setdefault(_cle_nom(nom), []).append(isin)
    return noms


def _resultat(isin):
    ligne = table().loc[isin]
    return {"symbol": ligne["ticker"], "longname": ligne["nom"], "quoteType": "ETF" if ligne["genre"] == "E" else "EQUITY", "local": True, "annuaire": True}


def chercher(identifiant):
    """Résultats (même format que la recherche Yahoo) pour un code ISIN, sinon pour un nom exact. [] si inconnu."""
    cle = str(identifiant).strip().upper()
    if cle in table().index:
        return [_resultat(cle)]
    if re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}\d", cle) or len(_cle_nom(cle)) < 4:
        return []
    return [_resultat(isin) for isin in _par_nom().get(_cle_nom(cle), [])[:5]]


@functools.lru_cache(maxsize=1)
def _noms_comparables():
    t = _par_ticker()
    return pd.Series([_cle_nom(n) for n in t["nom"]], index=t.index)


def suggerer(texte, combien=6):
    """Titres dont le nom contient tous les mots tapés (« air liq », « world »), au format de la recherche Yahoo : nom exact
    d'abord, puis les noms qui commencent ainsi, puis les plus courts ; les cotations hors bourse américaines en dernier."""
    mots = _cle_nom(texte).split() or re.sub(r"[^A-Z0-9 ]", " ", str(texte).upper()).split()
    if len("".join(mots)) < 2:
        return []
    noms = _noms_comparables()
    for mot in mots:
        noms = noms[noms.str.contains(r"\b" + re.escape(mot), regex=True)]
    cle = " ".join(mots)
    derive = re.compile(r"\b(?:CDR|LEVERAGE|LEVERAGED|ADR|ADRS|SPONSOR|SPONSORED|DEPOSITARY|YIELD|[23]X)\b")
    ordre = sorted(noms.items(), key=lambda x: (bool(re.fullmatch(r"[A-Z]{4}[YF]", x[0]) or derive.search(x[1])), x[1] != cle, not x[1].startswith(cle), len(x[1])))
    return [{**_resultat(_par_ticker().loc[ticker, "isin"]), "pays": _par_ticker().loc[ticker, "pays"]} for ticker, _ in ordre[:combien]]


def fiche(ticker):
    """{nom, pays, secteur, genre} d'un ticker Yahoo, ou None : classe une société que les tables du projet ignorent."""
    if ticker not in _par_ticker().index:
        return None
    ligne = _par_ticker().loc[ticker]
    return {"nom": ligne["nom"], "pays": ligne["pays"], "secteur": ligne["secteur"], "genre": ligne["genre"]}
