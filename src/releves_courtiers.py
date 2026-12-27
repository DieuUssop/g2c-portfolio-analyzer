"""
releves_courtiers.py — Relevés de courtiers qui ne sont pas « un tableau simple ».

DEGIRO : relevé de compte (PDF, CSV ou Excel, onze langues) ; Trade Republic : relevé de compte (PDF) ; relevés de
coupons (BoursoBank) : achats, ventes, dividendes, versements, retraits et frais y sont mêlés, une ligne par
mouvement. Voir la seconde moitié du module.

Interactive Brokers : relevé d'activité au format CSV (« Activity Statement »)
    Un seul fichier contient PLUSIEURS tableaux, chacun annoncé par une ligne « Header » :
        Statement,Header,Field Name,Field Value
        Trades,Header,DataDiscriminator,Asset Category,Currency,Symbol,Date/Time,Quantity,T. Price,…
        Trades,Data,Order,Stocks,EUR,ESEd,"2026-07-13, 07:05:17",7,33.454,…
        Dividends,Header,Currency,Date,Description,Amount
        Withholding Tax,Header,Currency,Date,Description,Amount,Code
        Financial Instrument Information,Header,Asset Category,Symbol,Description,Conid,Security ID,…
    Ce module en tire un tableau simple (une ligne par opération, mêmes colonnes que la lecture des
    PDF : Date, Sens, ISIN, Libellé, Quantité, Cours, Devise, Frais, Montant) :
        - achats et ventes d'actions et d'ETF (« Stocks », « ETFs ») ; l'ISIN vient du tableau
          « Financial Instrument Information » ; à défaut, symbole + place (« ESE SBF » -> ESE.PA) ;
        - dividendes bruts, avec la retenue à la source du même jour et du même titre en frais ;
        - sont IGNORÉS (et comptés) : opérations de change (Forex), options, futures, CFD,
          lignes annulées (code « Ca »), sous-totaux et totaux.
"""

import collections
import csv
import datetime
import re

from .lecteur_avis import _ESPACES, _MOIS, MOIS, dates, isins, plat

ENTETE = ["Date", "Sens", "ISIN", "Libellé", "Quantité", "Cours", "Devise", "Frais", "Montant"]
CATEGORIES_TITRES = {"stocks", "etfs", "etf", "funds", "mutual funds", "actions"}
MOTIF_ISIN_PARENTHESES = re.compile(r"^\s*([^(]+?)\s*\(([A-Z]{2}[A-Z0-9]{9}\d)\)")


def est_releve_ibkr(texte):
    """Vrai pour un relevé d'activité CSV d'Interactive Brokers (plusieurs tableaux « Header »)."""
    debut = "\n".join((texte or "").splitlines()[:400])
    return bool(re.search(r"^﻿?Trades,Header,", debut, re.MULTILINE)) or \
        (bool(re.search(r"^﻿?Statement,Header,", debut, re.MULTILINE))
         and bool(re.search(r"Interactive Brokers|Activity Statement", debut, re.IGNORECASE)))


def _nombre(texte):
    """« 1,000 » -> 1000.0 ; « -234.18 » -> -234.18 (IBKR : point décimal, virgule des milliers)."""
    t = str(texte or "").strip().replace(",", "")
    try:
        return float(t)
    except ValueError:
        return None


def _texte_nombre(x):
    return "" if x is None else f"{x:.10g}"


def sections(texte):
    """{nom de section: [dict(colonne -> valeur), …]} (une section peut avoir plusieurs en-têtes)."""
    resultat = {}
    entetes = {}
    for ligne in csv.reader((texte or "").lstrip("﻿").splitlines()):
        if len(ligne) < 2:
            continue
        nom, nature = ligne[0].strip(), ligne[1].strip()
        if nature == "Header":
            entetes[nom] = [c.strip() for c in ligne[2:]]
        elif nature == "Data" and nom in entetes:
            resultat.setdefault(nom, []).append(dict(zip(entetes[nom], [c.strip() for c in ligne[2:]])))
    return resultat


def _instruments(tables):
    """Symbole -> (ISIN, description, place de cotation), d'après « Financial Instrument Information »."""
    infos = {}
    for ligne in tables.get("Financial Instrument Information", []):
        symbole = ligne.get("Symbol", "")
        isin = ligne.get("Security ID", "") or ligne.get("ISIN", "")
        for s in [x.strip() for x in symbole.split(",") if x.strip()]:   # « ESE, ESEd » : plusieurs symboles
            infos[s] = (isin if re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}\d", isin or "") else "",
                        ligne.get("Description", ""), ligne.get("Listing Exch", ""))
    return infos


def _identifiant(symbole, instruments):
    from .import_fichier import PLACES, normaliser_symbole_courtier
    isin, description, place = instruments.get(symbole, ("", "", ""))
    if isin:
        return isin, description or symbole
    racine = normaliser_symbole_courtier(symbole)
    if place and place.upper() in PLACES and "." not in racine:
        return racine + PLACES[place.upper()], description or symbole
    return racine, description or symbole


