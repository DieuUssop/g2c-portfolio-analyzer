"""
vues_risque.py — La page « Risque » : ce que le portefeuille pourrait perdre un mauvais jour, d'après son historique.
Les statistiques de forme (asymétrie, kurtosis, test de normalité, Cornish-Fisher) sont dans un volet, pour qui les cherche.
"""

from html import escape

import streamlit as st

from . import composants, config, langues, lecture, navigation
from . import graphiques_interactifs as gi
from . import interface as ui
from .affichage import cadre, graphique, html
from .interface import euros, nombre, pct
from .langues import t
from .synthese import JOURS_MIN

NIVEAUX_VAR = [0.90, 0.95, 0.99]


def niveau_var():
    """Niveau de confiance choisi sur cette page ; il vaut aussi pour le rapport PDF."""
    return st.session_state.get("niveau_var_choisi", config.NIVEAU_CONFIANCE_VAR)


def _choisir_niveau():
    choix = st.session_state.get("choix_niveau_var")
    if choix is None:                                        # clic sur le niveau déjà choisi : on le garde
        st.session_state["choix_niveau_var"] = niveau_var()
    else:
        st.session_state["niveau_var_choisi"] = choix


def _trop_recent(jours):
    """Quelques jours d'historique ne disent rien du risque : on l'explique, et on montre où regarder en attendant."""
    with cadre("risque_trop_recent"):
        html(ui.titre_section(t("Pas encore assez d'historique"), t("Le risque se mesure sur les variations de chaque jour : il en faut au moins {minimum}, votre portefeuille en a {n}.", minimum=JOURS_MIN, n=jours)))
        st.write(t("En attendant, « Analyses avancées » rejoue les crises passées sur vos titres d'aujourd'hui, et « Diversification » montre où vous êtes concentré."))
        st.button(t("Voir les crises rejouées"), icon=":material/science:", on_click=navigation.aller, args=("analyses",), key="risque_vers_analyses")


def afficher(c):
    if (jours := c.res.get("jours_de_cotation", 99)) < JOURS_MIN:
        return _trop_recent(jours)
    av, valeur, niveau = c.av, c.resume["valeur_actuelle"], pct(c.niveau_var, signe=False, decimales=0)
    st.session_state.setdefault("choix_niveau_var", c.niveau_var)
    with st.container(key="choix_niveau", horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
        st.markdown(f":small[:gray[{t('Niveau de confiance')}]]", help=t("VaR à 95 % : perte qu'on ne dépasse pas 95 jours sur 100. Le niveau choisi vaut aussi pour le rapport PDF."))
        st.segmented_control(t("Niveau de confiance de la VaR"), NIVEAUX_VAR, key="choix_niveau_var", on_change=_choisir_niveau,
                             format_func=lambda v: pct(v, signe=False, decimales=0), label_visibility="collapsed")
    html(ui.grille([
        ui.carte(t("Un mauvais jour"), euros(-av["var_historique"] * valeur), detail=t("VaR {niveau}, soit {pct}", niveau=niveau, pct=pct(-av["var_historique"])),
                 aide=t("Dans {niveau} des jours, la perte ne dépasse pas ce montant", niveau=niveau)),
        ui.carte(t("Un très mauvais jour"), euros(-av["cvar"] * valeur), detail=t("CVaR, soit {pct}", pct=pct(-av["cvar"])),
                 aide=t("Expected shortfall : perte moyenne les jours où la VaR est dépassée")),
        ui.carte(t("Ratio de Sharpe"), nombre(av["sharpe"]), detail=t("{nom} : {valeur}", nom=c.nom_court, valeur=nombre(av["sharpe_indice"])), aide=t("(Rendement − taux sans risque) / volatilité")),
        ui.carte(t("Ratio de Sortino"), nombre(av["sortino"]), detail=t("Ne pénalise que les baisses")),
    ]))
    if len(c.ind["rendements"].dropna()) >= 100:
        with cadre("cent_jours"):
            html(ui.titre_section(t("Cent jours de bourse, du pire au meilleur"), t("D'après {n} jours observés", n=f"{av['nb_jours']:,}".replace(",", "," if langues.anglais() else "\u202f"))))
            composants.cent_jours(c.ind["rendements"], valeur, c.niveau_var, av["var_historique"], av["cvar"])
    with cadre("distribution"):
        html(ui.titre_section(t("Distribution des rendements quotidiens"), t("Jours observés comparés à la loi normale de même moyenne et même volatilité")))
        graphique(gi.fig_distribution_rendements(c.ind, av, c.niveau_var))
        html(ui.note(" ".join(lecture.lecture_distribution(av))))
    with st.expander(t("Quatre façons d'estimer la perte d'un mauvais jour"), icon=":material/calculate:"):
        lignes = [(t("VaR historique"), av["var_historique"]), (t("VaR loi normale"), av["var_parametrique"]),
                  (t("VaR Cornish-Fisher"), av["var_cornish_fisher"]), ("CVaR (Expected Shortfall)", av["cvar"])]
        html(lecture.tableau_html([t("Perte d'un mauvais jour ({niveau})", niveau=niveau), "%", "€"],
                                  [[escape(nom), pct(v, signe=False), euros(v * valeur)] if v == v else [escape(nom), t("n.d."), "—"] for nom, v in lignes]))
        html(ui.note(t("Cornish-Fisher : VaR de la loi normale corrigée de l'asymétrie et de la kurtosis.")
                     + (" " + t("Non disponible ici : elles sont trop fortes, la correction n'est plus fiable.") if av["var_cornish_fisher"] != av["var_cornish_fisher"] else "")))
    with st.expander(t("Forme de la distribution : asymétrie, kurtosis, test de normalité"), icon=":material/insights:"):
        p = av["p_jarque_bera"]
        html(ui.grille([
            ui.carte(t("Asymétrie"), nombre(av["asymetrie"]), detail=t("0 pour une loi normale"),
                     aide=t("Skewness. Négative : les fortes baisses sont plus fréquentes que les fortes hausses.")),
            ui.carte(t("Kurtosis en excès"), nombre(av["kurtosis"]), detail=t("0 pour une loi normale"),
                     aide=t("Positive : « queues épaisses », davantage de journées extrêmes que prévu.")),
            ui.carte(t("Jours extrêmes (> 3 σ)"), pct(av["jours_extremes"], signe=False), detail=t("{theo} selon la loi normale", theo=pct(av["jours_extremes_normale"], signe=False))),
            ui.carte(t("Test de Jarque-Bera"), ("p " if p < 0.001 else "p = ") + lecture._p_value(p),
                     detail=ui.pastille(t("Normalité rejetée"), "attention") if p < 0.05 else ui.pastille(t("Normalité non rejetée"), "positive"),
                     aide=t("JB = n/6 × (S² + K²/4). Sous la loi normale, p-value = exp(−JB/2).")),
        ]))
