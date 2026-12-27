"""
vues_analyses.py — La page « Analyses avancées » : crises rejouées, performance par classe et secteur, attribution, budget
de risque, stratégies comparées, éligibilité au PEA. Une seule analyse est calculée à la fois, celle qui est choisie.

Les calculs sont dans stress.py, attribution.py, budget_risque.py, backtest.py et fiscalite.py.
"""

import re
from html import escape

import pandas as pd
import streamlit as st

from . import attribution, backtest, budget_risque, composants, fiscalite, langues, stress
from . import graphiques_interactifs as gi
from . import interface as ui
from .affichage import cadre, choisir, html
from .interface import euros, nombre, pct
from .langues import t, td

ANALYSES = {
    "crises": ("Crises et chocs", "Ce que votre portefeuille actuel aurait perdu en 2008, en 2020, ou si le dollar chutait"),
    "groupes": ("Classes et secteurs", "Quelle partie du portefeuille a fait gagner de l'argent, laquelle en a fait perdre"),
    "performance": ("Origine de la performance", "L'écart avec l'indice vient-il du choix des régions ou du choix des titres (attribution de Brinson)"),
    "risque": ("Origine du risque", "Quelles lignes font varier le portefeuille, et à quoi ressemblerait un risque réparti également"),
    "strategies": ("Comparer des stratégies", "Rééquilibrer ou laisser courir, investir en une fois ou progressivement"),
    "pea": ("Éligibilité au PEA", "La part de vos titres qui peut être logée dans un PEA"),
}


# ----------------------------------------------------------------------
# Calculs mis en cache ("_res" n'est pas haché : c'est "cle" qui identifie le calcul)
# ----------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _calcul_attribution(cle, _res):
    debut = _res["historique"].index[0] - pd.Timedelta(days=10)
    cours_indices = attribution.rendements_indices(debut)
    return attribution.attribution_poche_actions(_res, cours_indices)


@st.cache_data(show_spinner=False)
def _calcul_budget(cle, _res, taux_sans_risque):
    return budget_risque.analyse_budget_risque(_res["prix_hist"], _res["positions"], taux_sans_risque)


@st.cache_data(show_spinner=False)
def _calcul_backtest(cle, _res, frais, capital, nb_mois, taux_sans_risque):
    positions = _res["positions"]
    prix = _res["prix_hist"][list(positions.index)].ffill().dropna()
    poids = positions["poids_pct"] / 100
    courbes, stats = backtest.comparer_reequilibrages(prix, poids, frais, taux_sans_risque)
    courbes_dca, resume_dca = backtest.comparer_dca(prix, poids, capital, nb_mois, taux_sans_risque, frais)
    return courbes, stats, courbes_dca, resume_dca


@st.cache_data(show_spinner=False)
def _calcul_stress(cle, _res):
    positions = _res["positions"]
    prix_longs, source = stress.telecharger_historique_long(positions.index)
    historiques, detail = stress.scenarios_historiques(positions, prix_longs)
    hypothetiques = stress.scenarios_hypothetiques(positions, _res["avances"]["beta"])
    return historiques, detail, hypothetiques, source


# ----------------------------------------------------------------------
# Point d'entrée
# ----------------------------------------------------------------------
def afficher(c):
    choix = choisir(t("Analyse"), list(ANALYSES), "analyse_avancee", format_func=lambda x: t(ANALYSES[x][0]))
    st.caption(t(ANALYSES[choix][1]))
    if choix == "crises":
        _stress(c.res, c.cle)
    elif choix == "groupes":
        _par_classe_et_secteur(c.res)
    elif choix == "performance":
        _attribution(c.res, c.cle)
    elif choix == "risque":
        _budget(c.res, c.cle, c.taux)
    elif choix == "strategies":
        _backtest(c.res, c.cle, c.taux)
    else:
        _pea(c)


def _scenario(texte):
    """Nom ou hypothèse d'un scénario, traduit ; espace avant « % » en français."""
    return td(texte) if langues.anglais() else re.sub(r"(\d)%", "\\1\u00a0%", texte)