def grille_ibkr(texte):
    """(grille, "ibkr_csv") : tableau simple tiré du relevé d'activité ; grille[0] = ENTETE.
    Les lignes ignorées sont comptées dans IGNOREES (dernier relevé lu)."""
    tables = sections(texte)
    instruments = _instruments(tables)
    lignes = [list(ENTETE)]
    ignorees = {}

    def ignorer(raison):
        ignorees[raison] = ignorees.get(raison, 0) + 1

    for t in tables.get("Trades", []):
        if t.get("DataDiscriminator", "Order") not in ("Order", "Trade", ""):
            continue                                         # sous-totaux, lots fermés
        categorie = t.get("Asset Category", "").strip().lower()
        if categorie not in CATEGORIES_TITRES:
            ignorer("change (Forex)" if categorie == "forex" else (categorie or "inconnu"))
            continue
        codes = {c.strip() for c in re.split(r"[;,]", t.get("Code", "")) if c.strip()}
        if "Ca" in codes:
            ignorer("annulée")
            continue
        quantite, cours = _nombre(t.get("Quantity")), _nombre(t.get("T. Price") or t.get("TradePrice"))
        if not quantite or cours is None:
            continue
        frais = abs(_nombre(t.get("Comm/Fee") or t.get("Comm in EUR") or t.get("IBCommission")) or 0.0)
        date = (t.get("Date/Time") or t.get("TradeDate") or "").split(",")[0].split(";")[0].strip()
        identifiant, libelle = _identifiant(t.get("Symbol", ""), instruments)
        lignes.append([date, "VENTE" if quantite < 0 else "ACHAT", identifiant, libelle,
                       _texte_nombre(abs(quantite)), _texte_nombre(cours), t.get("Currency", ""),
                       _texte_nombre(round(frais, 2)), _texte_nombre(round(abs(quantite) * cours, 2))])

    # Dividendes, avec la retenue à la source du même titre et du même jour
    retenues = {}
    for r in tables.get("Withholding Tax", []):
        m = MOTIF_ISIN_PARENTHESES.match(r.get("Description", ""))
        montant = _nombre(r.get("Amount"))
        if m and montant is not None:
            cle = (r.get("Date", ""), m.group(2))
            retenues[cle] = retenues.get(cle, 0.0) + montant
    # un dividende corrigé par IBKR apparaît en plusieurs lignes (versement, annulation négative,
    # nouveau versement) : on additionne par titre et par jour
    dividendes = {}
    for d in tables.get("Dividends", []):
        m = MOTIF_ISIN_PARENTHESES.match(d.get("Description", ""))
        montant = _nombre(d.get("Amount"))
        if not m or montant is None or d.get("Currency", "").lower().startswith("total"):
            continue
        cle = (d.get("Date", ""), m.group(2))
        if montant < 0:
            ignorer("correction de dividende (déduite)")
        symbole, devise, total = dividendes.get(cle, (m.group(1).strip(), d.get("Currency", ""), 0.0))
        dividendes[cle] = (symbole, devise, total + montant)
    for (date, isin), (symbole, devise, montant) in dividendes.items():
        if montant <= 0.004:
            continue
        retenue = abs(retenues.get((date, isin), 0.0))
        lignes.append([date, "DIVIDENDE", isin, instruments.get(symbole, ("", symbole, ""))[1] or symbole,
                       "", "", devise, _texte_nombre(round(retenue, 2)), _texte_nombre(round(montant, 2))])
    IGNOREES.clear()
    IGNOREES.update(ignorees)
    return lignes, "ibkr_csv"


IGNOREES = {}


# ----------------------------------------------------------------------
# Relevés de compte : un mouvement par ligne, avec son montant et le solde qui en résulte
# ----------------------------------------------------------------------
# Rien n'est passé sous silence : les écritures internes (change, virement entre les deux comptes d'un même client, fonds
# monétaire) sont comptées dans RELEVE["ignorees"] ; un mouvement dont la nature n'est pas comprise part à la relecture.
RELEVE = {}                                                  # dernier relevé lu : {"courtier", "ignorees"}
_ISIN = re.compile(r"\b([A-Z]{2}[A-Z0-9]{9}\d)\b")


def _operation(date, sens, montant, libelle="", isin="", quantite=None, cours=None, devise="EUR", frais=None, preuves=(), doutes=()):
    """Même forme que lecteur_avis.lire : la suite de l'import ne fait pas la différence."""
    return {"date": date, "sens": sens, "isin": isin, "libelle": " ".join(libelle.split())[:80] or isin, "quantite": quantite, "cours": cours, "devise": devise,
            "frais": round(frais, 2) if frais else None, "montant": round(montant, 6), "net": None, "preuves": list(preuves), "doutes": list(dict.fromkeys(doutes)),
            "fiabilite": 0.0 if doutes else 1.0, "alternatives": [], "sur": not doutes}


def _montant(ecrit):
    """« -1 338,00 », « 2,550.00 », « 1’234.56 » : deux décimales, quel que soit le séparateur ; sinon None."""
    ecrit = ecrit.strip()
    chiffres = re.sub(r"\D", "", ecrit)
    if not chiffres:
        return None
    decimales = re.search(r"[.,](\d{1,2})$", ecrit)
    return (-1 if "-" in ecrit else 1) * int(chiffres) / 10 ** (len(decimales[1]) if decimales else 0)


def _lectures(ecrit):
    """Valeurs possibles d'une quantité ou d'un cours : « 1.234 » = 1,234 ou 1 234."""
    nu = re.sub(r"[ ']", "", ecrit)
    lues = {float(re.sub(r"[.,]", "", nu))} if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", nu) else set()
    entier, _, fin = nu.replace(",", ".").rpartition(".")
    try:
        lues.add(float(entier.replace(".", "") + "." + fin) if entier else float(fin))
    except ValueError:
        pass
    return lues


def _fr(x):
    return f"{x:,.6f}".rstrip("0").rstrip(".").replace(",", "\u202f").replace(".", ",")


