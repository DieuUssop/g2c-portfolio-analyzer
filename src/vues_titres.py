"""
vues_titres.py — Choisir un titre à l'écran, quand un code ou un nom en désigne plusieurs, ou aucun.

La recherche est dans src/reconnaissance.py ; ici, l'affichage : des boutons pour un titre, des listes pour plusieurs. Le choix
est retenu sur cet ordinateur (la question n'est posée qu'une fois). Jamais d'impasse : un titre sans cotation (société non
cotée, SCPI, fonds de salariés) est suivi au prix de l'opération.
"""

import streamlit as st

from . import cryptos, devises, places, reconnaissance
from . import interface as ui
from .affichage import cadre, html
from .langues import t, td


class TitreAChoisir(ValueError):
    """Un code qui désigne plusieurs titres, ou aucun : choix = les titres possibles (src/reconnaissance.py)."""

    def __init__(self, saisie, choix=()):
        self.saisie, self.choix = saisie, list(choix)
        super().__init__(t("Titre introuvable : {titre}. Indiquez son ticker Yahoo Finance (ex. MC.PA).", titre=saisie))


def bourse(choix):
    """« Paris, EUR » ; « cryptoactif, EUR » ; « Toronto, CAD, n'est plus coté »."""
    lieu = t("cryptoactif") if cryptos.est_une_crypto(choix["ticker"]) else td(places.VILLES.get(places.suffixe(choix["ticker"]), ""))
    return ", ".join(x for x in (lieu, choix.get("devise"), t("n'est plus coté") if choix.get("radie") else "") if x)


def libelle(choix):
    """« Accor SA (AC.PA, Paris, EUR) »."""
    return f"{choix['nom']} ({choix['ticker']}, {bourse(choix)})"


def question(saisie, choix):
    if len(choix) > 1:
        return t("« {titre} » désigne plusieurs titres. Lequel est le vôtre ?", titre=saisie)
    if choix:
        return t("« {titre} » : est-ce bien ce titre ?", titre=saisie)
    return t("{titres} : aucune cotation connue. Corrigez le code (ISIN ou ticker Yahoo Finance, ex. MC.PA), ou suivez ce titre "
             "au prix de l'opération ; vous mettrez son cours à jour quand vous voudrez.", titres=saisie)


def liste(choix, cle, icone=":material/arrow_forward:"):
    """Une ligne à cliquer par titre possible. Renvoie le titre cliqué, sinon None."""
    if not choix:
        return None
    clique = None
    with st.container(key=f"titres_possibles_{cle}"):
        for i, c in enumerate(choix):
            if st.button(f"{c['nom']}  :gray[{c['ticker']}, {bourse(c)}]", key=f"choix_{cle}_{i}", type="tertiary", icon=icone):
                clique = c
    return clique


def choisir(saisie, choix, cle, nom="", devise="", sans_cotation=True):
    """Un titre à préciser : une question, une ligne par titre possible, une recherche si aucun ne convient, et le suivi sans cotation.
    nom, devise : ce que le document écrit à côté du code. Renvoie (ticker, nom) au clic, sinon None."""
    html(ui.note(question(saisie, choix), attention=True))
    c = liste(choix, cle)
    if c:
        return retenir(saisie, c["ticker"], c["nom"], nom, devise)
    cherche = st.text_input(t("Un autre titre") if choix else t("Chercher ce titre"), placeholder=t("Nom, ticker ou ISIN"), key=f"autre_{cle}").strip()
    if len(cherche) > 1:
        trouves = reconnaissance.proposer(cherche)
        if not trouves:
            st.caption(t("Aucun titre connu pour « {texte} ».", texte=cherche))
        c = liste(trouves, f"{cle}_autre")
        if c:
            return retenir(saisie, c["ticker"], c["nom"], nom, devise)
    if sans_cotation and st.button(t("Suivre ce titre sans cotation"), icon=":material/edit_note:", key=f"suivre_{cle}"):
        return retenir(saisie, devises.ticker_non_cote(nom or saisie), nom or saisie, nom, devise)
    return None


