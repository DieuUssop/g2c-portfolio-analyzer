"""
lecture_pdf.py — Autour de la lecture d'un avis d'opéré : relevés, formulaire, modèles, anonymisation.

La lecture elle-même (dates, nombres, sens, quantité × cours = montant) est dans src/lecteur_avis.py. Ce module s'en
sert pour les documents qui ne sont pas un simple avis (relevé de positions, opération sur titres, relevé ligne par
ligne, relevé d'espèces, Interactive Brokers), pour préremplir le formulaire quand un doute subsiste, pour retenir les
modèles appris, pour contrôler ce qui a été lu et pour anonymiser un document avant un signalement.
"""

import re
import unicodedata

import pandas as pd

from . import cryptos
from . import import_fichier as imp
from . import lecteur_avis, places, releves_courtiers

# ----------------------------------------------------------------------
# 1. Texte « codé » : il s'affiche bien, mais l'extraction donne du charabia
# ----------------------------------------------------------------------
MOTS_COURANTS = re.compile(r"\b(?:le|la|les|de|des|du|et|en|au|date|cours|quantit|montant|frais|total|achat|vente|"
                           r"valeur|the|of|and|to|in|price|buy|sell|value|eur|usd|der|die|und|von|zu|kurs|betrag|datum|"
                           r"il|di|per|prezzo|importo|van|het|een|koers|el|los|fecha|precio|data|kwota|og|och|dato|antal)\w*", re.IGNORECASE)


def date_plausible(date):
    """Une date d'opération ne peut pas être dans le futur (ni avant 1990) : « 28/09/2028 » lu à la
    place de « 28/09/2026 » sur une image est refusé, et le formulaire prend le relais."""
    import datetime
    jour = pd.to_datetime(str(date or "").replace(".", "/").replace("-", "/"), dayfirst=True, errors="coerce")
    if pd.isna(jour):
        return True                               # format inconnu : on ne bloque pas ici
    return pd.Timestamp("1990-01-01") <= jour <= pd.Timestamp(datetime.date.today()) + pd.Timedelta(days=1)


def texte_illisible(texte):
    """Vrai si le texte extrait d'un PDF est inutilisable : glyphes sans correspondance
    « (cid:12) », caractères de contrôle ou privés, ou aucun mot courant."""
    brut = (texte or "").strip()
    if len(brut) < 20:
        return False                         # pas de texte du tout : c'est un scan, traité à part
    if brut.count("(cid:") >= 5:
        return True
    visibles = [c for c in brut if not c.isspace()]
    etranges = sum(1 for c in visibles if unicodedata.category(c) in ("Cc", "Co", "Cn", "Cs") or c == "�")
    if etranges > 0.15 * len(visibles):
        return True
    lettres = sum(c.isalpha() for c in visibles)
    if lettres < 0.25 * len(visibles):
        return True
    return len(brut) > 80 and len(MOTS_COURANTS.findall(brut)) < 2


# ----------------------------------------------------------------------
# 2. Dates, nombres, titres et opérations : une seule définition, dans src/lecteur_avis.py
# ----------------------------------------------------------------------
dates, nombres, isins = lecteur_avis.dates, lecteur_avis.nombres, lecteur_avis.isins
MOTIF_MORCEAU = re.compile(r"(?<![\w.,/:])([+\-]?)(\d+(?:[.,']\d+)*)(?!\d|[.,']\d)(?![\w/:])(?!\s*%)")
LIGNES_SANS_MONTANT = re.compile(r"compte|account|client|n°|num[ée]ro|r[ée]f[ée]rence|reference|order\s*id|"
                                 r"ordre\s*n|iban|bic|siren|siret|t[ée]l[ée]phone|phone|\bt[ée]l\b|\bfax\b|code\s*postal|"
                                 r"\brcs\b|capital\s*(?:social\s*)?de|§|\bnr\b\.?|\bhrb\b|trade\s*id|order-id|trade-id|"
                                 r"ust-?id|vat-?id|\bdepot\b|\bseite\b|\bpage\b|\bauftrag\b",
                                 re.IGNORECASE)
# des sociétés cotées portent ces mots dans leur nom : Kaufman & Broad, Best Buy, Vente-unique.com
MOTIF_SENS = re.compile(r"(?:(?<=order)|(?<![a-zà-ÿ]))(rachat|achat|vente(?!-unique)|souscription|(?<!best )buy|sell|bought|sold|kauf(?!man)|verkauf|"
                        r"zeichnung|compra|venta|acquisto|vendita|aankoop|verkoop|sparplan|savings\s*plan|round\s*up|saveback|"
                        r"reprise\s+(?:sicav|f\.?\s?c\.?\s?p\b\.?|opc\w*)|"
                        r"investissement\s*programm[ée]|piano\s*d['’i]\s*investimento|plan\s*de\s*inversi[óo]n|"
                        r"dividende|dividend|dividendo|aussch[üu]ttung|coupon|distribution)", re.IGNORECASE)
MOTIF_DEVISE = re.compile(r"(?<![A-Z])(EUR|USD|GBP|GBX|CHF|JPY|CAD|AUD|HKD|DKK|SEK|NOK)(?![A-Z])|(€|\$|£)")
SYMBOLES = {"€": "EUR", "$": "USD", "£": "GBP"}


def _sans_accents(texte):
    return "".join(c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c)).lower()


def _valeurs(texte_nombre):
    """Lectures possibles d'un nombre écrit : « 3,512 » = 3,512 (français) ou 3 512 (anglais)."""
    lectures = set()
    principal = imp.convertir_nombres(pd.Series([texte_nombre])).iloc[0]
    if principal == principal:
        lectures.add(round(abs(principal), 6))
    nu = texte_nombre.lstrip("+-")
    if re.fullmatch(r"\d{1,3},\d{3}", nu):                      # « 3,512 » : aussi 3 512 à l'anglaise
        lectures.add(float(nu.replace(",", "")))
    if re.fullmatch(r"\d{1,3}\.\d{3}", nu):                     # « 1.705 » : aussi 1 705 à l'allemande
        lectures.add(float(nu.replace(".", "")))
    return lectures


def date_execution(texte):
    """La date d'exécution écrite dans un document (jamais celle d'édition ou de règlement si une meilleure existe)."""
    return lecteur_avis.date_operation(texte, "ACHAT")[0]


def _devise(texte):
    """La devise la plus écrite du document (sans les paires « USD/EUR » ni « COURS EN USD »)."""
    texte = re.sub(r"(?:cours|price|kurs|prix)\s*(?:en|in)\s*[A-Z]{3}|[A-Z]{3}\s*/\s*[A-Z]{3}", " ", texte, flags=re.IGNORECASE)
    toutes = [m.group(1) or SYMBOLES[m.group(2)] for m in MOTIF_DEVISE.finditer(texte)]
    return max(set(toutes), key=toutes.count) if toutes else ""


def lire_par_le_contenu(texte):
    """Opérations du document lues par le vocabulaire et l'arithmétique (src/lecteur_avis.py), quels que soient la banque
    et le pays : liste de dict(date, sens, isin, libelle, quantite, cours, devise, frais, montant, sur, preuves…)."""
    operations = lecteur_avis.lire(texte)
    for o in operations:
        o["isin"] = o["isin"] or lecteur_avis.identifiant_sans_isin(o)
        o["sur"] = o["sur"] and bool(o["isin"]) and date_plausible(o["date"])
        PREUVES[(o["isin"], o["date"])] = {c: o[c] for c in ("sens", "libelle", "quantite", "cours", "devise", "frais", "montant", "net", "preuves", "doutes", "fiabilite")}
        if o["date"] and o["cours"] and o["quantite"]:
            # toutes les lectures cohérentes (la retenue comprise) : le cours du marché ce jour-là peut départager
            ALTERNATIVES[(o["isin"], o["date"])] = [{"quantite": o["quantite"], "cours": o["cours"], "frais": o["frais"]}] + o["alternatives"]
    return operations


def lire_document(textes):
    """Toutes les opérations d'un document, certaines ou à relire. Un relevé de compte connu (DEGIRO, Trade Republic,
    coupons) a sa propre lecture ; sinon, un avis par page ou un relevé sur plusieurs pages : la lecture qui prouve le
    plus d'opérations l'emporte."""
    pages = list(dict.fromkeys(t for t in textes if t.strip()))              # une page imprimée deux fois (« Duplicata ») compte une fois
    releve = releves_courtiers.lire("\n".join(pages))
    if releve is not None:
        for o in releve:
            o["sur"] = o["sur"] and date_plausible(o["date"])
            if o["isin"] and o["sens"]:
                PREUVES[(o["isin"], o["date"])] = {c: o[c] for c in ("sens", "libelle", "quantite", "cours", "devise", "frais", "montant", "net", "preuves", "doutes", "fiabilite")}
        return releve
    lectures = [[o for t in pages for o in lire_par_le_contenu(t)]]
    if len(pages) > 1:
        lectures.append(lire_par_le_contenu("\n".join(pages)))
    return max(lectures, key=lambda ops: (bool(ops) and all(o["sur"] for o in ops), sum(o["sur"] for o in ops), -len(ops)), default=[])


