"""
vues_revenus.py — L'encadré « Dividendes et coupons » de la page Positions (par année, et estimation des 12 prochains mois :
src/dividendes.py), et la comparaison avec le même argent placé ailleurs (src/livret_a.py).
"""

import streamlit as st

from . import composants, livret_a
from . import dividendes as dv
from . import graphiques_interactifs as gi
from . import interface as ui
from .affichage import cadre, html
from .interface import euros, euros_cents, pct
from .langues import t


def dividendes(res):
    annuel = dv.par_annee(res["transactions"])
    total, tableau = dv.estimation_12_mois(res["transactions"], res["positions"], res["historique"].index[-1])
    with cadre("dividendes_et_coupons"):
        html(ui.titre_section(t("Dividendes et coupons"),
                              t("Montants nets reçus chaque année, et estimation des 12 prochains mois")))
        if annuel.empty:
            st.caption(t("Aucun dividende enregistré pour l'instant (ETF capitalisants, ou dividendes absents du "
                         "fichier)."))
            return
        valeur = res["resume"]["valeur_actuelle"]
        annee = int(annuel.index[-1])
        en_cours = annee == res["historique"].index[-1].year
        noms = [str(a) for a in annuel.index]
        en_toutes_lettres = noms[:-1] + [t("{annee}, à ce jour", annee=noms[-1]) if en_cours else noms[-1]]
        composants.barres(noms + [t("À venir")], [composants.serie(t("Montant net"), list(annuel.values) + [total], gi.BLEU)], estimation=len(noms), repos=len(noms) - 1, hauteur=230,
                          noms=en_toutes_lettres + [t("Estimation des 12 prochains mois : {taux} de la valeur", taux=pct(total / valeur if valeur else 0, signe=False))],
                          description=t("Dividendes reçus chaque année et estimation"))
        html(ui.grille([
            ui.carte(t("Total depuis l'origine"), euros(annuel.sum())),
            ui.carte(t("Estimation sur 12 mois"), euros(total), aide=t("Dividendes reçus ces 12 derniers mois, par part, × quantité détenue aujourd'hui. Une "
                                                                       "ligne qui n'a rien versé depuis un an compte pour 0."))]))
        if len(tableau):
            with st.expander(t("Qui les verse : {n} titres", n=len(tableau)), icon=":material/payments:"):
                html(ui.tableau([t("Titre"), t("Par part"), t("Rendement"), t("Sur 12 mois")], [(x["nom"], euros_cents(x["par_part"]), pct(x["rendement_pct"] / 100, signe=False), euros(x["estimation"])) for _, x in tableau.iterrows()], haut=True))
        html(ui.note(t("Estimation prudente : rien n'est deviné pour une ligne qui n'a pas versé de dividende "
                       "depuis un an. Les dividendes futurs ne sont jamais garantis.")))


def meme_argent(res):
    """Le même argent placé dans l'indice de référence et sur un Livret A (src/livret_a.py)."""
    return livret_a.comparer_tout(res["historique"], res["avances"].get("indice_reference"),
                                  res["resume"]["valeur_actuelle"])
