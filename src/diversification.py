"""
diversification.py — Ce qui est bien réparti, ce qui pourrait l'être mieux, et de combien.

LES REPÈRES
    Une part du portefeuille (premier pays, premier secteur, plus grosse action, devises…) est comparée à une zone de
    confort : un usage de gérant, adapté au profil, jamais une règle. Un pays ou un secteur peut aussi peser autant que
    dans le marché mondial (MSCI ACWI), plus une tolérance : détenir un ETF monde n'est pas un défaut.

    Au-delà de la zone, l'écart est chiffré en euros, de deux façons. Avec A la valeur de l'ensemble mesuré (les actions,
    ou tout le portefeuille), p la part constatée et c la limite de la zone :
        argent neuf investi ailleurs : X = A × (p ÷ c − 1)       car p × A ÷ (A + X) = c
        ou somme à déplacer :          Y = A × (p − c)           car (p × A − Y) ÷ A = c

LE PROCHAIN VERSEMENT
    Il est réparti entre les zones les plus en retard sur le marché mondial, trois au plus : une répartition que l'on
    peut vraiment exécuter.

Le logiciel décrit et chiffre ; il ne dit pas quel titre acheter ou vendre, et ce n'est pas un conseil en investissement.
Les parts viennent de src/expositions.py (chaque ETF réparti selon son indice).
"""

import pandas as pd

from . import composition_etf as ce
from . import cryptos
from . import expositions as ex

MONDE = "MSCI ACWI"
# (fin de la zone de confort, « nettement au-dessus »[, tolérance au-dessus du marché mondial])
SEUILS = {
    "Prudent":   {"pays": (0.25, 0.40, 0.10), "secteur": (0.25, 0.35, 0.08), "ligne": (0.05, 0.10), "devises": (0.50, 0.75),
                  "emergents": (0.15, 0.25), "correlation": (0.40, 0.55), "duration": (5.0, 8.0), "cryptos": (0.01, 0.03), "defensifs": 0.12, "doublon": 0.03},
    "Équilibré": {"pays": (0.30, 0.50, 0.15), "secteur": (0.30, 0.40, 0.12), "ligne": (0.10, 0.15), "devises": (0.75, 0.93),
                  "emergents": (0.22, 0.35), "correlation": (0.50, 0.65), "duration": (7.0, 10.0), "cryptos": (0.02, 0.05), "defensifs": 0.08, "doublon": 0.04},
    "Dynamique": {"pays": (0.40, 0.60, 0.25), "secteur": (0.40, 0.55, 0.20), "ligne": (0.12, 0.20), "devises": (0.93, 1.01),
                  "emergents": (0.30, 0.45), "correlation": (0.60, 0.75), "duration": (9.0, 13.0), "cryptos": (0.04, 0.10), "defensifs": 0.05, "doublon": 0.05},
}
# Cryptoactifs : 1 à 2 % selon BlackRock (12/2024), 0 à 4 % selon le profil chez Morgan Stanley (10/2025)
PROFILS = list(SEUILS)
DIMENSIONS = ["geographie", "secteurs", "devises", "concentration", "taux", "diversification"]
NIVEAUX = ["ok", "attention", "alerte"]
DEFENSIFS = ["Santé", "Consommation de base", "Services publics"]


# ======================================================================
# Outils
# ======================================================================
def _niveau(valeur, confort, limite):
    return "alerte" if valeur > limite else "attention" if valeur > confort else "ok"


def _zone(seuils, monde=0.0):
    """(confort, limite) d'une part, en tenant compte de son poids dans le marché mondial."""
    confort, limite, tolerance = seuils
    return min(max(confort, monde + tolerance), 1.0), min(max(limite, monde + 2 * tolerance), 1.0)


def _arrondi(montant):
    """Deux chiffres significatifs : 33 412 € -> 33 000 € (la mesure n'est pas plus précise que cela)."""
    if montant < 10:
        return float(round(montant))
    ordre = 10 ** (len(str(int(montant))) - 2)
    return float(round(montant / ordre) * ordre)


