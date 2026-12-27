"""
Relevés de compte : un seul document mêle achats, ventes, dividendes, versements, retraits et frais.
DEGIRO (PDF, CSV), Trade Republic (PDF), coupons et taxe sur les transactions financières. Documents FICTIFS.
"""

import pandas as pd
import pytest

from src import import_fichier as imp
from src import lecture_pdf, releves_courtiers

DEGIRO = """Nom d'utilisateur: ****001
Relevé de compte du 01-09-2026 au 30-09-2026
Date Heure Date de Produit Code ISIN Description FX Mouvements Solde
29-09-2026 07:12 28-09-2026 Virement vers votre Compte Espèces à la flatexDEGIRO EUR 31,20
Bank: 20,10 EUR
29-09-2026 06:30 28-09-2026 Operation de change - Crédit EUR 20,10 EUR 31,20
29-09-2026 06:30 28-09-2026 Opération de change - Débit 11,2000 SEK -225,12 SEK 0,00
28-09-2026 07:10 25-09-2026 BOLIDEN AB SE0020050417 Dividende SEK 321,60 SEK 225,12
28-09-2026 07:10 25-09-2026 BOLIDEN AB SE0020050417 Impôts sur dividende SEK -96,48 SEK -96,48
17-09-2026 15:31 17-09-2026 CATERPILLAR INC US1491231015 Operation de change - Crédit EUR 1 000,00 EUR 1 009,10
17-09-2026 15:31 17-09-2026 CATERPILLAR INC US1491231015 Opération de change - Débit 1,2000 USD -1 200,00 USD 0,00
17-09-2026 15:31 17-09-2026 CATERPILLAR INC US1491231015 Frais DEGIRO de courtage et/ou de parties tierces EUR -2,00 EUR 9,10
17-09-2026 15:31 17-09-2026 CATERPILLAR INC US1491231015 Vente 2 Caterpillar Inc@600 USD (US1491231015) USD 1 200,00 USD 1 200,00
10-09-2026 09:05 10-09-2026 SCOR SE FR0010411983 Frais DEGIRO de courtage et/ou de parties tierces EUR -2,00 EUR 11,10
10-09-2026 09:05 10-09-2026 SCOR SE FR0010411983 Taxe sur les Transactions Financières (TTF) EUR -4,00 EUR 13,10
10-09-2026 09:05 10-09-2026 SCOR SE FR0010411983 Achat 30 Scor SE@33,30 EUR (FR0010411983) EUR -999,00 EUR 17,10
flatexDEGIRO Bank Dutch Branch, qui opère sous le nom de DEGIRO, est la succursale néerlandaise de flatexDEGIRO Bank SE. www.degiro.fr
Page 1 / 2
Date Heure Date de Produit Code ISIN Description FX Mouvements Solde
05-09-2026 10:00 05-09-2026 VANECK URANIUM AND IE000M7V94E1 Achat 1 000 VanEck Uranium and Nuclear Technologies UCITS EUR -4 243,50 EUR 1 016,10
ETF@4,2435 EUR (IE000M7V94E1)
04-09-2026 08:00 31-08-2026 Frais de connexion aux places boursières 2026 (London EUR -2,50 EUR 5 259,60
Stock Exchange (LSE) - LSE)
03-09-2026 14:50 03-09-2026 Degiro Cash Sweep Transfer EUR 320,50 EUR 5 262,10
02-09-2026 14:50 02-09-2026 Dépôt flatex EUR 5 250,00 EUR 5 262,10
"""


def _lu(texte):
    grille, source = imp.grille_depuis_textes([texte])
    assert source == "pdf_releve"
    return [dict(zip(grille[0], ligne)) for ligne in grille[1:]]


def test_releve_degiro_chaque_mouvement_a_sa_nature():
    lignes = _lu(DEGIRO)
    assert [(l["Date"], l["Sens"], l["ISIN"]) for l in lignes] == [
        ("02/09/2026", "VERSEMENT", ""), ("04/09/2026", "FRAIS", ""), ("05/09/2026", "ACHAT", "IE000M7V94E1"),
        ("10/09/2026", "ACHAT", "FR0010411983"), ("17/09/2026", "VENTE", "US1491231015"), ("28/09/2026", "DIVIDENDE", "SE0020050417")]
    versement, connexion, vaneck, scor, caterpillar, boliden = lignes
    # le mouvement, jamais le solde écrit juste à côté
    assert float(versement["Montant"]) == 5250.0 and float(connexion["Montant"]) == 2.5
    # quantité à espace (« 1 000 ») et cours replié sur la ligne suivante : 1 000 × 4,2435 = 4 243,50
    assert float(vaneck["Quantité"]) == 1000 and float(vaneck["Cours"]) == pytest.approx(4.2435)
    assert float(scor["Frais"]) == pytest.approx(6.0)                    # courtage et taxe sur les transactions financières


