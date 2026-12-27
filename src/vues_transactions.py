"""
vues_transactions.py — La page « Transactions » : le journal des opérations, et la modification (suppression ou correction)
de n'importe laquelle. Aussi : les encadrés qui corrigent le fichier (divisions, titres à vérifier, titres sans cotation).

Ce qui est modifié, c'est le FICHIER du portefeuille lui-même (format du projet :
date, type, ticker, nom, quantité, prix dans la devise de cotation, frais),
pas le tableau converti en euros affiché par ailleurs.

Selon l'origine du portefeuille :
    - espace personnel : réenregistré chiffré ; la version précédente est gardée
      (bouton « Annuler la dernière modification ») ;
    - fichier envoyé sans compte ou portefeuille d'exemple : modification valable
      pour la session, fichier corrigé proposé au téléchargement.

Appelé par app.py : vues_transactions.afficher(res, contenu, cible, session_compte).
"""

import pandas as pd
import streamlit as st

from . import composants, comptes, langues, mouvements, reconnaissance
from . import interface as ui
from .affichage import cadre, colonne_nombre, html, tableau_a_remplir
from .devises import devise_par_suffixe
from .interface import euros, nombre
from .langues import moment, t, td

TYPES_AFFICHES = ["ACHAT", "VENTE", "DIVIDENDE", "VERSEMENT", "RETRAIT", "FRAIS", "SOLDE", "COURS"]


def montant_total(transactions):
    """Montant total de chaque opération, en euros, signé comme sur le compte (+ encaissé, − payé) :
    achat −(quantité × prix + frais) ; vente +(quantité × prix − frais) ; dividende +(montant − retenues) ;
    versement +montant ; retrait et frais de compte −montant."""
    q, p, f, ty = transactions["quantite"], transactions["prix"], transactions["frais"], transactions["type"]
    montant = pd.Series(0.0, index=transactions.index)
    montant[ty == "ACHAT"] = -(q * p + f)[ty == "ACHAT"]
    montant[ty == "VENTE"] = (q * p - f)[ty == "VENTE"]
    montant[ty == "DIVIDENDE"] = (p - f)[ty == "DIVIDENDE"]
    montant[ty == "VERSEMENT"] = p[ty == "VERSEMENT"]
    montant[ty.isin(["RETRAIT", "FRAIS"])] = -p[ty.isin(["RETRAIT", "FRAIS"])]
    return montant


def avec_especes(res):
    """Opérations sur titres (en euros) + mouvements d'espèces (versements, retraits, frais de compte)."""
    transactions = res["transactions"]
    especes = res.get("especes")
    if especes is not None and len(especes):
        transactions = pd.concat([transactions, especes[[c for c in especes.columns if c in transactions.columns]]],
                                 ignore_index=True)
    return transactions


def afficher(res, contenu, cible, session_compte):
    """cible : {"type": "perso", "id", "nom"} ou {"type": "session", "origine", "nom"}."""
    transactions, modifiable = avec_especes(res), cible.get("type") != "consolide"
    if st.session_state.get("message_transactions"):
        st.success(st.session_state.pop("message_transactions"))
    edition = st.session_state.get("edition_operations", False) and modifiable
    if edition:
        with cadre("modifier_operations"):
            tete, bouton = st.columns([3, 1], vertical_alignment="center")
            with tete:
                html(ui.titre_section(t("Modifier les opérations"), t("Supprimer ou corriger n'importe quelle opération du portefeuille")))
            bouton.button(t("Terminer"), width="stretch", key="bouton_edition_operations", on_click=_basculer_edition)
            types = set(transactions["type"]) | set(mouvements.lire(contenu)["type"])       # les cours saisis se corrigent aussi ici
            gauche, droite = st.columns(2)
            presents = [ty for ty in TYPES_AFFICHES if ty in types]
            choix_types = gauche.multiselect(t("Type"), presents, format_func=td, placeholder=t("Tous les types")) or presents
            choix_titres = droite.multiselect(t("Titres"), sorted(transactions["nom"].unique()), placeholder=t("Tous les titres"))
            _edition(contenu, cible, session_compte, transactions, choix_types, choix_titres)
        return
    composants.operations(transactions, montant_total(transactions))
    if modifiable:
        _bouton_annuler(cible, session_compte)
    _journal(cible, session_compte)


