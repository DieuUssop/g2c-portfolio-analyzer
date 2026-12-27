"""
vues_optimisation.py — La page « Optimisation » : la frontière efficiente de Markowitz avec les titres détenus, et ce qui
changerait pour rejoindre le portefeuille choisi. Exercice académique, présenté comme tel.
"""

import streamlit as st

from . import config, lecture
from . import graphiques_interactifs as gi
from . import interface as ui
from . import optimisation as opt
from .affichage import cadre, choisir, graphique, html
from .interface import euros, nombre, pct
from .langues import t, td


@st.cache_data(show_spinner=False)
def _optimiser(cle, _prix_hist, _positions, taux_sans_risque, poids_max):
    return opt.optimiser_portefeuille(_prix_hist, _positions, taux_sans_risque, poids_max)


def afficher(c):
    n = len(c.positions)
    if n < 2:
        return st.info(t("L'optimisation compare plusieurs répartitions entre titres : il faut au moins 2 titres dans le portefeuille."))
    if len(c.histo) < 20:
        return st.info(t("L'optimisation s'appuie sur les rendements passés des titres : elle sera disponible après au moins "
                         "20 jours de cotation depuis le premier achat."))
    html(ui.note(t("Exercice académique, pas un conseil en investissement. Les rendements espérés sont estimés sur le passé : "
                   "l'optimiseur surexploite les titres qui ont le mieux marché, sans garantie pour l'avenir."), attention=True))
    possibles = [p for p in [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 1.0] if p * n >= 1]       # ceux qui permettent d'investir 100 %
    if st.session_state.get("poids_max_optimisation") not in possibles:
        st.session_state["poids_max_optimisation"] = config.POIDS_MAX if config.POIDS_MAX in possibles else possibles[-1]
    reglage, _ = st.columns([1, 2])
    poids_max = reglage.select_slider(t("Poids maximal par titre"), options=possibles, key="poids_max_optimisation",
                                      format_func=lambda v: t("sans limite") if v == 1.0 else pct(v, signe=False, decimales=0),
                                      help=t("Sans limite, l'optimiseur concentre souvent tout sur 2 ou 3 titres."))
    try:
        with st.spinner(t("Comparaison de milliers de répartitions...")):
            o = _optimiser(c.cle, c.prix_hist, c.positions, c.taux, poids_max)
    except Exception as erreur:
        return st.error(t("Optimisation impossible : {erreur}", erreur=erreur))
    html(ui.grille([ui.carte(t(nom), f"Sharpe {nombre(o[cle]['sharpe'])}",
                             detail=t("Rendement {r}, volatilité {v}", r=pct(o[cle]["rendement"]), v=pct(o[cle]["volatilite"], signe=False)))
                    for cle, nom in [("actuel", "Portefeuille actuel"), ("variance_min", "Variance minimale"), ("sharpe_max", "Sharpe maximal")]]))
    with cadre("frontiere"):
        html(ui.titre_section(t("Frontière efficiente"), t("Chaque point gris est un portefeuille tiré au hasard : aucun ne dépasse la frontière")))
        graphique(gi.fig_frontiere(o))
    _repartitions(o)


def _repartitions(o):
    with cadre("repartitions"):
        html(ui.titre_section(t("Répartitions comparées"), t("Ce qu'il faudrait changer pour passer du portefeuille actuel au portefeuille "
                                                             "choisi, à valeur totale inchangée et hors frais")))
        cibles = {"sharpe_max": t("Sharpe maximal"), "variance_min": t("Variance minimale")}
        cible = choisir(t("Comparer mon portefeuille à"), list(cibles), "cible_optimisation", format_func=cibles.get, label_visibility="visible")
        comparaison = opt.comparer_repartitions(o, cible)
        par_classe, changements = opt.repartition_par_classe(comparaison), opt.resume_changements(comparaison)
        html(ui.note(lecture.synthese_optimisation(changements, par_classe, cibles[cible])))
        if len(par_classe) > 1 or par_classe.index[0] != "Actions":
            graphique(gi.fig_classes_comparees(par_classe, cibles[cible]))
        graphique(gi.fig_poids(comparaison, o["poids_max"]))
        masquees = int((comparaison["sens"] != "inchange").sum()) - 12
        notes = [t("{n} titre(s) inchangé(s) (écart inférieur à 0,25 point) ne sont pas affichés.", n=changements["nb_inchanges"])] * bool(changements["nb_inchanges"])
        notes += [t("{n} autre(s) petit(s) ajustement(s) dans le détail ci-dessous.", n=masquees)] * (masquees > 0)
        if notes:
            st.caption(" ".join(notes))
        with st.expander(t("Détail des écarts, titre par titre")):
            sens = {"renforcer": t("Renforcer"), "alleger": t("Alléger"), "sortir": t("Vendre entièrement"), "inchange": t("Inchangé")}
            html(ui.tableau([t("Titre"), t("Classe"), t("Actuel"), t("Calculé"), t("Écart en euros"), t("Sens de l'écart")],
                            [(x["nom"], td(x["classe"]), pct(x["actuel"], signe=False, decimales=1), pct(x["cible"], signe=False, decimales=1), euros(x["euros"], signe=True), sens[x["sens"]]) for _, x in comparaison.iterrows()], textes=2, haut=True))
