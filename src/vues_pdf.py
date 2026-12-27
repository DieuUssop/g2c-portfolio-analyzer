"""
vues_pdf.py — Relire un document avant de l'enregistrer : le filet de sécurité de l'import PDF.

Un avis dont la lecture est certaine est importé seul, avec la preuve de ce qui a été lu (operations_lues).
Quand un point reste douteux (src/lecteur_avis.py dit lequel), relire() ouvre un formulaire pré-rempli pour une
opération, un tableau modifiable pour un relevé. Tout ce qui a été trouvé dans le document est proposé
(src/lecture_pdf.candidats) :

    - la date d'exécution probable, et les autres dates du document ;
    - le ou les codes ISIN, avec le nom du titre ;
    - le sens (achat, vente, dividende) ;
    - pour la quantité, le cours et les frais : une liste des nombres trouvés, chacun avec
      les mots qui l'entourent (« Quantité : [60] »), la meilleure proposition déjà choisie.

L'utilisateur vérifie, corrige au besoin (on peut aussi taper une autre valeur) et valide.
Rien n'est inventé : chaque valeur proposée figure dans le document.
Utilisé par la page « Ajouter des opérations » (src/vues_mouvements.py) et par l'envoi d'un
fichier depuis la barre latérale (app.py).
"""

import pandas as pd
import streamlit as st

from . import vues_signalement
from . import images, import_fichier, lecture_pdf, reconnaissance, vues_titres
from . import interface as ui
from .affichage import cadre, colonne_nombre, html, tableau_a_remplir
from .langues import anglais, enumere, t, td

TYPES = ["ACHAT", "VENTE", "DIVIDENDE"]



def resoudre_titre(saisie):
    """Ticker Yahoo et nom d'un titre saisi à la main (ticker, ISIN, nom ou code Bloomberg). TitreAChoisir si la saisie désigne
    plusieurs titres, ou aucun."""
    from .analyse import charger_referentiel
    r = reconnaissance.reconnaitre(saisie, connus=set(charger_referentiel().index))
    if r["statut"] in ("introuvable", "à vérifier"):
        raise vues_titres.TitreAChoisir(r["identifiant"], r["choix"])
    return r["ticker"], r["nom"]


@st.cache_data(show_spinner=False, ttl=3600, max_entries=50)
def titres_possibles(code, nom="", devise=""):
    """Titres qu'un code ou un nom lu dans un document peut désigner, le plus probable en premier, et s'il est sûr : (choix, sûr)."""
    r = reconnaissance.reconnaitre(code, nom, devise)
    if r["statut"] in ("introuvable", "à vérifier"):
        return r["choix"], False
    return [reconnaissance.un_choix(r["ticker"], r["nom"])], True


@st.cache_data(show_spinner=False, ttl=3600, max_entries=20)
def candidats_pdf(brut):
    """Ce que contient le PDF (texte intégré, ou reconnaissance de caractères pour un scan
    ou un texte « codé »)."""
    textes = []
    try:
        textes = [p["texte"] for p in import_fichier._pages_pdf(brut)]
    except Exception:
        pass
    texte = "".join(textes)
    if len(texte.strip()) < 20 or lecture_pdf.texte_illisible(texte):
        from . import ocr
        textes = ocr.texte_pdf(brut) if ocr.disponible() else []
        if textes and not lecture_pdf.isins("\n".join(textes)):        # 2e essai : image nettoyée et redressée
            textes = ocr.texte_pdf(brut, echelle=4, pretraitement=True)
    return lecture_pdf.candidats(textes)


@st.cache_data(show_spinner=False, ttl=3600, max_entries=50)
def cours_marche(isin, date):
    """(ticker, cours de clôture) du titre le jour de l'opération, ou None (pas d'Internet,
    titre introuvable). Sert à vérifier le prix lu et à classer les propositions."""
    try:
        ticker, _ = resoudre_titre(isin)
        jour = pd.to_datetime(date, dayfirst=True)
        from .market_data import obtenir_historique
        from pathlib import Path
        cache = Path(__file__).resolve().parent.parent / "data" / "cache_import.csv"
        historique, _ = obtenir_historique([ticker], (jour - pd.Timedelta(days=10)).strftime("%Y-%m-%d"),
                                           chemin_cache=cache)
        cours = import_fichier._valeur_au(historique[ticker], jour)
        return (ticker, float(cours)) if cours == cours else None
    except Exception:
        return None


def _empreinte(brut):
    import hashlib
    return hashlib.md5(brut).hexdigest()[:12]


def version_lisible(brut):
    """Le fichier tel qu'il faut le lire : la copie déchiffrée d'un PDF dont l'utilisateur a donné
    le mot de passe ; pour une photo ou une capture d'écran, le PDF préparé (src/images.py), redressé
    d'après les 4 coins cliqués par l'utilisateur s'il l'a fait."""
    if images.est_image(brut):
        coins = st.session_state.get("coins_images", {}).get(_empreinte(brut))
        try:
            pdf, _ = _image_en_pdf(brut, tuple(map(tuple, coins)) if coins else None)
        except Exception:
            return brut                       # image illisible : le message vient de la lecture
        st.session_state.setdefault("images_source", {})[_empreinte(pdf)] = brut
        return pdf
    return st.session_state.get("pdf_dechiffres", {}).get(_empreinte(brut), brut)


