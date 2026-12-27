"""
devises.py — Gestion des titres cotés dans une autre devise que l'euro.

Problème : une action américaine (Apple, "AAPL") est cotée en dollars.
Pour l'additionner à des actions françaises, il faut tout convertir en
euros, au taux de change DU JOUR concerné :
    - un achat de 2023 est converti au taux de change de 2023 ;
    - la valeur d'aujourd'hui est convertie au taux d'aujourd'hui.

Conséquence intéressante : la performance d'un titre étranger en euros
combine DEUX effets, la variation du cours ET la variation de la devise.
Une action américaine qui monte de 10 % en dollars peut ne rien rapporter
en euros si le dollar a baissé de 10 % face à l'euro : c'est le RISQUE DE
CHANGE.

Convention du fichier de transactions :
    - "prix" (prix unitaire ou montant de dividende) est saisi dans la
      devise de cotation du titre, telle qu'affichée par Yahoo Finance
      (dollars pour AAPL, pence pour les actions de Londres "...L") ;
    - "frais" est toujours en euros (frais facturés par un courtier français).

Taux de change Yahoo Finance : "EURUSD=X" = nombre de dollars pour 1 euro.
    prix en euros = prix en dollars / taux EURUSD
"""

from pathlib import Path

import pandas as pd

from . import places

CHEMIN_CACHE_DEVISES = Path(__file__).resolve().parent.parent / "data" / "cache_devises.csv"

# Devise selon le suffixe du ticker Yahoo (utilisé si Yahoo ne répond pas).
# Table unique des places : src/places.py (revue du 26/11/2026 : Séoul, Taïwan, Johannesburg… manquaient).
SUFFIXES = {s: v[0] for s, v in places.PLACES_COTATION.items() if s}
SUFFIXES.update(places.PLACES_SECONDAIRES)
INDICES_CONNUS = {
    "^FCHI": "EUR", "^STOXX50E": "EUR", "^GDAXI": "EUR",
    "^GSPC": "USD", "^IXIC": "USD", "^DJI": "USD", "^FTSE": "GBP", "^N225": "JPY",
}


SUFFIXE_NON_COTE = ".NC"             # société non cotée, SCPI… : ticker propre à l'application


def sans_cotation(ticker):
    """Titre sans ticker boursier : resté sous son code ISIN, ou enregistré comme non coté (« MA-SOCIETE.NC »)."""
    import re
    return str(ticker).endswith(SUFFIXE_NON_COTE) or bool(re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}\d", str(ticker)))


def ticker_non_cote(nom):
    """« Ma Société SAS » -> « MA-SOCIETE-SAS.NC »."""
    import re
    import unicodedata
    sans_accents = unicodedata.normalize("NFKD", str(nom)).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Z0-9]+", "-", sans_accents.upper()).strip("-")[:24].strip("-") + SUFFIXE_NON_COTE


def devise_par_suffixe(ticker):
    """Devise probable d'après le code du ticker (sans Internet)."""
    if ticker in INDICES_CONNUS:
        return INDICES_CONNUS[ticker]
    if sans_cotation(ticker):
        return "EUR"                 # suivi au prix des avis, ramené en euros à l'import
    from . import annuaire             # CSPX.L cote en dollars à Londres ; sinon la devise de la place (pas de suffixe : New York, USD)
    return annuaire.devise(ticker)


def normaliser(devise):
    """Renvoie (devise, facteur). Les actions de Londres sont cotées en
    PENCE (GBp) : 1 250 GBp = 12,50 GBP, d'où un facteur de 0,01."""
    if devise in places.SOUS_UNITES:           # pence de Londres, cents de Johannesburg, agorot de Tel-Aviv
        return places.SOUS_UNITES[devise]
    return (devise or "EUR").upper(), 1.0


def _devise_de_la_base(ticker):
    """Devise enregistrée dans la base locale de titres (utile hors connexion)."""
    try:
        from . import base_titres
        fiches = base_titres.lire_titres()
        if ticker in fiches.index and fiches.at[ticker, "devise"]:
            return fiches.at[ticker, "devise"]
    except Exception:
        pass
    return None


