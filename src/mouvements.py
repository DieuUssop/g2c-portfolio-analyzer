"""
mouvements.py — Ajouter de nouvelles opérations à un portefeuille existant.

Au lieu de renvoyer tout l'historique modifié, l'utilisateur envoie seulement
ses nouveaux mouvements (un avis d'opéré PDF, un export Excel des dernières
opérations, ou une saisie à la main). Ce module :

    1. repère les DOUBLONS : opération déjà présente (même date, même titre, même
       type, même quantité, même argent à 0,5 % près) — cas d'un relevé qui chevauche
       l'ancien, ou d'un avis déjà importé ; ils sont exclus par défaut ;
    2. CONTRÔLE la cohérence : vente de plus de titres que ceux détenus à cette
       date (bloquant), date dans le futur, quantité ou prix nul ;
    3. FUSIONNE l'ancien et le nouveau, trié par date.

Ajouter deux fois le même fichier ne change donc rien (les opérations sont
reconnues comme déjà présentes).
"""

import math
import re

import pandas as pd

from .interface import nombre_lisible

COLONNES = ["date", "type", "ticker", "nom", "quantite", "prix", "frais"]
TOLERANCE_PRIX = 0.005
# le même jour : versement d'espèces, puis achat, dividende, vente, et enfin retrait et frais
ORDRE_TYPES = {"VERSEMENT": -1, "ACHAT": 0, "DIVIDENDE": 1, "VENTE": 2, "RETRAIT": 3, "FRAIS": 3, "SOLDE": 4, "COURS": 5}
SANS_QUANTITE = ("DIVIDENDE", "VERSEMENT", "RETRAIT", "FRAIS", "SOLDE", "COURS")    # montant dans « prix », quantité 0


def lire(contenu):
    """Fichier au format du projet (octets ou DataFrame) -> tableau standard."""
    if isinstance(contenu, pd.DataFrame):
        tableau = contenu.copy()
    else:
        import io
        tableau = pd.read_csv(io.BytesIO(contenu) if isinstance(contenu, bytes) else io.StringIO(contenu))
    for c in COLONNES:
        if c not in tableau.columns:
            tableau[c] = "" if c in ("nom",) else 0.0
    tableau = tableau[COLONNES].copy()
    tableau["date"] = pd.to_datetime(tableau["date"])
    tableau["type"] = tableau["type"].astype(str).str.upper().str.strip()
    tableau["ticker"] = tableau["ticker"].astype(str).str.strip()
    for c in ["quantite", "prix", "frais"]:
        tableau[c] = pd.to_numeric(tableau[c], errors="coerce").fillna(0.0).astype(float)
    tableau["nom"] = tableau["nom"].fillna("").astype(str)
    return tableau


def en_csv(tableau):
    sortie = tableau[COLONNES].copy()
    sortie["date"] = pd.to_datetime(sortie["date"]).dt.strftime("%Y-%m-%d")
    return sortie.to_csv(index=False, float_format="%.10g").encode("utf-8")


def _trier(tableau):
    t = tableau.assign(_ordre=tableau["type"].map(ORDRE_TYPES).fillna(1))
    return t.sort_values(["date", "_ordre"], kind="stable").drop(columns="_ordre").reset_index(drop=True)


def _titres(tickers):
    """{ticker: code ISIN, ou le ticker s'il est inconnu} : le même titre peut figurer sous deux tickers (deux bourses, deux versions du logiciel)."""
    from .reconnaissance import code_isin
    return {tk: code_isin(tk) or tk for tk in set(tickers)}


