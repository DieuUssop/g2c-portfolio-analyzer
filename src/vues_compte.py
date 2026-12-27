"""
vues_compte.py — L'espace personnel dans le tableau de bord : connexion,
création de compte, « Mes portefeuilles » et page « Mon compte ».

La session ouverte (et donc la clé de chiffrement) est gardée dans
st.session_state : elle n'existe qu'en mémoire, pour ce visiteur, et
disparaît à la déconnexion, à la fermeture de la page ou après 30 minutes
sans activité.
"""

import hashlib
import time
from pathlib import Path

import streamlit as st

from . import comptes, import_fichier, vues_titres
from . import interface as ui
from .affichage import cadre, choisir, html
from .langues import moment, t

INACTIVITE_MAX = 30 * 60          # secondes avant déconnexion automatique



def en_ligne():
    """Vrai sur Streamlit Community Cloud (le code y est installé dans /mount/src)."""
    return str(Path.cwd()).startswith("/mount/src")


def message(erreur):
    """Message d'une ErreurCompte, traduit."""
    if isinstance(erreur, comptes.ErreurCompte):
        return t(erreur.message, **erreur.valeurs)
    return str(erreur)


def session():
    """La session ouverte (ou None)."""
    return st.session_state.get("session_compte")


def deconnecter(raison=None):
    st.session_state.pop("session_compte", None)
    st.session_state.pop("page_compte", None)
    if raison:
        st.session_state["message_compte"] = raison


# ----------------------------------------------------------------------
# Barre latérale
# ----------------------------------------------------------------------
def barre_laterale():
    """Bloc « Mon espace » de la barre latérale. Renvoie la session ouverte (ou None)."""
    s = session()
    if s is not None and time.time() - s.derniere_activite > INACTIVITE_MAX:
        deconnecter(t("Déconnexion automatique après 30 minutes d'inactivité."))
        s = None
    if s is not None:
        s.derniere_activite = time.time()

    if st.session_state.get("message_compte"):
        st.info(st.session_state.pop("message_compte"))
    if s is not None:
        html(ui.compte_connecte(s.identifiant))
        a, b, _ = st.columns([4, 4, 1])
        if a.button(t("Mon compte"), type="tertiary", key="bouton_compte"):
            st.session_state["page_compte"] = not st.session_state.get("page_compte", False)
            st.session_state.pop("ajout_operations", None)
            st.rerun()
        if b.button(t("Déconnexion"), type="tertiary", key="bouton_deconnexion"):
            deconnecter()
            st.rerun()
        return s

    rangee = st.container(key="compte_invite", horizontal=True, vertical_alignment="center", horizontal_alignment="distribute")
    rangee.markdown(f'<div class="compte-invite">{t("Espace personnel")}</div>', unsafe_allow_html=True)
    if rangee.button(t("Se connecter"), type="tertiary", key="lien_connexion"):
        st.dialog(t("Espace personnel"))(_connexion)()
    return None


def _connexion():
    """Fenêtre « Espace personnel » : se connecter, ou créer un compte. Échap ou la croix la ferment sans rien changer."""
    if en_ligne():
        html(ui.note(t("Version en ligne de démonstration : les comptes et portefeuilles enregistrés ici "
                       "peuvent être effacés au redémarrage du site. Pour les conserver, utilisez "
                       "l'application sur votre ordinateur."), attention=True))
    creation = choisir(t("Action"), ["connexion", "creation"], "action_compte",
                       format_func=lambda a: t("J'ai un compte") if a == "connexion" else t("Créer un compte")) == "creation"
    with st.form("formulaire_compte", border=False):
        identifiant = st.text_input(t("Identifiant"), key="champ_identifiant")
        mot_de_passe = st.text_input(t("Mot de passe"), type="password", key="champ_mdp")
        confirmation = st.text_input(t("Confirmer le mot de passe"), type="password", key="champ_mdp2") if creation else None
        if creation:
            st.caption(t("Vos portefeuilles seront chiffrés avec votre mot de passe. S'il est oublié, ils "
                         "seront définitivement illisibles, y compris pour l'administrateur."))
        valider = st.form_submit_button(t("Créer mon compte") if creation else t("Se connecter"), type="primary", width="stretch")
    if not valider:
        return
    try:
        with st.spinner(t("Vérification...")):
            session_ouverte = comptes.creer_compte(identifiant, mot_de_passe, confirmation) if creation else comptes.connecter(identifiant, mot_de_passe)
    except comptes.ErreurCompte as erreur:
        st.error(message(erreur))
        return
    st.session_state["session_compte"] = session_ouverte
    try:                                                     # sauvegarde automatique chiffrée (une par semaine)
        if session_ouverte.sauvegarde_automatique():
            st.session_state["message_compte"] = t("Sauvegarde automatique de votre espace effectuée "
                                                   "(« Mon compte » › « Sauvegardes »).")
    except Exception:
        pass
    try:                                                     # mode clair / nuit choisi lors d'une visite précédente
        preference = session_ouverte.preference("theme")
        if preference:
            st.session_state["theme_a_appliquer"] = preference
    except Exception:
        pass
    st.rerun()


