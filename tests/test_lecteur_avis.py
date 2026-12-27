"""Lecture universelle des avis d'opéré (src/lecteur_avis.py) : documents FICTIFS, dans plusieurs langues et présentations.
Le lecteur ne connaît aucune banque : il reconnaît le vocabulaire et vérifie l'arithmétique."""

import pytest

from src import lecteur_avis

AVIS = {
    "français, étiquettes": ("""Banque Exemple
Avis d'opéré du 12/03/2025
Achat au comptant
Valeur : AIR LIQUIDE FR0000120073
Quantité : 12
Cours : 171,50 EUR
Montant brut : 2 058,00 EUR
Courtage : 4,90 EUR
Taxe sur les transactions financières : 8,23 EUR
Montant net au débit de votre compte : 2 071,13 EUR
Date d'exécution : 12/03/2025""", ("ACHAT", "12/03/2025", 12, 171.5, 13.13)),
    "allemand, vente": ("""Musterbank AG
Wertpapierabrechnung: Verkauf
Wertpapier: SAP SE INHABER-AKTIEN O.N.
ISIN: DE0007164600  WKN: 716460
Ausführungstag 14.02.2025
Stück 15
Ausführungskurs 268,40 EUR
Kurswert 4.026,00 EUR
Provision 9,90 EUR
Ausmachender Betrag 4.016,10 EUR""", ("VENTE", "14/02/2025", 15, 268.4, 9.9)),
    "espagnol": ("""Banco Ejemplo
Operación: COMPRA
Valor: IBERDROLA S.A. ISIN ES0144580Y14
Fecha de ejecución: 05/11/2024
Títulos: 200
Precio: 13,25 EUR
Importe efectivo: 2.650,00 EUR
Comisión: 6,00 EUR
Importe líquido: 2.656,00 EUR""", ("ACHAT", "05/11/2024", 200, 13.25, 6.0)),
    "italien": ("""Banca Esempio
Conferma di esecuzione: ACQUISTO
Titolo: ENEL IT0003128367
Data esecuzione 21/01/2025
Quantità 300
Prezzo 6,85 EUR
Controvalore 2.055,00 EUR
Commissioni 5,00 EUR
Totale a debito 2.060,00 EUR""", ("ACHAT", "21/01/2025", 300, 6.85, 5.0)),
    "néerlandais": ("""Voorbeeldbank
Nota: Verkoop
Fonds: ASML HOLDING NL0010273215
Datum uitvoering 03-10-2024
Aantal 4
Koers 748,00 EUR
Bedrag 2.992,00 EUR
Kosten 7,50 EUR
Netto bedrag 2.984,50 EUR""", ("VENTE", "03/10/2024", 4, 748.0, 7.5)),
    "anglais, livres": ("""Example Brokers
Contract note
We have bought for you
UNILEVER PLC GB00B10RZP78
Trade date: 17/09/2024
Quantity: 50
Price: 48.20 GBP
Consideration: 2,410.00 GBP
Commission: 11.95 GBP
Stamp duty: 12.05 GBP
Total: 2,434.00 GBP""", ("ACHAT", "17/09/2024", 50, 48.2, 24.0)),
    "une seule ligne": ("""Execution report
15/04/2025 BUY 10 LVMH FR0000121014 @ 540.00 EUR amount 5,400.00 EUR fees 2.00 EUR net 5,402.00 EUR""", ("ACHAT", "15/04/2025", 10, 540.0, 2.0)),
}


@pytest.mark.parametrize("nom", list(AVIS))
def test_avis_en_plusieurs_langues(nom):
    texte, (sens, date, quantite, cours, frais) = AVIS[nom]
    operations = lecteur_avis.lire(texte)
    assert len(operations) == 1, operations
    o = operations[0]
    assert (o["sens"], o["date"], o["quantite"]) == (sens, date, quantite) and o["cours"] == pytest.approx(cours)
    assert o["frais"] == pytest.approx(frais) and o["sur"] and o["preuves"]