# Lectures alternatives des dernières opérations lues : (isin, date) -> [alternatives, quantité, cours]
ALTERNATIVES = {}
# Ce qui a prouvé chaque opération lue, montré à l'utilisateur : (isin, date) -> preuves, doutes…
PREUVES = {}


def arbitrer_par_le_marche(transactions, historique, isin_par_ticker, tolerance=0.15, proche=0.05):
    """Départage par les cours du marché : si le cours lu s'écarte de plus de 15 % du cours de
    clôture du jour de l'opération alors qu'une autre lecture cohérente du document (quantité ×
    cours = montant) tombe à moins de 5 % de ce cours, c'est cette autre lecture qui est retenue.
    Renvoie (transactions, notes)."""
    if historique is None or transactions is None or transactions.empty:
        return transactions, []
    t = transactions.copy()
    notes = []
    for i, ligne in t.iterrows():
        isin = isin_par_ticker.get(ligne["ticker"])
        if not isin or ligne["type"] not in ("ACHAT", "VENTE") or ligne["ticker"] not in historique.columns:
            continue
        date = pd.Timestamp(ligne["date"]).strftime("%d/%m/%Y")
        entree = ALTERNATIVES.get((isin, date))
        if not entree:
            continue
        cours_marche = imp._valeur_au(historique[ligne["ticker"]], pd.Timestamp(ligne["date"]))
        if not cours_marche or cours_marche != cours_marche:
            continue
        if abs(ligne["prix"] / cours_marche - 1) <= tolerance:
            continue
        meilleure = min(entree, key=lambda a: abs(a["cours"] / cours_marche - 1))
        if abs(meilleure["cours"] / cours_marche - 1) <= proche:
            t.at[i, "quantite"] = meilleure["quantite"]
            t.at[i, "prix"] = meilleure["cours"]
            if meilleure["frais"] is not None:
                t.at[i, "frais"] = meilleure["frais"]
            notes.append({"ticker": ligne["ticker"], "date": date, "ancien": float(ligne["prix"]),
                          "nouveau": meilleure["cours"], "marche": float(cours_marche)})
    return t, notes


def en_ligne_avis(operation):
    """dict -> ligne au format import_fichier.COLONNES_AVIS (textes)."""
    def nombre(x):
        return "" if x is None else f"{x:.8f}".rstrip("0").rstrip(".")
    sens = operation["sens"] or "ACHAT"
    quantite = operation["quantite"]
    return [operation["date"] or "", sens, operation["isin"], operation["libelle"] or operation["isin"],
            nombre(quantite), nombre(operation["cours"]), operation["devise"] or "",
            nombre(operation["frais"]) if operation["frais"] else "", nombre(operation["montant"])]


# ----------------------------------------------------------------------
# 6. Pour le formulaire de secours : tout ce qui a été trouvé
# ----------------------------------------------------------------------
def candidats(textes):
    """Ce que contient le document, pour préremplir le formulaire (src/vues_pdf.py) : dates, codes ISIN (avec un nom),
    nombres dans leur contexte, sens, devise, la meilleure lecture et ce qu'elle a de douteux."""
    texte, operations = lecteur_avis.preparer("\n".join(textes)), lire_document(textes)
    proposition = max(operations, key=lambda o: (o["sur"], o["fiabilite"]), default=None)
    vus, liste_nombres = set(), []
    # « 5 650,20 » peut être 5 650,20 ou « 5 » puis « 650,20 » : toutes les lectures sont proposées
    for c in nombres(texte):
        if (c.ecrit, c.debut) not in vus:
            vus.add((c.ecrit, c.debut))
            debut = max(texte.rfind("\n", 0, c.debut) + 1, c.debut - 30)               # l'intitulé de sa ligne, sinon la ligne du dessus
            debut = debut if re.search(r"[^\W\d_]{2}", texte[debut:c.debut]) else max(0, c.debut - 30)
            coupe = debut > 0 and not texte[debut - 1].isspace() and not texte[debut].isspace()
            contexte = re.sub(r"^\S+\s" if coupe else "^", "", texte[debut:c.debut]) + "[" + c.ecrit + "]" + texte[c.fin:c.fin + 12].split("\n")[0]
            liste_nombres.append({"valeur": c.valeur, "ecrit": c.ecrit, "contexte": " ".join(contexte.split())})
    return {
        "dates": list(dict.fromkeys(d[0] for d in dates(texte))),
        "date_proposee": (proposition or {}).get("date") or date_execution(texte),
        "isins": [(code, lecteur_avis.nom_du_titre(texte, code)) for code in dict.fromkeys(c for c, _ in isins(texte))],
        "nombres": liste_nombres,
        "sens": lecteur_avis.sens_operation(texte)[0],
        "devise": (proposition or {}).get("devise") or _devise(texte) or "EUR",
        "proposition": proposition,
        "operations": operations,
        "texte": texte,
    }


# ----------------------------------------------------------------------
# 7. Modèles appris : le formulaire complété une fois sert pour les avis suivants du même type
# ----------------------------------------------------------------------
# Un « modèle » retient, pour un type de document (reconnu à son vocabulaire), l'intitulé qui
# précède chaque information (« Nominal », « Qté exécutée », « Px moyen »…). Il ne contient
# aucun montant ni aucun nom en clair : le vocabulaire du document est gardé sous forme
# d'empreintes (hachage), et seuls les intitulés choisis sont lisibles.
SEUIL_MODELE = 0.6
MOTIF_CODE_SENS = re.compile(r"\b(sens|op[ée]ration|op\.|nature|type|side)\s*:?\s*([A-Za-z]{1,12})\b", re.IGNORECASE)
CHAMPS_MODELE = ("quantite", "cours", "frais", "montant")


def _fichier_modeles():
    from .base_titres import DOSSIER
    return DOSSIER / "modeles_pdf.json"


def _empreinte(texte):
    """Vocabulaire du document (mots de 3 lettres ou plus, sans chiffres), haché."""
    import hashlib
    mots = set(re.findall(r"[a-z]{3,}", _sans_accents(texte or "")))
    mots -= set(lecteur_avis.MOIS)
    return {hashlib.sha1(m.encode()).hexdigest()[:10] for m in mots}