def bouton_enregistrer(s, contenu, nom_propose):
    """Juste sous l'envoi de fichier : enregistrer le portefeuille lu dans l'espace personnel
    (le fichier est enregistré au format du projet, après lecture et conversion)."""
    if s is None:
        return
    empreinte = hashlib.md5(contenu).hexdigest()
    deja = st.session_state.setdefault("deja_enregistres", {})
    with cadre("compte"):
        if empreinte in deja:
            st.success(t("« {nom} » est enregistré dans votre espace (chiffré).", nom=deja[empreinte]))
            return
        st.markdown(f"**{t('Enregistrer dans mon espace')}**")
        nom = st.text_input(t("Nom du portefeuille"), value=nom_propose, key="nom_a_enregistrer")
        enveloppe = st.selectbox(t("Type de compte"), [None] + comptes.ENVELOPPES, key="enveloppe_a_enregistrer",
                                 format_func=lambda e: t("— (à préciser plus tard)") if e is None else t(e),
                                 help=t("PEA, compte-titres (CTO), assurance-vie : affiché dans la vue « Tous mes comptes »"))
        if st.button(t("Enregistrer"), type="primary", width="stretch", key="bouton_enregistrer"):
            identifiant = s.enregistrer(nom, contenu)
            if enveloppe:
                s.definir_enveloppe(identifiant, enveloppe)
            deja[empreinte] = nom.strip() or nom_propose
            st.rerun()