def bouton_modifier():
    """Dans l'en-tête de la page (app.py), tant qu'on ne modifie pas déjà."""
    if not st.session_state.get("edition_operations", False):
        st.button(t("Modifier les opérations"), key="bouton_edition_operations", icon=":material/edit:", on_click=_basculer_edition,
                  help=t("Supprimer ou corriger n'importe quelle opération du portefeuille"))


def _basculer_edition():
    st.session_state["edition_operations"] = not st.session_state.get("edition_operations", False)


# ----------------------------------------------------------------------
# Modification : supprimer ou corriger
# ----------------------------------------------------------------------
def _edition(contenu, cible, session_compte, transactions, choix_types, choix_titres):
    source = mouvements.lire(contenu)
    noms = dict(zip(transactions["ticker"], transactions["nom"]))         # noms complets (référentiel)
    source["nom"] = [n if str(n).strip() else noms.get(tk, tk) for n, tk in zip(source["nom"], source["ticker"])]
    filtre = source["type"].isin(choix_types)
    if choix_titres:
        filtre &= source["nom"].isin(choix_titres) | source["ticker"].map(noms).isin(choix_titres)
    vue = source[filtre].sort_values("date", ascending=False)

    if cible["type"] == "perso":
        html(ui.note(t("Les modifications seront enregistrées dans votre espace (chiffré). La version actuelle est "
                       "conservée : vous pourrez revenir en arrière.")))
    else:
        html(ui.note(t("Portefeuille hors de votre espace : les modifications valent pour cette session. Le fichier "
                       "corrigé pourra être téléchargé.")))
    st.caption(t("Cochez « Supprimer » ou modifiez directement la date, la quantité, le prix ou les frais. "
                 "Le prix est celui de la devise de cotation du titre."))

    tableau = vue.assign(supprimer=False, devise=["EUR" if tk == "ESPECES" else devise_par_suffixe(tk) for tk in vue["ticker"]],
                         type_affiche=vue["type"].map(td))
    tableau = tableau[["supprimer", "date", "type_affiche", "ticker", "nom", "quantite", "prix", "devise", "frais"]]
    edite = tableau_a_remplir(
        tableau, ["quantite", "prix", "frais"], key=f"editeur_operations_{cible.get('id') or cible.get('origine')}",
        disabled=["type_affiche", "ticker", "nom", "devise"],
        column_config={
            "supprimer": st.column_config.CheckboxColumn(t("Supprimer"), default=False, width=112),
            "date": st.column_config.DateColumn("Date", format="DD MMM YYYY" if langues.anglais() else "DD/MM/YYYY", width=100),
            "type_affiche": st.column_config.TextColumn(t("Type"), width=100),
            "ticker": st.column_config.TextColumn("Ticker", width=85),
            "nom": st.column_config.TextColumn(t("Titre"), width=140),
            "quantite": colonne_nombre(t("Quantité"), width=95),
            "prix": colonne_nombre(t("Prix"), width=90, help=t("Dans la devise de cotation du titre")),
            "devise": st.column_config.TextColumn(t("Devise"), width=70),
            "frais": colonne_nombre(t("Frais"), width=80),
        },
    )
    nouveau, supprimees, corrections = mouvements.appliquer_modifications(source, edite)
    nb_corrigees = len({c["ligne"] for c in corrections})
    if supprimees.empty and not corrections:
        st.caption(t("Aucune modification pour l'instant."))
        _bouton_annuler(cible, session_compte)
        return

    # Récapitulatif
    html(ui.titre_section(t("Récapitulatif"), t("{s} suppression(s), {c} correction(s)", s=len(supprimees),
                                                    c=nb_corrigees)))
    lignes = []
    for _, l in supprimees.iterrows():
        lignes.append([t("Supprimée"), _decrire(l)])
    libelles = {"date": t("date"), "quantite": t("quantité"), "prix": t("prix"), "frais": t("frais")}
    for c in corrections:
        l = source.loc[c["ligne"]]
        lignes.append([t("Corrigée"), _decrire(l) + ", " + t("{champ} : {avant} → {apres}", champ=libelles[c["champ"]],
                                                             avant=_valeur(c["avant"]), apres=_valeur(c["apres"]))])
    from html import escape
    from .lecture import tableau_html
    html(tableau_html([t("Action"), t("Opération")], [[escape(a), escape(b)] for a, b in lignes], droite_a_partir_de=9))

    # Contrôles : vente à découvert, date future, quantité ou prix nul
    alertes = mouvements.controler(nouveau)
    bloquantes = [a for a in alertes if a["bloquant"]]
    for a in bloquantes:
        st.error(t(a["message"], **a["valeurs"]))
    if any("Vente de" in a["message"] for a in bloquantes):
        st.caption(t("Si vous supprimez un achat, supprimez aussi la ou les ventes qui en dépendent (même titre, "
                     "date postérieure)."))
    # Solde des espèces : une correction ne doit pas le faire passer sous 0 €
    info, taux = st.session_state.get("devises_taux", ({}, {}))
    probleme = mouvements.controler_solde(nouveau, info, taux)
    if probleme is not None and mouvements.controler_solde(source, info, taux) is None:
        st.error(message_solde_insuffisant(probleme) + " " + t("Annulez cette modification ou indiquez d'abord le "
                                                               "solde disponible avec le crayon de la case « Solde espèces »."))
        bloquantes = bloquantes + [{"message": "solde"}]
    disparus = mouvements.titres_disparus(source, nouveau)
    if disparus and not bloquantes:
        st.warning(t("Après cette modification, ces titres ne sont plus détenus : {titres}.",
                     titres=", ".join(noms.get(tk, tk) for tk in disparus)))
    if nouveau.empty:
        st.error(t("Le portefeuille ne peut pas être vide : gardez au moins une opération."))
        bloquantes = bloquantes + [{"message": "vide"}]

    a, b, _ = st.columns([2, 1, 2])
    confirme = a.checkbox(t("Je confirme ces modifications"), key="confirmer_modifications", disabled=bool(bloquantes))
    if a.button(t("Enregistrer les modifications"), type="primary", disabled=bool(bloquantes) or not confirme,
                key="enregistrer_modifications", width="stretch"):
        _enregistrer(nouveau, contenu, cible, session_compte, len(supprimees), nb_corrigees)
    if b.button(t("Tout annuler"), key="abandonner_modifications", width="stretch"):
        st.session_state.pop(f"editeur_operations_{cible.get('id') or cible.get('origine')}", None)
        st.session_state["edition_operations"] = False
        st.rerun()


