"""
lecteur_avis.py — Lecture universelle d'un avis d'opéré, sans règle par banque.

Un avis d'opéré dit toujours la même chose : une date, un sens, un titre, une quantité, un cours, un montant
brut, des frais, un montant net. Les mots et la mise en page changent d'une banque et d'un pays à l'autre ; les
CALCULS, eux, ne changent pas. La lecture s'appuie donc sur deux choses vérifiables :

    1. le vocabulaire : chaque nombre reçoit un rôle probable d'après son intitulé (sur sa ligne, dans
       l'en-tête de sa colonne ou sur la ligne du dessus), en français, anglais, allemand, néerlandais,
       italien, espagnol, portugais, polonais et langues nordiques (LEXIQUE) ;
    2. l'arithmétique : quantité × cours = montant brut (au centime, au besoin par le taux de change, en
       pourcentage pour une obligation, en pence à Londres), puis brut ± frais ± taxes = montant net.

Chaque lecture garde ses preuves (« 53 × 25,295 = 1 340,64 ») et une confiance ; en dessous du seuil, rien
n'est enregistré sans que l'utilisateur ait relu la fiche. Aucune donnée ne quitte l'ordinateur.
"""

import bisect
import copy
import datetime
import functools
import itertools
import math
import re
import unicodedata

# ----------------------------------------------------------------------
# 1. Texte : espaces, accents, lettres espacées
# ----------------------------------------------------------------------
_ESPACES = dict.fromkeys(map(ord, "\u00a0\u202f\u2009\u2007\u2002\u2003\u200a\u2005\u2006\u3000\t"), " ")
_ESPACES.update({ord("−"): "-", ord("–"): "-", ord("’"): "'", ord("´"): "'", ord("`"): "'", ord("\r"): None})
DEVISES = ("EUR USD GBP GBX CHF JPY CAD AUD HKD DKK SEK NOK PLN CZK HUF SGD NZD ZAR INR TRY MXN BRL KRW TWD CNY CNH ILS "
           "THB RON BGN ISK RUB AED SAR IDR MYR PHP CLP").split()
SYMBOLES = {"€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR"}
_CODES = "|".join(DEVISES)


def plat(texte):
    """Minuscules sans accents, pour chercher des mots (« Stück » -> « stuck », « Montant réglé » -> « montant regle »)."""
    t = texte.replace("ß", "ss").replace("ẞ", "ss").replace("ø", "o").replace("Ø", "o").replace("ł", "l").replace("Ł", "l")
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c)).lower()
    if "{" in t or "}" in t:                       # vieux codage allemand : « St}ck », « Gesch{ft »
        t = re.sub(r"(?<=[a-z])\{|\{(?=[a-z])", "a", re.sub(r"(?<=[a-z])\}|\}(?=[a-z])", "u", t))
    return t


def resserrer(ligne):
    """« K u r s w e r t : 2 4 , 9 6 » -> « Kurswert : 24,96 » : certaines banques espacent les lettres."""
    mots = ligne.split(" ")
    seuls = [m for m in mots if len(m) == 1]
    if len(mots) < 6 or len(seuls) < 0.45 * len([m for m in mots if m]) or sum(m.isalpha() for m in seuls) < 4:
        return ligne
    ligne = re.sub(r"(?<!\S)(\S)((?: \S){2,})(?!\S)", lambda m: (m[1] + m[2]).replace(" ", ""), ligne)
    ligne = re.sub(r"(St\.|Stk\.?|STK|ST|:|%)(?=\d)", r"\1 ", ligne)
    return re.sub(r"(?<=[\d.,:/]) {1,3}(?=[\d.,:/])", "", ligne) if re.search(r"\d ? ? ?[.,] ? ? ?\d", ligne) else ligne


