"""
vues_actualites.py — La page « Actualités » et le bandeau des alertes de cours (Vue d'ensemble).

    1. quatre cartes : articles de la semaine, plus forte variation du jour, prochains résultats, prochain dividende ;
    2. le fil d'actualité de la liste de surveillance (filtre par société, recherche) ;
    3. la liste de surveillance (lignes détenues + sociétés suivies, src/surveillance.py) et les alertes de cours ;
    4. la fiche de la société et l'agenda du portefeuille.

Rien n'est téléchargé à l'ouverture de la page : le dernier fil est relu sur le disque
(src/actualites.py) et le bouton « Mettre à jour les actualités » va sur Internet. Seule exception :
s'il existe des alertes de cours, leurs cours sont relus (gardés 15 minutes en mémoire).
"""

import datetime as dt
from html import escape

import pandas as pd
import streamlit as st

from . import actualites, base_titres, langues, surveillance
from . import interface as ui
from .affichage import cadre, html
from .interface import euros, nombre, pct
from .langues import t

GENRES_RDV = {"resultats": "Résultats", "dividende": "Détachement du dividende"}



# ----------------------------------------------------------------------
# État de la liste (préférence du portefeuille, comme l'allocation cible)
# ----------------------------------------------------------------------
def _cle(cible):
    return f"surveillance_{(cible or {}).get('id') or (cible or {}).get('origine') or 'session'}"


def lire_etat(cible, session_compte):
    if cible and cible.get("type") == "perso" and session_compte is not None:
        try:
            return surveillance.normaliser_etat(session_compte.preference(_cle(cible), {}))
        except Exception:
            pass
    return surveillance.normaliser_etat(st.session_state.get(_cle(cible), {}))


def _enregistrer(cible, session_compte, etat):
    st.session_state[_cle(cible)] = etat
    if cible and cible.get("type") == "perso" and session_compte is not None:
        try:
            session_compte.definir_preference(_cle(cible), etat)
        except Exception:
            st.warning(t("La liste n'a pas pu être enregistrée dans votre espace : elle vaut pour cette session."))


# ----------------------------------------------------------------------
# Cours (Yahoo Finance), seulement pour les alertes et la mise à jour
# ----------------------------------------------------------------------
@st.cache_data(ttl=900, show_spinner=False)
def cours_actuels(tickers):
    """{ticker: (dernier cours, cours de la veille)} dans la devise de cotation ; {} sans Internet."""
    if not tickers:
        return {}
    try:
        import yfinance as yf
        donnees = yf.download(list(tickers), period="5d", progress=False, auto_adjust=False, threads=True)
        cloture = donnees["Close"] if "Close" in donnees else donnees
        if hasattr(cloture, "to_frame") and not hasattr(cloture, "columns"):
            cloture = cloture.to_frame(tickers[0])
        sortie = {}
        for ticker in tickers:
            if ticker in cloture.columns:
                serie = cloture[ticker].dropna()
                if len(serie) >= 2:
                    sortie[ticker] = (float(serie.iloc[-1]), float(serie.iloc[-2]))
                elif len(serie) == 1:
                    sortie[ticker] = (float(serie.iloc[-1]), None)
        return sortie
    except Exception:
        return {}


def _telecharger(societes, langue, google):
    """Articles, fiches, rendez-vous et cours de la liste (bouton « Mettre à jour »)."""
    articles, erreurs = actualites.telecharger_articles([(s["ticker"], s["nom"]) for s in societes],
                                                        langue=langue, google=google)
    fiches, rdv = {}, []
    try:
        import yfinance as yf
        for s in societes:
            try:
                objet = yf.Ticker(s["ticker"])
                fiches[s["ticker"]] = actualites.fiche_societe(objet.info)
                rdv.append(actualites.rendez_vous(s["ticker"], objet.calendar))
            except Exception:
                erreurs.append((s["ticker"], "Yahoo Finance"))
    except ImportError:
        pass
    cours = cours_actuels(tuple(s["ticker"] for s in societes))
    donnees = {"articles": articles, "fiches": fiches, "agenda": actualites.agenda(rdv),
               "cours": {k: list(v) for k, v in cours.items()}, "societes": [s["ticker"] for s in societes],
               "langue": langue, "google": google}
    actualites.enregistrer_cache(donnees)
    return actualites.lire_cache() or donnees, erreurs


