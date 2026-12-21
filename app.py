"""
app.py — Le tableau de bord web du projet (Streamlit).

Lancement (depuis le dossier portfolio_tracker) :
    python -m streamlit run app.py

Une page s'ouvre dans ton navigateur (adresse http://localhost:8501).
Pour arrêter : Ctrl + C dans le terminal.

Organisation :
    - les CALCULS sont dans src/ (analyse.py, optimisation.py...) ;
    - les GRAPHIQUES sont dans src/graphiques_interactifs.py ;
    - l'APPARENCE est dans assets/style.css, .streamlit/config.toml et
      src/interface.py (cartes, bandeau, pastilles) ;
    - les TRADUCTIONS (français / anglais) sont dans src/langues.py et
      src/traductions.py : chaque texte affiché passe par t("texte en français") ;
    - ce fichier se contente d'ASSEMBLER la page.

Comment fonctionne Streamlit ?
    Le fichier est exécuté de haut en bas à chaque interaction (clic,
    changement de réglage...). Chaque st.quelquechose() ajoute un élément
    à la page.
"""

import hashlib
from html import escape
import io
from pathlib import Path

import pandas as pd
import streamlit as st

from src import config, images, langues, lecture, market_data, mouvements, theme
from src import graphiques_interactifs as gi
from src import interface as ui
from src import vues_ligne
from src import consolidation, export_excel, vues_actualites, vues_allocation, vues_bienvenue, vues_revenus
from src import analyse as module_analyse
from src import (expositions, fond_de_carte, import_fichier, indices, vues_compte, vues_conseil, vues_signalement,
                 vues_transactions,
                 vues_expositions, vues_gestion, vues_import, vues_manuel, vues_mouvements, vues_pdf)
from src.analyse import analyse_complete
from src.interface import euros, nombre, pct, tendance
from src.langues import t, td
from src import optimisation as opt
from src.optimisation import optimiser_portefeuille
from src.simulation import parametres_historiques, simuler

# Portefeuilles d'exemple du projet (le portefeuille « particulier » data/transactions.csv
# sert à main.py et aux tests ; il n'est proposé dans le tableau de bord que s'il est seul,
# pour ne pas être confondu avec les portefeuilles personnels de « Mon espace »)
FICHIER_PAR_DEFAUT = Path("data/transactions_diversifie.csv")
FICHIERS_DISPONIBLES = sorted(Path("data").glob("transactions*.csv"),
                              key=lambda f: (f != FICHIER_PAR_DEFAUT, f.name))
FICHIERS_DISPONIBLES = [f for f in FICHIERS_DISPONIBLES if "sauvegarde" not in f.name]
if len(FICHIERS_DISPONIBLES) > 1:
    FICHIERS_DISPONIBLES = [f for f in FICHIERS_DISPONIBLES if f.name != "transactions.csv"]
NOMS_PORTEFEUILLES = {"transactions.csv": "Portefeuille d'exemple",
                      "transactions_mondial.csv": "Portefeuille actions monde",
                      "transactions_diversifie.csv": "Portefeuille diversifié (multi-actifs)"}
FEUILLE_DE_STYLE = Path("assets/style.css")
# Modèle proposé au téléchargement pour préparer son propre fichier de transactions
MODELE_CSV = ("date,type,ticker,nom,quantite,prix,frais\n"
              "2024-01-15,ACHAT,CW8.PA,Amundi MSCI World,10,420.00,2.50\n"
              "2024-02-01,ACHAT,MC.PA,LVMH,3,780.00,2.00\n"
              "2024-05-22,DIVIDENDE,MC.PA,LVMH,0,39.00,0.00\n"
              "2024-09-18,VENTE,MC.PA,LVMH,1,700.00,2.00\n")

# Icône de l'onglet du navigateur : monogramme « PT » (assets/favicon.png)
ICONE_PAGE = str(Path(__file__).resolve().parent / "assets" / "favicon.png")
if not Path(ICONE_PAGE).exists():
    ICONE_PAGE = None

# Indices de référence proposés dans le menu (actions, obligations, monétaire, mixtes) : src/indices.py
INDICES = {code: i.nom for code, i in indices.INDICES.items()}
NOMS_COURTS = {code: i.court for code, i in indices.INDICES.items()}

# ----------------------------------------------------------------------
# Langue du visiteur (choisie plus bas avec le sélecteur FR | EN de la barre
# latérale, et mémorisée dans st.session_state)
# ----------------------------------------------------------------------
langues.definir(st.session_state.get("langue", "fr"))

# Mode clair / nuit : préférence retrouvée à la connexion (appliquée avant la création du sélecteur)
if "theme_a_appliquer" in st.session_state:
    st.session_state["theme"] = st.session_state.pop("theme_a_appliquer")
theme.definir(st.session_state.get("theme", "nuit"))

# ----------------------------------------------------------------------
# Configuration de la page (doit être la première commande Streamlit)
# ----------------------------------------------------------------------
st.set_page_config(page_title=t("Suivi de portefeuille") + " · Master G2C", page_icon=ICONE_PAGE, layout="wide")

PIED_DE_PAGE = t('Données de marché : Yahoo Finance. Taux sans risque : BCE. Outil pédagogique réalisé dans le cadre du Master G2C, qui ne constitue pas un conseil en investissement.')

# On charge la feuille de style (si elle est présente).
@st.cache_resource
def feuille_de_style():
    """Lue une seule fois par lancement (et non à chaque clic)."""
    return f"<style>{FEUILLE_DE_STYLE.read_text(encoding='utf-8')}</style>" if FEUILLE_DE_STYLE.exists() else ""


st.markdown(feuille_de_style(), unsafe_allow_html=True)
if not theme.nuit():
    st.markdown(theme.CSS_CLAIR, unsafe_allow_html=True)        # thème de base : nuit (.streamlit/config.toml)

# Bulle d'aide fixée en bas à droite, sur toutes les pages (src/vues_manuel.py)
vues_manuel.bulle()


def html(morceau):
    """Affiche un morceau de HTML produit par src/interface.py."""
    st.markdown(morceau, unsafe_allow_html=True)


def graphique(figure):
    """Affiche un graphique Plotly sur toute la largeur disponible."""
    st.plotly_chart(gi.theme_figure(figure), width="stretch", config=gi.CONFIG_PLOTLY)


# ----------------------------------------------------------------------
# Calculs (mis en cache)
# ----------------------------------------------------------------------
# L'analyse est gardée en mémoire une heure par src/analyse.py (analyse_memorisee) : tant que le fichier et
# les paramètres ne changent pas, elle n'est pas refaite et la page reste rapide. (Pas de @st.cache_data ici :
# Streamlit y interdit la barre de progression affichée pendant le calcul.)
# Les autres calculs (optimisation, rapport...) gardent @st.cache_data.
def charger(contenu_csv, indice, taux_sans_risque, niveau_var):
    return module_analyse.analyse_memorisee(contenu_csv, indice, taux_sans_risque, niveau_var)


@st.cache_data(show_spinner=False, ttl=86400)
def divisions_connues(tickers):
    """Divisions d'actions connues de Yahoo Finance (une fois par jour et par portefeuille)."""
    return market_data.divisions(list(tickers))


@st.cache_data(show_spinner=False, ttl=3600)
def importer_auto(brut):
    """Import automatique d'un fichier envoyé (mis en cache : fait une seule fois par fichier)."""
    return import_fichier.importer_automatiquement(brut)


@st.cache_data(show_spinner=False)
def optimiser(contenu_csv, indice, taux_sans_risque, niveau_var, poids_max):
    res = charger(contenu_csv, indice, taux_sans_risque, niveau_var)
    return optimiser_portefeuille(res["prix_hist"], res["positions"], taux_sans_risque, poids_max)


@st.cache_data(show_spinner=False)
def projeter(valeur, mu, sigma, annees, versement, methode, objectif, rendements, date_depart):
    return simuler(valeur, mu, sigma, annees=annees, versement_mensuel=versement,
                   nb_simulations=config.NB_SIMULATIONS, methode=methode,
                   rendements_historiques=rendements, objectif=objectif or None,
                   date_depart=date_depart)


@st.cache_data(show_spinner=False, max_entries=10)
def fichier_excel(cle, _res, langue, profil):
    """Classeur Excel du portefeuille (src/export_excel.py), refait seulement si le portefeuille, la langue ou
    le profil changent."""
    return export_excel.classeur(_res, t, constats=vues_expositions.constats_du_portefeuille(_res, cle), td=td)


@st.cache_data(show_spinner=False)
def produire_rapport(contenu_csv, indice, taux_sans_risque, niveau_var, nom_indice, taux_fiscaux=()):
    """Construit le rapport PDF en mémoire et renvoie son contenu (octets).
    Le rapport PDF reste en français, quelle que soit la langue du tableau de bord."""
    from src.rapport import generer_rapport      # nécessite reportlab
    res = charger(contenu_csv, indice, taux_sans_risque, niveau_var)
    try:
        opti = optimiser_portefeuille(res["prix_hist"], res["positions"], taux_sans_risque, config.POIDS_MAX)
    except Exception:
        opti = None                              # ex. trop peu de titres pour le poids maximal
    rendements = res["indicateurs"]["rendements"]
    mu, sigma = parametres_historiques(rendements)
    if len(rendements.dropna()) < 20 or mu != mu or sigma != sigma:
        mu, sigma = 0.06, 0.15                   # portefeuille récent : hypothèses par défaut (comme l'onglet)
    sim = simuler(res["resume"]["valeur_actuelle"], mu, sigma, annees=config.HORIZON_PROJECTION,
                  versement_mensuel=config.VERSEMENT_MENSUEL, nb_simulations=config.NB_SIMULATIONS,
                  methode=config.METHODE_SIMULATION, rendements_historiques=rendements,
                  date_depart=res["historique"].index[-1])
    from src.extensions import calculer_extensions   # fiscalité, stress tests... : réglages de src/config.py
    extensions = calculer_extensions(res, taux_sans_risque, taux_fiscaux=dict(taux_fiscaux))
    tampon = io.BytesIO()
    generer_rapport(res, tampon, nom_indice, taux_sans_risque, niveau_var, opti=opti, sim=sim,
                    extensions=extensions)
    return tampon.getvalue()


