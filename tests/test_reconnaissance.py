"""
Reconnaissance d'un titre (src/reconnaissance.py) : ISIN, tickers, symboles seuls, noms, cryptoactifs, sans Internet.
Deux règles : le bon titre quand rien n'est douteux, une question avec les titres possibles dans tous les autres cas.
"""

import numpy as np
import pandas as pd
import pytest

from src import analyse, annuaire, base_titres, cryptos, devises, import_fichier, lecture_pdf, mouvements, places, reconnaissance


def lire(saisie, nom="", devise="", **autres):
    return reconnaissance.reconnaitre(saisie, nom, devise, chercher=autres.pop("chercher", lambda requete: []), **autres)


def verifier(saisie, attendu, nom="", devise="", **autres):
    r = lire(saisie, nom, devise, **autres)
    assert r["statut"] in ("tel quel", "converti", "trouvé"), (saisie, nom, r)
    assert r["ticker"] == attendu, (saisie, nom, r)


def verifier_choix(saisie, possibles, nom="", devise="", **autres):
    """Le titre n'est pas deviné : tous les possibles sont proposés, le premier d'entre eux en tête."""
    r = lire(saisie, nom, devise, **autres)
    assert r["statut"] == "à vérifier", (saisie, nom, r)
    proposes = [c["ticker"] for c in r["choix"]]
    assert proposes[0] == possibles[0] and set(possibles) <= set(proposes), (saisie, proposes)
    return r


# ----------------------------------------------------------------------
# Codes ISIN et tickers, sur toutes les bourses
# ----------------------------------------------------------------------
@pytest.mark.parametrize("isin, ticker", [
    ("KR7005930003", "005930.KS"), ("US7960508882", "SMSN.IL"), ("KYG875721634", "0700.HK"), ("LU1778762911", "SPOT"), ("LU2598331598", "TEN.MI"), ("IE00BKVD2N49", "STX"),
    ("US01609W1027", "BABA"), ("US8740391003", "TSM"), ("US8923313071", "TM"), ("US9047677045", "UL"), ("GB00B03MLX29", "SHELL.AS"), ("CH0012032048", "ROP.SW"),
    ("SA14TG012N13", "2222.SR"), ("FR0011871128", "PSP5.PA"), ("FR0013412285", "PE500.PA"), ("XF000BTC0017", "BTC-EUR")])
def test_codes_isin_actions_certificats_et_fonds(isin, ticker):
    verifier(isin, ticker)


@pytest.mark.parametrize("ticker", ["005930.KS", "0700.HK", "2222.SR", "EMAAR.AE", "NBK.KW", "QNBK.QA", "OTP.BD", "FALABELLA.SN", "ECOPETROL.CL", "GGAL.BA", "NOKIA.HE", "FPH.NZ", "AAPL", "BRK-B", "SMSN.IL", "CS.PA"])
def test_tickers_du_monde_entier(ticker):
    verifier(ticker, ticker)


@pytest.mark.parametrize("ecrit, ticker", [
    ("BAC PRL", "BAC-PL"), ("BAC.PR.L", "BAC-PL"), ("REI.UN.TO", "REI-UN.TO"), ("REI.UN", "REI-UN.TO"), ("RCI.B.TO", "RCI-B.TO"), ("OXY.WS", "OXY-WT"), ("BRK.B", "BRK-B"), ("HEI.A", "HEI-A"),
    ("NOVO B", "NOVO-B.CO"), ("VOLV B", "VOLV-B.ST"), ("MC FP Equity", "MC.PA"), ("EPA:MC", "MC.PA"), ("LVMH.PA", "MC.PA"), ("700 HK Equity", "0700.HK"), ("700", "0700.HK"), ("5930", "005930.KS"),
    ("005930 KS Equity", "005930.KS"), ("Samsung Electronics (005930 KRX)", "005930.KS"), ("2222 AB Equity", "2222.SR"), ("SAP SE", "SAP.DE"), ("AIRBUS SE", "AIR.PA"), ("VIVENDI SE", "VIV.PA"), ("035720.KQ", "035720.KS")])