def _pea(c):
    part, exclus = fiscalite.eligibilite_pea(c.positions)
    hors = c.positions.index.isin(exclus)
    total = c.positions["valeur"].sum()
    with cadre("pea"):
        html(ui.titre_section(t("{part} de vos titres peuvent être logés dans un PEA", part=pct(part, signe=False, decimales=0)),
                              t("Actions de sociétés de l'Union européenne ou de l'Espace économique européen, et fonds éligibles")))
        html(ui.barre_empilee([p for p in ({"nom": t("Éligible au PEA"), "poids": part, "montant": part * total, "couleur": gi.PALETTE[0]},
                                           {"nom": t("Compte-titres ou assurance-vie"), "poids": 1 - part, "montant": (1 - part) * total, "couleur": gi.GRIS_CLAIR}) if p["poids"] > 0]))
    for colonne, cle, titre, lignes in zip(st.columns(2, gap="medium"), ("eligibles", "non_eligibles"), (t("Éligibles au PEA"), t("À garder ailleurs")), (c.positions[~hors], c.positions[hors])):
        with colonne, cadre(cle):
            html(ui.titre_section(titre, t("{n} lignes", n=len(lignes)) if len(lignes) > 1 else t("{n} ligne", n=len(lignes))))
            if len(lignes):
                grosses = lignes.sort_values("valeur", ascending=False)
                reste = grosses["valeur"].iloc[10:].sum() / total
                html(ui.barres_parts([{"nom": x["nom"], "poids": x["valeur"] / total, "montant": x["valeur"]} for _, x in grosses.head(10 if len(grosses) > 11 else 11).iterrows()],
                                     reste=t("Et {n} autres lignes, {part} du portefeuille", n=len(grosses) - 10, part=pct(reste, signe=False, decimales=1)) if len(grosses) > 11 else ""))
    if c.resume["montant_investi"] > 150_000:
        html(ui.note(t("Vous avez investi plus que le plafond de versements du PEA (150 000 €) : tout ne pourrait pas y entrer.")))


# ----------------------------------------------------------------------
# Crises rejouées et chocs hypothétiques
# ----------------------------------------------------------------------
def _stress(res, cle):
    try:
        with st.spinner(t("Rejeu des crises passées (historique depuis 2008)...")):
            historiques, detail, hypothetiques, source = _calcul_stress(cle, res)
    except Exception as erreur:
        st.warning(t("Stress tests indisponibles : {erreur}", erreur=erreur))
        return

    inconnue = float(historiques["part_inconnue"].max())
    historiques.loc[historiques["part_inconnue"] > 0.95, ["variation", "perte_euros"]] = float("nan")     # rien n'a pu être rejoué : « — », pas « 0 % »
    pire, valeur = historiques.loc[historiques["variation"].fillna(0.0).idxmin()], res["resume"]["valeur_actuelle"]
    html(ui.grille([
        ui.carte(t("Pire crise rejouée"), pct(pire["variation"], decimales=1), detail=escape(td(pire["scenario"]))),
        ui.carte(t("Perte correspondante"), euros(pire["perte_euros"], signe=True), detail=t("Sur {montant} aujourd'hui", montant=euros(valeur))),
        ui.carte(t("Bêta du portefeuille"), nombre(res["avances"]["beta"]), detail=t("1 = bouge comme le marché actions")),
    ]))
    gauche, droite = st.columns(2, gap="medium")
    with gauche, cadre("crises"):
        html(ui.titre_section(t("Crises rejouées sur votre portefeuille"), t("Du plus haut au plus bas du marché, avec vos lignes d'aujourd'hui")))
        html(ui.chocs([{"nom": td(s["scenario"]), "detail": f"{langues.date(s['debut'])} → {langues.date(s['fin'])}", "variation": s["variation"], "montant": euros(s["perte_euros"], signe=True)}
                       for _, s in historiques.iterrows()]))
    with droite, cadre("chocs"):
        html(ui.titre_section(t("Et si demain…"), t("Actions : bêta × choc ; dollar : part investie en dollars ; taux : duration")))
        html(ui.chocs([{"nom": _scenario(s["scenario"]), "detail": _scenario(s["hypothese"]), "variation": s["variation"], "montant": euros(s["perte_euros"], signe=True)}
                       for _, s in hypothetiques.iterrows()]))
    if inconnue > 0.005:
        html(ui.note(t("{part} du portefeuille (obligations, or ou cryptoactifs) n'a pas pu être rejoué et compte pour 0 : "
                       "aucun fonds comparable à cette date, ou cours non téléchargés.", part=pct(inconnue, signe=False, decimales=0)), attention=True))
    with st.expander(t("Ligne par ligne"), icon=":material/table:"):
        scenario = st.selectbox(t("Crise"), list(historiques["scenario"]), format_func=td, key="crise_detaillee")
        lignes = detail[detail["scenario"] == scenario].sort_values("variation")
        sources = {"titre": t("son propre cours"), "inconnue": t("inconnue, comptée 0")}
        html(ui.tableau([t("Titre"), t("D'après"), t("Variation")], [(x["nom"], sources.get(x["source"], x["source"]), pct(x["variation"], decimales=1) if x["variation"] == x["variation"] and x["variation"] is not None else "—")
                                                                     for _, x in lignes.iterrows()], textes=2, teintes=(2,), haut=True))
        html(ui.note(t("Quand un titre n'était pas encore coté, l'indice boursier de sa région (ou un fonds obligataire de même catégorie) sert d'approximation : {part} du portefeuille ici. "
                       "Variations en devise locale, hors dividendes. Données : {source}.", part=pct(float(historiques.loc[historiques["scenario"] == scenario, "part_proxy"].iloc[0]), signe=False, decimales=0),
                       source=source if not langues.anglais() else ("Yahoo Finance (live)" if "direct" in source.lower() else "local cache"))))