def _decrire(ligne):
    date = pd.Timestamp(ligne["date"]).strftime("%d/%m/%Y")
    combien = ui.nombre_lisible(ligne["quantite"]) + " " if ligne["quantite"] else ""
    return f"{date}, {td(ligne['type'])}, {combien}{ligne['nom'] or ligne['ticker']}"


def _valeur(v):
    if isinstance(v, pd.Timestamp):
        return v.strftime("%d/%m/%Y")
    return ui.nombre_lisible(float(v))


def _enregistrer(nouveau, contenu_actuel, cible, session_compte, nb_supprimees, nb_corrigees):
    if cible.get("type") == "consolide":
        return
    contenu = mouvements.en_csv(nouveau)
    if cible["type"] == "perso" and session_compte is not None:
        session_compte.enregistrer(cible["nom"], contenu, identifiant=cible["id"], garder_precedente=True)
        message = t("Portefeuille « {nom} » modifié : {s} suppression(s), {c} correction(s). « Annuler la dernière "
                    "modification » permet de revenir en arrière.", nom=cible["nom"], s=nb_supprimees, c=nb_corrigees)
    else:
        st.session_state["fusion_session"] = {"origine": cible["origine"], "contenu": contenu, "nom": cible["nom"],
                                              "precedent": contenu_actuel}
        message = t("Modifications appliquées pour cette session : {s} suppression(s), {c} correction(s). "
                    "Téléchargez le fichier mis à jour pour le garder.", s=nb_supprimees, c=nb_corrigees)
    st.session_state["message_compte"] = message
    st.session_state["message_transactions"] = message
    st.session_state["edition_operations"] = False
    st.rerun()


