"""
composants.py — Les blocs interactifs du tableau de bord : ceux qui réagissent à la souris sans attendre Python.

Chaque bloc est une petite page (HTML, CSS, JavaScript écrit à la main, sans bibliothèque ni connexion) rangée dans
assets/composants/ : Python prépare les chiffres et les textes traduits, le navigateur dessine et répond au survol, au
clavier et au doigt. Les couleurs sont celles du thème affiché (assets/style.css, src/theme.py).

    heros()     : valeur du portefeuille, gain réel et courbe de la période choisie ;
    courbes()   : une ou plusieurs courbes comparées, dont la légende donne la valeur à chaque date ;
    barres()    : des barres groupées (années, dividendes) qui se lisent de la même façon ;
    calendrier(): le gain de chaque mois, un carré par mois ;
    cent_jours(): cent jours de bourse rangés du pire au meilleur, pour lire le risque ;
    tuiles()    : un chiffre et sa tendance, qui se lit à chaque date ;
    positions() : liste des lignes, triable, avec la courbe et le détail de chacune ;
    operations(): le journal des opérations, par mois, avec filtres et recherche ;
    carte()     : carte du monde, chaque pays teinté selon sa part, à côté des premiers pays.
"""

import functools
import inspect
import json
import re
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from . import fond_de_carte, gain, langues, theme
from .interface import euros, euros_cents, nombre_lisible, pct
from .langues import t, td

RACINE = Path(__file__).resolve().parent.parent
CADRE = set(inspect.signature(st.iframe).parameters) if hasattr(st, "iframe") else set()    # selon la version de Streamlit : absent, sans « alt », complet
PERIODES = {"1M": 1, "6M": 6, "1A": 12, "3A": 36}            # en mois ; s'y ajoutent l'année en cours et « Tout »


@functools.lru_cache(maxsize=8)
def _fichier(nom):
    return (RACINE / "assets" / "composants" / nom).read_text(encoding="utf-8")


@functools.lru_cache(maxsize=2)
def _jetons(nuit):
    """Variables de couleur du thème : celles de la nuit (feuille de style), redéfinies par le mode clair."""
    racine = re.compile(r":root\s*\{(.*?)\}", re.S)
    css = racine.search((RACINE / "assets" / "style.css").read_text(encoding="utf-8")).group(1)
    return ":root {" + css + ("" if nuit else racine.search(theme.CSS_CLAIR).group(1)) + "}"