def bouton_annuler(brut, cle, conteneur=None):
    """« Annuler » : abandonne la lecture de ce fichier (PDF illisible, formulaire, assistant d'import)
    et revient à ce qui était affiché avant, sans rien enregistrer. Le fichier reste dans la zone
    d'envoi, mis de côté ; « Reprendre » (barre latérale) le relit."""
    zone = conteneur or st
    if zone.button(t("Annuler"), key=f"annuler_{cle}", icon=":material/close:",
                   help=t("Abandonner la lecture de ce fichier et revenir au portefeuille affiché avant")):
        annules = st.session_state.setdefault("imports_annules", set())
        annules.add(_empreinte(brut))
        source = st.session_state.get("images_source", {}).get(_empreinte(brut))
        if source is not None:
            annules.add(_empreinte(source))
        if st.session_state.get("assistant_force") == cle:
            st.session_state.pop("assistant_force", None)
        st.rerun()


def est_annule(brut_original):
    """Vrai si l'utilisateur a annulé la lecture de ce fichier (octets tels qu'envoyés)."""
    annules = st.session_state.get("imports_annules")
    if not annules:
        return False
    return _empreinte(brut_original) in annules or _empreinte(version_lisible(brut_original)) in annules


def reprendre(brut_original):
    annules = st.session_state.get("imports_annules", set())
    annules.discard(_empreinte(brut_original))
    annules.discard(_empreinte(version_lisible(brut_original)))


@st.cache_data(show_spinner=False, max_entries=20)
def _image_en_pdf(brut, coins):
    return images.image_en_pdf(brut, [tuple(c) for c in coins] if coins else None)


NOMS_COINS = ["haut gauche", "haut droit", "bas droit", "bas gauche"]


