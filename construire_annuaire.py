"""
construire_annuaire.py — Refait l'annuaire mondial des titres (assets/annuaire.csv.gz).

    python construire_annuaire.py                        -> télécharge la base et refait l'annuaire
    python construire_annuaire.py dossier_deja_telecharge

Source : FinanceDatabase (https://github.com/JerBouma/FinanceDatabase, licence MIT), environ 125 000 actions et
33 000 ETF du monde entier. On garde une ligne par cotation : ticker Yahoo Finance, ISIN, nom, pays, secteur. Les lignes
d'un même ISIN se suivent, la cotation principale en premier. L'application s'en sert hors connexion pour reconnaître
un titre d'après son ISIN, son ticker ou son nom (src/annuaire.py). À relancer une ou deux fois par an.
"""

import re
import sys
import tempfile
import urllib.request
from pathlib import Path

import pandas as pd

from src import annuaire, places
from src.classement import normaliser_secteur
from src.import_fichier import cle_isin, isin_valide

SOURCE = "https://github.com/JerBouma/FinanceDatabase/raw/main/compression/"

# Certificats américains dont la base ne donne pas l'ISIN (elle indique celui de l'action d'origine)
ISIN_DES_ADR = {
    "ASML": "USN070592100", "AZN": "US0463531089", "BIDU": "US0567521085", "BTI": "US1104481072", "BUD": "US03524A1088",
    "NIO": "US62914V1061", "NOK": "US6549022043", "NTES": "US64110W1027", "RIO": "US7672041008", "RYAAY": "US7835132033",
    "SBSW": "US82575P1075", "SHEL": "US7802593050", "TEVA": "US8816242098", "TTE": "US89151E1091",
}


# Taille de la société (capitalisation) : départage les homonymes, « Micron » est d'abord Micron Technology
TAILLES = {"Mega Cap": "6", "Large Cap": "5", "Mid Cap": "4", "Small Cap": "3", "Micro Cap": "2", "Nano Cap": "1"}


def _telecharger():
    dossier = Path(tempfile.mkdtemp())
    for nom in ("equities.parquet", "etfs.parquet"):
        print("Téléchargement de", nom)
        urllib.request.urlretrieve(SOURCE + nom, dossier / nom)
    return dossier


def isin_depuis_cusip(cusip, pays):
    """ISIN d'un titre américain ou canadien : code du pays, CUSIP, clé de contrôle (« 803054204 » -> US8030542042, l'ADR de SAP).
    Une lettre en 7e ou 8e place désigne une obligation de la société (« 84921RAB6 », Spotify), pas son action."""
    if not re.fullmatch(r"\d[0-9A-Z]{5}\d\d\d", cusip):
        return ""
    code = ("CA" if pays == "Canada" else "US") + cusip
    return code + cle_isin(code)


def _isin_de_la_ligne(symbole, isin, cusip, pays, nom=""):
    """L'ISIN du titre réellement coté sous ce symbole. Pour un certificat (ADR), la base donne l'ISIN de l'action
    d'origine : le CUSIP de la ligne américaine permet de retrouver celui du certificat. Un CDR (Toronto), un CEDEAR (Buenos Aires)
    ou un BDR (São Paulo) ne vaut qu'une fraction de l'action : il ne garde pas son ISIN."""
    isin = isin if isin_valide(isin) else ""
    if "." in symbole:
        fraction = re.search(r"\bCDR\b", nom) and not isin.startswith("CA") or symbole.endswith(".BA") and pays != "Argentina" and not isin.startswith("AR") or \
            symbole.endswith(".SA") and pays != "Brazil" and not isin.startswith("BR")
        return "" if fraction else isin
    if symbole in ISIN_DES_ADR:
        return ISIN_DES_ADR[symbole]
    if isin[2:11] == cusip:
        return isin
    return isin_depuis_cusip(cusip, "Canada" if isin.startswith("CA") else "" if isin else pays) or isin


def _devise(symbole, devise):
    """La devise de la cotation, seulement si elle diffère de celle de la place. La base écrit « GBP » pour Londres sans
    dire s'il s'agit de livres ou de pence : la règle de la place (pence) est gardée."""
    habituelle = places.devise(symbole)
    if not re.fullmatch(r"[A-Z]{3}", devise) or devise in ("GBP", "ZAC", habituelle.upper()):
        return ""
    return devise


COUVERT = re.compile(r"HEDG|\bHDG\b", re.I)
PART_ECRITE = re.compile(r"\b(?:USD|EUR|GBP|CHF)\)? ?\(?(?:ACC|DIST|INC|A\b)", re.I)