# Mots des avis d'opéré, pour décoller ceux que la reconnaissance de caractères écrit sans espace (RapidOCR : « Montantnet »).
# Une langue à la fois : « Bruttodividende » n'est pas « brut », « to », « dividende ».
_MOTS_FRANCAIS = frozenset("""a achat achats acompte acomptes action actions an annee au aux avec avis avons banque belge bourse brut change client code commission comptant compte
contre contrevaleur contrevalorisation cotation coupon coupons cours courtage couru courus crds credit credite crediter csg cto d' date de debit
debite debiter des designation detachement detail devise devises divers dividende dividendes dont droit droits du en entree espece especes et
etranger euro euros ex execute executee execution externe externes financiere financieres frais garde heure hors impot interets isin jour jours l' la
le les libelle lieu limite livraison locale marche mise mobilier mois montant montants moyen n' nature negociation negocie negociee net nette nom
nombre nominal nominatif nos nouveau numero obligation obligations operation operations opere ordinaire ordre page paiement par part parts payer pea
percu periode place plus porteur pour precompte prelevement prelevements prix qte quantite rachat recapitulatif reference regle reglement regler
regularisation releve remboursement retenue revenu revenus sens service sociaux solde source souscription srd sur taux taxe taxes tenue terme timbre
titre titres total transaction transactions ttf tva type unitaire valeur valeurs value vente ventes versement virement vos votre""".split())
_MOTS_ANGLAIS = frozenset("""account amount bought buy client code commission confirmation consideration costs currency date description dividend dividends due duty exchange
fees gross market net number of order paid per price purchase quantity rate received sale security sell settlement share shares sold stamp tax the
time to total trade transaction transactions type unit units value""".split())
_PAYS_COURANTS = frozenset("AT AU BE BM BR CA CH CN CY DE DK ES FI FR GB GG HK IE IL IN IT JE JP KR KY LU MX NL NO PL PT SE US VG ZA".split())
_COLLES = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*['’]?")
_CODE = re.compile(r"[A-Z]{2}[A-Z0-9]{9}\d")
_DATE_COLLEE = re.compile(r"(?i)(?<!\d)(\d{1,2}) ?(janvier|f[eé]vrier|mars|avril|mai|juin|juillet|ao[uû]t|septembre|octobre|novembre|d[eé]cembre) ?((?:19|20)\d\d)(?!\d)")


def _mots_connus(mot):
    """Découpage d'un mot en mots des avis (« Montantnet » -> Montant, net), le plus court ; None si une partie est inconnue."""
    nu = plat(mot).replace("’", "'")
    if nu in _MOTS_FRANCAIS or nu in _MOTS_ANGLAIS:
        return [mot]
    for connus in (_MOTS_FRANCAIS, _MOTS_ANGLAIS) if len(nu) == len(mot) else ():
        meilleurs = {0: []}                                  # fin du morceau -> découpage le plus court jusque-là
        for fin in range(1, len(nu) + 1):
            for debut in range(max(0, fin - 16), fin):
                if debut in meilleurs and nu[debut:fin] in connus and (fin not in meilleurs or len(meilleurs[debut]) + 1 < len(meilleurs[fin])):
                    meilleurs[fin] = meilleurs[debut] + [mot[debut:fin]]
        if len(nu) in meilleurs and sum(len(x) == 1 for x in meilleurs[len(nu)]) < 2:
            return meilleurs[len(nu)]
    return None


def _decoller(m):
    """« ACHATAUCOMPTANT » -> « ACHAT AU COMPTANT », « Prix172,46 » -> « Prix 172,46 » : seulement pour une suite de mots connus."""
    mot, texte = m[0], m.string
    mots = _mots_connus(mot) if len(mot) >= 3 or mot in ("le", "du", "au") else None                  # jamais « DE » : « IBAN DE36 3955… »
    if not mots or len(mots) > 1 and len(mot) < 7 or _CODE.match(texte, m.start()):
        return mot
    avant = m.start() > 0 and texte[m.start() - 1].isdigit() and len(mot) >= 3 and not UNITES.match(" " + mot)          # « 21SHARES » est une société
    return " " * avant + " ".join(mots).replace("' ", "'").replace("’ ", "’") + " " * texte[m.end():m.end() + 1].isdigit()


def detacher_isins(texte):
    """« COMPTANTFR0013380607AM » -> « COMPTANT FR0013380607 AM » : la clé de contrôle et le pays désignent le code."""
    return re.sub(r"[A-Z0-9]{13,}", _detacher_isin, texte)


def _detacher_isin(m):
    mot = m[0]
    for i in range(1, len(mot) - 11):
        code, suite = mot[i:i + 12], mot[i + 12:i + 13]
        if (mot[i - 1].isalpha() and not suite.isdigit() and _CODE.fullmatch(code) and code[:2] in _PAYS_COURANTS and (code[:2] != "DE" or code[2:5] == "000")
                and sum(c.isdigit() for c in code) >= 5 and _cle_isin_juste(code)):
            return f"{mot[:i]} {code} {mot[i + 12:]}"
    return mot


def preparer(texte):
    """Texte prêt à lire : espaces ordinaires, lettres resserrées, mots, devises et unités détachés les uns des autres."""
    t = texte.translate(_ESPACES)
    if len(re.findall(r"\S {2}(?=\S)", t)) > 0.6 * len(re.findall(r"\S +(?=\S)", t)):
        t = t.replace("  ", " ")                             # reconnaissance de caractères : tous les espaces sont doublés
    t = "\n".join(resserrer(l) for l in t.split("\n"))
    # reconnaissance de caractères : « Quantité:5 », « Dated'exécution:04/03/2024 », « Netàdébiter5194,49 », « le15décembre2023sur »
    t = _DATE_COLLEE.sub(r" \1 \2 \3 ", detacher_isins(t))
    t = re.sub(r"(?<!\d):(?=[+\-]?\d)", ": ", _COLLES.sub(_decoller, t))
    t = re.sub(r"(?<=[^\W\d_]{3})(?=\d{1,3}(?: ?\d{3})*[.,]\d\d(?!\d))", " ", t)
    t = re.sub(r"(?i)\b((?:achat|vente|rachat|souscription|purchase|sale) (?:de|of)) ?(\d{1,6})(?!shares)(?=[^\W\d_]{3})", r"\1 \2 ", t)
    # « Market-OrderKauf am », « Market-OrderCompra » : mots collés à l'extraction
    t = re.sub(r"(?<=[a-zà-ÿ])(?=(?:Achat|Vente|Kauf|Verkauf|Compra|Venta|Acquisto|Vendita|Koop|Verkoop|Aankoop|Buy|Sell)\b)", " ", t)
    t = re.sub(r"(?<=\d{4})(?=(?:ACHAT|VENTE)[A-Z])|(?<=ACHAT)(?=COMPTANT|SRD)|(?<=VENTE)(?=COMPTANT|SRD)", " ", t)        # reconnaissance de caractères
    t = re.sub(r"\b(?:US|U\.S\.) ?\$", "USD ", t)
    t = re.sub(r"\bHK ?\$", "HKD ", t)
    t = re.sub(r"\b(?:C|CA|CAD) ?\$", "CAD ", t)
    t = re.sub(r"\b(?:A|AU|AUD) ?\$", "AUD ", t)
    t = re.sub(rf"\b({_CODES})(?=[+\-]?\d)", r"\1 ", t)
    t = re.sub(rf"(?<=\d)({_CODES})\b", r" \1", t)
    t = re.sub(r"(?:(?<=\d[.,]\d\d)|(?<=\d[.,]\d{3})|(?<=\d[.,]\d{4}))(?=[A-Za-zÀ-ÿ]{3,})", " ", t)      # « 2,04Quellensteuer »
    return re.sub(r"(?<=\d)(Stk|Stck|St|Stück|Anteile?|titres?|parts?|shares?)\b", r" \1", t)


# ----------------------------------------------------------------------
# 2. Dates (chiffres ou mois en lettres, onze langues, ordre américain)
# ----------------------------------------------------------------------
MOIS = {}
for _n, _noms in enumerate((
        "janvier janv jan january januar januari jaenner janner gennaio gen enero ene janeiro styczen stycznia sty",
        "fevrier fevr fev feb february februar februari febbraio febrero fevereiro luty lutego lut",
        "mars mar march marz maerz mrz maart mrt marzo marco marzec marca marts",
        "avril avr apr april aprile abril abr kwiecien kwietnia kwi",
        "mai may mei maggio mag mayo maio maj maja",
        "juin jun june juni giugno giu junio junho czerwiec czerwca cze",
        "juillet juil jul july juli luglio lug julio julho lipiec lipca lip",
        "aout aug august augustus augusti agosto ago sierpien sierpnia sie",
        "septembre sept sep september settembre set septiembre setembro wrzesien wrzesnia wrz",
        "octobre oct october oktober okt ottobre ott octubre outubro out pazdziernik pazdziernika paz",
        "novembre nov november noviembre novembro listopad listopada lis",
        "decembre dec december dezember dez dicembre dic diciembre dezembro desember grudzien grudnia gru"), 1):
    MOIS.update(dict.fromkeys(_noms.split(), _n))
_MOIS = "|".join(sorted(MOIS, key=len, reverse=True))
MOTIF_DATES = re.compile(
    r"(?<![\d.])(?:(?P<j>\d{1,2})[/.\-](?P<m>\d{1,2})[/.\-](?P<a>\d{4})(?!\d)"
    r"|(?P<j5>\d{1,2})(?P<sep>[/.\-])(?P<m5>\d{1,2})(?P=sep)(?P<a5>\d{2})(?![\d.,/])"
    r"|(?P<a2>\d{4})[\-/.](?P<m2>\d{2})[\-/.](?P<j2>\d{2})(?!\d)"
    rf"|(?P<j3>\d{{1,2}})(?:er|st|nd|rd|th)?\.?[\s\-/]{{0,2}}(?:de\s+)?(?P<m3>{_MOIS})(?![a-z])\.?[\s\-/,]{{0,2}}(?:de\s+|of\s+)?(?P<a3>\d{{4}}|\d{{2}}(?![\d:.,]))"
    rf"|(?P<m4>{_MOIS})(?![a-z])\.?\s*(?P<j4>\d{{1,2}})(?:st|nd|rd|th)?,?\s+(?P<a4>\d{{4}}))", re.IGNORECASE)
_AMERICAIN = re.compile(r"\bSIPC\b|\bFINRA\b|\bCUSIP\b|\bIRS\b|social security|trade confirmation.*new york", re.IGNORECASE)


def _plat_meme_longueur(texte):
    """Même texte sans accents, même longueur : les positions trouvées valent pour l'original."""
    return "".join((unicodedata.normalize("NFKD", c)[:1] or c) for c in texte)


@functools.lru_cache(maxsize=256)
def dates(texte):
    """[(date « JJ/MM/AAAA », début, fin, ce qui précède sur la ligne)] dans l'ordre du texte. L'ordre américain
    (mois d'abord) n'est retenu que si le document le prouve (« 04/28/2026 ») ou vient des États-Unis."""
    trouvees, chiffres = [], []
    for m in MOTIF_DATES.finditer(_plat_meme_longueur(texte)):
        g = m.groupdict()
        try:
            if g["j"] or g["j5"]:
                a, b, an = int(g["j"] or g["j5"]), int(g["m"] or g["m5"]), int(g["a"] or g["a5"])
                separateur = m[0][len(g["j"] or g["j5"])]
                chiffres.append((a, b, separateur))
                jma = [a, b, an, separateur == "/"]
            elif g["a2"]:
                jma = [int(g["j2"]), int(g["m2"]), int(g["a2"]), False]
            elif g["j3"]:
                jma = [int(g["j3"]), MOIS[plat(g["m3"])], int(g["a3"]), False]
            else:
                jma = [int(g["j4"]), MOIS[plat(g["m4"])], int(g["a4"]), False]
        except (KeyError, ValueError):
            continue
        jma[2] += 2000 if jma[2] < 100 else 0
        trouvees.append((jma, m.start(), m.end()))
    barres = [(a, b) for a, b, s in chiffres if s == "/"]
    americain = barres and all(a <= 12 for a, _ in barres) and (any(b > 12 for _, b in barres) or bool(_AMERICAIN.search(texte)))
    resultat = []
    for (j, mo, a, echange), debut, fin in trouvees:
        if americain and echange:
            j, mo = mo, j
        if 1 <= j <= 31 and 1 <= mo <= 12 and 1980 <= a <= 2100:
            debut_ligne = texte.rfind("\n", 0, debut) + 1
            resultat.append((f"{j:02d}/{mo:02d}/{a}", debut, fin, texte[debut_ligne:debut]))
    return resultat


# ----------------------------------------------------------------------
# 3. Vocabulaire : le rôle d'un nombre d'après son intitulé (minuscules, sans accents)
# ----------------------------------------------------------------------
# L'ordre compte : à une même position, la première expression qui convient l'emporte (« kurswert » avant « kurs »,
# « devisenkurs » avant « kurs », « montant net » avant « montant »).
LEXIQUE = [
    ("IGNORE", r"limit\w*|stop\w*|verlusttopf|verrechnungstopf|sparer\W?pausch\w*|freistellung\w*|bemessungsgrundlage\w*|"
               r"steuerlich\w*|(?:kapitalertrags?)?steuerpflicht\w*|anschaffungs\w*|veraus?serungs\w*|kapst\W?pflicht\w*|zu versteuern\w*|"
               r"anrechenbar\w*|jahressteuer\w*|einkunfte\w*|teilfreistellung|vorabpauschale|berechnungsgrundlage|"
               r"year to date|\bytd\b|cumul\w*|plus.?value\w*|moins.?value\w*|gain\w*|gewinn\w*|verlust\w*|"
               r"ancien solde|nouveau solde|\bsolde\b|\bsaldo\b|\bbalance\b|kontostand|"
               r"laufende kosten|kosteninformation\w*|geschatzt\w*|estimat\w*|rendite\w*|"
               r"konto\w*|compte\b|account\w*|depot\W?(?:nr|nummer|konto)\w*|telefon|tel\b|phone|fax\b|iban\b|bic\b|blz\b|plz\b|"
               r"referenz\w*|reference\w*|\bref\b|order\W?(?:nr|no|id|number|nummer)\w*|auftrags\W?(?:nr|nummer)\w*|vorgangs\w*|geschaftsnummer|"
               r"rechnungs\W?nummer|kunden\w*|client\b|customer\w*|seite\b|page\b|pagina\b|strasse\b|postfach|hrb\b|siren\b|siret\b|rcs\b|"
               r"capital social|ust\W?id\w*|code postal|filnr|filiale|nr\.|n°|numero de (?!titulos|titres|parts|actions|acciones|azioni|quote|participac)|handelsregister|steuer\W?(?:nr|nummer)|§"),
    ("CHANGE", r"contre.?valorisation en \w+|devisen\W?(?:mittel|brief|geld)?kurs\w*|dev\.?\W{0,2}kurs\w*|umrechnungs\w*|umrechn\w*|umg\. z\w*|wechselkurs\w*|exchange rate|fx rate|\bfx\b|"
               r"conversion rate|currency rate|taux de (?:change|conversion)|cours de (?:change|conversion)|cours du change|(?<![a-z])change\b|"
               r"tipo de cambio|cambio\b|tasso di cambio|wisselkoers\w*|valutakurs\w*|vaxelkurs\w*|vaxlingskurs\w*|kurs walut\w*|"
               r"(?:[a-z]{3} ?/ ?eur|eur ?/ ?[a-z]{3}|[a-z]{3} ?/ ?chf|chf ?/ ?[a-z]{3}|[a-z]{3} ?/ ?usd|usd ?/ ?[a-z]{3})\b"),
    ("REMISE", r"bonifi\w*|\w*nachlass\w*|rabatt\w*|\w*reduktion\w*|remises?\b|ristourne\w*|discount\w*|rebate|descuento|sconto|korting|kursabschlag|rabat\b"),
    ("COUPON", r"coupons? cour(?:u|us)|interets? cour(?:u|us)|stuckzins\w*|zinsbetrag|accrued interest|bond accrued|\brateo?\b(?= )|cupon corrido|"
               r"opgelopen rente|marchzins\w*"),
    ("TAXE", r"tax(?:e|es) sur (?:les? |l')?\w+(?: (?:de|des|du) \w+| financieres?)?|kapitalertragste?uer\w*|abgeltungs?steuer\w*|solidaritats\w*|kirchensteuer\w*|quellenst\w*|verrechnungssteuer|"
             r"finanztransaktion\w*|umsatzabgabe\w*|umsatzstempel|stempel\w*|\bkest\b|eidg\w* (?:abgabe\w*|umsatz\w*|stempel\w*)|umsatzsteuer|mwst\b|mehrwertsteuer|steuern?\b|"
             r"withholding tax|tax withheld|backup withholding|stamp dut\w*|stamp tax|\bgst\b|\bhst\b|\bvat\b|\bptm\b|levy\b|tax(?:es)?\b|"
             r"\bttf\b|taxes?\b|\btva\b|impots?\b|prelevements?\b|precompte\w*|retenue\w*|\bcsg\b|\bcrds\b|droits de timbre|"
             r"retencion\w*|ritenut\w*|impost[ae]\w*|bollo\b|\btobin\b|\biva\b|beurs(?:taks|belasting)|roerende voorheffing|bronbelasting|dividendbelasting|"
             r"belasting\w*|\btob\b|podatek\w*|udbytteskat|skatte?\b|kallskatt|kildeskatt"),
    ("FRAIS", r"courtage\w*|commissioni?\w*|kommission\w*|provision\w*|frais\b|fees?\b|costs?\b|charges?\b|brokerage|"
              r"\w*gebuhr\w*|\w*entgelt\w*|\w*spesen|\w*kosten\w*|ausgabeaufschlag|agio\b|handelsplatz\w*|clearstream|regulierung\w*|"
              r"mindermengen\w*|zuschlag|pauschale|abwicklung\w*|comision\w*|corretaje\w*|gastos\b|canon\b|canones|spese\b|"
              r"transactiekosten|makelaarsloon|kurtage|kurtasje|courtagekosten|prowizj\w*|oplat\w*|omkostning\w*|gebyr\w*|avgift\w*|"
              r"droits? d'entree|droits? de garde|service charge|dealing charge|porto\b"),
    ("NET", r"ausmachender betrag|endbetrag|end betrag|zu ihren? (?:lasten|gunsten)|zu (?:lasten|gunsten)|netto\w*|gesamtbetrag|gesamtsumme|gesamt\b|"
            r"abrechnungsbetrag|auszahlungsbetrag|zahlbetrag|buchungsbetrag|uberweis\w*|belastung\w*|gutschrift(?:sbetrag)?|"
            r"montant net\w*|net (?:a|en) (?:votre|vos|payer|debiter|crediter|recevoir)\w*|net\b|total (?:net|debit|credit|due|amount|cost|payable)|"
            r"(?:net )?proceeds|settlement amount|amount (?:due|payable|debited|credited)|montant (?:total|regle|debite|credite|preleve)|"
            r"(?:au|a) (?:votre|vos) (?:debit|credit)|debite?\b|credite?\b|totale?s?\b|totaal\b|te (?:betalen|ontvangen)|"
            r"importe (?:total )?(?:neto|liquido)|importe total(?! brut)|(?:importe )?liquido|importo (?:netto|totale)|a (?:vostro|suo) (?:debito|credito)|suma\b|razem\b|belob i alt|total(?!energ)\w*"),
    ("BRUT", r"\w*kurswert\w*|markt?wert|handelswert|borsenwert|gegenwert|brutto\w*|montant brut\w*|brut\b|gross\w*|consideration|principal\b|"
             r"market value|trade value|contract value|controvalore|importe (?:total )?(?:bruto|efectivo)|efectivo|nominalwert|"
             r"zwischensumme|sub.?total|sous.?total|valeur (?:brute|boursiere|de marche)|montant\b|valeur\b|value\b|amount\b|ammount|"
             r"betrag\b|bedrag\b|importe\b|importo\b|valor\b|kwota|belop\w*|belob\w*|wert\b|wartosc|ordervolumen|investi\w*|anlagebetrag|auszahlung"),
    ("NOM", r"registered sh\w*|common (?:stock|shares?)|ordinary sh\w*|bearer sh\w*|preferred sh\w*|(?:inhaber|namens|vorzugs|stamm|genuss)\W{0,2}(?:aktien?|anteile?)|"
            r"actions? (?:port|nom|au porteur|nominati|ordinaire|privilegi)\w*|shares? (?:o\.? ?n|class|cl\b)|anteile? (?:o\.|an\b)|reg\.? ?sh\w*|\bact\. ?(?:port|nom)"),
    ("QTE", r"stuckzahl|stucke?\b|\bstk\b|\bstck\b|\bst\b\.?|anzahl\w*|nominale?\b|nominal\b|nennwert|menge\b|anteile?\b|"
            r"(?:depot)?bestand\w*|quantit\w*|\bqte\b|\bqty\b|\bqt\b|nombre\w*|\bnbre?\b|nb (?:titres|parts|actions)|(?<![a-z])(?:parts?|titres?|actions?)\b|"
            r"shares?\b|units?\b|aantal\w*|cantidad\w*|titulos?\b|acciones\b|participaciones\b|\bn\. (?:quote|azioni|titoli)|quote\b|azioni\b|titoli\b|"
            r"antal\b|ilosc\w*|liczba\w*|zugang|abgang|gekauft|verkauft|kauf\b|verkauf\b|achat\b|vente\b|bought|sold|buy\b|sell\b|"
            r"compra\b|venta\b|acquisto|vendita|aankoop|verkoop|koop\b|kob\b|salg\b|kop\b"),
    ("COURS", r"ausfuhrungs\W?kurs\w*|kurs(?!datum|wert)\w*|cours\b|prix\b|price\w*|\w*preis\w*|precio\w*|prezzo\w*|koers\w*|cena\b|cotation|"
              r"\bnav\b|valeur liquidative|\bvl\b|nettoinventarwert|anteils?wert|zu je|\bzu\b|(?<![a-z])a ?$|@|\bat\b|\bje\b|pro (?:stuck|st|anteil|aktie)\w*|p\.? ?st(?:k|uck)?\b|"
              r"per (?:share|unit)|par (?:action|part|titre)|unitaire|\baan\b|pro\b|dividenden?satz|zinssatz|rate\b|satz\b"),
    ("REVENU", r"\w*dividende\w*|dividendo\w*|dividends?\b|\w*ausschuttung\w*|ertragnis\w*|\w*ertrag\w*|zins(?!satz)\w*|coupons?\b|kupon\w*|distribution|"
               r"dywidend\w*|udbytte\w*|utdelning\w*|cedola|provento"),
]
_LEXIQUE = re.compile("|".join(f"(?P<{role}>{motif})" for role, motif in LEXIQUE))
UNITES = re.compile(r" ?(?:(?:stucke?|stk|stck|st|tit|anteile?|shares?|shs|units?|parts?|titres?|actions?|pcs?|pce|pz|azioni|quote|titoli|titulos?|acciones|"
                    r"participaciones|aandelen|stuks?|antal|aktier|aksjer|szt|uds?|droits?|bons?|aktien|fondsanteile?)\b|titre\(s\)|x (?=[a-z]))", re.IGNORECASE)


def roles_du_texte(texte):
    """[(rôle, position)] des mots connus d'un intitulé, dans l'ordre."""
    return [(m.lastgroup, m.start()) for m in _LEXIQUE.finditer(plat(texte)) if m.lastgroup != "NOM"]


def _roles_entete(ligne):
    """Rôles d'une ligne d'en-têtes de colonnes ; « Valeur » y désigne le titre si une colonne « Montant » existe."""
    trouves = [(m.lastgroup, m[0]) for m in _LEXIQUE.finditer(plat(ligne)) if m.lastgroup != "NOM"]
    if sum(role in ("BRUT", "NET") for role, _ in trouves) > 1:
        trouves = [(role, mot) for role, mot in trouves if mot not in ("valeur", "valor", "value", "wert")]
    return trouves


# ----------------------------------------------------------------------
# 4. Nombres : toutes les lectures possibles, avec leur rôle probable
# ----------------------------------------------------------------------
class Nombre:
    __slots__ = ("valeur", "debut", "fin", "ligne", "ecrit", "signe", "devise", "unite", "pct", "roles", "decimales", "malus", "seul", "pence", "datee")

    def __init__(self, **champs):
        for nom in self.__slots__:
            setattr(self, nom, champs.get(nom))

    def role(self, nom):
        return self.roles.get(nom, 0.0)

    def __repr__(self):
        return f"<{self.ecrit} l{self.ligne} {self.devise or ''} {self.roles}>"


_NB = re.compile(r"(?<![\w.,/:'])(?P<s>[+\-(])? ?(?P<n>\d{1,3}(?:[.,']\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?|[.,]\d+)"
                 r"(?P<f> ?[+\-](?![\w\d])|\))?(?![\w/:']|[.,]\d)")
_MASQUES = [re.compile(r"\b[A-Z]{2}[A-Z0-9]{9}\d\b"),                                       # ISIN
            re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,4})?\b"),        # IBAN
            re.compile(r"\+\d{2,3}[\d ()/\-]{6,}|\b0\d(?:[ .\-]\d{2}){4}\b|\b0 ?[89]\d{2}(?:[ .]\d{3}){2}\b"),                 # téléphone
            re.compile(r"\b\d{1,2}[:.]\d{2}[:.]\d{2}(?:[:.,]\d+)?\b(?! ?(?:EUR|USD|CHF|%))|\b\d{1,2}:\d{2}\b(?: ?Uhr)?"),   # heures
            re.compile(r"\b\d+/\d+(?:/\d+)?\b"), re.compile(r"\b[\w.\-]+@[\w.\-]+\b|\bwww\.\S+|https?://\S+")]
# mentions légales du bas de page : capital, immatriculation, « TVA 69 351 058 151 », service client… aucun montant de l'opération
_MENTIONS_LEGALES = re.compile(r"\bcapital (?:social )?de\b|\brcs\b|\bsiren\b|\bsiret\b|\borias\b|registre du commerce|\btva (?:intracommunautaire|(?:n° ?)?(?:fr ?)?\d{2} ?\d{3} ?\d{3} ?\d{3})|"
                               r"service clients?\b|service clientele|du lundi au (?:vendredi|samedi)|\bcedex\b|handelsregister|amtsgericht|\bhrb \d|registered (?:office|in england)|company (?:number|no\b)|registro (?:delle imprese|mercantil)")
_IDENTIFIANT = re.compile(r"(?:\bnr\b\.?|\bn°|\bno\b\.?|number|nummer|numero|\bid\b|compte|konto|account|depot|reference|referenz|"
                          r"\bref\b\.?|iban|bic|siren|siret|telefon|telephone|\btel\b\.?|\bfax\b|rcs|§|\bhrb\b|postfach|\bbp\b|seite|page|blz|"
                          r"\bpin\b|auftrag|vorgang|cusip|sedol|wkn|valoren?)[ \t:°#.\-()]{0,6}$")


def _style(texte):
    """Séparateur décimal du document : « , », « . » ou None (les deux, ou aucun indice). Un nombre suivi ou précédé
    d'une devise compte double."""
    votes = {",": 0, ".": 0}
    for m in re.finditer(rf"((?:\b(?:{_CODES})|[€$£]) ?-?)?(?<![\d.,'])(\d[\d.,']*[.,]\d+)(?![\d.,])( ?-?(?:(?:{_CODES})\b|[€$£%]))?", texte):
        n = m[2]
        sep = "," if n.rfind(",") > n.rfind(".") else "."
        dec = len(n) - n.rfind(sep) - 1
        if dec == 3 and len(re.findall(r"[.,]", n)) == 1:
            continue                                         # « 3,512 » : ambigu, ne vote pas
        votes[sep] += 2 if m[1] or m[3] else 1
    if votes[","] >= 2 * votes["."] and votes[","]:
        return ","
    return "." if votes["."] >= 2 * votes[","] and votes["."] else None


def _lectures(ecrit, style):
    """[(valeur, malus)] : « 3,512 » vaut 3,512 ou 3 512 selon le document."""
    nu = ecrit.replace("'", "")
    points, virgules = nu.count("."), nu.count(",")
    if points and virgules:
        decimale = "." if nu.rfind(".") > nu.rfind(",") else ","
        if nu.count(decimale) > 1:
            return []                                        # « 0.001.130,17 » mal découpé : illisible
        return [(float(nu.replace("," if decimale == "." else ".", "").replace(",", ".")), 0)]
    if not points and not virgules:
        return [(float(nu), 0)]
    sep = "." if points else ","
    if (points or virgules) > 1:
        return [(float(nu.replace(sep, "")), 0)]
    entier, _, dec = nu.partition(sep)
    if not dec.isdigit():
        return []
    lectures = [(float(f"{entier or 0}.{dec}"), 0 if style in (sep, None) else 0.5)]
    if len(dec) == 3 and 0 < len(entier) <= 3 and entier != "0" and "'" not in ecrit:
        milliers = float(entier + dec)
        lectures = [(lectures[0][0], 0 if style == sep else 1.5), (milliers, 0 if style and style != sep else 1.5)]
    return lectures