def test_releve_degiro_montants_en_devise_au_taux_applique():
    lignes = {l["Sens"]: l for l in _lu(DEGIRO)}
    vente, dividende = lignes["VENTE"], lignes["DIVIDENDE"]
    # 2 × 600 $ = 1 200 $, que DEGIRO a changés en 1 000 €
    assert vente["Devise"] == "EUR" and float(vente["Montant"]) == pytest.approx(1000.0) and float(vente["Cours"]) == pytest.approx(500.0)
    # 321,60 − 96,48 = 225,12 SEK, à 11,2 (et non 112 000) : 20,10 € reçus
    assert dividende["Devise"] == "EUR"
    assert float(dividende["Montant"]) - float(dividende["Frais"]) == pytest.approx(20.10)
    assert releves_courtiers.RELEVE["courtier"] == "DEGIRO"
    assert releves_courtiers.RELEVE["ignorees"] == {"virement interne ou fonds monétaire": 2, "opération de change": 4}


def test_releve_degiro_nature_inconnue_a_relire():
    texte = DEGIRO.replace("Dépôt flatex EUR", "BOLIDEN AB SE0020050417 Événement inattendu EUR")
    with pytest.raises(imp.PdfNonReconnu):
        imp.grille_depuis_textes([texte])
    douteuses = [o for o in lecture_pdf.lire_document([texte]) if not o["sur"]]
    assert len(douteuses) == 1 and douteuses[0]["doutes"] == ["sens"] and douteuses[0]["montant"] == 5250.0


COMPTE_CSV = """Date,Heure,Date de,Produit,Code ISIN,Description,FX,Mouvements,,Solde,,ID Ordre
28-09-2026,07:10,25-09-2026,LVMH,FR0000121014,Dividende,,EUR,"13,00",EUR,"109,75",
28-09-2026,07:10,25-09-2026,LVMH,FR0000121014,Impôts sur dividende,,EUR,"-3,25",EUR,"96,75",
10-09-2026,09:05,10-09-2026,LVMH,FR0000121014,Frais DEGIRO de courtage et/ou de parties tierces,,EUR,"-2,00",EUR,"100,00",11111111-2222
,,,,,,,,,,,-3333
10-09-2026,09:05,10-09-2026,LVMH,FR0000121014,"Achat 2 LVMH@612,3 EUR (FR0000121014)",,EUR,"-1224,60",EUR,"102,00",11111111-2222
02-09-2026,14:50,02-09-2026,,,Dépôt flatex,,CHF,"1250,00",CHF,"1326,60",
"""


def _chercher(requete):
    return [{"symbol": "MC.PA", "longname": "LVMH Moët Hennessy Louis Vuitton", "quoteType": "EQUITY"}] if "FR0000121014" in str(requete) else []


def test_compte_degiro_en_csv_jusqu_aux_transactions():
    taux = pd.DataFrame({"EURCHF=X": [0.95]}, index=[pd.Timestamp("2026-08-28")])
    r = imp.importer_automatiquement(COMPTE_CSV.encode("utf-8"), chercher=_chercher, marche=lambda t: ({}, taux))
    assert r["sur"], r["raison"]
    t = r["transactions"].set_index("type")
    assert t.loc["ACHAT", ["quantite", "prix", "frais"]].tolist() == [2, 612.3, 2]
    assert t.loc["DIVIDENDE", ["prix", "frais"]].tolist() == [13, 3.25]          # brut et retenue
    assert t.loc["VERSEMENT", "prix"] == pytest.approx(1250 / 0.95)              # francs suisses convertis au taux du jour
    assert r["resume"]["releve"]["courtier"] == "DEGIRO"


def test_versement_en_devise_sans_taux_rien_n_est_devine():
    r = imp.importer_automatiquement(COMPTE_CSV.encode("utf-8"), chercher=_chercher, marche=lambda t: ({}, None))
    assert not r["sur"] and "CHF" in r["raison"]


