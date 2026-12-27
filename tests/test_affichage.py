"""
Tests de l'affichage : répartitions (parts, couleurs, barre et légende) et menu de la barre latérale.
"""

import re
from pathlib import Path

import pandas as pd
import pytest

from src import graphiques_interactifs as gi
from src import interface as ui
from src import langues


def test_autres_seulement_a_partir_de_deux_petites_parts():
    une_petite = pd.Series({"A": 0.6, "B": 0.38, "C": 0.02})
    noms = [p["nom"] for p in gi.parts_anneau(une_petite)]
    assert not any(n.startswith("Autres") for n in noms) and len(noms) == 3
    deux_petites = pd.Series({"A": 0.6, "B": 0.36, "C": 0.02, "D": 0.02})
    parts = gi.parts_anneau(deux_petites)
    assert parts[-1]["nom"] == "Autres (2)" and abs(parts[-1]["poids"] - 0.04) < 1e-9
    assert abs(sum(p["poids"] for p in parts) - 1) < 1e-9


def test_couleurs_des_classes_identiques_partout_et_lisibles_de_nuit():
    parts = gi.parts_anneau(pd.Series({"Actions": 0.63, "Obligations": 0.32, "Or": 0.05}),
                            couleurs=gi.COULEURS_CLASSES)
    assert [p["couleur"] for p in parts] == [gi.COULEURS_CLASSES[c] for c in ("Actions", "Obligations", "Or")]
    # aucune couleur d'anneau trop sombre pour le fond de nuit (#0C121D), telle qu'affichée en mode nuit
    from src import theme
    theme.definir("nuit")
    try:
        for couleur in map(theme.couleur, gi.PALETTE + list(gi.COULEURS_CLASSES.values())):
            r, g, b = (int(couleur[i:i + 2], 16) for i in (1, 3, 5))
            assert 0.2126 * r + 0.7152 * g + 0.0722 * b > 80, couleur
    finally:
        theme.definir("clair")
    couleurs = [p["couleur"] for p in gi.parts_anneau(pd.Series({f"G{i}": 1 / 6 for i in range(6)}))]
    assert len(set(couleurs)) == 6                                              # six couleurs distinctes, vérifiées pour les daltoniens


def test_barre_et_legende_liees():
    parts = gi.parts_anneau(pd.Series({"Actions": 0.63, "Obligations": 0.37}), 1000.0)
    rendu = ui.barre_empilee(parts)
    assert rendu.count('class="part-0"') == 2 and "63,0 %" in rendu and "630 €" in rendu       # même classe : l'une met l'autre en avant


def test_page_affichee_marquee_dans_le_menu():
    css = ui.style_menu("diversification")
    assert ".st-key-menu_diversification button" in css and "fond-actif" in css
    assert ui.style_menu(None) == ""                                             # « Mon compte » : aucune page du menu n'est marquée


def test_textes_des_fichiers_envoyes_echappes():
    piege = "<img src=x onerror=alert(1)>"
    for rendu in (ui.entete(piege, piege, [piege]), ui.barres_parts([{"nom": piege, "poids": 1.0}]), ui.versement([{"zone": piege, "montant": piege, "avant": 0, "apres": 0.1, "monde": 0.2, "texte": piege, "ligne": piege}]),
                  ui.liste_variations([{"nom": piege, "detail": piege, "variation": 0.1, "texte": "", "survol": ""}]), ui.chocs([{"nom": piege, "detail": piege, "variation": -0.1, "montant": piege}])):
        assert "<img" not in rendu


def test_nombres_lisibles():
    """Les zéros inutiles partent, jamais ceux de « 2 500 »."""
    attendus = {(2500, 0): "2\u202f500", (100, 0): "100", (100, 6): "100", (1340.6, 6): "1\u202f340,60", (25.295, 6): "25,295", (0.5, 4): "0,50"}
    for (x, decimales), texte in attendus.items():
        assert ui.nombre_lisible(x, decimales) == texte


