"""
vues_manuel.py — La page « Manuel et aide » : l'assistant « Poser une question »,
le sommaire du manuel, et le téléchargement du manuel complet. Et la bulle d'aide, en bas à droite de toutes les pages.

L'assistant cherche dans le manuel (src/manuel.py) : il fonctionne hors
connexion, n'envoie rien, et n'affiche que des fiches écrites à l'avance.
Les « chiffres » d'une fiche (Sharpe, volatilité…) sont ceux du dernier
portefeuille analysé, gardés en mémoire pour la session.
"""

from pathlib import Path

import streamlit as st

from . import interface as ui
from . import langues, manuel, navigation
from .affichage import cadre, html
from .interface import euros, nombre, pct
from .langues import t
from .vues_analyses import ANALYSES

DOSSIER_EXPORTS = Path(__file__).resolve().parent.parent / "docs" / "manuel"

# Valeurs du portefeuille qu'une fiche peut afficher (métadonnée « chiffres ») :
# clé -> (intitulé, où la lire dans les résultats, mise en forme)
CHIFFRES = {
    "valeur_actuelle": ("Valeur actuelle", ("resume", "valeur_actuelle"), "euros"),
    "montant_investi": ("Coût d'achat des titres détenus", ("resume", "montant_investi"), "euros"),
    "argent_investi": ("Argent investi", ("resume", "argent_investi"), "euros"),
    "argent_recupere": ("Déjà récupéré", ("resume", "argent_recupere"), "euros"),
    "gain_total": ("Gain réel", ("resume", "gain_total"), "euros_signe"),
    "rendement_reel": ("Gain en % de l'argent investi", ("resume", "rendement_reel"), "pct"),
    "dividendes": ("Dividendes et coupons", ("resume", "dividendes"), "euros"),
    "dividendes_bruts": ("Dividendes bruts", ("resume", "dividendes_bruts"), "euros"),
    "retenues": ("Retenues sur dividendes", ("resume", "retenues"), "euros"),
    "pv_latentes": ("Plus-values latentes", ("resume", "pv_latentes"), "euros_signe"),
    "effet_change": ("Dont effet change", ("resume", "effet_change"), "euros_signe"),
    "frais_totaux": ("Frais de courtage", ("resume", "frais_totaux"), "euros"),
    "twr_total": ("TWR total", ("indicateurs", "twr_total"), "pct"),
    "twr_annualise": ("TWR annualisé", ("indicateurs", "twr_annualise"), "pct"),
    "tri_annuel": ("Rendement par an (TRI)", ("indicateurs", "tri_annuel"), "pct"),
    "volatilite": ("Volatilité", ("indicateurs", "volatilite"), "pct_brut"),
    "max_drawdown": ("Pire baisse", ("indicateurs", "max_drawdown"), "pct"),
    "sharpe": ("Ratio de Sharpe", ("avances", "sharpe"), "nombre"),
    "sortino": ("Ratio de Sortino", ("avances", "sortino"), "nombre"),
    "beta": ("Bêta", ("avances", "beta"), "nombre"),
    "alpha": ("Alpha de Jensen", ("avances", "alpha"), "pct"),
    "tracking_error": ("Tracking error", ("avances", "tracking_error"), "pct_brut"),
    "var_historique": ("VaR historique", ("avances", "var_historique"), "pct_brut"),
    "var_parametrique": ("VaR loi normale", ("avances", "var_parametrique"), "pct_brut"),
    "var_cornish_fisher": ("VaR Cornish-Fisher", ("avances", "var_cornish_fisher"), "pct_brut"),
    "cvar": ("CVaR (Expected Shortfall)", ("avances", "cvar"), "pct_brut"),
    "asymetrie": ("Asymétrie", ("avances", "asymetrie"), "nombre"),
    "kurtosis": ("Kurtosis en excès", ("avances", "kurtosis"), "nombre"),
    "nb_titres": ("Titres en portefeuille", ("resume", "nb_lignes"), "entier"),
    "nb_operations": ("Opérations", ("transactions", None), "entier"),
}


def memoriser_chiffres(res):
    """Garde les valeurs brutes du portefeuille analysé (appelé par app.py après l'analyse)."""
    valeurs = {}
    for cle, (_, (bloc, champ), _) in CHIFFRES.items():
        try:
            valeurs[cle] = len(res[bloc]) if champ is None else float(res[bloc][champ])
        except Exception:
            continue
    st.session_state["chiffres_manuel"] = valeurs