def test_dividende_etranger_avec_retenue():
    o = lecteur_avis.lire("""Banque Exemple
Avis de dividende
COCA-COLA US1912161007
Date de paiement : 15/12/2024
Quantité : 40
Dividende par action : 0,485 USD
Montant brut : 19,40 USD
Retenue à la source 15 % : 2,91 USD
Montant net : 16,49 USD""")[0]
    assert o["sens"] == "DIVIDENDE" and o["montant"] == pytest.approx(19.40) and o["frais"] == pytest.approx(2.91)


def test_une_operation_sans_isin_n_est_pas_melangee_a_la_precedente():
    """Relevé dont la dernière ligne est une société non cotée : elle reste à part, et ses montants ne servent pas au titre d'avant."""
    texte = """BROKER EXEMPLE RELEVE D'OPERATIONS
02/01/2025 ACHAT AIR LIQUIDE FR0000120073 10 x 160,00 EUR = 1 600,00 EUR Frais 2,00 EUR
05/02/2025 ACHAT LVMH FR0000121014 2 x 700,00 EUR = 1 400,00 EUR Frais 2,00 EUR
07/03/2025 VENTE SANOFI FR0000120578 5 titres montant 512,00 EUR
09/03/2025 ACHAT SCPI DU LITTORAL 20 x 50,00 EUR = 1 000,00 EUR"""
    o = {x["libelle"]: x for x in lecteur_avis.lire(texte)}
    assert len(o) == 4 and o["SCPI DU LITTORAL"]["isin"] is None and o["SCPI DU LITTORAL"]["quantite"] == 20
    assert (o["SANOFI"]["sens"], o["SANOFI"]["quantite"], o["SANOFI"]["montant"]) == ("VENTE", 5, 512.0) and not o["SANOFI"]["sur"]


def test_des_frais_demesures_ne_passent_pas_en_silence():
    """Des frais de la moitié du montant viennent sans doute d'une autre opération : ils sont laissés vides et signalés."""
    o = lecteur_avis.lire("""Avis d'opéré
Achat AIR LIQUIDE FR0000120073
Date d'exécution : 09/01/2025
Quantité : 20
Cours : 50,00 EUR
Montant brut : 1 000,00 EUR
Frais : 488,00 EUR
Montant net : 1 488,00 EUR""")[0]
    assert (o["quantite"], o["cours"], o["frais"]) == (20, 50.0, None) and "frais" in o["doutes"]


def test_texte_sans_operation():
    assert not [o for o in lecteur_avis.lire("Bonjour,\nVeuillez trouver nos conditions générales, applicables au 1er janvier 2025.") if o["sur"]]


# ----------------------------------------------------------------------
# Plusieurs opérations dans un même document : aucune n'est oubliée en silence
# ----------------------------------------------------------------------
TROIS_EXECUTIONS = """AVIS D'OPÉRATIONS
Au 3 juin 2026
Date
opération Désignation Débit Crédit
TRACKER : AM.PEA SP500 ESG UCIT ETF EUR (FR0013412285)
03-06-2026 Référence 00F1913647290101
09:29:05 Sens Achat - Exécution fractionnée
Modalité Au marché
Marché Comptant
Lieu d'exécution EURONEXT PARIS
Quantité 40 Cours 40,245 €
Montant Brut 1 609,80 €
Courtage et Commission 4,90 €
Montant NET 1 614,70 € 1 614,70 €
03-06-2026 Référence 00F1913647700102
09:29:38 Sens Achat - Exécution unique
Modalité Au marché
Marché Comptant
Lieu d'exécution EURONEXT PARIS
Quantité 700 Cours 40,25 €
Montant Brut 28 175,00 €
Courtage et Commission 42,26 €
Montant NET 28 217,26 € 28 217,26 €
03-06-2026 Référence 00F1913649810103
09:31:22 Sens Achat - Exécution unique
Modalité Au marché
Marché Comptant
Lieu d'exécution EURONEXT PARIS
Quantité 10 Cours 40,261 €
Montant Brut 402,61 €
Courtage et Commission 0,00 €
Montant NET 402,61 € 402,61 €"""