# ======================================================================
# BARRE LATÉRALE : les réglages
# ======================================================================
ESPACES = ["Analyse du portefeuille", "Conseil patrimonial", "Gestion d'actifs", "Manuel et aide"]


def _choix_langue():
    """Un clic sur la langue déjà choisie la désélectionnerait : on la garde."""
    if st.session_state.get("langue") is None:
        st.session_state["langue"] = st.session_state.get("langue_active", "fr")
    st.session_state["langue_active"] = st.session_state["langue"]


def _choix_theme():
    """Même garde-fou que pour la langue ; la préférence est gardée dans le compte."""
    if st.session_state.get("theme") is None:
        st.session_state["theme"] = st.session_state.get("theme_actif", "nuit")
    st.session_state["theme_actif"] = st.session_state["theme"]
    session = st.session_state.get("session_compte")
    if session is not None:
        try:
            session.definir_preference("theme", st.session_state["theme"])
        except Exception:
            pass                                        # préférence non enregistrée : sans gravité


# Icônes au trait du menu (refonte du 21/12/2026)
ICONES_ESPACES = {"Analyse du portefeuille": ":material/monitoring:", "Conseil patrimonial": ":material/shield:",
                  "Gestion d'actifs": ":material/donut_large:", "Manuel et aide": ":material/menu_book:"}
LEGENDES_ESPACES = {
    "Analyse du portefeuille": "Performance, risque, optimisation",
    "Conseil patrimonial": "Fiscalité, stress tests",
    "Gestion d'actifs": "Attribution, budget de risque, backtest",
    "Manuel et aide": "Mode d'emploi, formules, questions",
}


def _aller_espace(espace_choisi):
    """Un clic sur un espace de travail (même celui en cours) l'affiche et ferme les pages
    « Mon compte » et « Ajouter des opérations »."""
    st.session_state["espace_actif"] = espace_choisi
    st.session_state.pop("page_compte", None)
    st.session_state.pop("ajout_operations", None)


with st.sidebar:
    # Barre latérale (revue du 23/11/2026) : en-tête, compte, espaces, PORTEFEUILLE, AFFICHAGE, outils, détails
    html(ui.marque("Portfolio Tracker", "Master G2C"))
    html(ui.separateur())

    # Espace personnel (comptes chiffrés) : src/vues_compte.py
    session_compte = vues_compte.barre_laterale()
    html(ui.separateur())

    # Navigation : un bouton par espace (titre + légende grise). Un bouton réagit à chaque clic, même
    # sur l'espace en cours : c'est ce qui ferme les pages « Mon compte » et « Ajouter des opérations ».
    page_ouverte = bool(st.session_state.get("ajout_operations")
                        or (session_compte is not None and st.session_state.get("page_compte")))
    mode_courant = st.session_state.get("mode_affichage") or "expert"
    ESPACES_VISIBLES = ESPACES if mode_courant == "expert" else vues_bienvenue.ESPACES_ESSENTIELS
    espace = st.session_state.get("espace_actif", ESPACES[0])
    if espace not in ESPACES_VISIBLES:
        espace = st.session_state["espace_actif"] = ESPACES[0]
    html(ui.bloc_titre(t("Espace de travail"))
         + ui.style_menu([t(LEGENDES_ESPACES[e]) for e in ESPACES_VISIBLES],
                         None if page_ouverte else ESPACES_VISIBLES.index(espace)))
    for numero, nom_espace in enumerate(ESPACES_VISIBLES):
        st.button(t(nom_espace), key=f"menu_{ESPACES.index(nom_espace)}", type="tertiary", width="stretch",
                  icon=ICONES_ESPACES.get(nom_espace), on_click=_aller_espace, args=(nom_espace,))
    html(ui.separateur())

    html(ui.bloc_titre(t("Portefeuille")) + ui.style_depot(t("Importer un relevé"),
                                                           t("ou glisser ici · PDF, CSV, Excel, photo"),
                                                           t("Parcourir")))
    fichier_choisi = None
    # Les portefeuilles personnels (chiffrés) de l'utilisateur connecté, puis ceux du projet
    mes_portefeuilles = session_compte.lister() if session_compte else []
    personnels = [("perso", p["id"], p["nom"] + (f" ({t(p['enveloppe'])})" if p.get("enveloppe") else ""))
                  for p in mes_portefeuilles]
    if len(personnels) >= 2:                  # vue « Tous mes comptes » : src/consolidation.py
        personnels = personnels + [("tous", "tous", t("Tous mes comptes ({n})", n=len(personnels)))]
    choix = personnels + FICHIERS_DISPONIBLES
    if choix:
        fichier_choisi = st.selectbox(
            t("Portefeuille"), choix, label_visibility="collapsed",
            format_func=lambda f: (f[2] if f[0] == "tous" else t("Mon espace · {nom}", nom=f[2]))
            if isinstance(f, tuple) else
            (t("{nom} · exemple", nom=t(NOMS_PORTEFEUILLES[f.name])) if f.name in NOMS_PORTEFEUILLES
             else f.name),
        )
    fichiers_envoyes = st.file_uploader(
        t("Envoyer un fichier (CSV, Excel, PDF ou image)"), type=["csv", "xlsx", "pdf"] + images.EXTENSIONS,
        accept_multiple_files=True, label_visibility="collapsed",
        help=t("Colonnes : date, type (ACHAT, VENTE, DIVIDENDE), ticker (code Yahoo Finance), nom, "
               "quantite, prix, frais. CSV à virgules ou à points-virgules, fichier Excel, ou PDF "
               "(relevé d'opérations, avis d'opéré, relevé de portefeuille), ou photo / capture d'écran d'un avis "
               "(JPG, PNG). Plusieurs fichiers à la fois : "
               "leurs opérations sont réunies. Prioritaire sur le portefeuille choisi ci-dessus."),
    ) or []
    # fichiers dont l'utilisateur a annulé la lecture (« Annuler ») : mis de côté
    annules = [f for f in fichiers_envoyes if vues_pdf.est_annule(f.getvalue())]
    # relevés d'espèces déjà ajoutés au portefeuille choisi (src/vues_mouvements.especes_seules)
    ajoutes_set = st.session_state.get("imports_ajoutes", set())
    ajoutes = [f for f in fichiers_envoyes if f not in annules
               and hashlib.md5(f.getvalue()).hexdigest()[:12] in ajoutes_set]
    fichiers_envoyes = [f for f in fichiers_envoyes if f not in annules and f not in ajoutes]
    if ajoutes:
        st.caption(t("Déjà dans le portefeuille (mis de côté) : {noms}. Vous pouvez les retirer de la zone d'envoi.",
                     noms=", ".join(f.name for f in ajoutes)))
    for f in annules:
        colonne_texte, colonne_bouton = st.columns([3, 2], vertical_alignment="center")
        colonne_texte.caption(t("Lecture annulée : {nom}", nom=f.name))
        if colonne_bouton.button(t("Reprendre"), key=f"reprendre_{f.name}", type="tertiary",
                                 help=t("Relire ce fichier")):
            vues_pdf.reprendre(f.getvalue())
            st.rerun()
    fichier_envoye = fichiers_envoyes[0] if len(fichiers_envoyes) == 1 else None
    lot_envoye = fichiers_envoyes if len(fichiers_envoyes) > 1 else None
    # Emplacement réservé juste sous l'envoi : le bouton « Enregistrer dans mon espace »
    # y est affiché une fois le fichier lu (plus bas dans le script).
    zone_enregistrement = st.container()
    if fichiers_envoyes and session_compte is None:
        zone_enregistrement.caption(t("Pour garder ce fichier, connectez-vous (« Se connecter », en haut de la "
                                      "barre latérale)."))
    # Liens de la zone Données : une seule colonne, un lien par ligne, alignés à gauche avec une icône
    # (deux colonnes étroites faisaient passer les libellés sur deux lignes, qui se chevauchaient)
    liens = st.container(key="liens_donnees")
    zone_operations = liens.container()         # « Ajouter des opérations » (affiché une fois le portefeuille lu)
    html(ui.separateur())

    # AFFICHAGE : langue, clair / nuit, puis onglets Expert / Essentiel (src/vues_bienvenue.py)
    html(ui.bloc_titre(t("Affichage")))
    with st.container(key="reglages_affichage", horizontal=True):
        st.segmented_control("Langue / Language", list(langues.LANGUES), format_func=langues.LANGUES.get,
                             default="fr", key="langue", label_visibility="collapsed", on_change=_choix_langue)
        st.segmented_control(t("Affichage"), list(theme.THEMES), format_func=lambda c: t(theme.THEMES[c]),
                             default="nuit", key="theme", label_visibility="collapsed", on_change=_choix_theme)
    mode = vues_bienvenue.choisir_mode(session_compte)
    html(ui.separateur())

    # Outils : modèle de fichier, assistant d'import et paramètres d'analyse, regroupés dans un menu
    indice_choisi = st.session_state.get("indice_reference", config.INDICE_REFERENCE)
    resume_parametres = " · ".join([
        t(NOMS_COURTS.get(indice_choisi, "")) or t(INDICES.get(indice_choisi, "")),
        pct(st.session_state.get("taux_sans_risque_pct", config.TAUX_SANS_RISQUE * 100) / 100, signe=False),
    ])
    with st.popover(t("Outils et paramètres"), icon=":material/settings:", width="stretch"):
        st.download_button(t("Télécharger le modèle"), data=MODELE_CSV.encode("utf-8-sig"),
                           file_name="modele_transactions.csv", mime="text/csv", type="tertiary",
                           icon=":material/description:", key="modele_fichier",
                           help=t("Fichier CSV vide avec les bonnes colonnes, à remplir"))
        if fichier_envoye is not None and st.button(t("Ouvrir l'assistant d'import"), type="tertiary",
                                                    icon=":material/tune:",
                                                    help=t("Pour indiquer vous-même comment lire le fichier envoyé"),
                                                    key="assistant_barre"):
            st.session_state["assistant_force"] = hashlib.md5(
                vues_pdf.version_lisible(fichier_envoye.getvalue())).hexdigest()[:12]
        st.divider()
        code_indice = st.selectbox(
            t("Indice de référence"), options=list(INDICES), key="indice_reference",
            index=list(INDICES).index(config.INDICE_REFERENCE) if config.INDICE_REFERENCE in INDICES else 0,
            format_func=lambda code: f"{t(indices.indice(code).famille)} · {t(INDICES[code])}",
            help=t("Actions, obligations, monétaire, ou indice mixte actions / obligations recalculé chaque mois"),
        )
        taux_sans_risque = st.number_input(
            t("Taux sans risque (% par an)"), min_value=0.0, max_value=10.0, key="taux_sans_risque_pct",
            value=config.TAUX_SANS_RISQUE * 100, step=0.25, format="%.2f",
            help=t("Taux de la facilité de dépôt de la BCE : 2,50 % depuis le 16/09/2026"),
        ) / 100
    html(ui.sous_ligne(t("{indice} · taux sans risque {taux}", indice=resume_parametres.split(" · ")[0],
                         taux=resume_parametres.split(" · ")[-1])))

