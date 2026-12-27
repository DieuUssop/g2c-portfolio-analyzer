"""
app.py — Le tableau de bord web du projet (Streamlit).

Lancement (depuis le dossier portfolio_tracker) :
    python -m streamlit run app.py

Une page s'ouvre dans ton navigateur (adresse http://localhost:8501). Pour arrêter : Ctrl + C dans le terminal.

Ce fichier ASSEMBLE l'application, de haut en bas : la barre latérale (portefeuille, menu, réglages), le chargement des
opérations, l'analyse, puis la page choisie. Le reste est ailleurs :
    - les CALCULS : src/ (analyse.py, gain.py, diversification.py, optimisation.py…) ;
    - les PAGES : src/vues_*.py, une par entrée du menu (src/navigation.py) ;
    - les GRAPHIQUES : src/graphiques_interactifs.py ; les blocs qui réagissent à la souris : src/composants.py ;
    - l'APPARENCE : assets/style.css, .streamlit/config.toml, src/interface.py et src/theme.py ;
    - les TRADUCTIONS : src/langues.py et src/traductions.py (chaque texte affiché passe par t("texte en français")).

Streamlit exécute ce fichier à chaque interaction (clic, réglage…) ; les calculs longs sont gardés en mémoire.
"""

import hashlib
import io
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import streamlit as st

from src import analyse as module_analyse
from src import gain as gain_reel
from src import (config, consolidation, export_excel, expositions, images, import_fichier, indices, langues, navigation, theme,
                 vues_actualites, vues_allocation, vues_analyses, vues_bienvenue, vues_compte, vues_diversification, vues_ensemble, vues_import,
                 vues_manuel, vues_mouvements, vues_optimisation, vues_pdf, vues_performance, vues_positions, vues_projection, vues_risque,
                 vues_signalement, vues_titres, vues_transactions)
from src import interface as ui
from src.affichage import html
from src.interface import euros, nombre, pct, tendance
from src.langues import t
from src.version import VERSION

# Portefeuilles d'exemple du projet (data/transactions.csv sert à main.py et aux tests ; il n'est proposé que s'il est seul,
# pour ne pas être confondu avec les portefeuilles personnels)
FICHIER_PAR_DEFAUT = Path("data/transactions_diversifie.csv")
FICHIERS_DISPONIBLES = [f for f in sorted(Path("data").glob("transactions*.csv"), key=lambda f: (f != FICHIER_PAR_DEFAUT, f.name))
                        if "sauvegarde" not in f.name]
if len(FICHIERS_DISPONIBLES) > 1:
    FICHIERS_DISPONIBLES = [f for f in FICHIERS_DISPONIBLES if f.name != "transactions.csv"]
NOMS_PORTEFEUILLES = {"transactions.csv": "Exemple simple", "transactions_mondial.csv": "Exemple : actions du monde",
                      "transactions_diversifie.csv": "Exemple : diversifié"}
# Modèle proposé au téléchargement pour préparer son propre fichier de transactions
MODELE_CSV = ("date,type,ticker,nom,quantite,prix,frais\n"
              "2024-01-15,ACHAT,CW8.PA,Amundi MSCI World,10,420.00,2.50\n"
              "2024-02-01,ACHAT,MC.PA,LVMH,3,780.00,2.00\n"
              "2024-05-22,DIVIDENDE,MC.PA,LVMH,0,39.00,0.00\n"
              "2024-09-18,VENTE,MC.PA,LVMH,1,700.00,2.00\n")
INDICES = {code: i.nom for code, i in indices.INDICES.items()}
NOMS_COURTS = {code: i.court for code, i in indices.INDICES.items()}
ICONE_PAGE = Path(__file__).resolve().parent / "assets" / "favicon.png"
PIED_DE_PAGE = "Données de marché : Yahoo Finance. Taux sans risque : BCE. Outil pédagogique réalisé dans le cadre du Master G2C, qui ne constitue pas un conseil en investissement."

# ----------------------------------------------------------------------
# Langue, thème, configuration de la page (doit être la première commande Streamlit), feuille de style
# ----------------------------------------------------------------------
if "theme_a_appliquer" in st.session_state:                  # préférence retrouvée à la connexion
    st.session_state["theme"] = st.session_state.pop("theme_a_appliquer")
