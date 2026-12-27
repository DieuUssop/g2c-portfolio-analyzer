"""
vues_diversification.py — La page « Diversification » : où va chaque euro, ce qui est bien réparti, ce qui pourrait l'être
mieux et de combien, puis l'effet du prochain versement. Les mesures détaillées viennent après, à la demande.

Les calculs sont dans src/expositions.py (chaque ETF réparti selon son indice) et src/diversification.py (repères,
diagnostic, versement).
"""

import streamlit as st

from . import budget_risque, composants, composition_etf, indices, navigation
from . import diversification as dv
from . import expositions as ex
from . import graphiques_interactifs as gi
from . import interface as ui
from .affichage import cadre, choisir, graphique, html
from .interface import euros, nombre, pct
from .langues import enumere, t, td

NOMS = {"pays": "Premier pays", "secteur": "Premier secteur", "ligne": "Plus grosse entreprise", "cryptos": "Cryptoactifs", "devises": "Monnaies étrangères",
        "correlation": "Lignes qui bougent ensemble", "taux": "Sensibilité aux taux"}
VUES = {"carte": "Carte", "pays": "Pays", "secteur": "Secteurs", "devise": "Monnaies", "classe": "Classes d'actifs", "ligne": "Titres"}
# Familles de secteurs (Morningstar) : elles ne réagissent pas de la même façon à l'économie
FAMILLES = {"Technologie": "Sensibles", "Communication": "Sensibles", "Industrie": "Sensibles", "Énergie": "Sensibles", "Finance": "Cycliques", "Immobilier": "Cycliques",
            "Consommation discrétionnaire": "Cycliques", "Matériaux": "Cycliques", "Santé": "Défensifs", "Consommation de base": "Défensifs", "Services publics": "Défensifs"}
DETAILS = {"marche": "Face au marché mondial", "monnaies": "Monnaies et taux", "lignes": "Plus grosses lignes", "correlations": "Corrélations"}


# ----------------------------------------------------------------------
# Calculs
# ----------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _calculs(cle, _res):
    positions = _res["positions"]
    transp, div = ex.transparence(positions), ex.diversification(_res["prix_hist"], positions, _res.get("sans_cotation") or ())
    try:
        part_risque = budget_risque.analyse_budget_risque(_res["prix_hist"], positions, 0.0)["par_ligne"]["part_risque"]
    except Exception:
        part_risque = None
    try:
        from .analyse import charger_fiches
        fiches = charger_fiches()
    except Exception:
        fiches = None
    return transp, div, part_risque, ex.doublons_probables(positions, transp, fiches)


def _p0(x):
    return pct(x, signe=False, decimales=0)


def _p1(x):
    return pct(x, signe=False, decimales=1)


def profil_choisi():
    return st.session_state.get("profil_expositions") or "Équilibré"


def constats_du_portefeuille(res, cle):
    """Le diagnostic avec le profil choisi sur cette page : repris par la Vue d'ensemble et l'export Excel."""
    transp, div, _, doublons = _calculs(cle, res)
    return dv.diagnostic(res["positions"], transp, div, profil=profil_choisi(), f_pct=_p0, f_nom=td, f_eur=euros, doublons=doublons)