# Niveau de confiance de la VaR : il ne sert que dans l'onglet « Risque » (et le rapport PDF), c'est
# donc là qu'il se règle ; la valeur est gardée pour la session (clé « niveau_var_choisi »).
NIVEAUX_VAR = [0.90, 0.95, 0.99]
niveau_var = st.session_state.get("niveau_var_choisi", config.NIVEAU_CONFIANCE_VAR)


def _choix_niveau_var():
    """Un clic sur le niveau déjà choisi le désélectionnerait : on le garde."""
    choix = st.session_state.get("choix_niveau_var")
    if choix is None:
        st.session_state["choix_niveau_var"] = st.session_state.get("niveau_var_choisi", config.NIVEAU_CONFIANCE_VAR)
    else:
        st.session_state["niveau_var_choisi"] = choix


# Page « Ajouter des opérations » (nouveaux mouvements d'un portefeuille) : src/vues_mouvements.py
if st.session_state.get("ajout_operations"):
    vues_mouvements.page(session_compte, importer_auto)
    st.stop()

# Page « Mon compte » (gestion des portefeuilles, mot de passe, suppression)
if session_compte is not None and st.session_state.get("page_compte"):
    vues_compte.page_compte(session_compte, importer_auto)
    st.stop()

# Espace « Manuel et aide » : accessible même si aucun portefeuille n'est chargé (src/vues_manuel.py)
if espace == "Manuel et aide":
    vues_manuel.afficher()
    html(ui.pied_de_page(PIED_DE_PAGE))
    st.stop()

# Premier lancement : carte « Bienvenue » ; portefeuille d'exemple : bandeau (src/vues_bienvenue.py)
vues_bienvenue.afficher(session_compte, isinstance(fichier_choisi, Path), fichiers_envoyes, MODELE_CSV)


def analyser_avec_avancement(contenu_csv):
    """charger(), avec une barre de progression quand le calcul n'est pas déjà en mémoire."""
    barre = st.empty()

    def avancer(part, texte):
        barre.progress(min(max(part, 0.0), 1.0), text=t(texte) + "…")

    module_analyse.suivre_avancement(avancer)
    try:                     # (la barre n'apparaît que si l'analyse n'est pas déjà en mémoire)
        return charger(contenu_csv, code_indice, taux_sans_risque, niveau_var)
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
    with st.sidebar:
        html(ui.note(vues_import.texte_resume(resume_import)))
elif fichier_envoye is not None:
    # Fichier envoyé : lu directement s'il est reconnu (format du projet, ou proche),
    # sinon l'assistant d'import s'affiche (src/vues_import.py).
    brut = vues_pdf.version_lisible(fichier_envoye.getvalue())      # PDF déchiffré si mot de passe donné
    nom_fichier = fichier_envoye.name
    cle_import = hashlib.md5(brut).hexdigest()[:12]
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
        else:
            erreur_directe = auto["raison"]
    if cle_import not in imports and not assistant_demande and import_fichier.nature_fichier(brut) == "pdf" \
            and vues_pdf.formulaire_utile(brut):
        # PDF dont aucune opération n'a été lue : formulaire pré-rempli (src/vues_pdf.py)
        operations_pdf = st.session_state.setdefault("operations_pdf", {}).setdefault(cle_import, [])
        if operations_pdf:
            html(ui.note(t("{n} opération(s) prête(s) pour ce fichier.", n=len(operations_pdf))))
            if st.button(t("Analyser ces opérations"), type="primary", key="analyser_pdf"):
                imports[cle_import] = import_fichier.en_csv(pd.DataFrame(operations_pdf))
                st.rerun()
        operation = vues_pdf.formulaire(brut, nom_fichier, cle_import, raison=erreur_directe)
        if operation is not None:
            operations_pdf.append(operation)
            st.rerun()
        st.stop()
    if assistant_demande or cle_import not in imports:
        vues_import.afficher(brut, nom_fichier, cle_import, erreur_directe)
        st.stop()
    contenu = imports[cle_import]
    resume_import = st.session_state.get("resumes_import", {}).get(cle_import)
    if resume_import:
        with st.sidebar:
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
    if not lecture_seule and st.button(t("Ajouter des opérations"), type="tertiary", icon=":material/playlist_add:",
                 help=t("Mettre à jour ce portefeuille avec de nouveaux mouvements : avis d'opéré PDF, export "
                        "Excel / CSV ou saisie manuelle"), key="bouton_ajout_operations"):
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
    res = analyser_avec_avancement(contenu)
    if comptes_reunis is not None:
        # espèces : somme des soldes calculés compte par compte (src/consolidation.py)
        par_compte = [(nom, env, analyser_avec_avancement(c)["resume"]) for nom, env, c in comptes_reunis]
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

if fichiers_envoyes and session_compte is not None:     # enregistrer le ou les fichiers lus dans son espace
    with zone_enregistrement:
        vues_compte.bouton_enregistrer(session_compte, contenu, Path(nom_fichier).stem)

# devises et taux du jour : pour convertir les achats en devise au contrôle du solde des espèces
st.session_state["devises_taux"] = (res.get("devises", {}), res.get("taux_actuels", {}))
resume = res["resume"]
positions = res["positions"]
histo = res["historique"]
ind = res["indicateurs"]
av = res["avances"]
nom_indice = t(INDICES[code_indice])
nom_court = NOMS_COURTS[code_indice]
date_debut, date_fin = langues.date(histo.index[0]), langues.date(histo.index[-1])
en_direct = "direct" in res["source_cours"].lower()

with st.sidebar:
    # Détails du fichier analysé (repliés : la source des cours est déjà dans le bandeau)
    nb_operations = len(res["transactions"]) + len(res.get("especes", []))
    with st.popover(t("Détails du fichier"), icon=":material/info:", width="stretch"):
        html(ui.infos([
            (t("Fichier"), nom_fichier),
            (t("Période"), f"{date_debut} → {date_fin}"),
            (t("Opérations"), str(len(res["transactions"]) + len(res.get("especes", [])))),
            (t("Cours"), t("Sources de secours : {sources}", sources=res["source_cours"].split("(")[1].split(")")[0])
             if en_direct and "secours" in res["source_cours"].lower()
             else t("Yahoo Finance (en direct)") if en_direct
             else t("Cache local du {date} (Yahoo Finance injoignable)", date=langues.date(res["date_cours"]))
             if res.get("date_cours") is not None else t("Cache local (Yahoo Finance injoignable)")),
        ], replie=(t("Taux de change ({n})", n=len(res["taux_actuels"])),
                   [(t("1 € en {devise}", devise=devise), nombre(taux, 4))
                    for devise, taux in res["taux_actuels"].items()])))
    html(ui.sous_ligne(t("{n} opérations · {debut} → {fin}", n=f"{nb_operations:,}".replace(",", " "),
                         debut=date_debut, fin=date_fin)))
    html(ui.separateur())

    vues_signalement.bouton(fichier_envoye.getvalue() if fichier_envoye is not None else None,
                            fichier_envoye.name if fichier_envoye is not None else None, cle="barre", dans_barre=True)
    from src.version import VERSION
    st.caption(t("Version {version}", version=VERSION))

# ======================================================================
# EN-TÊTE ET CHIFFRES CLÉS
# ======================================================================
# Titre du bandeau : l'espace de travail affiché (revue du 23/11/2026)
TITRES_ESPACES = {"Analyse du portefeuille": "Suivi de portefeuille", "Conseil patrimonial": "Conseil patrimonial",
                  "Gestion d'actifs": "Gestion d'actifs"}
# ----------------------------------------------------------------------
# Les chiffres essentiels : un grand bloc (valeur actuelle, coût d'achat des titres, gain total), puis une
# ligne de relevé (solde, volatilité, Sharpe, pire baisse) ; boutons dans l'en-tête (refonte du 21/12/2026)
# ----------------------------------------------------------------------
cle_calculs = (hash(contenu), code_indice, taux_sans_risque, niveau_var)
rendement_investi = resume["gain_total"] / resume["montant_investi"] if resume["montant_investi"] else 0.0
cle_rapport = (hash(contenu), code_indice, taux_sans_risque, niveau_var,
               tuple(sorted(vues_conseil.taux_choisis(session_compte).items())))