langues.definir(st.session_state.setdefault("langue", "fr"))
theme.definir(st.session_state.setdefault("theme", "nuit"))
st.set_page_config(page_title=t("Suivi de portefeuille") + " · Master G2C", page_icon=str(ICONE_PAGE) if ICONE_PAGE.exists() else None, layout="wide")


@st.cache_resource
def feuille_de_style():
    """Lue une seule fois par lancement (et non à chaque clic)."""
    return f"<style>{Path('assets/style.css').read_text(encoding='utf-8')}</style>"


html(feuille_de_style())
if not theme.nuit():
    html(theme.CSS_CLAIR)                                    # thème de base : nuit (.streamlit/config.toml)
vues_manuel.bulle()                                          # bulle d'aide, en bas à droite de toutes les pages


# ----------------------------------------------------------------------
# Calculs gardés en mémoire
# ----------------------------------------------------------------------
@st.cache_data(show_spinner=False, ttl=3600)
def importer_auto(brut):
    """Import automatique d'un fichier envoyé (fait une seule fois par fichier)."""
    return import_fichier.importer_automatiquement(brut)


@st.cache_data(show_spinner=False, max_entries=10)
def fichier_excel(cle, _res, langue, profil):
    """Classeur Excel du portefeuille (src/export_excel.py), refait si le portefeuille, la langue ou le profil changent."""
    from src.langues import td
    return export_excel.classeur(_res, t, constats=vues_diversification.constats_du_portefeuille(_res, cle), td=td)


@st.cache_data(show_spinner=False)
def produire_rapport(contenu_csv, indice, taux_sans_risque, niveau_var, nom_indice):
    """Le rapport PDF en mémoire (octets), en français quelle que soit la langue du tableau de bord."""
    from src.extensions import calculer_extensions
    from src.optimisation import optimiser_portefeuille
    from src.rapport import generer_rapport                  # nécessite reportlab
    from src.simulation import parametres_historiques, simuler
    res = module_analyse.analyse_memorisee(contenu_csv, indice, taux_sans_risque, niveau_var)
    try:
        opti = optimiser_portefeuille(res["prix_hist"], res["positions"], taux_sans_risque, config.POIDS_MAX)
    except Exception:
        opti = None                                          # ex. trop peu de titres pour le poids maximal
    rendements = res["indicateurs"]["rendements"]
    mu, sigma = parametres_historiques(rendements)
    if len(rendements.dropna()) < 20 or mu != mu or sigma != sigma:
        mu, sigma = 0.06, 0.15                               # portefeuille récent : hypothèses par défaut (comme la page Projection)
    sim = simuler(res["resume"]["valeur_actuelle"], mu, sigma, annees=config.HORIZON_PROJECTION, versement_mensuel=config.VERSEMENT_MENSUEL,
                  nb_simulations=config.NB_SIMULATIONS, methode=config.METHODE_SIMULATION, rendements_historiques=rendements,
                  date_depart=res["historique"].index[-1])
    tampon = io.BytesIO()
    generer_rapport(res, tampon, nom_indice, taux_sans_risque, niveau_var, opti=opti, sim=sim, extensions=calculer_extensions(res, taux_sans_risque))
    return tampon.getvalue()


# ======================================================================
# BARRE LATÉRALE : portefeuille, menu, compte et réglages
# ======================================================================
def _changer(cle, valeur):
    """Langue ou thème : gardé pour la session, et le thème dans le compte."""
    st.session_state[cle] = valeur
    if cle == "langue" and "portefeuille_choisi" in st.session_state:
        st.session_state["portefeuille_choisi"] = st.session_state["portefeuille_choisi"]      # le nom affiché dans la liste est réécrit
    if cle == "theme" and st.session_state.get("session_compte") is not None:
        try:
            st.session_state["session_compte"].definir_preference("theme", valeur)
        except Exception:
            pass                                             # préférence non enregistrée : sans gravité


