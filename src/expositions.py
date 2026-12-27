"""
expositions.py — À quoi le portefeuille est-il VRAIMENT exposé ? Et est-il
vraiment diversifié ?

1. ANALYSE EN TRANSPARENCE
   Chaque ETF est « éclaté » selon la composition de l'indice qu'il suit
   (composition_etf.py) : un ETF MSCI World de 10 000 € devient ≈ 7 300 €
   d'actions américaines, 590 € d'actions japonaises, etc. Les actions détenues
   en direct gardent leur pays, leur secteur et leur devise de cotation.

2. LES EXPOSITIONS (en % de la valeur)
   - géographie : pays et régions (poche actions et poche obligations) ;
   - secteurs : poche actions ;
   - devises : exposition RÉELLE au risque de change, sur tout le portefeuille
     (un ETF monde coté en euros reste exposé au dollar, sauf s'il est couvert) ;
   - concentration : poids des plus grosses lignes, règle 5/10/40 des fonds UCITS ;
   - taux : sensibilité (duration) de la poche obligataire.

3. LA DIVERSIFICATION RÉELLE (corrélations)
   Dix lignes qui montent et baissent ensemble ne valent qu'UN pari. On regroupe
   les titres par « blocs » de titres très corrélés (classification hiérarchique),
   et on mesure :
   - la corrélation moyenne pondérée entre les lignes ;
   - le ratio de diversification Σ wᵢσᵢ / σₚ (1 = aucune diversification) ;
   - le nombre de blocs indépendants ;
   - la corrélation moyenne les jours de forte baisse (les corrélations
     montent pendant les crises : c'est là que la diversification est utile).

Les repères, le diagnostic et le prochain versement sont dans src/diversification.py.
"""

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, leaves_list, linkage
from scipy.spatial.distance import squareform

from . import composition_etf as ce
from . import cryptos

SANS_PAYS = "Sans pays"                    # or, cryptoactifs
NON_CLASSE = "Non classé"
REGIONS_FONDS = {"Monde", "Monde (ETF)", "Zone euro", "Émergents"}
SEUIL_BLOC = 0.7                 # corrélation à partir de laquelle deux titres forment un même « pari »

# Indices « larges » dont une action en direct fait probablement aussi partie
GRANDS_INDICES = ["S&P 500", "Nasdaq-100", "CAC 40", "DAX", "Euro Stoxx 50", "FTSE 100", "SMI", "AEX",
                  "Nikkei 225", "S&P/TSX 60", "S&P/ASX 200", "IBEX 35", "FTSE MIB", "BEL 20", "Hang Seng"]


# ======================================================================
# 1. Analyse en transparence
# ======================================================================
def _est_un_fonds(ticker, ligne):
    return (ticker in ce.ETF_INDICE or str(ligne.get("secteur", "")) == "ETF diversifié"
            or str(ligne.get("region", "")) in REGIONS_FONDS or str(ligne.get("pays", "")) in REGIONS_FONDS
            or "ETF" in str(ligne.get("nom", "")) or "UCITS" in str(ligne.get("nom", "")))


def _devise_obligations(indice, devise_cotation):
    if indice is None:
        return devise_cotation
    if "euro" in indice or "zone euro" in indice:
        return "EUR"
    return "USD"