# En-tête (refonte du 21/12/2026) : titre et étiquettes à gauche, boutons à droite sur la même ligne,
# puis le grand bloc des chiffres sur toute la largeur
with st.container(key="barre_entete"):
    colonne_titre, colonne_boutons = st.columns([1, 1.5], vertical_alignment="center", gap="medium")
    with colonne_titre:
        html(ui.entete(
            titre=t("Tous mes comptes") if comptes_reunis is not None and espace == "Analyse du portefeuille"
            else t(TITRES_ESPACES.get(espace, "Suivi de portefeuille")),
            surtitre="Master G2C · " + t("Gestion de portefeuille"),
            sous_titre=t("Du {debut} au {fin}  ·  {n} lignes  ·  Référence : {indice}",
                         debut=date_debut, fin=date_fin, n=resume["nb_lignes"], indice=nom_court),
            source=res["source_cours"],
            date_donnees=date_fin,
            date_cours=res.get("date_cours"),
        ))

    with colonne_boutons, st.container(key="boutons_actions", horizontal=True):
        if st.session_state.get("rapport", (None,))[0] == cle_rapport:
            # On ne propose le téléchargement que si le rapport correspond aux réglages actuels.
            st.download_button(
                t("Télécharger le rapport PDF"), data=st.session_state["rapport"][1], icon=":material/download:",
                file_name=f"rapport_portefeuille_{histo.index[-1]:%Y%m%d}.pdf", mime="application/pdf",
                width="content", type="primary", key="telecharger_rapport",
            )
        elif st.button(t("Créer le rapport PDF"), type="primary", width="content", key="preparer_rapport",
                       icon=":material/picture_as_pdf:",
                       help=t("Prépare le rapport complet (rédigé en français), puis propose de le télécharger.")):
            try:
                with st.spinner(t("Génération du rapport...")):
                    st.session_state["rapport"] = (cle_rapport, produire_rapport(
                        contenu, code_indice, taux_sans_risque, niveau_var, INDICES[code_indice],
                        tuple(sorted(vues_conseil.taux_choisis(session_compte).items()))))
                st.rerun()
            except ImportError:
                st.error(t("Installer reportlab : python -m pip install reportlab"))
        try:
            classeur_excel = fichier_excel(cle_calculs, res, langues.langue(),
                                           st.session_state.get("profil_expositions") or "Équilibré")
        except Exception:
            classeur_excel = None
        if classeur_excel is not None:
            st.download_button(t("Exporter en Excel"), data=classeur_excel, icon=":material/table_view:", width="content",
                               file_name=f"portefeuille_{histo.index[-1]:%Y%m%d}.xlsx", key="telecharger_excel",
                               mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               help=t("Positions, performance mensuelle, transactions, dividendes et diagnostic"))
        if st.button(t("Actualiser"), type="secondary", key="actualiser_cours", width="content",
                     icon=":material/refresh:", help=t("Télécharge à nouveau les cours (Internet nécessaire)")):
            st.cache_data.clear()   # on oublie les résultats en mémoire...
            module_analyse.oublier_resultats()
            st.rerun()              # ... et on relance la page

# Grand bloc (refonte du 22/12/2026) : à gauche la valeur, sa variation et la courbe sur la période choisie
# (fragment : changer de période ne recalcule que ce morceau) ; à droite gain total, coût d'achat, TRI.
@st.fragment
def courbe_heros():
    dispo = [c for c, mois in gi.PERIODES_HEROS.items()
             if mois is None or histo.index[-1] - pd.DateOffset(months=mois) > histo.index[0]]
    choix = st.session_state.get("periode_heros")
    tete, menu = st.container(key="heros_tete").columns([1.5, 1], vertical_alignment="bottom")
    with menu:
        choix = st.segmented_control(t("Période"), dispo, default=choix if choix in dispo else ("1A" if "1A" in dispo else "Tout"),
                                     format_func=t, key="periode_heros", label_visibility="collapsed") or "Tout"
    morceau = gi.periode(histo, choix)
    indice_periode = gi.periode(ind["indice"], choix)
    perf = float(indice_periode.iloc[-1] / indice_periode.iloc[0] - 1) if len(indice_periode) > 1 else 0.0
    gain_periode = float((morceau["valeur"].iloc[-1] - morceau["valeur"].iloc[0])
                         - (morceau["apports_nets"].iloc[-1] - morceau["apports_nets"].iloc[0]))
    duree = t("depuis le début") if choix == "Tout" else t("sur {periode}", periode=t(gi.LIBELLES_PERIODES[choix]))
    with tete:
        html(ui.heros(
            t("Valeur du portefeuille"), euros(resume["valeur_actuelle"]),
            delta=(pct(perf), tendance(perf), t("{gain} {duree}, hors versements", gain=euros(gain_periode, signe=True),
                                                 duree=duree)),
            detail=t("Avec les espèces : {montant}", montant=euros(resume["valeur_compte"]))
            if resume.get("solde_especes") is not None else "",
            aide=t("Quantité × dernier cours, pour chaque ligne détenue. Le pourcentage : performance de la période "
                   "hors versements et retraits (méthode TWR)")))
    if len(morceau) > 1:
        graphique(gi.fig_heros(morceau))


tri = ind.get("tri_annuel")
with st.container(key="heros_carte"):
    gauche_heros, droite_heros = st.columns([2.1, 1], gap="small")
    with gauche_heros:
        courbe_heros()
    with droite_heros:
        html(ui.synthese_heros(
            [(t("Gain total"), euros(resume["gain_total"], signe=True),
              t("{pct} du coût d'achat", pct=pct(rendement_investi)), tendance(resume["gain_total"]),
              t("Plus-values latentes (titres détenus) + réalisées (titres vendus) + dividendes − frais de compte. "
                "Le pourcentage : gain ÷ coût d'achat des titres")),
             (t("Coût d'achat des titres"), euros(resume["montant_investi"]), t("Au prix de revient, frais d'achat compris"),
              "", t("Ce que vous ont coûté les titres détenus aujourd'hui : quantité × prix de revient unitaire (PRU)"))]
            + ([(t("TRI annuel"), pct(tri, decimales=1), t("Rendement de votre argent, par an"), tendance(tri),
                 t("Taux de rendement interne : tient compte de la date et du montant de chaque versement"))]
               if tri is not None and tri == tri and res.get("jours_de_cotation", 99) >= 20 else []),
            [(t("Plus-values latentes"), resume["pv_latentes"], True), (t("Plus-values réalisées"), resume["pv_realisees"], True),
             (t("Dividendes"), resume["dividendes"], bool(resume["dividendes"])),
             (t("Frais de compte"), -resume.get("frais_compte", 0.0), bool(resume.get("frais_compte")))],
            euros))

# Tuiles : solde espèces (avec son crayon), puis volatilité, Sharpe et pire baisse (mode Expert), chacune avec
# sa tendance récente en mini-courbe
rendements = ind["rendements"]
petites = [("solde", ui.carte(
    t("Solde espèces"), euros(resume["solde_especes"]) if resume.get("solde_especes") is not None else "—",
    detail=(t("Négatif : versements manquants ?") if (resume.get("solde_especes") or 0) < -0.005
            else t("{pct} du compte", pct=pct(resume["solde_especes"] / resume["valeur_compte"], signe=False, decimales=1))
            if resume.get("solde_especes") is not None and resume.get("valeur_compte")
            else t("À saisir avec le crayon")),
    aide=t("Versements − retraits − achats + ventes + dividendes − frais. Connu seulement si les "
           "versements d'espèces sont dans le fichier (relevés ou avis d'opération du compte).")))]
if mode != "essentiel":
    deux_points = ": " if langues.anglais() else "\u202f: "            # ponctuation anglaise ou française
    vol_glissante = rendements.rolling(63).std().dropna().iloc[-504:] * 252 ** 0.5
    glissant = rendements.rolling(252)
    sharpe_glissant = ((glissant.mean() * 252 - taux_sans_risque) / (glissant.std() * 252 ** 0.5)).dropna().iloc[-756:]
    petites += [
        ("vol", ui.carte(t("Volatilité"), pct(ind["volatilite"], signe=False),
                         detail=f"{nom_court}{deux_points}{pct(av['volatilite_indice'], signe=False)}",
                         aide=t("Écart-type des rendements quotidiens × √252. Courbe : volatilité sur 3 mois glissants"),
                         courbe=ui.mini_courbe(vol_glissante))),
        ("sharpe", ui.carte(t("Ratio de Sharpe"), nombre(av["sharpe"]), detail=f"{nom_court}{deux_points}{nombre(av['sharpe_indice'])}",
                            aide=t("(Rendement − taux sans risque) / volatilité. Courbe : Sharpe sur 12 mois glissants"),
                            courbe=ui.mini_courbe(sharpe_glissant))),
        ("dd", ui.carte(t("Pire baisse"), pct(ind["max_drawdown"], decimales=1),
                        detail=t("Le {date}", date=langues.date(ind["date_creux"])),
                        aide=t("Plus forte baisse depuis un plus haut (max drawdown). Courbe : écart au plus haut"),
                        courbe=ui.mini_courbe(ind["drawdown"], couleur="var(--negatif)"))),
    ]
with st.container(key="petites_cartes"):
    for (nom_carte, carte), colonne in zip(petites, st.columns(4, gap="small")):
        with colonne:
            html(carte)
            if nom_carte == "solde" and not lecture_seule:
                # Crayon du solde espèces : saisir soi-même le solde disponible (point de départ des calculs)
                vues_transactions.crayon_solde(res, contenu, cible_portefeuille, session_compte)

# Alertes de cours atteintes (liste de surveillance, onglet Actualités : src/vues_actualites.py)
try:
    vues_actualites.bandeau_alertes(res, cible_portefeuille, session_compte)
except Exception:
    pass

# ======================================================================
# ONGLETS
# ======================================================================

# Les deux espaces supplémentaires (étape 10) ont leur propre fichier.
vues_manuel.memoriser_chiffres(res)          # chiffres du portefeuille repris dans les fiches du manuel

if espace == "Conseil patrimonial":
    vues_conseil.afficher(res, cle_calculs, cible_portefeuille, session_compte)
    html(ui.pied_de_page(PIED_DE_PAGE))
    st.stop()
if espace == "Gestion d'actifs":
    vues_gestion.afficher(res, cle_calculs, taux_sans_risque)
    html(ui.pied_de_page(PIED_DE_PAGE))
    st.stop()

# Onglets : tous en mode Expert ; ceux du quotidien en mode Essentiel (src/vues_bienvenue.py)
TOUS_LES_ONGLETS = ["Vue d'ensemble", "Positions", "Performance", "Risque", "Expositions", "Allocation cible",
                    "Actualités", "Optimisation", "Projection", "Transactions"]