def _meme_operation(a, b):
    """Même titre, même type, même quantité et même argent, à 0,5 % près : le prix, le total frais compris (un relevé de
    compte ne sépare pas toujours les frais) ou le dividende net. Le même jour ; à cinq jours près pour une quantité qui
    n'appartient qu'à un ordre (« 0,344871 »), datée de l'exécution dans l'avis et de la valeur dans le relevé."""
    if a["type"] != b["type"] or abs(a["quantite"] - b["quantite"]) > 1e-6:
        return False
    rare = abs(round(a["quantite"], 2) - a["quantite"]) > 1e-6
    if abs((a["date"] - b["date"]).days) > (5 if rare else 0):
        return False
    if a["ticker"] != b["ticker"]:                                     # même titre sur une autre bourse : les prix sont en deux devises
        return a["quantite"] > 0

    def proche(x, y, tolerance=TOLERANCE_PRIX, centimes=0.0):
        return abs(x - y) <= max(tolerance * max(abs(x), abs(y)), centimes, 1e-9)

    def total(o):
        return (o["quantite"] or 1) * o["prix"] + (1 if o["type"] == "ACHAT" else -1) * o["frais"]
    return proche(a["prix"], b["prix"], 0.03 if rare else TOLERANCE_PRIX) or proche(total(a), total(b), centimes=0.011)


def reperer_doublons(existant, nouvelles):
    """Série booléenne (index des nouvelles) : vrai si l'opération est déjà dans l'existant. Une opération existante ne
    compte qu'une fois : deux achats identiques le même jour dans un relevé restent deux achats."""
    restantes, deja = {}, []
    titres = _titres([*existant["ticker"], *nouvelles["ticker"]])
    for _, e in existant.iterrows():
        restantes.setdefault((titres[e["ticker"]], e["type"]), []).append(e)
    for _, n in nouvelles.iterrows():
        candidates = restantes.get((titres[n["ticker"]], n["type"]), [])
        pareilles = [(abs((c["date"] - n["date"]).days), k) for k, c in enumerate(candidates) if _meme_operation(n, c)]
        deja.append(bool(pareilles))
        if pareilles:
            candidates.pop(min(pareilles)[1])
    return pd.Series(deja, index=nouvelles.index, dtype=bool)


def controler(fusion, aujourdhui=None):
    """Contrôles de cohérence sur le portefeuille fusionné.

    Renvoie une liste d'alertes : {"bloquant", "message", "valeurs", "ticker", "date"}.
    Les messages sont en français (clés de traduction)."""
    aujourdhui = pd.Timestamp(aujourdhui or pd.Timestamp.today().normalize())
    alertes = []
    for _, ligne in fusion[fusion["date"] > aujourdhui].iterrows():
        alertes.append({"bloquant": True, "ticker": ligne["ticker"], "date": ligne["date"],
                        "message": "Opération datée dans le futur : {titre}, le {date}.",
                        "valeurs": {"titre": ligne["nom"] or ligne["ticker"],
                                    "date": ligne["date"].strftime("%d/%m/%Y")}})
    sans_qte = fusion["type"].isin(SANS_QUANTITE)
    for _, ligne in fusion[(~sans_qte & ((fusion["quantite"] <= 0) | (fusion["prix"] <= 0)))
                           | (sans_qte & ~fusion["type"].isin(["DIVIDENDE", "SOLDE"]) & (fusion["prix"] <= 0))].iterrows():
        alertes.append({"bloquant": True, "ticker": ligne["ticker"], "date": ligne["date"],
                        "message": "Quantité ou prix nul pour {titre}, le {date}.",
                        "valeurs": {"titre": ligne["nom"] or ligne["ticker"],
                                    "date": ligne["date"].strftime("%d/%m/%Y")}})
    detenu, titres = {}, _titres(fusion["ticker"])
    for _, ligne in _trier(fusion).iterrows():
        signe, titre = {"ACHAT": 1, "VENTE": -1}.get(ligne["type"], 0), titres[ligne["ticker"]]
        detenu[titre] = detenu.get(titre, 0.0) + signe * ligne["quantite"]
        if detenu[titre] < -1e-6:
            alertes.append({"bloquant": True, "ticker": ligne["ticker"], "date": ligne["date"],
                            "message": "Vente de {quantite} {titre} le {date}, mais seulement {detenu} détenu(s) "
                                       "à cette date.",
                            "valeurs": {"titre": ligne["nom"] or ligne["ticker"], "quantite": nombre_lisible(ligne["quantite"]),
                                        "date": ligne["date"].strftime("%d/%m/%Y"),
                                        "detenu": nombre_lisible(detenu[titre] + ligne["quantite"])}})
            detenu[titre] = 0.0
    return alertes