# ----------------------------------------------------------------------
# La page
# ----------------------------------------------------------------------
def afficher(c):
    with st.spinner(t("Lecture de ce que contiennent vos ETF...")):
        transp, div, part_risque, _ = _calculs(c.cle, c.res)
    _, droite = st.columns([1, 1])
    with droite, st.container(key="choix_profil", horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
        st.markdown(f":small[:gray[{t('Repères pour un profil')}]]")
        choisir(t("Profil"), dv.PROFILS, "profil_expositions", "Équilibré", format_func=td, help=t("Un profil prudent supporte moins bien les écarts : sa zone de confort est plus étroite."))
    profil = profil_choisi()
    mesures = dv.reperes(c.positions, transp, div, profil)
    constats = constats_du_portefeuille(c.res, c.cle)
    _entete(c.positions, transp, div, mesures, constats)
    _ou_va_chaque_euro(c.positions, transp)
    _reperes(mesures, constats)
    _versement(c.positions, transp)
    _note_swap(c.positions)
    _details(c, transp, div, part_risque)
    html(ui.note(t("Ces repères décrivent des usages, pas des règles. Ils s'appuient sur la composition approchée des indices et sur des données "
                   "passées : ce n'est pas un conseil en investissement.")))


def _entete(positions, transp, div, mesures, constats):
    """Ce qu'il faut retenir en une phrase, et ce qui va bien."""
    detenues, blocs = int((positions["quantite"] > 1e-9).sum()), div["nb_blocs"]
    lignes = len(div["poids"]) if 1 < len(div["poids"]) < detenues else detenues                    # sans cours de bourse, une ligne ne se compare pas aux autres
    nb_pays = int((ex.repartition(transp, "pays").drop(["Non classé", ex.SANS_PAYS], errors="ignore") > 0.001).sum())
    titre = t("{n} lignes, {k} paris différents", n=lignes, k=blocs) if lignes > 1 and 1 <= blocs < lignes else \
        t("{n} lignes qui bougent chacune à leur façon", n=lignes) if lignes > 1 else t("Une seule ligne")
    texte = t("En regardant dans vos ETF, votre argent est placé dans {n} pays. Des lignes qui montent et baissent ensemble ne comptent que pour un pari : "
              "c'est ce second chiffre qui dit si vous êtes vraiment diversifié.", n=nb_pays) if nb_pays else \
        t("Rien de ce que vous détenez n'est rattaché à un pays (or, cryptoactifs, titres non classés).")
    if lignes < detenues:
        texte += " " + t("Sans compter {n} ligne(s) sans cours de bourse.", n=detenues - lignes)
    dedans = [m for m in mesures if m["niveau"] == "ok"]
    points = [t(x["titre"], **x["valeurs"]) for x in constats if x["niveau"] == "ok"][:4]
    html(ui.entete_diversification(titre, texte, t("{n} repère(s) sur {total} dans la zone de confort", n=len(dedans), total=len(mesures)),
                                   [(t(NOMS[m["cle"]]), m["niveau"]) for m in mesures], t("Ce qui va bien"), points))


# ----------------------------------------------------------------------
# Où va chaque euro
# ----------------------------------------------------------------------
def _ou_va_chaque_euro(positions, transp):
    total = float(positions["valeur"].sum())
    carte = ex.carte_pays(transp, positions)
    sans_objet = () if len(carte) else ("carte",) if (transp["classe"] == "Actions").any() else ("carte", "pays", "secteur")
    vues = [v for v in VUES if v not in sans_objet]
    with st.container(border=True, key="ou_va_chaque_euro"):
        gauche, droite = st.columns([1, 1.6], vertical_alignment="center")
        with gauche:
            html(ui.titre_section(t("Où va chaque euro"), t("ETF répartis selon leur indice, au {date}", date=composition_etf.DATE_SOURCE)))
        with droite, st.container(key="vue_diversification_bloc", horizontal=True, horizontal_alignment="right"):
            vue = choisir(t("Afficher"), vues, "vue_diversification", format_func=lambda v: t(VUES[v]))
        if vue == "carte":
            composants.carte(carte, {p: composition_etf.iso3(p) for p in composition_etf.PAYS}, composition_etf.pays_de(dv.MONDE))
            hors = ex.part_hors_carte(transp)
            if hors.sum() > 0.005:
                st.caption(t("Poche actions seulement. Hors carte : {detail}.", detail=", ".join(f"{td(k)} {_p0(v)}" for k, v in hors.items() if v > 0.001)))
            return
        graphique(gi.fig_rectangles(_rectangles(transp, positions, vue, total)))


def _rectangles(transp, positions, vue, total):
    """Une case par pays, secteur, monnaie, classe ou ligne : [{nom, groupe, valeur, part, detail}]."""
    if vue == "ligne":
        p = positions.sort_values("valeur", ascending=False)
        return [{"nom": str(l["nom"]), "groupe": td(l["classe"]), "valeur": float(l["valeur"]), "part": float(l["valeur"]) / total,
                 "detail": t("Plus-value {pv}", pv=euros(l["pv_latente"], signe=True))} for _, l in p.iterrows() if l["valeur"] > 0]
    ensemble = transp[transp["classe"] == "Actions"] if vue in ("pays", "secteur") else transp
    cases = []
    for nom, lignes in ensemble.dropna(subset=[vue]).groupby(vue):
        par_titre = lignes.groupby("nom")["poids"].sum().sort_values(ascending=False)
        cases.append({"nom": td(nom), "groupe": td(lignes["region"].iloc[0]) if vue == "pays" else t(FAMILLES.get(nom, "Autres")) if vue == "secteur" else "", "valeur": float(lignes["poids"].sum()) * total,
                      "part": float(lignes["poids"].sum() / ensemble["poids"].sum()),
                      "detail": t("Surtout : {noms}", noms=", ".join(str(n) for n in par_titre.index[:3]))})
    return sorted(cases, key=lambda x: -x["valeur"])


# ----------------------------------------------------------------------
# Les repères : une réglette par question, le détail quand on l'ouvre
# ----------------------------------------------------------------------
def _reperes(mesures, constats):
    html(ui.titre_section(t("Vos repères"), t("La bande claire est la zone de confort. Ouvrez une ligne pour savoir d'où vient le chiffre, et combien il faudrait pour le changer.")))
    html(ui.reglettes([_reglette(m) for m in mesures]))
    autres = [c for c in constats if c["niveau"] != "ok" and not c["titre"].startswith(("{sujet}", "{poids} du portefeuille dépend", "Cryptoactifs", "Obligations", "Vos lignes évoluent"))]
    if autres:
        html(ui.constats([(t(c["titre"], **c["valeurs"]), t(c["risque"], **c["valeurs"]) if c["risque"] else "", [t(p, **c["valeurs"]) for p in c["pistes"]]) for c in autres]))


ETATS = {"ok": "Dans la zone", "attention": "Un peu au-delà", "alerte": "Nettement au-delà"}


def _reglette(m):
    ecrire = {"correlation": lambda x: nombre(x), "taux": lambda x: t("{n} ans", n=nombre(x, 1))}.get(m["cle"], _p0)
    sujet = {"devises": t("dont {devise}", devise=m["sujet"]) if m["sujet"] else ""}.get(m["cle"], td(m["sujet"]))
    phrases = []
    if m["sources"]:
        phrases.append(t("Cette part vient surtout de {sources}.", sources=", ".join(f"{nom} ({_p0(p)})" for nom, p in m["sources"])))
    choc = {"pays": "Une baisse de 20 % de cette seule bourse ferait perdre environ {perte}.", "secteur": "Une baisse de 20 % de ce seul secteur ferait perdre environ {perte}.",
            "ligne": "Une chute de 30 % de ce titre coûterait environ {perte}.",
            "cryptos": "Le bitcoin a perdu plus de la moitié de sa valeur en 2018, puis en 2022 : une baisse de 50 % vous coûterait environ {perte}.", "devises": "Si le dollar perdait 10 % face à l'euro, vous perdriez environ {perte}.",
            "taux": "Si les taux montent d'un point, vos obligations perdent environ {perte}."}.get(m["cle"])
    if choc and m["perte"] >= 1:
        phrases.append(t(choc, perte=euros(m["perte"])))
    if m["cle"] == "correlation":
        phrases.append(t("0 : vos lignes bougent chacune de leur côté ; 1 : toutes ensemble. Une autre classe d'actifs ou une autre zone fait baisser ce chiffre."))
    if m["cle"] == "devises":
        phrases.append(t("Un ETF coté en euros reste exposé aux monnaies de ce qu'il contient, sauf s'il est couvert (« EUR Hedged »)."))
    piste = t(dv.REVENIR, confort=ecrire(m["confort"]), verser=euros(m["verser"]), deplacer=euros(m["deplacer"])) if m["verser"] else ""
    return {"nom": t(NOMS[m["cle"]]), "sujet": sujet, "valeur": ecrire(m["part"]), "etat": t(ETATS[m["niveau"]]), "niveau": m["niveau"],
            "part": m["part"] / m["maximum"], "confort": m["confort"] / m["maximum"], "limite": m["limite"] / m["maximum"],
            "monde": m["monde"] / m["maximum"] if m["monde"] else None, "texte_confort": t("Confort jusqu'à {x}", x=ecrire(m["confort"])),
            "texte_monde": t("Marché mondial {x}", x=ecrire(m["monde"])) if m["monde"] else "", "phrases": phrases, "piste": piste}


# ----------------------------------------------------------------------
# Le prochain versement
# ----------------------------------------------------------------------
@st.fragment
def _versement(positions, transp):
    if dv.prochain_versement(positions, transp, 100.0) is None:
        return
    with st.container(border=True, key="prochain_versement"):
        gauche, droite = st.columns([2.2, 1], vertical_alignment="bottom")
        with gauche:
            html(ui.titre_section(t("Votre prochain versement"), t("Réparti vers les zones les plus en retard sur le marché mondial, sans rien vendre")))
        st.session_state.setdefault("versement_diversification", 500.0)
        montant = droite.number_input(t("Montant (€)"), min_value=10.0, max_value=10_000_000.0, step=100.0, format="%.0f", key="versement_diversification")
        r = dv.prochain_versement(positions, transp, float(montant))
        zones = r["zones"][r["zones"]["montant"] > 0]
        html(ui.versement([{"zone": td(z), "montant": euros(l["montant"]), "avant": l["avant"], "apres": l["apres"], "monde": l["monde"],
                            "texte": t("{avant} de vos actions aujourd'hui, {apres} après ; {monde} dans le marché mondial", avant=_p1(l["avant"]), apres=_p1(l["apres"]), monde=_p1(l["monde"])),
                            "ligne": t("Vous y avez déjà une ligne : {nom}", nom=l["ligne"]) if l["ligne"] else t("Aucune de vos lignes n'est placée surtout dans cette zone")}
                           for z, l in zones.iterrows()]))
        absents = dv.manques(transp, "secteur", 2)
        if absents:
            html(ui.note(t("Côté secteurs, ce qui est le moins représenté : {liste}.", liste=enumere(
                t("{nom}, {part} de vos actions contre {monde} dans le monde", nom=td(m["nom"]), part=_p0(m["part"]), monde=_p0(m["monde"])) for m in absents))))
        a, b = st.columns([2.2, 1], vertical_alignment="center")
        a.caption(t("Vous visez une autre répartition que celle du marché mondial ? « Allocation cible » suit vos propres objectifs."))
        b.button(t("Fixer mes objectifs"), key="vers_allocation", type="tertiary", icon=":material/tune:", on_click=navigation.aller, args=("allocation",))


def _note_swap(positions):
    """ETF éligibles au PEA par réplication synthétique : ils détiennent des actions européennes, mais suivent un autre indice."""
    if "pea_synthetique" not in positions.columns or not positions["valeur"].sum():
        return
    part = float(positions.loc[positions["pea_synthetique"].fillna(False).astype(bool), "valeur"].sum() / positions["valeur"].sum())
    if part:
        with st.expander(t("Pourquoi un PEA peut être exposé aux États-Unis ou à l'Asie"), icon=":material/help:"):
            st.write(t("{part} de votre portefeuille passe par des ETF « PEA » à réplication synthétique. Juridiquement, ils détiennent des actions européennes ; un contrat "
                       "d'échange (swap) leur donne la performance de leur indice. Cette page retient donc l'exposition réelle, celle de l'indice, et votre PEA reste en règle. "
                       "Le risque propre à ces fonds est celui de la banque qui signe le contrat, limité à 10 % de l'actif par la réglementation européenne.", part=_p0(part)))


# ----------------------------------------------------------------------
# Mesures détaillées, une vue à la fois
# ----------------------------------------------------------------------
def _details(c, transp, div, part_risque):
    html(ui.titre_section(t("Pour aller plus loin")))
    vue = choisir(t("Détail à afficher"), list(DETAILS), "detail_diversification", format_func=lambda x: t(DETAILS[x]))
    if vue == "marche":
        _face_au_marche(c, transp, part_risque)
    elif vue == "monnaies":
        _monnaies_et_taux(c.positions, transp)
    elif vue == "lignes":
        _plus_grosses_lignes(c.positions, transp)
    else:
        _correlations(c.positions, div)


def _face_au_marche(c, transp, part_risque):
    fiche = indices.indice(c.code_indice)
    reference = fiche if fiche.composition else indices.indice("IUSQ.DE")   # indice sans composition connue : marché mondial
    ecarts, nom_ref = ex.ecarts_indice(transp, reference), t(reference.court)
    gauche, droite = st.columns(2, gap="medium")
    for colonne, cle, titre in ((gauche, "region", "Régions"), (droite, "secteur", "Secteurs")):
        with colonne, cadre("face_au_marche", cle):
            html(ui.titre_section(t(titre), t("Vos actions, et {indice}", indice=nom_ref)))
            if len(ecarts.get(cle, [])):
                graphique(gi.fig_comparaison(ecarts[cle].sort_values("portefeuille", ascending=False), "portefeuille", "indice", t("Portefeuille"), nom_ref))
            else:
                st.caption(t("Pas de poche actions à analyser."))
    if len(ecarts.get("pays", [])):
        with st.expander(t("Écarts par pays"), icon=":material/table:"):
            e = ecarts["pays"].head(12)
            html(ui.tableau([t("Pays"), t("Portefeuille"), nom_ref, t("Écart")], [(td(x), _p1(l["portefeuille"]), _p1(l["indice"]), t("{n} pts", n=ui.nombre_signe(l["ecart"] * 100, 1))) for x, l in e.iterrows()]))
    if part_risque is not None:
        with st.expander(t("Part de la valeur et part du risque, par région"), icon=":material/bar_chart:"):
            st.caption(t("Une région qui apporte plus de risque que de valeur est plus agitée que les autres, ou plus liée au reste."))
            graphique(gi.fig_comparaison(ex.risque_par_groupe(transp, part_risque, "region"), "part_risque", "poids", t("Part du risque"), t("Part de la valeur")))


def _monnaies_et_taux(positions, transp):
    total, tx = positions["valeur"].sum(), ex.taux(positions)
    gauche, droite = st.columns(2, gap="medium")
    with gauche, cadre("monnaies"):
        html(ui.titre_section(t("Monnaies"), t("Tout le portefeuille ; l'or, coté en dollars, est compté à part")))
        html(ui.barres_parts(gi.parts_anneau(ex.repartition(transp, "devise"), total)))
    with droite, cadre("sensibilite_aux_taux"):
        html(ui.titre_section(t("Sensibilité aux taux"), t("Poche obligataire")))
        if tx:
            html(ui.grille([
                ui.carte(t("Sensibilité moyenne"), t("{n} ans", n=nombre(tx["duration"], 1)), aide=t("Duration : durée de vie moyenne pondérée des flux")),
                ui.carte(t("Si les taux montent d'un point"), euros(-tx["perte_1pt"]), detail=t("{pct} du portefeuille", pct=pct(-tx["perte_1pt_pct"], decimales=1)))]))
            html(ui.note(t("Approximation : le prix varie d'environ − sensibilité × variation des taux. Les obligations offrent ensuite un meilleur rendement.")))
        else:
            st.caption(t("Le portefeuille ne contient pas d'obligations."))


def _plus_grosses_lignes(positions, transp):
    conc = ex.concentration(positions, transp)
    html(ui.grille([
        ui.carte(t("Lignes"), str(conc["nb_lignes"]), detail=t("Comme {n} lignes de même poids", n=f"{conc['nb_effectif']:.0f}"), aide=t("Nombre effectif = 1 / Σ poids² (inverse de l'indice de Herfindahl)")),
        ui.carte(t("5 premières lignes"), _p0(conc["top5"])), ui.carte(t("10 premières lignes"), _p0(conc["top10"])),
        ui.carte(t("Actions de plus de 5 %"), _p0(conc["actions_plus_5"]), detail=t("Un fonds grand public s'arrête à 40 %"),
                 aide=t("Règle 5/10/40 des fonds européens : une ligne ≤ 10 %, et les lignes de plus de 5 % ≤ 40 % au total"))]))
    w = conc["poids"].head(15)
    with cadre("premieres_lignes"):
        html(ui.titre_section(t("Les 15 premières lignes")))
        html(ui.tableau([t("Titre"), t("Classe"), t("Poids"), t("Cumul")], [(positions.at[k, "nom"], td(positions.at[k, "classe"]), _p1(v), _p1(total)) for (k, v), total in zip(w.items(), w.cumsum())], textes=2))


def _correlations(positions, div):
    if len(div["correlations"]) < 2:
        st.caption(t("Au moins deux lignes sont nécessaires."))
        return
    html(ui.grille([
        ui.carte(t("Corrélation moyenne"), nombre(div["moyenne"]), detail=t("Entre deux euros placés au hasard"), aide=t("Moyenne pondérée par les poids des lignes")),
        ui.carte(t("Ratio de diversification"), nombre(div["ratio"]), detail=t("1 = aucune diversification"), aide=t("Somme des volatilités pondérées / volatilité du portefeuille")),
        ui.carte(t("Paris différents"), str(div["nb_blocs"]), detail=t("Pour {n} lignes", n=len(div["poids"])), aide=t("Groupes de titres corrélés à plus de 0,7 : chacun compte pour un pari")),
        ui.carte(t("Les jours de forte baisse"), nombre(div["crise"]) if div["crise"] is not None else "—", detail=t("Corrélation moyenne, 10 % pires jours"),
                 aide=t("Les corrélations montent pendant les crises : la diversification protège alors moins")),
    ]))
    noms = {"titre": t("Par titre"), "classe": t("Par classe d'actifs"), "region": t("Par région"), "secteur": t("Par secteur")}
    vues = [v for v in noms if v == "titre" or (v in positions.columns and positions[v].nunique() > 1)]
    defaut = "titre" if len(div["correlations"]) <= 20 or len(vues) == 1 else vues[1]
    with cadre("correlations"):
        vue = choisir(t("Afficher"), vues, "vue_correlations", defaut, format_func=noms.get)
        if vue == "titre":
            corr, ordre, etiquettes = div["correlations"], div["ordre"], positions["nom"].to_dict()
        else:
            corr, _ = ex.correlations_par_groupe(div["rendements"], div["poids"], positions[vue].map(td))
            ordre, etiquettes = ex.ordre_regroupement(corr), None
        html(ui.titre_section(t("Qui bouge avec qui"), t("En rouge, ils évoluent ensemble ; en bleu, en sens inverse. {n} jours de bourse", n=ui.nombre_lisible(div["nb_jours"], 0))))
        graphique(gi.fig_correlations(corr, ordre, etiquettes))
    gauche, droite = st.columns(2, gap="medium")
    with gauche, cadre("paires"):
        html(ui.titre_section(t("Les paires les plus liées"), t("1 : elles montent et baissent toujours ensemble")))
        html(ui.chocs([{"nom": positions.at[a, "nom"], "detail": t("et {nom}", nom=positions.at[b, "nom"]), "variation": v, "texte": nombre(v), "montant": t(ex.qualificatif(v)), "sens": "neutre"} for a, b, v in div["paires"]]))
    with droite, cadre("amortisseurs"):
        html(ui.titre_section(t("Les lignes qui diversifient le mieux"), t("Corrélation avec le reste du portefeuille")))
        d = div["diversifiants"]
        html(ui.tableau([t("Titre"), t("Corrélation"), t("Poids")], [(positions.at[k, "nom"], nombre(v), _p1(div["poids"].get(k, 0))) for k, v in d.items()]))