ONGLETS_VISIBLES = [o for o in TOUS_LES_ONGLETS if mode == "expert" or o in vues_bienvenue.ONGLETS_ESSENTIELS]
onglets = dict(zip(ONGLETS_VISIBLES, st.tabs([t(o) for o in ONGLETS_VISIBLES])))
transparence = expositions.transparence(positions)        # ETF répartis selon leur indice (src/expositions.py)

# ----------------------------------------------------------------------
# 1. Vue d'ensemble
# ----------------------------------------------------------------------
if "Vue d'ensemble" in onglets:
    with onglets["Vue d'ensemble"]:
        # Opérations sur titres : divisions d'actions oubliées, titres reçus sans prix (scission)
        # (divisions connues de Yahoo Finance avec Internet ; sinon, ou si Yahoo ne la donne pas,
        #  division déduite des cours : prix d'achat = 1 000 fois le cours ajusté, par exemple)
        try:
            a_ajuster = mouvements.divisions_non_appliquees(
                res["transactions"], divisions_connues(tuple(positions.index)) if en_direct else {}, res["prix_hist"])
        except Exception:
            a_ajuster = []
        if a_ajuster and not lecture_seule:
            vues_transactions.proposer_divisions(a_ajuster, contenu, cible_portefeuille, session_compte)
        vues_transactions.alertes_titres(res.get("alertes"))
        vues_transactions.cours_corriges(res.get("cours_corriges"))
        if res.get("jours_de_cotation", 99) < 20:
            html(ui.note(t("Portefeuille récent ({n} jour(s) de cotation depuis le premier achat) : la valeur et les "
                           "plus-values sont à jour, mais la performance annualisée, la volatilité, la VaR et les ratios "
                           "ne seront significatifs qu'après quelques semaines.", n=res["jours_de_cotation"])))
        vues_transactions.operations_appliquees(res.get("operations_appliquees"))
        # « Ce qu'il faut retenir » : performance, principal point de vigilance, piste (src/synthese.py)
        try:
            vues_bienvenue.retenir(res, vues_expositions.constats_du_portefeuille(res, cle_calculs), nom_court,
                                   vues_revenus.meme_argent(res))
        except Exception:
            pass                                 # l'encadré ne doit jamais empêcher l'affichage de la page
        if comptes_reunis is not None:
            with st.container(border=True):
                html(ui.titre_section(t("Mes comptes"), t('Chaque compte analysé séparément. Les espèces sont la somme des soldes des comptes')))
                detail_comptes = consolidation.tableau_par_compte(par_compte)
                detail_comptes["part"] = detail_comptes["part"] / 100                 # fraction (format « percent »)
                st.dataframe(detail_comptes.assign(enveloppe=detail_comptes["enveloppe"].map(lambda e: t(e) if e else "—")),
                             hide_index=True, width="stretch", column_config={
                    "compte": st.column_config.TextColumn(t("Compte")),
                    "enveloppe": st.column_config.TextColumn(t("Type")),
                    "valeur": st.column_config.NumberColumn(t("Valeur"), format=langues.eur_colonne("%.0f")),
                    "investi": st.column_config.NumberColumn(t("Investi au PRU"), format=langues.eur_colonne("%.0f")),
                    "gain": st.column_config.NumberColumn(t("Gain total"), format=langues.eur_colonne("%+.0f")),
                    "especes": st.column_config.NumberColumn(t("Espèces"), format=langues.eur_colonne("%.0f")),
                    "part": st.column_config.ProgressColumn(t("Part"), format=langues.pct_colonne(),
                                                            min_value=0.0, max_value=1.0),
                })
                st.caption(t("Vue en lecture seule : pour ajouter ou corriger des opérations, choisissez le compte "
                             "concerné dans la liste des portefeuilles."))
        vues_transactions.valeurs_incoherentes(res.get("valeurs_incoherentes"))
        # Où est votre argent (classes d'actifs en transparence) et principales lignes (refonte du 22/12/2026)
        gauche, droite = st.columns(2, gap="medium")
        poids_classes = transparence.groupby("classe")["poids"].sum()
        with gauche, st.container(border=True):
            html(ui.titre_section(t("Où est votre argent"), t("Par classe d'actifs, ETF répartis selon leur indice")))
            html(ui.barre_empilee(gi.parts_anneau(poids_classes, couleurs=gi.COULEURS_CLASSES)))
            regions = expositions.repartition(transparence, "region", "Actions", normaliser=True)
            if len(regions) > 1:
                html(ui.titre_section(t("Poche actions par région"), ""))
                html(ui.barres_parts(gi.parts_anneau(regions, max_parts=5)))
        with droite, st.container(border=True):
            html(ui.titre_section(t("Principales lignes"), t("Poids dans le portefeuille et plus-value latente")))
            tri_valeur = positions.sort_values("valeur", ascending=False)
            premieres = tri_valeur.head(5)
            reste = tri_valeur.iloc[5:]
            html(ui.principales_lignes(
                [dict(sigle=str(tk).split(".")[0][:4], nom=str(l["nom"]),
                      sous=" · ".join(td(x) for x in ((l["pays"], l["secteur"]) if l["classe"] == "Actions" else (l["classe"],))
                                      if isinstance(x, str) and x),
                      poids=pct(l["poids_pct"] / 100, signe=False, decimales=1), pv=pct(l["pv_latente_pct"] / 100, decimales=0),
                      sens=tendance(l["pv_latente"])) for tk, l in premieres.iterrows()],
                (t("Ligne"), t("Poids"), t("Plus-value")),
                pied=t("{n} autres lignes : {part} de la valeur, détail dans l'onglet Positions", n=len(reste),
                       part=pct(reste["poids_pct"].sum() / 100, signe=False, decimales=1)) if len(reste) else ""))

        # Carte du monde : poche actions, ETF répartis selon la composition de leur indice
        carte = expositions.carte_pays(transparence, positions)
        if len(carte):
            with st.container(border=True):
                html(ui.titre_section(t("Présence dans le monde"),
                                      t('Poids de chaque pays dans la poche actions. Plus la couleur est foncée, plus le pays pèse ; survolez un pays pour le détail.')))
                graphique(gi.fig_carte_monde(carte, fond_de_carte.charger()))
                hors = expositions.part_hors_carte(transparence)
                notes = [t("ETF répartis selon la composition de leur indice (approximation au {date}).",
                           date=expositions.ce.DATE_SOURCE)]
                if hors.sum() > 0.005:
                    notes.append(t("Hors carte : {detail}.", detail=", ".join(
                        f"{td(k)} {pct(v, signe=False, decimales=0)}" for k, v in hors.items() if v > 0.001)))
                html(ui.note(" ".join(notes)))

        # Poche actions par secteur (en transparence, barres triées) ; à côté : revenus et frais
        secteurs = expositions.repartition(transparence, "secteur", "Actions", normaliser=True)
        gauche, droite = st.columns(2, gap="medium")
        if len(secteurs) > 1:
            with gauche, st.container(border=True):
                html(ui.titre_section(t("Par secteur"), t("{n} groupes, en % de la poche actions", n=len(secteurs))))
                html(ui.barres_parts(gi.parts_anneau(secteurs)))
        with droite if len(secteurs) > 1 else gauche:
            html(ui.grille([
                # (plus-values latentes et réalisées : dans la carte « Gain total », en haut de la page)
                ui.carte(t("Dividendes et coupons"), euros(resume["dividendes"]),
                         detail=(t('Nets, après {retenues} de retenues (brut {brut})', brut=euros(resume["dividendes_bruts"]),
                                   retenues=euros(resume["retenues"])) if resume["retenues"] else t("Montants perçus")),
                         aide=t("Montant net = brut − retenue à la source et prélèvements (colonne « frais » d'une ligne "
                                "DIVIDENDE)")),
                ui.carte(t("Frais de courtage"), euros(resume["frais_totaux"]), detail=t("Depuis l'origine")),
            ] + ([ui.carte(t("Frais de compte et prélèvements"), euros(resume["frais_compte"]),
                           detail=t("Droits de garde, prélèvements sociaux…"),
                           aide=t("Lignes FRAIS : débits d'espèces sans titre (relevés du compte)"))]
                 if resume.get("frais_compte") else []), colonnes=1))