def preparer(existant, nouvelles):
    """Analyse des nouvelles opérations avant enregistrement.

    Renvoie (nouvelles avec les colonnes « inclure » et « statut », alertes)."""
    existant, nouvelles = lire(existant), lire(nouvelles)
    doublons = reperer_doublons(existant, nouvelles)
    jumelles = nouvelles.duplicated(["date", "type", "ticker", "quantite", "prix"], keep=False) & ~doublons
    nouvelles = nouvelles.assign(inclure=~doublons, statut=["déjà dans le portefeuille" if d else "écrite deux fois : à vérifier" if j else "nouvelle" for d, j in zip(doublons, jumelles)])
    return nouvelles, controler(fusionner(existant, nouvelles))


def fusionner(existant, nouvelles):
    """Ancien + nouvelles opérations retenues (colonne « inclure » si présente), triées par date."""
    existant, retenues = lire(existant), nouvelles
    if "inclure" in retenues.columns:
        retenues = retenues[retenues["inclure"].astype(bool)]
    retenues = lire(retenues[COLONNES])
    return _trier(pd.concat([existant, retenues], ignore_index=True))


def fusionner_operations(existant, nouvelles):
    """Fonction tout-en-un : (fusion, doublons exclus, alertes)."""
    preparees, alertes = preparer(existant, nouvelles)
    return fusionner(existant, preparees), preparees[~preparees["inclure"]], alertes


# ======================================================================
# Modifier ou supprimer des opérations existantes (page « Transactions »)
# ======================================================================
CHAMPS_MODIFIABLES = ["date", "quantite", "prix", "frais"]


def appliquer_modifications(source, edite):
    """Applique les modifications faites dans le tableau éditable.

    source : le fichier du portefeuille (octets ou tableau), lignes numérotées dans l'ordre du fichier ;
    edite  : tableau édité, indexé par le numéro de ligne d'origine, avec les colonnes modifiables
             et une colonne booléenne « supprimer ». Les lignes absentes (filtrées) sont inchangées.

    Renvoie (nouveau tableau trié par date, supprimées, corrections) où corrections est une liste
    de dictionnaires {ligne, champ, avant, apres}."""
    source = lire(source)
    nouveau = source.copy()
    a_supprimer = []
    corrections = []
    for ligne, valeurs in edite.iterrows():
        if ligne not in nouveau.index:
            continue
        if bool(valeurs.get("supprimer", False)):
            a_supprimer.append(ligne)
            continue
        for champ in CHAMPS_MODIFIABLES:
            if champ not in valeurs.index:
                continue
            avant, apres = nouveau.at[ligne, champ], valeurs[champ]
            if champ == "date":
                apres = pd.Timestamp(apres)
                change = pd.Timestamp(avant).normalize() != apres.normalize()
            else:
                apres = float(apres) if apres == apres and apres is not None else 0.0
                change = abs(float(avant) - apres) > 1e-9
            if change:
                corrections.append({"ligne": ligne, "champ": champ, "avant": avant, "apres": apres})
                nouveau.at[ligne, champ] = apres
    supprimees = source.loc[a_supprimer]
    nouveau = nouveau.drop(index=a_supprimer)
    return _trier(nouveau), supprimees, corrections


def positions_finales(tableau):
    """Quantité détenue à la fin, par titre."""
    signe = tableau["type"].map({"ACHAT": 1, "VENTE": -1}).fillna(0)
    return (signe * tableau["quantite"]).groupby(tableau["ticker"]).sum()


def titres_disparus(avant, apres):
    """Titres détenus avant la modification et qui ne le sont plus après."""
    q_avant, q_apres = positions_finales(lire(avant)), positions_finales(lire(apres))
    return [t for t in q_avant.index if q_avant[t] > 1e-6 and q_apres.get(t, 0) <= 1e-6]