# ----------------------------------------------------------------------
# Bandeau des alertes (haut de la page, à l'ouverture)
# ----------------------------------------------------------------------
def _texte_alerte(a, noms):
    nom = noms.get(a["ticker"], a["ticker"])
    if a["genre"] in ("au_dessus", "en_dessous"):
        return t("{nom} : cours {cours} ({regle} {seuil})", nom=nom, cours=nombre(a["cours"]),
                 regle=t("au-dessus de") if a["genre"] == "au_dessus" else t("en dessous de"), seuil=nombre(a["seuil"]))
    return t("{nom} : {variation} aujourd'hui (seuil {seuil})", nom=nom, variation=pct(a["variation"] or 0.0),
             seuil=("−" if a["genre"] == "baisse" else "+") + nombre(a["seuil"], 1) + (" %" if not langues.anglais()
                                                                                         else "%"))


def bandeau_alertes(res, cible, session_compte):
    """Rappelle en haut de la page les alertes de cours atteintes (rien si aucune alerte n'est réglée)."""
    etat = lire_etat(cible, session_compte)
    if not etat["alertes"]:
        return
    cours = cours_actuels(tuple(sorted({a["ticker"] for a in etat["alertes"]})))
    atteintes = surveillance.alertes_declenchees(etat, cours)
    if atteintes:
        noms = {s["ticker"]: s["nom"] for s in surveillance.liste(res["positions"], etat)}
        html(ui.note(t("Alertes de cours atteintes :") + " " + langues.enumere(_texte_alerte(a, noms) for a in atteintes) + ".", attention=True))


# ----------------------------------------------------------------------
# La page
# ----------------------------------------------------------------------
@st.fragment
def afficher(res, cible, session_compte, mode="expert"):
    """La page entière (fragment : un clic ne recalcule rien d'autre)."""
    lecture_seule, etat, positions = (cible or {}).get("type") == "consolide", lire_etat(cible, session_compte), res["positions"]
    toutes = surveillance.liste(positions, etat)
    societes = [s for s in toutes if not s["masquee"]]
    noms = {s["ticker"]: s["nom"] for s in toutes}
    cache = actualites.lire_cache() or {}
    visibles = {s["ticker"] for s in societes}
    articles = [a for a in cache.get("articles", []) if a["ticker"] in visibles]
    variations = _variations(res, cache, visibles)
    fortes = actualites.fortes_variations(variations)
    agenda = [r for r in cache.get("agenda", []) if r["ticker"] in visibles and r["date"] >= dt.date.today()]
    _cartes(societes, articles, variations, agenda, noms, positions)

    gauche, droite = st.columns([1.7, 1], gap="medium")
    with gauche:
        with cadre("fil_actualite"):
            _fil(articles, societes, noms, fortes, positions, cache)
        if mode == "expert" and cache:
            with cadre("fiche_societe"):
                _fiche(res, societes, cache)
    with droite:
        with cadre("surveillance"):
            _liste_de_surveillance(toutes, variations, etat, cible, session_compte, cache, positions, lecture_seule)
        with cadre("alertes"):
            _alertes(etat, toutes, cible, session_compte, lecture_seule)
        if agenda:
            with cadre("agenda"):
                _agenda(agenda, noms, cache, positions)