with st.sidebar:
    html(ui.marque("Portfolio Tracker", "Master G2C"))
    zone_portefeuille, zone_menu, zone_compte, zone_reglages = (st.container(key=f"zone_{x}") for x in ("portefeuille", "menu", "compte", "reglages"))
    with zone_compte:
        session_compte = vues_compte.barre_laterale()        # espace personnel chiffré
    page_hors_menu = bool(st.session_state.get("ajout_operations") or (session_compte is not None and st.session_state.get("page_compte")))
    page = navigation.page_courante()
    with zone_menu:
        navigation.menu(page, ailleurs=page_hors_menu)

    with zone_portefeuille:
        html(ui.style_depot(t("Importer un relevé"), t("ou glisser ici : PDF, CSV, Excel, photo"), t("Parcourir")))
        # Les portefeuilles personnels (chiffrés) de l'utilisateur connecté, puis ceux du projet
        mes_portefeuilles = session_compte.lister() if session_compte else []
        personnels = [("perso", p["id"], p["nom"] + (f" ({t(p['enveloppe'])})" if p.get("enveloppe") else "")) for p in mes_portefeuilles]
        if len(personnels) >= 2:                             # vue « Tous mes comptes » : src/consolidation.py
            personnels = personnels + [("tous", "tous", t("Tous mes comptes ({n})", n=len(personnels)))]
        choix = personnels + FICHIERS_DISPONIBLES
        fichier_choisi = st.selectbox(
            t("Portefeuille"), choix, label_visibility="collapsed", key="portefeuille_choisi" if not personnels else None,
            format_func=lambda f: f[2] if isinstance(f, tuple) else t(NOMS_PORTEFEUILLES[f.name]) if f.name in NOMS_PORTEFEUILLES else f.name) if choix else None
        # Pour Streamlit, un champ dont le texte change est un autre champ : tant qu'un fichier est là, son texte reste dans la
        # langue du départ (il est masqué, seuls les lecteurs d'écran le lisent). Sinon, passer en anglais effacerait le fichier.
        if not st.session_state.get("fichiers_envoyes"):
            st.session_state["texte_envoi"] = t("Envoyer un fichier (CSV, Excel, PDF ou image)")
        fichiers_envoyes = st.file_uploader(st.session_state["texte_envoi"], type=["csv", "xlsx", "pdf"] + images.EXTENSIONS, accept_multiple_files=True,
                                            label_visibility="collapsed", key="fichiers_envoyes") or []
        # fichiers dont la lecture est annulée, et relevés d'espèces déjà ajoutés au portefeuille choisi : mis de côté
        annules = [f for f in fichiers_envoyes if vues_pdf.est_annule(f.getvalue())]
        ajoutes = [f for f in fichiers_envoyes if f not in annules and hashlib.md5(f.getvalue()).hexdigest()[:12] in st.session_state.get("imports_ajoutes", set())]
        fichiers_envoyes = [f for f in fichiers_envoyes if f not in annules and f not in ajoutes]
        if ajoutes:
            st.caption(t("Déjà dans le portefeuille (mis de côté) : {noms}. Vous pouvez les retirer de la zone d'envoi.", noms=", ".join(f.name for f in ajoutes)))
        for f in annules:
            colonne_texte, colonne_bouton = st.columns([3, 2], vertical_alignment="center")
            colonne_texte.caption(t("Lecture annulée : {nom}", nom=f.name))
            if colonne_bouton.button(t("Reprendre"), key=f"reprendre_{f.name}", type="tertiary", help=t("Relire ce fichier")):
                vues_pdf.reprendre(f.getvalue())
                st.rerun()
        fichier_envoye = fichiers_envoyes[0] if len(fichiers_envoyes) == 1 else None
        lot_envoye = fichiers_envoyes if len(fichiers_envoyes) > 1 else None
        zone_enregistrement = st.container()                 # « Enregistrer dans mon espace », une fois le fichier lu
        if fichiers_envoyes and session_compte is None:
            zone_enregistrement.caption(t("Pour garder ce fichier, connectez-vous (« Se connecter », en bas de la barre latérale)."))
        zone_operations = st.container(key="liens_donnees")  # « Ajouter des opérations », une fois le portefeuille lu

    with zone_reglages:
        with st.container(key="rangee_reglages", horizontal=True, vertical_alignment="center"):
            with st.popover(t("Réglages"), icon=":material/settings:"):
                mode = vues_bienvenue.choisir_mode(session_compte)
                st.session_state.setdefault("indice_reference", config.INDICE_REFERENCE if config.INDICE_REFERENCE in INDICES else next(iter(INDICES)))
                st.session_state.setdefault("taux_sans_risque_pct", config.TAUX_SANS_RISQUE * 100)
                code_indice = st.selectbox(
                    t("Indice de référence"), options=list(INDICES), key="indice_reference",
                    format_func=lambda code: f"{t(INDICES[code])} ({t(indices.indice(code).famille).lower()})",
                    help=t("Actions, obligations, monétaire, ou indice mixte actions / obligations recalculé chaque mois"))
                taux_sans_risque = st.number_input(
                    t("Taux sans risque (% par an)"), min_value=0.0, max_value=10.0, key="taux_sans_risque_pct",
                    step=0.25, format="%.2f", help=t("Taux de la facilité de dépôt de la BCE : 2,50 % depuis le 16/09/2026")) / 100
                st.download_button(t("Télécharger le modèle"), data=MODELE_CSV.encode("utf-8-sig"), file_name="modele_transactions.csv", mime="text/csv",
                                   type="tertiary", icon=":material/description:", key="modele_fichier", help=t("Fichier CSV vide avec les bonnes colonnes, à remplir"))
                if fichier_envoye is not None and st.button(t("Ouvrir l'assistant d'import"), type="tertiary", icon=":material/tune:",
                                                            help=t("Pour indiquer vous-même comment lire le fichier envoyé"), key="assistant_barre"):
                    st.session_state["assistant_force"] = hashlib.md5(vues_pdf.version_lisible(fichier_envoye.getvalue())).hexdigest()[:12]
                zone_details = st.container()                # fichier, période, cours : une fois l'analyse faite
            autre_langue = "en" if langues.langue() == "fr" else "fr"
            st.button(langues.LANGUES[autre_langue], key="bouton_langue", type="tertiary", on_click=_changer, args=("langue", autre_langue),
                      help=t("Afficher l'application en anglais") if autre_langue == "en" else t("Afficher l'application en français"))
            st.button("", icon=":material/light_mode:" if theme.nuit() else ":material/dark_mode:", key="bouton_theme", type="tertiary",
                      on_click=_changer, args=("theme", "clair" if theme.nuit() else "nuit"), help=t("Passer en mode clair") if theme.nuit() else t("Passer en mode nuit"))
        vues_signalement.bouton(fichier_envoye.getvalue() if fichier_envoye is not None else None,
                                fichier_envoye.name if fichier_envoye is not None else None, cle="barre", dans_barre=True)
        st.caption(t("Version {version}", version=VERSION))