def transparence(positions):
    """Tableau « éclaté » : une ligne par (titre détenu, pays, secteur).

    Colonnes : ticker, nom, classe, pays, region, secteur, devise, poids (fraction
    de la valeur totale), indice (indice suivi si c'est un ETF, sinon None).
    """
    total = positions["valeur"].sum()
    lignes = []
    for ticker, p in positions.iterrows():
        w = float(p["valeur"] / total) if total else 0.0
        classe = p.get("classe", "Actions")
        nom = p.get("nom", ticker)
        devise_cot = p.get("devise", "EUR")
        base = {"ticker": ticker, "nom": nom, "classe": classe}
        if classe in ("Or", cryptos.CLASSE):
            lignes.append({**base, "pays": SANS_PAYS, "region": SANS_PAYS, "secteur": None,
                           "devise": classe, "poids": w, "indice": None})
            continue
        indice = (p.get("indice") if p.get("indice") in ce.PAYS_PAR_INDICE else None) or \
            (ce.indice_suivi(ticker, nom) if (_est_un_fonds(ticker, p) or classe == "Obligations") else None)
        couvert = ce.est_couvert(nom)
        if indice is None:
            pays = p.get("pays", NON_CLASSE)
            if pays in ("Zone euro",) and classe == "Obligations":
                indice = "Emprunts d'État zone euro"
            elif pays not in ce.PAYS:
                region = p.get("region", NON_CLASSE)
                lignes.append({**base, "pays": NON_CLASSE, "region": region if region not in REGIONS_FONDS
                               else NON_CLASSE, "secteur": p.get("secteur") if classe == "Actions" else None,
                               "devise": devise_cot, "poids": w, "indice": None})
                continue
            else:
                devise = devise_cot if classe == "Actions" else _devise_obligations(None, devise_cot)
                lignes.append({**base, "pays": pays, "region": ce.region_du_pays(pays),
                               "secteur": p.get("secteur") if classe == "Actions" else None,
                               "devise": "EUR" if couvert else devise, "poids": w, "indice": None})
                continue
        repartition = ce.pays_de(indice)
        secteurs = ce.secteurs_de(indice) if classe == "Actions" else None
        for pays, part in repartition.items():
            if classe == "Actions":
                devise = "EUR" if couvert else (ce.devise_du_pays(pays) or devise_cot)
            else:
                devise = "EUR" if couvert else _devise_obligations(indice, devise_cot)
            if secteurs is None:
                lignes.append({**base, "pays": pays, "region": ce.region_du_pays(pays),
                               "secteur": NON_CLASSE if classe == "Actions" else None,
                               "devise": devise, "poids": w * part, "indice": indice})
            else:                                   # pays × secteurs (hypothèse : même mix sectoriel partout)
                for secteur, ps in secteurs.items():
                    lignes.append({**base, "pays": pays, "region": ce.region_du_pays(pays), "secteur": secteur,
                                   "devise": devise, "poids": w * part * ps, "indice": indice})
    return pd.DataFrame(lignes, columns=["ticker", "nom", "classe", "pays", "region", "secteur", "devise",
                                         "poids", "indice"])


def repartition(transp, colonne, classe=None, normaliser=False):
    """Poids par modalité de `colonne` (pays, region, secteur, devise, classe), triés.

    classe : limiter à une classe d'actifs (ex. "Actions") ;
    normaliser : poids en % de cette classe (sinon en % de tout le portefeuille)."""
    t = transp if classe is None else transp[transp["classe"] == classe]
    s = t.groupby(colonne, dropna=True)["poids"].sum().sort_values(ascending=False)
    if normaliser and s.sum() > 0:
        s = s / s.sum()
    return s


def carte_pays(transp, positions):
    """Données de la carte du monde (poche actions) : un pays par ligne.

    Colonnes : pays, iso3, poids (en % de la poche actions), valeur (€), nb_titres, titres."""
    actions = transp[(transp["classe"] == "Actions") & transp["pays"].isin(ce.PAYS)]
    if actions.empty:
        return pd.DataFrame(columns=["pays", "iso3", "poids", "valeur", "nb_titres", "titres"])
    total_actions = transp.loc[transp["classe"] == "Actions", "poids"].sum()
    valeur_totale = positions["valeur"].sum()
    lignes = []
    for pays, groupe in actions.groupby("pays"):
        par_titre = groupe.groupby("nom")["poids"].sum().sort_values(ascending=False)
        lignes.append({"pays": pays, "iso3": ce.iso3(pays), "poids": groupe["poids"].sum() / total_actions,
                       "valeur": groupe["poids"].sum() * valeur_totale, "nb_titres": len(par_titre),
                       "titres": list(par_titre.index)})
    return pd.DataFrame(lignes).sort_values("poids", ascending=False).reset_index(drop=True)


def part_hors_carte(transp):
    """Part du portefeuille absente de la carte, par classe (obligations, or, non classé)."""
    hors = transp[~((transp["classe"] == "Actions") & transp["pays"].isin(ce.PAYS))]
    return hors.groupby("classe")["poids"].sum()