# ======================================================================
# Division ou regroupement d'actions (avis d'opération sur titres)
# ======================================================================
def appliquer_division(source, ticker, date, facteur):
    """Ramène les opérations d'un titre antérieures à une division (ou à un regroupement) dans
    les unités d'après : quantité × facteur, prix ÷ facteur (les cours de Yahoo Finance sont
    eux-mêmes ajustés de cette façon). Les dividendes (montants totaux) ne changent pas.
    Renvoie (nouveau tableau, nombre d'opérations ajustées)."""
    tableau = lire(source)
    date = pd.Timestamp(date)
    concernees = (tableau["ticker"] == ticker) & (tableau["date"] < date) & tableau["type"].isin(["ACHAT", "VENTE"])
    tableau.loc[concernees, "quantite"] = tableau.loc[concernees, "quantite"] * facteur
    tableau.loc[concernees, "prix"] = tableau.loc[concernees, "prix"] / facteur
    return tableau, int(concernees.sum())


def divisions_non_appliquees(transactions, divisions, prix_hist, tolerance=0.25):
    """Divisions d'actions (connues de Yahoo Finance) dont les opérations du fichier ne tiennent
    pas compte.

    Les cours de Yahoo sont ajustés : avant une division par 10, ils sont divisés par 10. Si le prix
    d'achat d'une opération antérieure est environ 10 fois le cours ajusté de ce jour-là, c'est que
    l'opération est restée dans les unités d'avant la division. Si le prix colle au cours ajusté,
    la division a déjà été appliquée (rien à faire).

    transactions : opérations (prix et cours dans la même devise, par exemple tout en euros) ;
    divisions : {ticker: [(date, facteur), …]} ; prix_hist : cours ajustés (colonnes = tickers).
    Renvoie [{"ticker", "nom", "date", "facteur", "operations"}] (une entrée par division à appliquer)."""
    a_appliquer = []
    for ticker, liste in divisions.items():
        if ticker not in prix_hist.columns:
            continue
        cours = prix_hist[ticker].dropna().sort_index()
        operations = transactions[(transactions["ticker"] == ticker) & transactions["type"].isin(["ACHAT", "VENTE"])
                                  & (transactions["prix"] > 0)]
        if cours.empty or operations.empty:
            continue
        non_ajustees, comptees = [], 0
        for _, op in operations.iterrows():
            # facteur cumulé des divisions postérieures à l'opération (le cours ajusté en tient compte)
            cumule = 1.0
            for date, facteur in liste:
                if date > op["date"]:
                    cumule *= facteur
            position = cours.index.searchsorted(op["date"])
            if cumule == 1.0 or position >= len(cours):
                continue
            comptees += 1
            rapport = op["prix"] / cours.iloc[position]
            # opération restée dans les unités d'avant : rapport prix / cours ajusté ≈ facteur cumulé
            if abs(rapport / cumule - 1) < tolerance and abs(rapport - 1) > tolerance:
                non_ajustees.append(op["date"])
        if non_ajustees and len(non_ajustees) * 2 > comptees:
            premiere = min(non_ajustees)
            for date, facteur in liste:
                if date > premiere:
                    n = int(((operations["date"] < date)).sum())
                    a_appliquer.append({"ticker": ticker, "nom": str(operations["nom"].iloc[0]), "date": date,
                                        "facteur": facteur, "operations": n})
    # Titres sans division connue (hors connexion, ou Yahoo ne la donne pas) : la division se
    # déduit des cours eux-mêmes (ORPEA : 2 000 actions à 0,0145 € alors que le cours ajusté du jour
    # vaut 14,50 € → regroupement de 1 000 en 1 non appliqué)
    deja = {d["ticker"] for d in a_appliquer}
    for ticker in sorted(set(transactions["ticker"]) - deja):
        deduite = division_deduite(transactions, ticker, prix_hist)
        if deduite:
            a_appliquer.append(deduite)
    return a_appliquer