niveau_var = vues_risque.niveau_var()                        # réglé sur la page « Risque » ; vaut aussi pour le rapport PDF
navigation.menu_telephone(page)

# Pages qui n'ont pas besoin d'un portefeuille analysé
if st.session_state.get("ajout_operations"):
    vues_mouvements.page(session_compte, importer_auto)
    st.stop()
with zone_operations:
    if page.cle == "manuel" or session_compte is not None and st.session_state.get("page_compte"):     # même bouton que sur les autres pages : le menu ne bouge pas
        st.button(t("Ajouter des opérations"), type="tertiary", icon=":material/playlist_add:", key="bouton_ajout_manuel", width="stretch",
                  on_click=lambda: (navigation.aller("ensemble"), st.session_state.update(ajout_demande=True)))
if session_compte is not None and st.session_state.get("page_compte"):
    vues_compte.page_compte(session_compte, importer_auto)
    st.stop()
if page.cle == "manuel":
    html(ui.entete(t(page.titre), t(page.resume)))
    vues_manuel.afficher()
    html(ui.pied_de_page(t(PIED_DE_PAGE)))
    st.stop()

# Premier lancement : carte « Bienvenue » ; portefeuille d'exemple : bandeau (src/vues_bienvenue.py)
if page.cle == "ensemble":
    vues_bienvenue.afficher(session_compte, isinstance(fichier_choisi, Path), fichiers_envoyes, MODELE_CSV)


def analyser(contenu_csv):
    """L'analyse complète, gardée une heure en mémoire (src/analyse.py) ; une barre de progression pendant le premier calcul."""
    barre = st.empty()
    module_analyse.suivre_avancement(lambda part, texte: barre.progress(min(max(part, 0.0), 1.0), text=t(texte) + "…"))
    try:
        return module_analyse.analyse_memorisee(contenu_csv, code_indice, taux_sans_risque, niveau_var)
    finally:
        module_analyse.suivre_avancement(None)
        barre.empty()


# ======================================================================
# CHARGEMENT DES DONNÉES
# ======================================================================
comptes_reunis = None                    # vue « Tous mes comptes » : [(nom, type de compte, contenu)]
if lot_envoye:
    # Plusieurs fichiers : chacun est lu, puis leurs opérations sont réunies (src/vues_pdf.py)
    lot = vues_pdf.lot_de_fichiers(lot_envoye, importer_auto)
    if lot is None:
        st.stop()
    contenu, nom_fichier, resume_import = lot
    with zone_enregistrement:
        html(ui.note(vues_import.texte_resume(resume_import)))
