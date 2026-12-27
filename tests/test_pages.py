"""Chaque page du tableau de bord s'ouvre sans erreur, sans connexion, avec un marché simulé (cours inventés, toujours les mêmes).
C'est le test qui voit tout de suite une page cassée ; il ne vérifie pas l'apparence."""

import re
import zlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("streamlit.testing.v1")
from streamlit.testing.v1 import AppTest  # noqa: E402

import streamlit as st  # noqa: E402

from src import analyse, navigation  # noqa: E402

# l'outil de test de Streamlit ne sait relancer une page avec des choix à boutons que depuis la version 1.60 (l'application, elle, marche avant)
relance = pytest.mark.skipif(tuple(int(x) for x in st.__version__.split(".")[:2]) < (1, 60), reason="outil de test trop ancien")

RACINE = Path(__file__).resolve().parent.parent
FIN = pd.Timestamp("2026-06-30")
DEVISES = {".HK": "HKD", ".T": "JPY", ".SW": "CHF", ".L": "GBP", ".ST": "SEK", ".CO": "DKK", ".TO": "CAD", ".KS": "KRW"}


def _devise(ticker):
    return next((d for suffixe, d in DEVISES.items() if ticker.endswith(suffixe)), "EUR" if "." in ticker or ticker.startswith("^") or ticker.endswith("-EUR") else "USD")


def _serie(ticker, jours):
    """Une marche au hasard propre à chaque titre (graine tirée de son nom) ; les taux de change restent proches de 1."""
    hasard = np.random.default_rng(zlib.crc32(ticker.encode()))
    change = ticker.endswith("=X")
    pas = hasard.normal(0 if change else 0.0003, 0.002 if change else 0.011, len(jours))
    return (1.1 if change else 100.0) * np.exp(np.cumsum(pas))


@pytest.fixture
def marche_simule(monkeypatch):
    """Aucun accès à Internet : cours, devises et taux de change inventés, toujours identiques."""
    def historique(tickers, debut, chemin_cache=None):
        jours = pd.bdate_range(pd.Timestamp(debut) - pd.Timedelta(days=10), FIN)
        return pd.DataFrame({t: _serie(t, jours) for t in dict.fromkeys(tickers)}, index=jours), "cache local (test)"

    def cours(tickers):
        jours = pd.bdate_range("2025-01-01", FIN)
        return {t: float(_serie(t, jours)[-1]) for t in dict.fromkeys(tickers)}, "cache local (test)"

    def coupe(*_, **__):
        raise ConnectionError("pas d'Internet pendant les tests")

    monkeypatch.setattr(analyse, "obtenir_historique", historique)
    monkeypatch.setattr(analyse, "obtenir_cours", cours)
    monkeypatch.setattr(analyse, "detecter_devises", lambda tickers: {t: (_devise(t), 1.0) for t in tickers})
    monkeypatch.setattr("yfinance.download", coupe)
    monkeypatch.setattr("yfinance.Ticker", coupe)
    monkeypatch.setattr("requests.get", coupe)
    monkeypatch.setattr("urllib.request.urlopen", coupe)
    monkeypatch.chdir(RACINE)
    analyse.oublier_resultats()
    yield
    analyse.oublier_resultats()


def _ouvrir(page, **etat):
    application = AppTest.from_file(str(RACINE / "app.py"), default_timeout=120)
    application.session_state["page"] = page
    for cle, valeur in etat.items():
        application.session_state[cle] = valeur
    application.run()
    assert not application.exception, f"{page} : {application.exception[0].message}\n{''.join(application.exception[0].stack_trace)}"
    assert not application.error, f"{page} : {application.error[0].value}"
    return application


def _textes(application):
    return " ".join(m.value for m in application.markdown)


@pytest.mark.parametrize("page", [p.cle for p in navigation.PAGES])
def test_la_page_s_ouvre(page, marche_simule):
    application = _ouvrir(page)
    assert "entete" in _textes(application), page


@pytest.mark.parametrize("page", [p.cle for p in navigation.PAGES])
def test_la_page_s_ouvre_en_anglais_et_en_clair(page, marche_simule):
    from src import langues
    langues.MANQUANTS.clear()
    _ouvrir(page, langue="en", theme="clair")
    assert not langues.MANQUANTS, "Textes sans traduction : " + " | ".join(sorted(langues.MANQUANTS))


@pytest.fixture
def fichier_envoye(monkeypatch):
    """AppTest ne sait pas déposer un fichier : la zone d'envoi de la barre latérale rend celui-ci."""
    def deposer(texte, nom="releve.csv"):
        fichier = SimpleNamespace(name=nom, getvalue=lambda: texte.encode("utf-8"))
        monkeypatch.setattr("streamlit.file_uploader", lambda *_, key=None, **__: [fichier] if key == "fichiers_envoyes" else [])
    return deposer