FACTEURS_RONDS = sorted({f for b in (2, 3, 4, 5, 8, 10, 15, 20, 25, 30, 40, 50, 100, 200, 250, 500, 1000, 2000,
                                       5000, 10000, 20000, 100000) for f in (float(b), 1 / b)})


def _facteur_rond(rapport, tolerance):
    """Le facteur de division « rond » (10, 1/1000…) le plus proche du rapport, ou None. Sans la
    date de Yahoo, on reste prudent : seulement un écart d'au moins 5 fois (une division par 2 ou 3
    se confondrait avec un prix mal saisi ou un titre qui a beaucoup bougé)."""
    if not rapport or rapport != rapport or 0.2 < rapport < 5:
        return None
    meilleur = min(FACTEURS_RONDS, key=lambda f: abs(rapport / f - 1))
    # gros regroupement (100 pour 1 et au-delà) : Yahoo ajuste souvent aussi ses cours pour les
    # augmentations de capital de la même période (ORPEA 2024), le rapport n'est alors plus tout à
    # fait rond ; un écart de 100 fois ou plus ne peut de toute façon pas venir d'un prix mal saisi
    if meilleur >= 100 or meilleur <= 0.01:
        tolerance = max(tolerance, 0.4)
    return meilleur if abs(rapport / meilleur - 1) < tolerance else None


def division_deduite(transactions, ticker, prix_hist, tolerance=0.15):
    """Division ou regroupement non appliqué, déduit des cours : toutes les opérations d'un titre
    jusqu'à une date ont un prix égal à un même facteur rond (10, 1/1000…) fois le cours ajusté du
    jour, et les suivantes collent au cours. Renvoie la division à appliquer (date : le lendemain de
    la dernière opération concernée, la date exacte n'étant pas connue) ou None."""
    if ticker not in prix_hist.columns:
        return None
    cours = prix_hist[ticker].dropna().sort_index()
    operations = transactions[(transactions["ticker"] == ticker) & transactions["type"].isin(["ACHAT", "VENTE"])
                              & (transactions["prix"] > 0)].sort_values("date")
    if cours.empty or operations.empty:
        return None
    facteurs = []
    for _, op in operations.iterrows():
        position = cours.index.searchsorted(op["date"])
        if position >= len(cours) or not cours.iloc[position]:
            return None
        rapport = op["prix"] / cours.iloc[position]
        facteurs.append((op["date"], _facteur_rond(rapport, tolerance), abs(rapport - 1) <= tolerance))
    # les premières opérations avec un même facteur, puis seulement des opérations au bon cours
    premier = facteurs[0][1]
    if premier is None:
        return None
    k = 0
    while k < len(facteurs) and facteurs[k][1] == premier:
        k += 1
    if not all(au_cours for _, _, au_cours in facteurs[k:]):
        return None
    derniere = facteurs[k - 1][0]
    return {"ticker": ticker, "nom": str(operations["nom"].iloc[0]),
            "date": pd.Timestamp(derniere) + pd.Timedelta(days=1), "facteur": premier, "operations": k,
            "deduite": True}