def _ressemblance(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def charger_modeles():
    import json
    fichier = _fichier_modeles()
    try:
        return json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else []
    except (OSError, ValueError):
        return []


def _enregistrer_modeles(modeles):
    import json
    fichier = _fichier_modeles()
    try:
        fichier.parent.mkdir(parents=True, exist_ok=True)
        fichier.write_text(json.dumps(modeles[-50:], ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass                                     # dossier en lecture seule : on n'apprend pas


def _mots_avant(ligne_avant):
    """Les (au plus) trois derniers mots avant une valeur : son intitulé."""
    mots = re.findall(r"[a-z]+", _sans_accents(ligne_avant))
    return " ".join(mots[-3:])


def _etiquette_de(texte, valeur):
    """Intitulé et rang de la valeur sur sa ligne (rang = nombre de valeurs entre l'intitulé et
    elle). Les écritures « entières » (« 3 251,00 ») sont préférées à leurs morceaux."""
    if valeur is None:
        return None
    possibles = [c for c in nombres(texte) if abs(c.valeur - abs(valeur)) <= max(0.0051, 1e-6 * abs(valeur))]
    if not possibles:
        return None
    c = max(possibles, key=lambda x: x.fin - x.debut)
    avant = texte[texte.rfind("\n", 0, c.debut) + 1:c.debut]
    # découper ce qui précède en « morceaux de mots » séparés par des nombres :
    # l'intitulé est le dernier morceau qui contient des mots ; le rang compte les nombres après lui
    morceaux = re.split(r"[+\-]?\d[\d\s.,']*", avant)
    for rang, morceau in enumerate(reversed(morceaux)):
        etiquette = _mots_avant(morceau)
        if etiquette:
            return {"etiquette": etiquette, "rang": rang}
    return None


def apprendre(texte, operation):
    """Retient le modèle d'un document après que l'utilisateur a complété le formulaire.
    operation : dict(date « JJ/MM/AAAA », type, quantite, cours, frais, montant)."""
    champs = {nom: _etiquette_de(texte, operation.get(nom)) for nom in CHAMPS_MODELE}
    champs = {k: v for k, v in champs.items() if v}
    if not champs.get("quantite") or not champs.get("cours"):
        return False                              # rien de réutilisable
    date = next((d for d in dates(texte) if d[0] == operation.get("date")), None)
    modele = {"empreinte": sorted(_empreinte(texte)), "champs": champs, "type": operation.get("type"),
              "date": _mots_avant(date[3]) if date else "", "sens": {}}
    # sens écrit en code (« Sens : A », « Op. : S ») : on retient la correspondance code -> type
    code = MOTIF_CODE_SENS.search(texte)
    if code and not MOTIF_SENS.search(texte) and operation.get("type"):
        modele["sens"] = {code.group(2).lower(): operation["type"]}
    anciens = [m for m in charger_modeles() if _ressemblance(set(m["empreinte"]), set(modele["empreinte"])) >= 0.85]
    for ancien in anciens:                       # garder les codes de sens déjà appris
        modele["sens"] = {**ancien.get("sens", {}), **modele["sens"]}
    modeles = [m for m in charger_modeles()
               if _ressemblance(set(m["empreinte"]), set(modele["empreinte"])) < 0.85]
    _enregistrer_modeles(modeles + [modele])
    return True


def _valeur_apres(texte, etiquette, rang):
    """La valeur qui suit l'intitulé (au rang donné) sur sa ligne, sinon la première de la ligne
    suivante."""
    lignes = texte.split("\n")
    for i, ligne in enumerate(lignes):
        plat = _sans_accents(ligne)
        mots = [(m.group(0), m.end()) for m in re.finditer(r"[a-z]+", plat)]
        cible = etiquette.split()
        for j in range(len(mots) - len(cible) + 1):
            if [w for w, _ in mots[j:j + len(cible)]] == cible:
                fin = mots[j + len(cible) - 1][1]
                apres = nombres(ligne[fin:])
                # écritures entières, dans l'ordre
                entieres = []
                for c in sorted(apres, key=lambda c: (c.debut, c.debut - c.fin)):
                    if not entieres or c.debut >= entieres[-1].fin:
                        entieres.append(c)
                if len(entieres) > rang:
                    return entieres[rang].valeur
                if not entieres and i + 1 < len(lignes):
                    suivante = nombres(lignes[i + 1])
                    if suivante:
                        return suivante[0].valeur
    return None


def lire_avec_modele(texte, modeles=None):
    """Opération lue avec le modèle appris le plus ressemblant (dict comme lire_par_le_contenu),
    ou None. Le résultat doit rester cohérent : quantité × cours = montant (à 1 % près) quand le
    modèle connaît l'intitulé du montant."""
    modeles = modeles if modeles is not None else charger_modeles()
    if not modeles:
        return None
    empreinte = _empreinte(texte)
    meilleur = max(modeles, key=lambda m: _ressemblance(set(m["empreinte"]), empreinte))
    if _ressemblance(set(meilleur["empreinte"]), empreinte) < SEUIL_MODELE:
        return None
    valeurs = {nom: _valeur_apres(texte, ch["etiquette"], ch["rang"]) for nom, ch in meilleur["champs"].items()}
    trouves = isins(texte)
    if not (trouves and valeurs.get("quantite") and valeurs.get("cours")):
        return None
    q, p, montant = valeurs["quantite"], valeurs["cours"], valeurs.get("montant")
    if montant and abs(q * p - montant) > 0.01 * montant + 0.011 and \
            abs(q * p + (valeurs.get("frais") or 0) - montant) > 0.011 and \
            abs(q * p - (valeurs.get("frais") or 0) - montant) > 0.011:
        return None
    date = None
    if meilleur.get("date"):
        for d in dates(texte):
            if _mots_avant(d[3]) == meilleur["date"]:
                date = d[0]
                break
    date = date or date_execution(texte)
    isin = trouves[0][0]
    sens = lecteur_avis.sens_operation(texte)[0]
    if not sens:
        code = MOTIF_CODE_SENS.search(texte)
        sens = meilleur.get("sens", {}).get(code.group(2).lower()) if code else meilleur.get("type")
        if not sens:
            return None                          # code de sens jamais vu : on redemande
    return {"date": date, "sens": sens, "isin": isin, "libelle": lecteur_avis.nom_du_titre(texte, isin)[:60], "quantite": q,
            "cours": p, "devise": _devise(texte), "frais": valeurs.get("frais"),
            "montant": montant or round(q * p, 2), "sur": bool(date), "net": None, "alternatives": []}


# ----------------------------------------------------------------------
# 9. Contrôles après lecture
# ----------------------------------------------------------------------
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
BOURSES_DU_DIMANCHE = {".SR", ".QA", ".KW", ".CA", ".TA"}               # Riyad, Doha, Koweït, Le Caire ; Tel-Aviv jusqu'en janvier 2026


def _cote_ce_jour(ticker, jour):
    """Un cryptoactif cote tous les jours ; quelques bourses, le dimanche."""
    return cryptos.est_une_crypto(ticker) or (jour == 6 and places.suffixe(ticker) in BOURSES_DU_DIMANCHE)


def controles(tableau_avis, transactions):
    """Points à vérifier après la lecture d'un PDF : liste de {"texte": modèle de phrase,
    "valeurs": {...}} (traduits à l'affichage).

    tableau_avis : lignes lues (colonnes import_fichier.COLONNES_AVIS), avec le montant écrit ;
    transactions : opérations obtenues (date, type, ticker, quantite, prix, frais)."""
    messages = []
    # 1. montant écrit = quantité × cours ± frais (à 1 % près)
    if tableau_avis is not None and "Montant" in getattr(tableau_avis, "columns", []):
        for _, l in tableau_avis.iterrows():
            q, c, f, m = imp.convertir_nombres(pd.Series([l.get("Quantité"), l.get("Cours"), l.get("Frais") or "0",
                                                          l.get("Montant")]))
            if any(v != v for v in (q, c, m)) or imp.classer_type(l.get("Sens", "")) == "DIVIDENDE":
                continue
            f = 0.0 if f != f else f
            brut = abs(q) * c
            if min(abs(m - brut), abs(m - brut - f), abs(m - brut + f)) > 0.01 * max(brut, 1) + 0.02:
                messages.append({"texte": "{isin} : le montant écrit ({montant}) ne correspond pas à quantité × cours "
                                          "± frais ({calcul}) : vérifiez la quantité et le cours.",
                                 "valeurs": {"isin": l.get("ISIN", ""), "montant": f"{m:.2f}",
                                             "calcul": f"{brut:.2f}"}})
    if transactions is None or transactions.empty:
        return messages
    for _, l in transactions.iterrows():
        date = pd.Timestamp(l["date"])
        # 2. jour sans bourse (samedi, dimanche) : souvent la date d'édition prise pour l'exécution
        if date.weekday() >= 5 and l["type"] in ("ACHAT", "VENTE") and not _cote_ce_jour(l["ticker"], date.weekday()):
            messages.append({"texte": "{ticker} : opération datée d'un {jour} ({date}), jour sans bourse : vérifiez "
                                      "la date d'exécution.",
                             "valeurs": {"ticker": l["ticker"], "jour": JOURS[date.weekday()],
                                         "date": date.strftime("%d/%m/%Y")}})
        # 3. frais inhabituels (plus de 3 % du montant)
        brut = abs(l["quantite"]) * l["prix"]
        if l["type"] in ("ACHAT", "VENTE") and brut > 0 and l["frais"] > 0.03 * brut:
            messages.append({"texte": "{ticker} : frais de {frais} pour un montant de {montant} (plus de 3 %) : "
                                      "vérifiez les frais.",
                             "valeurs": {"ticker": l["ticker"], "frais": f"{l['frais']:.2f}", "montant": f"{brut:.2f}"}})
    # 4. même opération deux fois (plusieurs PDF, ou un avis en double dans le même fichier)
    cles = transactions[["date", "type", "ticker", "quantite", "prix"]].astype(str).agg("|".join, axis=1)
    for cle in cles[cles.duplicated()].unique():
        ticker, date = cle.split("|")[2], pd.Timestamp(cle.split("|")[0]).strftime("%d/%m/%Y")
        messages.append({"texte": "{ticker} : la même opération apparaît deux fois ({date}) : avis envoyé en double ?",
                         "valeurs": {"ticker": ticker, "date": date}})
    return messages


# ----------------------------------------------------------------------
# 10. Rapport anonymisé : pour envoyer un PDF mal lu sans données personnelles
# ----------------------------------------------------------------------
MOTS_PERSONNELS = re.compile(r"(?:\b(?:m|mr|mrs|ms|mme|mlle|dr)\.(?=\s)|\b(?:mme|mlle|monsieur|madame|mademoiselle|mr|"
                             r"mrs|ms|titulaire|client|cliente|adresse|address|n[ée]e?\s+le|nom|name|holder|herrn?|"
                             r"frau)\b)", re.IGNORECASE)


MOTIF_RUE = re.compile(r"\b\d{1,4}\s*(?:bis|ter)?,?\s+(?:rue|avenue|av\.|boulevard|bd|place|chemin|all[ée]e|impasse|"
                       r"route|quai|square|street|road|lieu-dit|r[ée]sidence)\b", re.IGNORECASE)


def _masquer_iban(m):
    """Un IBAN est masqué ; un code ISIN suivi d'un mot (« FR0000121014 QUANTITE », qui a la forme
    d'un IBAN) est gardé."""
    code = m.group(0)
    if imp.isin_plausible(code.replace(" ", "")) or imp.isin_valide(code[:12]):
        return code
    return "[IBAN]"


MOTS_NOM_FICHIER = {"avis", "opere", "opéré", "operation", "opération", "releve", "relevé", "compte", "titres",
                    "credit", "crédit", "agricole", "mutuel", "boursorama", "boursobank", "bourse", "direct",
                    "fortuneo", "degiro", "ibkr", "interactive", "brokers", "trade", "republic", "saxo", "bnp",
                    "societe", "société", "generale", "générale", "lcl", "caisse", "epargne", "pea", "cto", "pme",
                    "assurance", "vie", "statement", "activity", "transactions", "account", "export", "portefeuille",
                    "dividende", "achat", "vente", "ordre", "action", "actions", "ost", "coupon", "bulletin", "confirmation", "execution", "pdf", "csv", "xlsx", "flex", "trading212",
                    "scalable", "revolut", "etoro", "swissquote", "keytrade", "linxea", "yomoni", "de", "d", "du", "le",
                    "la", "des", "et"}


def nom_fichier_anonyme(nom):
    """Nom de fichier sans nom propre : seuls les mots courants (avis, opéré, courtier, PEA, dates…)
    sont gardés, les autres deviennent « x » (« avis DUPONT.pdf » → « avis x.pdf »)."""
    nom = str(nom or "")
    base, point, extension = nom.rpartition(".")
    if not point:
        base, extension = nom, ""
    mots = re.split(r"([\s_\-]+)", base)
    garde = [m if (not m.strip(" _-") or m.lower() in MOTS_NOM_FICHIER or re.fullmatch(r"[\d\s._\-/]+", m))
             else "x" for m in mots]
    propre = re.sub(r"[^A-Za-z0-9._ \-]", "_", "".join(garde))[:80]
    return propre + ("." + re.sub(r"[^A-Za-z0-9]", "", extension)[:5] if extension else "")


def anonymiser(texte):
    """Texte sans données personnelles : lignes de nom et d'adresse, adresses électroniques,
    IBAN, téléphones, codes postaux et numéros de compte ou de référence sont masqués.
    Restent : codes ISIN, dates, montants et intitulés, qui suffisent à corriger la lecture."""
    lignes = []
    for ligne in (texte or "").split("\n"):
        if MOTS_PERSONNELS.search(ligne) or re.search(r"\b\d{5}\s+[A-ZÉÈ][A-Za-zÉÈéèêëàâîïôûüç\- ]{2,}$", ligne) \
                or MOTIF_RUE.search(ligne):
            lignes.append("[ligne masquée : nom ou adresse]")
            continue
        sans_montant = LIGNES_SANS_MONTANT.search(ligne)      # testé sur la ligne d'origine
        ligne = re.sub(r"[\w.+\-]+@[\w\-]+\.[\w.]+", "[e-mail]", ligne)
        ligne = re.sub(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,7}(?:\s?[A-Z0-9]{1,4})?\b", _masquer_iban, ligne)
        ligne = re.sub(r"(?:\+33\s?|\b0)[1-9](?:[\s.\-]?\d{2}){4}\b", "[téléphone]", ligne)
        if sans_montant:
            ligne = re.sub(r"\d[\d\s\-/.]{3,}\d|\d{4,}", "[numéro]", ligne)
        else:
            # longues suites de chiffres sans virgule (numéros), en gardant les ISIN, dates et montants
            ligne = re.sub(r"(?<![A-Z0-9])\d{7,}(?![,.]\d)", "[numéro]", ligne)
        lignes.append(ligne)
    return "\n".join(lignes)


def rapport_anonymise(textes, resultat=None, nom_fichier=""):
    """Texte à envoyer au créateur du logiciel pour améliorer la lecture d'un PDF."""
    texte = anonymiser("\n".join(textes))
    c = candidats([texte])
    lignes = ["Portfolio Tracker — rapport de lecture d'un PDF (anonymisé)",
              f"Fichier : {nom_fichier_anonyme(nom_fichier)}",
              f"Texte « codé » : {'oui' if texte_illisible(chr(10).join(textes)) else 'non'}",
              f"Codes ISIN : {[i for i, _ in c['isins']]}",
              f"Dates : {c['dates']} · date proposée : {c['date_proposee']}",
              f"Proposition : {c['proposition']}"]
    if resultat:
        lignes.append(f"Saisie de l'utilisateur : {resultat}")
    lignes += ["", "=== Texte lu (anonymisé) ===", texte]
    return "\n".join(lignes)


# ----------------------------------------------------------------------
# 11. Relevé de portefeuille (positions et prix de revient) : un portefeuille de départ
# ----------------------------------------------------------------------
MOTS_RELEVE_POSITIONS = re.compile(
    r"relev[ée]\s*(?:de|du)\s*(?:portefeuille|compte[\s-]*titres|titres|positions)|portefeuille\s*titres|"
    r"[ée]tat\s*(?:du|de)\s*portefeuille|valorisation\s*(?:du|de)\s*portefeuille|inventaire\s*(?:du|de)\s*portefeuille|"
    r"estimation\s*(?:du|de)\s*portefeuille|portfolio\s*(?:statement|valuation)|statement\s*of\s*holdings|"
    r"positions\s*(?:au|as\s*of)", re.IGNORECASE)
MOTS_DATE_RELEVE = re.compile(r"(?:\bau|arr[êe]t[ée]\s*au|as\s*of|valoris\w*|situation|en\s*date\s*du|date)\s*:?\s*$",
                              re.IGNORECASE)


def est_un_releve_de_positions(texte):
    return bool(MOTS_RELEVE_POSITIONS.search(texte or "")) and len({c for c, _ in isins(texte)}) >= 1


def lire_releve_positions(texte):
    """Positions d'un relevé de portefeuille : pour chaque ISIN, quantité × cours = valorisation
    (au centime près) et le prix de revient unitaire (PRU) : le nombre restant de la ligne le plus
    proche du cours, confirmé si quantité × (cours − PRU) = plus-value écrite. Renvoie une liste
    de dict (date du relevé, isin, libelle, quantite, cours, pru, devise) ou [] si une ligne n'est
    pas sûre."""
    if not est_un_releve_de_positions(texte):
        return []
    texte = lecteur_avis.preparer(texte)
    toutes = dates(texte)
    date = next((d[0] for d in toutes if MOTS_DATE_RELEVE.search(d[3])), toutes[0][0] if toutes else None)
    lignes, liste, positions = texte.split("\n"), nombres(texte), []
    ou = list(dict.fromkeys((code, texte.count("\n", 0, position)) for code, position in isins(texte)))
    for k, (isin, i) in enumerate(ou):
        if isin in (p["isin"] for p in positions):
            continue
        suivant = next((j for _, j in ou[k + 1:] if j > i), len(lignes))
        for fin in (i + 1, suivant):                         # les chiffres sur la ligne du code, sinon sur les suivantes
            ici = [n for n in liste if i <= n.ligne < fin]
            trouves = lecteur_avis.trios(ici, "\n".join(lignes[i:fin]))
            if trouves:
                break
        else:
            return []
        q, cours, valeur = (trouves[0][c] for c in "qpb")
        restants = [n for n in ici if n not in (q, cours, valeur) and n.debut not in (q.debut, cours.debut, valeur.debut) and n.malus < 1]
        pru = next((n.valeur for n in restants if MOTS_PRU.search(texte[max(0, n.debut - 30):n.debut])), None)
        proches = [n.valeur for n in restants if cours.valeur / 3 <= n.valeur <= cours.valeur * 3]
        if pru is None and proches:                          # confirmation : plus-value écrite = quantité × (cours − PRU)
            pru = next((p for p in proches if any(abs(n.valeur - abs(q.valeur * (cours.valeur - p))) < 0.02 for n in restants if n.valeur != p)),
                       min(proches, key=lambda p: abs(p - cours.valeur)))
        positions.append({"date": date, "isin": isin, "libelle": lecteur_avis.nom_du_titre(lignes[i], isin)[:60], "quantite": q.valeur,
                          "cours": cours.valeur, "pru": pru, "devise": cours.devise or valeur.devise or _devise(texte)})
    return positions


MOTS_PRU = re.compile(r"pru|prix\s*de\s*revient|prix\s*moyen|\bpam\b|cost\s*(?:price|basis)|average\s*(?:cost|price)",
                      re.IGNORECASE)


def positions_en_lignes_avis(positions):
    """Chaque position devient un achat au PRU (à défaut au cours), à la date du relevé."""
    def nombre(x):
        return f"{x:.6f}".rstrip("0").rstrip(".")
    return [[p["date"] or "", "ACHAT", p["isin"], p["libelle"] or p["isin"], nombre(p["quantite"]),
             nombre(p["pru"] or p["cours"]), p["devise"] or "", "", nombre(p["quantite"] * (p["pru"] or p["cours"]))]
            for p in positions]


# ----------------------------------------------------------------------
# 12. Opérations sur titres : division (split) ou regroupement d'actions
# ----------------------------------------------------------------------
MOTS_DIVISION = re.compile(r"division\s*(?:du\s*nominal|d['’]\s*actions?|des\s*actions)?|\bsplit\b|fractionnement",
                           re.IGNORECASE)
MOTS_REGROUPEMENT = re.compile(r"regroupement|reverse\s*split|consolidation\s*d", re.IGNORECASE)
MOTIF_DIVISE_PAR = re.compile(r"divis[ée]e?s?\s*par\s*(\d+)", re.IGNORECASE)
MOTIF_PARITE = re.compile(r"(?:parit[ée]|ratio|rapport\s*d['’]\s*[ée]change)?\s*:?\s*(\d+)\s*(?:actions?|titres?|shares?)?"
                          r"\s*(?:anciennes?|old|existantes?)?\s*(?:pour|contre|for|:|→|->)\s*(\d+)\s*"
                          r"(?:actions?|titres?|shares?)?\s*(?:nouvelles?|new)", re.IGNORECASE)
MOTIF_PARITE_SIMPLE = re.compile(r"(?:parit[ée]|ratio)\s*:?\s*(\d+)\s*(?:pour|:|/|for)\s*(\d+)", re.IGNORECASE)
MOTS_DATE_EFFET = re.compile(r"(?:effet|ex[\s-]*date|d[ée]tachement|[àa]\s*compter\s*du|effective|r[ée]alis[ée]e?\s*le|"
                             r"date\s*de\s*l['’]\s*op[ée]ration)[^\n\d]{0,25}$", re.IGNORECASE)


def lire_ost(texte):
    """Avis de division ou de regroupement d'actions : dict(nature, isin, libelle, date,
    facteur) — facteur = nombre de titres nouveaux pour 1 ancien (4 pour une division par 4,
    0,1 pour un regroupement de 10 en 1) — ou None."""
    division, regroupement = MOTS_DIVISION.search(texte or ""), MOTS_REGROUPEMENT.search(texte or "")
    trouves = isins(texte or "")
    if not (division or regroupement) or not trouves:
        return None
    facteur = None
    m = MOTIF_DIVISE_PAR.search(texte)
    if m and int(m.group(1)) > 1:
        facteur = float(m.group(1)) if division else 1 / float(m.group(1))
    else:
        m = MOTIF_PARITE.search(texte) or MOTIF_PARITE_SIMPLE.search(texte)
        if m:
            a, b = float(m.group(1)), float(m.group(2))
            if a > 0 and b > 0 and a != b:
                # « 1 ancienne pour 4 nouvelles » (division) ; « 10 anciennes pour 1 nouvelle » (regroupement)
                facteur = b / a if MOTIF_PARITE.search(texte) else (max(a, b) / min(a, b) if division
                                                                     else min(a, b) / max(a, b))
    if not facteur or facteur == 1:
        return None
    toutes = dates(texte)
    date = next((d[0] for d in toutes if MOTS_DATE_EFFET.search(d[3])), None) or date_execution(texte)
    isin = trouves[0][0]
    ligne = next((l for l in texte.splitlines() if isin in l), "")
    avant = MOTS_REGROUPEMENT.sub(" ", MOTS_DIVISION.sub(" ", ligne.split(isin)[0]))
    avant = re.sub(r"\b(?:d['’]\s*actions?|isin|code|valeur|titre)\b\s*:?", " ", avant, flags=re.IGNORECASE)
    libelle = " ".join(avant.split()[-4:]).strip(" :-(") or lecteur_avis.nom_du_titre(texte, isin)
    return {"nature": "division" if facteur > 1 else "regroupement", "isin": isin,
            "libelle": libelle[:60], "date": date, "facteur": facteur}


# ----------------------------------------------------------------------
# 13. Relevé d'opérations « une ligne par opération » (export ou impression d'un courtier)
# ----------------------------------------------------------------------
# Ex. Interactive Brokers : « U1234 ESE 2026-07-13, 07:05:17 2026-07-15 - BUY 7 33.4540 -234.18 -1.17 0.00 MKT »
MOTS_LIGNE_TOTAL = re.compile(r"\b(?:total|sous-total|subtotal|solde|report)\b", re.IGNORECASE)
MOTS_NON_TITRES = {"BUY", "SELL", "ACHAT", "VENTE", "MKT", "LMT", "LIMIT", "TOTAL", "EUR", "USD", "GBP", "CHF",
                   "ID", "ISIN", "BOT", "SLD", "STK", "ETF", "LE", "DU", "AU", "THE"}


def _lectures_ocr(ecrit):
    """Lectures possibles d'un nombre dont la reconnaissance a pu perdre la virgule :
    « -23418 » peut être 234,18 ; « 72712714286 » peut être 72,712714286. Pour un nombre écrit
    sans séparateur, on propose aussi chaque position possible de la virgule ; seule la
    cohérence quantité × cours = montant décidera."""
    lectures = set(_valeurs(ecrit))
    nu = ecrit.lstrip("+-")
    if re.fullmatch(r"\d{3,12}", nu):
        lectures |= {int(nu) / 10 ** k for k in range(1, len(nu))}
    return lectures


def _titre_de_la_ligne(avant):
    """Le code du titre écrit avant la date : un ISIN, sinon un symbole boursier (« ESE »,
    « PAEJ », « RMS », « LYSXd » -> « LYSX »)."""
    trouves = isins(avant)
    if trouves:
        return trouves[0][0]
    jetons = re.findall(r"[A-Za-z][A-Za-z0-9.]{1,9}", avant)
    candidats = [j for j in jetons if j.upper() not in MOTS_NON_TITRES and not re.fullmatch(r"[uU]\d+.*|[a-z]+", j)
                 and sum(c.isupper() for c in j) >= max(2, len(j) - 1)]
    if not candidats:
        return None
    symbole = candidats[-1]
    if re.fullmatch(r"[A-Z]{3}\.[A-Z]{3}", symbole):          # opération de change IBKR (« EUR.USD ») : pas un titre
        return None
    if re.fullmatch(r"[A-Z0-9]{2,8}[a-z]", symbole):           # suffixe de place du courtier (« LYSXd »)
        symbole = symbole[:-1]
    return symbole


def lire_lignes_operations(texte, minimum=2):
    """Opérations d'un relevé où chaque ligne porte une opération complète : un code (ISIN ou
    symbole), une date, un sens (achat / vente / buy / sell), puis quantité, cours et montant
    (quantité × cours = montant au centime près), et éventuellement commission et taxe.
    Les lignes « Total » sont ignorées. Renvoie une liste de dict (comme lire_par_le_contenu),
    chacun avec « sur » ; [] s'il y a moins de `minimum` lignes d'opération."""
    operations = []
    # la ligne de titres dit s'il y a, après la commission, une colonne de taxe (« Fee », « TTF »…)
    a_une_taxe = bool(re.search(r"\b(?:comm\w*|courtage)\b.{0,40}\b(?:fees?|tax\w*|ttf|taxe)\b", texte or "",
                                re.IGNORECASE))
    for ligne in (texte or "").split("\n"):
        propre = re.sub(r"[|\[\]{}“”‘’\"—]", " ", ligne)
        if MOTS_LIGNE_TOTAL.search(propre):
            continue
        sens = MOTIF_SENS.search(propre)
        les_dates = dates(propre)
        if not les_dates:
            continue
        if sens:
            titre = _titre_de_la_ligne(propre[:les_dates[0][1]]) or _titre_de_la_ligne(propre[:sens.start()])
            reste = propre[sens.end():]
        else:
            # pas de mot achat / vente (relevé DEGIRO…) : un ISIN, puis une quantité signée
            # (négative = vente) suivie du cours et du montant
            codes = [c for c, _ in isins(propre)]
            if len(codes) != 1:
                continue
            titre = codes[0]
            reste = propre[propre.find(titre) + len(titre):]
        if not titre:
            continue
        # nombres après le sens, dans l'ordre, avec toutes leurs lectures possibles
        morceaux = [m for m in MOTIF_MORCEAU.finditer(reste)]
        jetons = [(m.group(1) + m.group(2), _lectures_ocr(m.group(1) + m.group(2))) for m in morceaux]
        # milliers séparés par une espace (« -1 338,00 », relevés DEGIRO) : « 338,00 » peut aussi valoir 1 338,00
        for a, b in zip(range(len(morceaux) - 1), range(1, len(morceaux))):
            ma, mb = morceaux[a], morceaux[b]
            if re.fullmatch(r"\d{1,3}", ma.group(2)) and re.fullmatch(r"\d{3}[.,]\d{2}", mb.group(2)) \
                    and reste[ma.end():mb.start()] in (" ", "\u00a0", "\u202f") and not mb.group(1):
                signe = -1 if ma.group(1) == "-" else 1
                valeur = signe * (int(ma.group(2)) * 1000 + float(mb.group(2).replace(",", ".")))
                jetons[b] = (ma.group(1) + ma.group(2) + mb.group(2), jetons[b][1] | {abs(valeur), valeur})
        trouve = None
        for i in range(len(jetons)):
            for j in range(i + 1, len(jetons)):
                for k in range(j + 1, min(len(jetons), j + 3)):
                    for q in jetons[i][1]:
                        for p in jetons[j][1]:
                            for b in jetons[k][1]:
                                if q > 0 and p > 0 and abs(q * p - b) <= 0.0101 and q < 1e6:
                                    entier = float(q).is_integer()
                                    score = (2 if entier else 0) - i - (j - i - 1) - (k - j - 1)
                                    if not trouve or score > trouve[0]:
                                        trouve = (score, q, p, b, k, jetons[i][0])
        if not trouve and not sens:
            continue                              # sans mot de sens, seule une ligne complète compte
        if not trouve:
            # quantité illisible : cours et montant lisibles, et montant / cours entier
            for j in range(len(jetons)):
                for k in range(j + 1, min(len(jetons), j + 2)):
                    for p in jetons[j][1]:
                        for b in jetons[k][1]:
                            if not (0 < p < 1e9 and 0 < b < 1e12):
                                continue
                            if abs(round(b / p) * p - b) <= 0.0101 and round(b / p) >= 1 \
                                    and re.search(r"[.,]", jetons[j][0] + jetons[k][0]):
                                q = round(b / p)
                                if abs(q * p - b) <= 0.0101 and (not trouve or j < trouve[4]):
                                    trouve = (0, float(q), p, b, k, "")
        if not trouve:
            operations.append({"date": les_dates[0][0], "sens": sens.group(1), "isin": titre, "libelle": titre,
                               "quantite": None, "cours": None, "devise": "", "frais": None, "montant": None,
                               "sur": False, "net": None, "alternatives": []})
            continue
        _, q, p, b, k, ecrit_q = trouve
        # commission (et taxe) : les petits nombres décimaux qui suivent le montant (moins de 5 % du
        # montant) ; les chiffres isolés sans virgule (« 1 », restes de bordures de tableau) sont ignorés
        frais = 0.0
        # (un taux de change « 1,0619 », à quatre décimales, n'est pas un frais)
        suivants = []
        for ecrit, _ in jetons[k + 1:k + 5]:
            valeur = next(iter(_valeurs(ecrit)), None)
            if re.search(r"\d[.,]\d{1,3}$", ecrit) and valeur is not None and 0 < abs(valeur) < 0.05 * b:
                suivants.append(abs(valeur))
        if not sens and suivants:
            suivants = suivants[-1:]           # relevé sans sens : la colonne de frais est la dernière petite
        for valeur in suivants[:2 if a_une_taxe else 1]:
            frais += valeur
        mot = sens.group(1).lower() if sens else ""
        vente = mot.lower() in ("vente", "sell", "sold", "verkauf", "venta", "vendita", "verkoop") or ecrit_q.startswith("-")
        m_devise = MOTIF_DEVISE.search(reste)
        devise = (m_devise.group(1) or SYMBOLES[m_devise.group(2)]) if m_devise else ""
        heure = re.search(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", propre)
        operations.append({"date": les_dates[0][0], "sens": "VENTE" if vente else "ACHAT", "isin": titre,
                           "libelle": titre, "quantite": float(q), "cours": float(p), "devise": devise,
                           "frais": round(frais, 2) if frais else None, "montant": float(b),
                           "sur": date_plausible(les_dates[0][0]), "heure": heure.group(0) if heure else "",
                           "net": None, "alternatives": []})
    # symboles du courtier ou mal lus par la reconnaissance de caractères : « ESEEd » (Interactive
    # Brokers, cotation à Paris), lu « ESEED » en majuscules, « ESEE »… pour le même ETF que « ESE »
    symboles = {o["isin"] for o in operations}
    for o in operations:
        o["isin"] = o["libelle"] = _symbole_ramene(o["isin"], symboles)
    if re.search(r"interactive\s*brokers|\bibkr|confirmations?\s+de\s+transaction|trade\s+confirmation", texte or "", re.IGNORECASE):
        operations = retirer_executions_detaillees(operations)        # ailleurs (DEGIRO), deux lignes identiques sont deux ordres
    return operations if len(operations) >= minimum else []


def retirer_executions_detaillees(operations):
    """Relevé Interactive Brokers (« Rapport de confirmation de transactions ») : chaque ordre est écrit
    sur une ligne, PUIS ses exécutions détaillées (une par bourse : EUDARK, TRWBEN…) avec les mêmes
    quantités. Les exécutions qui suivent un ordre (même titre, même date, même heure à la seconde, même
    sens) et dont les quantités s'additionnent exactement à celle de l'ordre sont retirées : sans cela,
    les quantités seraient comptées deux fois. Sans heure, rien n'est retiré (deux ordres identiques le
    même jour sont possibles)."""
    gardees, i = [], 0
    while i < len(operations):
        ordre = operations[i]
        gardees.append(ordre)
        fin = None
        if ordre.get("heure") and ordre.get("quantite"):
            total, k = 0.0, i + 1
            while k < len(operations):
                o = operations[k]
                if (o["isin"], o["date"], o.get("heure"), o["sens"]) != \
                        (ordre["isin"], ordre["date"], ordre["heure"], ordre["sens"]) or not o.get("quantite"):
                    break
                total += o["quantite"]
                if abs(total - ordre["quantite"]) < 1e-9:
                    fin = k
                    break
                if total > ordre["quantite"]:
                    break
                k += 1
        i = fin + 1 if fin is not None else i + 1
    return gardees


# Symboles propres à un courtier -> symbole de la bourse (Interactive Brokers, Euronext Paris)
SYMBOLES_COURTIER = {"ESEE": "ESE"}


def _symbole_ramene(symbole, symboles):
    """« ESEED » ou « ESEE » -> « ESE » : suffixe de place lu en majuscule (« D »), lettre lue en
    double, symbole propre au courtier. Un ISIN n'est jamais modifié."""
    if not symbole or imp.MOTIF_ISIN.match(symbole):
        return symbole
    candidats = [symbole]
    if len(symbole) > 3 and symbole.endswith("D"):
        candidats.append(symbole[:-1])
    for c in list(candidats):
        if len(c) > 3 and c[-1] == c[-2]:
            candidats.append(c[:-1])
    for c in candidats[1:]:
        if c in symboles and c != symbole:
            return c
    for c in candidats:
        if c in SYMBOLES_COURTIER:
            return SYMBOLES_COURTIER[c]
    return symbole


# ----------------------------------------------------------------------
# 15. Cas particuliers : souscription lors d'une opération sur titres, assurance-vie
# ----------------------------------------------------------------------
def _nombre_fr(texte):
    try:
        return float(re.sub(r"[\s  ]", "", texte).replace(",", "."))
    except ValueError:
        return None


MOTIF_SOUSCRIPTION_OST = re.compile(
    r"souscription\s+de\s+(\d[\d\s  ]*)\s+titre\(?s?\)?\s+(.+?)\s*\(([A-Z]{2}[A-Z0-9]{9}\d)\)", re.IGNORECASE | re.DOTALL)
MOTIF_MONTANT_NET = re.compile(r"montant\s+net\s+(?:de\s*)?:?\s*-?\s*(\d[\d\s  ]*,\d{2})\s*(EUR|€|USD|\$)?",
                               re.IGNORECASE)
MOTIF_LIGNE_UC = re.compile(
    r"^(?P<lib>.*?)\s*(?P<isin>[A-Z]{2}[A-Z0-9]{9}\d)\s+(?P<date>\d{2}/\d{2}/\d{4})\s+"
    r"(?P<a>\d[\d\s  ]*,\d+)\s+(?P<b>\d[\d\s  ]*,\d+)\s+(?P<m>\d[\d\s  ]*,\d{2})\s*$", re.MULTILINE)
MOTS_ASSURANCE_VIE = re.compile(r"unit[ée]s?\s+de\s+compte|valeurs?\s+liquidatives?", re.IGNORECASE)
MOTS_SORTIE_AV = re.compile(r"\brachat\b|d[ée]sinvestissement|\bretrait\b", re.IGNORECASE)


def lire_cas_particuliers(texte):
    """Opérations des documents qui ne disent pas « achat / quantité / cours » :
        - souscription lors d'une opération sur titres (augmentation de capital, « titres
          réductibles » : « souscription de 16 titre(s) VEOLIA (FR…) … montant net de : - 363,20 EUR »),
          cours = montant / quantité ;
        - assurance-vie (versement, arbitrage, rachat) : « LYXOR STOXX50 … FR0007054358 05/06/2020
          33,26 90,1984 3 000,00 » = valeur liquidative × nombre d'unités de compte = montant.
    Renvoie une liste d'opérations (même format que lire_lignes_operations), toutes sûres, ou []."""
    texte = texte or ""
    operations = []
    m = MOTIF_SOUSCRIPTION_OST.search(texte)
    n = MOTIF_MONTANT_NET.search(texte)
    if m and n:
        quantite, montant = _nombre_fr(m.group(1)), _nombre_fr(n.group(1))
        date = date_execution(texte)
        if quantite and montant and date:
            operations.append({"date": date, "sens": "ACHAT", "isin": m.group(3),
                               "libelle": " ".join(m.group(2).split())[:60], "quantite": quantite,
                               "cours": round(montant / quantite, 6), "devise": SYMBOLES.get(n.group(2) or "",
                                                                                           n.group(2) or "EUR"),
                               "frais": None, "montant": montant, "sur": date_plausible(date), "net": None,
                               "alternatives": []})
        return operations if operations and all(o["sur"] for o in operations) else []
    if not MOTS_ASSURANCE_VIE.search(texte):
        return []
    # date de l'opération (« Date du versement : 04/06/2020 »), sinon la date de valeur de la ligne
    date_operation = next((d for d, _, _, avant in dates(texte)
                           if re.search(r"date\s+(?:du|de\s+l['’])\s*(?:versement|arbitrage|rachat|op[ée]ration)",
                                        avant, re.IGNORECASE)), None)
    vente = bool(MOTS_SORTIE_AV.search(texte)) and not re.search(r"versement", texte, re.IGNORECASE)
    for ligne in MOTIF_LIGNE_UC.finditer(texte):
        a, b, montant = (_nombre_fr(ligne.group(x)) for x in ("a", "b", "m"))
        if not (a and b and montant) or abs(a * b - montant) > max(0.02, 0.005 * montant):
            continue
        # le nombre d'unités a souvent 4 décimales, la valeur liquidative 2 : à défaut, l'ordre des colonnes
        decimales = [len(ligne.group(x).split(",")[1]) for x in ("a", "b")]
        unites, valeur = (a, b) if decimales[0] > decimales[1] else (b, a)
        libelle = " ".join(ligne.group("lib").split()) or ligne.group("isin")
        date = date_operation or ligne.group("date")
        operations.append({"date": date, "sens": "VENTE" if vente else "ACHAT", "isin": ligne.group("isin"),
                           "libelle": libelle[:60], "quantite": unites, "cours": valeur, "devise": "EUR",
                           "frais": None, "montant": montant, "sur": date_plausible(date), "net": None,
                           "alternatives": []})
    return operations if operations and all(o["sur"] for o in operations) else []


# ----------------------------------------------------------------------
# 16. Relevés Interactive Brokers : tableau « Informations instrument financier »
# ----------------------------------------------------------------------
def instruments_ibkr(texte):
    """Tableau « Informations instrument financier » / « Financial Instrument Information » d'un relevé
    Interactive Brokers : {symbole: {"isin", "place", "libelle"}}. Ex. la ligne
    « PAEJ 155510562 FR0011869312 PAEJ SBF 1 ETF », entourée de sa description sur deux lignes
    (« AM P AP M AC AP EX JAP ETF- » / « C »)."""
    texte = texte or ""
    debut = re.search(r"informations?\s+instrument\s+financier|financial\s+instrument\s+information", texte,
                      re.IGNORECASE)
    if not debut:
        return {}
    lignes = texte[debut.end():].split("\n")
    resultat = {}
    for i, ligne in enumerate(lignes):
        m = re.match(r"^\s*([A-Z0-9.]{1,12}[a-z]?)\s+(?:.*?\s)?(?:\d{4,12}\s+)?([A-Z]{2}[A-Z0-9]{9}\d)\s+\S+\s+"
                     r"([A-Z0-9.]{2,10})\b", ligne)
        if not m or not imp.isin_valide(m.group(2)):
            continue
        symbole, isin, place = m.group(1), m.group(2), m.group(3)
        # description : entre le symbole et le Conid sur la même ligne, sinon la ligne d'avant (+ la suite
        # très courte de la ligne d'après : « C », « ACC », « CAP »)
        milieu = re.sub(r"\b\d{4,12}\b", " ", ligne[m.end(1):ligne.find(isin)]).strip()
        avant = lignes[i - 1].strip() if i and not re.search(r"[A-Z]{2}[A-Z0-9]{9}\d", lignes[i - 1]) else ""
        apres = lignes[i + 1].strip() if i + 1 < len(lignes) and len(lignes[i + 1].strip()) <= 6 else ""
        libelle = milieu or " ".join(x for x in (avant, apres) if x and not re.match(r"^(actions|stocks|etfs?)$", x,
                                                                                      re.IGNORECASE))
        resultat[symbole] = {"isin": isin, "place": place, "libelle": libelle.replace("- ", "-").strip()}
    return resultat


def ticker_ibkr(symbole, instruments):
    """Symbole d'un relevé IBKR -> ticker Yahoo (symbole + suffixe de la place : PAEJ + SBF -> PAEJ.PA),
    sinon l'ISIN, sinon le symbole tel quel."""
    info = instruments.get(symbole) or instruments.get(re.sub(r"[a-z]$", "", symbole or ""))
    if not info:
        return symbole
    suffixe = imp.PLACES.get(info["place"].upper())
    racine = re.sub(r"[a-z]$", "", symbole)
    if suffixe is not None and "." not in racine:
        return racine + suffixe
    return info["isin"] or symbole


# ----------------------------------------------------------------------
# 17. Mouvements d'espèces : versements, retraits, frais et prélèvements
# ----------------------------------------------------------------------
# Relevés et « avis d'opération » qui ne portent pas sur un titre (Bourse Direct, comme la plupart des
# courtiers) : tableau « Date | Désignation | Débit (€) | Crédit (€) » :
#     11/04/2025  INVESTISSEMENT ESPECES VRT DE 12345678           crédit 1 000,00   -> versement
#     15/11/2024  REGULARISATION PEA VIRT 12345678        débit 200,00               -> retrait
#     15/11/2024  REGULARISATION PEA CSG FG 9.2%          débit 2,11                 -> frais (prélèvements sociaux)
#     18/11/2024  REGULARISATION PEA INT. RBT AMUNDI 202409       crédit 3,80        -> crédit d'espèces
# Le sens vient de la colonne (débit / crédit) ; la nature (retrait ou frais) des mots de la désignation.
# Les lignes qui parlent d'un titre (ISIN, achat, vente, dividende, coupon) ne sont pas lues ici : les
# autres lectures s'en chargent.
MOTS_OPERATION_TITRE = re.compile(r"[A-Z]{2}[A-Z0-9]{9}\d|\b(?:achat|vente|ach\.?|vte\.?|souscription|rachat|"
                                  r"dividende|dividend|coupon|buy|sell|bought|sold)\b", re.IGNORECASE)
MOTS_FRAIS_ESPECES = re.compile(
    r"\b(?:csg|crds|nps|ps|prsoc|pr[ée]l[èe]v\w*|sociaux|frais|fg|droits?\s+de\s+garde|garde|commission|"
    r"cotisation|tenue\s+de\s+compte|abonnement|taxe|imp[ôo]t|ifu|agios?|retenue|fee|fees|custody)\b",
    re.IGNORECASE)
MOTS_RETRAIT_ESPECES = re.compile(r"\b(?:virt|vrt|virement|retrait|transfert|withdrawal|cl[ôo]ture|remboursement\s+pea)\b",
                                  re.IGNORECASE)
MOTS_VERSEMENT_ESPECES = re.compile(r"\b(?:versement|investissement\s+esp[èe]ces|vrt\s+de|virement\s+(?:de|re[çc]u|"
                                    r"entrant)|apport|alimentation|d[ée]p[ôo]t|deposit|remise)\b", re.IGNORECASE)
MOTS_DEBIT = re.compile(r"d[ée]bit|debit|sortie|withdrawal|soll", re.IGNORECASE)
MOTS_CREDIT = re.compile(r"cr[ée]dit|credit|entr[ée]e|haben", re.IGNORECASE)
MOTS_LIGNE_A_IGNORER = re.compile(r"\b(?:solde|total|report|ancien\s+solde|nouveau\s+solde)\b", re.IGNORECASE)


# « TAXE TRANSACT FINANCIERES FR0000120271 TTF 1,45 » : écrite à part de l'achat, elle s'ajoute à ses frais
MOTS_TTF = re.compile(r"\bTTF\b|taxe\s+(?:sur\s+(?:les\s+)?)?transact\w*\s+financ", re.IGNORECASE)


def nature_mouvement_especes(designation, sens):
    """VERSEMENT, RETRAIT ou FRAIS d'après la désignation et le sens (« debit » / « credit »), ou None."""
    texte = " ".join(str(designation or "").split())
    if sens == "debit" and MOTS_TTF.search(texte):
        return "FRAIS"
    if not texte or MOTS_OPERATION_TITRE.search(texte):
        return None
    if sens == "credit":
        return "VERSEMENT"                      # versement, virement reçu, remboursement ou intérêts crédités
    if MOTS_FRAIS_ESPECES.search(texte):
        return "FRAIS"
    if MOTS_RETRAIT_ESPECES.search(texte):
        return "RETRAIT"
    return "FRAIS"                          # autre débit d'espèces sans titre : frais (libellé gardé)


def _montant_especes(cellule):
    cellule = str(cellule or "").strip()
    if not re.fullmatch(r"[+\-]?\s*\d[\d   .,']*", cellule):
        return None
    valeur = imp.convertir_nombres(pd.Series([cellule])).iloc[0]
    return abs(float(valeur)) if valeur == valeur and valeur != 0 else None


def _mouvements_du_tableau(tableau):
    """Lignes d'un tableau « Date | Désignation | Débit | Crédit » (ou « Montant » signé)."""
    operations = []
    for h, entete in enumerate(tableau[:6]):
        noms = [" ".join(str(c or "").split()) for c in entete]
        c_date = next((j for j, c in enumerate(noms) if re.match(r"date", c, re.IGNORECASE)), None)
        c_debit = next((j for j, c in enumerate(noms) if MOTS_DEBIT.search(c)), None)
        c_credit = next((j for j, c in enumerate(noms) if MOTS_CREDIT.search(c)), None)
        c_montant = next((j for j, c in enumerate(noms) if re.search(r"montant|amount|betrag", c, re.IGNORECASE)), None)
        c_libelle = next((j for j, c in enumerate(noms) if re.search(r"d[ée]signation|libell[ée]|description|op[ée]ration|"
                                                                     r"nature|motif", c, re.IGNORECASE)), None)
        if c_date is not None and c_libelle is not None and ((c_debit is not None and c_credit is not None)
                                                             or c_montant is not None):
            break
    else:
        return []
    if any(re.search(r"quantit|isin|cours|nombre", c, re.IGNORECASE) for c in noms):
        return []                           # tableau d'opérations sur titres
    for ligne in tableau[h + 1:]:
        # cellules fusionnées (« 15/11/2024\n15/11/2024 », « 200,00\n2,11 ») : une ligne par retour à la ligne
        morceaux = [str(c or "").split("\n") for c in ligne]
        hauteur = max(len(m) for m in morceaux)
        colonnes_pleines = [m if len(m) == hauteur else (m + [""] * (hauteur - len(m)) if len(m) > 1 else m * hauteur)
                            for m in morceaux]
        # une colonne Débit ou Crédit vide en entier : elle reste vide sur chaque sous-ligne
        for j, m in enumerate(morceaux):
            if len(m) == 1 and not m[0].strip():
                colonnes_pleines[j] = [""] * hauteur
        for k in range(hauteur):
            cel = [colonnes_pleines[j][k] if j < len(colonnes_pleines) else "" for j in range(len(ligne))]
            date = dates(cel[c_date])
            libelle = " ".join(cel[c_libelle].split())
            if not date or MOTS_LIGNE_A_IGNORER.search(libelle):
                continue
            if c_debit is not None and c_credit is not None:
                debit, credit = _montant_especes(cel[c_debit]), _montant_especes(cel[c_credit])
                if bool(debit) == bool(credit):
                    continue
                sens, montant = ("debit", debit) if debit else ("credit", credit)
            else:
                brut = str(cel[c_montant]).strip()
                montant = _montant_especes(brut)
                if not montant:
                    continue
                sens = "debit" if brut.startswith("-") or brut.endswith("-") else "credit"
            nature = nature_mouvement_especes(libelle, sens)
            if nature:
                operations.append({"date": date[0][0], "sens": nature, "libelle": libelle[:80], "montant": montant})
    return operations


MOTIF_LIGNE_ESPECES = re.compile(r"^\s*(\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4})\s+(.+?)\s+([+\-]?\d{1,3}(?:[   .]?\d{3})*,\d{2})"
                                 r"\s*(-)?\s*(?:€|EUR)?\s*$")


def lire_mouvements_especes(pages):
    """Versements, retraits et frais d'un relevé d'espèces : [{"date", "sens" (VERSEMENT / RETRAIT / FRAIS),
    "libelle", "montant"}]. pages : [{"texte", "tableaux_bruts"…}] (import_fichier._pages_pdf).
    D'abord les tableaux Débit / Crédit (le sens est sûr) ; à défaut (texte lu par reconnaissance de
    caractères, sans colonnes), les lignes « date  désignation  montant » dont la désignation dit
    clairement la nature (versement, virement, frais, prélèvements)."""
    operations = []
    for p in pages:
        for tableau in (p.get("tableaux_bruts") or []) + (p.get("tableaux") or []):
            trouvees = _mouvements_du_tableau(tableau)
            if trouvees:
                operations += trouvees
                break
    if operations:
        return operations
    for p in pages:
        for ligne in (p.get("texte") or "").split("\n"):
            m = MOTIF_LIGNE_ESPECES.match(ligne)
            ttf = bool(m and MOTS_TTF.search(m.group(2)))
            if not m or MOTS_LIGNE_A_IGNORER.search(m.group(2)) or MOTS_OPERATION_TITRE.search(m.group(2)) and not ttf:
                continue
            libelle = " ".join(m.group(2).split())
            if ttf:
                nature = "FRAIS"
            elif MOTS_VERSEMENT_ESPECES.search(libelle):
                nature = "VERSEMENT"
            elif MOTS_FRAIS_ESPECES.search(libelle):
                nature = "FRAIS"
            elif MOTS_RETRAIT_ESPECES.search(libelle):
                nature = "RETRAIT"
            else:
                continue                    # sens inconnu sans colonne : pas de lecture au hasard
            date = dates(m.group(1))
            montant = _montant_especes(m.group(3))
            if date and montant:
                operations.append({"date": date[0][0], "sens": nature, "libelle": libelle[:80], "montant": montant})
    return operations


def _libelle_sans_numero(libelle):
    """« VRT DE 12345678 » -> « VRT DE » : les numéros de compte ou de virement ne sont pas gardés."""
    return " ".join(re.sub(r"\b[A-Z]{0,4}\d{6,}[A-Z0-9]*\b", " ", libelle).split()) or libelle


def ajouter_les_ttf(lignes, especes):
    """Taxe sur les transactions financières écrite sur sa propre ligne : ajoutée aux frais de l'achat du même titre s'il est
    dans le document (lignes au format COLONNES_AVIS, modifiées sur place). Renvoie les mouvements d'espèces restants."""
    restent = []
    for e in especes:
        codes = [c for c, _ in isins(e["libelle"])] if MOTS_TTF.search(e["libelle"]) else []
        achat = next((l for l in lignes if codes and l[1] == "ACHAT" and l[2] == codes[0]), None)
        if achat is None:
            restent.append(e)
        else:
            achat[7] = f"{float(achat[7] or 0) + e['montant']:.2f}"
            preuve = PREUVES.get((achat[2], achat[0]))
            if preuve:
                preuve["frais"] = float(achat[7])
    return restent


def especes_en_lignes_avis(operations):
    """Mouvements d'espèces -> lignes au format import_fichier.COLONNES_AVIS (sans ISIN ni quantité)."""
    return [[o["date"], o["sens"], "", _libelle_sans_numero(o["libelle"]), "", "", "EUR", "", f"{o['montant']:.2f}"]
            for o in operations]