# ======================================================================
# 2. Concentration et taux
# ======================================================================
def concentration(positions, transp):
    """Indicateurs de concentration, ligne par ligne (un ETF diversifié n'est pas
    une concentration : la règle 5/10/40 porte sur les émetteurs en direct)."""
    w = (positions["valeur"] / positions["valeur"].sum()).sort_values(ascending=False)
    directs = [t for t in w.index if transp.loc[transp["ticker"] == t, "indice"].isna().all()
               and positions.at[t, "classe"] == "Actions"]
    w_directs = w[directs]
    return {
        "top5": float(w.head(5).sum()),
        "top10": float(w.head(10).sum()),
        "nb_lignes": int(len(w)),
        "nb_effectif": float(1 / (w ** 2).sum()) if len(w) else 0.0,
        "plus_grosse_action": (w_directs.index[0], float(w_directs.iloc[0])) if len(w_directs) else None,
        "actions_plus_5": float(w_directs[w_directs > 0.05].sum()),
        "nb_actions_plus_5": int((w_directs > 0.05).sum()),
        "poids": w,
    }


def doublons_probables(positions, transp, fiches=None):
    """Actions détenues en direct qui font probablement AUSSI partie d'un ETF détenu.

    fiches : fiche des titres (colonne « indices » de la base locale, si disponible)."""
    etf = transp.dropna(subset=["indice"]).groupby("indice")["poids"].sum()
    etf = etf[[i for i in etf.index if i in ce.SECTEURS_PAR_INDICE]]        # ETF actions seulement
    if etf.empty:
        return []
    resultat = []
    for ticker, p in positions.iterrows():
        if p.get("classe") != "Actions" or not transp.loc[transp["ticker"] == ticker, "indice"].isna().all():
            continue
        appartenance = ""
        if fiches is not None and ticker in fiches.index and "indices" in fiches.columns:
            appartenance = str(fiches.at[ticker, "indices"] or "")
        pays = p.get("pays")
        for indice in etf.index:
            dans = indice in appartenance
            if indice in ("MSCI World", "MSCI ACWI", "MSCI EAFE") and pays in ce.pays_de(indice).index:
                dans = dans or any(g in appartenance for g in GRANDS_INDICES) or not appartenance
            elif indice == "MSCI Europe":
                dans = dans or (ce.region_du_pays(pays) in ("Europe", "Royaume-Uni", "Suisse")
                                and (not appartenance or any(g in appartenance for g in GRANDS_INDICES)))
            elif indice in ("S&P 500", "US Total Market"):
                dans = dans or (pays == "États-Unis" and (not appartenance or "S&P 500" in appartenance))
            if dans:
                total = positions["valeur"].sum() if "valeur" in positions.columns else 0
                resultat.append({"ticker": ticker, "nom": p.get("nom", ticker), "indice": indice,
                                 # poids de la ligne détenue en direct (la part via l'ETF n'est pas connue au titre près)
                                 "exposition": float(p.get("valeur", 0) / total) if total else 1.0})
                break
    return resultat


def taux(positions):
    """Sensibilité aux taux de la poche obligataire.

    duration moyenne (pondérée, en années) et perte estimée si les taux montent
    de 1 point : ≈ duration × 1 % × valeur (approximation au premier ordre)."""
    if "classe" not in positions.columns:
        return None
    oblig = positions[positions["classe"] == "Obligations"]
    if oblig.empty:
        return None
    d = pd.to_numeric(oblig.get("duration"), errors="coerce")
    valeurs = oblig["valeur"][d.notna()]
    if valeurs.sum() <= 0:
        return None
    duration = float((d.dropna() * valeurs).sum() / valeurs.sum())
    total = positions["valeur"].sum()
    perte = float((d.dropna() * valeurs).sum() * 0.01)
    return {"duration": duration, "part_obligations": float(oblig["valeur"].sum() / total),
            "perte_1pt": perte, "perte_1pt_pct": perte / total,
            "couverture": float(valeurs.sum() / oblig["valeur"].sum())}


