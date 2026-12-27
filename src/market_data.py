"""
market_data.py — Récupération des cours de bourse.

Rôle de ce fichier :
    Aller chercher sur Internet (via Yahoo Finance) le dernier cours connu
    de chaque titre du portefeuille.

Pourquoi un fichier séparé de portfolio.py ?
    Principe de "séparation des responsabilités" :
      - portfolio.py  fait les CALCULS (il ne sait pas d'où viennent les prix),
      - market_data.py va chercher les DONNÉES.
    Avantages : on peut tester les calculs sans Internet, et si un jour on
    change de source de données, on ne modifie que ce fichier.

Sécurité : le cache
    Yahoo Finance est gratuit mais pas toujours fiable (panne, pas de
    connexion Wi-Fi le jour de la soutenance...). Chaque fois qu'on récupère
    des cours, on les enregistre dans data/cache_prix.csv. Si Internet ne
    répond pas, on réutilise ces derniers cours enregistrés.
"""

from pathlib import Path

import pandas as pd

from . import sources_secours

# Emplacement du fichier cache : dossier "data" à la racine du projet.
# Path(__file__) = ce fichier ; .parent = dossier src ; .parent = racine.
CHEMIN_CACHE = Path(__file__).resolve().parent.parent / "data" / "cache_prix.csv"


def telecharger_derniers_cours(tickers):
    """Télécharge le dernier cours de clôture de chaque ticker.

    Paramètre : tickers = liste de codes Yahoo, ex. ["MC.PA", "AI.PA"]
    Renvoie   : dictionnaire {ticker: cours}, ex. {"MC.PA": 612.3, ...}
    """
    # On importe yfinance ici (et pas en haut du fichier) pour que le reste
    # du projet fonctionne même si yfinance n'est pas installé.
    import yfinance as yf

    # On demande les 5 derniers jours (et pas seulement aujourd'hui) : le
    # week-end ou un jour férié, il n'y a pas de cotation du jour.
    # auto_adjust=False : on veut le VRAI cours affiché en bourse, pas un
    # cours "ajusté" des dividendes (on s'en servira à l'étape 3).
    donnees = yf.download(
        list(tickers),
        period="5d",
        auto_adjust=False,
        progress=False,
    )
    if donnees is None or donnees.empty:
        raise ConnectionError("Yahoo Finance n'a renvoyé aucune donnée.")

    clotures = donnees["Close"]
    # Si un seul ticker est demandé, pandas peut renvoyer une "Series"
    # (une seule colonne) : on la transforme en tableau pour simplifier.
    if isinstance(clotures, pd.Series):
        clotures = clotures.to_frame(name=list(tickers)[0])

    # ffill() ("forward fill") recopie la dernière valeur connue vers le bas,
    # puis iloc[-1] prend la dernière ligne = le cours le plus récent.
    derniers = clotures.ffill().iloc[-1]

    # On ne garde que les tickers pour lesquels on a bien un cours.
    return {t: float(derniers[t]) for t in derniers.index if pd.notna(derniers[t])}


def _avec_nouvel_essai(fonction, *args, essais=2, pause=2.0):
    """Appelle la fonction ; en cas d'échec (Yahoo qui limite les requêtes un instant), réessaie
    une fois après une courte pause."""
    import time
    if not internet_disponible():
        raise ConnectionError("Pas de connexion à Internet")   # cache tout de suite, sans attendre Yahoo
    for essai in range(essais):
        try:
            return fonction(*args)
        except Exception:
            if essai == essais - 1 or not internet_disponible():
                raise                     # hors connexion : inutile d'attendre pour réessayer
            time.sleep(pause)


_dernier_test = [0.0, True]