def _formater(valeur, format_):
    if valeur != valeur:                              # NaN
        return t("n.d.")
    return {"euros": lambda v: euros(v), "euros_signe": lambda v: euros(v, signe=True),
            "pct": lambda v: pct(v), "pct_brut": lambda v: pct(v, signe=False),
            "nombre": lambda v: nombre(v), "entier": lambda v: f"{v:.0f}"}[format_](valeur)


EXEMPLES = ["Comment supprimer une opération ?", "Que veut dire le ratio de Sharpe ?", "D'où viennent les cours ?"]


def afficher():
    langue = langues.langue()
    chapitres = manuel.charger(langue)
    fiches = {f.ident: f for f in manuel.toutes_les_fiches(chapitres)}
    question = _poser_une_question(langue)
    ouverte = st.session_state.get("fiche_ouverte")          # fiche choisie dans « Voir aussi » ou dans la bulle d'aide
    if ouverte in fiches and not question:
        with cadre("reponse"):
            _fiche(fiches[ouverte], principale=True, lieu="ouverte")
    _sommaire(chapitres, len(fiches), langue)
    _sans_reponse()


def _poser_une_question(langue):
    """Le champ de recherche et la réponse. Renvoie la question posée ("" sinon)."""
    if "question_a_appliquer" in st.session_state:          # exemple cliqué / « Voir aussi » (tour précédent)
        st.session_state["question_aide"] = st.session_state.pop("question_a_appliquer")
    with cadre("question"):
        question = (st.text_input(t("Poser une question"), key="question_aide", placeholder=t("Par exemple : comment supprimer une opération ?")) or "").strip()
        if not question:
            with st.container(key="exemples_questions", horizontal=True):
                for exemple in EXEMPLES:
                    st.button(t(exemple), type="tertiary", key=f"exemple_{exemple}", on_click=_essayer, args=(t(exemple),))
            return ""
        resultat = manuel.repondre(question, langue)
        if resultat["reponse"] is not None:
            _fiche(resultat["reponse"], principale=True, lieu="reponse")
            if resultat["proches"]:
                _voir_aussi(resultat["proches"])
            if st.button(t("Ce n'est pas la réponse que je cherchais"), type="tertiary", key="pas_la_reponse",
                         help=t("Note la question (sur cet ordinateur) pour améliorer le manuel")):
                manuel.noter_sans_reponse(question)
                st.session_state["derniere_question_notee"] = question
                st.toast(t("Merci : la question est notée pour compléter le manuel."))
        else:
            st.info(t("Je n'ai pas trouvé de réponse sûre dans le manuel. Essayez d'autres mots, ou consultez "
                      "les fiches les plus proches ci-dessous. Votre question est notée (sur cet ordinateur "
                      "uniquement) pour compléter le manuel."))
            if st.session_state.get("derniere_question_notee") != question:
                manuel.noter_sans_reponse(question)
                st.session_state["derniere_question_notee"] = question
            if resultat["proches"]:
                _voir_aussi(resultat["proches"], titre=t("Fiches les plus proches"))
    return question


def _essayer(exemple):
    st.session_state["question_a_appliquer"] = exemple
    st.session_state.pop("fiche_ouverte", None)


def _sommaire(chapitres, nombre_de_fiches, langue):
    with cadre("sommaire_du_manuel"):
        titre, menu = st.columns([1, 1.2], vertical_alignment="center")
        with titre:
            html(ui.titre_section(t("Sommaire du manuel"), t("{c} chapitres, {f} fiches", c=len(chapitres), f=nombre_de_fiches)))
        if not chapitres:
            st.caption(t("Le manuel est introuvable (dossier docs/manuel)."))
            return
        choix = menu.selectbox(t("Chapitre"), range(len(chapitres)), format_func=lambda i: f"{i + 1}. {chapitres[i].titre}", key="chapitre_manuel", label_visibility="collapsed")
        if chapitres[choix].introduction:
            st.markdown(chapitres[choix].introduction)
        with st.container(key="fiches_du_chapitre"):
            for fiche in chapitres[choix].fiches:
                with st.expander(fiche.titre):
                    _fiche(fiche, principale=False)
        _telechargements(langue)