def _corriger_les_fonds(t):
    """Un même code ISIN sous des noms qui se contredisent : « iShares $ High Yield » rangé avec « iShares € High Yield », une part « USD (Dist) »
    avec la part « EUR Hedged ». Les cotations minoritaires perdent ce code. Si les autres noms sont seulement moins précis, ils prennent le bon."""
    fonds = t[(t["genre"] == "E") & (t["isin"] != "")]
    monnaies, premiers = fonds["nom"].map(annuaire.monnaie_des_obligations), fonds.assign(rang=[annuaire.rang(*l) for l in zip(fonds["ticker"], fonds["isin"], fonds["pays"], fonds["genre"], fonds["radie"])])
    for _, groupe in premiers.sort_values("rang", kind="stable").groupby("isin"):
        if len(groupe) < 2:
            continue
        ecrites = monnaies[groupe.index][lambda m: m != ""]
        if ecrites.nunique() > 1:
            nombre = ecrites.value_counts()
            retenue = next(m for m in ecrites if nombre[m] == nombre.max())                   # à égalité : le nom de la cotation principale
            t.loc[ecrites.index[ecrites != retenue], "isin"] = ""
        couverts = groupe.index[groupe["nom"].str.contains(COUVERT)]
        autres = groupe.index.difference(couverts)
        if len(couverts) and len(autres):
            contraires = [i for i in autres if PART_ECRITE.search(groupe.at[i, "nom"])]
            intrus = contraires and len(couverts) <= len(autres)                                # la part couverte n'est là que par erreur
            t.loc[couverts if intrus else contraires, "isin"] = ""
            if not intrus:
                t.loc[autres.difference(contraires), "nom"] = groupe.loc[couverts, "nom"].mode()[0]


def construire(dossier):
    actions = pd.read_parquet(dossier / "equities.parquet", columns=["symbol", "name", "country", "sector", "currency", "isin", "cusip", "market_cap", "delisted"])
    etf = pd.read_parquet(dossier / "etfs.parquet", columns=["symbol", "name", "currency", "isin", "delisted"])
    actions["genre"], etf["genre"], etf["country"], etf["sector"], etf["cusip"], etf["market_cap"] = "A", "E", "", "", "", ""
    colonnes = ["symbol", "name", "country", "sector", "currency", "isin", "cusip", "market_cap", "delisted", "genre"]
    t = pd.concat([actions[colonnes].astype(object), etf[colonnes].astype(object)]).fillna("")
    t["symbol"] = t["symbol"].str.strip().str.upper()
    for ecrit, yahoo in ((r"^([A-Z]+)\^([A-Z])$", r"\1-P\2"), (r"^([A-Z]+)\.([ABCU])$", r"\1-\2"), (r"^([A-Z0-9]+)\.([A-Z]+)\.(V|TO|CN)$", r"\1-\2.\3")):
        t["symbol"] = t["symbol"].str.replace(ecrit, yahoo, regex=True)                      # actions de préférence, classes : à la façon de Yahoo
    t = t[t["symbol"].str.match(r"^[A-Z0-9][A-Z0-9.&\-]*$") & (t["name"] != "")].sort_values(["delisted", "isin"], ascending=[True, False], kind="stable").drop_duplicates("symbol")
    t["pays"] = t["country"].map(lambda p: annuaire.PAYS_ANGLAIS.get(p, ""))
    sortie = pd.DataFrame({
        "ticker": t["symbol"], "isin": [_isin_de_la_ligne(*l) for l in zip(t["symbol"], t["isin"], t["cusip"], t["country"], t["name"])],
        "nom": t["name"].str.replace(r"\s+", " ", regex=True).str.strip().str[:90], "pays": t["pays"], "secteur": t["sector"].map(normaliser_secteur),
        "genre": t["genre"], "devise": [_devise(*l) for l in zip(t["symbol"], t["currency"])], "radie": t["delisted"].map(lambda d: "1" if d is True else ""),
        "taille": t["market_cap"].map(TAILLES).fillna("")})
    sortie["origine"] = [donne if isin_valide(donne) and donne != isin else "" for donne, isin in zip(t["isin"], sortie["isin"])]        # certificat : l'ISIN de l'action
    sortie = sortie.reset_index(drop=True)
    _corriger_les_fonds(sortie)
    # pays, secteur et taille d'une société : les mêmes sur toutes ses cotations
    for c in ("pays", "secteur", "taille"):
        connus = sortie[(sortie["isin"] != "") & (sortie[c] != "")].drop_duplicates("isin").set_index("isin")[c]
        sortie[c] = sortie[c].where(sortie[c] != "", sortie["isin"].map(connus).fillna(""))
    sortie["rang"] = [annuaire.rang(*l) for l in zip(sortie["ticker"], sortie["isin"], sortie["pays"], sortie["genre"], sortie["radie"])]
    sortie = sortie.sort_values(["isin", "rang"], kind="stable")[annuaire.COLONNES].reset_index(drop=True)
    sortie.to_csv(annuaire.FICHIER, index=False, encoding="utf-8", compression={"method": "gzip", "mtime": 1})
    return sortie


if __name__ == "__main__":
    t = construire(Path(sys.argv[1]) if len(sys.argv) > 1 else _telecharger())
    print(f"{len(t)} cotations, {t.loc[t['isin'] != '', 'isin'].nunique()} codes ISIN, dans {annuaire.FICHIER} "
          f"({annuaire.FICHIER.stat().st_size // 1024} Ko)")
