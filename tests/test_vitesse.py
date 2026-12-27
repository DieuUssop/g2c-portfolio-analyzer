"""Optimisations du 22/12/2026 : mêmes résultats, en moins de temps (import des relevés, hors connexion, période de
la courbe du haut de page)."""

import time

import pandas as pd

from src import import_fichier, market_data


def test_classement_des_types_inchange_et_rapide():
    exemples = {"Achat Comptant": "ACHAT", "VENTE": "VENTE", "Coupons/Dividende": "DIVIDENDE", "Versement": "VERSEMENT",
                "Frais de garde": "FRAIS", "SOLDE": "SOLDE", "Virement": "VIREMENT", "": "IGNORER"}
    for texte, attendu in exemples.items():
        assert import_fichier.classer_type(texte) == attendu, texte
    colonne = pd.Series(["ACHAT", "VENTE", "Achat Comptant", "Coupons/Dividende"] * 5000)
    debut = time.perf_counter()
    profil = import_fichier.profil_colonne(colonne)
    assert profil["types"] == 1.0
    assert time.perf_counter() - debut < 2.0          # 20 000 cellules : chaque valeur distincte n'est lue qu'une fois


def test_hors_connexion_le_cache_sans_attendre(monkeypatch, tmp_path):
    appels = []
    monkeypatch.setattr(market_data, "internet_disponible", lambda *a, **k: False)
    monkeypatch.setattr(market_data, "telecharger_historique", lambda *a: appels.append(a))
    monkeypatch.setattr(market_data.sources_secours, "historiques", lambda t, d: (pd.DataFrame(), []))
    cache = tmp_path / "cache.csv"
    pd.DataFrame({"AAA.PA": [10.0, 11.0]}, index=pd.to_datetime(["2026-01-02", "2026-01-05"])).to_csv(cache)
    debut = time.perf_counter()
    histo, source = market_data.obtenir_historique(["AAA.PA"], "2026-01-01", chemin_cache=cache)
    assert not appels and "cache" in source and histo["AAA.PA"].iloc[-1] == 11.0
    assert time.perf_counter() - debut < 1.0          # ni Yahoo ni pause de 2 s avant un nouvel essai


def test_periodes_proposees_selon_l_anciennete():
    from src import composants
    jours = pd.bdate_range("2025-01-01", periods=400)
    periodes = {p["code"]: p["debut"] for p in composants.periodes_disponibles(jours)}
    assert jours[periodes["1A"]] <= jours[-1] - pd.DateOffset(months=12) < jours[periodes["1A"] + 1]
    assert "3A" not in periodes and periodes["Tout"] == -1                       # trois ans : pas encore ; « Tout » part de l'origine
    assert list(composants.periodes_disponibles(jours[:10])[0].values())[0] == "Tout"