def _titre_tape(texte):
    """((ticker, nom) ou None, message) pour un nom, un ticker ou un code ISIN tapé à la place des titres proposés."""
    r = reconnaissance.reconnaitre(texte)
    if r["statut"] not in ("à vérifier", "introuvable"):
        return (r["ticker"], r["nom"]), libelle(reconnaissance.un_choix(r["ticker"], r["nom"]))
    if r["choix"]:
        return None, t("« {texte} » désigne plusieurs titres, tapez le ticker du bon : {titres}.", texte=texte, titres=" ; ".join(libelle(c) for c in r["choix"][:4]))
    return None, t("Aucun titre connu pour « {texte} ».", texte=texte)


def _dans_le_fichier(titre):
    """« AC  AIR CANADA, 10 à 18,40 le 12/01/2026 » : le code, et de quoi reconnaître le titre."""
    exemple = titre.get("exemple")
    details = [titre["nom"] if titre["nom"] != titre["code"] else "",
               t("{quantite} à {prix} le {date}", quantite=ui.nombre_lisible(exemple["quantite"]), prix=ui.nombre_lisible(exemple["prix"]), date=f"{exemple['date']:%d/%m/%Y}")
               if exemple and exemple["type"] in ("ACHAT", "VENTE") else ""]
    details = ", ".join(x for x in details if x)
    return f"{titre['code']}  :gray[{details}]" if details else titre["code"]


def choisir_plusieurs(titres, cle, note=True):
    """Plusieurs titres à préciser : une liste par titre, le plus probable d'avance ; on peut aussi taper un autre nom, ticker ou ISIN.
    titres : [{"code", "nom", "devise", "choix", "exemple"}]. Renvoie {code: (ticker, nom)} quand l'utilisateur valide, sinon None."""
    sans = t("Suivre sans cotation, au prix de l'opération")
    if note:
        html(ui.note(t("Précisez ces titres : un même code ou un même nom peut en désigner plusieurs."), attention=True))
    reponses = {}
    with st.container(key=f"titres_a_choisir_{cle}"):
        for i, titre in enumerate(titres):
            saisie, nom = titre["code"], titre["nom"]
            options = {libelle(c): (c["ticker"], c["nom"]) for c in titre["choix"]} | {sans: (devises.ticker_non_cote(nom or saisie), nom or saisie)}
            reponse = st.selectbox(_dans_le_fichier(titre), list(options), key=f"liste_{cle}_{i}", accept_new_options=True,
                                   help=t("Choisissez le titre, ou tapez son nom, son ticker ou son code ISIN"))
            reponses[saisie], message = (options.get(reponse), "") if reponse in options or not reponse else _titre_tape(reponse)
            if message:
                st.caption(message)
    if st.button(t("Valider ces titres"), icon=":material/check:", key=f"valider_{cle}", type="secondary" if note else "primary", disabled=not all(reponses.values())):
        return {x["code"]: retenir(x["code"], *reponses[x["code"]], x["nom"], x["devise"]) for x in titres}
    return None


def preciser(lecture, brut, nom_fichier, importer, cle):
    """Fichier compris, à quelques titres près : il suffit de les nommer. Les réponses sont retenues et le fichier est relu.
    lecture : résultat de import_fichier.importer_automatiquement. Renvoie vrai si la question est posée."""
    if not lecture.get("titres"):
        return False
    with cadre("titres_a_preciser", cle):
        html(ui.titre_section(t("Quels sont ces titres ?"), t("{nom} est lu. Il reste à dire quel titre se cache derrière ces codes ; la réponse est retenue pour les prochains fichiers.", nom=nom_fichier)))
        if choisir_plusieurs(lecture["titres"], cle, note=False):
            getattr(importer, "clear", lambda *a: None)(brut)
            st.rerun()
    return True


def retenir(saisie, ticker, titre, nom="", devise=""):
    """Garde le choix pour les prochains fichiers, et le renvoie."""
    reconnaissance.retenir(saisie, ticker, titre, nom, devise)
    return ticker, titre