def _langue_a_espaces(texte):
    """Les milliers sont-ils séparés par des espaces (« 1 440,00 ») ? Vrai pour le français, le polonais, le suédois…"""
    return bool(re.search(r"(?<![\d.,])\d{1,3} \d{3}[.,]\d{2}\b", texte)) and not re.search(r"\d\.\d{3},\d{2}\b", texte)


def nombres(texte):
    """Tous les nombres candidats du texte préparé, chacun avec son rôle probable (voir LEXIQUE)."""
    masque, les_dates = list(texte), dates(texte)
    for _, debut, fin, _ in les_dates:
        masque[debut:fin] = " " * (fin - debut)
    for motif in _MASQUES:
        for m in motif.finditer("".join(masque)):
            masque[m.start():m.end()] = " " * (m.end() - m.start())
    propre = "\n".join(" " * len(ligne) if _MENTIONS_LEGALES.search(plat(origine)) else ligne for ligne, origine in zip("".join(masque).split("\n"), texte.split("\n")))
    style, espaces = _style(propre), _langue_a_espaces(propre)
    lignes, position, resultat = propre.split("\n"), 0, []
    originales = texte.split("\n")
    entetes = [_roles_entete(l) if not _NB.search(m) else None for l, m in zip(originales, lignes)]
    for i, ligne in enumerate(lignes):
        trouves = list(_NB.finditer(ligne))
        precedent, avant_pct = 0, ""
        de_la_ligne, paires = [], set()
        for k, m in enumerate(trouves):
            avant = originales[i][precedent:m.start("n")]
            suivant = trouves[k + 1].start() if k + 1 < len(trouves) else len(ligne)
            apres = originales[i][m.end("n"):min(suivant, m.end("n") + 18)]
            precedent = m.end("n")
            avant, avant_pct = avant_pct + avant, ""
            if re.match(r" ?[+\-]? ?(?:%|v\. ?h\.)", apres):
                avant_pct = avant + " "                       # « TVA 20,00 % EUR 0,17 » : la TVA est le montant qui suit
            ecrit = m["n"]
            chiffres = re.sub(r"\D", "", ecrit)
            sans_decimale = not re.search(r"[.,]\d{1,2}$|[.,]\d{4,}$", ecrit)
            if re.match(r"0\d", ecrit) or sans_decimale and (len(chiffres) >= 9 or (len(chiffres) >= 4 and ecrit.isdigit() and _IDENTIFIANT.search(plat(avant)))):
                continue                                     # numéro de compte, de référence…
            variantes = [(ecrit, m.end("n"))]
            # milliers séparés par des espaces : « 1 440,00 » (et aussi « 1 » puis « 440,00 »)
            if re.fullmatch(r"\d{1,3}", ecrit):
                groupe, fin = ecrit, m.end("n")
                for s in trouves[k + 1:]:
                    if s.start("n") != fin + 1 or s["s"] or not re.fullmatch(r"\d{3}(?:[.,]\d+)?", s["n"]):
                        break
                    groupe, fin = groupe + s["n"], s.end("n")
                    variantes.append((groupe, fin))
                    if not groupe.isdigit():
                        break
            if re.match(rf" ?(?:{_CODES}) ?[/\-] ?(?:{_CODES})\b", originales[i][m.end("n"):m.end("n") + 12]) and re.search(r"[.,]\d{2,}", ecrit):
                paires.add(m.start("n"))                     # ce nombre est un taux ; la paire ne décrit pas le suivant
            devise_avant = re.search(rf"(?:\b({_CODES})|([€$£¥₹])) ?[+\-(]?$", avant.rstrip() + ("" if avant.endswith(" ") else ""))
            for v, (ecrit_v, fin_v) in enumerate(variantes):
                suite = originales[i][fin_v:fin_v + 18] if v else apres
                m_apres = re.match(rf" ?[+\-)]? ?(?:({_CODES})\b|([€$£¥₹]))", suite)
                pence = bool(re.match(r" ?p\b(?!\.? ?(?:st|a|s|m|u)\w*)|(?i:pence)", suite, re.IGNORECASE)) or "GBX" in (devise_avant[1] if devise_avant else "", m_apres[1] if m_apres else "")
                pct = bool(re.match(r" ?[+\-]? ?(?:%|v\. ?h\.)", suite))
                unite = bool(UNITES.match(plat(suite))) and not re.match(r" ?st\.? ?pfl", plat(suite))
                for valeur, malus in _lectures(ecrit_v, style):
                    if valeur <= 0:
                        continue
                    if len(variantes) > 1:                   # groupé ou séparé, selon l'usage du document
                        malus += (0 if v else 1.0) if espaces else (1.0 if v else 0)
                    de_la_ligne.append(Nombre(
                        valeur=valeur, debut=position + m.start("n"), fin=position + fin_v, ligne=i, ecrit=ecrit_v, malus=malus,
                        signe="-" if (m["s"] in ("-", "(") or (m["f"] or "").strip() in ("-", ")")) and not v else ("+" if m["s"] == "+" else ""),
                        devise=(m_apres[1] or SYMBOLES.get(m_apres[2])) if m_apres else None, unite=unite, pct=pct, pence=pence,
                        decimales=len(re.split(r"[.,]", ecrit_v)[-1]) if re.search(r"[.,]\d+$", ecrit_v) else 0,
                        roles={}, seul=(avant, devise_avant and (devise_avant[1] or SYMBOLES.get(devise_avant[2])))))
        for n in de_la_ligne:                                # la paire déjà attribuée au taux est retirée de l'intitulé suivant
            if any(position + a < n.debut for a in paires):
                n.seul = (_PAIRE.sub(" ", n.seul[0], count=1), n.seul[1])
        _attribuer_roles(de_la_ligne, i, originales, entetes)
        datee = len(ligne) and re.search(r"\d", originales[i]) and any(d <= position + len(ligne) and f >= position for _, d, f, _ in les_dates)
        for n in de_la_ligne:
            n.datee = bool(datee)
            if n.debut - position in paires:
                n.roles, n.devise = {"CHANGE": 3.0}, None
        resultat += de_la_ligne
        position += len(ligne) + 1
    _devises_avant_ou_apres(resultat)
    return resultat


def _devises_avant_ou_apres(liste):
    """« St. 5 EUR 86,00 EUR 430,00 » : chaque devise écrite entre deux nombres appartient à l'un des deux ; l'usage du
    document (devise avant ou après les montants) tranche."""
    avant = sum(1 for n in liste if n.seul[1] and not n.devise)
    apres = sum(1 for n in liste if n.devise and not n.seul[1])
    debuts = {}
    for n in liste:
        debuts.setdefault(n.ligne, []).append(n)
    for n in liste:
        if n.seul[1] and (not n.devise or avant >= apres):
            n.devise = n.seul[1]
        elif n.devise and avant > apres and any(m.seul[1] and 0 < m.debut - n.fin < 14 for m in debuts[n.ligne]):
            n.devise = n.seul[1]                             # la devise qui suit appartient au nombre suivant


def _attribuer_roles(liste, i, lignes, entetes):
    """Rôle de chaque nombre d'une ligne : son intitulé sur la ligne ; sinon l'en-tête de colonne ou la ligne du dessus."""
    sans_intitule = []
    for n in liste:
        paire = _PAIRE.search(n.seul[0])
        intitule = re.sub(rf"\b(?:{_CODES})\b|[€$£%]", " ", n.seul[0])
        trouves = roles_du_texte(intitule)
        if paire and not re.search(r"[^\W\d_]{3,}", re.sub(rf"\b(?:{_CODES})\b", " ", n.seul[0][paire.end():])):
            trouves.append(("CHANGE", 999))
        if trouves:
            for rang, (role, _) in enumerate(reversed(trouves)):      # le mot le plus proche du nombre compte le plus
                n.roles[role] = max(n.roles.get(role, 0), 3.0 if rang == 0 else 1.2)
        elif not re.search(r"[^\W\d_]{3,}", intitule):
            sans_intitule.append(n)
        if n.role("COUPON") and not n.pct and not n.unite:   # « Stückzinsen für 123 Tage nächster Zinstermin … EUR 51,25 »
            n.roles = {"COUPON": 3.0}
        if n.unite:
            n.roles["QTE"] = 4.0
    if not liste:
        return
    # « Zu Gunsten Konto 4406014003 Valuta 16.11.2023 EUR 1.024,05 » : le montant porté sur le compte bancaire
    ligne = plat(_ISIN.sub(" ", lignes[i]))
    if _LIGNE_DE_COMPTE.search(ligne) and not _PAS_LE_REGLEMENT.search(ligne):
        dernier = max((n for n in liste if n.decimales == 2 and not n.pct and not n.unite and n.malus < 1.5), key=lambda n: n.debut, default=None)
        for n in liste:
            if dernier is not None and n.debut == dernier.debut and max(n.role("FRAIS"), n.role("TAXE"), n.role("CHANGE"), n.role("COURS")) < 2.5:
                n.roles.pop("IGNORE", None)
                n.roles["COMPTE"] = 2.5 if n.devise or n.seul[1] else 1.2
    # en-tête de colonnes : une ligne de mots au-dessus, autant de rôles que de nombres (ou alignés à droite)
    spans = sorted({(n.debut, n.fin) for n in liste if n.malus < 1} or {(n.debut, n.fin) for n in liste})
    plus_longs = [s for s in spans if not any(o != s and o[0] <= s[0] and s[1] <= o[1] for o in spans)]
    for h in range(i - 1, max(-1, i - 6), -1):
        roles = entetes[h]
        if roles is None:
            if h < i - 1:
                break
            continue
        if not roles:
            continue
        colonnes = [r for r, _ in roles if r != "IGNORE"]
        colonnes = [r for k, r in enumerate(colonnes) if r != "NET" or k == 0 or colonnes[k - 1] != "NET"]            # « Montant net au débit de votre compte » : une colonne
        if len(colonnes) >= 2 and len(plus_longs) >= 2:
            decalage = len(colonnes) - len(plus_longs)
            if 0 < decalage <= 2:                            # des cases vides : la première et la dernière colonne restent sûres
                milieu = set(colonnes[1:-1])                 # « Montant brut, Commission, Frais, Montant net » : entre les deux, ce sont des frais
                for (debut, _), role in [(plus_longs[0], colonnes[0]), (plus_longs[-1], colonnes[-1])] + [(m, *milieu) for m in plus_longs[1:-1] if len(milieu) == 1]:
                    for n in liste:
                        if n.debut == debut:
                            n.roles[role] = max(n.roles.get(role, 0), 2.5)
            if decalage == 0 or -2 <= decalage < 0:
                for (debut, _), role in zip(plus_longs[-len(colonnes):] if decalage < 0 else plus_longs, colonnes):
                    for n in liste:
                        if n.debut == debut:
                            n.roles[role] = max(n.roles.get(role, 0), 3.0 if decalage == 0 else 1.5)
            break
        if len(set(colonnes)) == 1 and h == i - 1 and sans_intitule and len(plus_longs) == 1 and _que_des_valeurs(lignes[i]):
            for n in sans_intitule:
                n.roles[colonnes[0]] = max(n.roles.get(colonnes[0], 0), 2.5)
            break
    # « Date Quantité Informations sur la valeur » au-dessus de « 27/02/2024 1,02 AXA COURT TERME »
    if re.match(r"\s*\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4} \d", lignes[i]) and any(_DATE_QUANTITE.search(plat(lignes[h])) for h in range(max(0, i - 4), i)):
        premier = min(n.debut for n in liste)
        for n in liste:
            if n.debut == premier and not n.devise:
                n.roles = {"QTE": 3.0}
    for n in liste:
        if n.role("COURS") > 1.2 and not n.decimales and not n.devise and not n.seul[1] and not n.pct:
            n.roles["COURS"] = 1.0                           # un cours a presque toujours une devise ou des décimales
    # intitulés puis valeurs, en deux paquets de lignes : la k-ième valeur a le k-ième intitulé
    if sans_intitule and len(plus_longs) == 1:
        haut = i
        while haut > 0 and _que_des_valeurs(lignes[haut - 1]):
            haut -= 1
        rang, bas = i - haut, i
        while bas + 1 < len(lignes) and _que_des_valeurs(lignes[bas + 1]):
            bas += 1
        taille = bas - haut + 1
        if taille >= 2 and haut - taille >= 0 and all(entetes[k] for k in range(haut - taille, haut)):
            role = entetes[haut - taille + rang][-1][0]
            for n in sans_intitule:
                n.roles[role] = max(n.roles.get(role, 0), 2.5)


_DATE_QUANTITE = re.compile(r"(?:^|\b)(?:date|datum|fecha|data)(?: et heure)?\W{1,3}(?:quantite|qte|quantity|stuck|anzahl|cantidad|quantita|aantal)|execution quantite")
_LIGNE_DE_COMPTE = re.compile(r"\b(?:\w*kont(?:o|os|onr|onummer)|comptes?|account|a/c|rekening\w*|cuenta|conto|iban|konta)\b|\b[a-z]{2}\d{2}(?: ?[a-z0-9]{4}){3,7}")
_PAS_LE_REGLEMENT = re.compile(r"saldo|solde|balance|kontostand|kontoauszug|depotkonto\W|account (?:value|summary|total)")
_PAIRE = re.compile(rf"\b(?:{_CODES}) ?[/\-:] ?(?:{_CODES})\b|\b1(?:[.,]0+)? ?(?:{_CODES}) ?=")


def _que_des_valeurs(ligne):
    return bool(re.search(r"\d", ligne)) and not re.search(r"[^\W\d_]{4,}", re.sub(rf"\b(?:{_CODES})\b", "", ligne))


# ----------------------------------------------------------------------
# 5. L'arithmétique : quantité × cours = montant brut, brut ± frais = montant net
# ----------------------------------------------------------------------
_OBLIGATION = re.compile(r"\bobligation|\bbonds?\b|anleihe|\bo\.?a\.?t\b|emprunt|treasury|\bbund\b|bono\b|obbligazion|\bnotes?\b|"
                         r"schuldverschreibung|inhaber-?schuld|zinsschein|obligatie|pfandbrief", re.IGNORECASE)


def _tolerance(q, p, produit):
    """Écart admis entre quantité × cours et le montant : un centime, ou l'arrondi des nombres affichés."""
    if produit < 0.6:
        return max(0.0056, 0.0101 - produit)                 # 16 droits à 0,0001 € : débités 0,01 €
    arrondi = q.valeur * 0.5 * 10 ** -max(p.decimales, 2) + p.valeur * 0.5 * 10 ** -max(q.decimales, 0) * (q.decimales >= 2)
    return max(0.0101, min(arrondi + 0.0051, 0.004 * produit) if (p.decimales >= 3 or q.decimales >= 2) else 0.0101)


def _chevauche(a, b):
    return a.debut < b.fin and b.debut < a.fin