def _sans_reponse():
    sans_reponse = manuel.questions_sans_reponse()
    if sans_reponse:
        with st.expander(t("Questions restées sans réponse ({n})", n=len(sans_reponse))):
            st.caption(t("Notées sur cet ordinateur uniquement. Envoyez ce fichier au créateur du logiciel pour "
                         "compléter le manuel : chaque question ajoutée améliore l'assistant."))
            for date, texte in sans_reponse[:30]:
                st.markdown(f"- {date} : {texte}")
            st.download_button(t("Exporter les questions (CSV)"), data=manuel.JOURNAL.read_bytes(),
                               file_name="questions_sans_reponse.csv", mime="text/csv", key="export_questions")


def _fiche(fiche, principale=True, lieu=None):
    """Une fiche du manuel. lieu : où elle est affichée (réponse, fiche ouverte, sommaire) ; une même
    fiche peut figurer à deux endroits de la page, ses boutons doivent alors avoir des clés distinctes."""
    if principale:
        st.caption(fiche.chapitre)
        st.markdown(f"#### {fiche.titre}")
    st.markdown(manuel.texte_affiche(fiche))
    _chiffres(fiche)
    _bouton_aller(fiche, lieu or ("haut" if principale else "sommaire"))


def _chiffres(fiche):
    valeurs = st.session_state.get("chiffres_manuel") or {}
    lignes = [(CHIFFRES[c][0], _formater(valeurs[c], CHIFFRES[c][2])) for c in fiche.chiffres
              if c in CHIFFRES and c in valeurs]
    if lignes:
        texte = langues.enumere(f"{t(nom)} : {valeur}" if not langues.anglais() else f"{t(nom)}: {valeur}"
                           for nom, valeur in lignes)
        html(ui.note(t("Pour votre portefeuille : {valeurs}", valeurs=texte)))


def _aller(titre, detail=""):
    """Ouvre la page décrite par une fiche ; detail : l'analyse à montrer dans « Analyses avancées »."""
    navigation.aller(navigation.PAR_TITRE[titre].cle)
    st.session_state.pop("fiche_ouverte", None)
    analyse = next((cle for cle, (nom, _) in ANALYSES.items() if nom == detail), None)
    if analyse:
        st.session_state["analyse_avancee"] = analyse


def _destination(fiche):
    """(titre de la page, détail) si la fiche décrit une page du logiciel, autre que le manuel ; None sinon."""
    cible = manuel.destination(fiche)
    return cible if cible and cible[0] in navigation.PAR_TITRE and cible[0] != "Manuel et aide" else None


def _bouton_aller(fiche, lieu="haut"):
    cible = _destination(fiche)
    if cible:
        st.button(t("Ouvrir « {page} »", page=t(cible[1] or cible[0])), key=f"aller_{lieu}_{fiche.ident}", icon=":material/arrow_forward:", on_click=_aller, args=cible)


def _voir_aussi(proches, titre=None):
    st.caption(titre or t("Voir aussi"))
    for fiche in proches:
        if st.button(fiche.titre, type="tertiary", key=f"voir_{fiche.ident}"):
            st.session_state["fiche_ouverte"] = fiche.ident
            st.session_state["question_a_appliquer"] = ""
            st.rerun()


def _telechargements(langue):
    fichiers = [(DOSSIER_EXPORTS / f"Manuel_Portfolio_Tracker_{langue}.docx", "Word", "application/vnd."
                 "openxmlformats-officedocument.wordprocessingml.document"),
                (DOSSIER_EXPORTS / f"Manuel_Portfolio_Tracker_{langue}.pdf", "PDF", "application/pdf")]
    disponibles = [(f, nom, mime) for f, nom, mime in fichiers if f.exists()]
    if not disponibles:
        return
    colonnes = st.columns(len(disponibles) + 2)
    for colonne, (f, nom, mime) in zip(colonnes, disponibles):
        colonne.download_button(t("Manuel complet ({format})", format=nom), data=f.read_bytes(), file_name=f.name,
                                mime=mime, key=f"manuel_{nom}")


# ----------------------------------------------------------------------
# Bulle d'aide : bouton fixe en bas à droite de l'écran, sur toutes les pages
# ----------------------------------------------------------------------
HISTORIQUE_MAX = 5


def _ouvrir_dans_le_manuel(ident):
    navigation.aller("manuel")
    st.session_state["fiche_ouverte"] = ident
    st.session_state["question_a_appliquer"] = ""


def _choisir_dans_la_bulle(question=None, ident=None):
    """Clic sur une question précédente (question) ou sur une fiche proche (ident)."""
    st.session_state["bulle_courante"] = {"question": question, "fiche": ident}