# ----------------------------------------------------------------------
# Gain par classe d'actifs et par secteur
# ----------------------------------------------------------------------
def _groupes(tableau):
    """Une ligne par groupe : gain en barre et en euros ; au survol, ce gain en % de l'argent investi dans le groupe."""
    lignes = []
    for nom, g in tableau.iterrows():
        combien = t("{n} lignes", n=int(g["lignes"])) if g["lignes"] > 1 else t("{n} ligne", n=int(g["lignes"]))
        detail = t("{lignes}, {part} du portefeuille", lignes=combien, part=pct(g["poids"], signe=False, decimales=1)) if g["valeur"] > 0.5 else t("{lignes}, tout est vendu", lignes=combien)
        lignes.append({"nom": td(nom), "detail": detail, "variation": g["gain"], "texte": euros(g["gain"], signe=True), "montant": pct(g["rendement"], decimales=1) if g["rendement"] == g["rendement"] else "—"})
    return ui.chocs(lignes)


def _par_classe_et_secteur(res):
    classement = res.get("classement")
    if classement is None or classement.empty:
        st.info(t("Classement des titres indisponible."))
        return
    valeurs, investi = res["positions"]["valeur"].to_dict(), res["resume"].get("argent_investi")
    classes, secteurs = (attribution.performance_par_groupe(res["transactions"], valeurs, classement[x].to_dict(), investi) for x in ("classe", "secteur"))
    dernier = secteurs.iloc[-1]
    html(ui.grille([
        ui.carte(t("Classe qui a le plus rapporté"), td(classes.index[0]), detail=euros(classes["gain"].iloc[0], signe=True)),
        ui.carte(t("Secteur qui a le plus rapporté"), td(secteurs.index[0]), detail=euros(secteurs["gain"].iloc[0], signe=True)),
        ui.carte(t("Secteur qui a fait perdre le plus") if dernier["gain"] < 0 else t("Secteur qui a le moins rapporté"), td(secteurs.index[-1]), detail=euros(dernier["gain"], signe=True)),
    ]))
    gauche, droite = st.columns(2, gap="medium")
    with gauche:
        with cadre("par_classe"):
            html(ui.titre_section(t("Par classe d'actifs"), t("Titres vendus, dividendes et frais compris. Au survol, le gain rapporté à l'argent investi")))
            html(_groupes(classes))
        html(ui.note(t("Les montants s'additionnent : leur total est le gain affiché en haut de la page, {gain}.", gain=euros(classes["gain"].sum(), signe=True))))
        with st.expander(t("Voir le tableau"), icon=":material/table:"):
            for tableau, nom in ((classes, t("Classe")), (secteurs, t("Secteur"))):
                html(ui.tableau([nom, t("Valeur"), t("Investi"), t("Gain"), t("En %")], [(td(x), euros(g["valeur"]), euros(g["investi"]), euros(g["gain"], signe=True), pct(g["rendement"], decimales=0) if g["rendement"] == g["rendement"] else "—")
                                                                                        for x, g in tableau.iterrows()], teintes=(3, 4)))
    with droite, cadre("par_secteur"):
        html(ui.titre_section(t("Par secteur d'activité"), t("Un ETF est rangé selon l'indice qu'il suit (« ETF diversifié » pour un indice large)")))
        html(_groupes(secteurs))


