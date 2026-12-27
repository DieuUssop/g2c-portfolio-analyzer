"""
vues_allocation.py — La page « Allocation cible » : objectifs par poche (src/allocation.py),
répartition du prochain versement sans rien vendre, et simulateur « Et si j'achetais… »
(src/simulation_achat.py).

Les objectifs sont gardés avec le portefeuille : dans les préférences chiffrées pour un
portefeuille de l'espace personnel, pour la session sinon.
"""

import pandas as pd
import streamlit as st

from . import allocation, langues, reconnaissance, simulation_achat, vues_titres
from . import interface as ui
from .affichage import cadre, colonne_nombre, html, tableau_a_remplir
from .interface import euros, nombre, nombre_lisible, pct
from .langues import t, td



def _cle(cible):
    return f"allocation_{(cible or {}).get('id') or (cible or {}).get('origine') or 'session'}"


def _objectifs_enregistres(cible, session_compte):
    if cible and cible.get("type") == "perso" and session_compte is not None:
        try:
            return session_compte.preference(_cle(cible), {}) or {}
        except Exception:
            return {}
    return st.session_state.get(_cle(cible), {})


def _enregistrer(cible, session_compte, objectifs):
    st.session_state[_cle(cible)] = objectifs
    if cible and cible.get("type") == "perso" and session_compte is not None:
        try:
            session_compte.definir_preference(_cle(cible), objectifs)
        except Exception:
            pass


# ----------------------------------------------------------------------
# Objectifs et prochain versement
# ----------------------------------------------------------------------
def afficher(res, contenu, cible, session_compte, analyser, profil="Équilibré"):
    """La page entière. Chaque bloc est un « fragment » Streamlit : modifier une cible ou lancer une simulation ne recalcule que lui."""
    _allocation(res, cible, session_compte)
    _simulateur(res, contenu, analyser, profil)