# --- DEGIRO -----------------------------------------------------------
_ENTETE_DEGIRO = re.compile(r"\bisin\b.*\b(?:solde|saldo|balance|zustatek|saldi)\b")
_LIGNE_DEGIRO = re.compile(r"\s*(\d{2})[-./](\d{2})[-./](\d{4})\s+(\d{2}:\d{2})\s+(?:\d{2}[-./]\d{2}[-./]\d{4}\s+)?(.*)$")
_NOMBRE = r"-?\d[\d.,' ]*"
_DEUX_MONTANTS = re.compile(rf"^(?P<avant>.*?)(?:\s(?P<taux>\d[\d.,]*))?\s(?P<devise>[A-Z]{{3}})\s+(?P<montant>{_NOMBRE}?)\s+[A-Z]{{3}}\s+{_NOMBRE}$")
_UN_MONTANT = re.compile(rf"^(?P<avant>.*?)\s[A-Z]{{3}}\s+{_NOMBRE}$")
_HORS_TABLEAU = re.compile(r"bafin|www\.|amstelplein|@degiro|flatexdegiro bank|^(?:page|seite|pagina|strona|side)\b|\bisin\b|^[\d ]+/ ?\d+$", re.IGNORECASE)
_DEGIRO_INTERNE = re.compile(r"cash sweep|processed flatex|bankaccount|cash account|comptes? especes|geldkonto|geldrekening|conto deposito|cuenta de efectivo|conta caixa|kontant|"
                             r"money market|geldmarkt|fonds monetaire|fond[io] (?:comune )?monetari|mercado monetario|penezniho fondu|rynku pienieznego|reservation|reservierung")
_DIVISION = re.compile(r"split|regroupement|division|raggruppamento|zusammenlegung|desdoblamiento")
_DEGIRO_CHANGE = re.compile(r"wahrungswechsel|operation de change|\bfx\b|valuta (?:debitering|creditering)|cambio|cambial|valutaveksling|valutavaxling|walut|smena men")
_DEGIRO_ORDRE = re.compile(r"(?:[^:@]{3,40}: )?(?:(?P<achat>achat|buy|kauf|koop|acquisto|compra|kupno|nakup|kob|kop|osto)|vente|sell|verkauf|verkoop|vendita|venta|venda|sprzedaz|prodej|salg|salj|myynti)"
                           r"\s+(?P<q>\d[\d.,' ]*?)\s+(?P<nom>.*?)\s*(?:@|\bzu je\b)\s*(?P<p>\d[\d.,' ]*)")
_DEGIRO_DEBUT_ORDRE = re.compile(_DEGIRO_ORDRE.pattern.split(r"\s+(?P<q>")[0] + r"\s+\d")
_DEGIRO_RETENUE = re.compile(r"(?:dividend\w*|dywidend\w*|udbytte\w*|utdelning\w*|osinko\w*).*(?:steuer|\btax\b|skat|vero)|dividendensteuer|dividendbelasting|(?:impots?|ritenuta|retencion|imposto|podatek|dan) .*di?v|"
                             r"adr/gdr|pass.?through")
_DEGIRO_REVENU = re.compile(r"dividend|dywidend|udbytte|utdelning|osinko|ausschuttung|distribu|coupon|kupon|cedola|ruckzahlung|remboursement de capital|return of capital")
_DEGIRO_COURTAGE = re.compile(r"trans[ak]*[ck][ct]|courtage|fremdkosten|third part|parties tierces|van derden|terze parti|externos|terceiros|\bttf\b|stamp|tobin|beurstaks|finanztrans")
_FRAIS_DE_COMPTE = re.compile(r"\bfrais\b|gebuhr|\bfees?\b|kosten|costi\b|costes|comisi|commission|handelsmodalitaten|connect|connexion|taxas|oplat|poplat|gebyr|avgift|steuer|\btax|impot|impuest|imposta")
_DEPOT_RETRAIT = re.compile(r"depot|deposit|einzahlung|versement|storting|ingreso|wplata|vklad|indbetaling|insattning|talletus|retrait|auszahlung|withdrawal|opname|prelievo|retirada|levantamento|wyplata|vyber|"
                            r"udbetaling|uttag|nosto|virement|uberweisung|transfer|bonifico|overboeking")


def _mouvements_degiro(texte):
    """Les lignes « date heure date de valeur produit ISIN description change mouvement solde » d'un relevé de compte."""
    fiches, ouverte = [], False
    for ligne in texte.split("\n"):
        m = _LIGNE_DEGIRO.match(ligne)
        if m:
            fiches.append({"date": f"{m[1]}/{m[2]}/{m[3]}", "heure": m[4], "corps": m[5].strip(), "suite": []})
            ouverte = True
        elif ouverte and (not ligne.strip() or _HORS_TABLEAU.search(ligne) or len(fiches[-1]["suite"]) >= 2):
            ouverte = False
        elif ouverte:                                        # produit ou description repliés sur la ligne suivante
            fiches[-1]["suite"].append(ligne.strip())
    mouvements = []
    for f in fiches:
        m = _DEUX_MONTANTS.match(f["corps"]) or _DEUX_MONTANTS.match(" ".join([f["corps"]] + f["suite"][:1]))
        seul = None if m else _UN_MONTANT.match(f["corps"])
        avant, taux = (m["avant"], m["taux"]) if m else (seul["avant"] if seul else f["corps"], None)
        if taux and not _DEGIRO_CHANGE.search(plat(avant)):  # « S&P 500 EUR -541,20 » : le nom du titre, pas un taux
            avant, taux = f"{avant} {taux}", None
        code = _ISIN.search(avant)
        mouvements.append({"date": f["date"], "heure": f["heure"], "isin": code[1] if code else "", "produit": avant[:code.start()].strip() if code else "",
                           "texte": avant[code.end():].strip() if code else avant, "suite": " ".join(f["suite"]), "taux": _lectures(taux) if taux else set(),
                           "devise": m["devise"] if m else "", "montant": _montant(m["montant"]) if m else None})
    return mouvements