# ----------------------------------------------------------------------
# Attribution de performance (Brinson-Fachler)
# ----------------------------------------------------------------------
def _attribution(res, cle):
    try:
        with st.spinner(t("Attribution de performance (téléchargement des indices régionaux)...")):
            a = _calcul_attribution(cle, res)
    except Exception as erreur:
        st.warning(t("Attribution indisponible : {erreur}", erreur=erreur))
        return
    effets, ecart = a["effets"], a["Rp"] - a["Rb"]
    points = lambda x: t("{x} pts", x=ui.nombre_signe(x * 100, 1))
    html(ui.grille([
        ui.carte(t("Écart avec l'indice"), points(ecart), detail=t("{moi} contre {indice} pour le MSCI ACWI", moi=pct(a["Rp"], decimales=1), indice=pct(a["Rb"], decimales=1)),
                 aide=t("Rendements composés mois par mois, sans l'effet de la date de vos versements : la seule façon de comparer à un indice. Ils diffèrent donc de votre gain réel.")),
        ui.carte(t("Choix des régions"), points(effets["allocation"]), detail=t("Effet allocation")),
        ui.carte(t("Choix des titres"), points(effets["selection"]), detail=t("Effet sélection")),
        ui.carte(t("Les deux à la fois"), points(effets["interaction"]), detail=t("Effet interaction")),
    ]))

    if a["part_actions"] < 0.995:
        html(ui.note(t("Portefeuille diversifié : l'attribution porte sur la poche actions ({part} du portefeuille "
                       "aujourd'hui), comparée à un indice actions. Les obligations et l'or sont exclus du calcul.",
                       part=pct(a["part_actions"], signe=False, decimales=0))))
    hors_indice = a["par_region"].loc[~a["par_region"].index.isin(attribution.POIDS_INDICE), "poids_portefeuille"].sum()
    if hors_indice > 0.2:
        html(ui.note(t("{part} du portefeuille n'est pas classé dans une région de l'indice (ETF monde, titres "
                       "non reconnus) : l'attribution est surtout parlante pour des actions détenues en direct.",
                       part=pct(hors_indice, signe=False, decimales=0)), attention=True))

    p, noms = a["par_region"], ("Allocation", "Sélection", "Interaction")
    with cadre("effets_par_region"):
        html(ui.titre_section(t("Effets par région"), t("La somme de tous les effets est égale à l'écart avec l'indice")))
        composants.barres([td(r) for r in p.index], [composants.serie(t(nom), p[colonne], couleur) for nom, colonne, couleur in zip(noms, ("allocation", "selection", "interaction"), gi.PALETTE)],
                          genre="pct", repos=int(p["total"].abs().argmax()), description=t("Effets par région"))
    with cadre("effets_cumules"):
        html(ui.titre_section(t("Effets cumulés dans le temps"), t("Chaque mois s'ajoute aux précédents (lissage de Cariño)")))
        cumul = a["mensuel"][["allocation_relie", "selection_relie", "interaction_relie"]].cumsum()
        composants.courbes(cumul.index, [composants.serie(t(nom), cumul[c], couleur) for nom, c, couleur in zip(noms, cumul.columns, gi.PALETTE)],
                           genre="pct", avec_periodes=False, hauteur=260, description=t("Effets cumulés dans le temps"))

    with cadre("detail_par_region"):
        html(ui.titre_section(t("Détail par région")))
        un = lambda v: pct(v, decimales=1)
        html(ui.tableau([t("Région"), t("Votre poids"), t("Poids indice"), t("Vos titres"), t("Indice"), t("Allocation"), t("Sélection"), t("Interaction"), t("Total")],
                        [(td(r), pct(x["poids_portefeuille"], signe=False, decimales=1), pct(x["poids_indice"], signe=False, decimales=1), un(x["rendement_portefeuille"]), un(x["rendement_indice"]),
                          un(x["allocation"]), un(x["selection"]), un(x["interaction"]), un(x["total"])) for r, x in p.iterrows()], teintes=(8,)))
        html(ui.note(t("Lecture : un effet d'allocation positif signifie que le portefeuille a surpondéré des "
                       "régions qui ont fait mieux que l'indice ; un effet de sélection positif, qu'il a choisi "
                       "dans une région des titres qui ont fait mieux que l'indice de cette région. "
                       "Indices régionaux hors dividendes, convertis en euros.")))