@st.fragment
def _allocation(res, cible, session_compte):
    positions = res["positions"]
    actuelle, enregistres = allocation.repartition_actuelle(positions), _objectifs_enregistres(cible, session_compte)
    defaut = allocation.cible_par_defaut(actuelle)
    poches = [p for p in allocation.POCHES if p not in ("Cryptoactifs", "Autres") or p in actuelle.index]
    objectifs = pd.Series({p: float(enregistres.get(p, defaut.get(p, 0.0))) for p in poches})
    with cadre("objectifs"):
        html(ui.titre_section(t("Vos objectifs"), t("Modifiez la colonne « Cible » ; un ETF MSCI World compte dans « Actions Monde »") if enregistres else
                              t("Au départ : votre répartition actuelle, arrondie à 5 points. Modifiez la colonne « Cible » ; un ETF MSCI World compte dans « Actions Monde »")))
        gauche, droite = st.columns([1, 1.5], gap="medium")
        with gauche:
            tableau = pd.DataFrame({"poche": [td(p) for p in poches], "cible": objectifs.values})
            edite = tableau_a_remplir(tableau, ["cible"], key=f"editeur_{_cle(cible)}", disabled=["poche"],
                                      column_config={"poche": st.column_config.TextColumn(t("Poche")), "cible": colonne_nombre(t("Cible (%)"))})
        nouveaux = pd.Series(edite["cible"].fillna(0.0).values, index=poches)
        total = float(nouveaux.sum())
        juste = abs(total - 100) <= 0.05
        with droite:
            if not juste:
                html(ui.note(t("Total des cibles : {total}. Retirez {n} points pour revenir à 100 %." if total > 100 else "Total des cibles : {total}. Ajoutez {n} points pour arriver à 100 %.",
                               total=pct(total / 100, signe=False, decimales=1), n=nombre_lisible(abs(total - 100), 1)), attention=True))
                return
            detail = allocation.tableau(positions, nouveaux[nouveaux > 0] if total else nouveaux, 0.0)
            html(ui.ecarts_cible([{"nom": td(p), "actuel": l["actuel"] / 100, "cible": l["cible"] / 100, "texte": pct(l["actuel"] / 100, signe=False, decimales=1),
                                   "ecart": t("{n} pts", n=("+" if l["actuel"] >= l["cible"] else "") + nombre(l["actuel"] - l["cible"], 1)),
                                   "survol": t("{montant} de trop", montant=euros(d)) if d >= 1 else t("il manque {montant}", montant=euros(-d)) if d <= -1 else t("sur la cible")}
                                  for p, l in detail.iterrows() for d in [(l["actuel"] - l["cible"]) / 100 * actuelle["valeur"].sum()] if l["actuel"] > 0.05 or l["cible"] > 0],
                                 t("Trait : votre cible. Survolez une ligne pour lire l'écart en euros.")))
            if nouveaux.round(4).to_dict() != objectifs.round(4).to_dict() or not enregistres:
                if st.button(t("Enregistrer ces objectifs"), type="primary", key="enregistrer_allocation"):
                    _enregistrer(cible, session_compte, {k: float(v) for k, v in nouveaux.items() if v > 0})
                    st.rerun()
    with cadre("versement"):
        gauche, droite = st.columns([2.2, 1], vertical_alignment="bottom")
        with gauche:
            html(ui.titre_section(t("Votre prochain versement"), t("Réparti vers les poches en retard sur leur cible, sans rien vendre")))
        st.session_state.setdefault("versement_allocation", 500.0)
        montant = droite.number_input(t("Montant du prochain versement (€)"), min_value=0.0, max_value=10_000_000.0, step=100.0, format="%.0f", key="versement_allocation")
        detail = allocation.tableau(positions, nouveaux[nouveaux > 0] if total else nouveaux, montant)
        achats = detail[detail["a_investir"] > 0.5].sort_values("a_investir", ascending=False)
        if len(achats) and montant > 0:
            html(ui.versement([{"zone": td(p), "montant": euros(l["a_investir"]), "avant": l["actuel"] / 100, "apres": l["apres"] / 100, "monde": l["cible"] / 100,
                                "texte": t("{avant} aujourd'hui, {apres} après ; votre cible est {cible}", avant=pct(l["actuel"] / 100, signe=False, decimales=1),
                                           apres=pct(l["apres"] / 100, signe=False, decimales=1), cible=pct(l["cible"] / 100, signe=False, decimales=0)),
                                "ligne": t("Vous y avez déjà une ligne : {nom}", nom=l["ligne"]) if l["ligne"] else t("Aucune ligne détenue dans cette poche")} for p, l in achats.iterrows()]))
        ecart, apres, necessaire = allocation.ecart_total(detail), float((detail["apres"] - detail["cible"]).clip(lower=0).sum()), allocation.versement_necessaire(actuelle["valeur"], nouveaux)
        html(ui.note(t("Votre portefeuille est déjà sur la cible.") if necessaire <= 0.5 else
                     t("Écart à la cible : {avant} points, {apres} après ce versement. Pour l'atteindre exactement sans rien vendre, il faudrait verser {montant}.",
                       avant=nombre(ecart, 1), apres=nombre(apres, 1), montant=euros(necessaire))))
        st.caption(t("Renforcer les poches en retard évite de vendre celles en avance : ni frais de vente, ni impôt sur une plus-value. Exercice pédagogique, pas un conseil en investissement."))