def est_compte_degiro(grille):
    """Numéro de la ligne de titres d'un relevé de compte DEGIRO (CSV ou Excel), sinon None : date, heure, date de valeur,
    produit, ISIN, description, change, mouvement (devise puis montant), solde (devise puis montant)."""
    for h, ligne in enumerate(grille[:5]):
        noms = [plat(str(c or "")).strip() for c in ligne]
        k = next((i for i, c in enumerate(noms) if "isin" in c), None)
        if k is not None and 3 <= k <= 5 and len(noms) >= k + 7 and re.search(r"solde|saldo|balance|zustatek", noms[k + 5]) and not noms[k + 6]:
            return h
    return None


def grille_degiro(grille):
    """(grille au format des avis, "releve_compte") d'un relevé de compte DEGIRO exporté en CSV ou en Excel."""
    h = est_compte_degiro(grille)
    k = next(i for i, c in enumerate(grille[h]) if "isin" in str(c).lower())
    mouvements = []
    for ligne in grille[h + 1:]:
        ligne = [str(c if c is not None else "").strip() for c in ligne] + [""] * 8
        m = re.match(r"(\d{2})[-./](\d{2})[-./](\d{4})|(\d{4})-(\d{2})-(\d{2})", ligne[0])
        if not m:
            if mouvements:                                   # produit ou description repliés sur la ligne suivante
                mouvements[-1]["suite"] = " ".join(x for x in (mouvements[-1]["suite"], ligne[k - 1], ligne[k + 1]) if x)
            continue
        date = f"{m[1]}/{m[2]}/{m[3]}" if m[1] else f"{m[6]}/{m[5]}/{m[4]}"
        montant = ligne[k + 4]
        mouvements.append({"date": date, "heure": ligne[1], "isin": ligne[k], "produit": ligne[k - 1], "texte": ligne[k + 1], "suite": "", "devise": ligne[k + 3],
                           "taux": _lectures(ligne[k + 2]) if ligne[k + 2] else set(),
                           "montant": (float(montant) if re.fullmatch(r"-?\d+\.\d+", montant) else _montant(montant)) if montant else None})
    return [list(ENTETE)] + [en_ligne(o) for o in _operations_degiro(mouvements)], "releve_compte"