ACTIONS_JOURNAL = {"creation": "Création ({operations} opérations)", "ajout": "Ajout de {n} opération(s)",
                   "suppression": "Suppression de {n} opération(s)", "modification": "Correction d'opérations",
                   "annulation": "Annulation de la dernière modification", "restauration": "Restauration d'une sauvegarde"}


def _journal(cible, session_compte):
    """Journal des modifications d'un portefeuille de l'espace personnel (replié)."""
    if cible.get("type") != "perso" or session_compte is None:
        return
    lignes = session_compte.journal(cible["id"])
    if not lignes:
        return
    with st.expander(t("Journal des modifications ({n})", n=len(lignes)), icon=":material/history:"):
        html(ui.tableau([t("Date"), t("Modification"), t("Opérations après")], [(moment(j["date"]), t(ACTIONS_JOURNAL.get(j["action"], j["action"]), n=j["n"], operations=j["operations"]), j["operations"]) for j in lignes], textes=2))
        st.caption(t("« Annuler la dernière modification » peut être répété : jusqu'à {n} versions précédentes "
                     "sont gardées (chiffrées).", n=comptes.VERSIONS_MAX))


def _bouton_annuler(cible, session_compte):
    """« Annuler la dernière modification » : version précédente du portefeuille."""
    if cible["type"] == "perso" and session_compte is not None:
        fiche = next((p for p in session_compte.lister() if p["id"] == cible["id"]), None)
        if fiche and fiche.get("precedente"):
            if st.button(t("Annuler la dernière modification"), key="annuler_modif_transactions",
                         help=t("Revenir à la version du {date}", date=moment(fiche["precedente"].get("maj", "")))):
                session_compte.annuler_derniere_modification(cible["id"])
                st.session_state["edition_operations"] = False
                st.rerun()
    else:
        fusion = st.session_state.get("fusion_session")
        if fusion and fusion.get("origine") == cible.get("origine") and fusion.get("precedent") is not None:
            if st.button(t("Annuler la dernière modification"), key="annuler_modif_session"):
                import hashlib
                if hashlib.md5(fusion["precedent"]).hexdigest()[:12] == cible.get("origine"):
                    st.session_state.pop("fusion_session")           # retour au fichier d'origine
                else:
                    fusion["contenu"], fusion["precedent"] = fusion["precedent"], None
                st.session_state["edition_operations"] = False
                st.rerun()


# ----------------------------------------------------------------------
# Effet marché et effet change (titres cotés hors zone euro)
# ----------------------------------------------------------------------
def effet_change(tableau, positions):
    """Plus-value latente des titres en devise, séparée en effet marché et effet change."""
    lignes = tableau.join(positions[["nom"]]).reset_index()
    total_change, total_marche = lignes["effet_change"].sum(), lignes["effet_marche"].sum()
    with st.expander(t("Titres en devise : effet du change {change}, effet des marchés {marche}", change=euros(total_change, signe=True),
                       marche=euros(total_marche, signe=True)), icon=":material/currency_exchange:"):
        html(ui.tableau([t("Titre"), t("Devise"), t("Taux à l'achat"), t("Taux actuel"), t("Effet marché"), t("Effet change"), t("+/- value")],
                        [(x["nom"], x["devise"], nombre(x["taux_achat"], 4), nombre(x["taux_actuel"], 4), euros(x["effet_marche"], signe=True), euros(x["effet_change"], signe=True), euros(x["pv_latente"], signe=True))
                         for _, x in lignes.sort_values("pv_latente", ascending=False).iterrows()], textes=2, teintes=(4, 5, 6), haut=True))
        st.caption(t("Effet change = quantité × cours en devise × (1 / taux actuel − 1 / taux à l'achat). "
                     "Une devise qui baisse face à l'euro (taux qui monte) donne un effet change négatif."))


