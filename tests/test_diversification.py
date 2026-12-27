"""Page « Diversification » (src/diversification.py) : les montants conseillés ramènent bien la part à la zone de confort, et le
prochain versement va vers ce qui manque."""

import pandas as pd
import pytest

from src import composition_etf as ce
from src import diversification as dv
from src import expositions as ex


def _positions(lignes):
    p = pd.DataFrame(lignes, columns=["ticker", "nom", "classe", "pays", "region", "secteur", "devise", "valeur", "duration", "indice"]).set_index("ticker")
    p["poids_pct"], p["quantite"] = p["valeur"] / p["valeur"].sum() * 100, 1.0
    return p


FRANCE = _positions([("MC.PA", "LVMH", "Actions", "France", "Europe", "Consommation discrétionnaire", "EUR", 6000.0, None, None),
                     ("AI.PA", "Air Liquide", "Actions", "France", "Europe", "Matériaux", "EUR", 2000.0, None, None),
                     ("SAP.DE", "SAP", "Actions", "Allemagne", "Europe", "Technologie", "EUR", 2000.0, None, None)])
MONDE = _positions([("CW8.PA", "Amundi MSCI World", "Actions", "Monde", "Monde (ETF)", "ETF diversifié", "EUR", 10_000.0, None, "MSCI World")])


def _reperes(positions, profil="Équilibré"):
    return {r["cle"]: r for r in dv.reperes(positions, ex.transparence(positions), None, profil)}


def test_les_montants_ramenent_la_part_a_la_zone_de_confort():
    r = _reperes(FRANCE)["pays"]
    assert r["sujet"] == "France" and r["part"] == pytest.approx(0.8) and r["niveau"] == "alerte"
    actions, c = 10_000, r["confort"]
    verser, deplacer = actions * (0.8 / c - 1), actions * (0.8 - c)
    assert 0.8 * actions / (actions + verser) == pytest.approx(c)                   # argent neuf investi ailleurs
    assert (0.8 * actions - deplacer) / actions == pytest.approx(c)                 # somme déplacée
    assert r["verser"] == dv._arrondi(verser) and r["deplacer"] == dv._arrondi(deplacer)


def test_arrondi_a_deux_chiffres_significatifs():
    assert [dv._arrondi(x) for x in (33_412, 1_049, 87.4, 4.6, 0)] == [33_000, 1_000, 87, 5, 0]


def test_un_etf_monde_n_est_pas_un_defaut():
    """Les États-Unis pèsent déjà près des deux tiers du marché mondial : le détenir n'est pas une anomalie."""
    r = _reperes(MONDE)
    assert r["pays"]["sujet"] == "États-Unis" and r["pays"]["niveau"] == "ok" and r["secteur"]["niveau"] == "ok"
    assert "ligne" not in r                                                         # un fonds n'est pas une entreprise


def test_profils_du_plus_strict_au_plus_souple():
    confort = [_reperes(FRANCE, p)["pays"]["confort"] for p in dv.PROFILS]
    assert confort == sorted(confort) and dv.PROFILS == ["Prudent", "Équilibré", "Dynamique"]


def test_prochain_versement_vers_les_zones_en_retard():
    r = dv.prochain_versement(FRANCE, ex.transparence(FRANCE), 500.0)
    z = r["zones"]
    recu = z[z["montant"] > 0]
    assert recu["montant"].sum() == pytest.approx(500) and "Europe" not in recu.index and "États-Unis" in recu.index
    assert len(recu) <= 3 and (recu["apres"] > recu["avant"]).all() and r["ecart_apres"] < r["ecart_avant"]
    assert recu["montant"].min() >= 0.1 * 500                                        # pas de miettes : un versement que l'on peut exécuter


def test_prochain_versement_sans_actions():
    or_seul = _positions([("4GLD.DE", "Xetra-Gold", "Or", "", "", "", "EUR", 1000.0, None, None)])
    assert dv.prochain_versement(or_seul, ex.transparence(or_seul), 500.0) is None


def test_manques_par_secteur_chiffres():
    manque = dv.manques(ex.transparence(FRANCE), "secteur", 3)
    assert manque and all(m["part"] < m["monde"] and m["montant"] > 0 for m in manque)
    m, actions = manque[0], 1.0                                                      # montant : ce qui amène la part à son poids mondial
    assert (m["part"] * actions + m["montant"]) / (actions + m["montant"]) == pytest.approx(m["monde"])


def test_diagnostic_decrit_sans_ordonner():
    """Le logiciel décrit et chiffre : jamais « achetez » ou « vendez » tel titre."""
    textes = " ".join(c["titre"] + c["risque"] + " ".join(c["pistes"]) for c in dv.diagnostic(FRANCE, ex.transparence(FRANCE))).lower()
    assert not any(mot in textes for mot in ("achetez", "vendez", "il faut vendre", "nous vous conseillons"))


def test_reference_mondiale_complete():
    assert ce.pays_de(dv.MONDE).sum() == pytest.approx(1, abs=0.02) and ce.secteurs_de(dv.MONDE).sum() == pytest.approx(1, abs=0.02)


def _avec_bitcoin(part):
    return _positions([("CW8.PA", "Amundi MSCI World", "Actions", "Monde", "Monde (ETF)", "ETF diversifié", "EUR", 10_000.0 * (1 - part), None, "MSCI World"),
                       ("BTC-EUR", "Bitcoin", "Cryptoactifs", "", "Monde", "Cryptoactifs", "EUR", 10_000.0 * part, None, None)][0 if part < 1 else 1:])


@pytest.mark.parametrize("part, profil, niveau", [(0.02, "Équilibré", "ok"), (0.02, "Prudent", "attention"), (0.04, "Dynamique", "ok"), (0.08, "Équilibré", "alerte"), (1.0, "Dynamique", "alerte")])
def test_la_part_de_cryptoactifs_depend_du_profil(part, profil, niveau):
    r = _reperes(_avec_bitcoin(part), profil)["cryptos"]
    assert r["niveau"] == niveau and r["part"] == pytest.approx(part) and r["perte"] == pytest.approx(0.5 * part * 10_000, rel=0.05)


def test_un_portefeuille_sans_action_ne_parle_pas_de_fonds():
    """Tout en bitcoin ou tout en or : ni pays, ni monnaie, ni « vos fonds répartissent déjà l'argent »."""
    for p in (_avec_bitcoin(1.0), _positions([("4GLD.DE", "Xetra-Gold", "Or", "", "", "", "EUR", 1000.0, None, None)])):
        constats = dv.diagnostic(p, ex.transparence(p))
        assert not any("vos fonds" in c["titre"] or "Monnaies" in c["titre"] for c in constats), constats
    constats = dv.diagnostic(_avec_bitcoin(0.02), ex.transparence(_avec_bitcoin(0.02)))
    assert any(c["titre"].startswith("Aucune action détenue en direct") for c in constats) and any(c["titre"].startswith("Cryptoactifs") and c["niveau"] == "ok" for c in constats)