def _operations_degiro(mouvements):
    """Mouvements d'un relevé de compte DEGIRO -> opérations : frais et taxe rattachés à leur ordre, retenue à la source à son
    dividende, montants en devise convertis au taux que DEGIRO a appliqué (il est écrit dans le relevé)."""
    jour = lambda m: datetime.date(int(m["date"][6:]), int(m["date"][3:5]), int(m["date"][:2]))
    instant = lambda m: (jour(m), m["heure"])
    ignorees, ordres, revenus, retenues, courtages, changes, ops = collections.Counter(), [], [], [], [], [], []
    for m in mouvements:
        nature = plat(m["texte"])
        if _DEGIRO_INTERNE.search(nature) or _DEGIRO_INTERNE.search(plat(m["produit"])):
            ignorees["virement interne ou fonds monétaire"] += 1
        elif _DEGIRO_CHANGE.search(nature):
            changes.append(m)
            ignorees["opération de change"] += 1
        elif _DIVISION.search(nature.split(":")[0]) and ":" in nature:
            ignorees["division d'actions"] += 1              # le logiciel les applique d'après Yahoo Finance
        elif _DEGIRO_DEBUT_ORDRE.match(nature):
            ordres.append(m)
        elif m["montant"] == 0:
            continue
        elif m["montant"] is None:
            ops.append(_operation(m["date"], "", 0.0, m["texte"], m["isin"], doutes=["montants", "sens"]))
        elif m["isin"] and _DEGIRO_RETENUE.search(nature):
            retenues.append(m)
        elif m["isin"] and _DEGIRO_COURTAGE.search(nature):
            courtages.append(m)
        elif m["isin"] and _DEGIRO_REVENU.search(nature):
            revenus.append(m)
        elif _DEPOT_RETRAIT.search(nature) and not _FRAIS_DE_COMPTE.search(nature):
            ops.append(_especes(m, "VERSEMENT" if m["montant"] > 0 else "RETRAIT"))
        elif not m["isin"] or _FRAIS_DE_COMPTE.search(nature):
            ops.append(_especes(m, "VERSEMENT" if m["montant"] > 0 else "FRAIS"))          # intérêts, bonus, remboursement : crédit d'espèces
        else:
            ops.append(_operation(m["date"], "", abs(m["montant"]), m["texte"], m["isin"], devise=m["devise"], doutes=["sens"]))

    def taux(m):
        """Unités de la devise pour 1 €, d'après le relevé : change du même ordre, sinon celui des jours qui suivent."""
        if m["devise"] == "EUR":
            return 1.0
        meme = [c for c in changes if (c["isin"], c["date"], c["heure"]) == (m["isin"], m["date"], m["heure"]) and c["montant"]]
        etranger, euros = (sum(abs(c["montant"]) for c in meme if (c["devise"] == "EUR") == e) for e in (False, True))
        if m["isin"] and euros and etranger and {c["devise"] for c in meme} == {"EUR", m["devise"]}:
            return etranger / euros
        for c in sorted(changes, key=instant):
            if c["devise"] == m["devise"] and c["taux"] and c["montant"] and instant(c) >= instant(m) and (jour(c) - jour(m)).days <= 6:
                valeurs = [abs(e["montant"]) for e in changes if e["devise"] == "EUR" and e["montant"] and instant(e) == instant(c)]
                if valeurs:                                  # « 10,908 » : 10,908 et non 10 908, d'après la contre-valeur en euros
                    return min(c["taux"], key=lambda x: min(abs(abs(c["montant"]) / v / x - 1) for v in valeurs))
        return None

    def proche(m, candidats, jours):
        ecarts = [(abs((jour(c) - jour(m)).days), c["heure"] != m["heure"], i) for i, c in enumerate(candidats) if c["isin"] == m["isin"]]
        return candidats[min(ecarts)[2]] if ecarts and min(ecarts)[0] <= jours else None

    for o in ordres:
        o["frais"] = 0.0
    for c in courtages:
        ordre, t = proche(c, ordres, 0), taux(c)
        if ordre is not None and c["montant"] < 0 and (t or c["devise"] == ordre["devise"] and taux(ordre) is None):
            ordre["frais"] += -c["montant"] / (t or 1.0)
        else:
            ops.append(_especes(c, "VERSEMENT" if c["montant"] > 0 else "FRAIS", t))
    lus = []
    for o in ordres:
        # le cours est parfois replié sur la ligne suivante (« @429. » puis « 91 EUR »), ou coupé par la fin de la page
        montant, essais = abs(o["montant"] or 0.0), []
        for phrase in dict.fromkeys((o["texte"], f"{o['texte']} {o['suite']}", o["texte"] + o["suite"])):
            if lu := _DEGIRO_ORDRE.match(plat(phrase)):
                for ecrit in [lu["q"]] + [lu["q"] + bloc for bloc in re.findall(r"^((?: \d{3})+)\b", " " + lu["nom"])]:
                    essais += [(abs(q * p - montant), q, p, bool(lu["achat"]), lu["nom"]) for q in _lectures(ecrit) for p in _lectures(lu["p"]) if q > 0]
        ecart, q, p, achat, nom = min(essais, default=(1e9, None, None, (o["montant"] or 0) < 0, ""))
        # cours affiché à quatre décimales au plus ; « Achat 5 à 0 » : titres reçus gratuitement (scission)
        prouve = ecart <= 0.011 + 0.00006 * (q or 0) and ((o["montant"] < 0) == achat if montant else p == 0)
        debut = re.match(_DEGIRO_DEBUT_ORDRE.pattern[:-2] + r"(\d+)(?![\d.,]| \d)", plat(o["texte"])) if not prouve and montant else None
        if debut and (p is None or p <= montant / float(debut[debut.lastindex]) < p + 1 and re.search(r"@\d+[.,]?$", o["texte"])):
            q, p, prouve = float(debut[debut.lastindex]), montant / float(debut[debut.lastindex]), True
        lus.append((o, q, p, achat, nom, montant, prouve))
    # « PRODUCT CHANGE: Sell 10 » puis « Buy 10 », sans argent : le titre change de fiche chez DEGIRO, rien n'est vendu
    internes = [(o["isin"], q) for o, q, _, achat, _, montant, _ in lus if not montant and not achat]
    for o, q, p, achat, nom, montant, prouve in lus:
        if not montant and (o["isin"], q) in internes:
            ignorees["changement de fiche du titre"] += 1
            continue
        t = taux(o) if o["montant"] else None
        preuves = [f"{_fr(q)} × {_fr(round(p, 4))} = {_fr(montant)} {o['devise']}"] if q else []
        if t and t != 1.0:
            preuves.append(f"{_fr(montant)} ÷ {_fr(round(t, 4))} = {_fr(round(montant / t, 2))} EUR")
        valeur = montant / t if t else montant
        ops.append(_operation(o["date"], "ACHAT" if achat else "VENTE", valeur, o["produit"] or nom, o["isin"], q, valeur / q if q else None, "EUR" if t else o["devise"], o["frais"],
                              preuves, [] if prouve else ["montants"]))
    groupes = {}
    for r in revenus:
        groupes.setdefault((r["date"], r["isin"], r["devise"]), []).append(r)
    dividendes = [dict(g[0], montant=sum(x["montant"] for x in g), retenue=0.0) for g in groupes.values()]
    for r in retenues:
        d = proche(r, [d for d in dividendes if d["devise"] == r["devise"]], 12)
        if d is not None:
            d["retenue"] -= r["montant"]
        else:
            ops.append(_especes(r, "VERSEMENT" if r["montant"] > 0 else "FRAIS", taux(r)))
    for d in dividendes:
        if abs(d["montant"]) < 0.005:                        # versé puis annulé
            ignorees["dividende annulé"] += 1
            continue
        t, brut, retenue = taux(d), d["montant"], max(d["retenue"], 0.0)
        preuves = [f"{_fr(brut)} - {_fr(retenue)} = {_fr(round(brut - retenue, 2))} {d['devise']}"] if retenue else []
        if t and t != 1.0:
            preuves.append(f"{_fr(round(brut - retenue, 2))} ÷ {_fr(round(t, 4))} = {_fr(round((brut - retenue) / t, 2))} EUR")
        net = round((brut - retenue) / (t or 1.0), 2)
        brut = round(brut / (t or 1.0), 2)
        ops.append(_operation(d["date"], "DIVIDENDE", brut, d["produit"], d["isin"], devise="EUR" if t else d["devise"], frais=round(brut - net, 2), preuves=preuves,
                              doutes=[] if brut > 0 and net >= 0 else ["montants"]))
    RELEVE.clear()
    RELEVE.update(courtier="DEGIRO", ignorees=dict(ignorees))
    return sorted(ops, key=lambda o: (o["date"][6:], o["date"][3:5], o["date"][:2]))