def _note_trio(q, p, b, dividende):
    """Vraisemblance d'un trio (quantité, cours, montant), d'après les intitulés, les unités et les devises."""
    note = 1.3 * q.role("QTE") + max(p.role("COURS"), 0.8 * p.role("REVENU")) + max(b.role("BRUT"), 0.8 * b.role("NET"), 0.8 * b.role("REVENU") if dividende else 0)
    note -= 1.2 * max(q.role("FRAIS"), q.role("TAXE"), q.role("CHANGE"), q.role("COUPON")) + 0.6 * max(q.role("BRUT"), q.role("NET"), q.role("COURS"))
    note -= 1.2 * max(p.role("FRAIS"), p.role("TAXE"), p.role("CHANGE")) + 0.8 * p.role("QTE") + 0.3 * p.role("NET")
    note -= 1.0 * max(b.role("FRAIS"), b.role("TAXE"), b.role("COUPON"), b.role("CHANGE")) + 0.6 * b.role("QTE") + 0.4 * b.role("COURS")
    note -= 1.1 * (q.role("IGNORE") + p.role("IGNORE")) + 0.8 * b.role("IGNORE")
    note -= q.malus + p.malus + b.malus
    note += 1.5 if q.valeur == int(q.valeur) else 0
    note -= 2.5 if q.devise and not q.unite else 0
    note += 1.5 if p.devise else 0
    note += 1.0 if b.devise else 0
    note += 1.0 if p.devise and p.devise == b.devise else (-1.5 if p.devise and b.devise else 0)
    note -= 4 if p.unite else 0
    note -= 3 if b.unite or b.pct or q.pct else 0
    note -= 3 if b.decimales > 3 else 0
    note -= 1.5 if not b.decimales and not b.devise else 0
    if q.valeur == 1 or p.valeur == 1:                       # 1 × x = x : coïncidence, sauf intitulé clair
        note -= 1.0 if (q if q.valeur == 1 else p).role("QTE" if q.valeur == 1 else "COURS") >= 2.5 else 6.0
    if b.valeur < 5 and not dividende:
        note -= 2
    # information portée par l'égalité : « 37 × 45,21 = 1 672,77 » ne peut pas être un hasard
    chiffres = len(re.sub(r"\D", "", b.ecrit).strip("0"))
    note += min(2.0, 0.5 * max(0, chiffres - 2)) - (3.0 if chiffres <= 1 else 0)
    note += 1.0 if q.ligne == p.ligne else (0.5 if abs(q.ligne - p.ligne) <= 3 else 0)
    note += 0.5 if q.debut < p.debut < b.debut else 0
    note -= min(3.0, 0.08 * max(0, abs(b.ligne - p.ligne) - 6)) + min(3.0, 0.08 * max(0, abs(q.ligne - p.ligne) - 6))
    return note


def _change_possible(liste, a, b):
    """Taux de change écrits dans le document, utiles si le cours et le montant ne sont pas dans la même devise."""
    if a and b and a == b:
        return []
    return [n for n in liste if n.role("CHANGE") >= 1.2 and 0.0005 < n.valeur < 3000 and not n.unite and n.decimales >= 2][:6]


def trios(liste, texte="", dividende=False, nombre=8, reperes=(), banals=False):
    """Trios cohérents du plus au moins probable : [dict(q, p, b, facteur, change, note)]. reperes : numéros des lignes où
    l'opération est nommée (« Kauf », « Vente ») ; un trio proche d'elles l'emporte sur la valorisation du portefeuille.
    banals : garder « 1 × 310,32 = 310,32 », que seules les colonnes d'un relevé peuvent confirmer."""
    uniques, vus = [], set()
    for n in liste:
        cle = (n.valeur, n.debut, n.fin)
        if cle not in vus:
            vus.add(cle)
            uniques.append(n)
    liste = uniques
    if len(liste) > 150:                                     # très long relevé : on garde ce qui a un rôle
        liste = sorted(liste, key=lambda n: -sum(v for r, v in n.roles.items() if r != "IGNORE"))[:150]
    obligation = bool(_OBLIGATION.search(texte))
    britannique = bool(re.search(r"£|\bGBP\b|\bpence\b|\d+p\b", texte)) and bool(re.search(r"(?i)sedol|london|contract note|\bLSE\b|\d+p\b|pence", texte))
    par_valeur = sorted(liste, key=lambda n: n.valeur)
    cles = [n.valeur for n in par_valeur]
    trouves = []
    quantites = [n for n in liste if not n.pct and n.valeur < 5e7 and n.role("IGNORE") < 3 or n.unite]
    cours = [n for n in liste if n.valeur < 5e6 and not n.unite and not (n.pct and max(n.role("TAXE"), n.role("FRAIS"), n.role("CHANGE")) >= 1.2)]
    for q, p in itertools.product(quantites, cours):
        if q is p or _chevauche(q, p) or abs(q.ligne - p.ligne) > 45:
            continue
        produit = q.valeur * p.valeur
        if produit < 0.004 and not (q.role("QTE") >= 2.5 and p.role("COURS") >= 2.5):
            continue
        essais, pence = [(1.0, None)], p.pence
        if p.pct or (obligation and q.valeur >= 100 and 1 <= p.valeur <= 250):
            essais.append((0.01, None))
        elif p.pence:
            essais = [(0.01, None)]
        elif britannique and p.devise in (None, "GBP"):
            essais.append((0.01, None))                      # « 2 539 × 2267,4179 = 57 569,74 GBP » : cours en pence
            pence = True
        changes = _change_possible(liste, None, None) if p.devise or max(p.role("COURS"), p.role("REVENU")) >= 1.2 else []
        essais += [(f, c) for f, _ in (essais if p.pct or p.pence else essais[:1]) for c in changes if c is not p and c is not q]
        for facteur, change in essais:
            for sens in ((1,) if change is None else (1, -1)):
                attendu = produit * facteur * ((change.valeur if sens == 1 else 1 / change.valeur) if change else 1)
                tol = _tolerance(q, p, attendu) if not change else max(0.0101, 0.0006 * attendu)
                arrondi = q.valeur * 0.5 * 10 ** -p.decimales if dividende and not change and 1 <= p.decimales <= 3 and q.role("QTE") >= 2.5 and q.ligne == p.ligne else 0
                if facteur != 1 and not change:
                    tol = max(tol, q.valeur * facteur * 0.5 * 10 ** -max(p.decimales, 2) + 0.0051)
                for b in par_valeur[bisect.bisect_left(cles, attendu - max(tol, arrondi)):bisect.bisect_right(cles, attendu + max(tol, arrondi))]:
                    if abs(b.valeur - attendu) > tol and (b.ligne != q.ligne or b.debut < p.debut or not b.devise):
                        continue                             # « 0,03 EUR  1.200  36,60 EUR » : dividende unitaire arrondi, sur une même ligne
                    if b is q or b is p or b is change or _chevauche(b, q) or _chevauche(b, p) or b.pct \
                            or max(b.role("FRAIS"), b.role("TAXE")) >= 2.5 > max(b.role("BRUT"), b.role("NET")):
                        continue                             # un montant de frais ou de taxe n'est jamais le montant brut
                    note = _note_trio(q, p, b, dividende)
                    if reperes:
                        note += max(0.0, 2.0 - 0.25 * min(abs(q.ligne - r) for r in reperes))
                    if facteur != 1:
                        note += 2 if p.pct or p.pence else (1 if obligation else -1 if britannique else -2)
                    elif p.pct:
                        note -= 4
                    if change:
                        note -= 1.0
                        note += 1.5 if p.devise and b.devise and p.devise != b.devise else -2.0
                    trouves.append({"q": q, "p": p, "b": b, "pence": pence and facteur != 1, "facteur": facteur, "change": change, "sens_change": sens, "note": note})
    trouves.sort(key=lambda t: -t["note"])
    def banal(t):
        return (t["q"].valeur == 1 or t["p"].valeur == 1) and not (t["q"].role("QTE") >= 2.5 and t["p"].role("COURS") >= 2.5)
    vrais = [t for t in trouves if not banal(t)]
    if vrais and vrais[0]["note"] >= 5 and not banals:
        trouves = vrais + [t for t in trouves if banal(t) and t["note"] < vrais[0]["note"] - 3]
    trouves = trouves[:nombre * 8]
    _reperer_total(trouves)
    trouves.sort(key=lambda t: -t["note"])
    return trouves


def _reperer_total(trouves):
    """Ordre exécuté en plusieurs fois : la ligne « Summe 20 » dont la quantité est la somme des lignes « 15, 3, 1, 1 »
    au-dessus d'elle est l'opération entière."""
    lignes = {}
    for t in trouves:
        if t["q"].ligne == t["p"].ligne and t["facteur"] == 1 and t["note"] >= trouves[0]["note"] - 14:
            lignes.setdefault(t["q"].ligne, t)
    ordre = sorted(lignes)
    for t in trouves:
        if t["note"] < trouves[0]["note"] - 9:
            break
        somme, nombre = 0.0, 0
        for l in reversed([l for l in ordre if l < t["q"].ligne]):
            somme, nombre = somme + lignes[l]["q"].valeur, nombre + 1
            if nombre >= 2 and abs(somme - t["q"].valeur) < 1e-6 * somme:
                t["note"] += 7
                t["total"] = True
                break
            if somme > t["q"].valeur * 1.000001:
                break


def _taux(liste):
    """Taux de change écrits dans le document : [(nombre, multiplicateur du montant)] dans les deux sens."""
    vus, resultat = set(), []
    for n in sorted((n for n in liste if n.role("CHANGE") >= 1.2 and n.decimales >= 2 and 0.0005 < n.valeur < 3000 and not n.unite), key=lambda n: -n.role("CHANGE")):
        if n.valeur not in vus and len(vus) < 4:
            vus.add(n.valeur)
            resultat += [(n, 1 / n.valeur), (n, n.valeur)]
    return resultat


_COTE_100 = ("JPY", "DKK", "SEK", "NOK", "HKD", "KRW", "HUF", "INR", "THB", "CZK", "PLN", "MXN", "ZAR")       # parfois cotées pour 100 unités


def _sommes(valeurs):
    """{somme en centimes : nombre de frais utilisés} pour tous les sous-ensembles (12 frais au plus)."""
    sommes = {0: 0}
    for v in valeurs[:10]:
        c = round(100 * v)
        for total, k in list(sommes.items()):
            sommes[total + c] = max(sommes.get(total + c, 0), k + 1)
    return sommes


# Vraisemblance qu'un montant soit le montant réglé sur le compte : poids calés sur 1 300 avis anonymisés de 90 banques
# (choix entre les montants d'un même avis), puis vérifiés sur les banques laissées de côté.
_POIDS = {"net": 2.42, "net_loin": 1.37, "compte": 1.5, "brut": 0.34, "ignore": -1.49, "ignore_loin": -1.48, "autre": -0.59, "devise": 0.01,
          "centimes": 1.85, "malus": -0.02, "nul_sans_frais": -0.01, "nul_avec_frais": -1.73, "explique": 0.14, "explique_partie": -1.33,
          "nombre_frais": 1.1, "inexplique": -0.57, "remise": -1.44, "taux": 0.43, "converti_ecrit": 1.39, "echelle": 0.18, "lui_meme": -1.91,
          "apres": -0.25, "apres_frais": -0.14, "datee": 1.14, "revenu": 0.02, "repete": -1.5, "ecart": -2.54}


# retenues à la source et prélèvements usuels, en % : l'écart entre le brut et le net d'un dividende s'explique sans être écrit
_RETENUES = (5, 10, 12.8, 15, 15.315, 17.2, 18.6, 19, 20, 20.315, 21, 25, 26, 26.375, 27.5, 28, 30, 31.4, 35)


def _montants_nets(liste, b, sens, cours=None):
    """Montants du document qui peuvent être le montant réglé : [(indices, net)] ; voir _regler. cours : le nombre lu comme
    prix d'un titre, qui ne peut pas l'être aussi."""
    signe = 1 if sens == "ACHAT" else -1
    voisins = [n for n in liste if -14 <= n.ligne - b.ligne <= 45 and not n.pct and not n.unite and n.malus < 1.5 and not (n is not b and _chevauche(n, b))]
    retenus, vus = [], set()
    for n in voisins:                                        # frais, taxes, coupon couru ; une remise compte en moins
        role = max(("FRAIS", "TAXE", "COUPON", "REMISE"), key=n.role)
        if n is not b and n.role(role) >= 2.5 and n.role("IGNORE") < 3 and n.debut not in vus and n.valeur < 0.6 * b.valeur * (30 if n.devise != b.devise else 1) and n.decimales <= 4 and (n.decimales or n.devise):
            vus.add(n.debut)
            retenus.append((n, -n.valeur if role == "REMISE" else n.valeur, role))
    for n, v, r in list(retenus):
        autres = [w for m, w, _ in retenus if m.ligne == n.ligne and m is not n]
        if autres and abs(sum(autres) - v) <= 0.011:
            retenus.remove((n, v, r))                        # « Commission 6,95, Montant total des frais 6,95 » : un total, pas un frais de plus
    retenus = retenus[:12]
    dernier_frais = max((n.ligne for n, _, _ in retenus), default=b.ligne)
    valeurs_vues = {}
    for n in voisins:
        valeurs_vues[n.valeur] = valeurs_vues.get(n.valeur, 0) + 1
    resultat = []
    for taux, facteur in [(None, 1.0)] + [(t, f) for t, f in _taux(liste) if abs(t.valeur - b.valeur) > 0.011]:     # « Umrechnung in EUR 79,01 »
        for echelle in ((1, 0.01, 100) if taux is not None and b.devise in _COTE_100 else (1,)):
            f = facteur * echelle
            brut = b.valeur * f
            if brut < 0.01:
                continue
            valeurs = [v * (f if taux is not None and n.devise == b.devise and b.devise else 1) for n, v, _ in retenus if taux is None and (not n.devise or not b.devise or n.devise == b.devise) or taux is not None]
            sommes = _sommes(valeurs)
            tout, positifs = round(100 * sum(valeurs)), round(100 * sum(v for v in valeurs if v > 0))
            for n in voisins:
                if n is b and taux is not None or n is taux or n.debut in vus or cours is not None and n.debut == cours.debut and n.valeur != b.valeur:
                    continue
                if taux is None and n.devise and b.devise and n.devise != b.devise or taux is not None and (not n.devise or n.devise == b.devise):
                    continue
                ecart = signe * (n.valeur - brut)
                jeu = 0.0151 if taux is None else max(0.0151, 0.0006 * brut)
                plafond = max(0.12 * brut, 45) if sens == "ACHAT" else (0.65 if sens == "DIVIDENDE" else 0.5) * brut
                if not (-0.12 if sens == "ACHAT" else -0.012) * brut - jeu <= ecart <= min(plafond, brut) + jeu:
                    continue
                centimes, marge = round(100 * ecart), max(1, round(100 * jeu))
                nul = abs(ecart) <= jeu
                complet = not nul and bool(valeurs) and (abs(centimes - tout) <= marge or abs(centimes - positifs) <= marge)
                partiel = not nul and not complet and any(centimes + d in sommes for d in range(-min(marge, 3), min(marge, 3) + 1))
                compte = n.role("COMPTE")
                indices = {"net": n.role("NET") >= 2.5, "net_loin": 1 <= n.role("NET") < 2.5, "compte": compte / 2.5, "brut": n.role("BRUT") >= 2.5,
                           "ignore": n.role("IGNORE") >= 2.5, "ignore_loin": 1 <= n.role("IGNORE") < 2.5,
                           "autre": max(n.role("CHANGE"), n.role("QTE"), n.role("COURS")) >= 2.5 > n.role("NET"), "devise": bool(n.devise), "centimes": n.decimales == 2, "malus": n.malus,
                           "nul_sans_frais": nul and not valeurs, "nul_avec_frais": nul and bool(valeurs), "explique": complet, "explique_partie": partiel,
                           "nombre_frais": len(valeurs) / 10 if partiel else 0, "inexplique": not (nul or complet or partiel), "remise": ecart < -jeu and not (complet or partiel),
                           "taux": taux is not None, "converti_ecrit": taux is not None and any(m is not n and m.devise == n.devise and abs(m.valeur - brut) <= max(0.0101, 0.0002 * brut) for m in voisins),
                           "echelle": echelle != 1, "lui_meme": n is b, "apres": n.ligne > b.ligne, "apres_frais": bool(retenus) and n.ligne >= dernier_frais, "datee": bool(n.datee),
                           "revenu": n.role("REVENU") >= 2.5, "repete": min(3, valeurs_vues[n.valeur]) / 3, "ecart": max(0.0, ecart) / brut}
                if nul and valeurs and n.role("NET") < 1 and not n.role("COMPTE") and (n.role("BRUT") >= 2.5 or taux is not None and valeurs_vues[n.valeur] == 1):
                    continue                                 # le brut (écrit deux fois, ou converti) n'est pas le net quand des frais sont écrits à part
                retenue = sens == "DIVIDENDE" and ecart > jeu and any(abs(ecart - frais_ecrits - r * brut / 100) <= jeu for r in _RETENUES for frais_ecrits in {0, sum(valeurs)})
                resultat.append((indices, {"net": n, "retenue": retenue, "frais": 0.0 if nul else round(ecart, 2), "prouve": nul or complet or partiel, "taux": taux, "facteur": f,
                                           "coupon": next((v * f for _, v, r in retenus if r == "COUPON"), None)}))
    dus = round(sum(v for n, v, r in retenus if r != "COUPON" and (not n.devise or not b.devise or n.devise == b.devise)), 2)
    # un seul frais, clairement écrit, et aucun autre total dans le document : rien ne le contredit
    seul = (len(retenus) == 1 and max(retenus[0][0].role("FRAIS"), retenus[0][0].role("TAXE")) >= 3 and dus <= 0.15 * b.valeur
            and not any(abs(n.valeur - b.valeur) > 0.011 and n is not retenus[0][0] and (n.role("NET") or n.role("COMPTE")) for n in voisins)
            and all(r["net"] is b or r["net"].ligne == b.ligne for _, r in resultat))
    return resultat, {"net": None, "frais": dus if 0 < dus < 0.35 * b.valeur else 0.0, "prouve": not retenus, "total_sur": not retenus or seul, "taux": None, "facteur": 1.0,
                      "coupon": next((v for _, v, r in retenus if r == "COUPON"), None),
                      "ailleurs": [(n.devise, v) for n, v, r in retenus if n.devise and n.devise != b.devise]}


