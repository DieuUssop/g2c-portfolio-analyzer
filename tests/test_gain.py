"""Le gain réel (src/gain.py) : ce que l'investisseur a vraiment gagné, le même calcul partout. Cas qui se vérifient de tête."""

import pandas as pd
import pytest

from src import gain


def _histo(valeurs, apports, debut="2025-01-01"):
    jours = pd.date_range(debut, periods=len(valeurs), freq="D")
    return pd.DataFrame({"valeur": [float(v) for v in valeurs], "apports_nets": [float(a) for a in apports]}, index=jours)


def test_gain_simple_et_en_pourcentage_de_l_argent_investi():
    b = gain.bilan(_histo([1000, 1050, 1200], [1000, 1000, 1000]))
    assert b == {"argent_investi": 1000, "argent_recupere": 0, "gain": 200, "rendement_reel": pytest.approx(0.20)}


def test_une_vente_n_est_pas_une_perte():
    # 1 000 € investis, le titre double, la moitié est vendue : il reste 1 000 € de titres et 1 000 € sont revenus
    b = gain.bilan(_histo([1000, 2000, 1000], [1000, 1000, 0]))
    assert b["argent_investi"] == 1000 and b["argent_recupere"] == 1000
    assert b["gain"] == 1000 and b["rendement_reel"] == pytest.approx(1.0)


def test_une_vente_reinvestie_n_est_pas_comptee_deux_fois():
    # vente de 500 € réinvestie deux jours après : l'argent sorti de la poche reste 1 000 €
    b = gain.bilan(_histo([1000, 500, 1000, 1100], [1000, 500, 1000, 1000]))
    assert b["argent_investi"] == 1000 and b["gain"] == 100


def test_valeur_du_moment_et_soustraction_affichee():
    b = gain.bilan(_histo([1000, 1500], [1000, 800]), valeur=1600)
    assert b["gain"] == pytest.approx(1600 + b["argent_recupere"] - b["argent_investi"])       # la soustraction écrite à l'écran


def test_sur_une_periode_un_versement_n_est_pas_un_gain():
    h = _histo([1000, 1100, 1650], [1000, 1000, 1500])                  # +100, puis 500 versés et +50
    g, part = gain.sur_periode(h, h.index[0], h.index[-1])
    assert g == pytest.approx(150) and part == pytest.approx(150 / 1500)
    assert gain.suivre(h, h.index[0])["gain"].iloc[-1] == pytest.approx(150)
    assert gain.suivre(h)["gain"].iloc[-1] == pytest.approx(gain.bilan(h)["gain"])


def test_les_mois_s_additionnent_au_gain_total():
    valeurs = [1000 + 3 * k + (400 if k >= 70 else 0) for k in range(150)]
    h = _histo(valeurs, [1000 + (400 if k >= 70 else 0) for k in range(150)], "2024-11-10")
    mois = gain.par_mois(h)
    assert list(mois["mois"]) == [11, 12, 1, 2, 3, 4] and mois["gain"].sum() == pytest.approx(gain.bilan(h)["gain"])
    annee, _ = gain.sur_periode(h, pd.Timestamp(2024, 12, 31), pd.Timestamp(2025, 12, 31))
    assert annee == pytest.approx(mois.loc[mois["annee"] == 2025, "gain"].sum())


def test_derniere_seance():
    h = _histo([1000, 1010], [1000, 1000])
    assert gain.seance(h, 1020) == (pytest.approx(20), pytest.approx(0.02))           # du cours d'hier à la valeur du moment
    assert gain.seance(h.iloc[:1], 1000) is None


def test_rien_d_investi():
    b = gain.bilan(_histo([0, 0], [0, 0]))
    assert b["rendement_reel"] is None and b["gain"] == 0