elif fichier_envoye is not None:
    # Fichier envoyé : lu directement s'il est reconnu (format du projet, ou proche),
    # sinon l'assistant d'import s'affiche (src/vues_import.py).
    brut = vues_pdf.version_lisible(fichier_envoye.getvalue())      # PDF déchiffré si mot de passe donné
    nom_fichier = fichier_envoye.name
    cle_import = hashlib.md5(brut).hexdigest()[:12]
    if not brut:
        st.error(t("{nom} est vide : enregistrez-le de nouveau depuis le site de votre courtier, puis envoyez-le.", nom=nom_fichier))
        vues_pdf.bouton_annuler(brut, "fichier_vide")
        st.stop()
    if import_fichier.est_protege(brut):
        vues_pdf.demander_mot_de_passe(brut, nom_fichier, cle_import)
        st.stop()
    imports = st.session_state.setdefault("imports", {})
    assistant_demande = st.session_state.get("assistant_force") == cle_import
    erreur_directe = None
    if cle_import not in imports and not assistant_demande:
        # Détection automatique : colonnes (noms, contenu, cohérence des chiffres), codes ISIN,
        # dates, devises vérifiées avec les vrais cours (src/import_fichier.py)
        attente, valeurs = import_fichier.message_attente(brut)
        with st.spinner(t(attente, **valeurs)):
            auto = importer_auto(brut)
        if auto["sur"]:
            imports[cle_import] = import_fichier.en_csv(auto["transactions"])
            st.session_state.setdefault("resumes_import", {})[cle_import] = auto["resume"]
            if auto["resume"].get("lus"):                 # montré en haut de la Vue d'ensemble, avec la preuve de chaque lecture
                st.session_state["lecture_a_montrer"] = {"cle": cle_import, "nom": nom_fichier, "lus": auto["resume"]["lus"],
                                                          "especes": auto["resume"].get("especes_lues")}
                if page.cle != "ensemble":
                    navigation.aller("ensemble")
                    st.rerun()
        else:
            erreur_directe = auto["raison"]
            if auto.get("titres") and import_fichier.nature_fichier(brut) != "pdf":            # tout est compris, sauf quelques titres
                tete, droite = st.columns([5, 1], vertical_alignment="top")
                with tete:
                    html(ui.entete(t("Importer un relevé")))
                vues_pdf.bouton_annuler(brut, cle_import, droite)
                vues_titres.preciser(auto, brut, nom_fichier, importer_auto, cle_import)
                if st.button(t("Ouvrir l'assistant d'import"), icon=":material/tune:", type="tertiary", key="assistant_titres"):
                    st.session_state["assistant_force"] = cle_import
                    st.rerun()
                st.stop()
    if cle_import not in imports and not assistant_demande and import_fichier.nature_fichier(brut) == "pdf" \
            and vues_pdf.formulaire_utile(brut):
        # PDF dont aucune opération n'a été lue : formulaire pré-rempli (src/vues_pdf.py)
        operations_pdf = st.session_state.setdefault("operations_pdf", {}).setdefault(cle_import, [])
        if operations_pdf:
            html(ui.note(t("{n} opération(s) prête(s) pour ce fichier.", n=len(operations_pdf))))
            if st.button(t("Analyser ces opérations"), type="primary", key="analyser_pdf"):
                imports[cle_import] = import_fichier.en_csv(pd.DataFrame(operations_pdf))
                st.rerun()
        relues = vues_pdf.relire(brut, nom_fichier, cle_import, raison=erreur_directe)
        if relues is not None:
            if len(relues) > 1:                       # relevé entier relu : analysé tout de suite
                imports[cle_import] = import_fichier.en_csv(pd.DataFrame(operations_pdf + relues))
            else:
                operations_pdf.extend(relues)
            st.rerun()
        st.stop()
    if assistant_demande or cle_import not in imports:
        vues_import.afficher(brut, nom_fichier, cle_import, erreur_directe)
        st.stop()
    contenu = imports[cle_import]
    resume_import = st.session_state.get("resumes_import", {}).get(cle_import)
    if resume_import:
        with zone_enregistrement:
            html(ui.note(vues_import.texte_resume(resume_import)))