# ======================================================================
# 3. Écarts à l'indice de référence et part du risque
# ======================================================================
def ecarts_indice(transp, fiche_indice):
    """Sur- / sous-pondérations de la poche actions par rapport à l'indice choisi.

    Renvoie {"classe": DataFrame, "pays": DataFrame, "secteur": DataFrame, "region": DataFrame} ;
    chaque DataFrame a les colonnes portefeuille, indice, ecart (fractions)."""
    resultat = {}
    part_actions = transp.loc[transp["classe"] == "Actions", "poids"].sum()
    classes = transp.groupby("classe")["poids"].sum()
    cible = pd.Series({"Actions": fiche_indice.part_actions, "Obligations": 1 - fiche_indice.part_actions})
    if fiche_indice.famille == "Monétaire":
        cible = pd.Series({"Monétaire": 1.0})
    tableau = pd.DataFrame({"portefeuille": classes, "indice": cible}).fillna(0.0)
    tableau["ecart"] = tableau["portefeuille"] - tableau["indice"]
    resultat["classe"] = tableau.sort_values("portefeuille", ascending=False)
    if fiche_indice.composition and part_actions > 0:
        for colonne, reference in [("pays", ce.pays_de(fiche_indice.composition)),
                                   ("secteur", ce.secteurs_de(fiche_indice.composition))]:
            if reference is None:
                continue
            port = repartition(transp, colonne, "Actions", normaliser=True)
            port = port.drop(NON_CLASSE, errors="ignore")
            tableau = pd.DataFrame({"portefeuille": port, "indice": reference}).fillna(0.0)
            tableau["ecart"] = tableau["portefeuille"] - tableau["indice"]
            tableau = tableau[(tableau["portefeuille"] >= 0.005) | (tableau["indice"] >= 0.005)]
            resultat[colonne] = tableau.sort_values("ecart", key=abs, ascending=False)
        reg_ref = ce.pays_de(fiche_indice.composition).groupby(ce.region_du_pays).sum()
        port = repartition(transp, "region", "Actions", normaliser=True).drop(NON_CLASSE, errors="ignore")
        tableau = pd.DataFrame({"portefeuille": port, "indice": reg_ref}).fillna(0.0)
        tableau["ecart"] = tableau["portefeuille"] - tableau["indice"]
        resultat["region"] = tableau.sort_values("portefeuille", ascending=False)
    return resultat


def risque_par_groupe(transp, part_risque_par_ligne, colonne):
    """Part du risque par groupe (pays, région, secteur, devise, classe).

    La contribution au risque de chaque ligne (budget_risque.py) est répartie
    entre ses groupes au prorata de son exposition (ETF éclatés)."""
    t = transp.copy()
    poids_ligne = t.groupby("ticker")["poids"].transform("sum")
    t["part_risque"] = t["ticker"].map(part_risque_par_ligne).fillna(0.0) * t["poids"] / poids_ligne
    g = t.groupby(colonne).agg(poids=("poids", "sum"), part_risque=("part_risque", "sum"))
    return g.sort_values("part_risque", ascending=False)


# ======================================================================
# 4. Corrélations et diversification réelle
# ======================================================================
def rendements_quotidiens(prix_hist, tickers):
    return prix_hist[list(tickers)].ffill().pct_change().dropna(how="all").dropna()


def ordre_regroupement(correlations):
    """Ordre des titres qui place côte à côte ceux qui bougent ensemble
    (classification hiérarchique, distance = 1 − corrélation, lien moyen)."""
    c = correlations.fillna(0.0)
    if len(c) < 3:
        return list(c.index)
    distance = np.clip(1 - c.to_numpy(), 0, 2)
    np.fill_diagonal(distance, 0)
    z = linkage(squareform(distance, checks=False), method="average")
    return [c.index[i] for i in leaves_list(z)]


def blocs_correles(correlations, poids, seuil=SEUIL_BLOC):
    """Groupes de titres dont la corrélation moyenne dépasse `seuil` : chacun est
    en pratique UN seul pari. Renvoie (liste de blocs ≥ 2 titres, nombre total de blocs)."""
    c = correlations.fillna(0.0)
    if len(c) < 2:
        return [], len(c)
    distance = np.clip(1 - c.to_numpy(), 0, 2)
    np.fill_diagonal(distance, 0)
    z = linkage(squareform(distance, checks=False), method="average")
    etiquettes = fcluster(z, t=1 - seuil, criterion="distance")
    blocs = []
    for k in np.unique(etiquettes):
        membres = [c.index[i] for i in np.where(etiquettes == k)[0]]
        if len(membres) < 2:
            continue
        sous = c.loc[membres, membres].to_numpy()
        moyenne = float(sous[np.triu_indices(len(membres), 1)].mean())
        blocs.append({"tickers": membres, "poids": float(poids.reindex(membres).fillna(0).sum()),
                      "correlation": moyenne})
    blocs.sort(key=lambda b: b["poids"], reverse=True)
    return blocs, int(len(np.unique(etiquettes)))


def correlation_moyenne_ponderee(correlations, poids):
    """Σ_{i≠j} wᵢwⱼρᵢⱼ / Σ_{i≠j} wᵢwⱼ : la corrélation « typique » entre deux euros investis."""
    w = poids.reindex(correlations.index).fillna(0).to_numpy()
    c = correlations.fillna(0).to_numpy()
    produit = np.outer(w, w)
    np.fill_diagonal(produit, 0)
    return float((produit * c).sum() / produit.sum()) if produit.sum() > 0 else float("nan")


