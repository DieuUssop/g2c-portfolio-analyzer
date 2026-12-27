"""
vues_positions.py — La page « Positions » : chaque titre détenu (liste triable, avec sa courbe et sa fiche), les titres
vendus, les dividendes, l'effet du change. Ce qui se consulte rarement est replié, rien n'est retiré.
"""

from html import escape

import streamlit as st

from . import composants, langues, vues_revenus, vues_transactions
from . import graphiques_interactifs as gi
from . import interface as ui
from .affichage import graphique, html
from .interface import euros, euros_cents, pct
from .langues import t, td


def afficher(c):
    detenues = c.positions[c.positions["quantite"] > 1e-9]
    if len(detenues):
        _reperes(c, detenues)
    vues_transactions.titres_sans_cotation(c.res, c.contenu, c.cible, c.session)
    if not c.lecture_seule:                                  # titres mal reconnus (code ISIN, pays ou secteur inconnu) : à corriger au crayon
        vues_transactions.titres_a_verifier(c.positions, c.contenu, c.cible, c.session)
    composants.positions(c.positions, c.prix_hist)
    with st.expander(t("Tableau complet, avec toutes les colonnes"), icon=":material/table:"):
        _tableau(c.positions)
    with st.expander(t("Plus-values latentes par ligne, en graphique"), icon=":material/bar_chart:"):
        graphique(gi.fig_plus_values(c.positions))
    _titres_vendus(c)
    vues_revenus.dividendes(c.res)                # par année, et estimation des 12 prochains mois
    if not c.res["effet_change"].empty:
        vues_transactions.effet_change(c.res["effet_change"], c.positions)
    _especes(c.resume)


def _reperes(c, detenues):
    grosse, meilleure, pire = detenues["poids_pct"].idxmax(), detenues["pv_latente_pct"].idxmax(), detenues["pv_latente_pct"].idxmin()
    html(ui.grille([
        ui.carte(t("Coût des titres détenus"), euros(c.resume["montant_investi"]), detail=t("Ils valent {montant} aujourd'hui", montant=euros(c.resume["valeur_actuelle"])),
                 aide=t("Quantité × prix de revient (PRU), frais d'achat compris. Les gains réinvestis y sont comptés : il peut dépasser l'argent que vous avez sorti de votre poche")),
        ui.carte(t("Plus grosse ligne"), pct(detenues.at[grosse, "poids_pct"] / 100, signe=False, decimales=1), detail=escape(str(detenues.at[grosse, "nom"])),
                 aide=t("Les 5 plus grosses pèsent {poids} de la valeur", poids=pct(detenues["poids_pct"].nlargest(5).sum() / 100, signe=False, decimales=1))),
        ui.carte(t("Meilleure ligne"), pct(detenues.at[meilleure, "pv_latente_pct"] / 100, decimales=0), detail=escape(str(detenues.at[meilleure, "nom"])),
                 aide=t("Plus-value latente en % du prix de revient")),
        ui.carte(t("Moins bonne ligne"), pct(detenues.at[pire, "pv_latente_pct"] / 100, decimales=0), detail=escape(str(detenues.at[pire, "nom"])),
                 aide=t("Plus-value latente en % du prix de revient")),
    ]))


