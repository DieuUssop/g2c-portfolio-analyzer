"""Les blocs interactifs (src/composants.py) : les chiffres envoyés au navigateur, et la sûreté des textes venus des fichiers."""

import json

import pandas as pd
import pytest

from src import composants, theme


@pytest.fixture
def envoye(monkeypatch):
    """Ce que chaque bloc envoie au navigateur, sans l'afficher."""
    recu = {}
    monkeypatch.setattr(composants, "_afficher", lambda gabarit, donnees, *a, **k: recu.update({gabarit: json.loads(json.dumps(donnees, allow_nan=False))}))
    return recu


def _histo():
    jours = pd.bdate_range("2023-01-02", "2025-06-30")
    apports = pd.Series(1000.0, index=jours)
    apports.loc["2024-06-03":] = 1500.0
    return pd.DataFrame({"valeur": apports + pd.Series(range(len(jours)), index=jours) * 0.5, "apports_nets": apports})


def test_un_nom_piege_ne_devient_jamais_du_html(monkeypatch):
    """Le nom d'un titre vient d'un fichier : il voyage en JSON, sans pouvoir fermer la balise qui le contient."""
    pages = []
    monkeypatch.setattr(composants.st, "iframe", lambda page, **k: pages.append(page), raising=False)
    monkeypatch.setattr(composants, "CADRE", {"src", "height", "alt"})
    composants._afficher("barres.html", {"nom": "</script><img src=x onerror=alert(1)>"}, 100, "Essai")
    donnees = pages[0].split('id="donnees">')[1].split("</script>")[0]
    assert json.loads(donnees)["nom"].startswith("</script>") and "<\\/script>" in donnees


def test_calendrier_les_annees_font_le_gain_total(envoye):
    from src import gain
    histo = _histo()
    assert composants.calendrier(histo)
    annees = envoye["calendrier.html"]["annees"]
    assert [a["annee"] for a in annees] == [2025, 2024, 2023]                       # la plus récente en haut
    assert sum(a["gain"] for a in annees) == pytest.approx(gain.bilan(histo)["gain"], abs=2)
    for a in annees:
        assert sum(m[0] for m in a["mois"] if m) == pytest.approx(a["gain"], abs=6)  # arrondis à l'euro


def test_calendrier_trop_court(envoye):
    assert composants.calendrier(_histo().iloc[:10]) is False and not envoye


def test_cent_jours_ranges_du_pire_au_meilleur(envoye):
    rendements = pd.Series([(-1) ** k * k / 100_000 for k in range(1000)])
    assert composants.cent_jours(rendements, 10_000, 0.95, 0.009, 0.0095)
    jours = envoye["jours.html"]["jours"]
    moyennes = [j[1] for j in jours]
    assert len(jours) == 100 and moyennes == sorted(moyennes) and envoye["jours.html"]["seuil"] == 5
    assert composants.cent_jours(rendements.iloc[:60], 10_000, 0.95, 0.01, 0.01) is False         # trop peu de jours : rien n'est inventé


def test_operations_en_pence_affichees_en_livres(envoye):
    """Un titre de Londres cote en pence : 4 820 pence deviennent 48,20 £, avec le bon taux de change."""
    transactions = pd.DataFrame({"date": pd.to_datetime(["2024-09-17", "2024-10-01"]), "type": ["ACHAT", "SOLDE"], "ticker": ["ULVR.L", "ESPECES"], "nom": ["Unilever", "Espèces"],
                                 "quantite": [50.0, 0.0], "prix": [48.2 / 0.84, 0.0], "frais": [24 / 0.84, 0.0], "devise": ["GBP", "EUR"], "prix_devise": [4820.0, None], "taux_change": [0.84, None]})
    composants.operations(transactions, pd.Series([-2897.6, 120.0]))
    lignes = envoye["operations.html"]["lignes"]
    assert [l[1] for l in lignes] == ["SOLDE", "ACHAT"] and lignes[1][8] == pytest.approx(48.2) and lignes[1][9] == pytest.approx(0.84)


def test_positions_completes_et_triees(envoye):
    jours = pd.bdate_range("2024-01-01", "2025-06-30")
    prix = pd.DataFrame({"A": range(100, 100 + len(jours)), "B": 50.0}, index=jours)
    commun = {"classe": "Actions", "region": "Europe", "secteur": "Santé", "pays": "France", "devise": "EUR", "frais_totaux": 0.0, "pv_realisee": 0.0, "dividendes": 0.0}
    tableau = pd.DataFrame([{**commun, "nom": "Petite", "quantite": 1.0, "cours": 50.0, "pru": 40.0, "valeur": 50.0, "montant_investi": 40.0, "pv_latente": 10.0, "pv_latente_pct": 25.0, "poids_pct": 10.0},
                            {**commun, "nom": "Grande", "quantite": 1.0, "cours": 450.0, "pru": 500.0, "valeur": 450.0, "montant_investi": 500.0, "pv_latente": -50.0, "pv_latente_pct": -10.0, "poids_pct": 90.0}], index=["B", "A"])
    composants.positions(tableau, prix)
    lignes = envoye["positions.html"]["lignes"]
    assert [l["nom"] for l in lignes] == ["Grande", "Petite"] and lignes[1]["an"] == 0
    assert lignes[0]["serie"][-1] == prix["A"].iloc[-1]                              # la courbe finit sur le dernier cours


def test_couleurs_du_theme():
    """Une même donnée garde sa teinte, dans la version prévue pour le fond affiché."""
    try:
        theme.definir("clair")
        clair = composants.serie("S", [1, 2], "#3047C9")["couleur"]
        theme.definir("nuit")
        assert clair == "#3047C9" and composants.serie("S", [1, 2], "#3047C9")["couleur"] != clair
    finally:
        theme.definir("clair")


def test_le_cadre_s_adapte_a_la_version_de_streamlit(monkeypatch):
    """st.iframe n'existe pas dans les anciennes versions, puis n'accepte pas « alt » : la page doit s'afficher partout."""
    import streamlit.components.v1 as v1
    recu = []
    monkeypatch.setattr(composants.st, "iframe", lambda page, **k: recu.append(sorted(k)), raising=False)
    monkeypatch.setattr(v1, "html", lambda page, **k: recu.append(sorted(k)))
    for cadre in ({"src", "height", "alt"}, {"src", "height"}, set()):
        monkeypatch.setattr(composants, "CADRE", cadre)
        composants.tuiles([composants.tuile("Volatilité", "9,6 %")])
    assert recu == [["alt", "height"], ["height"], ["height"]]