# ----------------------------------------------------------------------
# Budget de risque et parité des risques
# ----------------------------------------------------------------------
def _budget(res, cle, taux_sans_risque):
    try:
        with st.spinner(t("Calcul du budget de risque...")):
            b = _calcul_budget(cle, res, taux_sans_risque)
    except Exception as erreur:
        st.warning(t("Budget de risque indisponible : {erreur}", erreur=erreur))
        return
    actuel = b["comparaison"].loc["Portefeuille actuel"]
    parite = b["comparaison"].loc["Parité des risques"]
    premiere = b["par_ligne"].iloc[0]
    html(ui.grille([
        ui.carte(t("Volatilité actuelle"), pct(actuel["volatilite"], signe=False), detail=t("Estimée sur l'historique")),
        ui.carte(t("Plus gros contributeur"), pct(premiere["part_risque"], signe=False, decimales=1),
                 detail=t("{nom} ({part} de la valeur)", nom=premiere["nom"],
                          part=pct(premiere["poids"], signe=False, decimales=1))),
        ui.carte(t("Volatilité en parité des risques"), pct(parite["volatilite"], signe=False),
                 detail=t("Mêmes titres, risque réparti également")),
    ]))

    with cadre("valeur_et_risque"):
        html(ui.titre_section(t("Part de la valeur et part du risque"),
                              t("Quand la barre dépasse le trait, la ligne pèse plus dans le risque que dans la valeur : elle bouge plus fort, ou en même temps que les autres")))
        lignes = [{"nom": x["nom"], "actuel": x["part_risque"], "cible": x["poids"], "texte": pct(x["part_risque"], signe=False, decimales=1),
                   "ecart": t("{x} fois son poids", x=nombre(x["part_risque"] / x["poids"], 1)) if x["poids"] > 0 else "", "survol": t("{part} de la valeur", part=pct(x["poids"], signe=False, decimales=1))}
                  for _, x in b["par_ligne"].iterrows()]
        legende = t("Barre : part du risque. Trait : part de la valeur.")
        html(ui.ecarts_cible(lignes[:12], legende))
        if len(lignes) > 12:
            with st.expander(t("Voir les {n} autres lignes", n=len(lignes) - 12)):
                html(ui.ecarts_cible(lignes[12:], legende))

    with cadre("quatre_repartitions"):
        html(ui.titre_section(t("Quatre façons de répartir les mêmes titres"),
                              t("La parité des risques égalise la contribution de chaque ligne au risque")))
        un = lambda v, signe=False: pct(v, signe=signe, decimales=1)
        html(ui.tableau([t("Répartition"), t("Rendement espéré"), t("Volatilité"), "Sharpe", t("Diversification"), t("Paris indépendants"), t("Plus gros risque")],
                        [(td(nom), un(x["rendement"], True), un(x["volatilite"]), nombre(x["sharpe"]), nombre(x["ratio_diversification"]), nombre(x["nb_effectif_paris"], 1), un(x["part_max"])) for nom, x in b["comparaison"].iterrows()],
                        pied=t("Diversification : volatilité moyenne des lignes divisée par celle du portefeuille. Paris indépendants : nombre de lignes de même risque qui donneraient la même concentration. "
                               "Plus gros risque : part du risque qui vient de la ligne la plus risquée.")))
        with st.expander(t("Voir les poids de chaque répartition")):
            colonnes = [x for x in b["poids"].columns if x != "nom"]
            html(ui.tableau([t("Titre")] + [td(x) for x in colonnes], [[x["nom"]] + [un(x[col]) for col in colonnes] for _, x in b["poids"].iterrows()], haut=True))


