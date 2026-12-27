"""
vues_projection.py — La page « Projection » : des milliers de futurs possibles tirés au hasard (Monte-Carlo), à partir de la
valeur d'aujourd'hui et des versements prévus. L'horizon et le versement d'abord ; les hypothèses de marché dans un volet.
"""

import streamlit as st

from . import composants, config, lecture
from . import graphiques_interactifs as gi
from . import interface as ui
from .affichage import cadre, choisir, graphique, html
from .interface import euros, pct
from .langues import t
from .simulation import parametres_historiques, simuler


@st.cache_data(show_spinner=False)
def _projeter(valeur, mu, sigma, annees, versement, methode, objectif, rendements, date_depart):
    return simuler(valeur, mu, sigma, annees=annees, versement_mensuel=versement, nb_simulations=config.NB_SIMULATIONS, methode=methode,
                   rendements_historiques=rendements, objectif=objectif or None, date_depart=date_depart)


def _proposer(c, **valeurs):
    """Valeurs de départ des curseurs : elles suivent l'historique du portefeuille affiché, tant que l'utilisateur n'y touche
    pas ; en changeant de portefeuille, on repart du nouvel historique."""
    portefeuille = c.cible.get("id") or c.cible.get("origine")
    for cle, valeur in valeurs.items():
        avant, proposee = st.session_state.get(f"depart_{cle}", (None, None))
        if cle not in st.session_state or avant != portefeuille or st.session_state[cle] == proposee:
            st.session_state[cle] = valeur
        st.session_state[f"depart_{cle}"] = (portefeuille, valeur)


def _hypotheses(c):
    """Réglages : (années, versement, objectif, méthode, rendement, volatilité)."""
    rendements = c.ind["rendements"]
    mu_hist, sigma_hist = parametres_historiques(rendements)
    court = len(rendements.dropna()) < 20 or mu_hist != mu_hist or sigma_hist != sigma_hist
    if court:                                                # portefeuille récent : hypothèses par défaut, modifiables
        mu_hist, sigma_hist = 0.06, 0.15
        st.info(t("Portefeuille récent : moins de 20 jours de cotation. La projection part d'hypothèses par défaut "
                  "(rendement 6 %, volatilité 15 % par an), à ajuster ci-dessous."))
    with cadre("reglages_projection"):
        a, b, d = st.columns(3)
        for cle, defaut in (("projection_annees", config.HORIZON_PROJECTION), ("projection_versement", int(config.VERSEMENT_MENSUEL)), ("projection_objectif", 0)):
            st.session_state.setdefault(cle, defaut)
        annees = a.slider(t("Horizon (années)"), 1, 30, key="projection_annees")
        versement = b.number_input(t("Versement mensuel (€)"), min_value=0, max_value=1_000_000, step=100, key="projection_versement")
        objectif = d.number_input(t("Objectif (€, facultatif)"), min_value=0, max_value=100_000_000, step=5000, help=t("0 = pas d'objectif"), key="projection_objectif")
        with st.expander(t("Hypothèses de marché : rendement {r}, volatilité {v} par an, d'après votre historique", r=pct(mu_hist), v=pct(sigma_hist, signe=False)),
                         icon=":material/tune:"):
            a, b, d = st.columns(3)
            pas_mu, pas_sigma = [x / 2 for x in range(-10, 41)], [x / 2 for x in range(2, 101)]     # pas de 0,5 point, écrits à la française
            _proposer(c, projection_rendement=float(min(max(round(mu_hist * 200) / 2, -5.0), 20.0)),
                      projection_volatilite=float(min(max(round(sigma_hist * 200) / 2, 1.0), 50.0)))
            methodes = ["normale"] if court else ["normale", "historique"]
            if st.session_state.get("projection_methode") not in methodes:
                st.session_state["projection_methode"] = "normale"
            methode = a.radio(t("Méthode"), methodes, key="projection_methode", format_func=lambda m: t("Loi normale") if m == "normale" else t("Historique (bootstrap)"),
                              help=t("Historique : tire au hasard de vrais jours de bourse du portefeuille, ce qui conserve les krachs réels."))
            mu = b.select_slider(t("Rendement annuel supposé"), options=pas_mu, key="projection_rendement", format_func=lambda v: pct(v / 100, signe=False, decimales=1),
                                 help=t("Par défaut : rendement historique. Le réduire donne une projection plus prudente.")) / 100
            sigma = d.select_slider(t("Volatilité annuelle"), options=pas_sigma, key="projection_volatilite", format_func=lambda v: pct(v / 100, signe=False, decimales=1),
                                    disabled=methode == "historique", help=t("Avec la méthode historique, la volatilité réelle est utilisée.")) / 100
    return annees, float(versement), float(objectif), methode, mu, sigma