def test_ecritures_des_courtiers(ecrit, ticker):
    verifier(ecrit, ticker)


@pytest.mark.parametrize("ancien, actuel", [("FP.PA", "TTE.PA"), ("ROG.SW", "ROP.SW"), ("FDJ.PA", "FDJU.PA"), ("KORI.PA", "CLARI.PA"), ("POM.PA", "OPM.PA"), ("DSM.AS", "DSFIR.AS"), ("SQ", "XYZ"), ("UTX", "RTX")])
def test_symboles_remplaces(ancien, actuel):
    verifier(ancien, actuel)


# ----------------------------------------------------------------------
# Noms de sociétés et de fonds
# ----------------------------------------------------------------------
@pytest.mark.parametrize("nom, ticker", [
    ("SAMSUNG ELECTRONICS", "005930.KS"), ("L'Oréal", "OR.PA"), ("LOREAL", "OR.PA"), ("Société Générale", "GLE.PA"), ("LVMH", "MC.PA"), ("MICHELIN", "ML.PA"), ("ams AG", "AMS.VI"), ("NVE Corporation", "NVEC"),
    ("MUENCHENER RUECKVERS", "MUV2.DE"), ("AHOLD DELHAIZE", "AD.AS"), ("SPOTIFY", "SPOT"), ("TENARIS", "TEN.MI"), ("COUNTRY GARDEN SERVICE", "6098.HK"), ("PLASTIC OMNIUM", "OPM.PA"), ("KORIAN", "CLARI.PA"),
    ("EUROTUNNEL", "GET.PA"), ("PHILIPS", "PHIA.AS"), ("SANTANDER", "SAN.MC"), ("INFINEON TECHNOLOGIES AG", "IFX.DE"), ("BERKSHIRE HATHAWAY INC-CL A", "BRK-A"), ("GOOGLE INC CLASS C", "GOOG"),
    ("AMUNDI PEA S&P 500 ESG", "PE500.PA"), ("BNPP S&P500EUR ETF", "ESE.PA"), ("MERCK & CO INC", "MRK"), ("TOYOTA MOTOR CORP ADR", "TM"),
    ("SCOR SE", "SCR.PA"), ("SAP SE", "SAP.DE"), ("DSV AS", "DSV.CO"), ("GTT SA", "GTT.PA")])                          # forme juridique, pas un code de bourse
def test_noms_sans_ambiguite(nom, ticker):
    verifier(nom, ticker)


@pytest.mark.parametrize("nom, possibles", [
    ("MERCK", ["MRK", "MRK.DE"]), ("HENKEL AG CO KGAA", ["HEN.DE", "HEN3.DE"]), ("TOYOTA MOTOR", ["7203.T", "TM"]), ("TSMC", ["TSM", "2330.TW"]), ("BYD", ["1211.HK", "002594.SZ"]), ("PEUGEOT", ["STLAP.PA", "PEUG.PA"]),
    ("BERKSHIRE HATHAWAY", ["BRK-B", "BRK-A"]), ("Samsung", ["005930.KS", "005935.KS"]), ("ISHARES CORE MSCI WORLD UCITS ETF", ["IWDA.AS"]), ("AM.PEA SP500 UC.ETF FCP", ["PSP5.PA", "PE500.PA"]),
    ("VANGUARD FTSE EMERGING", ["VFEA.DE", "VFEM.DE", "VWO"]), ("ALCATEL LUCENT", ["NOKIA.HE"]), ("SEEK", ["SEEK", "SEK.AX"])])
def test_noms_partages_rien_n_est_devine(nom, possibles):
    verifier_choix(nom, possibles)


@pytest.mark.parametrize("symbole, possibles", [("AC", ["AC.PA", "AC.TO"]), ("MC", ["MC.PA", "MC"]), ("AI", ["AI.PA", "AI"]), ("BP", ["BP", "BP.L"]), ("SAN", ["SAN.PA", "SAN.MC"]), ("BTC", ["BTC-EUR"]), ("LG", ["003550.KS"])])
def test_symboles_partages_rien_n_est_devine(symbole, possibles):
    verifier_choix(symbole, possibles)