def internet_disponible(delai=1.5):
    """Yahoo Finance joignable ? Test réseau très court, gardé une minute (évite d'attendre pour rien
    quand l'ordinateur est hors connexion)."""
    import os
    import socket
    import time
    if any(os.environ.get(v) for v in ("HTTPS_PROXY", "https_proxy", "ALL_PROXY")):
        return True                       # réseau avec proxy : le test direct ne dirait rien, on essaie Yahoo
    if time.time() - _dernier_test[0] > 60:
        try:
            socket.create_connection(("query1.finance.yahoo.com", 443), timeout=delai).close()
            _dernier_test[1] = True
        except OSError:
            _dernier_test[1] = False
        _dernier_test[0] = time.time()
    return _dernier_test[1]


def _sauver_cache(prix):
    """Enregistre les cours dans data/cache_prix.csv (avec la date du jour)."""
    tableau = pd.DataFrame({"ticker": list(prix), "cours": list(prix.values())})
    tableau["date_maj"] = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M")
    CHEMIN_CACHE.parent.mkdir(parents=True, exist_ok=True)
    tableau.to_csv(CHEMIN_CACHE, index=False)


def _lire_cache():
    """Relit les cours enregistrés lors d'une précédente exécution."""
    if not CHEMIN_CACHE.exists():
        return {}, None
    tableau = pd.read_csv(CHEMIN_CACHE)
    date_maj = tableau["date_maj"].iloc[0] if len(tableau) else None
    return dict(zip(tableau["ticker"], tableau["cours"])), date_maj


def obtenir_cours(tickers):
    """Fonction principale : renvoie les cours ET leur provenance.

    Renvoie un tuple (prix, source) :
        prix   = {ticker: cours}
        source = texte expliquant d'où viennent les cours
    """
    tickers = list(tickers)
    try:
        prix = _avec_nouvel_essai(telecharger_derniers_cours, tickers)
        # titres que Yahoo n'a pas donnés (refus momentané) : sources de secours
        manquants = [t for t in tickers if t not in prix]
        if manquants:
            prix.update(sources_secours.derniers_cours(manquants)[0])
        _sauver_cache(prix)
        source = "Yahoo Finance (en direct)"
    except Exception as erreur:
        # "except" attrape n'importe quel problème (pas d'Internet, Yahoo en
        # panne...) pour que le programme ne plante pas.
        # 1. Sources de secours gratuites (BCE pour les devises, Stooq pour les actions)
        secours, sources = sources_secours.derniers_cours(tickers)
        if secours:
            prix = dict(secours)
            cache, _ = _lire_cache()
            prix.update({t: v for t, v in cache.items() if t in tickers and t not in prix})
            manquants = [t for t in tickers if t not in prix]
            if not manquants:
                _sauver_cache(prix)
                return prix, f"Sources de secours en direct ({', '.join(sources)}) — Yahoo Finance injoignable"
        # 2. Cours gardés en mémoire
        prix, date_maj = _lire_cache()
        prix.update({t: v for t, v in (secours or {}).items()})
        # Titres absents du cache : derniers cours connus de la base locale de titres
        try:
            from . import base_titres
            for t, (valeur, date) in base_titres.derniers_cours([t for t in tickers if t not in prix]).items():
                prix[t] = valeur
                date_maj = min(date_maj or f"{date:%Y-%m-%d}", f"{date:%Y-%m-%d}")
        except Exception:
            pass
        if not prix:
            raise RuntimeError(
                "Impossible de récupérer les cours : pas de connexion à Yahoo "
                f"Finance et aucun cache disponible.\nDétail : {erreur}"
            )
        source = f"cache local du {date_maj} (Yahoo Finance injoignable)"

    manquants = [t for t in tickers if t not in prix]
    if manquants:
        print(f"⚠️  Aucun cours trouvé pour : {manquants} (ticker mal écrit ?)")
    return prix, source


# ======================================================================
# Étape 3 : historique des cours (un cours par jour de bourse)
# ======================================================================
CHEMIN_CACHE_HISTO = CHEMIN_CACHE.parent / "cache_historique.csv"