def _regler(liste, b, sens, cours=None):
    """Du montant brut b au montant réglé sur le compte : dict(net, frais, prouve, taux, facteur, coupon). Le coupon couru
    d'une obligation (payé au vendeur, rendu au prochain coupon) entre dans le net sans être un frais.

    Chaque montant du document est essayé comme montant net ; l'emporte celui que son intitulé désigne (« zu Ihren
    Gunsten », « montant net », ligne du compte bancaire) et dont l'écart avec le brut est expliqué par les frais et taxes
    écrits. « prouve » : l'écart est expliqué au centime ; sinon les frais sont à relire."""
    candidats, sans_net = _montants_nets(liste, b, sens, cours)
    if not candidats:
        return sans_net
    notes = [(sum(_POIDS[k] * v for k, v in indices.items()), rang) for rang, (indices, _) in enumerate(candidats)]
    note, rang = max(notes)
    if note < 0:                                             # « 48,00 … 33,60 » : 30 % de moins, le précompte explique le net
        rang = next((r for _, r in sorted(notes, reverse=True) if candidats[r][1]["retenue"]), None)
        if rang is None:
            return sans_net
    valeur = candidats[rang][1]["net"].valeur                # probabilité du choix, les écritures du même montant réunies
    somme = 1 + sum(math.exp(n) for n, _ in notes)
    certitude = sum(math.exp(n) for n, r in notes if candidats[r][1]["net"].valeur == valeur) / somme
    regle = dict(candidats[rang][1])
    total = lambda r: r["frais"] if r["taux"] is None else None                    # deux lectures de même frais donnent le même total payé
    memes = sum(math.exp(n) for n, r in notes if total(candidats[r][1]) == total(regle) is not None) + (sans_net["prouve"] and total(regle) == 0)
    remise = -regle["frais"]
    if remise > 0.01 * b.valeur * regle["facteur"] + 0.02 and not regle["prouve"] and not any(abs(n.valeur - remise) <= 0.011 for n in liste):
        return sans_net                                      # payer moins que le brut sans remise écrite : ce montant est autre chose
    if regle["coupon"] and regle["prouve"] and regle["frais"] >= regle["coupon"] - 0.011:
        regle["frais"] = round(regle["frais"] - regle["coupon"], 2)
    else:
        regle["coupon"] = None
    i = candidats[rang][0]                                   # mesuré : le total est juste 94 fois sur 100 dans ces cas, 7 sur 10 dans les autres
    total_sur = (max(certitude, memes / somme) >= 0.8 or regle["retenue"] or bool(i["explique_partie"] or i["compte"] and (i["nul_sans_frais"] or i["nul_avec_frais"])
                 or i["explique"] and (i["taux"] or i["compte"] or not i["net"])))
    return dict(regle, prouve=regle["prouve"] and certitude >= 0.8, certitude=round(certitude, 2), total_sur=total_sur)


def _brut_converti(liste, b):
    """Le même montant écrit dans la devise du compte, quand aucun montant net ne l'est : (nombre, taux, multiplicateur)."""
    for taux, facteur in _taux(liste):
        if abs(taux.valeur - b.valeur) <= 0.011:
            continue
        for f in ((facteur, facteur / 100, facteur * 100) if b.devise in _COTE_100 else (facteur,)):
            for n in liste:
                if n.devise and b.devise and n.devise != b.devise and n.malus < 1.5 and not n.pct and n is not taux and abs(n.valeur - b.valeur * f) <= max(0.0101, 0.0004 * n.valeur):
                    return n, taux, f
    return None


# ----------------------------------------------------------------------
# 6. Sens de l'opération et dates
# ----------------------------------------------------------------------
_SENS = re.compile(
    r"(?P<ANNULATION>storno\w*|stornier\w*|annulation|annule[er]?\b|cancell?ed|cancell?ation|annullamento|anulacion|geannuleerd|korrektur\w*)"
    r"|(?P<CAPITAL>kapitalruck\w*|return of capital|capital repayment|remboursement (?:de |du )?capital|rimborso capitale)"
    r"|(?P<VENTE>\w*verkauf\w*|verauss?erung\b|rucknahme\b|einlosung\w*|\btilgung\w*|ruckzahlung\w*|\bvente\b(?!-unique)|\bvendu\w*|\bcession\b|\bsell\b|\bsold\b|\bsale\b|"
    r"verkoop\w*|verkocht|vendita|vendut\w*|\bventa\b|vendid[oa]s?|\bvendeu\b|\bvenda\b|\bsalg\b|\bsolgt\b|\bsalj\b|\bsalt\b|\bsald\b|sprzedaz\w*|"
    r"\brachat\b|\breprise (?:de )?(?:sicav|f\.?c\.?p|opc)\w*|redemption|redeem\w*|remboursement|\babgang\b|auszahlplan|entnahme\w*|desinvestissement|disposal|rimborso|reembolso|\w*ausgang\b|barabfindung|squeeze|\w*spitzenregulierung\w*|\w*spitzenausgleich|cash in lieu|vente de rompus|fractional)"
    r"|(?P<DIVIDENDE>dividende?n?\w*|dividendo\w*|ertragsgutschrift\w*|ertragsaus\w*|ausschuttung\w*|ertragnis\w*|\bertrage?\b|wertpapier\W?ertrag\w*|"
    r"ertragsz\w*|zinsgutschrift|zinsertrag\w*|zinszahlung|\w*kupon\w*|\bcoupons?\b|distribution\b|cash distribution|\bdetachement\b|udbytte\w*|utdelning\w*|utbytte\w*|dywidend\w*|"
    r"provento|cedola|barausschuttung\w*|kapitalertragsgutschrift|(?<!march)(?<!stuck)zinsen\b|interest payment)"
    r"|(?P<ACHAT>(?<![a-z])(?:an|zu|\w*papier|fonds|teil|einzel|neu|wert)?kauf(?:abrechnung|auftrag|order|en|s)?\b|\bgekauft\b|(?<![a-z])zeichnung(?:sorder)?\b|\bbezug\b|(?<![a-z])ausgabe\b|"
    r"(?<!r)achat\b|\bachete(?!r-louer)\w*|\bacquis(?:ition)?\b|souscription|souscrit|\b(?<!best )buy\b|\bbought\b|purchased?\b|subscription|aankoop\w*|gekocht|\bkoop\b|\bkopen\b|"
    r"acquisto|acquistat\w*|sottoscrizione|\bcompra\b|comprad[oa]s?|suscripcion|\bcomprou\b|\bkjop\b|\bkob\b|\bkop\b|\bkjopt\b|\bkopt\b|kupno|zakup|"
    r"\w*sparplan\w*|savings\W?plan|spaarplan|piano d(?:i |')\w+|plan de inversion|plan d'investissement\w*|investissement programme|versement programme|"
    r"wiederanlage\w*|reinvest\w*|reinvestissement|einzahlplan|round ?up|saveback)")
_DEUX_SENS = re.compile(r"\w*kauf\w* ?(?:/|und|oder|bzw\.?) ?-? ?\w*verkauf\w*|\w*verkauf\w* ?(?:/|und|oder) ?-? ?\w*kauf\w*|achats? ?(?:/|et|ou|-) ?ventes?|ventes? ?(?:/|et|ou) ?achats?|"
                        r"buy ?(?:/|and|or|&) ?sell|sell ?(?:/|and|or) ?buy|bought ?(?:/|and|or) ?sold|purchases? ?(?:/|and|or|&) ?(?:sales?|redemptions?)|compra ?(?:/|y|e|o) ?venta|acquisto ?(?:/|e|o) ?vendita|"
                        r"koop ?(?:/|en|of) ?verkoop|aankoop ?(?:/|en|of) ?verkoop|souscriptions? ?(?:/|et|ou) ?rachats?|an- ?(?:und|/) ?verkauf")
_AVANT_SENS = re.compile(r"(?:abrechnung|avis\b.*|ordre?|order|typ[e]?|sens|operation|geschaftsart|auftragsart|umsatzart|transaktion\w*|transaction|side|"
                         r"nature|action|\bart|auftrag|orderart|vorgang|you|for you|haben|beleg|wertpapier|buchung\w*|confirmation of|note|contract)\W{0,12}$")
_NOM_DE_FONDS = re.compile(r"\betf\b|ucits|fonds\b|fund\b|sicav|\bfcp\b|index|aristocr|high div|select div|\bdist\b|\bacc\b|shares|aktien|inc\b|plc\b|corp\b")


@functools.lru_cache(maxsize=256)
def sens_operation(texte, lignes_du_trio=()):
    """(« ACHAT », « VENTE », « DIVIDENDE » ou None, force, annulation ?) d'après les titres et la ligne de l'opération."""
    notes, annulation = {}, 0.0
    lignes = _DEUX_SENS.sub(" ", plat(texte)).split("\n")   # « Achats / ventes » : un titre général, pas un sens
    nb = max(1, len(lignes))
    for i, ligne in enumerate(lignes):
        ligne = ligne.strip()
        if not ligne:
            continue
        for m in _SENS.finditer(ligne):
            role, mots = m.lastgroup, len(re.findall(r"[a-z]{2,}", ligne))
            role = "DIVIDENDE" if role == "CAPITAL" else role
            note = 1.0
            note += 3.0 if mots <= 5 and not re.search(r"\d{3}", ligne[m.end():]) else (1.0 if mots <= 9 else 0)
            note += 1.0 if m.start() <= 2 else 0
            note += 2.0 if _AVANT_SENS.search(ligne[max(0, m.start() - 34):m.start()]) else 0
            note += 1.0 if i < nb / 3 else 0
            note += 2.0 if i in lignes_du_trio else -3.0 if len(ligne) > 95 else 0           # une longue ligne sans l'opération est une phrase
            if role == "DIVIDENDE" and _NOM_DE_FONDS.search(ligne) and not re.match(r"dividend|ertrag|aussch", ligne):
                note -= 3.0
            if re.search(r"(?:an- und|achat et|achats et|buy and|purchase or|bought or|gekauft oder|kein|nicht|ohne|aucun|steuerpfl\W*|steuerpflichtiger|anrechenbar\w*|pas de)\W*$", ligne[max(0, m.start() - 18):m.start()]):
                note -= 3.0
            if role == "ANNULATION":
                annulation = max(annulation, note)
            else:
                notes.setdefault(role, []).append(note)
    if not notes:
        return None, 0.0, annulation >= 4
    totaux = {r: max(v) + 0.25 * min(6, sum(x for x in v if x > 0) - max(v)) for r, v in notes.items()}
    meilleur = max(totaux, key=lambda r: totaux[r])
    second = max((v for r, v in totaux.items() if r != meilleur), default=0)
    return meilleur, max(0.0, totaux[meilleur] - 0.5 * max(0, second)), annulation >= 4


_LEXIQUE_DATES = re.compile("|".join(f"(?P<{role}>{motif})" for role, motif in [
    ("EX", r"ex\W{0,2}(?:tag|datum|date|dividend\w*)|extag|detachement|record\w*|\w*stichtag|stacco|date d'arrete|holding date|eligib\w*|bestand\w*|nachtragl\w*"),
    ("RETOUR", r"ruckzahlungs(?:datum|tag)|einlosungs(?:datum|tag)|falligkeits?(?:tag|datum)|date de remboursement|redemption date"),
    ("ORDRE", r"transmis\w*|recu le|reception|saisie?\b|depose le|ordre du|order (?:received|placed|date)|eingegangen|auftragserteilung"),
    ("COMPTABLE", r"buchungs(?:datum|tag)\w*|date de comptabilisation|boekings\w*|booking date|data contabile|fecha contable|date comptable"),
    ("PERIODE", r"periode\w*|period\b|zeitraum\w*|geschaftsjahr\w*|exercice|zinstermin\w*|laufzeit|falligkeit|echeance|maturity|gultig\w*|valable|expir\w*|"
                r"jusqu'au|devisenkursdatum|kursdatum|fur den|anniversa\w*|geboren|ne\(e\) le|birth"),
    ("PAIEMENT", r"zahltag\w*|zahlbar\w*|zahlungstag|zahldatum|payable\w*|pay(?:ment)? ?date\w*|paid on|date de (?:mise en )?paiement|mise en paiement|"
                 r"date de versement|betaal\w*|data (?:di )?pagamento|pagabil\w*|fecha (?:de )?(?:pago|abono)|data wyplaty|betalings\w*|utbetaling\w*|gutgeschrieben"),
    ("VALEUR", r"valuta\w*|wertstellung\w*|value date|\bvalue\b|date de valeur|date valeur|valeur\b|fecha valor|settle\w*|reglement\w*|denouement|livraison|"
               r"liquidazione|erfullung\w*|\bval\b\.?|wert\b|liquidacion|afwikkeling|verrechnung\w*"),
    ("EXECUTION", r"schlusstag\w*|schluss ?tag|handels(?:tag|datum|zeit|dag)\w*|ausfuhr\w*|ausgef\w*|abschluss\w*|geschafts ?(?:tag|datum|abschluss)\w*|transaktions(?:datum|zeit\w*)|"
                  r"trade\W{0,3}(?:date|time|datum|on)|deal(?:ing)? date|execut\w*|transaction date|date/heure|date/time|date (?:de |d')?(?:l')?(?:execution|operation|transaction|negociation|bourse)|"
                  r"negoci\w*|uitvoer\w*|transactie\w*|data (?:di )?(?:esecuzione|operazione)|eseguit\w*|fecha (?:de )?(?:ejecucion|operacion|contratacion)|ejecu[tc]\w*|(?:buy|sell|purchase|sale)\W?order (?:of|dated)|carried out|"
                  r"data da (?:operacao|negociacao)|handlet|affarsdag|data (?:transakcji|zawarcia)|(?:(?:ver)?kauf|acquisto|vendita|compra|venta|koop|verkoop|aankoop|order)\w* (?:am|vom|il|el|el dia|op|on)(?= ?$)|esecu\w*|ge(?:ver)?kauf\w*|(?:achat|vente) (?:le|du)|bought|sold|datum und uhrzeit|kurstag|preisdatum"),
    ("EDITION", r"edit\w*|emis\w*|imprim\w*|erstell\w*|druck\w*|print\w*|generated|generiert|rechnungsdatum|telecharge\w*|gedownload|abrechnung\w*|, den|, le|datum|date|data|fecha|dato|auftrag\w*|order\w*|ordre\w*|buchung\w*|booking"),
]))


_ENTRE_DEUX_DATES = re.compile(r"\s*(?:-|bis(?: zum)?|au|to|til|al|a|tot|t/m|hasta(?: el)?|do|and|et(?: le)?)\s*")


# Fiabilité d'une lecture : probabilité qu'elle soit juste, mesurée sur 1 686 avis anonymisés de 113 banques (poids calés
# sur 80 d'entre elles, vérifiés sur les autres). En dessous du seuil, la valeur est à relire par l'utilisateur.
_FIABILITE_MONTANTS = {"un": -0.56, "note": 2.41, "marge": 0.86, "quantite": -0.4, "cours": 0.67, "brut": -0.57, "frais_expliques": 0.12,
                       "net_ecrit": 0.86, "chiffres": -0.33, "dividende": 1.53, "deduit": 0.13, "sans_devise": -1.03, "facteur": -0.66,
                       "unite": -0.87}