# ----------------------------------------------------------------------
# Opérations sur titres : divisions d'actions non appliquées, titres reçus sans prix (scission)
# ----------------------------------------------------------------------
def _sauver(nouveau, contenu_actuel, cible, session_compte, message):
    if cible.get("type") == "consolide":                 # vue « Tous mes comptes » : lecture seule
        st.warning(t("Vue « Tous mes comptes » : choisissez le compte concerné pour le modifier."))
        return
    contenu = mouvements.en_csv(nouveau)
    if cible["type"] == "perso" and session_compte is not None:
        session_compte.enregistrer(cible["nom"], contenu, identifiant=cible["id"], garder_precedente=True)
    else:
        st.session_state["fusion_session"] = {"origine": cible["origine"], "contenu": contenu, "nom": cible["nom"],
                                              "precedent": contenu_actuel}
        message += " " + t("Téléchargez le fichier mis à jour pour le garder.")
    st.session_state["message_compte"] = message
    st.session_state["message_transactions"] = message
    st.rerun()


def proposer_divisions(divisions, contenu, cible, session_compte):
    """Divisions d'actions connues de Yahoo Finance que le fichier n'a pas prises en compte :
    explication et bouton pour ajuster les opérations antérieures (après confirmation)."""
    par_titre = {}
    for d in divisions:
        par_titre.setdefault(d["ticker"], []).append(d)
    for ticker, liste in par_titre.items():
        with cadre("division", ticker):
            html(ui.titre_section(t("Division ou regroupement d'actions détecté"), f"{liste[0]['nom']} ({ticker})"))
            for d in liste:
                parite = (t("1 ancienne → {n} nouvelles", n=f"{d['facteur']:g}") if d["facteur"] > 1
                          else t("{n} anciennes → 1 nouvelle", n=f"{1 / d['facteur']:g}"))
                if d.get("deduite"):
                    st.write(t("{nature} constaté d'après les cours (date exacte inconnue) : {parite}, {n} opération(s) "
                               "à convertir, jusqu'au {date}.",
                               nature=t("Division") if d["facteur"] > 1 else t("Regroupement"), parite=parite,
                               n=d["operations"], date=(d["date"] - pd.Timedelta(days=1)).strftime("%d/%m/%Y")))
                else:
                    st.write(t("{nature} le {date} : {parite} ({n} opération(s) antérieure(s)).",
                               nature=t("Division") if d["facteur"] > 1 else t("Regroupement"),
                               date=d["date"].strftime("%d/%m/%Y"), parite=parite, n=d["operations"]))
            st.caption(t("Vos prix d'achat d'avant cette date sont dans les anciennes unités, alors que les cours de "
                         "Yahoo Finance sont ajustés : quantités, valeur et plus-values sont faussées. Ajuster convertit "
                         "ces opérations (quantité × facteur, prix ÷ facteur) ; le montant investi ne change pas."))
            if st.button(t("Ajuster les opérations de {ticker}", ticker=ticker), type="primary",
                         key=f"division_{ticker}", icon=":material/call_split:"):
                tableau, total = contenu, 0
                for d in liste:
                    tableau, n = mouvements.appliquer_division(tableau, ticker, d["date"], d["facteur"])
                    total += n
                _sauver(tableau, contenu, cible, session_compte,
                        t("{n} opération(s) de {ticker} ajustée(s) (division d'actions).", n=total, ticker=ticker))


def alertes_titres(alertes):
    """Titres reçus sans prix d'achat (scission / spin-off, attribution gratuite) : signalés
    au lieu d'arrêter le calcul."""
    if not alertes:
        return
    lignes = []
    for a in alertes:
        if a["type"] == "pru_nul":
            lignes.append(t("{nom} ({ticker}) : {q} titre(s) détenu(s) sans prix d'achat (PRU de 0) : toute sa "
                            "valeur compte comme plus-value.", nom=a["nom"], ticker=a["ticker"], q=ui.nombre_lisible(a["quantite"])))
        elif a["type"] == "vente_sans_achat":
            lignes.append(t("{nom} ({ticker}) : vente de {q} titre(s) le {date} sans achat enregistré, comptés "
                            "reçus à un prix de revient nul.", nom=a["nom"], ticker=a["ticker"], q=ui.nombre_lisible(a["quantite"]),
                            date=a["date"].strftime("%d/%m/%Y")))
    html(ui.note(t("Titres reçus sans prix d'achat (scission, attribution gratuite ?)") + " : " + " ".join(lignes)
                 + " " + t("Pour un calcul juste, répartissez le prix de revient de la société d'origine entre les "
                           "deux titres selon la clé publiée par l'émetteur, avec « Modifier les opérations » dans "
                           "la page « Transactions »."), attention=True))