def _especes(m, sens, taux=None):
    """Versement, retrait ou frais ; une devise sans taux écrit est convertie plus tard, au taux de la BCE du jour."""
    return _operation(m["date"], sens, abs(m["montant"]) / (taux or 1.0), f"{m['texte']} {m['produit']}", devise="EUR" if taux else m["devise"] or "EUR")


# --- Trade Republic ---------------------------------------------------
_EUROS = re.compile(r"€ ?(?P<a>-?\d[\d.,' ]*?[.,]\d{2})(?!\d)|(?<![\d.,])(?P<b>-?(?:\d{1,3}(?:[.,' ]\d{3})+|\d+)[.,]\d{2}) ?€")
_ENTETE_TR = re.compile(r"^(?:date|datum|fecha|data)\b.*\bt(?:ype|yp|ipo)\b.*\b(?:description|beschreibung|descripcion|descrizione|omschrijving)\b")
_FIN_TR = re.compile(r"^(?:apercu|resume|synthese) d\w+ solde|^barmittelubersicht|^resumen del balance|^panoramica del saldo|^(?:balance|cash) (?:overview|summary)|^transaktionsubersicht|^hinweise zum|^notas sobre|"
                     r"^not[ei]s? (?:sur|sull|on|about)|^remarques|^decharge de|^haftungsausschluss|^disclaimer|^descargo|^esclusione|^treuhandkonten|^cuentas colectivas|^conti fiduciari|^comptes? fiduciaires|^trust accounts")
_BAS_DE_PAGE_TR = re.compile(r"^(?:page|seite|pagina)\b|^(?:genere le|erstellt am|generated on|creado en|generato il|gegenereerd)\b|trade republic bank|traderepublic\.com|^(?:entree|sortie|entrada|salida|dinero|balance|saldo|solde)\b[a-z' ]*$")
_JOUR_TR = re.compile(rf"^ *(\d{{1,2}})(?:\.? +(?:{_MOIS})\b| *$)")
_REVENU_TR = re.compile(r"dividend|ertrag|\bgains\b|earnings|rendimiento|rendita|provent|revenus?\b|coupon|kupon|ausschuttung|distribu")
_ORDRE_TR = re.compile(r"kauf|\bbuy\b|\bsell\b|savings plan|sparplan|achat|vente|compra|venta|acquisto|vendita|koop|round.?up|saveback|plan d'(?:epargne|investissement)")


def _mouvements_trade_republic(texte):
    """([(date, texte, montant signé)], complet ?, (veille du relevé, solde de départ)) : chaque montant est prouvé par le
    solde écrit derrière lui, et l'ensemble par les totaux de la synthèse (départ + entrées − sorties = fin)."""
    lignes = texte.split("\n")
    synthese = next(((k, v) for k, l in enumerate(lignes) for v in [[abs(_montant(m["a"] or m["b"])) for m in _EUROS.finditer(l)]]
                     if len(v) == 4 and abs(v[0] + v[1] - v[2] - v[3]) < 0.006), None)
    if synthese is None:
        return None
    k, (solde, entrees, sorties, final) = synthese
    periode = dates("\n".join(lignes[:k]))
    veille = (datetime.datetime.strptime(periode[0][0], "%d/%m/%Y") - datetime.timedelta(days=1)).strftime("%d/%m/%Y") if periode else None
    depart = (veille, solde)
    zone, dedans = [], False
    for ligne in lignes[k + 1:]:
        p = plat(ligne).strip()
        if _ENTETE_TR.match(p):
            dedans = True
        elif dedans and _FIN_TR.match(p):
            break
        elif dedans and p and not _BAS_DE_PAGE_TR.search(p):
            zone.append(ligne)
    zone = re.sub(r"\n(\d{1,3}) *\n(\d{2}[.,]\d{2} ?€)", r" \1\2", "\n".join(zone))      # solde coupé en deux : « 11 » puis « 05,60 € »
    fiches = []
    for ligne in zone.split("\n"):
        if (m := _JOUR_TR.match(plat(ligne))) and 1 <= int(m[1]) <= 31:
            fiches.append([ligne])
        elif fiches:
            fiches[-1].append(ligne)
    annees = [int(a) for a in re.findall(r"\b(20\d{2})\b", "\n".join(lignes[:k]))]
    mouvements, complet, totaux = [], True, [0.0, 0.0]
    for fiche in fiches:
        brut = "\n".join(fiche)
        trouves = list(_EUROS.finditer(brut))
        if len(trouves) < 2:
            complet = complet and not trouves
            continue
        ecrits = [m["a"] or m["b"] for m in trouves[-2:]]
        fin, possibles = re.sub(r"\D", "", ecrits[1]), []
        for debut in [""] + ([ecrits[0].split(" ")[0]] if " " in ecrits[0] else []):       # « quantity: 1 198,46 € » : 1 titre, 198,46 €
            for signe in (1, -1):
                montant = signe * _montant(ecrits[0][len(debut):])
                total = f"{round((solde + montant) * 100):03d}"
                # solde coupé par la mise en page (« 05,60 € » pour 1 005,60 €) : le début, « 10 », est écrit ailleurs dans la fiche
                if total == fin or total.endswith(fin) and re.search(rf"(?<![\d.,]){total[:-len(fin)]}(?![\d.,])", brut):
                    possibles.append((total != fin, len(possibles), montant, debut))
        suite, garde = min(possibles)[2:] if possibles else (None, "")
        jour, p = int(_JOUR_TR.match(plat(fiche[0]))[1]), plat(" ".join(fiche))
        mois = re.search(rf"\b({_MOIS})\b", p)
        an = next((int(a) for a in re.findall(r"(?<!\d)(20\d{2})(?!\d)", p) if not annees or min(annees) <= int(a) <= max(annees)), max(annees) if annees else None)
        date = f"{jour:02d}/{MOIS[mois[1]]:02d}/{an}" if mois and an else None
        if suite is None:
            complet = False
            suite, solde = _montant(ecrits[0]) * (1 if _montant(ecrits[1]) >= solde else -1), _montant(ecrits[1])
        else:
            solde = round(solde + suite, 2)
            totaux[suite < 0] += abs(suite)
        reste = brut[:trouves[-2].start()] + f" {garde} " + brut[trouves[-2].end():trouves[-1].start()] + " " + brut[trouves[-1].end():]
        mouvements.append((date, reste, round(suite, 2)))
    complet = complet and abs(solde - final) < 0.006 and abs(totaux[0] - entrees) < 0.006 and abs(totaux[1] - sorties) < 0.006
    return mouvements, complet, depart