def test_trois_ordres_du_meme_titre_le_meme_jour():
    ops = lecteur_avis.lire(TROIS_EXECUTIONS)
    assert [(o["quantite"], o["cours"], o["frais"]) for o in ops] == [(40, 40.245, 4.9), (700, 40.25, 42.26), (10, 40.261, None)]
    assert all(o["sur"] and o["sens"] == "ACHAT" and o["libelle"].startswith("AM.PEA SP500") for o in ops)


def test_un_ordre_execute_en_plusieurs_fois_reste_un_seul_ordre():
    op, = lecteur_avis.lire("""Musterbank
Wertpapierverkauf
Geschäftstag : 10.03.2026
Muster Inc. Reg.Shs US46267X1081
Handelszeit Nennwert Zum Kurs von Kurswert
18:43 St. 50 EUR 27,28 EUR 1.364,00
18:43 St. 27 EUR 27,28 EUR 736,56
18:43 St. 246 EUR 27,28 EUR 6.710,88
Summe St. 323 EUR 27,28 EUR 8.811,44
Zu Ihren Gunsten EUR 8.811,44""")
    assert (op["quantite"], op["montant"]) == (323, 8811.44)


def test_titre_cite_sans_operation_lue_renvoie_a_la_relecture():
    avis = AVIS["français, étiquettes"][0]
    assert all(o["sur"] for o in lecteur_avis.lire(avis))
    ops = lecteur_avis.lire(avis + "\nVente\nValeur : ORANGE FR0000133308\nQuantité illisible")
    assert ops and not any(o["sur"] for o in ops) and any("autres" in o["doutes"] for o in ops)


def test_dividende_reinvesti_deux_operations():
    dividende, achat = lecteur_avis.lire("""Banque Exemple
Distribution et réinvestissement
Valeur : FONDS EXEMPLE FR0000120271
Date de paiement : 20/08/2026
Nombre de parts détenues : 15,795
Distribution par part : 6,66 EUR
Montant distribué : 105,19 EUR
Montant réinvesti : 105,19 EUR
Cours : 273,28 EUR
Quantité souscrite : 0,385""")
    assert dividende["sens"] == "DIVIDENDE" and dividende["montant"] == 105.19
    assert achat["sens"] == "ACHAT" and achat["quantite"] == 0.385 and achat["cours"] == 273.28


# ----------------------------------------------------------------------
# Un nombre n'a qu'un rôle : ni le cours ni un montant converti ne sont pris pour autre chose
# ----------------------------------------------------------------------
def test_le_cours_n_est_pas_le_montant_regle():
    op, = lecteur_avis.lire("""Scalable Exemple
Nota contrattuale
Esecuzione 25.08.2025 11:07:44
Tipo Titolo Quantità Prezzo Importo
Acquisto SPDR MSCI All Country World 1.071122 unità 233.40 EUR 250.00 EUR
IE00B3YLTY66
Addebito 250.00 EUR""")
    assert op["montant"] == 250.0 and op["cours"] == pytest.approx(233.4) and not op["frais"]


def test_un_montant_converti_n_est_pas_un_taux_de_change():
    op, = lecteur_avis.lire("""Musterbank
Dividendengutschrift
Stück 100 ALTRIA GROUP INC. US02209S1033
Zahlbarkeitstag 10.01.2022 Dividende pro Stück 0,90 USD
Devisenkurs EUR / USD 1,1391
Dividendengutschrift 90,00 USD 79,01+ EUR
Umrechnung in EUR 79,01 EUR
Einbehaltene Quellensteuer 15 % auf 90,00 USD 11,85- EUR
Ausmachender Betrag 67,16+ EUR""")
    assert op["devise"] == "EUR" and op["montant"] == 79.01 and op["net"] == 67.16