def test_fonds_en_dollars_ou_en_euros():
    """« iShares $ High Yield » et « iShares € High Yield » sont deux fonds ; sans la monnaie, les deux sont proposés."""
    def proposes(nom, devise=""):
        r = lire(nom, "", devise)
        return [c["ticker"] for c in r["choix"]] or [r["ticker"]]
    assert "AYE2.DE" not in proposes("iShares $ High Yield Corp Bond ESG SRI UCITS ETF") and proposes("iShares € High Yield Corp Bond ESG SRI UCITS ETF")[0] == "AYE2.DE"
    assert proposes("Invesco BulletShares 2028 USD Corporate Bond UCITS ETF - Dist") == ["BS28.DE"] and proposes("Invesco BulletShares 2028 EUR Corporate Bond UCITS ETF - Acc") == ["BSE8.DE"]
    assert {"VEAI.DE", "VUYD.DE"} <= set(proposes("Vanguard High Yield Corporate Bond UCITS ETF"))
    assert proposes("ISHS EUR HY CORP BD UCITS ETF")[0] == "EUNW.DE"                                   # abréviations d'une banque


def test_un_fonds_ucits_n_est_jamais_son_cousin_de_new_york():
    verifier("Vanguard S&P 500 ETF", "VOO", devise="USD")
    assert "VOO" not in [c["ticker"] for c in lire("VANGUARD S&P 500 UCITS ETF", "", "USD")["choix"]]
    verifier_choix("ARK Innovation ETF", ["ARXK.DE", "ARKK"])                                           # le même nom à New York, mot pour mot
    verifier_choix("Vanguard S&P 500 ETF", ["VUSA.AS", "VOO"])


def test_un_choix_dit_la_bourse_et_la_devise():
    r = verifier_choix("AC", ["AC.PA", "AC.TO"])
    canada = next(c for c in r["choix"] if c["ticker"] == "AC.TO")
    assert (canada["nom"], canada["pays"], canada["devise"], canada["radie"]) == ("Air Canada", "Canada", "CAD", False)


# ----------------------------------------------------------------------
# Ce que le fichier écrit à côté : libellé, devise, bourse, prix
# ----------------------------------------------------------------------
@pytest.mark.parametrize("code, nom, devise, ticker", [
    ("AC", "AIR CANADA", "", "AC.TO"), ("AC", "", "CAD", "AC.TO"), ("AC", "ACCORHOTELS", "", "AC.PA"), ("SAN", "SANTANDER", "EUR", "SAN.MC"), ("SAN", "SANOFI", "", "SAN.PA"), ("987654", "ACCOR", "", "AC.PA"),
    ("BP", "BP PLC", "GBX", "BP.L"), ("SHOPIFY", "", "USD", "SHOP"), ("SHOPIFY", "", "CAD", "SHOP.TO"), ("CA82509L1076", "SHOPIFY INC", "USD", "SHOP"), ("GB00BP6MXD84", "SHELL PLC", "EUR", "SHELL.AS"),
    ("GB00BP6MXD84", "SHELL PLC", "GBP", "SHEL.L"), ("US0378331005", "APPLE", "EUR", "AAPL"), ("IE00B4L5Y983", "", "USD", "IWDA.L")])
def test_le_libelle_et_la_devise_departagent(code, nom, devise, ticker):
    verifier(code, ticker, nom, devise)


def test_un_code_et_un_libelle_qui_se_contredisent():
    verifier_choix("TSLA", ["TSLA", "PLTR"], "PALANTIR TECHNOLOGIES")