def cours_corriges(notes):
    """Historique de cours corrigé (regroupement non ajusté par Yahoo Finance) : on le dit."""
    for n in notes or []:
        html(ui.note(t("{ticker} : le cours fait un bond de ×{f} le {date} sans que Yahoo Finance l'ait ajusté "
                       "(regroupement d'actions). Les cours d'avant cette date ont été ramenés dans les nouvelles "
                       "unités pour les calculs.", ticker=n["ticker"], f=f"{n['facteur']:g}",
                       date=n["date"].strftime("%d/%m/%Y"))))


def operations_appliquees(notes):
    """Regroupements d'actions connus appliqués d'office aux calculs (ORPEA 1 000 pour 1…)."""
    for n in notes or []:
        html(ui.note(t(n["libelle"]) + ". " + t(
            "{nom} : {k} opération(s) d'avant cette date ramenée(s) dans les nouvelles unités pour les calculs "
            "(quantité × {f}, prix ÷ {f}). Votre fichier n'est pas modifié.",
            nom=n["nom"], k=n["operations"], f=f"{n['facteur']:g}")))


def valeurs_incoherentes(lignes):
    """Ligne qui vaut plus de 50 fois son prix de revient : sans doute une division ou un
    regroupement d'actions non appliqué."""
    for v in lignes or []:
        html(ui.note(t("{nom} ({ticker}) vaut {multiple:.0f} fois son prix de revient ({valeur} € pour {investi} € "
                       "investis). C'est presque toujours un regroupement ou une division d'actions non appliqué, "
                       "pas une vraie hausse : vérifiez la quantité détenue (avis d'opération sur titres de votre "
                       "courtier) et corrigez-la avec « Modifier les opérations » dans la page « Transactions ».",
                       nom=v["nom"], ticker=v["ticker"], multiple=v["multiple"],
                       valeur=f"{v['valeur']:,.0f}".replace(",", " "),
                       investi=f"{v['investi']:,.0f}".replace(",", " ")), attention=True))



# ----------------------------------------------------------------------
# Crayon du solde espèces (point de départ saisi à la main)
# ----------------------------------------------------------------------
def crayon_solde(res, contenu, cible, session_compte):
    """Le crayon de la case « Solde espèces » : saisir le solde disponible à une date.
    Il est enregistré dans le fichier du portefeuille (ligne SOLDE) ; les opérations postérieures le font
    ensuite varier automatiquement. « Revenir au calcul automatique » retire la saisie."""
    saisi = res.get("solde_saisi")
    with st.container(key="crayon_solde"), st.popover(t("Modifier"), icon=":material/edit:",
                                                       help=t("Indiquer vous-même le solde disponible sur le compte")):
        st.caption(t("Recopiez le solde disponible de votre relevé. Les achats, ventes, versements, retraits, "
                     "dividendes et frais POSTÉRIEURS à cette date le feront varier automatiquement."))
        actuel = res["resume"].get("solde_especes")
        with st.form("form_solde_especes", border=False):
            montant = st.number_input(t("Solde disponible (€)"), min_value=0.0, step=10.0, format="%.2f",
                                      value=float(saisi[1]) if saisi else max(0.0, float(actuel or 0.0)))
            date = st.date_input(t("à la date du"), value=saisi[0] if saisi else pd.Timestamp.today(),
                                 format="DD/MM/YYYY")
            enregistrer = st.form_submit_button(t("Enregistrer le solde"), type="primary")
        if enregistrer:
            nouveau = mouvements.avec_solde_saisi(contenu, montant, date)
            _sauver(nouveau, contenu, cible, session_compte,
                    t("Solde espèces enregistré : {montant} au {date}.", montant=ui.euros_cents(montant),
                      date=pd.Timestamp(date).strftime("%d/%m/%Y")))
        if saisi and st.button(t("Revenir au calcul automatique"), key="retirer_solde_saisi", type="tertiary"):
            _sauver(mouvements.sans_solde_saisi(contenu), contenu, cible, session_compte,
                    t("Solde saisi retiré : calcul d'après les versements et retraits."))