def _operations_trade_republic(texte):
    lus = _mouvements_trade_republic(texte)
    if lus is None:
        return None
    mouvements, complet, (veille, solde) = lus
    # l'argent déjà sur le compte avant la période : sans lui, le solde espèces calculé serait faux
    ops = [_operation(veille, "SOLDE", solde, f"Solde au {veille}")] if veille and solde > 0.005 else []
    for date, brut, montant in mouvements:
        nature, code, doutes = plat(" ".join(brut.split())), _ISIN.search(brut), [] if complet else ["total"]
        doutes = doutes + ([] if date else ["date"])
        if code is None or re.search(r"steuer|\btax|impot|impuest|imposta|vorabpauschale|uberweisung|virement|\btransfer|bonifico", nature):
            carte = re.search(r"kartentrans|tarjeta|\bcarta\b|\bcarte\b|card trans", nature)
            mots = [m for m in brut.split() if not re.fullmatch(rf"20\d\d|\d{{1,2}}|(?:{_MOIS})\.?|[a-z]{{2}}\d{{8,}}", plat(m))]
            libelle = ("Intérêts" if re.search(r"interest|zinsen|zinszahlung|interet|intereses|interessi", nature) else
                       "Bonus" if re.search(r"saveback|reward|bonus|pramie|recompensa|premio|\bgift\b|parrainage|cadeau", nature) else
                       "Carte : " + " ".join(m for m in mots if plat(m) not in ("transaction", "par", "carte", "kartentransaktion", "transaccion", "con", "tarjeta", "transazione", "carta", "card")) if carte else
                       ("Virement reçu" if montant > 0 else "Virement émis") if re.search(r"uberweisung|virement|transfer|bonifico|payout|top.?up", nature) else " ".join(mots))
            sens = "VERSEMENT" if montant > 0 else "RETRAIT" if carte or not _FRAIS_DE_COMPTE.search(nature) else "FRAIS"
            ops.append(_operation(date, sens, abs(montant), libelle, doutes=doutes))
            continue
        isin, apres = code[1], brut[code.end():]
        quantite = re.search(r"(?:quantity|quantite|cantidad|menge|anzahl|quantita|hoeveelheid|stuck):? *(\d[\d.,]*)", plat(brut))
        q = float(quantite[1].rstrip(".,").replace(",", "") if "." in quantite[1] else quantite[1].rstrip(",").replace(",", ".")) if quantite else None
        avant = apres[:re.search(quantite[0][:4], plat(apres)).start()] if quantite and re.search(quantite[0][:4], plat(apres)) else apres
        nom = " ".join(m for m in avant.split() if not re.fullmatch(r"20\d\d|\d{8,}\w*|KW|Handel|Commerce|Comercio|Commercio|Trade", m)).strip(" ,")
        if crypto := re.match(r"XF000([A-Z]{3,4})\d", isin):                              # « XF000BTC0017 » : bitcoin, coté BTC-EUR
            isin = crypto[1] + "-EUR"
        if montant > 0 and _REVENU_TR.search(nature) and not _ORDRE_TR.search(nature):
            ops.append(_operation(date, "DIVIDENDE", montant, "" if "isin" in nature else nom, isin, doutes=doutes))
        elif _ORDRE_TR.search(nature):
            cours = abs(montant) / q if q else None
            ops.append(_operation(date, "ACHAT" if montant < 0 else "VENTE", abs(montant), nom, isin, q, cours,
                                  preuves=[f"{_fr(abs(montant))} ÷ {_fr(q)} = {_fr(round(cours, 4))}"] if q else [], doutes=doutes + ([] if q else ["montants"])))
        else:
            ops.append(_operation(date, "", abs(montant), nom, isin, q, doutes=doutes + ["sens"]))
    RELEVE.clear()
    RELEVE.update(courtier="Trade Republic", ignorees={})
    return ops


# --- Relevé de coupons ------------------------------------------------
_LIGNE_COUPON = re.compile(r"(?m)^\s*(\d{2}/\d{2}/\d{4})\s+(\d[\d ]*(?:,\d+)?)\s+(\D.*?)\s*\(([A-Z]{2}[A-Z0-9]{9}\d)\)\s+((?:-?\d{1,3}(?: \d{3})*,\d{2}\s*)+)$")