# ======================================================================
# Opérations sur titres connues (appliquées d'office, sans attendre Yahoo Finance)
# ======================================================================
# Regroupements d'actions certains, que Yahoo Finance donne mal ou pas du tout. Un titre est reconnu
# à son ticker, à son ISIN (ancien ou nouveau) ou à son nom.
# Source ORPEA : communiqué du 21/03/2024 (regroupement de 1 000 actions anciennes en 1 nouvelle,
# actions regroupées cotées à partir du 22/03/2024, ISIN FR0000184798 → FR001400NLM4).
OPERATIONS_CONNUES = [
    {"isin": ("FR0000184798", "FR001400NLM4"), "tickers": ("ORP.PA", "EMEIS.PA", "ORP", "EMEIS"),
     "nom": r"\b(ORPEA|EMEIS)\b", "date": "2024-03-22", "facteur": 0.001,
     "libelle": "ORPEA (devenu emeis) : regroupement de 1 000 actions anciennes en 1 nouvelle, le 22/03/2024"},
    # Casino : avis du 14/06/2024 (100 anciennes → 1 nouvelle, premier jour de cotation le 14/06/2024)
    {"isin": ("FR0000125585", "FR001400OKR3"), "tickers": ("CO.PA", "CO"),
     "nom": r"\bCASINO\b", "date": "2024-06-14", "facteur": 0.01,
     "libelle": "Casino Guichard-Perrachon : regroupement de 100 actions anciennes en 1 nouvelle, le 14/06/2024"},
    # Atos : communiqué de finalisation (10 000 anciennes → 1 nouvelle, premier jour de cotation le 24/04/2025)
    {"isin": ("FR0000051732", "FR001400X2S4"), "tickers": ("ATO.PA", "ATO"),
     "nom": r"\bATOS\b", "date": "2025-04-24", "facteur": 0.0001,
     "libelle": "Atos : regroupement de 10 000 actions anciennes en 1 nouvelle, le 24/04/2025"},
]
# droits préférentiels, bons de souscription… : d'autres titres, qui portent le même nom
MOTIF_DROITS = re.compile(r"\b(DROITS?|DPS|DS\d*|BSA\w*|WARRANTS?|RIGHTS?)\b")


def _concerne(operation_connue, ticker, nom):
    ticker, nom = str(ticker).upper(), str(nom).upper()
    if ticker in operation_connue["tickers"] or ticker in operation_connue["isin"]:
        return True
    return re.search(operation_connue["nom"], nom) is not None and not MOTIF_DROITS.search(nom)


def appliquer_operations_connues(transactions, prix_hist=None):
    """Applique les regroupements de OPERATIONS_CONNUES aux opérations restées dans les anciennes
    unités (achats et ventes antérieurs à la date, au prix d'avant : 2 000 ORPEA à 0,0145 € →
    2 actions à 14,50 €). Une opération déjà ramenée dans les nouvelles unités (prix proche du cours
    ajusté, ou correction déjà enregistrée par l'utilisateur) n'est pas touchée.

    Le test : le rapport prix payé / cours ajusté du jour est plus proche du facteur (1/1 000) que
    de 1, en échelle logarithmique. Sans cours, on compare au prix des opérations postérieures du
    même titre ; sans rien pour comparer, l'opération est ajustée (le regroupement est certain).
    Renvoie (transactions, [{"ticker", "nom", "date", "facteur", "operations", "libelle"}])."""
    tableau = transactions.copy()
    notes = []
    for oc in OPERATIONS_CONNUES:
        date = pd.Timestamp(oc["date"])
        log_f = math.log(oc["facteur"])
        for ticker in tableau["ticker"].unique():
            lignes = tableau[tableau["ticker"] == ticker]
            if not _concerne(oc, ticker, lignes["nom"].iloc[0] if "nom" in lignes else ""):
                continue
            avant = lignes[(lignes["date"] < date) & lignes["type"].isin(["ACHAT", "VENTE"]) & (lignes["prix"] > 0)]
            if avant.empty:
                continue
            cours = None
            if prix_hist is not None and ticker in getattr(prix_hist, "columns", []):
                cours = prix_hist[ticker].dropna().sort_index()
                cours = cours[cours > 0]
            apres = lignes[(lignes["date"] >= date) & lignes["type"].isin(["ACHAT", "VENTE"]) & (lignes["prix"] > 0)]
            a_ajuster = []
            for i, op in avant.iterrows():
                if cours is not None and len(cours):
                    reference = cours.iloc[min(cours.index.searchsorted(op["date"]), len(cours) - 1)]
                elif len(apres):
                    reference = float(apres["prix"].median())
                else:
                    reference = None
                if reference:
                    log_r = math.log(op["prix"] / reference)
                    if abs(log_r - log_f) >= abs(log_r):
                        continue                      # déjà dans les nouvelles unités
                a_ajuster.append(i)
            if a_ajuster:
                tableau.loc[a_ajuster, "quantite"] = tableau.loc[a_ajuster, "quantite"] * oc["facteur"]
                tableau.loc[a_ajuster, "prix"] = tableau.loc[a_ajuster, "prix"] / oc["facteur"]
                notes.append({"ticker": ticker, "nom": str(lignes["nom"].iloc[0]), "date": date,
                              "facteur": oc["facteur"], "operations": len(a_ajuster), "libelle": oc["libelle"]})
    return tableau, notes


