"""
vues_ensemble.py — La « Vue d'ensemble » : ce que vaut le portefeuille, ce qu'il a rapporté, où est l'argent et ce qui
mérite un regard. Une page qui se lit en quelques secondes ; le détail est dans les autres pages du menu.
"""

import streamlit as st

from . import composants, consolidation, dividendes, expositions, langues, market_data, mouvements, navigation
from . import graphiques_interactifs as gi
from . import interface as ui
from . import vues_actualites, vues_bienvenue, vues_diversification, vues_pdf, vues_revenus, vues_transactions
from .affichage import cadre, html
from .interface import euros, pct
from .langues import t


@st.cache_data(show_spinner=False, ttl=86400)
def _divisions_connues(tickers):
    """Divisions d'actions connues de Yahoo Finance (une fois par jour et par portefeuille)."""
    return market_data.divisions(list(tickers))


def afficher(c):
    _a_corriger(c)
    recent = c.res.get("jours_de_cotation", 99) < 20
    composants.heros(c.histo, c.resume, None if recent else c.ind.get("tri_annuel"))
    try:
        vues_bienvenue.retenir(c.res, vues_diversification.constats_du_portefeuille(c.res, c.cle), c.nom_court, vues_revenus.meme_argent(c.res))
    except Exception:
        pass                                                 # l'encadré ne doit jamais empêcher l'affichage de la page
    if c.comptes:
        _par_compte(c)
    gauche, droite = st.columns(2, gap="medium")
    with gauche, st.container(border=True, key="carte_repartition"):
        _repartition(c)
    with droite:
        composants.positions(c.positions, c.prix_hist, principales=7)
        st.button(t("Voir toutes les positions"), key="vers_positions", type="tertiary", icon=":material/arrow_forward:",
                  on_click=navigation.aller, args=("positions",))
    _tuiles(c)
    _precautions(c, recent)


# ----------------------------------------------------------------------
# Ce qui fausserait les chiffres : à régler avant de les lire
# ----------------------------------------------------------------------
def _a_corriger(c):
    lus = st.session_state.get("lecture_a_montrer")          # avis qui vient d'être importé : ce qui a été lu, et la preuve
    if lus and lus["cle"] == c.cle_fichier:
        with st.container(key="carte_lecture"):
            vues_pdf.operations_lues(lus["lus"], lus["nom"], especes=lus.get("especes"))
            if st.button(t("Fermer"), key="fermer_lecture", type="tertiary", icon=":material/close:"):
                st.session_state.pop("lecture_a_montrer")
                st.rerun()
    try:                                                     # divisions d'actions données par Yahoo Finance, ou déduites des cours
        divisions = mouvements.divisions_non_appliquees(
            c.res["transactions"], _divisions_connues(tuple(c.positions.index)) if c.en_direct else {}, c.prix_hist)
    except Exception:
        divisions = []
    if divisions and not c.lecture_seule:
        vues_transactions.proposer_divisions(divisions, c.contenu, c.cible, c.session)
    vues_transactions.valeurs_incoherentes(c.res.get("valeurs_incoherentes"))
    vues_transactions.titres_sans_cotation(c.res, c.contenu, c.cible, c.session)
    try:
        vues_actualites.bandeau_alertes(c.res, c.cible, c.session)
    except Exception:
        pass


def _precautions(c, recent):
    vues_transactions.alertes_titres(c.res.get("alertes"))
    vues_transactions.cours_corriges(c.res.get("cours_corriges"))
    vues_transactions.operations_appliquees(c.res.get("operations_appliquees"))
    if recent:
        html(ui.note(t("Portefeuille récent ({n} jour(s) de cotation depuis le premier achat) : la valeur et les "
                       "plus-values sont à jour, mais la performance annualisée, la volatilité, la VaR et les ratios "
                       "ne seront significatifs qu'après quelques semaines.", n=c.res["jours_de_cotation"])))


# ----------------------------------------------------------------------
# Où est l'argent
# ----------------------------------------------------------------------
def _repartition(c):
    total = c.resume["valeur_actuelle"]
    poids = c.transparence.groupby("classe")["poids"].sum()
    html(ui.titre_section(t("Où est votre argent"), t("Par classe d'actifs, ETF répartis selon leur indice")))
    html(ui.barre_empilee(gi.parts_anneau(poids, total, couleurs=gi.COULEURS_CLASSES)))
    regions = expositions.repartition(c.transparence, "region", "Actions", normaliser=True)
    if len(regions) > 1:
        html(ui.titre_section(t("Poche actions par région")))
        html(ui.barres_parts(gi.parts_anneau(regions, total * float(poids.get("Actions", 0)), max_parts=6)))
    st.button(t("Voir la diversification"), key="vers_diversification", type="tertiary", icon=":material/arrow_forward:",
              on_click=navigation.aller, args=("diversification",))