# ----------------------------------------------------------------------
# Page « Mon compte »
# ----------------------------------------------------------------------
def page_compte(s, importer=None):
    html(ui.entete(t("Mon compte"), t("Vos portefeuilles sont chiffrés avec votre mot de passe : personne d'autre ne peut les lire")))

    # 0. Ajouter un portefeuille (CSV ou Excel, lu automatiquement)
    with cadre("ajouter_un_portefeuille"):
        html(ui.titre_section(t("Ajouter un portefeuille"), t("Fichier CSV, Excel ou PDF, de n'importe quel format")))
        fichier = st.file_uploader(t("Fichier à enregistrer"), type=["csv", "xlsx", "pdf"], key="ajout_compte",
                                   label_visibility="collapsed")
        if fichier is not None and importer is not None:
            brut = fichier.getvalue()
            empreinte = hashlib.md5(brut).hexdigest()
            deja = st.session_state.setdefault("deja_ajoutes", {})
            if empreinte in deja:
                st.success(t("« {nom} » est enregistré dans votre espace (chiffré).", nom=deja[empreinte]),
                           icon=":material/lock:")
            else:
                with st.spinner(t("Lecture du fichier et vérification des prix avec les cours du marché...")):
                    auto = importer(brut)
                if auto["sur"]:
                    nom = st.text_input(t("Nom du portefeuille"), value=Path(fichier.name).stem, key="nom_ajout")
                    st.caption(t("{n} opération(s) reconnue(s).", n=len(auto["transactions"])))
                    if st.button(t("Enregistrer"), type="primary", icon=":material/lock:", key="bouton_ajout"):
                        s.enregistrer(nom, import_fichier.en_csv(auto["transactions"]))
                        deja[empreinte] = nom.strip() or Path(fichier.name).stem
                        st.rerun()
                elif not vues_titres.preciser(auto, brut, fichier.name, importer, f"compte_{empreinte[:12]}"):
                    st.warning(t("Ce fichier n'a pas pu être lu automatiquement. Envoyez-le depuis la barre "
                                 "latérale (« Importer un relevé ») : l'assistant d'import vous guidera, "
                                 "puis le bouton « Enregistrer dans mon espace » apparaîtra sous l'envoi."))

    # 1. Mes portefeuilles
    with cadre("mes_portefeuilles"):
        html(ui.titre_section(t("Mes portefeuilles")))
        portefeuilles = s.lister()
        if not portefeuilles:
            st.caption(t("Aucun portefeuille enregistré pour l'instant : ajoutez-en un ci-dessus."))
        for n, p in enumerate(portefeuilles):
            if n:
                st.divider()
            _portefeuille(s, p)

    # 1 bis. Sauvegardes automatiques
    with cadre("sauvegardes"):
        html(ui.titre_section(t("Sauvegardes"), t("Une copie chiffrée de tout votre espace chaque semaine, à la "
                                                  "connexion ; les {n} dernières sont gardées",
                                                  n=comptes.SAUVEGARDES_MAX)))
        sauvegardes = s.sauvegardes()
        if st.button(t("Sauvegarder maintenant"), icon=":material/backup:", key="sauvegarder_maintenant"):
            s.sauvegarder()
            st.rerun()
        if not sauvegardes:
            st.caption(t("Aucune sauvegarde pour l'instant."))
        for sv in sauvegardes:
            a, b = st.columns([4, 1.4], vertical_alignment="center")
            a.markdown(t("**{date}** : {n} portefeuille(s)", date=moment(sv["date"]), n=sv["portefeuilles"]))
            if b.button(t("Restaurer"), icon=":material/restore:", key=f"rest_{sv['id']}", width="stretch"):
                confirmer(t("Revenir à la sauvegarde du {date} ?", date=moment(sv["date"])), t("Votre espace reprend l'état de ce jour-là. L'état actuel est d'abord sauvegardé : vous pourrez y revenir."),
                          t("Restaurer"), lambda sv=sv: _restaurer(s, sv), danger=False)
        html(ui.note(t("Les sauvegardes restent sur cet ordinateur, dans le dossier de votre compte. Pour vous protéger "
                       "d'une panne du disque, téléchargez aussi vos portefeuilles (bouton « Télécharger »).")))

    # 2. Mot de passe, suppression du compte
    gauche, droite = st.columns(2, gap="medium")
    with gauche, cadre("mot_de_passe"):
        html(ui.titre_section(t("Changer de mot de passe"), t("Vos portefeuilles sont rechiffrés avec le nouveau")))
        with st.form("formulaire_mdp", border=False):
            ancien = st.text_input(t("Mot de passe actuel"), type="password")
            nouveau = st.text_input(t("Nouveau mot de passe"), type="password")
            confirmation = st.text_input(t("Confirmer le mot de passe"), type="password")
            if st.form_submit_button(t("Changer de mot de passe")):
                try:
                    with st.spinner(t("Vérification...")):
                        s.changer_mot_de_passe(ancien, nouveau, confirmation)
                    st.success(t("Mot de passe modifié."))
                except comptes.ErreurCompte as erreur:
                    st.error(message(erreur))
    with droite, cadre("supprimer_compte"):
        html(ui.titre_section(t("Supprimer mon compte"), t("Le compte et tous ses portefeuilles sont effacés pour de bon (droit à l'effacement, RGPD)")))
        with st.form("formulaire_suppression", border=False), st.container(key="danger_compte"):
            mdp = st.text_input(t("Mot de passe"), type="password")
            if st.form_submit_button(t("Supprimer mon compte")):
                try:
                    s.supprimer_compte(mdp)
                    deconnecter(t("Compte et données supprimés."))
                    st.rerun()
                except comptes.ErreurCompte as erreur:
                    st.error(message(erreur))