@pytest.mark.parametrize("libelle", ["Vente", "Achat au comptant", "ACTIONS", "Action", "Stock", "Bourse", "Euronext Paris", "Santé", "Technology", "NASDAQ", "Cash", "Client", "-", "N/A"])
def test_un_mot_du_releve_n_est_pas_un_nom_de_societe(libelle):
    """Une colonne « Type » ou « Secteur » prise pour le libellé ne doit pas changer Tesla en Vente-Unique."""
    verifier("TSLA", "TSLA", libelle)
    assert " " in libelle or lire(libelle)["statut"] in ("à vérifier", "introuvable")


def test_la_bourse_ecrite_dans_le_fichier_departage():
    verifier("SAN", "SAN.MC", place=".MC")
    verifier("AMUNDI CAC 40 UCITS ETF ACC", "CACC.PA", place=".PA")


def test_les_prix_departagent_les_homonymes():
    """« AC » à 18,4 : Air Canada (18 CAD ce jour-là), pas Accor (45 €)."""
    jours = pd.bdate_range("2026-02-02", "2026-03-10")
    marche = lambda tickers, debut: ({tk: (places.devise(tk), 1.0) for tk in tickers}, pd.DataFrame({tk: {"AC.PA": 45.0, "AC.TO": 18.5}.get(tk, 7.0) for tk in tickers} | {"EURCAD=X": 1.6, "EURUSD=X": 1.1, "EURMXN=X": 20.0}, index=jours))
    csv = "Date;Sens;Code;Quantité;Cours\n21/02/2026;Achat;AC;30;18,4\n02/03/2026;Vente;AC;10;18,6\n"
    r = import_fichier.importer_automatiquement(csv.encode(), chercher=lambda q: [], marche=lambda t: ({}, None), marche_des_choix=marche)
    assert r["sur"] and set(r["transactions"]["ticker"]) == {"AC.TO"}
    r = import_fichier.importer_automatiquement(csv.encode(), chercher=lambda q: [], marche=lambda t: ({}, None), marche_des_choix=lambda *a: ({}, None))
    assert not r["sur"] and r["raison"] == import_fichier.TITRES_A_CHOISIR + "AC"


def test_un_symbole_pour_deux_societes_dans_le_meme_fichier():
    csv = ("Date;Sens;Code;Libellé;Devise;Quantité;Cours\n12/01/2026;Achat;SAN;SANOFI;EUR;10;82,5\n15/01/2026;Achat;SAN;BANCO SANTANDER;EUR;200;4,1\n"
           "21/02/2026;Achat;AI;AIR LIQUIDE;EUR;3;170\n26/02/2026;Dividende;AI;Dividende AIR LIQUIDE;EUR;3;3,3\n")
    r = import_fichier.importer_automatiquement(csv.encode(), chercher=lambda q: [], marche=lambda t: ({}, None), marche_des_choix=lambda *a: ({}, None))
    assert r["sur"], r["raison"]
    assert list(r["transactions"]["ticker"]) == ["SAN.PA", "SAN.MC", "AI.PA", "AI.PA"]


# ----------------------------------------------------------------------
# Recherche en ligne, et mémoire des choix
# ----------------------------------------------------------------------
def test_titre_inconnu_trouve_en_ligne_puis_retenu():
    appels = []

    def yahoo(requete):
        appels.append(requete)
        return [{"symbol": "ZZTOP.PA", "longname": "Zzt Nouvelle Société", "quoteType": "EQUITY"}]
    verifier("FR0099999991", "ZZTOP.PA", chercher=yahoo)
    verifier("FR0099999991", "ZZTOP.PA", chercher=yahoo)
    assert len(appels) == 1                                                       # la deuxième fois, sans Internet


def test_un_choix_n_est_demande_qu_une_fois():
    verifier_choix("AC", ["AC.PA", "AC.TO"])
    reconnaissance.retenir("AC", "AC.TO", "Air Canada", "AIR CANADA", "CAD")
    verifier("AC", "AC.TO")
    verifier("AC", "AC.PA", "ACCOR SA", "EUR")                                    # mais un fichier qui dit autre chose l'emporte
    proposes = [c["ticker"] for c in reconnaissance.proposer("AC")]
    assert proposes[0] == "AC.TO" and "AC.PA" in proposes                         # et la recherche montre toujours les autres titres