def _mise_a_jour(societes, noms, cache):
    """Réglages du fil et bouton de téléchargement, dans l'en-tête du fil."""
    with st.container(key="actions_actualites", horizontal=True, horizontal_alignment="right"):
        with st.popover("", icon=":material/tune:", help=t("Langue et sources des articles")):
            langue = st.segmented_control(t("Langue des articles"), ["fr", "en"], default=cache.get("langue") or langues.langue(),
                                          format_func=lambda c: t({"fr": "Français", "en": "Anglais"}[c]), key="langue_actualites") or "fr"
            google = st.checkbox(t("Google Actualités"), value=cache.get("google", True), key="google_actualites",
                                 help=t("Flux public et gratuit de Google Actualités, en plus de Yahoo Finance. Google voit alors le nom des sociétés recherchées."))
        if st.button(t("Mettre à jour les actualités"), icon=":material/refresh:", key="maj_actualites", type="secondary" if cache else "primary",
                     help=t("Télécharge les articles, fiches et rendez-vous (Internet nécessaire)")):
            with st.spinner(t("Téléchargement des actualités...")):
                _, erreurs = _telecharger(societes, langue, google)
            st.session_state["actualites_sans_reponse"] = sorted({f"{noms.get(x, x)} ({s})" for x, s in erreurs})
            st.rerun(scope="fragment")


def _cartes(societes, articles, variations, agenda, noms, positions):
    semaine, prochains = actualites.fil(articles, depuis_jours=7), {g: next((r for r in agenda if r["genre"] == g), None) for g in GENRES_RDV}
    cartes = [ui.carte(t("Articles cette semaine"), str(len(semaine)), detail=t("Sur {n} sociétés surveillées", n=len(societes)))]
    if variations:
        x = max(variations, key=lambda k: abs(variations[k]))
        effet = _effet_en_euros(positions, x, variations[x])
        cartes.append(ui.carte(t("Plus forte variation du jour"), pct(variations[x], decimales=1), detail=escape(noms.get(x, x)) + (f", {euros(effet, signe=True)}" if effet else ""),
                               aide=t("Dernière séance connue, et son effet sur votre ligne")))
    for genre, libelle in (("resultats", "Prochains résultats"), ("dividende", "Prochain dividende")):
        r = prochains[genre]
        cartes.append(ui.carte(t(libelle), noms.get(r["ticker"], r["ticker"]) if r else "—", detail=t("Le {date}, dans {n} jours", date=langues.date(r["date"]), n=(r["date"] - dt.date.today()).days)
                               if r else t("Connu après une mise à jour")))
    html(ui.grille(cartes))


# ----------------------------------------------------------------------
# Le fil
# ----------------------------------------------------------------------
def _mis_a_jour(quand):
    quand = dt.datetime.fromisoformat(quand)
    return t("Mis à jour le {date} à {heure}", date=langues.date(quand), heure=f"{quand:%H:%M}")


def _fil(articles, societes, noms, fortes, positions, cache):
    titre, actions = st.columns([1, 1.5], vertical_alignment="center")
    with titre:
        html(ui.titre_section(t("Fil d'actualité"), _mis_a_jour(cache["telecharge_le"]) if cache.get("telecharge_le") else t("Pas encore téléchargé")))
    with actions:
        _mise_a_jour(societes, noms, cache)
    muettes = st.session_state.pop("actualites_sans_reponse", None)
    if muettes:
        st.caption(t("Sans réponse : {liste}.", liste=", ".join(muettes)))
    if not cache:
        html(ui.note(t("Cliquez sur « Mettre à jour les actualités » pour lire les articles sur vos {n} sociétés, leurs prochains résultats et leurs dividendes "
                       "(Internet nécessaire). Rien n'est téléchargé tant que vous ne le demandez pas ; ensuite, le fil se relit hors connexion.", n=len(societes))))
        return
    nouvelles = [s["nom"] for s in societes if s["ticker"] not in cache.get("societes", [])]
    if nouvelles:
        st.caption(t("Pas encore dans le fil : {liste} (mettez à jour).", liste=", ".join(nouvelles[:4]) + (" " + t("et {n} autres", n=len(nouvelles) - 4) if len(nouvelles) > 4 else "")))
    a, b = st.columns(2)
    choix = a.selectbox(t("Société"), ["*"] + [s["ticker"] for s in societes], key="filtre_actualites", format_func=lambda x: t("Toute la liste") if x == "*" else noms.get(x, x))
    recherche = b.text_input(t("Rechercher"), placeholder=t("Mot du titre…"), key="recherche_actualites")
    choisis = [x for x in articles if choix in ("*", x["ticker"]) and recherche.lower() in x["titre"].lower()]
    for x, v in fortes:
        if choix in ("*", x):
            effet = _effet_en_euros(positions, x, v)
            html(ui.note(t("{nom} {variation} à la dernière séance{effet} : les articles récents peuvent l'expliquer.", nom=noms.get(x, x), variation=pct(v, decimales=1),
                           effet=t(" (votre ligne : {montant})", montant=euros(effet, signe=True)) if effet else ""), attention=True))
    html(_fil_html(choisis, noms))
    st.caption(t("Seuls le titre, la source, la date et le lien sont affichés. Sources : Yahoo Finance et, si la case est cochée, Google Actualités."))