@pytest.mark.parametrize("ligne, attendu", [("Vente de 5 BEST BUY CO INC US0865161014", "VENTE"), ("Achat de 10 VENTE-UNIQUE.COM FR0010766667", "ACHAT"),
                                            ("Vente de 20 KAUFMAN ET BROAD FR0004007813", "VENTE")])
def test_nom_de_societe_pris_pour_un_sens(ligne, attendu):
    assert lecteur_avis.sens_operation(lecteur_avis.preparer(ligne))[0] == attendu


@pytest.mark.parametrize("texte, isin, nom", [
    ("29/05/2026 400 ISHS MSCI WORLD SWAP PEA Référence : 09R240\nType d'ordre : à cours limite\n15:38:46\nCours demandé : 5,02 EUR\nCode ISIN : IE0002XZSHO1 Cours exécuté : 5,0216 EUR\nLieu d'exécution : EURONEXT PARIS",
     "IE0002XZSHO1", "ISHS MSCI WORLD SWAP PEA"),
    ("LIEU D'EXECUTION : EQUIDUCT MARCHE REGLEMENTE\nLIBELLE DE LA VALEUR : CARREFOUR\nCODE VALEUR : FR0000120172\nQUANTITE : 15", "FR0000120172", "CARREFOUR"),
    ("Apple Inc. 1 titre(s) 156,18 EUR 156,18 EUR\nRegistered Shares o.N.\nISIN : US0378331005", "US0378331005", "Apple Inc"),
    ("05/08/2025 ACHAT ETRANGER IE00B4BNMY34 ACCENTURE CL.A 216,93", "IE00B4BNMY34", "ACCENTURE CL.A"),
    ("iShares Core MSCI World USD (Acc) 3,512 titres 82,34 EUR 289,18 EUR\nISIN : IE00B4L5Y983", "IE00B4L5Y983", "iShares Core MSCI World USD (Acc)")])
def test_nom_du_titre(texte, isin, nom):
    assert lecteur_avis.nom_du_titre(lecteur_avis.preparer(texte), isin) == nom


def test_le_calcul_tranche_quand_le_titre_vient_de_l_avis_suivant():
    """L'intitulé « Vente » du deuxième avis tombe sous le premier : 2 049,20 + 4,90 = 2 054,10 dit que c'est un achat. Le sens et
    l'opération sans montants restent à vérifier."""
    ops = lecteur_avis.lire("""BANQUE EXEMPLE
Achat comptant
Date d'exécution : 14/09/2026
LVMH MOET HENNESSY (FR0000121014)
Quantité : 4   Cours : 512,30 EUR
Montant brut : 2 049,20 EUR
Courtage : 4,90 EUR
Montant net débité : 2 054,10 EUR
Vente comptant
TOTALENERGIES SE (FR0000120271)
Voir le détail de l'opération sur votre espace client.""")
    assert [(o["sens"], o["isin"], o["quantite"], o["cours"], o["frais"], o["sur"]) for o in ops] == [("ACHAT", "FR0000121014", 4, 512.30, 4.90, False)]
    assert set(ops[0]["doutes"]) == {"sens", "autres"}


def test_remboursement_d_impot_sur_une_vente():
    """Une vente créditée de plus que son montant (impôt rendu) reste une vente, dont les frais sont à vérifier."""
    ops = lecteur_avis.lire("""Wertpapierabrechnung
Ausführung 29.12.2026 12:38:52
Typ Wertpapier Anzahl Kurs Betrag
Verkauf Muster AG 70,00 Stk. 155,68 EUR 10.897,60 EUR
DE0005190003
Steuern +366,75 EUR
Gutschrift 11.264,35 EUR""")
    assert [(o["sens"], o["quantite"], o["montant"], o["doutes"], o["sur"]) for o in ops] == [("VENTE", 70, 10897.60, ["frais"], False)]