def message_solde_insuffisant(probleme):
    """Phrase « Solde insuffisant : … » (traduite)."""
    nature = {"ACHAT": t("l'achat de"), "RETRAIT": t("le retrait"), "FRAIS": t("les frais")}.get(
        probleme["type"], t("l'opération"))
    return t("Solde insuffisant : {nature} {titre} le {date} ({montant}) laisserait {solde} sur le compte.",
             nature=nature, titre=probleme["nom"] if probleme["type"] == "ACHAT" else "",
             date=probleme["date"].strftime("%d/%m/%Y"), montant=ui.euros_cents(probleme["montant"]),
             solde=ui.euros_cents(probleme["solde"]))



# ----------------------------------------------------------------------
# Titres sans cotation (société non cotée, SCPI, code inconnu de Yahoo Finance)
# ----------------------------------------------------------------------
def titres_sans_cotation(res, contenu, cible, session_compte):
    """Titres sans cours de bourse : le prix auquel ils comptent, depuis quand, et de quoi le mettre à jour."""
    suivis = res.get("sans_cotation") or {}
    if not suivis:
        return
    with cadre("sans_cotation"):
        html(ui.titre_section(t("Titres sans cotation ({n})", n=len(suivis)),
                              t("Aucun cours de bourse trouvé : ils comptent au dernier prix connu, que vous pouvez mettre à jour")))
        for ticker, (date, cours, saisi) in suivis.items():
            nom, devise = res["positions"].loc[ticker, "nom"], devise_par_suffixe(ticker)
            gauche, droite = st.columns([3, 1], vertical_alignment="center")
            gauche.markdown(t("**{nom}** compte à {cours} {devise}, {origine} du {date}", nom=nom, cours=ui.nombre_lisible(cours, max(4, ui.decimales_prix(cours))), devise=devise,
                              origine=t("cours saisi") if saisi else t("prix de l'opération"), date=pd.Timestamp(date).strftime("%d/%m/%Y")))
            if cible.get("type") == "consolide":
                continue
            with droite.popover(t("Mettre à jour le cours"), icon=":material/edit:"), st.form(f"cours_saisi_{ticker}", border=False):
                nouveau = st.number_input(t("Cours d'un titre ({devise})", devise=devise), min_value=min(0.0001, float(cours) / 1000), value=float(cours), format="%.10g")
                jour = st.date_input(t("à la date du"), value=pd.Timestamp.today(), max_value=pd.Timestamp.today(), format="DD/MM/YYYY")
                if st.form_submit_button(t("Enregistrer le cours"), type="primary"):
                    _sauver(mouvements.avec_cours_saisi(contenu, ticker, nom, nouveau, jour), contenu, cible, session_compte,
                            t("Cours de {titre} enregistré.", titre=nom))


