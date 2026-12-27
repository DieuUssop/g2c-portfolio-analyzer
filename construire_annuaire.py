"""
construire_annuaire.py — Refait l'annuaire mondial des titres (assets/annuaire.csv.gz).

    python construire_annuaire.py                        -> télécharge la base et refait l'annuaire
    python construire_annuaire.py dossier_deja_telecharge

Source : FinanceDatabase (https://github.com/JerBouma/FinanceDatabase, licence MIT), environ 125 000 actions et
33 000 ETF du monde entier. On garde une ligne par code ISIN : la cotation principale (place du pays de la
société), le nom, le pays, le secteur. L'application s'en sert hors connexion pour reconnaître une société peu
connue d'après l'ISIN de l'avis d'opéré (src/annuaire.py). À relancer une ou deux fois par an.
"""

import sys
import tempfile
import urllib.request
from pathlib import Path

import pandas as pd

from src import annuaire, places
from src.classement import normaliser_secteur
from src.import_fichier import SUFFIXE_PAR_PAYS, isin_valide

SOURCE = "https://github.com/JerBouma/FinanceDatabase/raw/main/compression/"
SECONDAIRES = set(places.PLACES_SECONDAIRES) | {".SG", ".BE", ".DU", ".HM", ".HA", ".MU", ".F"}


def _telecharger():
    dossier = Path(tempfile.mkdtemp())
    for nom in ("equities.parquet", "etfs.parquet"):
        print("Téléchargement de", nom)
        urllib.request.urlretrieve(SOURCE + nom, dossier / nom)
    return dossier


def _rang(ligne):
    """Cotation préférée d'un ISIN : cotée, place du pays de l'ISIN, puis zone euro, puis les autres."""
    ticker, isin = ligne["symbol"], ligne["isin"]
    suffixe = ticker[ticker.rfind("."):] if "." in ticker else ""
    ordre = SUFFIXE_PAR_PAYS.get(isin[:2], []) + [".PA", ".DE", ".AS", ".MI", ".L", ""]
    return (bool(ligne["delisted"]), suffixe in SECONDAIRES, ordre.index(suffixe) if suffixe in ordre else 50, len(ticker))


def construire(dossier):
    actions = pd.read_parquet(dossier / "equities.parquet", columns=["symbol", "name", "country", "sector", "isin", "delisted"])
    etf = pd.read_parquet(dossier / "etfs.parquet", columns=["symbol", "name", "isin", "delisted"])
    actions["genre"], etf["genre"], etf["country"], etf["sector"] = "A", "E", "", ""
    colonnes = ["symbol", "name", "country", "sector", "isin", "delisted", "genre"]
    t = pd.concat([actions[colonnes].astype(object), etf[colonnes].astype(object)]).fillna("")
    t = t[(t["isin"] != "") & (t["symbol"] != "") & (t["name"] != "")]
    t = t[t["isin"].map(isin_valide)]
    t["rang"] = [_rang(l) for _, l in t[["symbol", "isin", "delisted"]].iterrows()]
    t = t.sort_values("rang", kind="stable").drop_duplicates("isin")
    sortie = pd.DataFrame({
        "isin": t["isin"], "ticker": t["symbol"], "nom": t["name"].str.replace(r"\s+", " ", regex=True).str.strip().str[:60],
        "pays": t["country"].map(lambda p: annuaire.PAYS_ANGLAIS.get(p, "")), "secteur": t["sector"].map(normaliser_secteur), "genre": t["genre"]})
    sortie = sortie.sort_values("isin").reset_index(drop=True)
    sortie.to_csv(annuaire.FICHIER, index=False, encoding="utf-8", compression={"method": "gzip", "mtime": 1})
    return sortie


if __name__ == "__main__":
    tableau = construire(Path(sys.argv[1]) if len(sys.argv) > 1 else _telecharger())
    print(f"{len(tableau)} titres ({(tableau['genre'] == 'E').sum()} ETF) dans {annuaire.FICHIER}, {annuaire.FICHIER.stat().st_size / 1e6:.1f} Mo")