# ----------------------------------------------------------------------
# Simulateur « Et si j'achetais… »
# ----------------------------------------------------------------------
@st.fragment
def _simulateur(res, contenu, analyser, profil):
    positions = res["positions"]
    with cadre("simulateur"):
        html(ui.titre_section(t("Et si j'achetais…"),
                              t("Testez un achat avant de passer l'ordre : effet sur le risque, les expositions et le "
                                "diagnostic. Rien n'est enregistré.")))
        autre = "__autre__"
        choix = [autre] + list(positions.sort_values("valeur", ascending=False).index)
        a, b, c = st.columns([3, 2, 1.4], vertical_alignment="bottom")
        titre = a.selectbox(t("Titre"), choix, index=1 if len(choix) > 1 else 0, key="simulation_titre",
                            format_func=lambda tk: t("Autre titre…") if tk == autre
                            else f"{positions.at[tk, 'nom']} ({tk})")
        st.session_state.setdefault("simulation_montant", 1000.0)
        montant = b.number_input(t("Montant (€)"), min_value=0.0, step=100.0, format="%.0f", key="simulation_montant")
        ticker, nom = titre, None
        if titre == autre:
            saisie = st.text_input(t("Nom, ticker ou ISIN"), placeholder="CW8.PA, AAPL, LVMH…", key="simulation_ticker").strip()
            trouve = reconnaissance.reconnaitre(saisie, connus=positions.index) if saisie else {"statut": "", "ticker": "", "nom": ""}
            ticker, nom = trouve["ticker"], trouve["nom"] or trouve["ticker"]
            if trouve["statut"] in ("à vérifier", "introuvable"):
                if vues_titres.choisir(saisie, trouve["choix"], "simulation", sans_cotation=False):
                    st.rerun(scope="fragment")                                # le choix est retenu : la recherche le retrouve
                ticker = ""
            elif ticker:
                st.caption(vues_titres.libelle(reconnaissance.un_choix(ticker, nom)))
        else:
            nom = positions.at[titre, "nom"]
        lancer = c.button(t("Simuler"), type="primary", key="simulation_lancer", width="stretch",
                          disabled=not ticker or montant <= 0)
        cle = ("simulation", ticker, montant, len(res["transactions"]))
        if lancer:
            st.session_state["simulation_demandee"] = cle
        if st.session_state.get("simulation_demandee") != cle:
            return
        if ticker in positions.index:
            # titre déjà détenu : simulation instantanée avec les données déjà chargées
            try:
                apres_res, quantite = simulation_achat.res_avec_achat(res, ticker, montant)
                avant = simulation_achat.resume_exposition(res, profil)
                apres = simulation_achat.resume_exposition(apres_res, profil)
            except Exception as erreur:
                st.error(t("Simulation impossible : {erreur}", erreur=erreur))
                return
            _resultat(res, avant, apres, quantite, nom)
            return
        prix = simulation_achat.prix_en_devise(res, ticker)
        if prix is None:
            try:
                from .market_data import obtenir_cours
                prix = (obtenir_cours([ticker])[0] or {}).get(ticker)
            except Exception:
                prix = None
        if not prix or prix != prix:
            st.warning(t("Cours introuvable pour {ticker} (ticker mal écrit, ou pas d'Internet).", ticker=ticker))
            return
        try:
            contenu, quantite = simulation_achat.contenu_avec_achat(
                contenu, ticker, nom, montant, res["historique"].index[-1], prix)
            with st.spinner(t("Simulation de l'achat...")):
                apres_res = analyser(contenu)
            avant, apres = simulation_achat.resume_exposition(res, profil), simulation_achat.resume_exposition(apres_res, profil)
        except Exception as erreur:
            st.error(t("Simulation impossible : {erreur}", erreur=erreur))
            return
        _resultat(res, avant, apres, quantite, nom)


def _resultat(res, avant, apres, quantite, nom):
    """Tableau avant / après l'achat fictif, avec la variation, et les constats qui changent."""
    st.caption(t("Achat fictif de {q} × {nom} au dernier cours, le {date}.", q=nombre(quantite, 4), nom=nom,
                 date=langues.date(res["historique"].index[-1])))

    def ligne(libelle, f, cle_, variation):
        return libelle, f(avant[cle_]), f(apres[cle_]), variation(avant[cle_], apres[cle_])

    def part(v):
        return f"{td(v[0])} {pct(v[1], signe=False, decimales=0)}" if v[0] else "—"

    def points(a, b):
        return t("{n} pts", n=nombre((b - a) * 100, 2)) if a == a and b == b else ""

    html(ui.tableau([t("Indicateur"), t("Avant"), t("Après l'achat"), t("Variation")], [
        ligne(t("Valeur des titres"), euros, "valeur", lambda a, b: euros(b - a, signe=True)),
        ligne(t("Volatilité de la répartition (3 ans)"), lambda v: pct(v, signe=False) if v == v else "—",
              "volatilite", points),
        ligne(t("Plus grosse ligne"), lambda v: f"{v[0]} {pct(v[1], signe=False, decimales=1)}",
              "plus_grosse_ligne", lambda a, b: points(a[1], b[1])),
        ligne(t("Premier pays (actions)"), part, "pays", lambda a, b: points(a[1], b[1])),
        ligne(t("Premier secteur (actions)"), part, "secteur", lambda a, b: points(a[1], b[1])),
        ligne(t("Alertes du diagnostic"), str, "alertes", lambda a, b: f"{b - a:+d}" if b != a else "="),
        ligne(t("Points d'attention"), str, "attentions", lambda a, b: f"{b - a:+d}" if b != a else "="),
    ]))
    nouveaux, disparus = simulation_achat.nouveaux_constats(avant, apres)
    for c_ in nouveaux:
        html(ui.note(t("Nouveau : {texte}", texte=t(c_["titre"], **c_["valeurs"])), attention=True))
    for c_ in disparus:
        html(ui.note(t("Réglé par cet achat : {texte}", texte=t(c_["titre"], **c_["valeurs"]))))
    if not nouveaux and not disparus:
        html(ui.note(t("Cet achat ne change aucun constat du diagnostic.")))
    html(ui.note(t("Volatilité de la répartition : celle qu'aurait eue la nouvelle répartition sur les 3 dernières "
                   "années. L'achat n'a pas d'histoire : la volatilité passée du portefeuille ne bougerait pas.")))