def _fil_html(articles, noms, limite=40):
    if not articles:
        return ui.note(t("Aucun article pour cette sélection."))
    morceaux, jour_courant, aujourd_hui = [], None, dt.date.today()
    for a in articles[:limite]:
        jour = a["date"].date() if a.get("date") else None
        if jour != jour_courant or not morceaux:
            jour_courant = jour
            quel_jour = t("Aujourd'hui") if jour == aujourd_hui else t("Hier") if jour == aujourd_hui - dt.timedelta(1) else langues.date(jour) if jour else t("Date inconnue")
            morceaux.append(f'<div class="act-jour">{escape(quel_jour)}</div>')
        quand = a["date"].strftime("%H:%M") if a.get("date") and jour == aujourd_hui else ""
        morceaux.append(f'<a class="act-article" href="{escape(a["lien"], quote=True)}" target="_blank" rel="noopener noreferrer"><span class="act-ini">{escape(a["ticker"].split(".")[0][:4])}</span>'
                        f'<span class="act-corps"><b>{escape(a["titre"])}</b><small>{escape(", ".join(x for x in (noms.get(a["ticker"], a["ticker"]), a["source"], quand) if x))}</small></span></a>')
    return '<div class="act-fil">' + "".join(morceaux) + "</div>"


def _variations(res, cache, visibles):
    """Variation du jour : lignes détenues d'après les cours de l'analyse (en euros), sociétés suivies d'après
    les cours gardés à la dernière mise à jour."""
    variations = {}
    prix = res.get("prix_hist")
    if prix is not None and len(prix) >= 2:
        for tk in visibles:
            if tk in prix.columns:
                serie = prix[tk].dropna()
                if len(serie) >= 2 and serie.iloc[-2]:
                    variations[tk] = float(serie.iloc[-1] / serie.iloc[-2] - 1)
    variations.update(actualites.variations_du_jour(
        {k: tuple(v) for k, v in cache.get("cours", {}).items() if k in visibles and k not in variations}))
    return variations


def _effet_en_euros(positions, ticker, variation):
    if ticker in positions.index and "valeur" in positions.columns and variation > -1:
        valeur = float(positions.at[ticker, "valeur"])
        return valeur - valeur / (1 + variation)
    return None


# ----------------------------------------------------------------------
# Liste de surveillance et alertes
# ----------------------------------------------------------------------
def _liste_de_surveillance(toutes, variations, etat, cible, session_compte, cache, positions, lecture_seule):
    suivies = sorted((s for s in toutes if not s["masquee"]), key=lambda s: -abs(variations.get(s["ticker"], 0.0)))
    html(ui.titre_section(t("Liste de surveillance"), t("Vos lignes y sont d'office ; les plus agitées du jour d'abord")))
    lignes = []
    for s in suivies:
        v, cours = variations.get(s["ticker"]), (cache.get("cours", {}).get(s["ticker"]) or [None])[0]
        effet = _effet_en_euros(positions, s["ticker"], v) if v is not None else None
        lignes.append({"nom": s["nom"], "detail": s["ticker"] + ("" if s["detenue"] else ", " + t("suivie")), "variation": v, "texte": pct(v, decimales=1) if v is not None else "—",
                       "survol": euros(effet, signe=True) if effet is not None else nombre(cours) if cours else ""})
    html(ui.liste_variations(lignes))
    if lecture_seule:
        return st.caption(t("Vue « Tous mes comptes » : la liste se modifie depuis chaque compte."))
    with st.popover(t("Modifier la liste"), icon=":material/checklist:", width="stretch"):
        _modifier_la_liste(toutes, etat, cible, session_compte)