@pytest.mark.parametrize("page", [p.cle for p in navigation.PAGES if p.cle != "manuel"])
def test_un_portefeuille_ouvert_hier(page, marche_simule, fichier_envoye):
    """Premier achat le dernier jour connu, et c'est du bitcoin : chaque page s'ouvre, et ce qui ne se mesure pas encore s'écrit « — », jamais « nan »."""
    fichier_envoye(f"date,ticker,nom,type,quantite,prix,frais\n{FIN},BTC-EUR,Bitcoin,ACHAT,0.0125,62500,1.2\n")
    textes = _textes(_ouvrir(page, vue_diversification="devise"))
    assert "entete" in textes and not re.search(r"\bnan\b", textes), page


def test_un_portefeuille_tout_en_cryptoactifs(marche_simule, fichier_envoye):
    """Ni « rien à signaler », ni « vos fonds répartissent déjà l'argent » : la part de cryptoactifs est le premier constat."""
    fichier_envoye("date,ticker,nom,type,quantite,prix,frais\n2025-03-01,BTC-EUR,Bitcoin,ACHAT,0.0125,62500,1.2\n")
    assert "Cryptoactifs : 100 % du portefeuille" in re.sub(r"\s", " ", _textes(_ouvrir("ensemble")))                 # espaces insécables comprises
    diversification = _textes(_ouvrir("diversification"))
    assert "fonds répartissent déjà" not in diversification and "0 pays" not in diversification


def test_affichage_essentiel(marche_simule):
    """En affichage « Essentiel », le menu est court, et une page réservée à l'affichage Expert ramène à la Vue d'ensemble."""
    application = _ouvrir("risque", mode_affichage="essentiel")
    assert application.session_state["page"] == "ensemble"
    menu = [b.key for b in application.button if (b.key or "").startswith("menu_")]
    assert menu == [f"menu_{p.cle}" for p in navigation.PAGES if p.essentiel]


def test_analyses_avancees_une_par_une(marche_simule):
    from src import vues_analyses
    for nom in vues_analyses.ANALYSES:
        application = _ouvrir("analyses", analyse_avancee=nom)
        assert application.session_state["analyse_avancee"] == nom


def test_les_autres_vues_de_chaque_page(marche_simule):
    """Les choix à boutons d'une page : chacun s'affiche sans erreur."""
    from src import vues_diversification, vues_ligne, vues_performance
    for vue in vues_performance.COURBES:
        _ouvrir("performance", courbe_performance=vue)
    for vue in vues_ligne.VUES:
        _ouvrir("performance", courbe_performance="operations", ligne_performance="MSFT", vue_ligne=vue)
    for vue in vues_diversification.VUES:
        _ouvrir("diversification", vue_diversification=vue)
    for vue in vues_diversification.DETAILS:
        _ouvrir("diversification", detail_diversification=vue)
    _ouvrir("projection", projection_vue="Nuage de points", projection_objectif=5_000_000)
    _ouvrir("optimisation", cible_optimisation="variance_min")


@relance
def test_un_choix_a_boutons_garde_toujours_une_option_active(marche_simule):
    """Cliquer sur l'option déjà choisie ne la retire pas : la page reste la même."""
    application = _ouvrir("analyses", analyse_avancee="risque")
    application.session_state["analyse_avancee"] = None          # ce que Streamlit écrit quand on clique une deuxième fois
    application.run()
    assert not application.exception and application.session_state["analyse_avancee"] == "risque"


@relance
def test_ajouter_des_operations_depuis_le_manuel(marche_simule):
    application = _ouvrir("manuel")
    application.button(key="bouton_ajout_manuel").click().run()
    assert not application.exception and application.session_state["ajout_operations"]


@relance
def test_les_hypotheses_de_projection_suivent_le_portefeuille_affiche(marche_simule):
    """Le rendement proposé vient de l'historique affiché : en changeant de portefeuille, l'ancien ne reste pas ; un réglage choisi
    par l'utilisateur, lui, est gardé tant qu'il regarde le même portefeuille."""
    application = _ouvrir("projection")
    premier = application.session_state["projection_rendement"], application.session_state["projection_volatilite"]
    liste = application.selectbox(key="portefeuille_choisi")
    liste.select_index(1).run()
    assert (application.session_state["projection_rendement"], application.session_state["projection_volatilite"]) != premier
    application.select_slider(key="projection_rendement").set_value(5.0).run()
    application.run()
    assert application.session_state["projection_rendement"] == 5.0
    application.selectbox(key="portefeuille_choisi").select_index(0).run()
    assert (application.session_state["projection_rendement"], application.session_state["projection_volatilite"]) == premier