def test_un_choix_vaut_pour_le_meme_code_et_le_meme_libelle():
    """Le fichier appelle un fonds à sa façon : le choix est retenu, même si les deux noms n'ont rien en commun."""
    reconnaissance.retenir("FND1", "CW8.PA", "Amundi MSCI World", "GESTION PILOTEE DYNAMIQUE", "EUR")
    verifier("FND1", "CW8.PA", "GESTION PILOTEE DYNAMIQUE", "EUR")
    assert lire("FND1", "ACCOR SA", "EUR")["ticker"] == "AC.PA"


# ----------------------------------------------------------------------
# Tables écrites à la main : aucune entrée ne mène dans le vide
# ----------------------------------------------------------------------
def test_tables_de_remplacement_coherentes():
    for table in (reconnaissance.RENOMMES, reconnaissance.ISIN_REMPLACES, reconnaissance.SURNOMS):
        assert not [(k, v) for k, v in table.items() if not reconnaissance.existe(v)]
    assert not [v for l in reconnaissance.SUCCESSEURS.values() for v in l if not reconnaissance.existe(v)]
    for table in (reconnaissance.SURNOMS, reconnaissance.SUCCESSEURS):
        assert not [k for k in table if annuaire._cle_nom(k) != k]                # la clé est le nom comparable, sinon elle ne sert jamais
    assert all(import_fichier.isin_valide(isin) for isin in reconnaissance.ISIN_REMPLACES)


def test_titres_du_projet_reconnus_par_isin_et_par_ticker():
    for isin, (ticker, _) in {**base_titres.ISIN_ETF, **base_titres.ISIN_ACTIONS}.items():
        verifier(isin, ticker)
        verifier(ticker, ticker)


# ----------------------------------------------------------------------
# Bourses et cryptoactifs
# ----------------------------------------------------------------------
@pytest.mark.parametrize("ticker, devise, pays", [("2222.SR", "SAR", "Arabie saoudite"), ("NBK.KW", "KWF", "Koweït"), ("OTP.BD", "HUF", "Hongrie"), ("FALABELLA.SN", "CLP", "Chili"), ("BVB.RO", "RON", "Roumanie"), ("GGAL.BA", "ARS", "Argentine")])
def test_devise_des_nouvelles_bourses(ticker, devise, pays):
    assert places.devise(ticker) == devise and places.pays(ticker) == pays


def test_le_koweit_cote_en_milliemes_de_dinar():
    assert devises.normaliser("KWF") == ("KWD", 0.001)


@pytest.mark.parametrize("ecrit, ticker", [("Bitcoin", "BTC-EUR"), ("BTC/EUR", "BTC-EUR"), ("ETH-USD", "ETH-USD"), ("XBTEUR", "BTC-EUR"), ("Ethereum (ETH)", "ETH-EUR"), ("UNI-EUR", "UNI7083-EUR"), ("Solana", "SOL-EUR")])
def test_cryptoactifs(ecrit, ticker):
    r = lire(ecrit)
    assert ticker in [r["ticker"], *(c["ticker"] for c in r["choix"])] and cryptos.est_une_crypto(ticker)


def test_classe_et_pays_d_un_cryptoactif():
    from src.classement import classer
    c = classer("BTC-EUR", "Bitcoin", {})
    assert c["classe"] == cryptos.CLASSE