def _dessiner_coins(image, points):
    """Aperçu de la photo avec les coins déjà placés (points rouges) et le contour de la feuille."""
    from PIL import ImageDraw
    apercu = image.copy()
    dessin = ImageDraw.Draw(apercu)
    rayon = max(4, apercu.width // 120)
    if len(points) >= 2:
        dessin.line(list(points) + ([points[0]] if len(points) == 4 else []), fill=(220, 30, 30),
                    width=max(2, rayon // 2))
    for k, (x, y) in enumerate(points):
        dessin.ellipse([x - rayon, y - rayon, x + rayon, y + rayon], fill=(220, 30, 30))
        dessin.text((x + rayon + 2, y - rayon), str(k + 1), fill=(220, 30, 30))
    return apercu


def redresser_photo(brut, cle):
    """« Plan B » pour une photo mal lue : l'utilisateur indique lui-même les 4 coins de la feuille
    (en cliquant sur l'image si la bibliothèque streamlit-image-coordinates est installée, sinon
    avec des curseurs). La photo est alors redressée et relue. Rien n'est affiché pour un vrai PDF."""
    source = st.session_state.get("images_source", {}).get(_empreinte(brut))
    if source is None:
        return
    try:
        image = images.ouvrir(source)
    except Exception:
        return
    cle_image = _empreinte(source)
    deja = st.session_state.get("coins_images", {}).get(cle_image)
    _, infos = _image_en_pdf(source, tuple(map(tuple, deja)) if deja else None)
    if deja:
        st.caption(t("Photo redressée d'après les 4 coins que vous avez indiqués."))
    elif infos.get("auto"):
        st.caption(t("Photo : feuille trouvée et redressée automatiquement."))
    largeur = min(700, image.width)
    echelle = largeur / image.width
    apercu = image.resize((largeur, max(1, int(image.height * echelle))))
    with st.expander(t("Photo mal lue ? Indiquez les 4 coins de la feuille"), expanded=False,
                     icon=":material/crop_free:"):
        st.caption(t("Dans l'ordre : haut gauche, haut droit, bas droit, bas gauche. La photo sera remise "
                     "à plat puis relue."))
        points = st.session_state.setdefault(f"coins_clics_{cle}", [])     # en pixels de l'aperçu
        try:
            from streamlit_image_coordinates import streamlit_image_coordinates
        except ImportError:
            streamlit_image_coordinates = None
        if streamlit_image_coordinates is not None:
            if len(points) < 4:
                st.caption(t("Cliquez sur le coin {coin}.", coin=t(NOMS_COINS[len(points)])))
            clic = streamlit_image_coordinates(_dessiner_coins(apercu, points), key=f"coins_img_{cle}_{len(points)}")
            if clic and len(points) < 4:
                facteur = largeur / clic.get("width", largeur) if clic.get("width") else 1.0
                points.append((clic["x"] * facteur, clic["y"] * facteur))
                st.rerun()
        else:
            # sans la bibliothèque de clic : un curseur horizontal et un vertical par coin (en %)
            depart = [(x * echelle, y * echelle) for x, y in (deja or images.trouver_coins(image) or
                      [(0, 0), (image.width, 0), (image.width, image.height), (0, image.height)])]
            depart = [tuple(p) for p in images.ordonner_coins(depart)]
            colonnes = st.columns(4)
            nouveaux = []
            for k, colonne in enumerate(colonnes):
                colonne.markdown(f"**{t(NOMS_COINS[k]).capitalize()}**")
                x = colonne.slider(t("Horizontal (%)"), 0, 100, int(round(100 * depart[k][0] / largeur)),
                                   key=f"coin_x_{cle}_{k}")
                y = colonne.slider(t("Vertical (%)"), 0, 100, int(round(100 * depart[k][1] / apercu.height)),
                                   key=f"coin_y_{cle}_{k}")
                nouveaux.append((x / 100 * largeur, y / 100 * apercu.height))
            points[:] = nouveaux
            st.image(_dessiner_coins(apercu, points), width=largeur)
        gauche, droite = st.columns(2)
        if gauche.button(t("Recommencer"), key=f"coins_raz_{cle}", icon=":material/restart_alt:"):
            points.clear()
            st.session_state.get("coins_images", {}).pop(cle_image, None)
            st.rerun()
        if droite.button(t("Redresser et relire"), key=f"coins_ok_{cle}", type="primary",
                         disabled=len(points) != 4, icon=":material/crop_rotate:"):
            st.session_state.setdefault("coins_images", {})[cle_image] = [(x / echelle, y / echelle) for x, y in points]
            points.clear()
            st.rerun()


def demander_mot_de_passe(brut, nom_fichier, cle):
    """PDF protégé : champ mot de passe. Le PDF déchiffré est gardé en mémoire pour la session
    (le mot de passe, lui, n'est conservé nulle part) ; la page est alors relancée."""
    with cadre("pdf_protege", cle):
        html(ui.titre_section(t("PDF protégé"), nom_fichier))
        st.caption(t(import_fichier.MESSAGE_PROTEGE))
        bouton_annuler(brut, f"mdp_{cle}")
        with st.form(f"pdf_mdp_{cle}", border=False):
            mot_de_passe = st.text_input(t("Mot de passe du PDF"), type="password", key=f"pdf_mdp_champ_{cle}")
            ouvrir = st.form_submit_button(t("Ouvrir le PDF"), type="primary")
        if ouvrir and mot_de_passe:
            try:
                st.session_state.setdefault("pdf_dechiffres", {})[_empreinte(brut)] = \
                    import_fichier.dechiffrer_pdf(brut, mot_de_passe)
                st.rerun()
            except ValueError:
                st.error(t("Mot de passe incorrect."))


def formulaire_utile(brut):
    """Vrai pour un avis d'opéré, lu ou non : on relit l'opération dans un formulaire. L'assistant d'import, avec ses
    colonnes à faire correspondre, ne sert qu'aux tableaux."""
    try:
        return import_fichier.grille_pdf(brut)[1] in import_fichier.LUS_AVEC_DEVISE
    except Exception:
        return True


def _nombre_texte(valeur):
    texte = f"{valeur:.6f}".rstrip("0").rstrip(".")
    return texte if anglais() else texte.replace(".", ",")


def _choix_nombre(colonne, libelle, nombres, propose, cle, aide, proche_de=None):
    """Liste des nombres trouvés (avec leur contexte), la proposition choisie d'avance ;
    on peut aussi taper une autre valeur. proche_de : sans proposition, les nombres les plus
    proches de cette valeur (le cours du marché) passent en tête."""
    options, vus = [], set()
    if proche_de and propose is None:
        nombres = sorted(nombres, key=lambda n: abs(n["valeur"] / proche_de - 1))
    if propose is not None:
        options.append(_nombre_texte(propose))
        vus.add(round(propose, 6))
    contextes = {}
    for n in nombres:
        if round(n["valeur"], 6) in vus:
            contextes.setdefault(_nombre_texte(n["valeur"]), n["contexte"])
            continue
        vus.add(round(n["valeur"], 6))
        options.append(_nombre_texte(n["valeur"]))
        contextes[_nombre_texte(n["valeur"])] = n["contexte"]
    choix = colonne.selectbox(
        libelle, options, index=0 if propose is not None else None, key=cle, accept_new_options=True,
        placeholder=t("Choisir ou saisir"), help=aide,
        format_func=lambda o: f"{o}   ·   {contextes[o]}" if o in contextes else o)
    if choix in (None, ""):
        return None
    valeur = import_fichier.convertir_nombres(pd.Series([str(choix)])).iloc[0]
    return None if valeur != valeur else abs(float(valeur))


DOUTES = {"montants": "les montants", "sens": "le sens (achat ou vente)", "date": "la date", "frais": "les frais"}
# doutes sur le document entier : dits une fois, au-dessus du tableau
DOUTES_DU_DOCUMENT = {"autres": "Le document semble contenir une autre opération, qui n'a pas été lue : ajoutez-la ensuite à la main.",
                      "total": "Les montants lus ne retombent pas sur le total écrit dans le relevé : une ligne manque ou est mal lue. Comparez avant d'ajouter."}
DEVISES_COURANTES = ["EUR", "USD", "GBP", "CHF", "JPY", "CAD", "SEK", "NOK", "DKK", "PLN", "HKD", "AUD"]


def _enumerer(mots):
    """« la date », « la date et les frais », « le sens, la date et les frais »."""
    return ", ".join(mots[:-1]) + (" " + t("et") + " " if len(mots) > 1 else "") + mots[-1] if mots else ""


def _montant(valeur, devise):
    symbole = {"EUR": "€", "USD": "$", "GBP": "£"}.get(devise, devise or "")
    return f"{ui.nombre_lisible(valeur)} {symbole}".strip()


ESPECES_LUES = {"SOLDE": "solde de départ {montant}", "VERSEMENT": "{n} entrée(s) d'argent ({montant})", "RETRAIT": "{n} sortie(s) d'argent ({montant})", "FRAIS": "{n} frais ({montant})"}


def operations_lues(lus, nom_fichier, maximum=6, especes=None):
    """Carte « Lu dans … » : chaque opération en toutes lettres et, dessous, le calcul du document qui la prouve ; puis les
    mouvements d'espèces, résumés en une ligne (especes : {type: (nombre, total)})."""
    lignes = []
    for o in lus[:maximum]:
        devise = o.get("devise") or "EUR"
        if o["sens"] == "DIVIDENDE":
            phrase = t("Dividende de {titre} : {montant}", titre=o["nom"], montant=_montant(o["montant"], devise))
        else:
            phrase = t("Achat de {n} {titre} à {cours}" if o["sens"] == "ACHAT" else "Vente de {n} {titre} à {cours}",
                       n=ui.nombre_lisible(o["quantite"]), titre=o["nom"], cours=_montant(round(o["cours"], 4 if o["cours"] >= 1 else 6), devise))
        details = [t("retenue {montant}" if o["sens"] == "DIVIDENDE" else "frais {montant}", montant=_montant(o["frais"], devise))] if o.get("frais") else []
        lignes.append((phrase, o["date"], enumere(o.get("preuves") or []), details[0] if details else ""))
    reste = [t("et {n} autre(s) opération(s)", n=len(lus) - maximum)] if len(lus) > maximum else []
    reste += [t(ESPECES_LUES[k], n=especes[k][0], montant=_montant(round(especes[k][1], 2), "EUR")) for k in ESPECES_LUES if k in (especes or {})]
    reste = ("; " if anglais() else " ; ").join(reste)
    reste = reste[:1].upper() + reste[1:]
    html(ui.operations_lues(t("Lu dans {nom}", nom=nom_fichier), lignes, reste))


def relire(brut, nom_fichier, cle, raison=None):
    """Document dont la lecture n'est pas certaine : l'utilisateur la vérifie. Une opération : formulaire pré-rempli ;
    plusieurs : tableau modifiable. Renvoie la liste des opérations validées, sinon None (la page attend)."""
    with st.spinner(t("Lecture du document...")):
        c = candidats_pdf(brut)
    if len(c["operations"]) >= 2:
        return _tableau_a_relire(brut, nom_fichier, cle, c)
    operation = formulaire(brut, nom_fichier, cle, raison)
    return None if operation is None else [operation]


def _a_verifier(o):
    """Ce qui reste à vérifier dans une opération, en quelques mots (vide : elle est prouvée, ou le doute porte sur tout le document)."""
    if o["sur"]:
        return ""
    if o["sens"] in ("ACHAT", "VENTE") and not o["quantite"]:
        return t("la quantité")
    doutes = [t(DOUTES[d]) for d in o["doutes"] if d not in DOUTES_DU_DOCUMENT]
    return _enumerer(doutes) if doutes or o["doutes"] else t("la date") if o["isin"] else t("le titre")


def _tableau_a_relire(brut, nom_fichier, cle, c):
    """Relevé de plusieurs opérations dont certaines restent douteuses : tout est affiché, le doute est nommé."""
    douteuses = [o for o in c["operations"] if not o["sur"]]
    with cadre("operations_a_relire", cle):
        tete, droite = st.columns([5, 1], vertical_alignment="bottom")
        with tete:
            html(ui.titre_section(t("Vérifier les opérations lues"),
                                  t("{nom} : {n} opération(s) trouvée(s), {m} à relire", nom=nom_fichier, n=len(c["operations"]),
                                    m=len(douteuses))))
        bouton_annuler(brut, cle, droite)
        especes, sans_quantite = import_fichier.TYPES_ESPECES, ["DIVIDENDE"] + import_fichier.TYPES_ESPECES
        lignes = [{"inclure": True,
                   "verifier": _a_verifier(o),
                   "date": pd.to_datetime(o["date"], dayfirst=True, errors="coerce"), "type": o["sens"] or "ACHAT",
                   "titre": o["isin"] or "", "nom": o["libelle"] or "", "quantite": 0.0 if o["sens"] in sans_quantite else o["quantite"],
                   "prix": o["montant"] if o["sens"] in sans_quantite else o["cours"], "devise": o["devise"] or "EUR", "frais": o["frais"] or 0.0,
                   "montant": o["montant"]} for o in sorted(c["operations"], key=lambda o: o["sur"])]                        # les douteuses d'abord
        a_completer = sum(l["quantite"] is None for l in lignes)       # relevé qui n'écrit pas les quantités : le montant sert à retrouver le prix
        if a_completer:
            html(ui.note(t("Ce relevé n'écrit pas la quantité de {n} opération(s) : saisissez-la, le prix unitaire s'en déduit. Décochez les lignes que vous préférez laisser de côté.", n=a_completer)))
        for doute in {d for o in c["operations"] for d in o["doutes"]} & set(DOUTES_DU_DOCUMENT):
            html(ui.note(t(DOUTES_DU_DOCUMENT[doute]), attention=True))
        choix_devises = list(dict.fromkeys(DEVISES_COURANTES + [l["devise"] for l in lignes]))
        relues = tableau_a_remplir(
            pd.DataFrame(lignes), ["quantite", "prix", "frais", "montant"], vide=t("à saisir"), key=f"relire_{cle}", disabled=["verifier", "montant"],
            column_order=["inclure", "verifier", "date", "type", "titre", "nom", "quantite"] + (["montant"] if a_completer else ["prix", "frais", "devise"]),
            column_config={
                "inclure": st.column_config.CheckboxColumn(t("Ajouter"), width=80),
                "verifier": st.column_config.TextColumn(t("À vérifier"), width=100, help=t("Ce que le document ne prouve pas entièrement")),
                "date": st.column_config.DateColumn(t("Date"), format="DD/MM/YYYY", width=95),
                "type": st.column_config.SelectboxColumn(t("Type"), options=TYPES + especes, width=100),
                "titre": st.column_config.TextColumn(t("Code"), width=120, help=t("ISIN, ticker ou nom ; terminez par .NC pour un titre non coté")),
                "nom": st.column_config.TextColumn(t("Titre"), width=190 if a_completer else 100),
                "quantite": colonne_nombre(t("Quantité"), width=95),
                "prix": colonne_nombre(t("Prix"), width=80, help=t("Pour un dividende, un versement ou des frais : le montant total")),
                "devise": st.column_config.SelectboxColumn(t("Devise"), options=choix_devises, width=70),
                "frais": colonne_nombre(t("Frais"), width=70),
                "montant": colonne_nombre(t("Montant"), width=90, help=t("Montant écrit dans le document ; le prix s'en déduit quand vous saisissez la quantité")),
            })
        if a_completer:                                                # le montant du relevé fait foi : le prix suit la quantité saisie
            sans, saisies = relues["type"].isin(sans_quantite), relues["quantite"].fillna(0) > 0
            changees = saisies & (relues["quantite"] != pd.Series([l["quantite"] for l in lignes], index=relues.index, dtype=float))
            relues.loc[~sans & changees, "prix"] = relues["montant"] / relues["quantite"]
            relues.loc[sans, "prix"] = relues["montant"]
        retenues = relues[relues["inclure"].astype(bool)].drop(columns="montant", errors="ignore")
        en_suspens, inconnus = st.session_state.get(f"non_cote_{cle}") or (None, [])
        if en_suspens:                                    # codes inconnus ou ambigus : l'utilisateur choisit, titre par titre
            fiches = {str(o["titre"]).strip(): o for o in en_suspens}
            reponses = vues_titres.choisir_plusieurs([{"code": code, "nom": fiches[code]["nom"], "devise": fiches[code]["devise"], "choix": titres_possibles(code, fiches[code]["nom"], fiches[code]["devise"])[0]}
                                                      for code in inconnus], cle)
            if reponses:
                operations = [{**o, "titre": reponses[str(o["titre"]).strip()][0], "nom": reponses[str(o["titre"]).strip()][1] or o["nom"]}
                              if str(o["titre"]).strip() in reponses else o for o in en_suspens]
                transactions, inconnus = import_fichier.operations_relues(operations)
                if not inconnus:
                    st.session_state.pop(f"non_cote_{cle}")
                    return transactions.to_dict("records")
                st.error(t("Titre introuvable : {titre}. Indiquez son ticker Yahoo Finance (ex. MC.PA).", titre=", ".join(inconnus)))
        _texte_lu(c, nom_fichier, cle)
        if not st.button(t("Ajouter ces {n} opérations", n=len(retenues)), type="primary", icon=":material/add:", key=f"relire_ok_{cle}",
                         disabled=retenues.empty):
            return None
        operations = retenues.to_dict("records")
        incompletes = [i + 1 for i, o in enumerate(operations) if pd.isna(o["date"]) or not (o["prix"] or 0) > 0
                       or o["type"] not in especes and not str(o["titre"]).strip() or o["type"] not in sans_quantite and not (o["quantite"] or 0) > 0]
        if incompletes:
            st.error(t("Il manque la date, le code, la quantité ou le prix à la ligne {lignes}." if len(incompletes) == 1 else
                       "Il manque la date, le code, la quantité ou le prix aux lignes {lignes}.", lignes=_enumerer([str(i) for i in incompletes])))
            return None
        with st.spinner(t("Recherche des titres...")):
            transactions, inconnus = import_fichier.operations_relues(operations)
        if inconnus:                                     # l'utilisateur corrige les codes, ou suit ces titres au prix de l'avis
            st.session_state[f"non_cote_{cle}"] = (operations, list(inconnus))
            st.rerun()
        return transactions.to_dict("records")


def _texte_lu(c, nom_fichier, cle):
    """Le texte brut du document, et un rapport anonymisé à envoyer si la lecture est mauvaise."""
    if not c["texte"].strip():
        return
    with st.expander(t("Texte lu dans le document")):
        st.code(c["texte"][:4000], language=None)
        st.download_button(
            t("Préparer un rapport anonymisé"), key=f"pdf_rapport_{cle}",
            data=lecture_pdf.rapport_anonymise([c["texte"]], nom_fichier=nom_fichier).encode("utf-8"),
            file_name="rapport_lecture_pdf_anonymise.txt", mime="text/plain", type="tertiary",
            help=t("Texte lu, sans nom, adresse, e-mail, téléphone ni numéro de compte : à envoyer au "
                   "créateur du logiciel pour qu'il améliore la lecture de ce type de document"))


def formulaire(brut, nom_fichier, cle, raison=None):
    """Une opération à vérifier ou à compléter. Renvoie l'opération validée (dict : date, type, ticker, nom, quantite,
    prix, frais) au moment de la validation, sinon None."""
    with cadre("operation_a_completer", cle):
        with st.spinner(t("Lecture du document...")):
            c = candidats_pdf(brut)
        proposition = c["proposition"] or {}
        doutes = set(proposition.get("doutes") or [])
        lue = bool(proposition.get("cours") and proposition.get("quantite") or proposition.get("montant"))
        tete, droite = st.columns([5, 1], vertical_alignment="bottom")
        with tete:
            html(ui.titre_section(t("Vérifier l'opération lue") if lue else t("Compléter l'opération"),
                                  t("{nom} : valeurs trouvées dans le document, à vérifier", nom=nom_fichier)))
        bouton_annuler(brut, cle, droite)
        if lue and proposition.get("preuves"):
            html(ui.preuve(t("Trouvé dans le document : {calcul}", calcul=enumere(proposition["preuves"]))))
        a_relire = [t(DOUTES[d]) for d in DOUTES if d in doutes]
        if lue and a_relire:
            html(ui.note(t("À vérifier : {champs}.", champs=_enumerer(a_relire)), attention=True))
        elif lue and doutes & set(DOUTES_DU_DOCUMENT):
            html(ui.note(t(DOUTES_DU_DOCUMENT[(doutes & set(DOUTES_DU_DOCUMENT)).pop()]), attention=True))
        elif not lue and raison:
            st.caption(t(raison))
        redresser_photo(brut, cle)
        if not (c["isins"] or c["nombres"] or c["dates"]):
            st.info(t("Aucun texte lisible dans ce document : saisissez l'opération à la main."))

        # Cours de clôture du jour (si Internet) : pour vérifier le prix lu
        isin_propose = proposition.get("isin") or (c["isins"][0][0] if c["isins"] else None)
        date_lue = proposition.get("date") or c["date_proposee"]
        marche = cours_marche(isin_propose, date_lue) if isin_propose and date_lue else None
        if marche:
            st.caption(t("Cours de clôture de {ticker} le {date} : {cours} (Yahoo Finance). Le prix unitaire doit en "
                         "être proche.", ticker=marche[0], date=date_lue, cours=_nombre_texte(round(marche[1], 4))))

        # Le type est choisi hors du formulaire : un dividende n'a pas les mêmes champs
        sens_propose = import_fichier.classer_type(proposition.get("sens") or "") if proposition.get("sens") else \
            c["sens"]
        sens_propose = sens_propose if sens_propose in TYPES else "ACHAT"
        suffixe = " :orange[(" + t("à vérifier") + ")]"
        type_operation = st.segmented_control(t("Type") + suffixe * ("sens" in doutes), TYPES, default=sens_propose, format_func=td,
                                              key=f"pdf_type_{cle}") or sens_propose
        dividende = type_operation == "DIVIDENDE"

        with st.form(f"pdf_formulaire_{cle}", border=False):
            a, b = st.columns([1, 2])
            date_proposee = proposition.get("date") or c["date_proposee"]
            try:
                defaut = pd.to_datetime(date_proposee, dayfirst=True) if date_proposee else pd.Timestamp.today()
            except Exception:
                defaut = pd.Timestamp.today()
            date = a.date_input(t("Date d'exécution") + suffixe * ("date" in doutes or not date_proposee), value=defaut, format="DD/MM/YYYY",
                                help=(t("Dates trouvées dans le document : {dates}", dates=", ".join(c["dates"][:6]))
                                      if c["dates"] else None))
            titres = {f"{isin} · {nom}" if nom else isin: (isin, nom or "") for isin, nom in c["isins"]}
            titre_sur = True
            if not titres and proposition.get("isin"):                      # titre désigné sans code ISIN : son nom, son symbole
                possibles, titre_sur = titres_possibles(proposition["isin"], proposition.get("libelle") or "", proposition.get("devise") or "")
                titres = {vues_titres.libelle(x): (x["ticker"], x["nom"]) for x in possibles} | {proposition["isin"]: (proposition["isin"], proposition.get("libelle") or "")}
            titre = b.selectbox(t("Titre") + suffixe * (not titre_sur), list(titres), index=0 if titres else None, accept_new_options=True,
                                placeholder=t("Ticker, ISIN, nom ou code Bloomberg"), key=f"pdf_titre_{cle}",
                                help=t("Code ISIN trouvé dans le document, ou tapez un ticker (ex. MC.PA), un ISIN "
                                       "ou un nom"))
            devise_lue = proposition.get("devise") or c["devise"] or "EUR"
            a, b, m, d = st.columns([1, 1, 0.7, 1])
            if dividende:
                quantite = None
                prix = _choix_nombre(a, t("Montant total reçu") + suffixe * ("montants" in doutes), c["nombres"], proposition.get("montant"),
                                     f"pdf_montant_{cle}", t("Montant brut du dividende ou du coupon"))
            else:
                quantite = _choix_nombre(a, t("Quantité") + suffixe * ("montants" in doutes), c["nombres"], proposition.get("quantite"),
                                         f"pdf_quantite_{cle}", t("Nombre de titres achetés ou vendus"))
                prix = _choix_nombre(b, t("Prix unitaire") + suffixe * ("montants" in doutes), c["nombres"], proposition.get("cours"),
                                     f"pdf_cours_{cle}", t("Prix d'un titre, dans la devise choisie à côté"),
                                     proche_de=marche[1] if marche else None)
            devise = m.selectbox(t("Devise"), list(dict.fromkeys([devise_lue] + DEVISES_COURANTES)), key=f"pdf_devise_{cle}",
                                 help=t("Devise du prix et des frais ; la conversion est faite au taux du jour de l'opération"))
            frais = _choix_nombre(d, t("Frais") + suffixe * ("frais" in doutes), c["nombres"], proposition.get("frais"), f"pdf_frais_{cle}",
                                  t("Courtage et taxes ; laissez vide s'il n'y en a pas"))
            if quantite and prix and not dividende:
                st.caption(t("Contrôle : {q} × {p} = {m}", q=_nombre_texte(quantite), p=_nombre_texte(prix),
                             m=_nombre_texte(round(quantite * prix, 2))))
            valider = st.form_submit_button(t("Ajouter cette opération"), type="primary", icon=":material/add:")
        _texte_lu(c, nom_fichier, cle)

        en_suspens = st.session_state.get(f"non_cote_{cle}")
        if en_suspens is None and str(raison or "").startswith((import_fichier.TITRES_INTROUVABLES, import_fichier.TITRES_A_CHOISIR)) and proposition.get("date") and (proposition.get("cours") or proposition.get("montant")):
            en_suspens = {"date": pd.to_datetime(proposition["date"], dayfirst=True), "type": sens_propose, "titre": proposition.get("isin") or "", "nom": proposition.get("libelle") or "",
                          "quantite": proposition.get("quantite") or 0.0, "prix": proposition.get("montant") if dividende else proposition.get("cours"),
                          "frais": proposition.get("frais") or 0.0, "devise": devise_lue}            # tout est lu, seul le titre est inconnu
        ligne = None
        if valider:
            st.session_state.pop(f"non_cote_{cle}", None)
            manque = (t("Indiquez le titre.") if not titre else
                      t("Indiquez le montant reçu.") if dividende and not prix else
                      t("Indiquez la quantité et le cours.") if not dividende and not (prix and quantite) else
                      t("La date est dans le futur.") if pd.Timestamp(date) > pd.Timestamp.today() else "")
            if manque:
                st.error(manque)
                vues_signalement.noter_erreur('lecture PDF', manque)
                return None
            code, nom_lu = titres.get(titre) or (str(titre).strip(), "")
            ligne = {"date": pd.Timestamp(date), "type": type_operation, "titre": code.strip(), "nom": nom_lu.strip(), "quantite": quantite or 0.0,
                     "prix": prix, "frais": frais or 0.0, "devise": devise}
        elif en_suspens:
            code = en_suspens["titre"] or en_suspens["nom"]
            choisi = vues_titres.choisir(code, titres_possibles(code, en_suspens["nom"], en_suspens["devise"])[0], cle, en_suspens["nom"], en_suspens["devise"])
            ligne = {**en_suspens, "titre": choisi[0], "nom": choisi[1]} if choisi else None
        if ligne is None:
            return None
        with st.spinner(t("Recherche du titre...")):
            transactions, inconnus = import_fichier.operations_relues([ligne])
        if inconnus:
            st.session_state[f"non_cote_{cle}"] = {**ligne, "nom": ligne["nom"] or ligne["titre"]}
            st.rerun()
        if not dividende and c["texte"].strip():
            # retenir le modèle de ce document : le prochain avis du même type sera lu tout seul
            lecture_pdf.apprendre(c["texte"], {"date": ligne["date"].strftime("%d/%m/%Y"), "type": ligne["type"],
                                               "quantite": ligne["quantite"], "cours": ligne["prix"], "frais": ligne["frais"],
                                               "montant": round(ligne["quantite"] * ligne["prix"], 2)})
            import_fichier._GRILLES_PDF.clear()          # relire les PDF avec ce nouveau modèle
        st.session_state.pop(f"non_cote_{cle}", None)
        return transactions.iloc[0].to_dict()


# ----------------------------------------------------------------------
# Plusieurs fichiers envoyés d'un coup depuis la barre latérale
# ----------------------------------------------------------------------
def lot_de_fichiers(fichiers, importer):
    """Lit chaque fichier (lecture automatique, sinon mot de passe ou formulaire pour un PDF) et
    réunit toutes les opérations. Renvoie (contenu CSV, nom, résumé) quand tout est prêt — ou
    quand l'utilisateur choisit d'analyser les fichiers déjà lus —, sinon None (la page attend)."""
    import hashlib
    bruts = [(f.name, version_lisible(f.getvalue())) for f in fichiers]
    cle_lot = hashlib.md5("".join(_empreinte(b) for _, b in bruts).encode()).hexdigest()[:12]
    etat = st.session_state.setdefault("lots", {}).setdefault(cle_lot, {"operations": {}, "resumes": {}})
    etat.setdefault("ignores", set())
    en_attente = []
    # « Analyser les opérations déjà lues » : le choix est GARDÉ pour la session. Avant, il ne valait que le
    # temps d'un affichage : au clic suivant (onglet, réglage…) la page revenait sur les fichiers non lus et
    # l'analyse du portefeuille n'était plus accessible.
    if etat.get("analyser"):
        lus = [o for ops in etat["operations"].values() for o in ops]
        ignores = [nom for nom, brut in bruts if _empreinte(brut) not in etat["operations"]]
        if lus:
            with st.sidebar:
                if ignores:
                    st.caption(t("Fichiers non lus, laissés de côté : {noms}.", noms=", ".join(ignores)))
                if st.button(t("Revenir aux fichiers non lus"), type="tertiary", key=f"revenir_lot_{cle_lot}"):
                    etat["analyser"] = False
                    st.rerun()
            return _reunir(etat, bruts)
        etat["analyser"] = False
    with cadre("fichiers_envoyes"):
        html(ui.titre_section(t("Fichiers envoyés"), t("{n} fichiers : chacun est lu, puis toutes les opérations "
                                                       "sont réunies dans un même portefeuille", n=len(bruts))))
        for nom, brut in bruts:
            empreinte = _empreinte(brut)
            if empreinte in etat["ignores"]:
                st.caption(t("{nom} : laissé de côté.", nom=nom))
                continue
            if empreinte in etat["operations"]:
                st.caption(t("{nom} : {n} opération(s) lue(s).", nom=nom, n=len(etat["operations"][empreinte])))
                continue
            if import_fichier.est_protege(brut):
                demander_mot_de_passe(brut, nom, empreinte)
                en_attente.append(nom)
                continue
            attente, valeurs = import_fichier.message_attente(brut)
            with st.spinner(nom + " · " + t(attente, **valeurs)):
                resultat = importer(brut)
            if resultat["sur"]:
                etat["operations"][empreinte] = resultat["transactions"][["date", "type", "ticker", "nom", "quantite",
                                                                          "prix", "frais"]].to_dict("records")
                etat["resumes"][empreinte] = resultat["resume"]
                st.caption(t("{nom} : {n} opération(s) lue(s).", nom=nom, n=len(etat["operations"][empreinte])))
            elif import_fichier.nature_fichier(brut) == "pdf":
                if st.button(t("Laisser ce fichier de côté"), key=f"ignorer_lot_{empreinte}", type="tertiary",
                             icon=":material/close:", help=t("Analyser le portefeuille sans ce fichier")):
                    etat["ignores"].add(empreinte)
                    st.rerun()
                relues = relire(brut, nom, empreinte, raison=resultat["raison"])
                if relues is not None:
                    etat["operations"][empreinte] = [{k: o[k] for k in import_fichier.COLONNES} for o in relues]
                    st.rerun()
                en_attente.append(nom)
            elif vues_titres.preciser(resultat, brut, nom, importer, f"lot_{empreinte}"):
                en_attente.append(nom)
            else:
                st.error(t("{nom} : {raison}", nom=nom, raison=t(resultat["raison"])))
                vues_signalement.noter_erreur('lecture PDF', t("{nom} : {raison}", nom=nom, raison=t(resultat["raison"])))
                st.caption(t("Envoyez ce fichier seul pour ouvrir l'assistant d'import."))
                bouton_annuler(brut, f"lot_{empreinte}")
                en_attente.append(nom)
        lus = [o for ops in etat["operations"].values() for o in ops]
        if en_attente:
            st.caption(t("En attente : {noms}.", noms=", ".join(en_attente)))
            if not lus:
                return None
            if not st.button(t("Analyser les {n} opération(s) déjà lues", n=len(lus)), key=f"lot_{cle_lot}",
                             type="primary", help=t("Les fichiers non lus sont laissés de côté ; vous pourrez y "
                                                    "revenir depuis la barre latérale.")):
                return None
            etat["analyser"] = True
    return _reunir(etat, bruts)


def _reunir(etat, bruts):
    """Toutes les opérations lues du lot, en un seul fichier. Une opération présente dans deux fichiers n'est
    comptée qu'une fois ; deux opérations identiques d'un MÊME fichier (deux prélèvements de 0,11 € le même
    jour…) sont bien deux opérations."""
    from collections import Counter
    cle = lambda o: (str(pd.Timestamp(o["date"]).date()), o["type"], o["ticker"], round(float(o["quantite"]), 6),
                     round(float(o["prix"]), 6))
    gardees, deja = [], Counter()
    for ops in etat["operations"].values():
        dans_ce_fichier = Counter()
        for o in ops:
            k = cle(o)
            dans_ce_fichier[k] += 1
            if dans_ce_fichier[k] > deja[k]:
                gardees.append(o)
        for k, n in dans_ce_fichier.items():
            deja[k] = max(deja[k], n)
    lus = [o for ops in etat["operations"].values() for o in ops]
    tableau = pd.DataFrame(gardees)
    tableau["date"] = pd.to_datetime(tableau["date"])
    avant = len(lus)
    resume = {"operations": len(tableau), "titres": int(tableau.loc[tableau["ticker"] != "ESPECES", "ticker"].nunique()),
              "controles_pdf": [], "lus": [], "sans_cotation": []}
    for r in etat["resumes"].values():
        for cle_resume in ("controles_pdf", "lus", "sans_cotation"):
            resume[cle_resume] += r.get(cle_resume, [])
    if len(tableau) < avant:
        resume["controles_pdf"].append({"texte": "{n} opération(s) présente(s) dans deux fichiers comptée(s) une "
                                                 "seule fois.", "valeurs": {"n": avant - len(tableau)}})
    return import_fichier.en_csv(tableau.sort_values("date")), t("{n} fichiers", n=len(bruts)), resume