_FIABILITE_DATE = {"un": 0.65, "note": 2.43, "marge": 3.58, "seule": 0.59, "proches": 1.15, "execution": -0.7, "paiement": 0.5, "sans_role": -0.25,
                   "edition": 0.09, "dividende": -0.08, "nombre": -0.23}
SEUIL_MONTANTS, SEUIL_DATE = 0.85, 0.9


def _fiabilite(poids, indices):
    return 1 / (1 + math.exp(-poids["un"] - sum(poids[k] * float(v) for k, v in indices.items())))


def _jour(date):
    return datetime.date(int(date[6:]), int(date[3:5]), min(28, int(date[:2])))


def date_operation(texte, sens, lignes_du_trio=(), ligne_du_net=None):
    """(date, force, fiabilité) : exécution pour un achat ou une vente, paiement pour un dividende ; jamais la date
    d'édition, de détachement ou de règlement si une meilleure est écrite."""
    poids = ({"ORDRE": -1, "PAIEMENT": 7, "RETOUR": 5, "VALEUR": 5.5, "COMPTABLE": 3, "EDITION": 1, "EXECUTION": 1.5, "EX": -5, "PERIODE": -7} if sens == "DIVIDENDE"
             else {"ORDRE": -1, "EXECUTION": 7, "RETOUR": 5, "COMPTABLE": 3, "EDITION": 1, "VALEUR": -1.5, "PAIEMENT": -1, "EX": -5, "PERIODE": -7})
    demain = datetime.date.today() + datetime.timedelta(days=5)
    trouvees = [d for d in dates(texte) if datetime.date(int(d[0][6:]), int(d[0][3:5]), min(28, int(d[0][:2]))) <= demain]   # pas d'échéance d'obligation
    if not trouvees:
        return None, 0.0, 0.0
    lignes = texte.split("\n")
    debuts = [0]
    for l in lignes:
        debuts.append(debuts[-1] + len(l) + 1)
    par_ligne = {}
    for d in trouvees:
        par_ligne.setdefault(bisect.bisect_right(debuts, d[1]) - 1, []).append(d)
    if sens != "DIVIDENDE" and not any(m.lastgroup == "EXECUTION" for i in par_ligne for l in (lignes[i], lignes[i - 1] if i else "") for m in _LEXIQUE_DATES.finditer(plat(l))):
        poids = dict(poids, VALEUR=1.9, PAIEMENT=1.9)        # aucune date d'exécution écrite (remboursement…) : la date de valeur
    notes = []
    for i, groupe in par_ligne.items():
        # en-tête de colonnes ou intitulé seul sur une ligne du dessus
        entete = []
        for h in range(i - 1, max(-1, i - 4), -1):
            if lignes[h].strip():
                entete = [m.lastgroup for m in _LEXIQUE_DATES.finditer(plat(lignes[h]))] if not dates(lignes[h]) else []
                if entete:
                    break
        periode = {k for k in range(len(groupe) - 1) if _ENTRE_DEUX_DATES.fullmatch(plat(texte[groupe[k][2]:groupe[k + 1][1]]))}
        for k, (date, debut, fin, _) in enumerate(groupe):
            if k in periode or k - 1 in periode:
                notes.append((-7.0, -debut, date, "PERIODE"))   # « du 01/01/2024 au 31/12/2024 »
                continue
            depuis = groupe[k - 1][2] if k else debuts[i]
            intitule = plat(re.split(r"\d[\d.,:]*", texte[depuis:debut])[-1])       # l'intitulé suit le dernier nombre de la ligne
            mots = [m.lastgroup for m in _LEXIQUE_DATES.finditer(intitule)]
            role = mots[-1] if mots else None
            if role == "EDITION" and len(mots) > 1 and mots[-2] in ("EXECUTION", "EX", "PAIEMENT", "VALEUR"):
                role = mots[-2]
            force = 1.0
            if role is None and entete and not re.search(r"[a-z]{4,}", intitule):
                role = entete[k] if len(entete) == len(groupe) else (entete[0] if len(groupe) == 1 and len(entete) == 1 else None)
                force = 0.8
            note = poids.get(role, 1.5) * (force if poids.get(role, 1.5) > 0 else 1)
            if re.match(r"[ ,/|T\-]{0,4}(?:um |at |a |à |, |alle |a las |ore |om |kl\.? ?|• )?\d{1,2}[:.h]\d{2}(?:[:.]\d{2})?", texte[fin:fin + 14]) and role not in ("EX", "PERIODE", "PAIEMENT", "ORDRE"):
                note += 3.0 if sens != "DIVIDENDE" else 0.5   # une heure suit la date : c'est l'exécution
            if role is None and re.search(r"(?:^|, ?|\s)(?:le|au|den|the|il|el)\s*$", intitule) and i < 12:
                note = 0.8                                    # « Paris, le 3 mars », « Au 3 mars » : date du courrier
            if role is None and re.match(r"\W{0,3}[A-Z]{2}[A-Z0-9]{9}\d\b", texte[fin:fin + 18]) and re.search(r"[a-z]{3,}.*[a-z]{2,}", intitule):
                note = -2.0                                   # « TurboP O.End VW 07.12.2021 DE000UH42Q17 » : la date fait partie du nom
            if sens == "DIVIDENDE" and i == ligne_du_net and role in (None, "VALEUR", "PAIEMENT"):
                note = max(note, 1.5) + 4.0                   # la date de la ligne où l'argent est crédité
            if i in lignes_du_trio:
                note += 2.5
            elif lignes_du_trio:
                note += max(0.0, 1.2 - 0.1 * min(abs(i - l) for l in lignes_du_trio))
            notes.append((note, -debut, date, role))
    note, _, date, role = max(notes, key=lambda n: n[:2])
    autres = [(n, d) for n, _, d, _ in notes if d != date and n > -4]
    jours = [abs(_jour(d) - _jour(date)).days for _, d in autres]
    marge = note - max(n for n, _ in autres) if autres else 6.0
    indices = {"note": max(-1.0, min(1.5, note / 10)), "marge": min(6.0, marge) / 10, "seule": not autres, "proches": bool(autres) and max(jours) <= 5,
               "execution": role == "EXECUTION", "paiement": role in ("PAIEMENT", "VALEUR"), "sans_role": role is None, "edition": role in ("EDITION", "COMPTABLE"),
               "dividende": sens == "DIVIDENDE", "nombre": min(8, len({d for _, d in autres})) / 8}
    return date, note + (min(3.0, marge) if autres else 4.0), _fiabilite(_FIABILITE_DATE, indices)


# ----------------------------------------------------------------------
# 7. Le titre : code (ISIN, WKN, SEDOL, CUSIP, symbole) et nom
# ----------------------------------------------------------------------
_ISIN = re.compile(r"(?<![A-Z0-9])([A-Z]{2}[A-Z0-9]{9}\d)(?![A-Z0-9])")
_CODES_TITRE = [("wkn", re.compile(r"(?:WKN|Wertpapierkennnummer|WPKNR|Wertpapier-?Nr\.?)\W{0,12}([A-Z0-9]{6})\b")),
                ("sedol", re.compile(r"SEDOL\W{0,12}([B-DF-HJ-NP-TV-Z0-9]{7})\b", re.IGNORECASE)),
                ("cusip", re.compile(r"CUSIP(?: No\.?| Number| #)?\W{0,12}([0-9A-Z]{9})\b", re.IGNORECASE)),
                ("symbole", re.compile(r"(?:Ticker|Symbol[e]?|Trading Symbol|Mn[ée]mo(?:nique)?|K[üu]rzel|Code valeur|Security Symbol)\W{0,8}([A-Z][A-Z0-9.\-]{0,9})\b"))]


def _cle_isin_juste(code):
    chiffres = "".join(str(int(c, 36)) for c in code)
    total = 0
    for i, c in enumerate(reversed(chiffres)):
        n = int(c) * (2 if i % 2 else 1)
        total += n // 10 + n % 10
    return total % 10 == 0


def isins(texte):
    """Codes ISIN valides, dans l'ordre : [(isin, position)]."""
    from . import import_fichier as imp
    return [(m[1], m.start()) for m in _ISIN.finditer(texte) if _cle_isin_juste(m[1]) and imp.isin_plausible(m[1])]


CRYPTOS = {"bitcoin": "BTC", "ethereum": "ETH", "ether": "ETH", "solana": "SOL", "cardano": "ADA", "ripple": "XRP", "xrp": "XRP", "litecoin": "LTC", "polkadot": "DOT",
           "dogecoin": "DOGE", "chainlink": "LINK", "avalanche": "AVAX", "bitcoin cash": "BCH", "uniswap": "UNI", "stellar": "XLM", "polygon": "MATIC", "cosmos": "ATOM",
           "algorand": "ALGO", "tezos": "XTZ", "aave": "AAVE", "shiba inu": "SHIB", "tron": "TRX"}
_CRYPTO = re.compile(r"\b(" + "|".join(sorted(CRYPTOS, key=len, reverse=True)) + r")\b(?: \(([a-z]{3,5})\))?")


def code_titre(texte):
    """Autre code du titre quand il n'y a pas d'ISIN : {« wkn » : …, « sedol » : …, « cusip » : …, « symbole » : …}."""
    trouves = {}
    crypto = _CRYPTO.search(plat(texte))
    if crypto and re.search(r"crypto|krypto|wallet|bitcoin|coin\b|" + (crypto[2] or "zzz"), plat(texte)):
        return {"symbole": (crypto[2] or CRYPTOS[crypto[1]]).upper() + "-EUR"}
    for genre, motif in _CODES_TITRE:
        m = motif.search(texte)
        if m and re.search(r"\d", m[1]) or m and genre == "symbole":
            trouves[genre] = m[1]
    return trouves


def _avec_cle(racine):
    """Code ISIN complet à partir de ses onze premiers caractères (clé de contrôle calculée)."""
    return next(racine + c for c in "0123456789" if _cle_isin_juste(racine + c))


def identifiant_sans_isin(operation):
    """Ce qui désigne le titre quand l'avis n'écrit pas d'ISIN. Un CUSIP, un SEDOL ou un WKN est contenu dans l'ISIN
    (États-Unis, Royaume-Uni, Allemagne) : il se reconstruit exactement ; sinon le symbole, sinon le nom."""
    codes = operation["codes"]
    if codes.get("cusip"):
        return _avec_cle("US" + codes["cusip"])
    if codes.get("sedol"):
        return _avec_cle("GB00" + codes["sedol"])
    if codes.get("wkn"):
        return _avec_cle("DE000" + codes["wkn"])
    return codes.get("symbole") or operation["libelle"]


_INTITULE_NOM = re.compile(r"(?:wertpapier\W?bezeichnung|bezeichnung|wertpapier(?:name)?|gattungsbezeichnung|libelle(?: de la valeur| du titre)?|designation(?: de la valeur)?|"
                           r"nom (?:de la valeur|du (?:titre|fonds))|valeur|titre|instrument|security(?: name| description)?|description|company|titel|fondsname|fonds|"
                           r"denominazione|descrizione|titolo|valor|nombre del valor|producto|product|naam|papier)\W{0,3}(?:/ ?isin|\(wkn ?/ ?isin\))?\W{0,3}")
_PAS_UN_NOM = re.compile(r"^(?:isin|wkn|valor|code|datum|date|kurs|cours|price|stuck|quantite|betrag|montant|seite|page|depot|konto|compte|handels|borse|market|marche|"
                         r"lagerland|verwahr\w*|emissionsland|nominale?|der|die|das|wir|sie|le |la |les |the |we |you|herr|frau|monsieur|madame|mr|mrs|"
                         r"lieu|etranger|comptant|numero|annee|modalite|type|nature|heure|reglement|disponible|reference|ex.?tag|turnus|kontrahent|codigo|kapitalmass\w*|fremde|abrechnung\w*|abschluss\w*|auftrags\w*|ausfuhr\w*|geschaft\w*|"
                         r"wp.?kenn|internationale|wertpapierkenn\w*|boersen\w*|vermogens\w*|spitzenreg\w*|name:|six swiss|nasdaq new|new york|nyse|xetra|euronext|tradegate|london stock)\b|\bstock exchange$|^(?:nasdaq|gettex|eur|usd|chf|gbp|etf|ucits(?: etf)?)$")
# « Registered Shares o.N. », « Inhaber-Anteile » : la catégorie du titre, pas son nom (écrit d'ordinaire juste au-dessus)
_CATEGORIE_DE_TITRE = re.compile(r"^(?:reg(?:istered|\.)? ?s(?:h(?:are)?s?|tammaktien)?|bearer shares?|(?:inhaber|namens|vorzugs|stamm|genuss)\W?(?:aktien?|anteile?)|act(?:ions?|\.)? (?:port|nom)\w*|common (?:stock|shares?)|"
                                 r"ordinary shares?|parts? (?:nom|port)\w*)\b(?!.*\b(?:etf|ucits|fund|inc|corp|plc)\b)")


def _nettoyer_nom(nom):
    nom = _ISIN.sub(" ", nom)
    nom = re.sub(r"\s+(?:R[ée]f[ée]rence|Type d'ordre|Cours|Kurs)\b.*$|^.*?\bcoupon nr\W*\d*\W*", "", nom, flags=re.IGNORECASE)
    nom = re.sub(r"^\W*\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\s+", "", nom)
    nom = re.sub(r"^[^A-Za-zÀ-ÿ0-9(]*(?:[a-z¢¾]\s+)?(?:TRACKER|ACTION|OPCVM|OBLIGATION|WARRANT|CERTIFICAT)S?\s*:?\s+(?=\S)", "", nom)       # « ¢ TRACKER : AMUNDI… » (Fortuneo)
    nom = re.sub(r"\((?:[A-Z0-9]{6}|ISIN|WKN)?\)|\b(?:ISIN|WKN|Valoren?|Valor|SEDOL)\b\W{0,3}[A-Z0-9]*|\b[A-Z0-9]{6}\b(?=\s*$)(?<=\d)", " ", nom)
    nom = re.sub(r"^\W*(?:(?:Stück|Stk\.?|STK|St\.?|parts?|titres?|actions?|droits?|bons?|shares?|units?|x|de|du|des|d'|of|von|der|Acheter|Vendre|Souscrire|\d[\d.,']*(?= [A-Z]))\s+)+", "", nom, flags=re.IGNORECASE)
    precedent = None
    while nom != precedent:                                  # « Nemetschek 0,487012 123,20 EUR 60,00 EUR » : tous les nombres de la fin
        precedent, nom = nom, re.sub(rf"\s+(?:{_CODES})?\s*[+\-]?\d[\d.,' ]*\s*(?:{_CODES}|€|%|pcs?\.?|titre\(s\)|titres?|parts?|Stk\.?|St\.)?\s*$", "", nom)
    return re.sub(r"\s*\($|\(\s*\)", "", re.sub(r"\s{2,}", " ", nom).strip(" -·:;,./|*")).strip(" -·:;,./|*")


def _note_nom(nom):
    p = plat(nom)
    if len(re.findall(r"[a-z]", p)) < 3 or _PAS_UN_NOM.search(p):
        return -9
    if _CATEGORIE_DE_TITRE.match(p):
        return -3
    roles = [r for r, m in roles_du_texte(nom) if m < len(p) - 1]                                 # « ACCENTURE CL.A » : le « a » final n'est pas « à »
    note = min(6, len(re.findall(r"[a-z]{2,}", p))) * 0.5
    note += 3 if _NOM_DE_FONDS.search(p) or re.search(r"\b(?:ag|sa|se|nv|n\.v\.|s\.a\.|spa|ltd|inc|corp|co|asa|ab|oyj|group|holding|registered|namens|inhaber|actions port|o\.n\.|port\.)\b", p) else 0
    note += 1 if nom[:1].isupper() else -4 if not nom[:1].isalnum() else 0
    return note - 1.5 * len(roles) - (3 if len(nom) > 90 else 0) - (2 if nom.endswith(":") else 0)