def _montants(part, confort, ensemble):
    """(argent neuf à investir ailleurs, somme à déplacer) pour ramener une part à la zone de confort."""
    if part <= confort or confort <= 0:
        return 0.0, 0.0
    return _arrondi(ensemble * (part / confort - 1)), _arrondi(ensemble * (part - confort))


def sources(transp, colonne, valeur, classe="Actions", combien=3):
    """Les lignes qui apportent une exposition : [(nom, part de l'ensemble)], de la plus grosse à la plus petite."""
    ensemble = transp if classe is None else transp[transp["classe"] == classe]
    total = ensemble["poids"].sum()
    apports = ensemble[ensemble[colonne] == valeur].groupby("nom")["poids"].sum().sort_values(ascending=False) / (total or 1)
    return [(nom, float(p)) for nom, p in apports.head(combien).items() if p > 0.004]


# ======================================================================
# Les repères
# ======================================================================
def reperes(positions, transp, div=None, profil="Équilibré"):
    """Liste de repères : {cle, dimension, sujet, part, confort, limite, monde, maximum, niveau, verser, deplacer, perte, sources}.
    `perte` : ce que coûterait un choc usuel (20 % sur un pays ou un secteur, 30 % sur une action, 50 % sur les cryptoactifs, 10 %
    sur le dollar, un point de taux). `monde` : la même part dans le marché mondial, quand elle existe."""
    s = SEUILS.get(profil, SEUILS["Équilibré"])
    total = float(positions["valeur"].sum())
    part_actions = float(transp.loc[transp["classe"] == "Actions", "poids"].sum())
    actions, sortie = total * part_actions, []

    def ajouter(cle, dimension, sujet, part, zone, ensemble=0.0, monde=None, perte=0.0, maximum=1.0, origine=()):
        verser, deplacer = _montants(part, zone[0], ensemble) if ensemble else (0.0, 0.0)
        sortie.append({"cle": cle, "dimension": dimension, "sujet": sujet, "part": float(part), "confort": zone[0], "limite": zone[1],
                       "monde": monde, "maximum": max(maximum, float(part) * 1.1), "niveau": _niveau(part, *zone[:2]),
                       "verser": verser, "deplacer": deplacer, "perte": _arrondi(perte), "sources": list(origine)})

    if part_actions > 0.05:
        for cle, dimension, colonne in (("pays", "geographie", "pays"), ("secteur", "secteurs", "secteur")):
            parts = ex.repartition(transp, colonne, "Actions", normaliser=True).drop(ex.NON_CLASSE, errors="ignore")
            reference = ce.pays_de(MONDE) if colonne == "pays" else ce.secteurs_de(MONDE)
            if parts.empty:
                continue
            # le plus loin de sa zone de confort (les États-Unis pèsent déjà 64 % du marché mondial : ce n'est pas toujours le premier)
            premier = max(parts.head(4).index, key=lambda x: parts[x] - _zone(s[cle], reference.get(x, 0.0))[0])
            if parts[premier] <= _zone(s[cle], reference.get(premier, 0.0))[0]:
                premier = parts.index[0]
            monde = float(reference.get(premier, 0.0))
            ajouter(cle, dimension, premier, parts[premier], _zone(s[cle], monde), actions, monde, 0.20 * parts[premier] * actions,
                    origine=sources(transp, colonne, premier))
    conc = ex.concentration(positions, transp)
    if conc["plus_grosse_action"]:
        ticker, part = conc["plus_grosse_action"]
        ajouter("ligne", "concentration", str(positions.at[ticker, "nom"]), part, s["ligne"], total, perte=0.30 * part * total, maximum=0.25)
    part_cryptos = float(transp.loc[transp["classe"] == cryptos.CLASSE, "poids"].sum())
    if part_cryptos > 0.001:
        ajouter("cryptos", "concentration", "", part_cryptos, s["cryptos"], total, perte=0.50 * part_cryptos * total, maximum=0.20,
                origine=sources(transp, "classe", cryptos.CLASSE, None) if (transp["classe"] == cryptos.CLASSE).sum() > 1 else ())
    devises = ex.repartition(transp, "devise").drop(["Or", cryptos.CLASSE], errors="ignore")
    hors_euro = devises.drop("EUR", errors="ignore")
    if devises.sum() > 0.01:                                     # or et cryptoactifs seuls : aucune monnaie à regarder
        ajouter("devises", "devises", hors_euro.index[0] if len(hors_euro) else "", hors_euro.sum(), s["devises"], total,
                perte=0.10 * float(devises.get("USD", 0.0)) * total)
    if div is not None and div["moyenne"] == div["moyenne"]:
        ajouter("correlation", "diversification", "", max(div["moyenne"], 0.0), s["correlation"])
    tx = ex.taux(positions)
    if tx:
        ajouter("taux", "taux", "", tx["duration"], s["duration"], perte=tx["perte_1pt"], maximum=15.0)
    return sortie