TRADE_REPUBLIC = """MARIE EXEMPLE DATE 01 août 2026 - 31 août 2026
1 RUE DE LA PAIX IBAN DE00000000000000000000
SYNTHÈSE DU RELEVÉ DE COMPTE
PRODUIT SOLDE DÉBUT DE PÉRIODE ENTRÉE D'ARGENT SORTIE D'ARGENT SOLDE FIN DE PÉRIODE
Compte titres 954,60 € 502,95 € 560,40 € 897,15 €
TRANSACTIONS
DATE TYPE DESCRIPTION ENTRÉE SORTIE D'ARGENT D'ARGENT SOLDE
01 août Paiement
2026 d'intérêts Your interest payment 1,30 € 955,90 €
01 août
2026 Virement Paiement accepté: DE00000000000000000001 à DE00000000000000000000 100,00 €
10
55,90 €
02 août Commerce Savings plan execution IE00BHZRQZ17 Franklin Templeton ICAV - Franklin FTSE India UCITS 10 2026 ETF, quantity: 1.155668 50,00 € 05,90 €
Page 1 2
Généré le 01 sept. 2026
Trade Republic Bank GmbH
DATE TYPE DESCRIPTION ENTRÉE SORTIE D'ARGENT D'ARGENT SOLDE
02 août
2026 Commerce Buy trade US22788C1053 CROWDSTRIKE HLD. DL-,0005, quantity: 1 198,46 € 807,44 €
03 août
2026 Commerce Savings plan execution NL0010273215 ASML HOLDING EO -,09, quantity: 0.415
Commerce 300,00 € 507,44 €
07 août
2026 Gains Cash Dividend for ISIN NL0010273215 1,65 € 509,09 €
20 août
2026 Commerce Sell trade US22788C1053 CROWDSTRIKE HLD. DL-,0005, quantity: 1 400,00 € 909,09 €
21 août
2026 Transaction par carte BOULANGERIE DU PORT 11,94 € 897,15 €
DÉCHARGE DE RESPONSABILITÉ
Trade Republic Bank GmbH
"""


def test_releve_trade_republic_prouve_par_le_solde():
    lignes = _lu(TRADE_REPUBLIC)
    assert [(l["Date"], l["Sens"], l["ISIN"], float(l["Montant"])) for l in lignes] == [
        ("31/07/2026", "SOLDE", "", 954.60),                              # l'argent déjà là : le solde calculé sera celui du relevé
        ("01/08/2026", "VERSEMENT", "", 1.30), ("01/08/2026", "VERSEMENT", "", 100.0), ("02/08/2026", "ACHAT", "IE00BHZRQZ17", 50.0),
        ("02/08/2026", "ACHAT", "US22788C1053", 198.46), ("03/08/2026", "ACHAT", "NL0010273215", 300.0), ("07/08/2026", "DIVIDENDE", "NL0010273215", 1.65),
        ("20/08/2026", "VENTE", "US22788C1053", 400.0), ("21/08/2026", "RETRAIT", "", 11.94)]
    # « quantity: 1 198,46 € » : un titre pour 198,46 €, et non 1 198,46 €
    assert [float(l["Quantité"]) for l in lignes if l["Sens"] in ("ACHAT", "VENTE")] == [1.155668, 1, 0.415, 1]
    assert "Franklin FTSE India UCITS" in lignes[3]["Libellé"] and "2026" not in lignes[3]["Libellé"]
    assert lignes[5]["Libellé"] == "ASML HOLDING EO -,09" and [l["Libellé"] for l in lignes if not l["ISIN"]] == \
        ["Solde au 31/07/2026", "Intérêts", "Virement reçu", "Carte : BOULANGERIE DU PORT"]


def test_solde_du_releve_retrouve_dans_le_portefeuille():
    """Solde de départ + mouvements = solde de fin écrit dans le relevé (897,15 €)."""
    from src.portfolio import cumul_especes
    lignes = _lu(TRADE_REPUBLIC)
    ops = pd.DataFrame([{"date": pd.to_datetime(l["Date"], dayfirst=True), "type": l["Sens"], "ticker": l["ISIN"] or "ESPECES", "frais": float(l["Frais"] or 0),
                         "quantite": float(l["Quantité"] or 0), "prix": float(l["Cours"]) if l["Cours"] else float(l["Montant"])} for l in lignes])
    assert cumul_especes(ops)["solde"].iloc[-1] == pytest.approx(897.15)