elif isinstance(fichier_choisi, tuple) and fichier_choisi[0] == "tous":       # tous les comptes réunis
    comptes_reunis = [(p["nom"], p.get("enveloppe"), session_compte.lire(p["id"])) for p in mes_portefeuilles]
    contenu = consolidation.reunir([c for _, _, c in comptes_reunis])
    nom_fichier = fichier_choisi[2]
elif isinstance(fichier_choisi, tuple):                       # portefeuille personnel (déchiffré en mémoire)
    contenu = session_compte.lire(fichier_choisi[1])
    nom_fichier = fichier_choisi[2]
elif fichier_choisi is not None:
    contenu = fichier_choisi.read_bytes()
    nom_fichier = fichier_choisi.name
else:
    st.error(t("Aucun fichier de transactions : envoyez un fichier CSV depuis la barre latérale."))
    st.stop()

# Documents qui ne contiennent QUE des versements, retraits ou frais (relevés d'espèces sans ordre) :
# pas de portefeuille de titres à analyser ; on propose de les ajouter au portefeuille choisi
if fichiers_envoyes and vues_mouvements.seulement_especes(contenu):
    vues_mouvements.especes_seules(contenu, fichiers_envoyes, fichier_choisi, session_compte,
                                   st.session_state.get("fusion_session"))
    st.stop()
if st.session_state.get("especes_ajoutees"):
    st.success(st.session_state.pop("especes_ajoutees"))

# Opérations ajoutées pendant cette session à un portefeuille d'exemple ou à un fichier envoyé
# (sans compte : rien n'est enregistré, le fichier mis à jour est proposé au téléchargement)
origine = hashlib.md5(contenu).hexdigest()[:12]
fusion_session = st.session_state.get("fusion_session")
mis_a_jour = bool(fusion_session and fusion_session["origine"] == origine)
nom_base = Path(str(nom_fichier)).stem          # nom du fichier d'origine (sans « (mis à jour) »)
if mis_a_jour:
    contenu = fusion_session["contenu"]
    nom_fichier = t("{nom} (mis à jour)", nom=Path(nom_fichier).stem)
# Portefeuille modifiable : espace personnel (enregistré, chiffré) ou session (fichier envoyé, exemple) ;
# la vue « Tous mes comptes » est en lecture seule (on modifie chaque compte séparément)
lecture_seule = comptes_reunis is not None and not fichiers_envoyes
if lecture_seule:
    cible_portefeuille = {"type": "consolide", "origine": origine, "nom": nom_base}
elif isinstance(fichier_choisi, tuple) and not fichiers_envoyes and session_compte is not None:
    cible_portefeuille = {"type": "perso", "id": fichier_choisi[1], "nom": fichier_choisi[2],
                          "enveloppe": session_compte.enveloppe(fichier_choisi[1])}
else:
    cible_portefeuille = {"type": "session", "origine": origine, "nom": nom_base}
with zone_operations:
    demande = st.session_state.pop("ajout_demande", False)   # demandé depuis le manuel
    if st.button(t("Ajouter des opérations"), type="tertiary", icon=":material/playlist_add:", key="bouton_ajout_operations", width="stretch", disabled=lecture_seule,
                 help=t("Choisissez d'abord un seul compte dans la liste") if lecture_seule else t("Mettre à jour ce portefeuille avec de nouveaux mouvements : avis d'opéré PDF, export "
                                                                                                   "Excel / CSV ou saisie manuelle")) or demande and not lecture_seule:
        if isinstance(fichier_choisi, tuple) and not fichiers_envoyes and session_compte is not None:
            cible = {"type": "perso", "id": fichier_choisi[1], "nom": fichier_choisi[2], "contenu": contenu}
        else:
            cible = {"type": "session", "origine": origine, "nom": nom_base, "contenu": contenu}
        vues_mouvements.ouvrir(cible)
        st.rerun()
    if mis_a_jour:
        st.download_button(t("Télécharger le fichier mis à jour"), data=contenu, type="tertiary",
                           icon=":material/download:",
                           file_name=f"{Path(str(fusion_session['nom'])).stem}_mis_a_jour.csv", mime="text/csv",
                           key="telecharger_fusion")

# Portefeuille dont des titres sont écrits par leur code ISIN : le FICHIER est corrigé une fois pour toutes
# (ticker Yahoo et vrai nom), pas seulement l'affichage
if not lecture_seule:
    vues_transactions.reparer_isin(contenu, cible_portefeuille, session_compte)