def manques(transp, colonne="region", combien=3, seuil=0.015):
    """Ce qui est le moins représenté dans la poche actions face au marché mondial : [{nom, part, monde, montant}] ;
    montant : l'argent neuf qui, placé là, amènerait cette part à son poids mondial."""
    actions = transp.loc[transp["classe"] == "Actions", "poids"].sum()
    if actions <= 0.05:
        return []
    parts = ex.repartition(transp, colonne, "Actions", normaliser=True)
    monde = ce.secteurs_de(MONDE) if colonne == "secteur" else ce.pays_de(MONDE).groupby(ce.region_du_pays).sum()
    ecarts = (monde - parts.reindex(monde.index).fillna(0.0)).sort_values(ascending=False)
    return [{"nom": nom, "part": float(parts.get(nom, 0.0)), "monde": float(monde[nom]), "montant": float(e * actions / (1 - monde[nom]))}
            for nom, e in ecarts.head(combien).items() if e >= seuil]


# ======================================================================
# Le prochain versement
# ======================================================================
def prochain_versement(positions, transp, montant, zones_max=3):
    """Répartit un versement en actions entre les zones les plus en retard sur le marché mondial.

    Renvoie un tableau (index : zone) : part avant, part après, part mondiale, montant, ligne déjà détenue qui va dans cette
    zone ; et l'écart total au marché mondial avant et après (en fraction). None s'il n'y a pas de poche actions."""
    actions = float(transp.loc[transp["classe"] == "Actions", "poids"].sum()) * float(positions["valeur"].sum())
    if actions <= 0:
        return None
    parts = ex.repartition(transp, "region", "Actions", normaliser=True).drop(ex.NON_CLASSE, errors="ignore")
    monde = ce.pays_de(MONDE).groupby(ce.region_du_pays).sum()
    valeurs = (parts * actions).reindex(monde.index.union(parts.index)).fillna(0.0)
    retards = (monde.reindex(valeurs.index).fillna(0.0) * (actions + montant) - valeurs).sort_values(ascending=False)
    zones = [z for z in retards.index[:zones_max] if retards[z] > 0]
    if len(zones) > 1:                                       # pas de miettes : une zone reçoit au moins 15 % du versement
        zones = [z for z in zones if retards[z] >= 0.15 * retards[zones].sum()] or zones[:1]
    pas = 10.0 if montant >= 200 else 1.0
    verse = (retards[zones] / retards[zones].sum() * montant / pas).round() * pas if zones else pd.Series(dtype=float)
    if len(verse):
        verse.iloc[0] += montant - verse.sum()               # l'arrondi reste dans la première zone
    apres = valeurs.add(verse, fill_value=0.0)
    ecart = lambda v: float((v / v.sum() - monde.reindex(v.index).fillna(0.0)).clip(lower=0).sum())
    tableau = pd.DataFrame({"avant": valeurs / actions, "apres": apres / apres.sum(), "monde": monde.reindex(valeurs.index).fillna(0.0),
                            "montant": verse.reindex(valeurs.index).fillna(0.0)})
    tableau["ligne"] = [_ligne_dans(transp, zone) for zone in tableau.index]
    return {"zones": tableau.sort_values(["montant", "avant"], ascending=False), "ecart_avant": ecart(valeurs), "ecart_apres": ecart(apres)}