def valeurs_incoherentes(positions, seuil=50.0, minimum=500.0):
    """Lignes qui valent plus de 50 fois leur prix de revient (et au moins 500 €) : presque
    toujours une division ou un regroupement d'actions non appliqué, pas une vraie hausse.
    Renvoie [{"ticker", "nom", "valeur", "investi", "multiple"}]."""
    sortie = []
    for ticker, p in positions.iterrows():
        investi, valeur = float(p.get("montant_investi", 0) or 0), float(p.get("valeur", 0) or 0)
        if investi > 0 and valeur >= minimum and valeur > seuil * investi:
            sortie.append({"ticker": ticker, "nom": str(p.get("nom", ticker)), "valeur": valeur,
                           "investi": investi, "multiple": valeur / investi})
    return sortie


def corriger_sauts_de_cours(prix_hist, colonnes):
    """Regroupement d'actions que Yahoo Finance n'a pas ajusté dans son historique : le cours fait
    un bond d'un facteur rond (×10, ×100, ×1 000…) d'un jour à l'autre et reste à ce niveau. Les
    cours d'avant sont alors ramenés dans les nouvelles unités (multipliés par ce facteur), comme
    Yahoo le fait d'habitude. Seuls les bonds vers le HAUT d'au moins ×10 sont corrigés : une
    hausse de 900 % en un jour n'arrive pas en bourse, alors qu'une chute de 90 % peut être réelle.
    Renvoie (cours corrigés, [{"ticker", "date", "facteur"}])."""
    corriges, notes = prix_hist.copy(), []
    for ticker in colonnes:
        if ticker not in corriges.columns:
            continue
        serie = corriges[ticker].dropna()
        if len(serie) < 3:
            continue
        rapports = (serie / serie.shift(1)).iloc[1:]
        for date, rapport in rapports[rapports >= 9].items():
            facteur = min((f for f in FACTEURS_RONDS if f >= 10), key=lambda f: abs(rapport / f - 1))
            if abs(rapport / facteur - 1) > 0.1:
                continue
            # le nouveau niveau tient (pas un point aberrant isolé)
            apres = serie[serie.index >= date].iloc[:5]
            if (apres < serie.loc[date] / 3).any():
                continue
            avant = corriges.index < date
            corriges.loc[avant, ticker] = corriges.loc[avant, ticker] * facteur
            notes.append({"ticker": ticker, "date": pd.Timestamp(date), "facteur": facteur})
    return corriges, notes


# ----------------------------------------------------------------------
# Solde des espèces : solde saisi à la main et contrôle du solde insuffisant
# ----------------------------------------------------------------------
def _en_euros(tableau, info_devises=None, taux=None):
    """Prix des opérations sur titres ramenés en euros (fichier du projet : prix dans la devise de
    cotation, frais en euros). info_devises : {ticker: (devise, facteur)} ; taux : {devise: 1 € = x}.
    Renvoie (tableau en euros, tickers dont la devise n'a pas de taux connu)."""
    from .devises import devise_par_suffixe, normaliser
    t = tableau.copy()
    inconnus = set()
    for i, o in t.iterrows():
        if o["type"] not in ("ACHAT", "VENTE", "DIVIDENDE") or o["ticker"] == "ESPECES":
            continue
        devise, facteur = (info_devises or {}).get(o["ticker"]) or normaliser(devise_par_suffixe(o["ticker"]))
        if devise == "EUR":
            t.at[i, "prix"] = o["prix"] * facteur
        elif taux and devise in taux and taux[devise]:
            t.at[i, "prix"] = o["prix"] * facteur / taux[devise]
        else:
            inconnus.add(o["ticker"])
    return t, inconnus