try:
    res = analyser(contenu)
    if comptes_reunis is not None:
        # espèces : somme des soldes calculés compte par compte (src/consolidation.py)
        par_compte = [(nom, env, analyser(c)["resume"]) for nom, env, c in comptes_reunis]
        res = dict(res, resume=consolidation.appliquer_especes(
            res["resume"], consolidation.especes_totales([r for _, _, r in par_compte])))
except Exception as erreur:  # message clair plutôt qu'un plantage
    st.error(t("Impossible d'analyser le portefeuille : {erreur}", erreur=erreur))
    vues_signalement.noter_erreur("analyse", erreur)
    vues_signalement.bouton(fichier_envoye.getvalue() if fichier_envoye is not None else None,
                            fichier_envoye.name if fichier_envoye is not None else None, cle="erreur_analyse")
    if fichier_envoye is not None:
        vues_pdf.bouton_annuler(vues_pdf.version_lisible(fichier_envoye.getvalue()), "erreur_analyse")
    if fichier_envoye is not None and st.button(t("Ouvrir l'assistant d'import"), icon=":material/tune:",
                                                key="assistant_erreur"):
        st.session_state["assistant_force"] = cle_import
        st.rerun()
    st.stop()

if fichiers_envoyes and session_compte is not None:          # enregistrer le ou les fichiers lus dans son espace
    with zone_enregistrement:
        vues_compte.bouton_enregistrer(session_compte, contenu, Path(nom_fichier).stem)

st.session_state["devises_taux"] = (res.get("devises", {}), res.get("taux_actuels", {}))      # pour le contrôle du solde des espèces
vues_manuel.memoriser_chiffres(res)                          # chiffres du portefeuille repris dans les fiches du manuel

# ======================================================================
# LA PAGE CHOISIE
# ======================================================================
resume, histo = res["resume"], res["historique"]
c = SimpleNamespace(                                         # tout ce dont une page a besoin
    res=res, resume=resume, positions=res["positions"], histo=histo, ind=res["indicateurs"], av=res["avances"], prix_hist=res["prix_hist"],
    transparence=expositions.transparence(res["positions"]), contenu=contenu, cible=cible_portefeuille, session=session_compte, mode=mode,
    lecture_seule=lecture_seule, en_direct="direct" in res["source_cours"].lower(), comptes=par_compte if comptes_reunis is not None else None,
    cle=(hash(contenu), code_indice, taux_sans_risque, niveau_var), cle_fichier=cle_import if fichier_envoye is not None else None,
    code_indice=code_indice, nom_indice=t(INDICES[code_indice]), nom_court=NOMS_COURTS[code_indice], taux=taux_sans_risque, niveau_var=niveau_var)
debut, fin = langues.date(histo.index[0]), langues.date(histo.index[-1])
VUES = {
    "ensemble": vues_ensemble.afficher, "positions": vues_positions.afficher, "performance": vues_performance.afficher, "risque": vues_risque.afficher,
    "diversification": vues_diversification.afficher, "optimisation": vues_optimisation.afficher, "projection": vues_projection.afficher,
    "analyses": vues_analyses.afficher, "transactions": lambda c: vues_transactions.afficher(c.res, c.contenu, c.cible, c.session),
    "actualites": lambda c: vues_actualites.afficher(c.res, c.cible, c.session, c.mode),
    "allocation": lambda c: vues_allocation.afficher(c.res, c.contenu, c.cible, c.session, analyser, profil=vues_diversification.profil_choisi()),
}

with zone_details:                                           # dans « Réglages » : ce qui est analysé
    cours = t("Sources de secours : {sources}", sources=res["source_cours"].split("(")[1].split(")")[0]) if c.en_direct and "secours" in res["source_cours"].lower() \
        else t("Yahoo Finance (en direct)") if c.en_direct else t("Cache local du {date} (Yahoo Finance injoignable)", date=langues.date(res["date_cours"])) \
        if res.get("date_cours") is not None else t("Cache local (Yahoo Finance injoignable)")
    html(ui.infos([(t("Fichier"), nom_fichier), (t("Période"), f"{debut} → {fin}"), (t("Opérations"), str(len(res["transactions"]) + len(res.get("especes", [])))), (t("Cours"), cours)],
                  replie=(t("Taux de change ({n})", n=len(res["taux_actuels"])), [(t("1 € en {devise}", devise=d), nombre(x, 4)) for d, x in res["taux_actuels"].items()])))