# ----------------------------------------------------------------------
# Frais : seulement des montants de l'opération, et le total payé retrouvé au centime, sinon l'utilisateur vérifie
# ----------------------------------------------------------------------
BAS_DE_PAGE = """Sous réserve de bonne fin.
Cet avis ne tient pas compte des frais inhérents aux Taxes sur les Transactions Financières européennes (hors France), susceptibles d'être prélevés.
Service Clientèle : 01 23 45 67 89 ou +33 123 45 67 89 depuis l'étranger, du lundi au vendredi de 8h à 20h
Banque Exemple S.A. au capital de 51 171 597,60 € - RCS Paris 123 456 789 - TVA 69 123 456 789 - 1 rue de l'Exemple - 75000 PARIS CEDEX 02"""


def test_mentions_legales_jamais_prises_pour_des_frais():
    """« TVA 69 123 456 789 » et le numéro du service client ne sont pas des frais."""
    op, = lecteur_avis.lire("""ACHAT COMPTANT ETR
ACTION
locale d'exécution Quantité Informations sur la valeur Informations sur l'exécution
29/05/2026 400 ISHS MSCI WORLD SWAP PEA
Code ISIN : IE0002XZSHO1 Cours exécuté : 5,0216 EUR
Montant transaction brut Intérêts total brut Courtages Montant transaction net
2 008,64 EUR  0,00 EUR 2 008,64 EUR 0,00 EUR 0,00 EUR
Commission Frais divers Montant total des frais
0,00 EUR 0,00 EUR 0,00 EUR
Montant net au débit de votre compte
2 008,64 EUR
""" + BAS_DE_PAGE)
    assert (op["quantite"], op["cours"], op["net"], op["frais"], op["sur"]) == (400, 5.0216, 2008.64, None, True)


def test_ordre_en_dollars_regle_en_euros():
    """« Contrevalorisation en EURO 1,0734 2 045,33 EUR », puis 6,95 € de commission (répétée dans le total des frais)."""
    op, = lecteur_avis.lire("""ACHAT COMPTANT ETR
ACTION
locale d'exécution Quantité Informations sur la valeur Informations sur l'exécution
10/06/2026 18 NVIDIA Référence : 09R240610U2204
Code ISIN : US67066G1040 Cours exécuté : 121,97 USD
Montant transaction brut Intérêts total brut Courtages Montant transaction net
2 195,46 USD  0,00 USD 2 195,46 USD 0,00 USD 2 195,46 USD
ACHAT DEVISES A TERME Cours de change Montant transaction net contrevalorisé
Contrevalorisation en EURO 1,07340300 2 045,33 EUR
Commission Frais divers Montant total des frais
6,95 EUR 0,00 EUR 6,95 EUR
Montant net au débit de votre compte
2 052,28 EUR
""" + BAS_DE_PAGE)
    assert (op["quantite"], op["devise"], op["montant"], op["frais"], op["net"], op["sur"]) == (18, "EUR", 2045.33, 6.95, 2052.28, True)


def test_taxe_sur_les_acquisitions_de_titres_et_commission():
    op, = lecteur_avis.lire("""NATURE DE L'OPERATION : ACHAT AU COMPTANT
DATE ET HEURE D'EXECUTION : 27/05/2026 - 12:17:41
LIBELLE DE LA VALEUR : CARREFOUR
CODE VALEUR : FR0000120172
QUANTITE : 15
COURS : 16,06 EUR
MONTANT BRUT 240,90
TAXE SUR LES ACQUISITIONS DE TITRES 0,96
COMMISSION 0,84
NET PASSE SUR VOTRE COMPTE NUMERAIRE 12345 12345 12345678910 EUR 242,70""")
    assert (op["frais"], op["net"], op["sur"], op["libelle"]) == (1.80, 242.70, True, "CARREFOUR")