# ----------------------------------------------------------------------
# 2. Positions
# ----------------------------------------------------------------------
if "Positions" in onglets:
    with onglets["Positions"]:
        # Quatre repères sur les lignes (les plus-values latentes / réalisées sont déjà dans le bloc du haut)
        toutes = res.get("toutes_positions", positions)
        detenues = positions[positions["quantite"] > 1e-9]
        if len(detenues):
            grosse = detenues["poids_pct"].idxmax()
            meilleure, pire = detenues["pv_latente_pct"].idxmax(), detenues["pv_latente_pct"].idxmin()
            html(ui.grille([
                ui.carte(t("Lignes détenues"), str(len(detenues)),
                         # concentration : poids des 5 plus grosses lignes (skill portfolio-checkup, 21/12/2026)
                         detail=t("5 plus grosses : {poids} de la valeur",
                                  poids=pct(detenues["poids_pct"].nlargest(5).sum() / 100, signe=False, decimales=1)),
                         aide=t("Plus ce chiffre est élevé, plus le portefeuille dépend de quelques lignes")),
                ui.carte(t("Plus grosse ligne"), pct(detenues.at[grosse, "poids_pct"] / 100, signe=False, decimales=1),
                         detail=str(detenues.at[grosse, "nom"]),
                         aide=t("Part de la ligne dans la valeur des titres")),
                ui.carte(t("Meilleure ligne"), pct(detenues.at[meilleure, "pv_latente_pct"] / 100),
                         detail=str(detenues.at[meilleure, "nom"]),
                         aide=t("Plus-value latente en % du prix de revient")),
                ui.carte(t("Moins bonne ligne"), pct(detenues.at[pire, "pv_latente_pct"] / 100),
                         detail=str(detenues.at[pire, "nom"]),
                         aide=t("Plus-value latente en % du prix de revient")),
            ]))
        with st.container(border=True):
            tete, recherche = st.columns([3, 2], vertical_alignment="bottom")
            with tete:
                html(ui.titre_section(t("Positions détenues"), t("Cliquer sur un titre de colonne pour trier")))
            filtre = recherche.text_input(t("Rechercher"), placeholder=t("Nom ou ticker…"), key="recherche_positions",
                                          label_visibility="collapsed")
            # Colonnes essentielles d'abord ; la classe, la région, le secteur et les frais ensuite
            tableau = positions[["nom", "valeur", "poids_pct", "pv_latente", "pv_latente_pct", "quantite", "pru",
                                 "cours", "classe", "region", "secteur", "devise", "pv_realisee", "dividendes",
                                 "frais_totaux"]].reset_index()
            if filtre:
                garde = (tableau["nom"].astype(str).str.contains(filtre, case=False, regex=False)
                         | tableau["ticker"].astype(str).str.contains(filtre, case=False, regex=False))
                tableau = tableau[garde]
            tableau["poids_pct"] = tableau["poids_pct"] / 100              # fractions : format « percent »
            tableau["pv_latente_pct"] = tableau["pv_latente_pct"] / 100
            for colonne in ["classe", "region", "secteur"]:          # données traduites à l'affichage
                tableau[colonne] = tableau[colonne].map(td)
            # Lignes colorées selon la plus-value latente : vert pastel (gain), rouge pastel (perte)
            fond_gain, fond_perte = "rgba(62, 213, 143, 0.13)", "rgba(255, 129, 112, 0.14)"   # lisibles en nuit et en clair (inversé)
            style = tableau.style.apply(
                lambda ligne: [f"background-color: {fond_gain if ligne['pv_latente'] > 0 else fond_perte}"
                               if ligne["pv_latente"] != 0 else ""] * len(ligne), axis=1)
            # column_config : nom affiché et format de chaque colonne. Hauteur = toutes les lignes (pas de
            # deuxième barre de défilement dans la page), au plus 25 lignes visibles.
            st.dataframe(
                style, hide_index=True, width="stretch", height=min(len(tableau), 25) * 35 + 38,
                column_config={
                    "ticker": st.column_config.TextColumn("Ticker", width="small", pinned=True),
                    "nom": st.column_config.TextColumn(t("Titre"), width="medium", pinned=True),
                    "classe": st.column_config.TextColumn(t("Classe")),
                    "region": st.column_config.TextColumn(t("Région")),
                    "secteur": st.column_config.TextColumn(t("Secteur")),
                    "devise": st.column_config.TextColumn(t("Devise"), width="small",
                                                          help=t("Devise de cotation (montants convertis en euros)")),
                    "quantite": st.column_config.NumberColumn(t("Quantité"), format=langues.nombre_colonne("%g")),
                    "pru": st.column_config.NumberColumn(t("PRU"), format=langues.eur_colonne("%.2f")),
                    "cours": st.column_config.NumberColumn(t("Cours"), format=langues.eur_colonne("%.2f")),
                    "valeur": st.column_config.NumberColumn(t("Valeur"), format=langues.eur_colonne("%.0f")),
                    "pv_latente": st.column_config.NumberColumn(
                        t("+/- value latente"), format=langues.eur_colonne("%+.0f"),
                        help=t("Non encaissée : quantité détenue × (cours − PRU)")),
                    "pv_latente_pct": st.column_config.NumberColumn(t("+/- value latente %"),
                                                                    format=langues.pct_colonne()),
                    "pv_realisee": st.column_config.NumberColumn(
                        t("+/- value réalisée"), format=langues.eur_colonne("%+.0f"),
                        help=t("Encaissée sur les ventes déjà faites de ce titre (frais de vente déduits)")),
                    "frais_totaux": st.column_config.NumberColumn(
                        t("Frais de transaction"), format=langues.eur_colonne("%.2f"),
                        help=t("Courtage et frais payés sur les achats et ventes de ce titre, depuis l'origine")),
                    "poids_pct": st.column_config.ProgressColumn(
                        t("Poids"), format=langues.pct_colonne(), min_value=0.0,
                        max_value=float(max(tableau["poids_pct"].max(), 0.01)) if len(tableau) else 1.0),
                    "dividendes": st.column_config.NumberColumn(t("Dividendes"), format=langues.eur_colonne("%.0f")),
                },
            )
        # Titres mal reconnus (code ISIN, nom inconnu, région d'ETF à préciser) : à corriger au crayon
        if not lecture_seule:
            vues_transactions.titres_a_verifier(positions, contenu, cible_portefeuille, session_compte)
        vendus = toutes[(toutes["quantite"] <= 1e-9) & ((toutes["pv_realisee"].abs() > 1e-9) | (toutes["frais_totaux"] > 0))]
        if len(vendus):
            with st.container(border=True):
                html(ui.titre_section(t("Titres vendus"), t("Plus-values réalisées sur les lignes entièrement vendues")))
                st.dataframe(
                    vendus[["nom", "pv_realisee", "dividendes", "frais_totaux"]].reset_index(), hide_index=True,
                    width="stretch",
                    column_config={
                        "ticker": st.column_config.TextColumn("Ticker", width="small"),
                        "nom": st.column_config.TextColumn(t("Titre"), width="medium"),
                        "pv_realisee": st.column_config.NumberColumn(t("+/- value réalisée"),
                                                                     format=langues.eur_colonne("%+.0f")),
                        "dividendes": st.column_config.NumberColumn(t("Dividendes"), format=langues.eur_colonne("%.0f")),
                        "frais_totaux": st.column_config.NumberColumn(t("Frais de transaction"),
                                                                      format=langues.eur_colonne("%.2f")),
                    })
        if resume.get("solde_especes") is not None:
            html(ui.note(t("Espèces : {solde} sur le compte (versements {v}, retraits {r}, frais de compte {f}).",
                           solde=euros(resume["solde_especes"]), v=euros(resume["versements"]),
                           r=euros(resume["retraits"]), f=euros(resume["frais_compte"])),
                         attention=resume["solde_especes"] < -0.005))
            if resume["solde_especes"] < -0.005:
                html(ui.note(t("Un solde en espèces négatif signifie qu'il manque des versements : importez les relevés "
                               "ou avis d'opération de vos versements (ou ajoutez-les dans « Ajouter des opérations »)."),
                             attention=True))
        if not res["effet_change"].empty:
            vues_transactions.effet_change(res["effet_change"], positions)
        with st.container(border=True):
            html(ui.titre_section(t("Plus-values latentes par ligne"), t("En euros, au dernier cours connu")))
            graphique(gi.fig_plus_values(positions))
        # Dividendes : par année et estimation des 12 prochains mois (src/vues_revenus.py)
        vues_revenus.dividendes(res, graphique)

# ----------------------------------------------------------------------
# 3. Performance
# ----------------------------------------------------------------------
if "Performance" in onglets:
    with onglets["Performance"]:
        # Revue du 23/11/2026 : la performance RÉELLE du portefeuille d'abord (gain ÷ capital investi, TRI, même
        # argent dans l'indice) ; la comparaison des titres à l'indice (cours seuls, hors versements) ensuite.
        ecart = av["twr_portefeuille_meme_periode"] - av["twr_indice"]
        comparaison = vues_revenus.meme_argent(res)
        cartes_perf = [
            ui.carte(t("Rendement"), pct(rendement_investi),
                     detail=t("Gain total {montant}", montant=euros(resume["gain_total"], signe=True)),
                     aide=t("Gain total ÷ coût d'achat des titres détenus")),
            ui.carte(t("TRI annuel"), pct(ind["tri_annuel"]), detail=t("Rendement de votre argent, par an"),
                     aide=t("Taux de rendement interne : tient compte des dates et des montants de vos versements")),
        ]
        if comparaison["indice"] is not None:
            cartes_perf.append(ui.carte(
                t("Comparé à {indice}", indice=nom_court), euros(comparaison["ecart_indice"], signe=True),
                detail=ui.pastille(t("mieux que l'indice") if comparaison["ecart_indice"] >= 0
                                   else t("moins bien que l'indice"), tendance(comparaison["ecart_indice"])),
                aide=t("Valeur du portefeuille − valeur du même argent placé dans l'indice, aux mêmes dates")))
        cartes_perf.append(ui.carte(
            t("Titres contre {indice}", indice=nom_court), t("{n} pts", n=nombre(ecart * 100, 1)),
            detail=t("Variation des cours depuis le {date}, sans l'effet des versements", date=date_debut),
            aide=t("Performance des titres − performance de l'indice, sur la même période (méthode pondérée par "
                   "le temps, celle des gérants)")))
        html(ui.grille(cartes_perf))

        # Le même argent placé dans l'indice et sur un Livret A (src/vues_revenus.py, src/livret_a.py)
        vues_revenus.comparaison_livret_a(res, graphique, nom_court)

        with st.container(border=True):
            html(ui.titre_section(t("Performance des titres comparée à {indice}", indice=nom_court),
                                  t("Base 100 à la première date commune. Variation des cours, sans l'effet des versements")))
            graphique(gi.fig_comparaison_indice(av, nom_indice))

        # Évolution détaillée (valeur, capital investi, achats ▲ ventes ▼ dividendes ● versements ■), ou la courbe
        # d'une seule ligne choisie dans le menu : src/vues_ligne.py (fragment). La courbe rapide est en haut de page.
        vues_ligne.bloc(res, "performance", nom_court, code_indice, graphique, t("Évolution du portefeuille"),
                        t("Valeur de marché, capital investi (apports nets) et opérations"),
                        gi.fig_valeur_et_apports(histo, gi.evenements_portefeuille(res["transactions"], res.get("especes"))))

        gauche, droite = st.columns(2, gap="medium")
        with gauche, st.container(border=True):
            html(ui.titre_section(t("Rendement par année civile"),
                                  t("Performance des titres et de l'indice. Année en cours : à date")))
            graphique(gi.fig_rendements_annuels(ind, av, nom_court, annee_en_cours=histo.index[-1].year))
        with droite, st.container(border=True):
            recup = ind["date_recuperation"]
            html(ui.titre_section(
                "Drawdown",
                t("Du plus haut du {sommet} au plus bas du {creux} · ",
                  sommet=langues.date(ind["date_sommet"]), creux=langues.date(ind["date_creux"]))
                + (t("plus haut non retrouvé") if recup is None else t("retrouvé le {date}", date=langues.date(recup))),
            ))
            graphique(gi.fig_drawdown(ind))

        if indices.indice(code_indice).famille in ("Obligations", "Monétaire"):
            html(ui.note(t("Indice {famille} : le bêta, l'alpha et la corrélation mesurent la sensibilité à un "
                           "marché d'actions ; face à cet indice, ils ont peu de sens. Comparez surtout les "
                           "rendements et les volatilités.", famille=t(indices.indice(code_indice).famille) if langues.anglais()
                           else t(indices.indice(code_indice).famille).lower()),
                         attention=True))
        html(ui.grille([
            ui.carte(t("Bêta"), nombre(av["beta"]), detail=t("1 = comme l'indice"),
                     aide=t("Sensibilité du portefeuille aux mouvements de l'indice")),
            ui.carte(t("Alpha de Jensen"), pct(av["alpha"]),
                     detail=ui.pastille(t("annuel"), tendance(av["alpha"])),
                     aide=t("Performance non expliquée par l'exposition au marché (MEDAF)")),
            ui.carte(t("Corrélation"), nombre(av["correlation_indice"]), detail=t("Avec {indice}", indice=nom_court)),
            ui.carte("Tracking error", pct(av["tracking_error"], signe=False), detail=t("Annualisée"),
                     aide=t("Volatilité de l'écart de rendement avec l'indice")),
            ui.carte(t("Ratio d'information"), nombre(av["ratio_information"]), detail=t("Écart / tracking error")),
        ]))