def detecter_devises(tickers):
    """Devise de chaque ticker : {ticker: (devise, facteur)}.

    On interroge Yahoo Finance (information exacte), avec un cache pour ne
    pas le refaire à chaque lancement. En cas d'échec : règle du suffixe.
    """
    cache = {}
    if CHEMIN_CACHE_DEVISES.exists():
        tableau = pd.read_csv(CHEMIN_CACHE_DEVISES)
        cache = dict(zip(tableau["ticker"], tableau["devise"]))

    brutes = {}
    from .market_data import internet_disponible
    en_ligne = None
    for ticker in tickers:
        if sans_cotation(ticker):
            brutes[ticker] = "EUR"
            continue
        if ticker in cache:
            brutes[ticker] = cache[ticker]
            continue
        en_ligne = internet_disponible() if en_ligne is None else en_ligne
        try:
            if not en_ligne:
                raise ConnectionError("hors connexion")      # devise déduite plus bas, sans attendre Yahoo
            import yfinance as yf
            brutes[ticker] = yf.Ticker(ticker).fast_info["currency"]
        except Exception:
            brutes[ticker] = _devise_de_la_base(ticker) or devise_par_suffixe(ticker)
        cache[ticker] = brutes[ticker]

    try:
        CHEMIN_CACHE_DEVISES.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame({"ticker": list(cache), "devise": list(cache.values())}).to_csv(
            CHEMIN_CACHE_DEVISES, index=False)
    except OSError:
        pass
    return {t: normaliser(d) for t, d in brutes.items()}


def devises_etrangeres(info_devises):
    """Liste des devises autres que l'euro présentes dans le portefeuille."""
    return sorted({d for d, _ in info_devises.values() if d != "EUR"})


def ticker_change(devise):
    """Code Yahoo du taux de change : 'USD' -> 'EURUSD=X'."""
    return f"EUR{devise}=X"


def _taux_aligne(taux_hist, devise, dates):
    """Taux de change de la devise pour chaque date demandée (dernier connu)."""
    serie = taux_hist[devise].dropna().sort_index()
    if serie.empty:
        raise ValueError(f"Aucun taux de change disponible pour {devise}.")
    aligne = serie.reindex(serie.index.union(pd.DatetimeIndex(dates).unique())).ffill().bfill()
    return aligne.reindex(dates)


def convertir_prix_historiques(prix_hist, info_devises, taux_hist):
    """Convertit en euros chaque colonne de cours cotée dans une devise étrangère."""
    resultat = prix_hist.copy()
    for ticker in resultat.columns:
        devise, facteur = info_devises.get(ticker, ("EUR", 1.0))
        if devise == "EUR" and facteur == 1.0:
            continue
        if devise == "EUR":
            resultat[ticker] = resultat[ticker] * facteur
            continue
        taux = _taux_aligne(taux_hist, devise, resultat.index)
        resultat[ticker] = resultat[ticker] * facteur / taux
    return resultat


def convertir_cours(prix, info_devises, taux_actuels):
    """Convertit en euros les derniers cours {ticker: cours}."""
    resultat = {}
    for ticker, cours in prix.items():
        devise, facteur = info_devises.get(ticker, ("EUR", 1.0))
        resultat[ticker] = cours * facteur if devise == "EUR" else cours * facteur / taux_actuels[devise]
    return resultat


def convertir_transactions(transactions, info_devises, taux_hist):
    """Convertit en euros les prix des transactions, au taux du jour de l'opération (et, pour un
    dividende, ses retenues : la colonne frais d'une ligne DIVIDENDE est dans la devise du dividende ;
    les frais de courtage des achats et ventes sont, eux, déjà en euros).

    Deux colonnes sont ajoutées pour garder une trace : "devise" et
    "prix_devise" (le prix d'origine, tel que saisi).
    """
    t = transactions.copy()
    t["devise"] = t["ticker"].map(lambda x: info_devises.get(x, ("EUR", 1.0))[0])
    t["prix_devise"] = t["prix"]
    t["taux_change"] = 1.0                     # 1 € = taux_change unités de la devise, le jour de l'opération
    for devise in t["devise"].unique():
        masque = t["devise"] == devise
        facteurs = t.loc[masque, "ticker"].map(lambda x: info_devises[x][1])
        if devise == "EUR":
            t.loc[masque, "prix"] = t.loc[masque, "prix"] * facteurs
            continue
        taux = _taux_aligne(taux_hist, devise, pd.DatetimeIndex(t.loc[masque, "date"]))
        t.loc[masque, "prix"] = t.loc[masque, "prix"].to_numpy() * facteurs.to_numpy() / taux.to_numpy()
        t.loc[masque, "taux_change"] = taux.to_numpy()
        # dividende : les retenues (colonne frais) sont prélevées dans la devise du dividende
        div = masque & (t["type"] == "DIVIDENDE")
        if div.any():
            taux_div = _taux_aligne(taux_hist, devise, pd.DatetimeIndex(t.loc[div, "date"]))
            t.loc[div, "frais"] = (t.loc[div, "frais"].to_numpy()
                                   * t.loc[div, "ticker"].map(lambda x: info_devises[x][1]).to_numpy()
                                   / taux_div.to_numpy())
    return t