def test_total_non_prouve_a_verifier():
    """Des frais écrits, mais aucun montant réglé qui les confirme : la lecture n'est pas donnée pour sûre."""
    op, = lecteur_avis.lire("""Avis d'opéré
Achat de 10 AIR LIQUIDE FR0000120073 le 14/09/2026
Cours : 160,00 EUR   Montant brut : 1 600,00 EUR
Frais : 8,00 EUR  TVA : 1,60 EUR""")
    assert op["quantite"] == 10 and op["montant"] == 1600 and op["doutes"] == ["frais"] and not op["sur"]


def test_retenue_a_la_source_non_ecrite():
    """« Brut 4,80 ; net 4,08 » : 15 % de retenue, au centime ; rien à vérifier."""
    op, = lecteur_avis.lire("""06/08/2026  COUPONS  NL0010273215  ASML HOLDING  4,08
QUANTITE :  -3
PX UN.BRUT :  +1,60072  BRUT :  +4,80
COMMISSION :  +0,00""")
    assert (op["sens"], op["montant"], op["frais"], op["net"], op["sur"]) == ("DIVIDENDE", 4.80, 0.72, 4.08, True)


# ----------------------------------------------------------------------
# Photos et scans : RapidOCR lit juste, mais colle les mots et les nombres
# ----------------------------------------------------------------------
@pytest.mark.parametrize("colle, separe", [
    ("ACHATAUCOMPTANT", "ACHAT AU COMPTANT"), ("AVISD'OPERE", "AVIS D'OPERE"), ("Dated'exécution:04/03/2024", "Date d'exécution: 04/03/2024"),
    ("Montantnet:3260,75EUR", "Montant net: 3260,75 EUR"), ("Montantnetaudébitdevotrecompte", "Montant net au débit de votre compte"), ("Quantité:5", "Quantité: 5"),
    ("28/09/2026VENTECOMPTANTFR0013380607AM.C.C.40", "28/09/2026 VENTE COMPTANT FR0013380607 AM.C.C.40"), ("Qte30Prix172,46Montant5173,80", "Qte 30 Prix 172,46 Montant 5173,80"),
    ("Executele15decembre2023sur", "Execute le 15 decembre 2023 sur"), ("Netadebiter5194,49", "Net a debiter 5194,49"), ("Tauxdechange:1,0850", "Taux de change: 1,0850"),
    # ce qui n'est pas une suite de mots connus reste entier
    ("TotalEnergies", "TotalEnergies"), ("Commission", "Commission"), ("KAUFMAN", "KAUFMAN"), ("Exécution 15:38:46", "Exécution 15:38:46"),
    ("Achat 21SHARES", "Achat 21SHARES"), ("Bruttodividende", "Bruttodividende"), ("IBAN DE36 3955 9498", "IBAN DE36 3955 9498"), ("DE0005190003", "DE0005190003")])
def test_mots_colles_separes(colle, separe):
    assert lecteur_avis.preparer(colle) == separe


@pytest.mark.parametrize("texte", [
    """AVISD'OPERE
ACHATAUCOMPTANT
Valeur :LVMH(FR0000121014)
Dated'execution:04/03/2024
Quantite:5
Cours:650,20EUR
Montant brut : 3 251,00 EUR
Courtage:9,75 EUR
Montantnet:3260,75EUR""",
    """AVISD'OPERE
ACHAT AU COMPTANT
Valeur : LVMH (FR0000121014)
Dated'exécution:04/03/2024
Quantité:5
Cours:650,20EUR
Montant brut : 3251,00 EUR
Courtage : 9,75 EUR
Montant net :3260,75 EUR"""])
def test_avis_photographie_lu_par_rapidocr(texte):
    op, = lecteur_avis.lire(texte)
    assert (op["date"], op["sens"], op["isin"], op["quantite"], op["cours"], op["frais"], op["net"], op["sur"]) == \
        ("04/03/2024", "ACHAT", "FR0000121014", 5, 650.20, 9.75, 3260.75, True)