# ----------------------------------------------------------------------
# 4. Risque
# ----------------------------------------------------------------------
if "Risque" in onglets:
    with onglets["Risque"]:
        niveau = pct(niveau_var, signe=False, decimales=0)
        _, reglage_var = st.columns([3, 1])
        st.session_state.setdefault("choix_niveau_var", niveau_var)
        reglage_var.segmented_control(
            t("Niveau de confiance de la VaR"), NIVEAUX_VAR, key="choix_niveau_var", on_change=_choix_niveau_var,
            format_func=lambda v: pct(v, signe=False, decimales=0),
            help=t("VaR à 95 % : perte qu'on ne dépasse pas 95 jours sur 100. Le niveau choisi vaut aussi pour le "
                   "rapport PDF."))
        html(ui.grille([
            ui.carte(t("Ratio de Sharpe"), nombre(av["sharpe"]), detail=f"{nom_court} : {nombre(av['sharpe_indice'])}",
                     aide=t("(Rendement − taux sans risque) / volatilité")),
            ui.carte(t("Ratio de Sortino"), nombre(av["sortino"]), detail=t("Ne pénalise que les baisses")),
            ui.carte(t("VaR {niveau} · 1 jour", niveau=niveau), euros(av["var_historique"] * resume["valeur_actuelle"]),
                     detail=ui.pastille(pct(-av["var_historique"]), "negative") + t(" méthode historique"),
                     aide=t("Dans {niveau} des jours, la perte ne dépasse pas ce montant", niveau=niveau)),
            ui.carte("CVaR · Expected Shortfall", euros(av["cvar"] * resume["valeur_actuelle"]),
                     detail=ui.pastille(pct(-av["cvar"]), "negative") + t(" au-delà de la VaR"),
                     aide=t("Perte moyenne les jours où la VaR est dépassée")),
        ]))

        with st.container(border=True):
            html(ui.titre_section(t("Distribution des rendements quotidiens"),
                                  t('Jours observés comparés à la loi normale de même moyenne et même volatilité, sur {n} jours', n=f"{av['nb_jours']:,}".replace(",", " " if not langues.anglais()
                                                                                 else ","))))
            gauche, droite = st.columns([3, 2], gap="medium")
            with gauche:
                graphique(gi.fig_distribution_rendements(ind, av, niveau_var))
            with droite:
                html(ui.grille([
                    ui.carte(t("Asymétrie"), nombre(av["asymetrie"]), detail=t("0 pour une loi normale"),
                             aide=t("Skewness. Négative : les fortes baisses sont plus fréquentes que les fortes hausses.")),
                    ui.carte(t("Kurtosis en excès"), nombre(av["kurtosis"]), detail=t("0 pour une loi normale"),
                             aide=t("Positive : « queues épaisses », davantage de journées extrêmes que prévu.")),
                ]))
                html(ui.grille([
                    ui.carte(t("Jours extrêmes (> 3 σ)"), pct(av["jours_extremes"], signe=False),
                             detail=t("{theo} selon la loi normale", theo=pct(av["jours_extremes_normale"], signe=False))),
                    ui.carte(t("Test de Jarque-Bera"), ("p " + lecture._p_value(av['p_jarque_bera']) if av['p_jarque_bera'] < 0.001
                                  else f"p = {lecture._p_value(av['p_jarque_bera'])}"),
                             detail=ui.pastille(t("Normalité rejetée"), "negative") if av["p_jarque_bera"] < 0.05
                             else ui.pastille(t("Normalité non rejetée"), "positive"),
                             aide=t("JB = n/6 × (S² + K²/4). Sous la loi normale, p-value = exp(−JB/2).")),
                ]))
                valeur = res["resume"]["valeur_actuelle"]
                lignes_var = [(t("VaR historique"), av["var_historique"]),
                              (t("VaR loi normale"), av["var_parametrique"]),
                              (t("VaR Cornish-Fisher"), av["var_cornish_fisher"]),
                              ("CVaR (Expected Shortfall)", av["cvar"])]
                html(lecture.tableau_html(
                    [t("Perte d'un mauvais jour ({niveau})", niveau=niveau), "%", "€"],
                    [[escape(nom), pct(v, signe=False), euros(v * valeur)] if v == v else
                     [escape(nom), t("n.d."), "—"] for nom, v in lignes_var]))
                if av["var_cornish_fisher"] != av["var_cornish_fisher"]:
                    st.caption(t("Cornish-Fisher n.d. : asymétrie ou kurtosis trop fortes, la correction n'est plus "
                                 "fiable."))
            html(ui.note(" ".join(lecture.lecture_distribution(av))))
            html(ui.note(t("Cornish-Fisher : VaR de la loi normale corrigée de l'asymétrie et de la kurtosis. "
                           "Corrélations et diversification : onglet « Expositions ».")))

# ----------------------------------------------------------------------
# 5. Expositions et diversification réelle : src/vues_expositions.py
# ----------------------------------------------------------------------
if "Expositions" in onglets:
    with onglets["Expositions"]:
        vues_expositions.afficher(res, cle_calculs, code_indice)

# ----------------------------------------------------------------------
# 5 bis. Allocation cible et simulateur « Et si j'achetais… » : src/vues_allocation.py
# ----------------------------------------------------------------------
if "Allocation cible" in onglets:
    with onglets["Allocation cible"]:
        vues_allocation.afficher(res, contenu, cible_portefeuille, session_compte, analyser_avec_avancement, graphique,
                                 profil=st.session_state.get("profil_expositions") or "Équilibré")

# ----------------------------------------------------------------------
# 5 ter. Actualités, liste de surveillance et alertes de cours : src/vues_actualites.py
# ----------------------------------------------------------------------
if "Actualités" in onglets:
    with onglets["Actualités"]:
        vues_actualites.afficher(res, cible_portefeuille, session_compte, mode)