def nom_du_titre(texte, isin=None, position=None):
    """Le nom du titre : autour de son code (même ligne, ligne du dessus ou du dessous), ou après un intitulé."""
    lignes = texte.split("\n")
    candidats = []
    ou = next((i for i, l in enumerate(lignes) if isin and isin in l), position)
    if ou is not None:
        l = lignes[ou]
        if isin and isin in l:
            avant, apres = l.split(isin, 1)
            candidats += [(_nettoyer_nom(re.sub(r"^.*?\d{2}[./]\d{2}[./]\d{2,4}", "", _SENS_LIGNE.sub(" ", avant))), 3), (_nettoyer_nom(apres), 3.2)]
        else:
            candidats.append((_nettoyer_nom(_SENS_LIGNE.sub(" ", l)), 2.5))
        sous_titre = ou >= 1 and _CATEGORIE_DE_TITRE.match(plat(lignes[ou - 1]).strip())
        for d, bonus in ((-1, 1.5), (1, 1.2), (-2, 1.5 if sous_titre else 0.4), (-3, 0.2)):
            if 0 <= ou + d < len(lignes):
                candidats.append((_nettoyer_nom(lignes[ou + d]), bonus))
        # « 29/05/2024 400 ISHARES MSCI WORLD » : la ligne qui ouvre l'avis (date, quantité, nom), un peu plus haut (BoursoBank)
        candidats += [(_nettoyer_nom(l), 0.2) for l in lignes[max(0, ou - 9):max(0, ou - 3)] if re.match(r"\W*\d{1,2}[./-]\d{1,2}[./-]\d{4}\s+\d[\d.,]*\s+[A-Z]", l)]
    if ou is None:                                           # « 09/03/2025 ACHAT SCPI DU LITTORAL 20 x 50,00 » : entre le sens et la quantité
        candidats += [(_nettoyer_nom(m.group(1)), 2.2) for m in _NOM_ENTRE.finditer(texte)]
    for i, l in enumerate(lignes):
        m = _INTITULE_NOM.match(plat(l).strip())
        if m and len(plat(l)) == len(l):
            decalage = len(l) - len(l.lstrip())
            candidats.append((_nettoyer_nom(l[decalage + m.end():]), 2.5))
            if i + 1 < len(lignes):
                candidats.append((_nettoyer_nom(lignes[i + 1]), 1.0))
    candidats = [(n, b + _note_nom(n)) for n, b in candidats if n]
    meilleur = max(candidats, key=lambda c: c[1], default=("", -9))
    return meilleur[0][:70] if meilleur[1] > 0 else ""


_NOM_ENTRE = re.compile(r"(?im)^\W*(?:\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\s+)?(?:achat|vente|kauf|verkauf|buy|sell|bought|sold|compra|venta|acquisto|vendita|koop|verkoop)\s+([^\W\d][^\d\n]{3,60}?)\s+\d")
_SENS_LIGNE = re.compile(r"(?i)\b(?:achat|vente|kauf|verkauf|buy|sell|bought|sold|compra|venta|acquisto|vendita|koop|verkoop|comptant|au comptant|dividende?|"
                         r"st[üu]ck|stk\.?|nominale?|quantit[ée]|\d[\d.,]*)\b")


# ----------------------------------------------------------------------
# 8. Assemblage : une opération par titre (ou par exécution)
# ----------------------------------------------------------------------
_LIGNE_DATEE = re.compile(r"(?m)^[ \t]*\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b.*$")


def _segments(texte):
    """[(isin, zone de texte)] : tout le texte s'il n'y a qu'un titre ; sinon une zone par titre, qui commence à la
    ligne de son code (ou à la dernière ligne datée qui la précède)."""
    trouves = isins(texte)
    distincts = list(dict.fromkeys(code for code, _ in trouves))
    if len(distincts) <= 1:
        return [(distincts[0] if distincts else None, texte)]
    debuts, fin_precedent = [], 0
    for code, position in trouves:
        if debuts and debuts[-1][0] == code:
            fin_precedent = position
            continue
        debut = texte.rfind("\n", 0, position) + 1
        for m in re.finditer(r"(?m)^[ \t]*\d{2}[./-]\d{2}[./-]\d{2,4}\b", texte[fin_precedent:debut]):
            debut_date = fin_precedent + m.start()
            if debuts and debut_date <= debuts[-1][1]:
                continue
            bloc = texte[debut_date:debut]
            if trios(nombres(bloc), bloc):
                continue                                     # ce bloc daté est complet : il appartient au titre précédent
            debut = min(debut, debut_date)
        if debuts and debut <= debuts[-1][1]:
            debut = texte.rfind("\n", 0, position) + 1
        debuts.append((code, debut))
        fin_precedent = position
    zones = [(code, texte[debut:(debuts[i + 1][1] if i + 1 < len(debuts) else len(texte))]) for i, (code, debut) in enumerate(debuts)]
    if sum(bool(_LIGNE_DATEE.match(zone)) for _, zone in zones) < 2:
        return zones
    separees = []                                            # une opération par ligne datée : celle qui n'a pas de code ISIN est à part
    for code, zone in zones:
        coupes = [m.start() for m in _LIGNE_DATEE.finditer(zone) if m.start() and _SENS.search(plat(m.group())) and len(re.findall(r"\d[\d.,]*", m.group())) >= 4
                  and not _ISIN.search(m.group())]
        bornes = [0] + coupes + [len(zone)]
        separees += [(code if k == 0 else None, zone[a:b]) for k, (a, b) in enumerate(zip(bornes, bornes[1:]))]
    return separees


def _nombre_lisible(x):
    return f"{x:,.6f}".rstrip("0").rstrip(".").replace(",", "\u202f").replace(".", ",")


def lire_operation(isin, zone, tout, liste=None, trio=None):
    """Une opération lue dans une zone : dict (voir lire) ou None si rien n'est cohérent. Dans un relevé, liste : les
    nombres de la zone, déjà qualifiés ; trio : quantité, cours et montant désignés par les colonnes du tableau."""
    liste = nombres(zone) if liste is None else liste
    sens, force_sens, annulation = sens_operation(zone)
    if sens is None and zone != tout:
        sens, force_sens, annulation = sens_operation(tout)
    lignes = plat(zone).split("\n")
    reperes = [i for i, l in enumerate(lignes) if len(l) < 100 and any(m.lastgroup == sens for m in _SENS.finditer(l))]
    propositions, vus = [], set()
    for t in [trio] if trio else trios(liste, zone, dividende=sens == "DIVIDENDE", reperes=reperes):
        cle = (t["q"].valeur, t["p"].valeur, t["facteur"], round(t["b"].valeur, 2))
        if cle in vus or len(vus) >= 10:
            continue
        vus.add(cle)
        regle = _regler(liste, t["b"], sens, t["p"] if t["q"].valeur != 1 else None)
        note = t["note"] + (3.5 if regle["prouve"] and regle["frais"] else 1.5 if regle["net"] is not None and regle["prouve"] else 0.7 if regle["net"] is not None else 0)
        propositions.append(dict(t, note=note, regle=regle))
    propositions.sort(key=lambda t: -t["note"])
    deduite = _sans_arithmetique(liste, sens) if trio is None else None
    if deduite and (not propositions or propositions[0]["note"] < deduite["note"]):
        propositions.insert(0, deduite)
    if not propositions:
        return None
    t = propositions[0]
    q, p, b, regle = t["q"], t["p"], t["b"], t["regle"]
    def lu(x):
        return round((x["q"].valeur if x["q"] else 0) * x["facteur"], 6), round(x["b"].valeur, 2)
    marge = t["note"] - max((x["note"] for x in propositions[1:] if lu(x) != lu(t)), default=t["note"] - 12)
    lignes_du_trio = {n.ligne for n in (q, p, b) if n is not None}
    if force_sens < 4:                                       # titre peu clair : la ligne de l'opération départage
        sens2, force2, _ = sens_operation(zone, frozenset(lignes_du_trio))
        if sens2 and force2 > force_sens:
            if sens2 != sens and p is not None and q is not None:
                regle = _regler(liste, b, sens2, p if q.valeur != 1 else None)             # un achat ajoute les frais, une vente les retire
            sens, force_sens = sens2, force2
    if q is not None and q.signe and (sens is None or trio and force_sens < 4):
        sens, force_sens = ("VENTE" if q.signe == "-" else "ACHAT"), 2.0
    a_cote = any(m.lastgroup == sens for i in lignes_du_trio if i < len(lignes) for m in _SENS.finditer(lignes[i]))
    if not a_cote and (sens == "VENTE" and not (regle["net"] is not None and regle["prouve"]) or sens == "ACHAT" and regle["net"] is None):
        # « 2 049,20 + 4,90 = 2 054,10 » : un achat, même sous le titre « Vente » de l'avis suivant (un achat réglé moins cher que le brut, lui, a une remise)
        inverse = "VENTE" if sens == "ACHAT" else "ACHAT"
        contraire = _regler(liste, b, inverse, p if q is not None and q.valeur != 1 else None)
        if contraire["net"] is not None and contraire["prouve"] and contraire["frais"] > 0:
            sens, force_sens, regle = inverse, 0.5, contraire
    date, force_date, fiable_date = date_operation(zone, sens, lignes_du_trio, regle["net"].ligne if regle["net"] is not None else None)
    if (date is None or force_date < 1.5) and zone != tout:
        date2, force2, fiable2 = date_operation(tout, sens)
        if date2 and force2 > force_date:
            date, force_date, fiable_date = date2, force2, fiable2

    pence = t.get("pence", False)
    quantite = q.valeur * (t["facteur"] if not pence else 1) if q is not None else None
    cours = p.valeur * (0.01 if pence else 1) if p is not None else (b.valeur / quantite if quantite else None)
    devise = (p.devise if p is not None else None) or (b.devise if not t["change"] else None) or ""
    montant, frais, net, devise_montant = b.valeur, regle["frais"], regle["net"], b.devise or devise
    preuves, origine = [], None
    if p is not None and q is not None:
        preuves.append(f"{_nombre_lisible(q.valeur)} × {_nombre_lisible(p.valeur)}" + (" %" if p.pct else "")
                       + (f" {'×' if t['sens_change'] == 1 else '÷'} {_nombre_lisible(t['change'].valeur)}" if t["change"] else "") + f" = {_nombre_lisible(montant)}")
    if t["change"] is not None:                              # cours en devise, montant déjà dans la devise du compte
        origine = {"devise": devise, "cours": cours, "change": t["change"].valeur, "montant": quantite * cours}
        cours = montant / quantite
    taux, facteur = regle["taux"], regle["facteur"]
    if taux is None and net is None and (converti := _brut_converti(liste, b)):
        y, taux, facteur = converti
        devise_montant = y.devise
    elif taux is not None:
        devise_montant = net.devise
    if taux is not None:                                     # montant payé dans la devise du compte
        origine = {"devise": devise or b.devise, "cours": cours, "change": taux.valeur, "montant": montant}
        exact = round(montant * facteur, 2)                  # contre-valeur écrite dans le document, sinon calculée
        exact = min((n.valeur for n in liste if n.devise == devise_montant and n.malus < 1 and abs(n.valeur - exact) <= max(0.0151, 0.0002 * exact)), key=lambda v: abs(v - exact), default=exact)
        preuves.append(f"{_nombre_lisible(montant)} {b.devise or devise} {'×' if abs(facteur / taux.valeur - 1) < 1e-9 or facteur > taux.valeur else '÷'} {_nombre_lisible(taux.valeur)} = {_nombre_lisible(exact)} {devise_montant}")
        montant, cours = exact, exact / quantite if quantite else None
        if net is None:                                      # frais écrits dans l'une ou l'autre devise
            frais = round(frais * facteur + sum(v for d, v in regle["ailleurs"] if d == devise_montant), 2)
    if net is not None and (frais > 0 or regle["coupon"]):
        signe = "+" if sens == "ACHAT" else "-"
        ajouts = [x for x in (regle["coupon"], frais) if x]
        preuves.append(f"{_nombre_lisible(montant)} {signe} " + f" {signe} ".join(map(_nombre_lisible, ajouts)) + f" = {_nombre_lisible(net.valeur)}")
    elif net is not None and frais < 0:                      # remise : c'est le montant payé qui fait foi
        preuves.append(f"{_nombre_lisible(montant)} {'-' if sens == 'ACHAT' else '+'} {_nombre_lisible(-frais)} = {_nombre_lisible(net.valeur)}")
        montant, frais, cours = net.valeur, 0.0, net.valeur / quantite if quantite else cours
    fiable = _fiabilite(_FIABILITE_MONTANTS, {
        "note": max(-0.5, min(2.0, t["note"] / 10)), "marge": min(12.0, marge) / 10, "quantite": q is not None and q.role("QTE") >= 2.5,
        "cours": p is not None and max(p.role("COURS"), p.role("REVENU")) >= 2.5, "brut": max(b.role("BRUT"), b.role("NET")) >= 2.5,
        "frais_expliques": bool(regle["prouve"] and regle["frais"]), "net_ecrit": regle["net"] is not None and bool(regle["prouve"]),
        "chiffres": min(6, len(re.sub(r"\D", "", b.ecrit).strip("0"))) / 6, "dividende": sens == "DIVIDENDE", "deduit": p is None or q is None, "sans_devise": not b.devise and any(n.devise for n in liste),
        "facteur": t["facteur"] != 1 or t["change"] is not None, "unite": bool(q is not None and q.valeur == 1 or p is not None and p.valeur == 1)})
    # ce qui mérite d'être relu avant d'enregistrer
    demesures = sens in ("ACHAT", "VENTE") and frais > 0.15 * montant + 30             # des frais pareils viennent d'une autre opération
    doutes = [nom for nom, douteux in (("montants", fiable < SEUIL_MONTANTS or demesures), ("sens", force_sens < 1 or annulation), ("date", fiable_date < SEUIL_DATE), ("frais", not regle["total_sur"])) if douteux]
    return {"date": date, "sens": sens, "isin": isin, "codes": {} if isin else code_titre(zone), "libelle": nom_du_titre(zone, isin),
            "quantite": quantite, "cours": cours, "devise": _livre(devise_montant), "frais": round(frais, 2) or None, "montant": round(montant, 6),
            "net": net.valeur if net is not None else None, "devise_montant": _livre(devise_montant), "origine": origine,
            "obligation": t["facteur"] != 1 and not pence, "coupon_couru": regle["coupon"], "frais_surs": bool(regle["total_sur"]),
            "total": bool(t.get("total")), "note": round(t["note"], 1), "marge": round(marge, 1), "force_sens": round(force_sens, 1), "force_date": round(force_date, 1), "annulation": annulation, "preuves": preuves,
            "fiabilite": round(fiable, 3), "fiabilite_date": round(fiable_date, 3), "doutes": doutes, "sur": bool(date and sens) and not set(doutes) - {"frais"},
            "alternatives": [{"quantite": a["q"].valeur * (1 if a.get("pence") else a["facteur"]), "cours": a["p"].valeur * (a["facteur"] if a.get("pence") else 1), "frais": a["regle"]["frais"], "montant": a["b"].valeur}
                             for a in propositions[1:6] if a["p"] is not None and a["q"] is not None]}


def _livre(devise):
    return "GBP" if devise == "GBX" else devise


def _brut_moins_retenue(liste):
    """« 40,33  12,09  28,24 » sur une même ligne : dividende brut, retenue et net, sans dividende par titre."""
    par_ligne = {}
    for n in liste:
        if n.decimales == 2 and not n.pct and not n.unite and n.malus < 1 and n.role("IGNORE") < 3:
            par_ligne.setdefault(n.ligne, []).append(n)
    for i, ligne in par_ligne.items():
        for b, t, n in itertools.permutations(ligne[:8], 3):
            if b.debut < t.debut and b.debut < n.debut and b.valeur > n.valeur > t.valeur > 0.004 and abs(b.valeur - t.valeur - n.valeur) < 0.0051:
                q = next((x for x in liste if x.ligne == i and x.debut < b.debut and not x.devise and not x.pct and not x.decimales and x.role("IGNORE") < 2), None)
                return q, b, t, n
    return None