def _ligne_dans(transp, zone, minimum=0.5):
    """La plus grosse ligne déjà détenue dont au moins la moitié va dans cette zone ("" s'il n'y en a pas)."""
    actions = transp[transp["classe"] == "Actions"]
    dans = actions[actions["region"] == zone].groupby("nom")["poids"].sum()
    part = dans / actions.groupby("nom")["poids"].sum().reindex(dans.index)
    return str(dans[part >= minimum].idxmax()) if (part >= minimum).any() else ""


# ======================================================================
# Le diagnostic en phrases (page Diversification, « Ce qu'il faut retenir », Excel, rapport, simulateur)
# ======================================================================
def _constat(dimension, niveau, titre, risque="", pistes=(), **valeurs):
    """Un constat : textes en français (clés de traduction) et valeurs à insérer."""
    return {"dimension": dimension, "niveau": niveau, "titre": titre, "risque": risque, "pistes": list(pistes), "valeurs": valeurs}


REVENIR = "Pour revenir à {confort} : environ {verser} d'argent neuf investi ailleurs, ou {deplacer} à déplacer."


def diagnostic(positions, transp, div=None, profil="Équilibré", f_pct=None, f_nom=None, f_eur=None, doublons=None):
    """Liste des constats, de ce qui mérite le plus un regard à ce qui va bien. f_pct, f_eur, f_nom : mise en forme des parts,
    des montants et des noms (pays, secteurs) ; les textes restent en français, ce sont des clés de traduction."""
    f_pct = f_pct or (lambda x: f"{x * 100:.0f} %")
    f_eur = f_eur or (lambda x: f"{x:,.0f} €".replace(",", " "))
    f_nom = f_nom or (lambda x: x)
    s = SEUILS.get(profil, SEUILS["Équilibré"])
    constats, mesures = [], {r["cle"]: r for r in reperes(positions, transp, div, profil)}
    ecrire = lambda liste: ", ".join(f"{nom} ({f_pct(p)})" for nom, p in liste)

    def hors_zone(cle, titre, risque, pistes, **valeurs):
        r = mesures[cle]
        constats.append(_constat(r["dimension"], r["niveau"], titre, risque, pistes, poids=f_pct(r["part"]), confort=f_pct(r["confort"]),
                                 verser=f_eur(r["verser"]), deplacer=f_eur(r["deplacer"]), perte=f_eur(r["perte"]), sources=ecrire(r["sources"]), **valeurs))

    # --- Géographie et secteurs (poche actions) ---
    for cle in ("pays", "secteur"):
        if cle not in mesures:
            continue
        r = mesures[cle]
        if r["niveau"] != "ok":
            hors_zone(cle, "{sujet} : {poids} de vos actions, au-delà de la zone de confort ({confort}).",
                      "Une baisse de 20 % de cette seule bourse ferait perdre environ {perte}." if cle == "pays" else
                      "Une baisse de 20 % de ce seul secteur ferait perdre environ {perte}.",
                      [REVENIR, "Cette part vient surtout de {sources}."] if r["sources"] else [REVENIR], sujet=f_nom(r["sujet"]))
        else:
            constats.append(_constat(r["dimension"], "ok", "Premier pays : {sujet}, {poids} de vos actions ({monde} dans le marché mondial)." if cle == "pays"
                                     else "Premier secteur : {sujet}, {poids} de vos actions ({monde} dans le marché mondial).",
                                     sujet=f_nom(r["sujet"]), poids=f_pct(r["part"]), monde=f_pct(r["monde"])))
    if "secteur" in mesures:
        secteurs = ex.repartition(transp, "secteur", "Actions", normaliser=True).drop(ex.NON_CLASSE, errors="ignore")
        defensifs, monde = float(secteurs.reindex(DEFENSIFS).sum()), float(ce.secteurs_de(MONDE).reindex(DEFENSIFS).sum())
        if defensifs < s["defensifs"]:
            constats.append(_constat("secteurs", "attention", "Peu de secteurs défensifs : {poids} de vos actions, contre {monde} dans le marché mondial.",
                                     "La santé, la consommation de base et les services publics amortissent souvent les baisses.",
                                     ["C'est un choix possible pour qui vise le long terme ; le savoir évite d'être surpris par une forte baisse."],
                                     poids=f_pct(defensifs), monde=f_pct(monde)))
        emergents = float(ex.repartition(transp, "region", "Actions", normaliser=True).get("Émergents", 0.0))
        if emergents > s["emergents"][0]:
            constats.append(_constat("geographie", _niveau(emergents, *s["emergents"]), "Pays émergents : {poids} de vos actions, contre {monde} dans le marché mondial.",
                                     "Ces marchés varient davantage : politique, monnaies, règles pour les actionnaires étrangers.",
                                     ["Un ETF large y répartit le risque mieux que quelques titres."], poids=f_pct(emergents),
                                     monde=f_pct(ce.pays_de(MONDE).groupby(ce.region_du_pays).sum().get("Émergents", 0.0))))

    # --- Devises ---
    r = mesures.get("devises")
    if r and r["niveau"] != "ok":
        hors_zone("devises", "{poids} du portefeuille dépend d'une autre monnaie que l'euro, d'abord le {devise}.",
                  "Si le dollar perdait 10 % face à l'euro, vous perdriez environ {perte}. Il monte aussi souvent pendant les crises : ce risque se compense en partie.",
                  ["Des parts couvertes en euros (« EUR Hedged ») effacent ce risque ; en déplacer {deplacer} ramènerait à {confort}."], devise=f_nom(r["sujet"]))
    elif r:
        constats.append(_constat("devises", "ok", "Monnaies : {poids} hors euro, dans la zone de confort.", poids=f_pct(r["part"])))

    # --- Concentration ---
    conc = ex.concentration(positions, transp)
    if "ligne" in mesures and mesures["ligne"]["niveau"] != "ok":
        hors_zone("ligne", "{sujet} : {poids} du portefeuille sur une seule entreprise (confort : {confort}).",
                  "Une chute de 30 % de ce titre coûterait environ {perte}.", [REVENIR], sujet=mesures["ligne"]["sujet"])
    if "cryptos" in mesures:
        if mesures["cryptos"]["niveau"] != "ok":
            hors_zone("cryptos", "Cryptoactifs : {poids} du portefeuille, au-delà de la zone de confort ({confort}).",
                      "Le bitcoin a perdu plus de la moitié de sa valeur en 2018, puis en 2022 : une baisse de 50 % vous coûterait environ {perte}.", [REVENIR])
        else:
            constats.append(_constat("concentration", "ok", "Cryptoactifs : {poids} du portefeuille, dans la zone de confort.", poids=f_pct(mesures["cryptos"]["part"])))
    if conc["actions_plus_5"] > 0.40:
        constats.append(_constat("concentration", "alerte" if conc["actions_plus_5"] > 0.60 else "attention",
                                 "{n} actions de plus de 5 % totalisent {poids} du portefeuille.",
                                 "Le résultat dépend de quelques entreprises. À titre de comparaison, un fonds grand public s'arrête à 40 %.",
                                 [], n=conc["nb_actions_plus_5"], poids=f_pct(conc["actions_plus_5"])))
    doublons = [d for d in (doublons or []) if d.get("exposition", 1.0) >= s["doublon"]]      # les petites lignes ne sont que du bruit
    if doublons:
        constats.append(_constat("concentration", "attention", "{noms} : détenu(s) en direct, et sans doute aussi dans votre ETF {indice}.",
                                 "Votre exposition à ces entreprises est plus forte que leur seule ligne ne le montre.",
                                 ["À garder en tête avant de les renforcer."],
                                 noms=", ".join(d["nom"] for d in doublons[:4]) + ("…" if len(doublons) > 4 else ""), indice=doublons[0]["indice"]))
    if not any(c["dimension"] == "concentration" and c["niveau"] != "ok" for c in constats):
        if "ligne" in mesures:
            constats.append(_constat("concentration", "ok", "Aucune entreprise ne pèse trop : la plus grosse, {sujet}, fait {poids}.", sujet=mesures["ligne"]["sujet"], poids=f_pct(mesures["ligne"]["part"])))
        elif (transp["classe"] == "Actions").any():
            constats.append(_constat("concentration", "ok", "Aucune action détenue en direct : vos fonds répartissent déjà l'argent entre de nombreuses entreprises."))

    # --- Taux ---
    if "taux" in mesures:
        r = mesures["taux"]
        constats.append(_constat("taux", r["niveau"], "Obligations : si les taux montent d'un point, elles perdent environ {perte} (sensibilité de {duration} ans).",
                                 "" if r["niveau"] == "ok" else "Plus cette sensibilité est longue, plus leur prix réagit aux taux, à la baisse comme à la hausse.",
                                 [] if r["niveau"] == "ok" else ["Des obligations plus courtes (1 à 3 ans) réagissent moins."],
                                 duration=f"{r['part']:.1f}".replace(".", ","), perte=f_eur(r["perte"])))

    # --- Diversification réelle ---
    if div is not None:
        _ensemble(constats, positions, div, mesures, f_pct)
    constats.sort(key=lambda c: (-NIVEAUX.index(c["niveau"]), DIMENSIONS.index(c["dimension"])))
    return constats