def _operations_coupons(texte):
    """« 06/05/2026 476 NOS (PTZON0AM0006) 214,20 24,50 139,23 139,23 » : brut d'abord, net versé en dernier. La somme des nets
    est le total écrit sous le tableau : c'est la preuve qu'aucune ligne ne manque."""
    if not re.search(r"\b(?:coupons?|dividendes)\b", plat(texte)):
        return None
    lignes = _LIGNE_COUPON.findall(texte)
    totaux = {_montant(x) for l in texte.split("\n") if re.match(r"\s*total\b", plat(l)) for x in re.findall(r"\d{1,3}(?: \d{3})*,\d{2}", l)}
    if not lignes or not totaux:
        return None
    ops, somme = [], 0.0
    for date, quantite, nom, isin, montants in lignes:
        valeurs = [_montant(x) for x in re.findall(r"\d{1,3}(?: \d{3})*,\d{2}", montants)]
        brut, net = valeurs[0], valeurs[-1]
        somme += net
        retenue = round(brut - net, 2)
        ops.append(_operation(date, "DIVIDENDE", brut, nom, isin, _montant(quantite), frais=retenue, preuves=[f"{_fr(brut)} - {_fr(retenue)} = {_fr(net)}"] if retenue else [],
                              doutes=[] if retenue >= 0 else ["montants"]))
    if round(somme, 2) not in totaux or len(ops) != len(set(isins(texte))):
        for o in ops:
            o.update(sur=False, fiabilite=0.0, doutes=["total"])
    RELEVE.clear()
    RELEVE.update(courtier="", ignorees={}, nature="coupons")
    return ops


def _operations_ttf(texte):
    """Avis récapitulatif de la taxe sur les transactions financières (Fortuneo…) : par titre, base × taux = taxe."""
    if not re.search(r"recapitulatif de la taxe sur les\s+transactions financieres", plat(texte)):
        return None
    codes, ops = isins(texte), []
    for (isin, debut), fin in zip(codes, [p for _, p in codes[1:]] + [len(texte)]):
        bloc = texte[debut:fin]
        nombres = [_montant(x) for x in re.findall(r"\d{1,3}(?: \d{3})*,\d{2}(?!\d)", bloc)]
        taux, date = re.search(r"(\d,\d{1,3}) ?%", bloc), re.search(r"(\d{2})[-/.](\d{2})[-/.](\d{4})", bloc)
        juste = next(((b, t) for b in nombres for t in nombres if taux and b > t > 0 and abs(b * _montant(taux[1]) / 100 - t) <= 0.0101), None)
        nom = re.sub(r"^[^A-Za-zÀ-ÿ]+|\W*\($", "", texte[texte.rfind("\n", 0, debut) + 1:debut]).strip()
        if juste and date:
            ops.append(_operation(f"{date[1]}/{date[2]}/{date[3]}", "FRAIS", juste[1], f"Taxe sur les transactions financières {nom}",
                                  preuves=[f"{_fr(juste[0])} × {taux[1]} % = {_fr(juste[1])}"]))
        else:
            ops.append(_operation(f"{date[1]}/{date[2]}/{date[3]}" if date else None, "FRAIS", max(nombres, default=0.0), f"Taxe sur les transactions financières {nom}", doutes=["montants"]))
    RELEVE.clear()
    RELEVE.update(courtier="", ignorees={}, nature="ttf")
    return ops or None


def _versement_trade_republic(texte, t):
    """« Règlement du versement » de Trade Republic : l'argent déposé par carte, crédité sur le compte-espèces."""
    ligne = re.search(r"\b[A-Z]{2}\d{20}\s+(\d{2})[/.](\d{2})[/.](\d{4})\s+(\d[\d.,' ]*[.,]\d{2})\s*EUR", texte)
    if "trade republic" not in t or not re.search(r"reglement du versement|einzahlungsabrechnung|deposit settlement|regolamento del versamento|liquidacion del ingreso", t) or not ligne:
        return None
    RELEVE.clear()
    RELEVE.update(courtier="", ignorees={}, nature="versement")
    return [_operation(f"{ligne[1]}/{ligne[2]}/{ligne[3]}", "VERSEMENT", _montant(ligne[4]), "Versement par carte")]


def lire(texte):
    """Opérations d'un relevé de compte connu (même forme que lecteur_avis.lire), ou None si le document n'en est pas un."""
    texte = texte.translate(_ESPACES)
    t = plat(texte)
    if any(_ENTETE_DEGIRO.search(l) for l in t.split("\n")) and _LIGNE_DEGIRO.search(texte.split("\n", 1)[-1]) is None and "degiro" not in t:
        return None
    if any(_ENTETE_DEGIRO.search(l) for l in t.split("\n")):
        mouvements = _mouvements_degiro(texte)
        if any(m["montant"] is not None for m in mouvements):
            return _operations_degiro(mouvements)
    if "trade republic" in t and any(_ENTETE_TR.match(l.strip()) for l in t.split("\n")):
        return _operations_trade_republic(texte)
    return _operations_ttf(texte) or _operations_coupons(texte) or _versement_trade_republic(texte, t)


def en_ligne(o):
    """Opération -> ligne de tableau (ENTETE)."""
    return [o["date"] or "", o["sens"] or "", o["isin"], o["libelle"], _texte_nombre(o["quantite"]) if o["quantite"] and o["sens"] != "DIVIDENDE" else "", _texte_nombre(o["cours"]) if o["cours"] else "",
            o["devise"], _texte_nombre(o["frais"]) if o["frais"] else "", _texte_nombre(o["montant"])]