def _sans_arithmetique(liste, sens):
    """Avis qui n'écrit pas les trois nombres (souscription de parts, coupon sans dividende unitaire…) : la quantité et
    le montant désignés par leurs intitulés ; le cours est déduit. Jamais jugé aussi sûr qu'une égalité vérifiée."""
    # « Betrag / Stk. 0,03 EUR … Gesamt 36,60 EUR » : le montant d'un seul titre n'est pas celui de l'opération
    plancher = 0.01 * max((n.valeur for n in liste if max(n.role("NET"), n.role("BRUT")) >= 2.5 and n.decimales == 2 and n.devise and n.malus < 1 and n.role("IGNORE") < 2.5), default=0)

    def meilleur(role, condition):
        return max((n for n in liste if n.role(role) >= 2.5 and n.role("IGNORE") < 2.5 and n.malus < 1 and condition(n) and (role not in ("NET", "BRUT") or n.valeur >= plancher)),
                   key=lambda n: (n.role(role), -n.debut), default=None)
    q = meilleur("QTE", lambda n: not n.pct and (not n.devise or n.unite) and max(n.role("FRAIS"), n.role("TAXE"), n.role("CHANGE")) < 2.5)
    brut = meilleur("BRUT", lambda n: n.decimales <= 2 and not n.pct and not n.unite and n.devise)
    if brut is None and sens == "DIVIDENDE":
        brut = meilleur("REVENU", lambda n: n.decimales == 2 and not n.pct and not n.unite and n.devise and max(n.role("TAXE"), n.role("FRAIS")) < 2.5)
    net = meilleur("NET", lambda n: n.decimales <= 2 and not n.pct and not n.unite and n.devise)
    p = meilleur("COURS", lambda n: n.devise and not n.unite and not n.pct and n.role("CHANGE") < 2.5)
    if p is brut or p is net:
        p = None
    base = {"q": q, "p": p, "facteur": 1.0, "change": None, "sens_change": 1}
    if sens == "DIVIDENDE" and (trouve := _brut_moins_retenue(liste)):
        q, b, retenue, net = trouve
        return dict(base, q=q, p=None, b=b, note=10.0, regle={"net": net, "frais": retenue.valeur, "prouve": True, "total_sur": True, "taux": None, "facteur": 1.0, "coupon": None})
    if net is None and not any(n.devise for n in liste):     # document sans aucune devise écrite
        net = meilleur("NET", lambda n: n.decimales == 2 and not n.pct and not n.unite)
        p = p or meilleur("COURS", lambda n: n.decimales and not n.unite and not n.pct)
    if q is not None and p is not None and net is not None and (brut is None or brut is net):
        produit = round(q.valeur * p.valeur, 2)              # le brut n'est pas écrit : quantité × cours ± frais = net
        calcule = Nombre(valeur=produit, debut=-9, fin=-8, ligne=net.ligne, ecrit=f"{produit:.2f}", signe="", devise=p.devise or net.devise, unite=False, pct=False,
                         pence=False, roles={"BRUT": 3.0}, decimales=2, malus=0, seul=("", None))
        regle = _regler(liste, calcule, sens)
        if regle["prouve"] and regle["net"] is not None and regle["frais"]:
            return dict(base, b=calcule, note=9.0, regle=regle)
    b = brut or net
    if b is None or (q is None and sens != "DIVIDENDE"):
        return None
    if p is not None and q is not None and abs(q.valeur * p.valeur - b.valeur) > 0.1 * b.valeur:
        base["p"] = None                                     # le « cours » lu ne correspond pas : on ne l'invente pas
    regle = _regler(liste, b, sens)
    return dict(base, b=b, note=4.0 + (3.0 if regle["prouve"] and regle["frais"] else 0) + (0.5 if q is not None else 0), regle=regle)


_DEBUT_DATE = re.compile(rf"\s{{0,4}}(?:\d{{1,2}}[/.\-]\d{{1,2}}[/.\-]\d{{2,4}}|\d{{4}}[\-/.]\d{{2}}[\-/.]\d{{2}}|\d{{1,2}}[ .\-]{{1,2}}(?:{_MOIS})\b|(?:{_MOIS})\.? \d{{1,2}}\b)", re.IGNORECASE)


def _fiches_du_releve(lignes, par_ligne, par_date):
    """Découpe en fiches (listes de numéros de lignes) : une par ligne chiffrée, ou une par bloc commençant par une date."""
    if not par_date:
        return [[i] for i in sorted(par_ligne)]
    fiches = []
    for i, l in enumerate(lignes):
        if _DEBUT_DATE.match(_plat_meme_longueur(l)):
            fiches.append([i])
        elif fiches and l.strip() and i - fiches[-1][0] <= 9:
            fiches[-1].append(i)
    return fiches


def _colonnes_du_releve(fiches, par_ligne, lignes):
    """[(fiche, trio)] : le trio de chaque fiche, choisi par les colonnes. Dans un tableau, quantité, cours et montant
    gardent la même place d'une ligne à l'autre : la disposition qui se vérifie sur le plus de lignes est la bonne."""
    essais, notes = [], {}
    for fiche in fiches:
        liste = [n for i in fiche for n in par_ligne.get(i, [])]
        places = {d: k for k, d in enumerate(sorted({n.debut for n in liste}))}
        if not 3 <= len(places) <= 24:
            continue
        par_place = {}
        for t in trios(liste, " ".join(lignes[i] for i in fiche), banals=True):
            q, p, b = (places[t[k].debut] for k in "qpb")
            cle = (p - q, b - q, t["facteur"], t["change"] is None)
            if cle not in par_place and not t["q"].valeur == t["p"].valeur == 1:
                par_place[cle] = t
        if par_place:
            essais.append((fiche, par_place))
            for cle, t in par_place.items():                 # « 1 × 3 050 = 3 050 » se vérifie toujours : ne vote pas
                if t["q"].valeur != 1 and t["p"].valeur != 1:
                    notes.setdefault(cle, []).append(t["note"])
    if len(essais) < 2:
        return [], 0.0
    totaux = {cle: sum(1 + max(-0.8, min(1.5, n / 10)) for n in v) for cle, v in notes.items()}
    retenues = [c for c in sorted(totaux, key=lambda c: -totaux[c]) if len(notes[c]) >= 2 or max(notes[c]) >= 9][:6]
    resultat = []
    for fiche, par_place in essais:
        cle = next((c for c in retenues if c in par_place and (len(notes[c]) >= 3 or par_place[c]["note"] >= 4)), None)
        if cle and totaux[cle] >= 0.25 * totaux[retenues[0]] or cle and par_place[cle]["note"] >= 9:
            resultat.append((fiche, dict(par_place[cle], note=max(par_place[cle]["note"], min(11.0, 6.0 + 2 * len(notes[cle]))))))
    return resultat, sum(totaux[c] for c in retenues[:1])


def _lire_releve(t):
    """Relevé d'opérations : une opération par ligne (ou par bloc daté) qui porte quantité × cours = montant. Le titre
    est dans la fiche, sinon dans l'intitulé qui la précède (section par titre) ou qui la suit."""
    lignes, liste = t.split("\n"), nombres(t)
    par_ligne = {}
    for n in liste:
        par_ligne.setdefault(n.ligne, []).append(n)
    ops, _ = max((_colonnes_du_releve(_fiches_du_releve(lignes, par_ligne, d), par_ligne, lignes) for d in (False, True)), key=lambda x: (len(x[0]), x[1]))
    if len(ops) < 2:
        return []
    codes = {}
    for code, position in isins(t):
        codes.setdefault(t.count("\n", 0, position), code)
    dedans = sum(any(i in codes for i in fiche) for fiche, _ in ops)
    premiers = [fiche[0] for fiche, _ in ops]
    apres = not dedans and codes and min(codes) > premiers[0] and any(premiers[0] < c < premiers[1] for c in codes)
    signes = {("-" if trio["q"].signe == "-" else "+") for _, trio in ops}
    signes_montant = {("-" if trio["b"].signe == "-" else "+") for _, trio in ops}
    resultat, isin, sens_titre = [], None, None
    for k, (fiche, trio) in enumerate(ops):
        debut, fin = fiche[0], fiche[-1] + 1
        precedent, suivant = ops[k - 1][0][-1] if k else max(-1, debut - 25), premiers[k + 1] if k + 1 < len(ops) else min(len(lignes), fin + 12)
        if dedans >= len(ops) / 2:                           # nom replié sur la ligne suivante
            fin = max(fin, next((j for j in range(fin, min(suivant, fin + 3)) if _DEBUT_DATE.match(lignes[j])), min(suivant, fin + 3)))
            isin = next((codes[j] for j in range(debut, fin) if j in codes), None)
        elif apres:
            fin = suivant
            isin = next((codes[j] for j in range(debut, fin) if j in codes), None)
        else:
            isin = next((codes[j] for j in range(fin - 1, precedent, -1) if j in codes), isin)
        zone = "\n".join(lignes[debut:fin])
        entete = "\n".join(lignes[precedent + 1:debut])
        titre = sens_operation(zone)[0]
        if titre is None:                                    # intitulé de section (« Käufe »), signe de la quantité ou du montant
            section = sens_operation(entete)[0] if entete.strip() else None
            sens_titre = section or sens_titre
            if len(signes) == 2:
                titre = "VENTE" if trio["q"].signe == "-" else "ACHAT"
            elif sens_titre:
                titre = sens_titre
            elif len(signes_montant) == 2:
                titre = "ACHAT" if trio["b"].signe == "-" else "VENTE"
            zone = ({"ACHAT": "Kauf: ", "VENTE": "Verkauf: ", "DIVIDENDE": "Dividende: "}[titre] if titre else "") + zone
        locaux = []
        copies = {}
        for n in liste:
            if debut <= n.ligne < fin:
                copies[id(n)] = c = copy.copy(n)
                c.ligne -= debut
                locaux.append(c)
        local = dict(trio, **{r: copies.get(id(trio[r]), trio[r]) for r in ("q", "p", "b", "change")})
        o = lire_operation(isin, zone, zone if dates(zone) else entete + "\n" + zone, locaux, local)
        if o:
            resultat.append(o)
    return resultat


def _mots(ligne):
    """Le gabarit d'une ligne : ses mots, sans les chiffres, achat et vente confondus (« Nr.60797017/1  Kauf » -> nr, operation)."""
    return set(re.findall(r"[a-z]{2,}", _SENS.sub(" operation ", plat(ligne))))


def _zones_repetees(t):
    """Plusieurs avis du même modèle bout à bout, parfois sur le même titre : une zone de texte par avis, coupée là où le
    gabarit recommence. Liste vide si le document ne contient qu'une opération."""
    lignes, groupes = t.split("\n"), {}
    for tr in trios(nombres(t), t, nombre=60):
        if tr["note"] < 8:
            break
        q = tr["q"]
        etendue = (min(tr[k].ligne for k in "qpb"), max(tr[k].ligne for k in "qpb"))
        debut = len(t[:q.debut]) - (t.rfind("\n", 0, q.debut) + 1)
        groupe = groupes.setdefault((tuple(sorted(_mots(lignes[q.ligne][:debut]))[-3:]), tr["p"].ligne - q.ligne, tr["b"].ligne - q.ligne), [])
        if all(etendue[0] > f or etendue[1] < d for (d, f), _ in groupe):
            groupe.append((etendue, q.ligne))
    groupe = sorted(max(groupes.values(), key=len, default=[]))
    if len(groupe) < 2:
        return []
    coupes, q1 = [0], groupe[0][1]
    for ((_, fin), _), ((debut, _), q2) in zip(groupe, groupe[1:]):
        # on remonte depuis chaque quantité tant que les lignes ressemblent à celles qui précèdent la première
        coupe, ici, manques = min(debut, q2), q1, 0
        for l in range(q2 - 1, fin, -1):
            b = _mots(lignes[l])
            pareille = next((k for k in range(ici - 1, max(-1, ici - 4), -1) for a in [_mots(lignes[k])] if a and b and len(a & b) >= 0.5 * min(len(a), len(b))), None)
            if pareille is not None:
                coupe, ici, manques = l, pareille, 0
            elif (manques := manques + 1) > 2:
                break
        coupes.append(coupe)
    coupes.append(len(lignes))
    return ["\n".join(lignes[a:b]) for a, b in zip(coupes, coupes[1:])]


_REINVESTI = re.compile(r"re-?invest\w*|wiederanlage\w*|kauf aus ertrag|herbelegg\w*|reinver[st]\w*")


def _achat_reinvesti(dividende, t):
    """Dividende réinvesti d'office : l'achat de parts écrit dans le même document (« 0,385 × 273,28 = 105,19 »)."""
    recu = [x for x in (dividende["net"], dividende["montant"], (dividende["montant"] or 0) - (dividende["frais"] or 0)) if x]
    for tr in trios(nombres(t), t):
        q = tr["q"].valeur * tr["facteur"]
        if tr["note"] >= 4 and not tr["change"] and abs(q - (dividende["quantite"] or 0)) > 1e-6 and any(abs(tr["b"].valeur - x) <= 0.011 for x in recu):
            return dict(dividende, sens="ACHAT", quantite=q, cours=tr["p"].valeur, montant=tr["b"].valeur, frais=None, net=None, origine=None, alternatives=[],
                        preuves=[f"{_nombre_lisible(q)} × {_nombre_lisible(tr['p'].valeur)} = {_nombre_lisible(tr['b'].valeur)}"])
    return None


def lire(texte):
    """Opérations d'un avis ou d'un relevé : liste de dict(date, sens, isin, codes, libelle, quantite, cours, devise,
    frais, montant, net, preuves, note, sur…). Rien n'est oublié en silence : un titre cité sans opération lue, ou un
    dividende réinvesti dont l'achat n'est pas trouvé, renvoie tout le document à la relecture (doute « autres »)."""
    t = preparer(texte)
    ops = _lire(t)
    if len(ops) == 1 and ops[0]["sens"] == "DIVIDENDE" and _REINVESTI.search(plat(t)):
        achat = _achat_reinvesti(ops[0], t)
        ops, oubli = (ops + [achat], False) if achat else (ops, True)
    else:
        oubli = False
    for o in ops:
        if o["isin"] and not o["libelle"]:
            o["libelle"] = nom_du_titre(t, o["isin"])        # écrit une seule fois, au-dessus de plusieurs ordres du même titre
    cites, lus = {code for code, _ in isins(t)}, {o["isin"] for o in ops}
    oubli = oubli or len(cites) > 1 and bool(cites - lus)
    return [dict(o, sur=o["sur"] and not oubli and "frais" not in o["doutes"], doutes=o["doutes"] + ["autres"] * oubli) for o in ops]


def _lire(t):
    releve = _lire_releve(t)
    surs = [o for o in releve if o["sur"]]
    if len(surs) >= 4 and len({o["isin"] for o in surs}) > 2:
        return releve
    simples = [o for o in (lire_operation(isin, zone, t) for isin, zone in _segments(t)) if o]
    zones = _zones_repetees(t)
    if len(zones) > len(simples):
        seul = next(iter(dict.fromkeys(code for code, _ in isins(t))), None)
        repetees = [dict(o, libelle="") if seul and not isins(zone) else o
                    for zone in zones for o in [lire_operation(next((code for code, _ in isins(zone)), seul), zone, t)] if o]
        if sum(o["sur"] for o in repetees) > sum(o["sur"] for o in simples) and not _un_seul_ordre(repetees, simples):
            simples = repetees
    montants = lambda ops: sum(o["sur"] and o["net"] is not None and "frais" not in o["doutes"] for o in ops)
    if len(surs) == len(simples) > 1 and montants(releve) > montants(simples) and not _un_seul_ordre(releve, simples):
        return releve                                        # autant d'opérations, mais plus de montants réglés retrouvés
    if len(surs) <= max(1, sum(o["sur"] for o in simples)) or _un_seul_ordre(releve, simples):
        return simples
    return releve


def _un_seul_ordre(parties, simples):
    """Vrai si les lignes d'un document ne sont que le détail d'une seule opération : exécutée en plusieurs fois, écrite
    deux fois, ou accompagnée d'autres produits (frais × taux de change) qui n'ont pas la quantité lue."""
    if len({o["isin"] for o in parties}) != 1 or not simples or not simples[0]["sur"]:
        return False
    if simples[0]["total"]:
        return True                                          # « Summe 400 » : la somme des lignes qui la précèdent
    lue, quantites = simples[0]["quantite"] or 0, [o["quantite"] or 0 for o in parties]
    meme = lambda a, b: abs(a - b) < 1e-6 * max(1, b)
    return (len({(o["date"], o["sens"]) for o in parties if o["sur"]}) < 2 and meme(sum(quantites), lue)
            or len({(o["date"], o["sens"], o["quantite"], round(o["cours"] or 0, 6)) for o in parties}) == 1 or not any(meme(q, lue) for q in quantites))