def ramener_a_une_cotation(transactions, vers, info_devises, taux_hist):
    """Opérations d'un même titre passées sur deux bourses (vers = {ticker: ticker gardé}, même code ISIN) : elles prennent le ticker gardé, et
    leur prix est converti dans sa devise, au taux du jour de l'opération."""
    t = transactions.copy()
    for ancien, garde in vers.items():
        lignes = t["ticker"] == ancien
        jours = pd.DatetimeIndex(t.loc[lignes, "date"])

        def en_euros(ticker):                                            # euros pour 1 de cours affiché, chaque jour
            devise, facteur = info_devises.get(ticker, ("EUR", 1.0))
            return facteur if devise == "EUR" else facteur / _taux_aligne(taux_hist, devise, jours).to_numpy()
        rapport = pd.Series(en_euros(ancien) / en_euros(garde), index=t.index[lignes])
        t.loc[lignes, "prix"] = t.loc[lignes, "prix"] * rapport
        retenues = lignes & (t["type"] == "DIVIDENDE")                   # celles d'un dividende sont dans sa devise ; le courtage est déjà en euros
        t.loc[retenues, "frais"] = t.loc[retenues, "frais"] * rapport.reindex(t.index[retenues])
        t.loc[lignes, "ticker"] = garde
    return t


def decomposer_change(positions, transactions, prix_locaux, info_devises, taux_actuels):
    """Effet marché et effet change sur la plus-value latente de chaque ligne en devise étrangère.

    Notations : q = quantité détenue, P0 = prix de revient en devise, P1 = cours actuel en devise,
    X0 = taux de change moyen à l'achat et X1 = taux actuel (1 € = X unités de la devise).
        plus-value latente (en €) = q × P1 / X1 − coût en €
        effet change              = q × P1 × (1 / X1 − 1 / X0)
                                    (ce que la variation de la devise a fait gagner ou perdre)
        effet marché              = plus-value latente − effet change
                                    = q × (P1 − P0) / X0 − frais d'achat
                                    (ce qu'aurait donné le titre si la devise n'avait pas bougé)
    X0 est le taux moyen pondéré des achats encore détenus : coût en devise / coût en euros
    (hors frais, méthode du PRU : une vente retire sa part du coût, sans changer X0).

    Renvoie un tableau (index : ticker) : devise, taux_achat, taux_actuel, pv_latente,
    effet_marche, effet_change. Vide si aucune ligne n'est en devise étrangère."""
    colonnes = ["devise", "taux_achat", "taux_actuel", "pv_latente", "effet_marche", "effet_change"]
    lignes = {}
    for ticker, position in positions.iterrows():
        devise, facteur = info_devises.get(ticker, ("EUR", 1.0))
        if devise == "EUR" or devise not in taux_actuels or ticker not in prix_locaux:
            continue
        quantite = cout_devise = cout_euros = 0.0
        operations = transactions[transactions["ticker"] == ticker].sort_values("date", kind="stable")
        for _, t in operations.iterrows():
            if t["type"] == "ACHAT":
                quantite += t["quantite"]
                cout_devise += t["quantite"] * t["prix_devise"] * facteur
                cout_euros += t["quantite"] * t["prix"]
            elif t["type"] == "VENTE" and quantite > 0:
                reste = max(0.0, 1 - t["quantite"] / quantite)
                cout_devise, cout_euros = cout_devise * reste, cout_euros * reste
                quantite -= t["quantite"]
        if quantite <= 0 or cout_euros <= 0:
            continue
        taux_achat = cout_devise / cout_euros
        taux_actuel = taux_actuels[devise]
        cours_devise = prix_locaux[ticker] * facteur
        effet_change = position["quantite"] * cours_devise * (1 / taux_actuel - 1 / taux_achat)
        lignes[ticker] = {"devise": devise, "taux_achat": taux_achat, "taux_actuel": taux_actuel,
                          "pv_latente": position["pv_latente"], "effet_change": effet_change,
                          "effet_marche": position["pv_latente"] - effet_change}
    tableau = pd.DataFrame.from_dict(lignes, orient="index", columns=colonnes)
    tableau.index.name = "ticker"
    return tableau