def _afficher(gabarit, donnees, hauteur, description, avec_graphe=False):
    """Assemble la page du bloc et l'affiche. Les données passent en JSON : aucun nom de titre n'est lu comme du HTML.
    avec_graphe : ajoute la courbe partagée (graphe.js, graphe.css)."""
    donnees = json.dumps({**donnees, "langue": langues.langue()}, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("</", "<\\/")
    css, js = _fichier("commun.css") + (_fichier("graphe.css") if avec_graphe else ""), _fichier("commun.js") + (_fichier("graphe.js") if avec_graphe else "")
    page = (f'<!doctype html><html lang="{langues.langue()}"><meta charset="utf-8"><title>{escape(description)}</title><style>{_jetons(theme.nuit())}{css}</style>'
            f'<body><script type="application/json" id="donnees">{donnees}</script>'
            + _fichier(gabarit).replace("<script>", "<script>" + js, 1) + "</body></html>")
    if CADRE:                                                    # le cadre prend la hauteur de son contenu
        st.iframe(page, height="content", **({"alt": description} if "alt" in CADRE else {}))
    else:
        import streamlit.components.v1 as v1
        v1.html(page, height=hauteur)


def _nombres(serie, decimales=2):
    return [None if x != x else round(float(x), decimales) for x in serie]


# ----------------------------------------------------------------------
# Valeur, gain réel et courbe
# ----------------------------------------------------------------------
def periodes_disponibles(dates):
    """[{code, nom, duree, debut}] : debut = rang du dernier jour avant la période, -1 pour « Tout »."""
    fin, sortie = dates[-1], []
    noms = {"1M": t("sur 1 mois"), "6M": t("sur 6 mois"), "1A": t("sur 1 an"), "3A": t("sur 3 ans")}
    debuts = {code: fin - pd.DateOffset(months=mois) for code, mois in PERIODES.items()}
    debuts["annee"] = pd.Timestamp(fin.year - 1, 12, 31)
    for code in ("1M", "6M", "annee", "1A", "3A"):
        rang = int(dates.searchsorted(debuts[code], side="right")) - 1
        if rang > 0:
            sortie.append({"code": code, "debut": rang, "nom": str(fin.year) if code == "annee" else t(code),
                           "duree": t("en {annee}", annee=fin.year) if code == "annee" else noms[code]})
    return sortie + [{"code": "Tout", "nom": t("Tout"), "debut": -1, "duree": t("depuis le début")}]


def heros(histo, resume, tri=None):
    """Le grand bloc de la Vue d'ensemble. Le montant et le pourcentage de gauche sont ceux de la période choisie ; à droite,
    le gain depuis le début, posé comme une soustraction (src/gain.py) : mêmes chiffres quand la période est « Tout »."""
    dates, valeur = histo.index, float(resume["valeur_actuelle"])
    v, a = histo["valeur"].copy(), histo["apports_nets"]
    v.iloc[-1] = valeur                                          # dernier point : le cours du moment
    bilan = {**gain.bilan(histo, valeur), "gain": float(resume["gain_total"])}
    couleurs = [theme.couleur(c) for c in ("#3047C9", "#0F9C84", "#B98709", "#9aa3ad")]
    origine = [(t("Titres détenus"), resume["pv_latentes"]), (t("Titres vendus"), resume["pv_realisees"]),
               (t("Dividendes et coupons"), resume["dividendes"]), (t("Frais de compte"), -resume.get("frais_compte", 0.0))]
    lignes = [[t("Valeur aujourd'hui"), round(valeur, 2), ""]]
    if bilan["argent_recupere"] > 0.5:
        lignes.append([t("Déjà récupéré"), round(bilan["argent_recupere"], 2), "plus"])
    lignes.append([t("Argent investi"), -round(bilan["argent_investi"], 2), "moins"])
    _afficher("heros.html", {
        "depart": dates[0].strftime("%Y-%m-%d"), "jours": [int(x) for x in (dates - dates[0]).days],
        "valeur": _nombres(v), "apports": _nombres(a), "periodes": periodes_disponibles(dates),
        "bilan": {"gain": round(bilan["gain"], 2), "part": bilan["gain"] / bilan["argent_investi"] if bilan["argent_investi"] > 0.005 else None,
                  "tri": float(tri) if tri is not None and tri == tri else None, "lignes": lignes},
        "origine": [{"nom": nom, "montant": round(float(m), 2), "couleur": c} for (nom, m), c in zip(origine, couleurs) if abs(m) >= 0.5],
        "textes": {
            "valeur": t("Valeur du portefeuille"), "valeur_le": t("Valeur le {date}"), "engage": t("Argent encore engagé"), "periode": t("Période"),
            "phrase_tout": t("soit {pct} de l'argent investi"), "phrase_periode": t("soit {pct} {duree}, sans compter vos versements"),
            "phrase_depuis": t("soit {pct} depuis le {date}"),
            "description": t("Courbe de la valeur du portefeuille. Flèches gauche et droite pour lire une date."),
            "gain_total": t("Gain depuis le début"), "part_gain": t("{pct} de l'argent investi"),
            "aide_gain": t("Ce que votre portefeuille vous a fait gagner : ce qu'il vaut, plus ce que vous en avez déjà retiré (ventes et "
                           "dividendes), moins ce que vous y avez mis. Frais compris."),
            "tri": t("Rendement par an"), "par_an": t("en moyenne"),
            "aide_tri": t("Taux de rendement interne (TRI) : il tient compte de la date et du montant de chacun de vos versements"),
            "origine": t("D'où vient ce gain"), "part_origine": t("{pct} du total")}},
        404, t("Valeur du portefeuille"), avec_graphe=True)


# ----------------------------------------------------------------------
# Courbes comparées
# ----------------------------------------------------------------------
def serie(nom, valeurs, couleur, trait="", aire=False, vers=None, facultative=False, ecart=False, detail="", aide=""):
    """Une courbe. trait : « » ou « pointille » ; aire : remplir dessous, ou jusqu'à la série n° `vers` ; facultative : tracée
    seulement si elle n'écrase pas les autres ; ecart : écrire son écart avec la première série."""
    s = {"nom": nom, "valeurs": valeurs, "couleur": theme.couleur(couleur), "trait": trait, "aire": aire, "facultative": facultative, "ecart": ecart, "detail": detail, "aide": aide}
    return s if vers is None else {**s, "vers": vers}


def bande(nom, bas, haut, couleur, opacite):
    """Une zone entre deux courbes (les scénarios d'une projection)."""
    return {"nom": nom, "bas": bas, "haut": haut, "couleur": theme.couleur(couleur), "opacite": opacite}


def _precis(s, chiffres):
    return [None if x != x else float(f"{x:.{chiffres}g}") for x in s]


def courbes(dates, series, genre="eur", bandes=(), base100=False, avec_periodes=True, mouvements=None, repos="", rang_repos=None, signe=False, hauteur=300, description=""):
    """Une ou plusieurs courbes datées (serie, bande). genre : « eur », « prix » (avec centimes), « pct » (signé) ou « part ».
    base100 : tout part de 0 % au début de la période. mouvements : opérations posées sous la courbe (mouvements_du_jour).
    repos : ce que la légende décrit quand rien n'est survolé (« Aujourd'hui »), rang_repos : à quelle date (la dernière par défaut)."""
    chiffres = 9 if genre == "eur" else 6
    _afficher("courbes.html", {
        "depart": dates[0].strftime("%Y-%m-%d"), "jours": [int(x) for x in (dates - dates[0]).days], "genre": "pct" if base100 else genre, "base100": base100, "signe": signe or base100,
        "series": [{**s, "valeurs": _precis(s["valeurs"], chiffres)} for s in series], "bandes": [{**b, "bas": _precis(b["bas"], chiffres), "haut": _precis(b["haut"], chiffres)} for b in bandes],
        "periodes": periodes_disponibles(dates) if avec_periodes else [], "mouvements": mouvements, "repos": rang_repos, "hauteur": hauteur,
        "textes": {"repos": repos or t("Aujourd'hui"), "periode": t("Période"), "description": description or t("Courbe. Flèches gauche et droite pour lire une date."),
                   "masquer": t("Cliquer pour masquer ou afficher cette courbe"), "plus": t("{ecart} de plus pour vous") if genre == "eur" and not base100 else t("{ecart} d'avance pour vous"),
                   "moins": t("{ecart} de moins pour vous") if genre == "eur" and not base100 else t("{ecart} de retard pour vous"), "points": t("pts"), "entre": t("{bas} à {haut}"),
                   "au": t("au"), "suite": t("et {n} autres"), "mouvements": t("Les barres sous la courbe sont vos achats (vers le haut) et vos ventes (vers le bas). Survolez-les pour les lire.")}},
        hauteur + 130, description or t("Courbes"), avec_graphe=True)


def barres(categories, series, genre="eur", noms=None, repos=None, estimation=None, signe=False, hauteur=260, description=""):
    """Barres groupées, une série par couleur (serie). noms : nom complet des catégories, quand l'étiquette de l'axe est courte ;
    repos : catégorie lue quand rien n'est survolé (la dernière par défaut) ; estimation : rang d'une catégorie hachurée."""
    _afficher("barres.html", {
        "categories": list(categories), "noms": noms, "genre": genre, "signe": signe, "hauteur": hauteur, "repos": len(categories) - 1 if repos is None else repos, "estimation": estimation,
        "series": [{**s, "valeurs": _precis(s["valeurs"], 9)} for s in series],
        "textes": {"description": description, "plus": t("{ecart} de plus pour vous") if genre == "eur" else t("{ecart} d'avance pour vous"),
                   "moins": t("{ecart} de moins pour vous") if genre == "eur" else t("{ecart} de retard pour vous"), "points": t("pts")}},
        hauteur + 130, description or t("Barres"), avec_graphe=True)


def mouvements_du_jour(transactions, dates, par_jour=4):
    """Achats et ventes à poser sous une courbe : [{i, plus, moins, n, textes}], un par jour de bourse où il y en a."""
    ordres = transactions[transactions["type"].isin(["ACHAT", "VENTE"])]
    rangs = dates.searchsorted(pd.to_datetime(ordres["date"]).dt.normalize()).clip(max=len(dates) - 1)
    jours = {}
    for i, sens, nom, quantite, prix in zip(rangs, ordres["type"], ordres["nom"], ordres["quantite"], ordres["prix"]):
        j = jours.setdefault(int(i), {"i": int(i), "plus": 0.0, "moins": 0.0, "n": 0, "textes": []})
        montant = float(quantite) * float(prix)
        j["plus" if sens == "ACHAT" else "moins"] += montant
        j["n"] += 1
        if len(j["textes"]) < par_jour:
            j["textes"].append((t("achat de {nom}, {montant}") if sens == "ACHAT" else t("vente de {nom}, {montant}")).format(nom=str(nom).replace("{", "(").replace("}", ")"), montant=euros(montant)))
    return [jours[i] for i in sorted(jours)]


# ----------------------------------------------------------------------
# Le gain mois par mois
# ----------------------------------------------------------------------
def calendrier(histo):
    """Un carré par mois, vert ou rouge selon ce que le portefeuille a gagné ou perdu, versements retirés (src/gain.py)."""
    mois = gain.par_mois(histo)
    if len(mois) < 2:
        return False
    annees = []
    for annee, lignes in mois.groupby("annee"):
        cases = [None] * 12
        for _, m in lignes.iterrows():
            cases[int(m["mois"]) - 1] = [round(float(m["gain"])), round(float(m["part"]), 5)]
        total, part = gain.sur_periode(histo, pd.Timestamp(annee - 1, 12, 31), pd.Timestamp(annee, 12, 31))
        annees.append({"annee": int(annee), "mois": cases, "gain": round(total), "part": round(part or 0.0, 5)})
    haut, bas = mois.loc[mois["gain"].idxmax()], mois.loc[mois["gain"].idxmin()]
    _afficher("calendrier.html", {
        "annees": annees[::-1], "meilleur": [int(haut["annee"]), int(haut["mois"]) - 1], "pire": [int(bas["annee"]), int(bas["mois"]) - 1],
        "textes": {"meilleur": t("Meilleur mois :"), "pire": t("pire mois :"), "annee": t("Année"), "unite": t("Unité"), "du_portefeuille": t("de ce que vous aviez en début de mois")}},
        60 + 37 * len(annees), t("Gain mois par mois"))
    return True


# ----------------------------------------------------------------------
# Le risque en cent jours
# ----------------------------------------------------------------------
def cent_jours(rendements, valeur, niveau, var, cvar):
    """Les rendements quotidiens, rangés du pire au meilleur et réunis en cent groupes de même taille : le 3e groupe est « le 3e
    plus mauvais jour sur 100 ». La zone teintée réunit les jours au-delà de la VaR. False s'il y a moins de cent jours."""
    tries = sorted(float(x) for x in rendements.dropna())
    if len(tries) < 100:
        return False
    groupes = [tries[k * len(tries) // 100:(k + 1) * len(tries) // 100] for k in range(100)]
    pires = round((1 - niveau) * 100)
    _afficher("jours.html", {
        "jours": [[round(g[0], 5), round(sum(g) / len(g), 5), round(g[-1], 5)] for g in groupes], "valeur": round(float(valeur)), "seuil": pires,
        "textes": {"repos": t("Sur 100 jours de bourse, {n} font perdre |plus de {var}|, et {cvar} en moyenne. Survolez un jour pour lire ce qu'il représente.",
                              n=pires, var=euros(var * valeur), cvar=euros(cvar * valeur)),
                   "pire": t("Le {n}plus mauvais jour sur 100"), "meilleur": t("Le {n}meilleur jour sur 100"), "entre": t("entre {a} et {b}"), "soit": t("soit"), "pires": t("Les pires jours"),
                   "meilleurs": t("Les meilleurs"), "description": t("Cent jours de bourse, du pire au meilleur. Flèches gauche et droite pour lire chaque jour.")}},
        300, t("Cent jours de bourse, du pire au meilleur"), avec_graphe=True)
    return True


# ----------------------------------------------------------------------
# Tuiles : un chiffre et sa tendance
# ----------------------------------------------------------------------
def tuile(nom, valeur, detail="", aide="", serie=None, genre="pct", baisse=False, points=120):
    """Une tuile. serie : évolution du chiffre (Series datée), réduite à 120 points ; genre : « pct », « eur » ou « nombre »."""
    serie = serie.dropna() if serie is not None else pd.Series(dtype=float)
    if len(serie) > points:
        serie = serie.iloc[[round(i * (len(serie) - 1) / (points - 1)) for i in range(points)]]
    suivi = {"serie": [float(f"{x:.5g}") for x in serie], "jours": [int(x) for x in (serie.index - serie.index[0]).days],
             "depart": serie.index[0].strftime("%Y-%m-%d")} if len(serie) > 1 else {"serie": [], "jours": [], "depart": ""}
    return {"nom": nom, "valeur": valeur, "detail": detail, "aide": aide, "genre": genre, "genre2": "baisse" if baisse else "", **suivi}


def tuiles(liste):
    """Rangée de tuiles ; passer la souris sur une courbe lit sa valeur à chaque date."""
    _afficher("tuiles.html", {"tuiles": liste}, 122, t("Chiffres clés"))


# ----------------------------------------------------------------------
# Liste des lignes
# ----------------------------------------------------------------------
def lignes_positions(positions, prix_hist, points=126):
    """Une fiche par ligne, prête pour le navigateur : montants, courbe d'un an (un point tous les deux jours de bourse)."""
    fin = prix_hist.index[-1]
    an = prix_hist.loc[prix_hist.index >= fin - pd.DateOffset(years=1)]
    an = an.iloc[::-1].iloc[::max(1, round(len(an) / points))].iloc[::-1]                  # le dernier jour est toujours gardé
    sortie = []
    for ticker, p in positions.sort_values("valeur", ascending=False).iterrows():
        serie = an[ticker] if ticker in an.columns else pd.Series(float("nan"), index=an.index)
        connus = serie.dropna()
        actions = p["classe"] == "Actions"
        lieu = td(p["pays"]) if actions and isinstance(p["pays"], str) and p["pays"] else td(p["region"]) if actions else td(p["classe"])
        fiche = [(t("Classe"), td(p["classe"])), (t("Région"), td(p["region"])), (t("Secteur"), td(p["secteur"])),
                 (t("Devise"), p.get("devise", "EUR")), (t("Coût d'achat"), euros(p["montant_investi"]))]
        fiche += [(nom, f(p[c])) for nom, c, f in ((t("Déjà gagné sur les ventes"), "pv_realisee", lambda x: euros(x, signe=True)),
                                                   (t("Dividendes reçus"), "dividendes", euros), (t("Frais payés"), "frais_totaux", euros_cents)) if abs(p[c]) >= 0.005]
        sortie.append({
            "ticker": str(ticker), "nom": str(p["nom"]), "sigle": re.split(r"[.-]", str(ticker))[0][:4], "lieu": str(lieu or ""), "classe": td(p["classe"]),
            "cours": float(f"{p['cours']:.6g}"), "pru": float(f"{p['pru']:.6g}"), "quantite": t("{n} titre" if p["quantite"] < 2 else "{n} titres", n=nombre_lisible(p["quantite"], 4 if p["quantite"] >= 1 else 8)),
            "valeur": round(float(p["valeur"]), 2), "pv": round(float(p["pv_latente"]), 2), "pv_pct": round(float(p["pv_latente_pct"]) / 100, 5) if p["montant_investi"] else 0,
            "poids": round(float(p["poids_pct"]) / 100, 5), "an": round(float(connus.iloc[-1] / connus.iloc[0] - 1), 5) if len(connus) > 1 else None,
            "serie": [None if x != x else float(f"{x:.5g}") for x in serie], "fiche": [(nom, str(v)) for nom, v in fiche if str(v) not in ("", "nan", "None")]})
    return sortie, an.index


def positions(tableau, prix_hist, premieres=15, principales=None):
    """Liste des titres détenus : tri, filtre par classe, recherche ; un clic déplie la courbe d'un an et la fiche.
    principales : version courte, avec seulement les n plus grosses lignes (Vue d'ensemble)."""
    grosses = tableau.sort_values("valeur", ascending=False).head(principales or len(tableau))
    lignes, dates = lignes_positions(grosses, prix_hist)
    resume = t("{pct} de la valeur", pct=pct(grosses["poids_pct"].sum() / 100, signe=False, decimales=0)) if principales else ""
    _afficher("positions.html", {
        "compact": resume, "lignes": lignes, "premieres": premieres if len(lignes) > premieres + 2 else len(lignes), "poids_max": max((l["poids"] for l in lignes), default=1) or 1,
        "depart": dates[0].strftime("%Y-%m-%d"), "jours": [int(x) for x in (dates - dates[0]).days],
        "textes": {
            "titre": t("Principales lignes") if principales else t("{n} lignes détenues"), "toutes": t("Toutes"), "chercher": t("Chercher une ligne"), "ligne": t("Ligne"), "un_an": t("Sur 1 an"),
            "cours": t("Cours"), "valeur": t("Valeur"), "pv": t("Plus-value"), "poids": t("Poids"), "pru": t("PRU {pru}"), "sur_un_an": t("Cours sur un an : {pct}"),
            "repos": t("Cours sur un an :"), "contre_pru": t("{pct} par rapport à votre PRU"), "sans_courbe": t("Pas assez de cours pour tracer une courbe."),
            "aucune": t("Aucune ligne ne correspond à « {texte} »."), "effacer": t("Effacer la recherche"),
            "plus": t("Afficher les {n} autres lignes"), "moins": t("Réduire la liste")}},
        120 + 60 * min(len(lignes), premieres), t("Lignes détenues"))


# ----------------------------------------------------------------------
# Journal des opérations
# ----------------------------------------------------------------------
GROUPES = {"achats": ("Achats", "achats", "achat"), "ventes": ("Ventes", "ventes", "vente"), "dividendes": ("Dividendes", "dividendes", "dividende"),
           "especes": ("Espèces", "mouvements d'espèces", "mouvement d'espèces"), "frais": ("Frais de compte", "frais de compte", "frais de compte")}
FAMILLES = {"ACHAT": "achats", "VENTE": "ventes", "DIVIDENDE": "dividendes", "VERSEMENT": "especes", "RETRAIT": "especes", "SOLDE": "especes", "FRAIS": "frais"}
NOMS_OPERATIONS = {"ACHAT": "Achat", "VENTE": "Vente", "DIVIDENDE": "Dividende", "VERSEMENT": "Versement", "RETRAIT": "Retrait", "FRAIS": "Frais de compte", "SOLDE": "Solde saisi"}


def operations(transactions, montants):
    """Le journal, de la plus récente à la plus ancienne. montants : montant signé de chaque opération, en euros (+ encaissé, − payé)."""
    tableau = transactions.assign(montant_total=montants)
    tableau = tableau[tableau["type"].isin(FAMILLES)].sort_values("date", ascending=False, kind="stable")
    titres, rangs = [], {}
    for ticker, nom in zip(tableau["ticker"].astype(str), tableau["nom"].astype(str)):
        if (ticker, nom) not in rangs:
            rangs[ticker, nom] = len(titres)
            titres.append([ticker, "" if nom in ("nan", "None") else nom])
    vide = [None] * len(tableau)
    en_centiemes = lambda pd_, tx, p: pd_ == pd_ and tx == tx and pd_ and tx and p and abs(pd_ / tx / p - 100) < 2       # cote en pence, montant en livres
    nombre_ou_rien = lambda x: None if x is None or x != x else float(f"{float(x):.9g}")
    lignes = [[pd.Timestamp(d).strftime("%Y-%m-%d"), ty, rangs[str(tk), str(nom)], nombre_ou_rien(q), nombre_ou_rien(p), nombre_ou_rien(f), round(float(m), 2), dev if isinstance(dev, str) else "EUR",
               nombre_ou_rien(pd_ / 100 if pd_ is not None and en_centiemes(pd_, tx, p) else pd_), nombre_ou_rien(tx)]
              for d, ty, tk, nom, q, p, f, m, dev, pd_, tx in zip(tableau["date"], tableau["type"], tableau["ticker"], tableau["nom"], tableau["quantite"], tableau["prix"], tableau["frais"], tableau["montant_total"],
                                                                  tableau.get("devise", vide), tableau.get("prix_devise", vide), tableau.get("taux_change", vide))]
    _afficher("operations.html", {
        "lignes": lignes, "titres": titres, "familles": FAMILLES, "groupes": {k: [t(x) for x in v] for k, v in GROUPES.items()}, "noms": {k: t(v) for k, v in NOMS_OPERATIONS.items()},
        "textes": {"toutes": t("Toutes"), "nature": t("Nature"), "annee": t("Année"), "annees": t("Toutes les années"), "chercher": t("Nom, code ou montant"), "telecharger": t("Télécharger ces opérations (CSV)"),
                   "ordre": t("{q} × {prix}"), "frais": t("{frais} de frais"), "devise": t("{prix}, 1 € = {taux}"), "net": t("Encaissé moins payé, ce mois-ci"),
                   "aucune": t("Aucune opération ne correspond."), "effacer": t("Effacer les filtres"), "plus": t("Afficher {n} opérations de plus (il en reste {reste})")}},
        200 + 60 * min(len(lignes), 30), t("Journal des opérations"))


# ----------------------------------------------------------------------
# Carte du monde
# ----------------------------------------------------------------------
def carte(tenus, iso, monde, combien=6):
    """La poche actions par pays, sur une carte ; survoler un pays donne sa part, son montant et les titres qui l'y placent.
    tenus : tableau de expositions.carte_pays ; iso : {pays: code ISO} des pays connus ; monde : leur poids dans le marché mondial."""
    dessin = fond_de_carte.dessin()
    fiches = []
    for _, p in tenus.iterrows():
        trace, (x, y) = dessin["pays"].get(p["iso3"], ("", (-100, -100)))
        noms = ", ".join(str(n) for n in p["titres"][:3])
        reste = len(p["titres"]) - 3
        fiches.append({"nom": td(p["pays"]), "d": trace, "x": x, "y": y, "part": round(float(p["poids"]), 5), "valeur": round(float(p["valeur"])), "monde": round(float(monde.get(p["pays"], 0)), 4),
                       "titres": t("Avec {noms} et {n} autres", noms=noms, n=reste) if reste > 1 else t("Avec {noms}", noms=", ".join(str(n) for n in p["titres"]))})
    absents = [{"nom": td(pays), "d": dessin["pays"][code][0], "x": dessin["pays"][code][1][0], "y": dessin["pays"][code][1][1], "part": 0, "monde": round(float(monde.get(pays, 0)), 4)}
               for pays, code in iso.items() if code in dessin["pays"] and code not in set(tenus["iso3"])]
    connus = set(iso.values())
    autres = len(fiches) - combien
    _afficher("carte.html", {
        "cadre": dessin["cadre"], "zones": dessin["zones"], "pays": fiches, "absents": absents, "combien": combien,
        "fond": "".join(trace for code, (trace, _) in dessin["pays"].items() if code not in connus),
        "textes": {"description": t("Carte du monde : part de vos actions par pays. Les premiers pays sont dans la liste."), "actions": t("de vos actions"),
                   "rien": t("Aucune exposition"), "monde": t("{pct} du marché mondial"), "premiers": t("Premiers pays"), "repere": t("Poids dans le marché mondial"),
                   "autres": t("{n} autres pays", n=autres) if autres > 1 else t("1 autre pays") if autres == 1 else "", "zone": t("Rapprocher"),
                   "zones": [["monde", t("Monde")], ["europe", t("Europe")], ["ameriques", t("Amériques")], ["asie", t("Asie")]]}},
        420, t("Carte du monde"))