def _portefeuille(s, p):
    """Un portefeuille enregistré : son nom et son type, qui se changent sur place, puis ce qu'on peut en faire."""
    a, b = st.columns([3, 2], vertical_alignment="bottom")
    nouveau_nom = a.text_input(t("Nom"), value=p["nom"], key=f"nom_{p['id']}")
    if nouveau_nom.strip() and nouveau_nom != p["nom"]:
        s.renommer(p["id"], nouveau_nom)
        st.rerun()
    types = [None] + comptes.ENVELOPPES
    enveloppe = b.selectbox(t("Type de compte"), types, index=types.index(p.get("enveloppe")), key=f"env_{p['id']}", format_func=lambda e: t("À préciser") if e is None else t(e))
    if enveloppe != p.get("enveloppe"):
        s.definir_enveloppe(p["id"], enveloppe)
        st.rerun()
    st.caption(t("{n} opération(s), modifié le {date}", n=p["operations"], date=moment(p["maj"])))
    with st.container(key=f"actions_portefeuille_{p['id']}", horizontal=True):
        if st.button(t("Ajouter des opérations"), icon=":material/playlist_add:", key=f"ajout_{p['id']}"):
            from . import vues_mouvements
            vues_mouvements.ouvrir({"type": "perso", "id": p["id"], "nom": p["nom"], "contenu": s.lire(p["id"])})
            st.rerun()
        st.download_button(t("Télécharger"), data=s.lire(p["id"]), file_name=f"{p['nom']}.csv", mime="text/csv", icon=":material/download:", key=f"dl_{p['id']}")
        if p.get("precedente") and st.button(t("Annuler la dernière modification"), icon=":material/undo:", key=f"annuler_{p['id']}",
                                             help=t("Revenir à la version du {date}", date=moment(p["precedente"].get("maj", "")))):
            s.annuler_dernier_ajout(p["id"])
            st.rerun()
        with st.container(key=f"danger_{p['id']}", width="content"):
            if st.button(t("Supprimer"), icon=":material/delete:", key=f"sup_{p['id']}"):
                confirmer(t("Supprimer « {nom} » ?", nom=p["nom"]), t("Ses {n} opération(s) sont effacées de votre espace. Pour en garder une copie, téléchargez d'abord le portefeuille.", n=p["operations"]),
                          t("Supprimer le portefeuille"), lambda: s.supprimer(p["id"]))
    journal = s.journal(p["id"])
    if journal:
        from .vues_transactions import ACTIONS_JOURNAL
        with st.expander(t("Journal des modifications ({n})", n=len(journal)), icon=":material/history:"):
            html(ui.tableau([t("Date"), t("Modification")], [(moment(j["date"]), t(ACTIONS_JOURNAL.get(j["action"], j["action"]), n=j["n"], operations=j["operations"])) for j in journal[:15]], textes=2))


def confirmer(titre, texte, verbe, action, danger=True):
    """Fenêtre de confirmation : elle nomme ce qui va changer ; « Annuler » en premier, puis le verbe de l'action."""
    def fenetre():
        st.write(texte)
        annuler, agir = st.columns(2)
        if annuler.button(t("Annuler"), key="confirmation_annuler", width="stretch"):
            st.rerun()
        with agir, st.container(key="danger_confirmation" if danger else "confirmation"):
            if st.button(verbe, key="confirmation_agir", type="secondary" if danger else "primary", width="stretch"):
                try:
                    action()
                except comptes.ErreurCompte as erreur:
                    st.error(message(erreur))
                    return
                st.rerun()
    st.dialog(titre)(fenetre)()


def _restaurer(s, sauvegarde):
    from .analyse import oublier_resultats
    s.restaurer(sauvegarde["id"])
    st.session_state["message_compte"] = t("Sauvegarde du {date} restaurée.", date=moment(sauvegarde["date"]))
    st.cache_data.clear()
    oublier_resultats()