# ----------------------------------------------------------------------
# 6. Optimisation de Markowitz
# ----------------------------------------------------------------------
if "Optimisation" in onglets:
    with onglets["Optimisation"]:
        n_titres = len(positions)
        if n_titres < 2:
            st.info(t("L'optimisation compare plusieurs répartitions entre titres : il faut au moins 2 titres dans le portefeuille."))
        elif len(res["historique"]) < 20:
            st.info(t("L'optimisation s'appuie sur les rendements passés des titres : elle sera disponible après au moins "
                      "20 jours de cotation depuis le premier achat."))
        else:
            # Seuls les poids maximaux qui permettent d'investir 100 % sont proposés.
            choix_possibles = [p for p in [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 1.0] if p * n_titres >= 1]
            defaut = config.POIDS_MAX if config.POIDS_MAX in choix_possibles else choix_possibles[-1]

            reglage, _ = st.columns([1, 2])
            poids_max = reglage.select_slider(
                t("Poids maximal par titre"), options=choix_possibles, value=defaut,
                format_func=lambda v: t("sans limite") if v == 1.0 else pct(v, signe=False, decimales=0),
                help=t("Sans limite, l'optimiseur concentre souvent tout sur 2 ou 3 titres."),
            )
            # Calcul lancé à la demande (quelques secondes) : la page s'ouvre plus vite ; gardé ensuite
            demande = st.session_state.setdefault("optimisation_demandee", set())
            opti = None
            if hash(contenu) not in demande:
                html(ui.note(t("L'optimisation compare des milliers de répartitions : elle prend quelques secondes et "
                               "n'est donc lancée que si vous le demandez.")))
                if st.button(t("Lancer l'optimisation"), type="primary", icon=":material/play_arrow:",
                             key="lancer_optimisation"):
                    demande.add(hash(contenu))
                    st.rerun()
            else:
                try:
                    with st.spinner(t("Optimisation en cours...")):
                        opti = optimiser(contenu, code_indice, taux_sans_risque, niveau_var, poids_max)
                except Exception as erreur:
                    st.error(t("Optimisation impossible : {erreur}", erreur=erreur))
                    opti = None

            if opti is not None:
                cartes = []
                for cle, nom in [("actuel", "Portefeuille actuel"), ("variance_min", "Variance minimale"),
                                 ("sharpe_max", "Sharpe maximal")]:
                    p = opti[cle]
                    cartes.append(ui.carte(
                        t(nom), f"Sharpe {nombre(p['sharpe'])}",
                        detail=t("Rendement {r} · Volatilité {v}", r=pct(p["rendement"]), v=pct(p["volatilite"], signe=False)),
                    ))
                html(ui.grille(cartes))

                with st.container(border=True):
                    html(ui.titre_section(t("Frontière efficiente"),
                                          t("Chaque point bleu est un portefeuille tiré au hasard : aucun ne dépasse la frontière")))
                    graphique(gi.fig_frontiere(opti))

                with st.container(border=True):
                    html(ui.titre_section(t("Répartitions comparées"),
                                          t("Ce qu'il faudrait changer pour passer du portefeuille actuel au portefeuille "
                                            "choisi, à valeur totale inchangée et hors frais")))
                    cibles = {"sharpe_max": t("Sharpe maximal"), "variance_min": t("Variance minimale")}
                    cible = st.segmented_control(t("Comparer mon portefeuille à"), list(cibles), format_func=cibles.get,
                                                 default="sharpe_max", key="cible_optimisation") or "sharpe_max"
                    comparaison = opt.comparer_repartitions(opti, cible)
                    par_classe = opt.repartition_par_classe(comparaison)
                    changements = opt.resume_changements(comparaison)
                    html(ui.note(lecture.synthese_optimisation(changements, par_classe, cibles[cible])))
                    if len(par_classe) > 1 or par_classe.index[0] != "Actions":
                        graphique(gi.fig_classes_comparees(par_classe, cibles[cible]))
                    graphique(gi.fig_poids(comparaison, opti["poids_max"]))
                    masquees = int((comparaison["sens"] != "inchange").sum()) - 20
                    notes = []
                    if changements["nb_inchanges"]:
                        notes.append(t("{n} titre(s) inchangé(s) (écart inférieur à 0,25 point) ne sont pas affichés.",
                                       n=changements["nb_inchanges"]))
                    if masquees > 0:
                        notes.append(t("{n} autre(s) petit(s) ajustement(s) dans le détail ci-dessous.", n=masquees))
                    if notes:
                        st.caption(" ".join(notes))
                    with st.expander(t("Détail des ajustements (montants à acheter / vendre)")):
                        detail = comparaison.assign(actuel=comparaison["actuel"], cible=comparaison["cible"],
                                                    sens=comparaison["sens"].map({
                                                        "renforcer": t("Renforcer"), "alleger": t("Alléger"),
                                                        "sortir": t("Vendre entièrement"), "inchange": t("Inchangé")}),
                                                    classe=comparaison["classe"].map(td))
                        st.dataframe(
                            detail[["nom", "classe", "actuel", "cible", "euros", "sens"]], hide_index=True,
                            width="stretch",
                            column_config={
                                "nom": st.column_config.TextColumn(t("Titre")),
                                "classe": st.column_config.TextColumn(t("Classe")),
                                "actuel": st.column_config.NumberColumn(t("Actuel"), format=langues.pct_colonne()),
                                "cible": st.column_config.NumberColumn(t("Conseillé"), format=langues.pct_colonne()),
                                "euros": st.column_config.NumberColumn(t("Acheter / vendre"),
                                                                       format=langues.eur_colonne("%+.0f")),
                                "sens": st.column_config.TextColumn(t("Action")),
                            },
                        )
                    html(ui.note(t("Exercice académique, pas un conseil en investissement. Les rendements espérés "
                                   "sont estimés sur le passé : l'optimiseur surexploite les titres qui ont le mieux "
                                   "marché, sans garantie pour l'avenir."), attention=True))

# ----------------------------------------------------------------------
# 7. Projection (Monte-Carlo)
# ----------------------------------------------------------------------
if "Projection" in onglets:
    with onglets["Projection"]:
        rendements = ind["rendements"]
        mu_hist, sigma_hist = parametres_historiques(rendements)
        historique_trop_court = len(rendements.dropna()) < 20
        if historique_trop_court or mu_hist != mu_hist or sigma_hist != sigma_hist:
            # portefeuille récent : pas assez de rendements passés, hypothèses par défaut (modifiables)
            mu_hist, sigma_hist = 0.06, 0.15
            st.info(t("Portefeuille récent : moins de 20 jours de cotation. La projection part d'hypothèses par défaut "
                      "(rendement 6 %, volatilité 15 % par an), à ajuster ci-dessous."))

        with st.container(border=True):
            html(ui.titre_section(t("Hypothèses de la simulation"),
                                  t("Valeurs historiques du portefeuille : rendement {r}, volatilité {v}",
                                    r=pct(mu_hist), v=pct(sigma_hist, signe=False))))
            a, b, c = st.columns(3)
            annees = a.slider(t("Horizon (années)"), 1, 30, config.HORIZON_PROJECTION)
            versement = b.number_input(t("Versement mensuel (€)"), min_value=0, max_value=1_000_000,
                                       value=int(config.VERSEMENT_MENSUEL), step=100)
            objectif = c.number_input(t("Objectif (€, facultatif)"), min_value=0, max_value=100_000_000,
                                      value=0, step=5000, help=t("0 = pas d'objectif"))
            a, b, c = st.columns(3)
            methode = a.radio(t("Méthode"), ["normale"] if historique_trop_court else ["normale", "historique"],
                              horizontal=True,
                              format_func=lambda m: t("Loi normale") if m == "normale" else t("Historique (bootstrap)"),
                              help=t("Historique : tire au hasard de vrais jours de bourse du portefeuille, "
                                     "ce qui conserve les krachs réels."))
            # curseurs à valeurs écrites à la française (« 11,5 % ») : select_slider sur des pas de 0,5 point
            pas_mu = [x / 2 for x in range(-10, 41)]
            pas_sigma = [x / 2 for x in range(2, 101)]
            mu = b.select_slider(t("Rendement annuel supposé"), options=pas_mu,
                                 value=float(min(max(round(mu_hist * 200) / 2, -5.0), 20.0)),
                                 format_func=lambda v: pct(v / 100, signe=False, decimales=1),
                                 help=t("Par défaut : rendement historique. Le réduire donne une projection plus "
                                        "prudente.")) / 100
            sigma = c.select_slider(t("Volatilité annuelle"), options=pas_sigma,
                                    value=float(min(max(round(sigma_hist * 200) / 2, 1.0), 50.0)),
                                    format_func=lambda v: pct(v / 100, signe=False, decimales=1),
                                    disabled=(methode == "historique"),
                                    help=t("Avec la méthode historique, la volatilité réelle est utilisée.")) / 100

        with st.spinner(t("Simulation de Monte-Carlo...")):
            sim = projeter(resume["valeur_actuelle"], mu, sigma, annees, float(versement), methode,
                           float(objectif), rendements, histo.index[-1])

        cartes = [
            ui.carte(t("Scénario défavorable"), euros(sim["p5"]), detail=t("1 chance sur 20 de faire pire")),
            ui.carte(t("Scénario médian"), euros(sim["mediane"]), detail=t("1 chance sur 2 de faire mieux")),
            ui.carte(t("Scénario favorable"), euros(sim["p95"]), detail=t("1 chance sur 20 de faire mieux")),
            ui.carte(t("Probabilité de perte"), pct(sim["proba_perte"], signe=False, decimales=1),
                     detail=t("Sous {montant} investis", montant=euros(sim["total_apporte"])),
                     aide=t("Part des scénarios qui finissent sous la valeur de départ + versements")),
        ]
        if sim["proba_objectif"] is not None:
            cartes.append(ui.carte(t("Objectif atteint"), pct(sim["proba_objectif"], signe=False, decimales=1),
                                   detail=t("Objectif : {montant}", montant=euros(sim["objectif"]))))
        html(ui.grille(cartes))

        affichage = st.segmented_control(
            t("Affichage"), ["Éventail", "Nuage de points", "Les deux"], default="Éventail", format_func=t,
            help=t("Nuage de points : chaque point est un scénario, coloré selon sa tranche de probabilité."),
        ) or "Éventail"
        if affichage in ("Éventail", "Les deux"):
            with st.container(border=True):
                html(ui.titre_section(t("Projection sur {n} ans", n=annees),
                                      t('{n} scénarios simulés ; les zones couvrent 50 % et 90 % des scénarios',
                                        n=config.NB_SIMULATIONS)))
                graphique(gi.fig_projection(sim))
        if affichage in ("Nuage de points", "Les deux"):
            with st.container(border=True):
                html(ui.titre_section(
                    t("Scénarios par tranche de probabilité"),
                    t('{n} scénarios affichés : rouge défavorable, gris central, bleu favorable. Survolez un point pour le détail.', n=len(sim["echantillon"].columns))))
                graphique(gi.fig_projection_nuage(sim))

        gauche, droite = st.columns([3, 2], gap="medium")
        with gauche, st.container(border=True):
            html(ui.titre_section(t("Distribution de la valeur finale"),
                                  t("Valeur du portefeuille dans {n} ans, pour chacun des {s} scénarios", n=annees,
                                    s=f"{config.NB_SIMULATIONS:,}".replace(",", " " if not langues.anglais() else ","))))
            echelle_log = st.toggle(t("Échelle logarithmique"), key="echelle_log_finale",
                                    help=t("La valeur finale suit une loi log-normale (rendements composés) : en échelle "
                                           "logarithmique, elle redevient une cloche symétrique."))
            graphique(gi.fig_distribution_finale(sim, echelle_log))
            html(ui.note(" ".join(lecture.lecture_valeur_finale(sim))))
        with droite, st.container(border=True):
            html(ui.titre_section(t("Comment lire cette projection ?")))
            st.markdown(t(
                "- Chaque scénario est un **futur possible**, tiré au hasard mais cohérent avec le "
                "rendement et le risque choisis.\n"
                "- La **médiane** n'est pas une prévision : c'est le milieu des possibles.\n"
                "- L'écart entre scénarios défavorable et favorable **grandit avec l'horizon** : "
                "c'est l'incertitude qui s'accumule.\n"
                "- La méthode **historique** conserve les vrais krachs du portefeuille ; la **loi "
                "normale** les sous-estime."
            ))
            html(ui.note(t("Une projection n'est pas une prévision : elle suppose que les hypothèses "
                           "se vérifient, ce qui n'est jamais garanti."), attention=True))

# ----------------------------------------------------------------------
# 8. Transactions
# ----------------------------------------------------------------------
if "Transactions" in onglets:
    with onglets["Transactions"]:
        vues_transactions.afficher(res, contenu, cible_portefeuille, session_compte)

# ======================================================================
# PIED DE PAGE
# ======================================================================
html(ui.pied_de_page(PIED_DE_PAGE))