def _modifier_la_liste(toutes, etat, cible, session_compte):
    recherche = st.text_input(t("Ajouter une société"), placeholder=t("Nom, ticker ou ISIN…"), key="ajout_surveillance").strip()
    if len(recherche) >= 2:
        try:
            resultats = base_titres.chercher_localement(recherche)[:5]
        except Exception:
            resultats = []
        propositions = [(r["symbol"], r.get("longname") or r.get("shortname") or r["symbol"]) for r in resultats]
        if " " not in recherche and recherche.upper() not in {x for x, _ in propositions}:
            propositions.append((recherche.upper(), recherche.upper()))
        for i, (ticker, nom) in enumerate(propositions):
            if st.button(f"{nom} ({ticker})" if nom != ticker else t("Le ticker {ticker}", ticker=ticker), key=f"ajouter_surveillance_{i}", type="tertiary", icon=":material/add:"):
                _enregistrer(cible, session_compte, surveillance.ajouter(etat, ticker, nom))
                st.rerun(scope="fragment")
    st.caption(t("Décochez une société pour ne plus voir ses nouvelles ; les ETF et fonds sont décochés au départ."))
    tableau = pd.DataFrame({"suivre": [not s["masquee"] for s in toutes], "nom": [s["nom"] for s in toutes], "ticker": [s["ticker"] for s in toutes]})
    choix = st.data_editor(tableau, hide_index=True, width="stretch", height=min(len(tableau), 9) * 35 + 38, disabled=["nom", "ticker"],
                           key=f"editeur_surveillance_{len(toutes)}_{sum(s['masquee'] for s in toutes)}", column_config={
                               "suivre": st.column_config.CheckboxColumn(t("Suivre"), width="small"), "nom": st.column_config.TextColumn(t("Société")),
                               "ticker": st.column_config.TextColumn("Ticker", width="small")})
    nouveau = etat
    for s, suivre in zip(toutes, pd.DataFrame(choix)["suivre"]):
        if bool(suivre) and s["masquee"]:
            nouveau = surveillance.reafficher(nouveau, s["ticker"])
        elif not suivre and not s["masquee"]:
            nouveau = surveillance.retirer(nouveau, s["ticker"], s["detenue"])
    if nouveau is not etat:
        _enregistrer(cible, session_compte, nouveau)
        st.rerun(scope="fragment")


def _alertes(etat, toutes, cible, session_compte, lecture_seule):
    html(ui.titre_section(t("Alertes de cours"), t("Vérifiées à l'ouverture du logiciel et signalées dans la Vue d'ensemble ; rien n'est envoyé")))
    noms = {s["ticker"]: s["nom"] for s in toutes}
    for i, a in enumerate(etat["alertes"]):
        c1, c2 = st.columns([8, 1], vertical_alignment="center")
        c1.markdown(f"**{escape(noms.get(a['ticker'], a['ticker']))}** : {escape(t(surveillance.GENRES_ALERTE[a['genre']]))} {escape(nombre(a['seuil'], 1))}")
        if not lecture_seule and c2.button("", icon=":material/close:", key=f"retirer_alerte_{i}", type="tertiary", help=t("Supprimer cette alerte")):
            _enregistrer(cible, session_compte, surveillance.retirer_alerte(etat, i))
            st.rerun(scope="fragment")
    if lecture_seule or not toutes:
        return
    with st.popover(t("Ajouter une alerte"), icon=":material/notifications:", width="stretch"):
        societe = st.selectbox(t("Société"), [s["ticker"] for s in toutes], format_func=lambda x: noms.get(x, x), key="alerte_societe")
        genre = st.selectbox(t("Condition"), list(surveillance.GENRES_ALERTE), key="alerte_genre", format_func=lambda g: t(surveillance.GENRES_ALERTE[g]))
        seuil = st.number_input(t("Seuil (cours dans la devise de cotation, ou %)"), min_value=0.0, value=5.0, step=1.0, key="alerte_seuil")
        if st.button(t("Enregistrer l'alerte"), key="ajouter_alerte", type="primary"):
            try:
                _enregistrer(cible, session_compte, surveillance.ajouter_alerte(etat, societe, genre, seuil))
                st.rerun(scope="fragment")
            except ValueError:
                st.warning(t("Indiquez un seuil supérieur à 0."))


