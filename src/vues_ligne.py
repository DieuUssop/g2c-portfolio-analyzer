"""
vues_ligne.py — La vie d'une ligne (un ETF ou une action) depuis son premier achat, dans la page « Performance » : sa valeur
et l'argent qui y est investi, son cours face au PRU, ou son cours face à l'indice, avec les achats et les ventes dessous.
Les lignes déjà vendues sont proposées aussi. Calcul : portfolio.suivi_ligne.
"""

import pandas as pd
import streamlit as st

from . import composants
from . import graphiques_interactifs as gi
from . import interface as ui
from .affichage import choisir as choisir_vue
from .affichage import html
from .interface import euros
from .langues import t
from .portfolio import suivi_ligne

TOUT = "__tout__"
VUES = {"valeur": "Valeur", "cours": "Cours et PRU", "indice": "Face à l'indice"}


def choisir(res):
    """Menu « Tout le portefeuille / une ligne » ; renvoie le ticker choisi, ou None pour tout le portefeuille."""
    toutes = res.get("toutes_positions", res["positions"])
    valeurs = res["positions"]["valeur"] if "valeur" in res["positions"].columns else {}
    ordre = sorted(toutes.index, key=lambda x: (-float(valeurs.get(x, 0.0)), str(x)))
    noms, vendues = toutes["nom"].astype(str).to_dict(), set(toutes.index[toutes["quantite"] <= 1e-9])
    choix = st.selectbox(t("Courbe"), [TOUT] + ordre, key="ligne_performance", label_visibility="collapsed",
                         format_func=lambda x: t("Tout le portefeuille") if x == TOUT else f"{noms.get(x, x)} ({x})" + (", " + t("vendue") if x in vendues else ""))
    return None if choix == TOUT else choix


def afficher(c, ticker):
    suivi, _ = suivi_ligne(c.res["transactions"], ticker, c.res["prix_hist"])
    if len(suivi) < 2:
        return st.info(t("Pas de cours pour cette ligne."))
    vue = choisir_vue(t("Vue"), list(VUES), "vue_ligne", format_func=lambda v: t(VUES[v]))
    ordres = c.res["transactions"]
    mouvements = composants.mouvements_du_jour(ordres[ordres["ticker"] == ticker], suivi.index)
    if vue == "cours":
        composants.courbes(suivi.index, [composants.serie(t("Cours"), suivi["cours"], gi.BLEU), composants.serie("PRU", suivi["pru"], gi.ARGENT, trait="pointille", detail=t("Votre prix de revient, frais compris"))],
                           genre="prix", mouvements=mouvements, description=t("Cours du titre et prix de revient"))
    elif vue == "indice" and c.code_indice in c.res["prix_hist"].columns:
        deux = pd.concat({"a": suivi["cours"], "b": c.res["prix_hist"][c.code_indice].reindex(suivi.index)}, axis=1).ffill().dropna()
        composants.courbes(deux.index, [composants.serie(t("Le titre"), deux["a"], gi.BLEU, aire=True), composants.serie(c.nom_court, deux["b"], gi.INDICE, ecart=True)],
                           base100=True, repos=t("Depuis le début de la période"), description=t("Cours du titre et de l'indice"))
    else:
        composants.courbes(suivi.index, [composants.serie(t("Valeur de la ligne"), suivi["valeur"], gi.BLEU, aire=True, vers=1),
                                         composants.serie(t("Investi dans la ligne"), suivi["investi"], gi.ARGENT, trait="pointille", ecart=True, aide=t("Quantité × PRU, frais compris"))],
                           mouvements=mouvements, description=t("Valeur de la ligne et argent investi"))
    ligne, detenue = c.res.get("toutes_positions", c.res["positions"]).loc[ticker], ticker in c.res["positions"].index
    html(ui.grille([
        ui.carte(t("Plus-value latente"), euros(float(c.res["positions"].at[ticker, "pv_latente"]), signe=True) if detenue else "—", detail="" if detenue else t("Ligne vendue")),
        ui.carte(t("Déjà gagné sur les ventes"), euros(float(ligne.get("pv_realisee", 0.0)), signe=True)),
        ui.carte(t("Dividendes reçus"), euros(float(ligne.get("dividendes", 0.0)))),
        ui.carte(t("Frais payés"), euros(float(ligne.get("frais_totaux", 0.0))))]))