def telecharger_historique(tickers, debut):
    """Télécharge les cours de clôture quotidiens depuis la date "debut".

    Renvoie un tableau :
        - une ligne par jour de bourse (l'index = les dates),
        - une colonne par ticker.
    """
    import yfinance as yf

    donnees = yf.download(
        list(tickers),
        start=pd.Timestamp(debut).strftime("%Y-%m-%d"),
        auto_adjust=False,   # cours réels, non ajustés (voir le guide)
        progress=False,
    )
    if donnees is None or donnees.empty:
        raise ConnectionError("Yahoo Finance n'a renvoyé aucune donnée.")

    clotures = donnees["Close"]
    if isinstance(clotures, pd.Series):
        clotures = clotures.to_frame(name=list(tickers)[0])

    # On enlève le fuseau horaire éventuel des dates, pour pouvoir les
    # comparer aux dates du fichier de transactions.
    clotures.index = pd.to_datetime(clotures.index).tz_localize(None).normalize()
    return clotures


def _enrichir_base(histo):
    """Ajoute les cours téléchargés à la base locale de titres (mémoire hors connexion)."""
    try:
        from . import base_titres
        base_titres.ajouter_cours(histo)
    except Exception:
        pass                                        # base absente ou en lecture seule : sans gravité


def _completer_par_secours(histo, tickers, debut):
    """Titres que Yahoo n'a pas renvoyés : cherchés auprès des sources de secours."""
    manquants = [t for t in tickers if histo.empty or t not in histo.columns or histo[t].dropna().empty]
    if not manquants:
        return histo
    secours, _ = sources_secours.historiques(manquants, debut)
    if secours.empty:
        return histo
    histo = histo.drop(columns=[c for c in secours.columns if c in histo.columns])
    return histo.join(secours, how="outer")


# Monnaies liées au dollar par une parité officielle fixe : 1 dollar = …
PARITES_FIXES = {"SAR": 3.75, "AED": 3.6725, "QAR": 3.64, "OMR": 0.3845, "BHD": 0.376}


def _completer_par_le_dollar(histo, tickers, debut, en_ligne=True):
    """Taux « EURxxx=X » que personne ne donne directement (monnaies peu échangées contre l'euro) : l'euro en dollars, multiplié par le
    dollar dans cette monnaie (« CLP=X » chez Yahoo, ou une parité fixe). Un titre de Santiago ou de Riyad ne bloque pas l'analyse."""
    manquants = {t: f"{t[3:6]}=X" for t in tickers if sources_secours.devise_du_ticker_change(t) not in (None, "USD")
                 and (histo.empty or t not in histo.columns or histo[t].dropna().empty)}
    if not manquants:
        return histo
    autres = pd.DataFrame()
    try:
        autres = telecharger_historique(["EURUSD=X", *manquants.values()], debut) if en_ligne else _completer_par_la_base(autres, ["EURUSD=X"], debut)
    except Exception:
        pass
    dollar = next((t["EURUSD=X"].dropna() for t in (histo, autres) if "EURUSD=X" in t.columns and t["EURUSD=X"].notna().any()), None)
    if dollar is None:
        return histo
    for taux, monnaie in manquants.items():
        if monnaie in autres.columns and autres[monnaie].notna().any():
            croise = dollar * autres[monnaie].dropna().reindex(dollar.index, method="ffill")
        elif taux[3:6] in PARITES_FIXES:
            croise = dollar * PARITES_FIXES[taux[3:6]]
        else:
            continue
        histo = histo.drop(columns=taux, errors="ignore").join(croise.rename(taux), how="outer")
    return histo


