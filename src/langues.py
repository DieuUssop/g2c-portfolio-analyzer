"""
langues.py — Traduction du tableau de bord (français / anglais).

Principe :
    - dans le code, chaque texte affiché est écrit EN FRANÇAIS et passé à t() :
          t("Valeur actuelle")                       -> "Current value" en anglais
          t("Du {debut} au {fin}", debut=d, fin=f)   -> textes avec des valeurs
    - le dictionnaire TEXTES (fichier traductions.py) donne la version anglaise ;
      un texte absent du dictionnaire reste en français (rien ne plante) ;
    - td() traduit les DONNÉES (régions, secteurs, noms de scénarios...) qui
      viennent des calculs : ceux-ci restent en français, on traduit seulement
      au moment de l'affichage.

La langue est choisie dans la barre latérale (FR | EN) et mémorisée pour
chaque visiteur. Seul le tableau de bord est traduit : main.py, le rapport
PDF et les guides restent en français.

Pourquoi threading.local ? Sur un site en ligne, plusieurs visiteurs utilisent
l'application en même temps, chacun dans son propre "fil d'exécution"
(thread). Chaque fil a ainsi sa propre langue.
"""

import re
import threading
from datetime import datetime

from .traductions import DONNEES, MOTIFS, TEXTES

LANGUES = {"fr": "FR", "en": "EN"}
_etat = threading.local()
MANQUANTS = set()            # textes sans traduction rencontrés (utile pour les tests)


def definir(code):
    """Choisit la langue du visiteur actuel ("fr" ou "en")."""
    _etat.code = code if code in LANGUES else "fr"


def langue():
    return getattr(_etat, "code", "fr")


def anglais():
    return langue() == "en"


class en_francais:
    """Bloc « with » qui force le français le temps d'un calcul (le rapport PDF reste en
    français, quelle que soit la langue choisie dans le tableau de bord)."""
    def __enter__(self):
        self.avant = langue()
        definir("fr")

    def __exit__(self, *erreur):
        definir(self.avant)


_A_ACCORDER = re.compile(r"\{(\w+)[^{}]*\}|y\(ies\)|\((?:s|es|x)\)")


def _quantite(valeur):
    """12, « 1 234 » ou « 2,5 » -> nombre ; None pour un texte."""
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float, str)):
        return valeur.item() if hasattr(valeur, "item") else None
    try:
        return float(re.sub(r"\s", "", valeur).replace(",", ".")) if isinstance(valeur, str) else valeur
    except ValueError:
        return None


def _accorder(texte, valeurs):
    """« {n} opération(s) lue(s) » s'accorde avec le dernier nombre écrit avant : « 1 opération lue », « 3 opérations lues »."""
    nombre = None

    def remplacer(m):
        nonlocal nombre
        if m.group(1):
            quantite = _quantite(valeurs.get(m.group(1)))
            nombre = quantite if quantite is not None else nombre
            return m.group(0)
        pluriel = nombre is None or (abs(nombre) != 1 if anglais() else abs(nombre) >= 2)
        return ("ies" if pluriel else "y") if m.group(0) == "y(ies)" else m.group(0)[1:-1] if pluriel else ""
    return _A_ACCORDER.sub(remplacer, texte)


def t(texte, /, **valeurs):
    """Traduit un texte écrit en français ; les {noms} sont remplacés par les valeurs, et « (s) » suit le nombre qui le précède."""
    if anglais():
        traduit = TEXTES.get(texte, DONNEES.get(texte))
        if traduit is None:
            MANQUANTS.add(texte)
        texte = traduit or texte
    if not valeurs:
        return texte
    return (_accorder(texte, valeurs) if "(s)" in texte or "(es)" in texte or "(ies)" in texte or "(x)" in texte else texte).format(**valeurs)


_MOTIFS = [(re.compile(m), r) for m, r in MOTIFS]


def td(valeur):
    """Traduit une donnée (région, secteur, scénario...). Les noms propres
    (sociétés, tickers) ne sont pas dans le dictionnaire et restent tels quels."""
    if not anglais() or not isinstance(valeur, str):
        return valeur
    if valeur in DONNEES:
        return DONNEES[valeur]
    for motif, remplacement in _MOTIFS:
        if motif.fullmatch(valeur):
            return motif.sub(remplacement, valeur)
    return valeur


# ----------------------------------------------------------------------
# Formats qui dépendent de la langue
# ----------------------------------------------------------------------
def date(d):
    """16/01/2017 en français, 16 Jan 2017 en anglais."""
    return d.strftime("%d %b %Y") if anglais() else d.strftime("%d/%m/%Y")


def enumere(textes):
    """« un ; deux » en français, « one; two » en anglais (pas d'espace avant le point-virgule)."""
    return ("; " if anglais() else " ; ").join(textes)


def moment(texte):
    """« 2026-12-27 05:32 » -> « 27/12/2026 à 05:32 » (le texte tel quel s'il n'est pas une date)."""
    try:
        quand = datetime.fromisoformat(str(texte))
    except ValueError:
        return str(texte)
    return t("{date} à {heure}", date=date(quand), heure=quand.strftime("%H:%M"))


def eur(format_nombre):
    """Montant en euros dans un modèle Plotly : '%{y:,.0f} €' ou '€%{y:,.0f}'."""
    return f"€{format_nombre}" if anglais() else f"{format_nombre} €"


def eur_colonne(format_nombre):
    """Format d'une colonne de tableau Streamlit : '€%.2f' en anglais ; en français, le format « euro » de
    Streamlit (séparateurs de la langue du navigateur : « 1 234,56 € ») : un format « %.2f » afficherait
    « 1234.56 € » avec un point (revue du 23/11/2026 : plus jamais de point décimal en français)."""
    if anglais():
        return f"€{format_nombre}"
    return "euro"


def pct_colonne(format_nombre=None):
    """Format de pourcentage d'une colonne de tableau : le format « percent » de Streamlit (« 34,3 % » en
    français). ATTENTION : la colonne doit contenir une FRACTION (0,343), pas des points (34,3)."""
    return "percent"


def nombre_colonne(format_nombre="%.2f"):
    """Nombre sans unité : séparateurs de la langue du navigateur en français (« 1 234,5 »)."""
    return format_nombre if anglais() else "localized"


def espace_pct():
    """Espace avant le signe % : oui en français, non en anglais."""
    return "" if anglais() else " "