def afficher(c):
    annees, versement, objectif, methode, mu, sigma = _hypotheses(c)
    with st.spinner(t("Simulation de Monte-Carlo...")):
        sim = _projeter(c.resume["valeur_actuelle"], mu, sigma, annees, versement, methode, objectif, c.ind["rendements"], c.histo.index[-1])
    cartes = [
        ui.carte(t("Scénario défavorable"), euros(sim["p5"]), detail=t("1 chance sur 20 de faire pire")),
        ui.carte(t("Scénario médian"), euros(sim["mediane"]), detail=t("1 chance sur 2 de faire mieux")),
        ui.carte(t("Scénario favorable"), euros(sim["p95"]), detail=t("1 chance sur 20 de faire mieux")),
        ui.carte(t("Probabilité de perte"), pct(sim["proba_perte"], signe=False, decimales=1), detail=t("Sous {montant} investis", montant=euros(sim["total_apporte"])),
                 aide=t("Part des scénarios qui finissent sous la valeur de départ + versements"))]
    if sim["proba_objectif"] is not None:
        cartes.append(ui.carte(t("Objectif atteint"), pct(sim["proba_objectif"], signe=False, decimales=1), detail=t("Objectif : {montant}", montant=euros(sim["objectif"]))))
    html(ui.grille(cartes))
    with cadre("eventail"):
        tete, choix = st.columns([2, 1], vertical_alignment="center")
        with tete:
            html(ui.titre_section(t("Projection sur {n} ans", n=annees), t('{n} scénarios simulés ; les zones couvrent 50 % et 90 % des scénarios', n=ui.nombre_lisible(config.NB_SIMULATIONS, 0))))
        with choix:
            vue = choisir(t("Affichage"), ["Éventail", "Nuage de points"], "projection_vue", format_func=t, help=t("Nuage de points : chaque point est un scénario, coloré selon sa tranche de probabilité."))
        if vue == "Éventail":
            _eventail(sim, annees)
        else:
            graphique(gi.fig_projection_nuage(sim))
            st.caption(t('{n} scénarios affichés : rouge défavorable, gris central, bleu favorable. Survolez un point pour le détail.', n=ui.nombre_lisible(len(sim["echantillon"].columns), 0)))
        html(ui.note(t("Une projection n'est pas une prévision : elle suppose que les hypothèses se vérifient, ce qui n'est jamais garanti. "
                       "La médiane est le milieu des possibles, et l'écart entre les scénarios grandit avec l'horizon."), attention=True))
    with st.expander(t("Distribution de la valeur finale dans {n} ans", n=annees), icon=":material/bar_chart:"):
        logarithmique = st.toggle(t("Échelle logarithmique"), key="echelle_log_finale",
                                  help=t("La valeur finale suit une loi log-normale (rendements composés) : en échelle logarithmique, elle redevient une cloche symétrique."))
        graphique(gi.fig_distribution_finale(sim, logarithmique))
        html(ui.note(" ".join(lecture.lecture_valeur_finale(sim))))


def _eventail(sim, annees):
    """La médiane, l'argent versé et les zones qui contiennent la moitié puis 90 % des scénarios."""
    s = sim["trajectoires"]
    series = [composants.serie(t("Scénario médian"), s["p50"], gi.BLEU, detail=t("Une chance sur deux de faire mieux")),
              composants.serie(t("Argent versé"), s["apports"], gi.ARGENT, trait="pointille", ecart=True)]
    if sim.get("objectif"):
        series.append(composants.serie(t("Objectif"), [sim["objectif"]] * len(s), gi.PALETTE[3], trait="pointille"))
    composants.courbes(s.index, series, bandes=[composants.bande(t("9 scénarios sur 10"), s["p5"], s["p95"], gi.BLEU, 0.14), composants.bande(t("1 scénario sur 2"), s["p25"], s["p75"], gi.BLEU, 0.26)],
                       avec_periodes=False, hauteur=340, repos=t("Dans {n} ans", n=annees) if annees > 1 else t("Dans 1 an"), description=t("Éventail des valeurs possibles, mois par mois"))