def test_accords_au_singulier_et_au_pluriel():
    from src import langues
    assert langues.t("{n} opération(s) prête(s) pour ce fichier.", n=1) == "1 opération prête pour ce fichier."
    assert langues.t("{n} opération(s) prête(s) pour ce fichier.", n=3) == "3 opérations prêtes pour ce fichier."
    assert langues.t("{nom} : {n} opération(s), {titres} titre(s).", nom="Relevé", n=4, titres=1) == "Relevé : 4 opérations, 1 titre."
    try:
        langues.definir("en")
        assert langues._accorder("{n} transaction(s), {titres} security(ies), {k} class(es)", {"n": 0, "titres": 2, "k": 1}) == "{n} transactions, {titres} securities, {k} class"
    finally:
        langues.definir("fr")


def test_tableau_echappe_et_teinte():
    rendu = ui.tableau(["Titre", "Gain"], [("<b>LVMH</b>", "+12 €"), ("Air Liquide", "-3 €")], teintes=(1,))
    assert "<b>LVMH" not in rendu and 'class="chiffre positive">+12 €' in rendu and 'class="chiffre negative">-3 €' in rendu


@pytest.mark.parametrize("langue, affiches, saisis, lus", [
    ("fr", ["1,15566843", "", "3"], ["12,50", "1 234,56", "1.234,56"], [12.5, 1234.56, 1234.56]),
    ("en", ["1.15566843", "", "3"], ["12.50", "1,234.56", "1,234"], [12.5, 1234.56, 1234.0])])
def test_tableau_a_remplir_dans_la_langue_affichee(monkeypatch, langue, affiches, saisis, lus):
    """Une colonne « nombre » de Streamlit oublie « 12,50 » sans rien dire : ici la virgule est lue, et une case laissée telle
    quelle garde toutes ses décimales."""
    from src import affichage
    tableau, montre = pd.DataFrame({"quantite": [1.1556684321, None, 3.0], "prix": [722.8915662650602, 10.0, 5.0]}, index=[7, 3, 9]), {}

    def editeur(t, **options):                                                       # l'utilisateur remplit la colonne « prix »
        montre.update(t)
        return t.assign(prix=saisis).reset_index(drop=True)

    monkeypatch.setattr(affichage.st, "data_editor", editeur)
    langues.definir(langue)
    try:
        rempli = affichage.tableau_a_remplir(tableau, ["quantite", "prix"])
    finally:
        langues.definir("fr")
    assert list(montre["quantite"]) == affiches
    assert rempli["quantite"].iloc[0] == 1.1556684321 and pd.isna(rempli["quantite"].iloc[1]) and list(rempli["prix"]) == lus and list(rempli.index) == [7, 3, 9]


def test_aucun_nombre_modifiable_sans_virgule():
    """Les colonnes de nombres que l'utilisateur remplit passent par affichage.colonne_nombre."""
    for fichier in (Path(__file__).resolve().parent.parent / "src").glob("vues_*.py"):
        for debut in re.finditer(r"st\.data_editor\(", fichier.read_text(encoding="utf-8")):
            bloc = fichier.read_text(encoding="utf-8")[debut.start():debut.start() + 1500].split("\n\n")[0]
            for colonne in re.findall(r'"(\w+)": st\.column_config\.NumberColumn', bloc):
                assert f'"{colonne}"' in re.search(r"disabled=\[(.*?)\]", bloc).group(1), f"{fichier.name} : {colonne}"


def test_un_chiffre_inconnu_s_ecrit_avec_un_tiret():
    """Portefeuille ouvert hier : pas encore de volatilité ni de bêta. « — », jamais « nan % »."""
    from src import interface, rapport
    inconnu = float("nan")
    assert {f(inconnu) for f in (interface.euros, interface.euros_cents, interface.pct, interface.nombre, interface.nombre_signe, rapport.euros, rapport.pct, rapport.nombre)} == {"—"}
    barres = interface.chocs([{"nom": "Baisse", "detail": "", "variation": inconnu, "montant": "—"}, {"nom": "Hausse", "detail": "", "variation": 0.1, "montant": "1 €"}])
    assert "nan" not in barres and "width:100.0%" in barres
