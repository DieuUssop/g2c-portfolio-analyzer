"""
vues_performance.py — La page « Performance » : ce que l'investisseur a gagné, en euros et rapporté à l'argent qu'il a mis,
comparé au même argent placé ailleurs, puis mois par mois et année par année. Les courbes hors versements ne servent qu'à
juger le choix des titres face à un indice ; elles sont nommées comme telles.
"""

import pandas as pd
import streamlit as st

from . import composants, gain, indices, langues, livret_a, vues_ligne, vues_revenus
from . import graphiques_interactifs as gi
from . import interface as ui
from .affichage import cadre, choisir, html
from .interface import euros, nombre, pct, tendance
from .langues import t

COURBES = {"ailleurs": "Le même argent ailleurs", "operations": "Vos opérations"}


def afficher(c):
    _chiffres(c)
    _courbe(c)
    if len(c.histo) > 45:
        with cadre("mois"):
            html(ui.titre_section(t("Gain mois par mois"), t("Ce que vos placements ont gagné ou perdu, versements retirés")))
            composants.calendrier(c.histo)
    gauche, droite = st.columns(2, gap="medium")
    with gauche, cadre("annees"):
        html(ui.titre_section(t("Année par année, face à l'indice"), t("Votre gain réel, et celui du même argent placé dans l'indice ; {annee} n'est pas finie", annee=c.histo.index[-1].year)))
        dans_l_indice = vues_revenus.meme_argent(c.res)["serie_indice"]
        annees = [str(a) for a in sorted(set(c.histo.index.year))]
        series = [composants.serie(t("Votre portefeuille"), _par_annee(c.histo), gi.BLEU)]
        if dans_l_indice is not None:
            series.append(composants.serie(c.nom_court, _par_annee(c.histo.assign(valeur=dans_l_indice)), gi.INDICE, ecart=True))
        composants.barres(annees, series, genre="pct", hauteur=236, noms=annees[:-1] + [t("{annee}, à ce jour", annee=annees[-1])], description=t("Gain de chaque année : votre portefeuille et l'indice"))
    with droite, cadre("baisses"):
        retour, creux = c.ind["date_recuperation"], c.ind["date_creux"]
        html(ui.titre_section(t("Baisses depuis le plus haut"), t("La pire : du {sommet} au {creux}, ", sommet=langues.date(c.ind["date_sommet"]), creux=langues.date(creux))
                              + (t("plus haut pas encore retrouvé") if retour is None else t("plus haut retrouvé le {date}", date=langues.date(retour)))))
        baisse = c.ind["drawdown"]
        composants.courbes(baisse.index, [composants.serie(t("Écart au plus haut"), baisse, gi.ROUGE, aire=True)], genre="part", avec_periodes=False, hauteur=236,
                           repos=t("Au plus bas, le {date}", date=langues.date(creux)), rang_repos=int(baisse.index.get_loc(creux)), description=t("Baisse depuis le dernier plus haut, jour par jour"))
    with st.expander(t("Mesures de gérant : bêta, alpha, corrélation avec l'indice"), icon=":material/straighten:"):
        _mesures_de_gerant(c)


def _par_annee(histo):
    """Gain réel de chaque année civile, en fraction de l'argent engagé : les mêmes chiffres que la colonne « Année » du calendrier."""
    parts = [gain.sur_periode(histo, pd.Timestamp(a - 1, 12, 31), pd.Timestamp(a, 12, 31))[1] for a in sorted(set(histo.index.year))]
    return [float("nan") if p is None else p for p in parts]


def _chiffres(c):
    r, comparaison = c.resume, vues_revenus.meme_argent(c.res)
    part = r.get("rendement_reel")
    cartes = [
        ui.carte(t("Gain réel"), euros(r["gain_total"], signe=True), detail=t("{pct} de l'argent investi", pct=pct(part, decimales=1)) if part is not None else "",
                 aide=t("Valeur aujourd'hui {valeur} + déjà récupéré {recupere} − argent investi {investi}", valeur=euros(r["valeur_actuelle"]),
                        recupere=euros(r.get("argent_recupere", 0)), investi=euros(r.get("argent_investi", 0)))),
        ui.carte(t("Rendement par an"), pct(c.ind["tri_annuel"], decimales=1), detail=t("En moyenne, selon la date de vos versements"),
                 aide=t("Taux de rendement interne (TRI) : il tient compte de la date et du montant de chacun de vos versements"))]
    if comparaison["indice"] is not None:
        ecart = comparaison["ecart_indice"]
        cartes.append(ui.carte(t("Face à l'indice"), euros(ecart, signe=True),
                               detail=ui.pastille(t("mieux que l'indice") if ecart >= 0 else t("moins bien que l'indice"), tendance(ecart)),
                               aide=t("Valeur du portefeuille − valeur du même argent placé dans l'indice {indice}, aux mêmes dates", indice=c.nom_court)))
    frais = r["frais_totaux"] + r.get("frais_compte", 0.0)
    cartes.append(ui.carte(t("Frais payés"), euros(frais), detail=t("{courtage} de courtage", courtage=euros(r["frais_totaux"]))
                           + (t(", {compte} de frais de compte", compte=euros(r["frais_compte"])) if r.get("frais_compte") else ""),
                           aide=t("Depuis le premier achat ; déjà déduits du gain réel")))
    html(ui.grille(cartes))


# ----------------------------------------------------------------------
# La grande courbe : le même argent ailleurs, ou vos opérations
# ----------------------------------------------------------------------
@st.fragment
def _courbe(c):
    with cadre("courbe"):
        titre, choix = st.columns([1, 1.7], vertical_alignment="center")
        with choix, st.container(key="choix_courbe", horizontal=True, horizontal_alignment="right"):
            vue = choisir(t("Courbe à afficher"), list(COURBES), "courbe_performance", format_func=lambda x: t(COURBES[x]))
        {"ailleurs": _ailleurs, "operations": _operations}[vue](c, titre)