def ratio_diversification(rendements, poids):
    """Σ wᵢσᵢ / σₚ : 1 = aucune diversification ; plus il est élevé, plus les
    lignes se compensent."""
    w = poids.reindex(rendements.columns).fillna(0).to_numpy()
    cov = rendements.cov().to_numpy()
    vol_p = float(np.sqrt(w @ cov @ w))
    return float(w @ np.sqrt(np.diag(cov)) / vol_p) if vol_p > 0 else float("nan")


def paires_extremes(correlations, n=5):
    """Les n paires les plus corrélées."""
    c = correlations.where(np.triu(np.ones(correlations.shape, dtype=bool), 1))
    paires = c.stack().sort_values(ascending=False)
    return [(a, b, float(v)) for (a, b), v in paires.head(n).items()]


def diversifiants(rendements, poids, n=5):
    """Lignes les moins corrélées au RESTE du portefeuille (corrélation entre la
    ligne et le portefeuille sans elle)."""
    w = poids.reindex(rendements.columns).fillna(0)
    resultat = {}
    for t in rendements.columns:
        reste = w.drop(t)
        if reste.sum() <= 0:
            continue
        r_reste = rendements[reste.index] @ (reste / reste.sum())
        resultat[t] = float(np.corrcoef(rendements[t], r_reste)[0, 1])
    return pd.Series(resultat).sort_values().head(n)


def correlation_en_crise(rendements, poids, quantile=0.10, minimum=30):
    """Corrélation moyenne pondérée les jours où le portefeuille fait partie de
    ses 10 % pires journées (None si trop peu de jours)."""
    w = poids.reindex(rendements.columns).fillna(0)
    r_port = rendements @ (w / w.sum())
    jours = r_port[r_port <= r_port.quantile(quantile)].index
    if len(jours) < minimum:
        return None
    sous = rendements.loc[jours]
    sous = sous.loc[:, sous.std() > 0]
    return correlation_moyenne_ponderee(sous.corr(), w)


def correlations_par_groupe(rendements, poids, groupes):
    """Corrélations entre les rendements des sous-portefeuilles (un par groupe).

    groupes : Series ticker -> groupe (classe, région, secteur…)."""
    w = poids.reindex(rendements.columns).fillna(0)
    series = {}
    for nom, membres in groupes.reindex(rendements.columns).groupby(groupes.reindex(rendements.columns)):
        tickers = list(membres.index)
        wg = w[tickers]
        if wg.sum() <= 0:
            continue
        series[nom] = rendements[tickers] @ (wg / wg.sum())
    tableau = pd.DataFrame(series)
    poids_groupes = pd.Series({g: float(w[groupes.reindex(rendements.columns) == g].sum()) for g in tableau.columns})
    return tableau.corr(), poids_groupes


def diversification(prix_hist, positions, sans=()):
    """Tous les indicateurs de diversification réelle. sans : les titres sans cotation, dont le prix saisi ne bouge pas : les compter
    parmi les lignes qui amortissent les baisses serait faux."""
    tickers = [t for t in positions.index if t in prix_hist.columns and t not in sans]
    poids = (positions["valeur"] / positions["valeur"].sum()).reindex(tickers)
    rendements = rendements_quotidiens(prix_hist, tickers)
    rendements = rendements.loc[:, rendements.std() > 0]
    poids = poids.reindex(rendements.columns)
    corr = rendements.corr()
    blocs, nb_blocs = blocs_correles(corr, poids)
    return {
        "correlations": corr,
        "ordre": ordre_regroupement(corr),
        "poids": poids,
        "rendements": rendements,
        "moyenne": correlation_moyenne_ponderee(corr, poids),
        "ratio": ratio_diversification(rendements, poids),
        "blocs": blocs,
        "nb_blocs": nb_blocs,
        "paires": paires_extremes(corr),
        "diversifiants": diversifiants(rendements, poids),
        "crise": correlation_en_crise(rendements, poids),
        "nb_jours": len(rendements),
    }


def qualificatif(rho):
    a = abs(rho)
    return "très forte" if a >= 0.8 else "forte" if a >= 0.6 else "modérée" if a >= 0.3 else "faible"
