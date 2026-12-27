"""Titres sans cotation (société non cotée, SCPI) : suivis au prix de l'opération, puis au cours saisi ; et repli quand un code est inconnu."""

import pandas as pd

from src import analyse, annuaire, devises, import_fichier, mouvements


def _transactions():
    return pd.DataFrame({"date": pd.to_datetime(["2025-01-10", "2025-03-10"]), "type": ["ACHAT", "ACHAT"], "ticker": ["BOULANGERIE.NC", "MC.PA"], "nom": ["Boulangerie du Port", "LVMH"],
                         "quantite": [40.0, 2.0], "prix": [25.0, 600.0], "frais": [0.0, 0.0]})


def test_ticker_invente_pour_un_titre_non_cote():
    ticker = devises.ticker_non_cote("Boulangerie du Port SAS")
    assert ticker.endswith(devises.SUFFIXE_NON_COTE) and ticker == ticker.upper() and " " not in ticker
    assert devises.devise_par_suffixe(ticker) == "EUR"


def test_valorise_au_prix_de_l_avis_puis_au_cours_saisi():
    jours = pd.bdate_range("2025-01-02", "2025-06-30")
    historique = pd.DataFrame({"MC.PA": 600.0}, index=jours)
    complete, suivis = analyse.completer_sans_cotation(historique, _transactions(), None)
    assert suivis == {"BOULANGERIE.NC": (pd.Timestamp("2025-01-10"), 25.0, False)}
    assert pd.isna(complete.loc["2025-01-08", "BOULANGERIE.NC"]) and complete["BOULANGERIE.NC"].iloc[-1] == 25.0
    saisis = pd.DataFrame({"ticker": ["BOULANGERIE.NC"], "date": [pd.Timestamp("2025-05-05")], "prix": [31.0]})
    complete, suivis = analyse.completer_sans_cotation(historique, _transactions(), saisis)
    assert complete.loc["2025-05-02", "BOULANGERIE.NC"] == 25.0 and complete["BOULANGERIE.NC"].iloc[-1] == 31.0 and suivis["BOULANGERIE.NC"][2]


def test_cours_saisi_garde_dans_le_fichier():
    contenu = mouvements.en_csv(_transactions())
    nouveau = mouvements.lire(mouvements.en_csv(mouvements.avec_cours_saisi(contenu, "BOULANGERIE.NC", "Boulangerie du Port", 31.0, "2025-05-05")))
    ligne = nouveau[nouveau["type"] == "COURS"].iloc[0]
    assert (ligne["ticker"], ligne["prix"]) == ("BOULANGERIE.NC", 31.0) and len(nouveau) == 3


def test_operation_relue_avec_un_titre_inconnu():
    """Un nom introuvable ne passe pas en silence ; un titre « .NC » est accepté tel quel, au prix de l'avis."""
    ligne = {"date": pd.Timestamp("2025-01-10"), "type": "ACHAT", "titre": "BOULANGERIE DU PORT SAS", "nom": "", "quantite": 40.0, "prix": 25.0, "frais": 0.0, "devise": "EUR"}
    hors_ligne = {"chercher": lambda *a, **k: [], "marche": lambda t: ({}, None)}
    transactions, inconnus = import_fichier.operations_relues([ligne], **hors_ligne)
    assert transactions is None and inconnus == ["BOULANGERIE DU PORT SAS"]
    transactions, inconnus = import_fichier.operations_relues([{**ligne, "titre": devises.ticker_non_cote("Boulangerie du Port")}], **hors_ligne)
    assert not inconnus and transactions.iloc[0]["ticker"].endswith(".NC") and transactions.iloc[0]["prix"] == 25.0


def test_annuaire_fourni_avec_le_logiciel():
    """Des dizaines de milliers de titres reconnus sans connexion, par leur nom ou leur code."""
    assert len(annuaire.table()) > 50_000
    trouves = [r["symbol"] for r in annuaire.chercher("Interparfums")]
    assert any(s.startswith("ITP") for s in trouves), trouves
    assert annuaire.fiche("AAPL") is not None
    assert annuaire.suggerer("schneider elec"), "suggestions vides"