def _exporter():
    """Menu « Exporter » : rapport PDF (préparé à la demande), classeur Excel, opérations."""
    cle_rapport = c.cle
    if st.session_state.get("rapport", (None,))[0] == cle_rapport:      # le rapport correspond aux réglages actuels
        st.download_button(t("Télécharger le rapport PDF"), data=st.session_state["rapport"][1], icon=":material/download:", type="primary",
                           file_name=f"rapport_portefeuille_{histo.index[-1]:%Y%m%d}.pdf", mime="application/pdf", key="telecharger_rapport", width="stretch")
    elif st.button(t("Créer le rapport PDF"), key="preparer_rapport", icon=":material/picture_as_pdf:", width="stretch",
                   help=t("Prépare le rapport complet (rédigé en français), puis propose de le télécharger.")):
        try:
            with st.spinner(t("Génération du rapport...")):
                st.session_state["rapport"] = (cle_rapport, produire_rapport(contenu, code_indice, taux_sans_risque, niveau_var, INDICES[code_indice]))
            st.rerun()
        except ImportError:
            st.error(t("Installer reportlab : python -m pip install reportlab"))
    langue, profil = langues.langue(), vues_diversification.profil_choisi()

    def excel():
        langues.definir(langue)                              # préparé au clic, dans un autre fil d'exécution
        return fichier_excel(c.cle, res, langue, profil)
    try:
        au_clic = tuple(int(x) for x in st.__version__.split(".")[:2]) >= (1, 52)       # avant : le fichier devait être prêt d'avance
        st.download_button(t("Exporter en Excel"), data=excel if au_clic else excel(), icon=":material/table_view:",
                           file_name=f"portefeuille_{histo.index[-1]:%Y%m%d}.xlsx", key="telecharger_excel", width="stretch",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                           help=t("Positions, performance mensuelle, transactions, dividendes et diagnostic"))
    except Exception:
        pass                                                 # openpyxl absent : le reste de la page s'affiche
    st.download_button(t("Mes opérations (CSV)"), data=contenu, icon=":material/receipt_long:", file_name=f"{nom_base}.csv", mime="text/csv", key="telecharger_operations",
                       width="stretch", help=t("Le fichier de votre portefeuille, au format du logiciel : à garder ou à rouvrir plus tard"))


with st.container(key="barre_entete"):
    avec_action = page.cle == "transactions" and not lecture_seule
    gauche, droite = st.columns([1, 1] if avec_action else [2.6, 1], vertical_alignment="top", gap="medium")
    ensemble = page.cle == "ensemble"
    titre = t("Tous mes comptes") if comptes_reunis is not None and ensemble else t(page.titre)
    gain = resume["gain_total"]
    chiffres = [] if ensemble else [(euros(resume["valeur_actuelle"]), ""),
                                    (euros(gain, signe=True) + (f" ({pct(resume['rendement_reel'], decimales=1)})" if resume.get("rendement_reel") is not None else ""), tendance(gain))]
    seance = gain_reel.seance(histo, resume["valeur_actuelle"]) if ensemble else None
    with gauche:
        html(ui.entete(titre, t(page.resume) if page.resume else "",
                       ([(t("Dernière séance"), f"{euros(seance[0], signe=True)} ({pct(seance[1])})", tendance(round(seance[0])))] if seance else [])
                       + [t("Du {debut} au {fin}", debut=debut, fin=fin)] if ensemble else [],
                       ui.etat_des_cours(res["source_cours"], res.get("date_cours")) if ensemble else None, chiffres))
    with droite, st.container(key="boutons_actions", horizontal=True):
        if avec_action:
            vues_transactions.bouton_modifier()
        with st.popover(t("Exporter"), icon=":material/download:"):
            _exporter()
        if st.button("", key="actualiser_cours", icon=":material/refresh:", help=t("Actualiser les cours (Internet nécessaire)")):
            st.cache_data.clear()                            # on oublie les résultats en mémoire...
            module_analyse.oublier_resultats()
            st.rerun()                                       # ... et on relance la page

with st.container(key=f"page_{page.cle}"):                   # une clé par page : l'apparition est rejouée à chaque changement
    VUES[page.cle](c)
html(ui.pied_de_page(t(PIED_DE_PAGE)))