# ----------------------------------------------------------------------
# Backtest
# ----------------------------------------------------------------------
def _backtest(res, cle, taux_sans_risque):
    with cadre("parametres_strategies"):
        html(ui.titre_section(t("Hypothèses"), t("Mêmes titres et mêmes poids de départ que le portefeuille actuel")))
        a, b, c = st.columns(3, gap="medium")
        frais = a.select_slider(t("Frais par transaction"), [x / 10_000 for x in range(0, 55, 5)], value=0.001, format_func=lambda x: pct(x, signe=False), key="frais_strategies")
        capital = b.number_input(t("Somme à investir (€)"), min_value=1000, max_value=10_000_000, value=10_000, step=1000)
        nb_mois = c.slider(t("Étaler l'investissement sur (mois)"), 3, 24, 12)
    try:
        with st.spinner(t("Backtest des stratégies...")):
            courbes, stats, courbes_dca, resume_dca = _calcul_backtest(cle, res, frais, capital, nb_mois, taux_sans_risque)
    except Exception as erreur:
        st.warning(t("Backtest indisponible : {erreur}", erreur=erreur))
        return

    with cadre("reequilibrer"):
        html(ui.titre_section(t("Rééquilibrer ou non ?"), t("Rééquilibrer, c'est vendre un peu de ce qui a monté pour racheter ce qui a baissé")))
        composants.courbes(courbes.index, [composants.serie(td(str(x)), courbes[x], couleur) for x, couleur in zip(courbes.columns, gi.PALETTE)], base100=True,
                           repos=t("Depuis le début de la période"), description=t("Stratégies de rééquilibrage comparées"))
        html(ui.tableau([t("Stratégie"), t("Par an"), t("Volatilité"), t("Pire baisse"), "Sharpe", t("Rotation par an")],
                        [(td(nom), pct(x["rendement_annualise"], decimales=1), pct(x["volatilite"], signe=False, decimales=1), pct(x["max_drawdown"], decimales=1), nombre(x["sharpe"]), pct(x["rotation_annuelle"], signe=False, decimales=0))
                         for nom, x in stats.iterrows()]))
        html(ui.note(t("Rééquilibrer maintient le risque voulu, mais coûte des frais et peut freiner la performance quand une tendance dure.")))

    with cadre("une_fois_ou_progressif"):
        html(ui.titre_section(t("Investir en une fois ou progressivement ?"),
                              t("{montant} investis dès le premier jour ou en {n} versements mensuels", montant=euros(capital), n=nb_mois)))
        composants.courbes(courbes_dca.index, [composants.serie(td(str(x)), courbes_dca[x], couleur) for x, couleur in zip(courbes_dca.columns, gi.PALETTE)], avec_periodes=False,
                           description=t("Investir en une fois ou progressivement"))
        html(ui.tableau([t("Stratégie"), t("Valeur finale"), t("Gain"), t("Valeur la plus basse")],
                        [(td(nom), euros(x["valeur_finale"]), euros(x["gain"], signe=True), euros(x["pire_valeur"])) for nom, x in resume_dca.iterrows()]))
        html(ui.note(t("Quand le marché monte, investir en une fois rapporte en général davantage ; étaler réduit le risque d'investir juste avant une baisse. L'argent en attente est rémunéré au taux sans risque.")))