def _ensemble(constats, positions, div, mesures, f_pct):
    """Les lignes qui montent et baissent ensemble : elles comptent pour un seul pari."""
    virgule = lambda x: f"{x:.2f}".replace(".", ",")
    noms = lambda tickers, n: ", ".join(str(positions.at[t, "nom"]) for t in list(tickers)[:n]) + ("…" if len(tickers) > n else "")
    for bloc in div["blocs"][:2]:
        if bloc["poids"] >= 0.20:
            constats.append(_constat("diversification", "alerte" if bloc["poids"] >= 0.45 else "attention",
                                     "{n} lignes évoluent presque ensemble et pèsent {poids} : {noms}.", "Elles comptent pour un seul pari (corrélation de {rho}).",
                                     ["Les regrouper simplifierait le suivi sans changer le risque ; une autre zone ou une autre classe d'actifs le réduirait."],
                                     n=len(bloc["tickers"]), poids=f_pct(bloc["poids"]), noms=noms(bloc["tickers"], 4), rho=virgule(bloc["correlation"])))
    r = mesures.get("correlation")
    if r and r["niveau"] != "ok":
        constats.append(_constat("diversification", r["niveau"], "Vos lignes évoluent souvent dans le même sens (corrélation moyenne de {rho}).",
                                 "Le portefeuille se comporte presque comme un seul placement.",
                                 ["Une autre classe d'actifs (obligations, or) ou une autre zone ferait baisser ce chiffre."], rho=virgule(r["part"])))
    if r and div["crise"] is not None and div["crise"] > r["part"] + 0.15:
        constats.append(_constat("diversification", "attention", "Les jours de forte baisse, vos lignes se suivent davantage (corrélation de {crise}, contre {rho} d'habitude).",
                                 "C'est fréquent : la répartition protège un peu moins au moment des crises.",
                                 ["« Analyses avancées » rejoue 2008 et 2020 sur votre portefeuille."], crise=virgule(div["crise"]), rho=virgule(r["part"])))
    amortisseurs = div["diversifiants"][div["diversifiants"] < 0.2]
    poids = float(div["poids"].reindex(amortisseurs.index).sum())
    if poids >= 0.05:
        constats.append(_constat("diversification", "ok", "Des amortisseurs : {noms} ({poids} du portefeuille) évoluent peu avec le reste.",
                                 noms=noms(amortisseurs.index, 3), poids=f_pct(poids)))
    if len(div["poids"]) > 1 and not any(c["dimension"] == "diversification" for c in constats):
        constats.append(_constat("diversification", "ok", "{n} lignes, {blocs} paris différents : elles ne bougent pas toutes ensemble.",
                                 n=len(div["poids"]), blocs=div["nb_blocs"]))


def synthese(constats):
    """Niveau de chaque dimension : le plus marqué de ses constats (None si elle n'est pas concernée)."""
    niveaux = {d: [c["niveau"] for c in constats if c["dimension"] == d] for d in DIMENSIONS}
    return {d: max(n, key=NIVEAUX.index) if n else None for d, n in niveaux.items()}