def _ailleurs(c, titre):
    """Le même argent, aux mêmes dates, dans l'indice et sur un Livret A : la comparaison qui se lit en euros."""
    with titre:
        html(ui.titre_section(t("Le même argent ailleurs"), t("Mêmes versements et retraits, aux mêmes dates")))
    m = vues_revenus.meme_argent(c.res)
    valeur = c.histo["valeur"].copy()
    valeur.iloc[-1] = c.resume["valeur_actuelle"]
    series = [composants.serie(t("Votre portefeuille"), valeur, gi.BLEU, aire=True)]
    if m["serie_indice"] is not None:
        series.append(composants.serie(c.nom_court, m["serie_indice"], gi.INDICE, ecart=True,
                                       aide=t("Chaque versement achète des parts de l'indice le même jour ; chaque retrait en revend")))
    series += [composants.serie(t("Sur un Livret A"), m["serie_livret"], gi.LIVRET, ecart=True, aide=t("Taux actuel {taux}", taux=pct(m["taux_actuel"], signe=False))),
               composants.serie(t("Argent encore engagé"), c.histo["apports_nets"], gi.ARGENT, trait="pointille", facultative=True, detail=t("Versements moins retraits"))]
    composants.courbes(c.histo.index, series, description=t("Votre portefeuille, le même argent dans l'indice et sur un Livret A"))
    st.caption(t("Taux officiels du Livret A depuis 2008 ({source}), intérêts ajoutés au capital le 31 décembre, plafond de 22 950 € ignoré. Le Livret A est sans "
                 "risque : la différence rémunère le risque pris en bourse.", source=livret_a.SOURCE))


def _operations(c, titre):
    """Valeur, argent engagé et opérations ; ou la vie d'une seule ligne (src/vues_ligne.py)."""
    with titre:
        html(ui.titre_section(t("Vos opérations"), t("Achats et ventes posés sous la courbe, pour tout le portefeuille ou une ligne")))
    ticker = vues_ligne.choisir(c.res)
    if ticker is not None:
        return vues_ligne.afficher(c, ticker)
    composants.courbes(c.histo.index, [composants.serie(t("Votre portefeuille"), c.histo["valeur"], gi.BLEU, aire=True, vers=1),
                                       composants.serie(t("Argent encore engagé"), c.histo["apports_nets"], gi.ARGENT, trait="pointille", facultative=True, ecart=True)],
                       mouvements=composants.mouvements_du_jour(c.res["transactions"], c.histo.index), hauteur=340, description=t("Valeur du portefeuille, argent engagé et opérations"))


# ----------------------------------------------------------------------
# Mesures de gérant
# ----------------------------------------------------------------------
def _mesures_de_gerant(c):
    """Le choix des titres face à l'indice : performance pondérée par le temps (sans l'effet des versements), bêta, alpha."""
    st.caption(t("Ces mesures jugent le choix des titres, sans l'effet de la date de vos versements : leurs pourcentages diffèrent donc de votre gain réel."))
    famille = indices.indice(c.code_indice).famille
    if famille in ("Obligations", "Monétaire"):
        html(ui.note(t("Indice {famille} : le bêta, l'alpha et la corrélation mesurent la sensibilité à un marché d'actions ; face à cet "
                       "indice, ils ont peu de sens. Comparez surtout les rendements et les volatilités.",
                       famille=t(famille) if langues.anglais() else famille.lower()), attention=True))
    av = c.av
    deux = pd.concat({"a": av["indice_portefeuille"], "b": av["indice_reference"]}, axis=1).ffill().dropna()
    if len(deux) < 2:                                            # premier achat hier : rien à mesurer encore
        html(ui.note(t("Pas assez de cours pour tracer une courbe.")))
        return
    html(ui.grille([
        ui.carte(t("Écart avec l'indice"), t("{x} pts", x=ui.nombre_signe((av["twr_portefeuille_meme_periode"] - av["twr_indice"]) * 100, 1)), detail=t("Depuis le début, en points"),
                 aide=t("Performance des titres − performance de l'indice, sur la même période (méthode pondérée par le temps, celle des gérants)")),
        ui.carte(t("Bêta"), nombre(av["beta"]), detail=t("1 = comme l'indice"), aide=t("Sensibilité du portefeuille aux mouvements de l'indice")),
        ui.carte(t("Alpha de Jensen"), pct(av["alpha"]), detail=t("Par an"), aide=t("Performance non expliquée par l'exposition au marché (MEDAF)")),
        ui.carte(t("Corrélation"), nombre(av["correlation_indice"]), detail=c.nom_court),
        ui.carte("Tracking error", pct(av["tracking_error"], signe=False), detail=t("Annualisée"), aide=t("Volatilité de l'écart de rendement avec l'indice")),
        ui.carte(t("Ratio d'information"), nombre(av["ratio_information"]), detail=t("Écart / tracking error")),
    ], colonnes=3))
    veille = c.histo.index[c.histo.index < deux.index[0]]
    if len(veille):                                              # base 100 la veille du premier rendement
        deux = pd.concat([pd.DataFrame({"a": 100.0, "b": 100.0}, index=veille[-1:]), deux])
    composants.courbes(deux.index, [composants.serie(t("Vos titres"), deux["a"], gi.BLEU, aire=True), composants.serie(c.nom_court, deux["b"], gi.INDICE, ecart=True)],
                       base100=True, repos=t("Depuis le début de la période"), hauteur=260, description=t("Performance de vos titres et de l'indice, sans les versements"))