def _marche_avec_week_ends(monkeypatch, jours):
    """Cours inventés : l'action et l'indice du lundi au vendredi, le bitcoin tous les jours."""
    rng = np.random.default_rng(3)
    P = pd.DataFrame({t: 100 * np.exp(np.cumsum(rng.normal(0, vol, len(jours)))) for t, vol in (("MC.PA", 0.01), ("CW8.PA", 0.01), ("BTC-EUR", 0.03))}, index=jours)
    P.loc[jours.dayofweek >= 5, ["MC.PA", "CW8.PA"]] = np.nan
    connus = lambda tickers: [x for x in tickers if x in P.columns]
    monkeypatch.setattr(analyse, "obtenir_historique", lambda tickers, debut, chemin_cache=None: (P.loc[P.index >= pd.Timestamp(debut), connus(tickers)].dropna(how="all"), "cache local (test)"))
    monkeypatch.setattr(analyse, "obtenir_cours", lambda tickers: ({x: float(P[x].dropna().iloc[-1]) for x in connus(tickers)}, "cache local (test)"))
    monkeypatch.setattr(analyse, "detecter_devises", lambda tickers: {x: ("EUR", 1.0) for x in tickers})
    return P


def test_les_week_ends_du_bitcoin_ne_faussent_pas_la_volatilite(monkeypatch, tmp_path):
    """Le bitcoin cote 365 jours par an, la volatilité est annualisée sur 252 : un euro de bitcoin baissait celle de tout le portefeuille de 16 %."""
    P = _marche_avec_week_ends(monkeypatch, pd.date_range("2024-01-01", "2026-12-27", freq="D"))

    def analyser(*lignes):
        fichier = tmp_path / "t.csv"
        fichier.write_text("date,ticker,nom,type,quantite,prix,frais\n" + "\n".join(lignes), encoding="utf-8")
        return analyse.analyse_complete(fichier)
    seule = analyser("2024-01-02,MC.PA,LVMH,ACHAT,10,100,0")
    avec = analyser("2024-01-02,MC.PA,LVMH,ACHAT,10,100,0", "2024-01-02,BTC-EUR,Bitcoin,ACHAT,0.01,100,0")
    assert avec["indicateurs"]["volatilite"] == pytest.approx(seule["indicateurs"]["volatilite"], rel=0.02)
    assert avec["historique"].index[-1] == pd.Timestamp("2026-12-27")                                         # dimanche : le dernier cours connu reste affiché
    assert avec["historique"]["valeur"].iloc[-1] == pytest.approx(avec["resume"]["valeur_actuelle"])
    samedi = analyser("2026-12-26,BTC-EUR,Bitcoin,ACHAT,0.00012345,100,0")                                    # acheté hier, un samedi : l'indice n'a pas encore coté
    assert samedi["resume"]["valeur_actuelle"] == pytest.approx(0.00012345 * P["BTC-EUR"].iloc[-1])


def test_un_achat_de_bitcoin_le_samedi_est_normal():
    def points(ticker, jour):
        return lecture_pdf.controles(None, pd.DataFrame([{"date": jour, "type": "ACHAT", "ticker": ticker, "quantite": 1.0, "prix": 100.0, "frais": 0.0}]))
    assert points("BTC-EUR", "2026-12-26") == [] and points("2222.SR", "2026-12-27") == []                      # Riyad ouvre le dimanche
    assert len(points("MC.PA", "2026-12-26")) == 1 and len(points("2222.SR", "2026-12-26")) == 1


def test_un_prix_minuscule_reste_lisible():
    """Une action de Jakarta à 0,003 € ou 0,00012345 bitcoin : jamais « 0,00 € » ni « 0,0001 titre »."""
    from src import composants
    from src.interface import decimales_prix
    assert [decimales_prix(x) for x in (1234.5, 25.3, 0, 0.55, 0.0031, 8.5e-6)] == [2, 2, 2, 3, 5, 8]
    p = pd.DataFrame({"nom": ["Bitcoin", "GoTo"], "quantite": [0.00012345, 5000.0], "pru": [90000.0, 0.0034], "cours": [80000.0, 0.0031], "valeur": [9.88, 15.5], "pv_latente": [-1.2, -1.5], "pv_latente_pct": [-11.0, -9.0],
                      "poids_pct": [39.0, 61.0], "montant_investi": [11.1, 17.0], "classe": ["Cryptoactifs", "Actions"], "pays": ["", "Indonésie"], "region": ["Monde", "Asie"], "secteur": ["Cryptoactifs", "Technologie"],
                      "devise": ["EUR", "IDR"], "pv_realisee": 0.0, "dividendes": 0.0, "frais_totaux": 0.0}, index=["BTC-EUR", "GOTO.JK"])
    lignes, _ = composants.lignes_positions(p, pd.DataFrame({"BTC-EUR": [80000.0], "GOTO.JK": [0.0031]}, index=pd.to_datetime(["2026-12-24"])))
    par_ticker = {x["ticker"]: x for x in lignes}
    assert par_ticker["GOTO.JK"]["cours"] == 0.0031 and "0,00012345" in par_ticker["BTC-EUR"]["quantite"]
    from src import rapport
    assert [rapport.quantite(x) for x in (12_500_000.0, 2500.0, 10.5, 0.00012345)] == ["12\xa0500\xa0000", "2\xa0500", "10,5", "0,00012345"]      # jamais « 1.25e+07 »