def _pas_la_reponse(question):
    manuel.noter_sans_reponse(question)
    st.session_state["bulle_notee"] = question


def bulle():
    """Bouton « Aide » fixé en bas à droite (CSS : .st-key-bulle_aide) ; au clic, un petit panneau
    pour poser une question au manuel, sans quitter la page en cours."""
    langue = langues.langue()
    with st.container(key="bulle_aide"):
        with st.popover(t("Aide"), icon=":material/question_mark:", help=t("Poser une question sur le logiciel")):
            with st.container(key="bulle_contenu"):
                _contenu_bulle(langue)


def _contenu_bulle(langue):
    html(f'<div class="bulle-titre">{ui.escape(t("Une question ?"))}</div>'
         f'<div class="bulle-sous-titre">{ui.escape(t("Réponses tirées du manuel, hors connexion"))}</div>')
    with st.form("bulle_formulaire", clear_on_submit=True, border=False):
        saisie = st.text_input(t("Votre question"), key="bulle_question", label_visibility="collapsed",
                               placeholder=t("Par exemple : comment supprimer une opération ?"))
        envoyer = st.form_submit_button(t("Envoyer"), type="primary", width="stretch")
    historique = st.session_state.setdefault("bulle_historique", [])
    if envoyer and saisie and saisie.strip():
        question = saisie.strip()
        if question in historique:
            historique.remove(question)
        historique.insert(0, question)
        del historique[HISTORIQUE_MAX:]
        st.session_state["bulle_courante"] = {"question": question, "fiche": None}

    courante = st.session_state.get("bulle_courante")
    if courante:
        fiches = {f.ident: f for f in manuel.toutes_les_fiches(manuel.charger(langue))}
        if courante.get("fiche") in fiches:
            _reponse_bulle(fiches[courante["fiche"]], [], question=None)
        elif courante.get("question"):
            question = courante["question"]
            html(f'<div class="bulle-question">{ui.escape(question)}</div>')
            resultat = manuel.repondre(question, langue)
            if resultat["reponse"] is not None:
                _reponse_bulle(resultat["reponse"], resultat["proches"], question)
            else:
                st.caption(t("Je n'ai pas trouvé de réponse sûre dans le manuel. Essayez d'autres mots ou une "
                             "des fiches proches. Votre question est notée (sur cet ordinateur uniquement)."))
                if st.session_state.get("bulle_notee") != question:
                    _pas_la_reponse(question)
                _proches_bulle(resultat["proches"], t("Fiches les plus proches"))

    autres = [q for q in historique if not courante or q != courante.get("question")]
    if autres:
        st.caption(t("Vos questions précédentes"))
        for i, question in enumerate(autres):
            st.button(question, key=f"bulle_hist_{i}", type="tertiary", on_click=_choisir_dans_la_bulle,
                      args=(question, None))


def _reponse_bulle(fiche, proches, question):
    html(f'<div class="bulle-fiche">{ui.escape(fiche.titre)}</div>')
    resume, _ = manuel.resume_fiche(fiche)
    st.markdown(resume)
    _chiffres(fiche)
    gauche, droite = st.columns(2)
    gauche.button(t("Lire la fiche complète"), key=f"bulle_lire_{fiche.ident}", type="tertiary",
                  on_click=_ouvrir_dans_le_manuel, args=(fiche.ident,))
    cible = _destination(fiche)
    if cible:
        droite.button(t("Aller à l'écran"), key=f"bulle_aller_{fiche.ident}", type="tertiary", help=t(cible[1] or cible[0]), on_click=_aller, args=cible)
    _proches_bulle(proches, t("Voir aussi"))
    if question and st.session_state.get("bulle_notee") != question:
        st.button(t("Ce n'est pas la réponse que je cherchais"), key="bulle_pas_la_reponse", type="tertiary",
                  help=t("Note la question (sur cet ordinateur) pour améliorer le manuel"),
                  on_click=_pas_la_reponse, args=(question,))
    elif question:
        st.caption(t("Merci : la question est notée pour compléter le manuel."))


def _proches_bulle(proches, titre):
    if not proches:
        return
    st.caption(titre)
    for fiche in proches[:3]:
        st.button(fiche.titre, key=f"bulle_voir_{fiche.ident}", type="tertiary",
                  on_click=_choisir_dans_la_bulle, args=(None, fiche.ident))