# ----------------------------------------------------------------------
# Fiche d'une société et agenda
# ----------------------------------------------------------------------
def _fiche(res, societes, cache):
    if not societes:
        return
    noms = {s["ticker"]: s["nom"] for s in societes}
    titre, menu = st.columns([1.2, 1], vertical_alignment="center")
    choix = menu.selectbox(t("Société"), list(noms), format_func=lambda x: f"{noms[x]} ({x})", key="fiche_societe", label_visibility="collapsed")
    fiche = cache.get("fiches", {}).get(choix)
    with titre:
        html(ui.titre_section(t("Fiche société"), ", ".join(x for x in (fiche["secteur"], fiche["industrie"], fiche["pays"]) if x) if fiche else ""))
    if not fiche:
        return st.caption(t("Fiche non encore téléchargée : cliquez sur « Mettre à jour les actualités »."))
    p, chiffres = res["positions"], []
    if fiche["capitalisation"]:
        chiffres.append((t("Capitalisation"), f"{nombre(fiche['capitalisation'] / 1e9, 1)} Md {fiche['devise']}"))
    if fiche["per"]:
        chiffres.append((t("PER"), nombre(fiche["per"], 1)))
    if fiche["rendement"] is not None:
        chiffres.append((t("Rendement du dividende"), pct(fiche["rendement"], signe=False, decimales=1)))
    if fiche["variation_1an"] is not None:
        chiffres.append((t("Variation sur 1 an"), pct(fiche["variation_1an"], decimales=1)))
    if choix in p.index:
        chiffres += [(t("Poids dans votre portefeuille"), pct(float(p.at[choix, "poids_pct"]) / 100, signe=False, decimales=1)), (t("Votre plus-value latente"), euros(float(p.at[choix, "pv_latente"]), signe=True))]
    html('<div class="act-kv">' + "".join(f"<div><span>{escape(k)}</span><b>{escape(v)}</b></div>" for k, v in chiffres) + "</div>")
    if fiche["activite"]:
        st.caption(fiche["activite"] if len(fiche["activite"]) < 600 else fiche["activite"][:600].rsplit(" ", 1)[0] + "…")
    st.caption(t("Données Yahoo Finance (en anglais pour la description).") + (f" [{t('Ouvrir le site de la société')}]({fiche['site']})" if fiche["site"] else ""))


def _agenda(agenda, noms, cache, positions):
    html(ui.titre_section(t("Agenda"), t("Résultats et dividendes à venir")))
    lignes = []
    for r in agenda[:10]:
        fiche, detail = cache.get("fiches", {}).get(r["ticker"]) or {}, ""
        if r["genre"] == "dividende" and r["ticker"] in positions.index and fiche.get("devise") == "EUR" and fiche.get("dividende_par_action"):
            detail = t(", environ {montant} par an pour vous", montant=euros(fiche["dividende_par_action"] * float(positions.at[r["ticker"], "quantite"])))
        lignes.append(f'<div class="act-rdv"><time>{escape(langues.date(r["date"]))}</time><span>{escape(noms.get(r["ticker"], r["ticker"]))}<small>{escape(t(GENRES_RDV[r["genre"]]) + detail)}</small></span></div>')
    html("".join(lignes))