# ----------------------------------------------------------------------
# Même titre sur deux bourses : une seule ligne
# ----------------------------------------------------------------------
def test_deux_cotations_d_un_meme_titre_sont_reunies():
    assert reconnaissance.cotations_a_reunir(["SHOP", "MC.PA", "SHOP.TO", "AAPL"]) == {"SHOP": "SHOP.TO"}
    assert reconnaissance.cotations_a_reunir(["TM", "7203.T", "INCONNU.PA", "FNDX"]) == {}                 # un certificat n'est pas l'action
    t = pd.DataFrame({"date": pd.to_datetime(["2026-01-05", "2026-01-06"]), "type": ["ACHAT", "DIVIDENDE"], "ticker": ["SHOP", "SHOP"], "nom": "Shopify", "quantite": [10.0, 0.0], "prix": [110.0, 11.0], "frais": [2.0, 1.1]})
    taux = pd.DataFrame({"USD": 1.1, "CAD": 1.65}, index=pd.bdate_range("2026-01-01", "2026-01-10"))
    r = devises.ramener_a_une_cotation(t, {"SHOP": "SHOP.TO"}, {"SHOP": ("USD", 1.0), "SHOP.TO": ("CAD", 1.0)}, taux)
    assert list(r["ticker"]) == ["SHOP.TO"] * 2
    assert r["prix"].tolist() == pytest.approx([165.0, 16.5]) and r["frais"].tolist() == pytest.approx([2.0, 1.65])                # 110 $ = 100 € = 165 dollars canadiens


def test_ajout_sur_un_titre_deja_detenu_sous_un_autre_ticker():
    def operations(*lignes):
        return pd.DataFrame(lignes, columns=mouvements.COLONNES)
    existant = operations(["2026-01-05", "ACHAT", "SHOP.TO", "Shopify", 10, 165.0, 1])
    preparees, alertes = mouvements.preparer(existant, operations(["2026-01-05", "ACHAT", "SHOP", "Shopify", 10, 110.0, 1], ["2026-03-05", "VENTE", "SHOP", "Shopify", 4, 120.0, 1]))
    assert list(preparees["inclure"]) == [False, True] and alertes == []             # l'achat est déjà là ; la vente porte sur des titres détenus
    _, alertes = mouvements.preparer(existant, operations(["2026-03-05", "VENTE", "SHOP", "Shopify", 40, 120.0, 1]))
    assert alertes and alertes[0]["bloquant"]


# ----------------------------------------------------------------------
# À l'écran
# ----------------------------------------------------------------------
def _recherche_vide():
    from src import vues_mouvements
    vues_mouvements._trouver_titre()


def test_recherche_sans_resultat():
    """Un nom que rien ne connaît donne un message, pas une erreur."""
    from streamlit.testing.v1 import AppTest
    ecran = AppTest.from_function(_recherche_vide, default_timeout=60).run()
    ecran.text_input(key="recherche_titre_saisie").input("zzqqxxyyzz").run()
    assert not ecran.exception and "zzqqxxyyzz" in ecran.caption[0].value


