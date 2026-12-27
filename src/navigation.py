"""
navigation.py — Les pages du tableau de bord et le menu qui y mène.

Une seule page est calculée et affichée à la fois : on passe de l'une à l'autre sans attendre les autres. La page en cours
est écrite dans l'adresse (?page=diversification) : actualiser le navigateur y revient. Le menu est dans la barre
latérale ; sur téléphone, où elle est repliée, une liste en haut de la page le remplace.
"""

from typing import NamedTuple

import streamlit as st

from . import interface as ui
from .langues import t


class Page(NamedTuple):
    cle: str                 # dans l'adresse
    titre: str
    icone: str
    resume: str              # une phrase, sous le titre de la page
    groupe: str = ""
    essentiel: bool = False  # visible aussi en affichage « Essentiel »


PAGES = [
    Page("ensemble", "Vue d'ensemble", ":material/space_dashboard:", "", "", True),
    Page("positions", "Positions", ":material/list_alt:", "Chaque titre détenu, ce qu'il vaut et ce qu'il vous a rapporté", "", True),
    Page("transactions", "Transactions", ":material/receipt_long:", "Achats, ventes, dividendes et mouvements d'espèces", "", True),
    Page("performance", "Performance", ":material/trending_up:", "Ce que vous avez gagné, comparé à l'indice et au Livret A", "Comprendre"),
    Page("diversification", "Diversification", ":material/donut_small:", "Où va chaque euro, ETF compris, et comment mieux répartir les suivants", "Comprendre", True),
    Page("risque", "Risque", ":material/shield:", "Ce que vous pourriez perdre un mauvais jour, d'après l'historique", "Comprendre"),
    Page("actualites", "Actualités", ":material/newspaper:", "Les nouvelles de vos entreprises et vos alertes de cours", "Comprendre", True),
    Page("allocation", "Allocation cible", ":material/tune:", "Votre répartition idéale, et le prochain versement pour vous en rapprocher", "Décider", True),
    Page("projection", "Projection", ":material/timeline:", "Ce que le portefeuille pourrait valoir dans quelques années", "Décider"),
    Page("optimisation", "Optimisation", ":material/scatter_plot:", "Le meilleur couple rendement et risque avec les mêmes titres", "Décider"),
    Page("analyses", "Analyses avancées", ":material/science:", "Crises rejouées, origine de la performance et du risque, stratégies comparées", "Décider"),
    Page("manuel", "Manuel et aide", ":material/menu_book:", "Posez une question, ou parcourez le manuel ; tout fonctionne hors connexion", "Aide", True),
]
PAR_CLE = {p.cle: p for p in PAGES}
PAR_TITRE = {p.titre: p for p in PAGES}

# Réglages gardés d'une page à l'autre : Streamlit oublie un champ dès qu'il n'est plus affiché
REGLAGES = ("choix_niveau_var", "niveau_var_choisi", "profil_expositions", "versement_diversification", "vue_diversification", "detail_diversification",
            "projection_annees", "projection_versement", "projection_objectif", "projection_methode", "projection_rendement", "projection_volatilite",
            "analyse_avancee", "courbe_performance", "versement_allocation", "simulation_montant", "poids_max_optimisation", "cible_optimisation",
            "indice_reference", "taux_sans_risque_pct")


def pages_visibles():
    return PAGES if (st.session_state.get("mode_affichage") or "expert") == "expert" else [p for p in PAGES if p.essentiel]


def aller(cle):
    """Affiche une page (utilisable dans on_click) et ferme « Mon compte » et « Ajouter des opérations »."""
    st.session_state["page"] = cle
    st.session_state.pop("page_compte", None)
    st.session_state.pop("ajout_operations", None)


def page_courante():
    """La page à afficher : celle choisie, sinon celle de l'adresse, sinon la Vue d'ensemble."""
    visibles = {p.cle for p in pages_visibles()}
    cle = st.session_state.get("page") or st.query_params.get("page")
    cle = cle if cle in visibles else "ensemble"
    st.session_state["page"] = cle
    if st.query_params.get("page", "ensemble") != cle:
        st.query_params["page"] = cle
    for reglage in REGLAGES:
        if reglage in st.session_state:
            st.session_state[reglage] = st.session_state[reglage]
    return PAR_CLE[cle]


def menu(page, ailleurs=False):
    """Le menu de la barre latérale. ailleurs : une page hors menu est ouverte (« Mon compte »…), aucune n'est marquée."""
    st.markdown(ui.style_menu(None if ailleurs else page.cle), unsafe_allow_html=True)
    groupe = ""
    with st.container(key="menu_pages"):
        for p in pages_visibles():
            if p.groupe != groupe:
                groupe = p.groupe
                st.markdown(ui.bloc_titre(t(groupe)), unsafe_allow_html=True)
            st.button(t(p.titre), key=f"menu_{p.cle}", type="tertiary", width="stretch", icon=p.icone, on_click=aller, args=(p.cle,))


def _choisir_au_telephone():
    aller(st.session_state["menu_telephone"])


def menu_telephone(page):
    """Sur petit écran : la liste des pages, en haut du contenu (masquée ailleurs par la feuille de style)."""
    st.session_state["menu_telephone"] = page.cle
    with st.container(key="bloc_menu_telephone"):
        st.selectbox(t("Page"), [p.cle for p in pages_visibles()], key="menu_telephone", format_func=lambda c: t(PAR_CLE[c].titre),
                     label_visibility="collapsed", on_change=_choisir_au_telephone)