def solde_connu(tableau):
    """Vrai si le solde des espèces est connu : versements / retraits importés, ou solde saisi."""
    return bool(lire(tableau)["type"].isin(["VERSEMENT", "RETRAIT", "SOLDE"]).any())


def controler_solde(tableau, info_devises=None, taux=None, tolerance=0.005):
    """Premier moment où le solde des espèces passerait SOUS 0 € (0 € pile reste permis).
    Renvoie None si le solde reste positif (ou n'est pas connu), sinon un dict :
    date, type, ticker, nom, montant (de l'opération), solde (après), minimum (pire solde atteint),
    solde_veille (solde la veille de l'opération), approx (montants convertis au taux du jour)."""
    from .portfolio import cumul_especes
    t = lire(tableau)
    if not solde_connu(t):
        return None
    t, inconnus = _en_euros(t, info_devises, taux)
    t = t[~t["ticker"].isin(inconnus)]
    cumul = cumul_especes(t.assign(ticker=t["ticker"]))
    # ne contrôler qu'APRÈS le premier point connu (premier versement ou solde saisi)
    # (un retrait en premier ne dit rien du solde d'avant : le contrôle part d'un versement ou d'un solde saisi)
    points = cumul.index[cumul["type"].isin(["VERSEMENT", "SOLDE"])]
    if not len(points):
        return None
    depart = points[0]
    dernier_solde = cumul.index[cumul["type"] == "SOLDE"]
    if len(dernier_solde):
        depart = max(depart, dernier_solde[-1])
    suite = cumul.loc[depart:]
    negatifs = suite[suite["solde"] < -tolerance]
    if negatifs.empty:
        return None
    i = negatifs.index[0]
    ligne = cumul.loc[i]
    veille = pd.Timestamp(ligne["date"]) - pd.Timedelta(days=1)
    avant = cumul[cumul["date"] <= veille]
    noms = dict(zip(t["ticker"], t["nom"]))
    return {"date": pd.Timestamp(ligne["date"]), "type": ligne["type"], "ticker": ligne["ticker"],
            "nom": noms.get(ligne["ticker"], ligne["ticker"]), "montant": float(-ligne["montant"]),
            "solde": float(ligne["solde"]), "minimum": float(suite["solde"].min()),
            "solde_veille": float(avant["solde"].iloc[-1]) if len(avant) else 0.0, "veille": veille,
            "approx": bool(inconnus) or any(d != "EUR" for d, _ in (info_devises or {}).values())}


def solde_minimum_necessaire(probleme):
    """Solde à saisir la veille pour que le solde ne passe jamais sous 0 € ensuite."""
    return round(max(0.0, probleme["solde_veille"] - probleme["minimum"]), 2)


def avec_solde_saisi(tableau, montant, date):
    """Le fichier avec UN solde saisi (les anciens sont remplacés) : ligne SOLDE, ticker ESPECES."""
    t = lire(tableau)
    t = t[t["type"] != "SOLDE"]
    ligne = pd.DataFrame([{"date": pd.Timestamp(date), "type": "SOLDE", "ticker": "ESPECES",
                           "nom": "Solde saisi", "quantite": 0.0, "prix": float(montant), "frais": 0.0}])
    return _trier(pd.concat([t, ligne], ignore_index=True))


def avec_cours_saisi(tableau, ticker, nom, cours, date):
    """Le fichier avec un cours saisi à la main (ligne COURS) pour un titre sans cotation ; il remplace celui du même jour."""
    t, date = lire(tableau), pd.Timestamp(date)
    t = t[~((t["type"] == "COURS") & (t["ticker"] == ticker) & (t["date"] == date))]
    ligne = pd.DataFrame([{"date": date, "type": "COURS", "ticker": ticker, "nom": nom, "quantite": 0.0, "prix": float(cours), "frais": 0.0}])
    return _trier(pd.concat([t, ligne], ignore_index=True))


def sans_solde_saisi(tableau):
    t = lire(tableau)
    return _trier(t[t["type"] != "SOLDE"].reset_index(drop=True))