# ----------------------------------------------------------------------
# Tuiles : espèces, revenus, risque
# ----------------------------------------------------------------------
def _tuiles(c):
    solde = c.resume.get("solde_especes")
    gauche, droite = st.columns([1, 3 if c.mode != "essentiel" else 1], gap="small")
    with gauche, st.container(key="tuile_especes"):
        html(ui.carte(t("Solde espèces"), euros(solde) if solde is not None else "—",
                      detail=(t("Négatif : versements manquants ?") if (solde or 0) < -0.005
                              else t("{pct} du compte", pct=pct(solde / c.resume["valeur_compte"], signe=False, decimales=1))
                              if solde is not None and c.resume.get("valeur_compte") else t("À saisir dans chaque compte") if c.lecture_seule else t("À saisir avec le crayon")),
                      aide=t("Versements − retraits − achats + ventes + dividendes − frais. Connu seulement si les "
                             "versements d'espèces sont dans le fichier (relevés ou avis d'opération du compte).")))
        if not c.lecture_seule:
            vues_transactions.crayon_solde(c.res, c.contenu, c.cible, c.session)
    attendu, _ = dividendes.estimation_12_mois(c.res["transactions"], c.positions, c.histo.index[-1])
    recus = dividendes.douze_mois_glissants(c.res["transactions"], c.histo.index)
    liste = [composants.tuile(t("Dividendes attendus"), euros(attendu),
                              t("Sur un an, {pct} de la valeur", pct=pct(attendu / c.resume["valeur_actuelle"], signe=False)) if attendu else t("Aucun reçu depuis un an"),
                              t("Dividendes reçus ces 12 derniers mois, par part, × quantité détenue aujourd'hui. Courbe : reçus sur 12 mois glissants"),
                              recus, "eur")]
    if c.mode != "essentiel":
        r, comparaison = c.ind["rendements"], ": " if langues.anglais() else "\u202f: "
        liste += [
            composants.tuile(t("Volatilité"), pct(c.ind["volatilite"], signe=False), f"{c.nom_court}{comparaison}{pct(c.av['volatilite_indice'], signe=False)}",
                             t("Ampleur habituelle des variations sur un an. Courbe : volatilité sur 3 mois glissants"), (r.rolling(63).std() * 252 ** 0.5).iloc[-756:]),
            composants.tuile(t("Pire baisse"), pct(c.ind["max_drawdown"], decimales=1), t("Le {date}", date=langues.date(c.ind["date_creux"])),
                             t("Plus forte baisse depuis un plus haut, hors versements. Courbe : écart au plus haut"), c.ind["drawdown"], baisse=True)]
    with droite:
        composants.tuiles(liste)


# ----------------------------------------------------------------------
# Tous mes comptes
# ----------------------------------------------------------------------
def _par_compte(c):
    with cadre("mes_comptes"):
        html(ui.titre_section(t("Mes comptes"), t('Chaque compte analysé séparément. Les espèces sont la somme des soldes des comptes')))
        detail = consolidation.tableau_par_compte(c.comptes)
        html(ui.tableau([t("Compte"), t("Type"), t("Valeur"), t("Argent investi"), t("Gain total"), t("Gain en %"), t("Espèces"), t("Part")],
                        [(x["compte"], t(x["enveloppe"]) if x["enveloppe"] else "—", euros(x["valeur"]), euros(x["investi"]), euros(x["gain"], signe=True), pct(x["rendement"], decimales=1) if x["rendement"] == x["rendement"] and x["rendement"] is not None else "—",
                          euros(x["especes"]) if x["especes"] == x["especes"] and x["especes"] is not None else "—", pct(x["part"] / 100, signe=False, decimales=1)) for _, x in detail.iterrows()], textes=2, teintes=(4, 5)))
        st.caption(t("Vue en lecture seule : pour ajouter ou corriger des opérations, choisissez le compte "
                     "concerné dans la liste des portefeuilles."))