def test_un_nom_tape_dans_la_liste():
    from src import vues_titres
    assert vues_titres._titre_tape("banco santander") == (("SAN.MC", "Banco Santander, S.A."), "Banco Santander, S.A. (SAN.MC, Madrid, EUR)")
    titre, message = vues_titres._titre_tape("ac")
    assert titre is None and "Accor SA (AC.PA, Paris, EUR)" in message


def _un_titre():
    import streamlit as st

    from src import reconnaissance, vues_titres
    r = reconnaissance.reconnaitre("AC", chercher=lambda requete: [])
    st.write(r["statut"])
    if r["statut"] == "à vérifier":
        choisi = vues_titres.choisir("AC", r["choix"], "essai")
        if choisi:
            st.session_state["choisi"] = choisi


def test_ecran_choisir_un_titre():
    from streamlit.testing.v1 import AppTest
    ecran = AppTest.from_function(_un_titre, default_timeout=60).run()
    assert not ecran.exception and "Accor" in ecran.button(key="choix_essai_0").label
    ecran.text_input(key="autre_essai").input("air liquide").run()                  # aucun ne convient : on cherche
    ecran.button(key="choix_essai_autre_0").click().run()
    assert ecran.session_state["choisi"] == ("AI.PA", "Air Liquide")
    assert ecran.run().markdown[0].value == "trouvé"                               # la question n'est posée qu'une fois


def _plusieurs_titres():
    import streamlit as st

    from src import reconnaissance, vues_titres
    titres = [{"code": code, "nom": "", "devise": "", "choix": reconnaissance.reconnaitre(code, chercher=lambda requete: [], memoire=False)["choix"]} for code in ("AC", "SAN")]
    reponses = vues_titres.choisir_plusieurs(titres, "essai")
    if reponses:
        st.session_state["reponses"] = reponses


def test_ecran_plusieurs_titres():
    from streamlit.testing.v1 import AppTest
    ecran = AppTest.from_function(_plusieurs_titres, default_timeout=60).run()
    assert not ecran.exception
    liste = ecran.selectbox(key="liste_essai_1")
    liste.set_value(next(o for o in liste.options if "SAN.MC" in o)).run()
    ecran.button(key="valider_essai").click().run()
    assert ecran.session_state["reponses"] == {"AC": ("AC.PA", "Accor SA"), "SAN": ("SAN.MC", "Banco Santander, S.A.")}


def _fichier_a_preciser():
    import streamlit as st

    from src import import_fichier, vues_titres
    brut = "Date;Sens;Code;Quantité;Cours\n21/02/2026;Achat;AC;30;18,4\n22/02/2026;Achat;ZZTRUC;3;612\n".encode()

    @st.cache_data
    def importer(brut):
        return import_fichier.importer_automatiquement(brut, chercher=lambda q: [], marche=lambda t: ({}, None), marche_des_choix=lambda *a: ({}, None))
    lecture = importer(brut)
    if lecture["sur"]:
        st.write(" ".join(lecture["transactions"]["ticker"]))
    else:
        vues_titres.preciser(lecture, brut, "courtier.csv", importer, "essai")


def test_ecran_un_fichier_dont_seuls_les_titres_sont_a_preciser():
    """Pas d'assistant complet, pas de message d'erreur : une liste par titre, puis le fichier est lu."""
    from streamlit.testing.v1 import AppTest
    ecran = AppTest.from_function(_fichier_a_preciser, default_timeout=60).run()
    assert not ecran.exception and [s.label.split()[0] for s in ecran.selectbox] == ["AC", "ZZTRUC"]
    assert "30 à 18,40 le 21/02/2026" in ecran.selectbox[0].label
    liste = ecran.selectbox[0]
    liste.set_value(next(o for o in liste.options if "AC.TO" in o)).run()
    ecran.button(key="valider_essai").click().run()
    assert not ecran.exception and ecran.markdown[-1].value.startswith("AC.TO ") and ecran.markdown[-1].value.endswith(".NC")          # l'inconnu : suivi sans cotation