def _completer_par_la_base(histo, tickers, debut):
    """Ajoute, depuis la base locale, les tickers absents du tableau (hors connexion,
    ou titre momentanément refusé par Yahoo)."""
    manquants = [t for t in tickers if histo.empty or t not in histo.columns or histo[t].dropna().empty]
    if not manquants:
        return histo
    try:
        from . import base_titres
        complement = base_titres.lire_cours(manquants, pd.Timestamp(debut) - pd.Timedelta(days=10))
        if complement.empty and histo.empty:                  # achat d'hier, sans connexion : au moins le dernier cours connu
            complement = base_titres.lire_cours(manquants, pd.Timestamp(debut) - pd.Timedelta(days=400)).ffill().tail(1)
    except Exception:
        return histo
    if complement.empty:
        return histo
    if histo.empty:
        return complement
    histo = histo.drop(columns=[c for c in complement.columns if c in histo.columns])
    return histo.join(complement, how="outer")


def obtenir_historique(tickers, debut, chemin_cache=None):
    """Comme obtenir_cours(), mais pour l'historique : Internet, sinon cache.

    chemin_cache : fichier de cache à utiliser (par défaut data/cache_historique.csv).
    Les stress tests (étape 10) utilisent leur propre cache, pour ne pas
    écraser celui de l'analyse courante.

    Renvoie un tuple (tableau_des_cours, source).
    """
    tickers = list(tickers)
    cache = chemin_cache or CHEMIN_CACHE_HISTO
    try:
        histo = _avec_nouvel_essai(telecharger_historique, tickers, debut)
        histo = _completer_par_secours(histo, tickers, debut)
        _enrichir_base(histo)                       # la base garde en mémoire tout ce qui est téléchargé
        histo = _completer_par_la_base(histo, tickers, debut)
        histo = _completer_par_le_dollar(histo, tickers, debut)
        histo.to_csv(cache)
        source = "Yahoo Finance (en direct)"
    except Exception as erreur:
        # Yahoo injoignable : sources de secours (BCE, Stooq), puis le dernier cache, complété par
        # la base locale de titres
        secours, sources = sources_secours.historiques(tickers, debut)
        histo = pd.read_csv(cache, index_col=0, parse_dates=True) if cache.exists() else pd.DataFrame()
        if not secours.empty:
            histo = secours if histo.empty else histo.drop(
                columns=[c for c in secours.columns if c in histo.columns]).join(secours, how="outer")
            if all(t in histo.columns and not histo[t].dropna().empty for t in tickers):
                _enrichir_base(secours)
                return histo, f"Sources de secours en direct ({', '.join(sources)}) — Yahoo Finance injoignable"
        histo = _completer_par_la_base(histo, tickers, debut)
        histo = _completer_par_le_dollar(histo, tickers, debut, en_ligne=False)
        if histo.empty:
            raise RuntimeError(
                "Impossible de récupérer l'historique : pas de connexion à Yahoo "
                f"Finance et titres absents du cache et de la base locale.\nDétail : {erreur}"
            )
        source = "cache local (Yahoo Finance injoignable)"

    manquants = [t for t in tickers if t not in histo.columns]
    if manquants:
        print(f"⚠️  Pas d'historique pour : {manquants} (ticker mal écrit ?)")
    return histo, source


# ======================================================================
# Divisions d'actions (splits) connues de Yahoo Finance
# ======================================================================
def divisions(tickers):
    """Divisions et regroupements d'actions de chaque titre, d'après Yahoo Finance :
    {ticker: [(date, facteur), …]} (facteur 10 = 1 action devient 10 ; 0,1 = 10 deviennent 1).
    Sans connexion, ou si Yahoo ne répond pas pour un titre : ce titre est simplement absent."""
    resultat = {}
    try:
        import yfinance as yf
    except ImportError:
        return resultat
    for ticker in tickers:
        try:
            serie = yf.Ticker(ticker).splits
        except Exception:
            continue
        if serie is None or len(serie) == 0:
            continue
        liste = []
        for date, facteur in serie.items():
            if facteur and float(facteur) > 0 and float(facteur) != 1:
                date = pd.Timestamp(date)
                liste.append((date.tz_localize(None) if date.tzinfo else date, float(facteur)))
        if liste:
            resultat[ticker] = sorted(liste)
    return resultat