# ----------------------------------------------------------------------
# Titres à vérifier (mal reconnus) : correction au crayon
# ----------------------------------------------------------------------
def titres_a_verifier(positions, contenu, cible, session_compte):
    """Encadré « Titres à vérifier » de la page Positions : chaque titre mal reconnu (code ISIN, nom
    inconnu, région d'ETF à préciser) avec un crayon pour indiquer son nom, son ticker Yahoo et, pour un
    ETF, l'indice suivi. Le nom et le ticker sont corrigés dans le fichier du portefeuille ; l'indice et le
    nom sont retenus sur cet ordinateur pour les imports suivants (base_titres.corriger)."""
    from . import base_titres, classement, composition_etf
    lignes = classement.titres_a_verifier(positions)
    if not lignes:
        return
    pays = [""] + sorted(composition_etf.PAYS)
    with cadre("a_verifier"):
        html(ui.titre_section(t("Titres à vérifier ({n})", n=len(lignes)),
                              t("Mal reconnus : la région, le nom ou la diversification peuvent être faux")))
        indices = [""] + sorted(composition_etf.PAYS_PAR_INDICE)
        for ticker, nom, raison in lignes:
            gauche, droite = st.columns([4, 1], vertical_alignment="center")
            gauche.markdown(f"**{nom}** :gray[{ticker}]  \n:small[{t(raison)}]")
            with droite.popover(t("Corriger"), icon=":material/edit:"):
                with st.form(f"corriger_{ticker}", border=False):
                    nouveau_nom = st.text_input(t("Nom du titre"), value="" if nom == ticker else nom)
                    nouveau_ticker = st.text_input(t("Ticker Yahoo Finance (facultatif)"), value=ticker,
                                                   help=t("Ex. ESE.PA, CACC.PA, AAPL : le code du titre sur Yahoo "
                                                          "Finance (finance.yahoo.com)"))
                    a, b = st.columns(2)
                    choix_pays = a.selectbox(t("Pays"), pays, format_func=lambda p: td(p) or t("Non précisé"), key=f"corriger_pays_{ticker}")
                    secteur = b.selectbox(t("Secteur"), [""] + classement.SECTEURS_PROJET, format_func=lambda x: td(x) or t("Non précisé"),
                                          key=f"corriger_secteur_{ticker}")
                    indice = st.selectbox(t("Indice suivi, pour un ETF"), indices, format_func=lambda i: i or t("Non précisé"),
                                          help=t("Il donne la région et la composition de l'ETF"))
                    if st.form_submit_button(t("Enregistrer"), type="primary"):
                        nouveau_ticker = (nouveau_ticker or ticker).strip().upper()
                        if nouveau_ticker != ticker:                              # un nom ou un ISIN est accepté aussi
                            r = reconnaissance.reconnaitre(nouveau_ticker, memoire=False)
                            nouveau_ticker = r["ticker"] if r["statut"] not in ("introuvable", "à vérifier") else nouveau_ticker
                        base_titres.corriger(nouveau_ticker, nouveau_nom.strip(), indice, choix_pays, secteur)
                        if nouveau_ticker != ticker:
                            base_titres.memoriser(ticker, nouveau_ticker, nouveau_nom.strip(), source="correction")
                        tableau = mouvements.lire(contenu)
                        concerne = tableau["ticker"].str.upper() == ticker.upper()
                        tableau.loc[concerne, "ticker"] = nouveau_ticker
                        if nouveau_nom.strip():
                            tableau.loc[concerne, "nom"] = nouveau_nom.strip()
                        st.cache_data.clear()                # le classement est recalculé
                        from .analyse import oublier_resultats
                        oublier_resultats()
                        _sauver(tableau, contenu, cible, session_compte,
                                t("{titre} corrigé.", titre=nouveau_nom.strip() or nouveau_ticker))



@st.cache_data(show_spinner=False, max_entries=20)
def _isin_convertis(contenu):
    from .import_fichier import tickers_depuis_isin
    tableau = mouvements.lire(contenu)
    return tableau, tickers_depuis_isin(tableau)


def reparer_isin(contenu, cible, session_compte):
    """Titres écrits par leur ISIN dans le fichier : remplacés par leur ticker Yahoo et leur nom, et le fichier
    est réenregistré (espace personnel) ou mis à jour pour la session. Rien si aucun ISIN n'est convertible."""
    from .import_fichier import MOTIF_ISIN
    try:
        brut = mouvements.lire(contenu)
        if not brut["ticker"].astype(str).str.upper().str.match(MOTIF_ISIN.pattern).any():
            return
        avant, apres = _isin_convertis(contenu)
    except Exception:
        return
    if apres["ticker"].equals(avant["ticker"]) and apres["nom"].equals(avant["nom"]):
        return
    n = int((apres["ticker"] != avant["ticker"]).sum())
    _sauver(apres, contenu, cible, session_compte,
            t("{n} opération(s) écrites avec un code ISIN : ticker et nom du titre corrigés dans le portefeuille.",
              n=n))