def test_releve_trade_republic_incomplet_a_relire():
    coupe = "\n".join(l for l in TRADE_REPUBLIC.split("\n") if "BOULANGERIE" not in l and "21 août" not in l)
    ops = releves_courtiers.lire(coupe)
    assert len(ops) > 5 and not any(o["sur"] for o in ops if o["sens"] != "SOLDE")         # la dernière ligne manque : le total ne tombe plus juste


def test_releve_trade_republic_sans_quantite():
    ops = releves_courtiers.lire(TRADE_REPUBLIC.replace(", quantity: 0.415", " 7734153320231016 KW"))
    a_completer = [o for o in ops if not o["sur"]]
    assert len(a_completer) == 1 and a_completer[0]["quantite"] is None and a_completer[0]["montant"] == 300.0


COUPONS = """COUPONS REMBOURSEMENTS : JUIN 2026
le 30/06/2026
DETAIL COUPONS
Date et/ou Commission
échéance Brut fiscal Crédit d'impôt Prélèvements Net fiscal T.T.C. Net client
coupon Quantité Nom de la valeur (code) EUR EUR EUR EUR EUR EUR
04/06/2026 73 METROPOLE TV (FR0000053225) 91,25 91,25 91,25
revenus d'actions et opc français ouvrant droit à
abattement
11/06/2026 1 200 NOS (PTZON0AM0006) 1 540,00 24,50 1 001,00 1 001,00
revenus d'actions étrangères et opc européens
TOTAL EUR 24,50 0,00 1 092,25 0,00 1 092,25
"""


def test_releve_de_coupons_un_dividende_par_ligne():
    lignes = _lu(COUPONS)
    assert [(l["ISIN"], float(l["Montant"]), float(l["Frais"] or 0)) for l in lignes] == [("FR0000053225", 91.25, 0), ("PTZON0AM0006", 1540.0, 539.0)]
    # une ligne effacée : la somme des nets n'est plus le total écrit
    assert not any(o["sur"] for o in releves_courtiers.lire(COUPONS.replace("04/06/2026 73 METROPOLE TV (FR0000053225) 91,25 91,25 91,25\n", "")))


def test_taxe_sur_les_transactions_financieres():
    avis = """AVIS RECAPITULATIF DE LA TAXE SUR LES
TRANSACTIONS FINANCIERES
¾ ORANGE (FR0000133308)
04-07-2026 Taxe Transaction Financière
Quantité compensée soumise à la TTF : 450
Montant global soumis à la TTF : 4 817,70 €
Taux de TTF : 0,40 %
19,27
Montant de la TTF:"""
    ligne, = _lu(avis)
    assert (ligne["Date"], ligne["Sens"], float(ligne["Montant"])) == ("04/07/2026", "FRAIS", 19.27) and ligne["Libellé"].endswith("ORANGE")


def test_taxe_ecrite_sous_l_achat_ajoutee_a_ses_frais():
    texte = """Avis d'Opération
Date Désignation Débit (€) Crédit (€)
05/08/2026 ACHAT COMPTANT FR0000120271 TOTALENERGIES SE 363,59
QUANTITE : +7
COURS : +51,8 BRUT : +362,60
COURTAGE : +0,99 TVA : +0,00
05/08/2026 TAXE TRANSACT FINANCIERES FR0000120271 TTF 1,45"""
    grille, _ = imp.grille_depuis_textes([texte])
    assert len(grille) == 2 and grille[1][1] == "ACHAT" and float(grille[1][7]) == pytest.approx(2.44)


def test_operations_relues_avec_un_versement():
    lignes = [{"date": "2026-08-01", "type": "VERSEMENT", "titre": "", "nom": "Virement reçu", "quantite": 0, "prix": 500.0, "frais": 0, "devise": "EUR"},
              {"date": "2026-08-02", "type": "ACHAT", "titre": "FR0000121014", "nom": "LVMH", "quantite": 0.5, "prix": 600.0, "frais": 1, "devise": "EUR"}]
    t, inconnus = imp.operations_relues(lignes, chercher=_chercher, marche=lambda x: ({}, None))
    assert not inconnus and list(t["ticker"]) == ["ESPECES", "MC.PA"] and list(t["prix"]) == [500.0, 600.0]