def _tableau(positions):
    """Toutes les colonnes, téléchargeables en CSV (menu du tableau) ; les plus-values en vert, les moins-values en rouge."""
    tableau = positions[["nom", "valeur", "poids_pct", "pv_latente", "pv_latente_pct", "quantite", "pru", "cours", "classe", "region",
                         "secteur", "devise", "pv_realisee", "dividendes", "frais_totaux"]].reset_index()
    for colonne in ("poids_pct", "pv_latente_pct"):          # fractions : format « percent »
        tableau[colonne] = tableau[colonne] / 100
    for colonne in ("classe", "region", "secteur"):
        tableau[colonne] = tableau[colonne].map(td)
    style = tableau.style.map(lambda x: "color: #3ED58F" if x > 0 else "color: #FF8170" if x < 0 else "", subset=["pv_latente", "pv_latente_pct", "pv_realisee"])
    entier, centimes, colonne = langues.eur_colonne("%.0f"), langues.eur_colonne("%.2f"), st.column_config
    prix = "%.6g €" if 0 < tableau["cours"].min() < 0.1 else centimes                  # « 0,00 € » pour une action de Jakarta ne dirait rien
    st.dataframe(style, hide_index=True, width="stretch", height=min(len(tableau), 25) * 35 + 38, column_config={
        "ticker": colonne.TextColumn("Ticker", width="small", pinned=True),
        "nom": colonne.TextColumn(t("Titre"), width="medium", pinned=True),
        "classe": colonne.TextColumn(t("Classe")), "region": colonne.TextColumn(t("Région")), "secteur": colonne.TextColumn(t("Secteur")),
        "devise": colonne.TextColumn(t("Devise"), width="small", help=t("Devise de cotation (montants convertis en euros)")),
        "quantite": colonne.NumberColumn(t("Quantité"), format=langues.nombre_colonne("%g")),
        "pru": colonne.NumberColumn(t("PRU"), format=prix), "cours": colonne.NumberColumn(t("Cours"), format=prix),
        "valeur": colonne.NumberColumn(t("Valeur"), format=entier),
        "pv_latente": colonne.NumberColumn(t("+/- value latente"), format=langues.eur_colonne("%+.0f"), help=t("Non encaissée : quantité détenue × (cours − PRU)")),
        "pv_latente_pct": colonne.NumberColumn(t("+/- value latente %"), format=langues.pct_colonne()),
        "pv_realisee": colonne.NumberColumn(t("+/- value réalisée"), format=langues.eur_colonne("%+.0f"),
                                            help=t("Encaissée sur les ventes déjà faites de ce titre (frais de vente déduits)")),
        "frais_totaux": colonne.NumberColumn(t("Frais de transaction"), format=centimes,
                                             help=t("Courtage et frais payés sur les achats et ventes de ce titre, depuis l'origine")),
        "poids_pct": colonne.ProgressColumn(t("Poids"), format=langues.pct_colonne(), min_value=0.0,
                                            max_value=float(max(tableau["poids_pct"].max(), 0.01)) if len(tableau) else 1.0),
        "dividendes": colonne.NumberColumn(t("Dividendes"), format=entier)})


def _titres_vendus(c):
    toutes = c.res.get("toutes_positions", c.positions)
    vendus = toutes[(toutes["quantite"] <= 1e-9) & ((toutes["pv_realisee"].abs() > 1e-9) | (toutes["frais_totaux"] > 0))]
    if vendus.empty:
        return
    with st.expander(t("Titres vendus : {n}, {gain} de plus-values réalisées", n=len(vendus), gain=euros(vendus["pv_realisee"].sum(), signe=True)),
                     icon=":material/inventory_2:"):
        html(ui.tableau([t("Titre"), t("+/- value réalisée"), t("Dividendes"), t("Frais")], [(x["nom"], euros(x["pv_realisee"], signe=True), euros(x["dividendes"]), euros_cents(x["frais_totaux"]))
                                                                                             for _, x in vendus.sort_values("pv_realisee", ascending=False).iterrows()], teintes=(1,), haut=True))


def _especes(resume):
    if resume.get("solde_especes") is None:
        return
    negatif = resume["solde_especes"] < -0.005
    html(ui.note(t("Espèces : {solde} sur le compte (versements {v}, retraits {r}, frais de compte {f}).", solde=euros(resume["solde_especes"]),
                   v=euros(resume["versements"]), r=euros(resume["retraits"]), f=euros(resume["frais_compte"])), attention=negatif))
    if negatif:
        html(ui.note(t("Un solde en espèces négatif signifie qu'il manque des versements : importez les relevés "
                       "ou avis d'opération de vos versements (ou ajoutez-les dans « Ajouter des opérations »)."), attention=True))
