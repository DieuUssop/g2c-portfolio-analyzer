"""
theme.py — Mode nuit (par défaut) / mode clair du tableau de bord.

Le choix se fait avec le bouton en forme de soleil ou de lune, en bas de la barre latérale. Il est
gardé pour la session et, pour un utilisateur connecté, dans ses préférences
(chiffrées avec le reste de son espace).

Trois niveaux :
    1. nos propres éléments HTML (cartes, notes, pastilles, tableaux…) : leurs
       couleurs sont des variables CSS (assets/style.css, valeurs de nuit), redéfinies
       ici pour le mode clair ;
    2. les composants de Streamlit (champs, menus, onglets, boutons, tableaux) : le
       thème de base de Streamlit est la nuit (.streamlit/config.toml) ; en mode clair,
       ils sont surchargés en CSS et les tableaux de données (dessinés dans un canvas)
       sont inversés par un filtre CSS (les couleurs restent lisibles) ;
    3. les graphiques Plotly : couleurs de texte, grilles et bulles adaptées
       (graphiques_interactifs.theme_figure).
Le rapport PDF reste toujours en clair (il est fait pour être imprimé).
"""

import threading

THEMES = {"clair": "Clair", "nuit": "Nuit"}
_etat = threading.local()


def definir(code):
    _etat.code = code if code in THEMES else "clair"


def nuit():
    code = getattr(_etat, "code", None)
    if code is None:                       # fragment Streamlit relancé seul : le choix est dans la session
        try:
            from streamlit.runtime.scriptrunner import get_script_run_ctx
            if get_script_run_ctx() is not None:
                import streamlit as st
                code = st.session_state.get("theme_actif") or st.session_state.get("theme") or "nuit"
        except Exception:
            pass
    return (code or "clair") == "nuit"     # hors de l'application (tests, rapport) : clair


# Couleurs des graphiques en mode nuit (texte, grilles, bulles d'information)
NUIT = {
    "fond": "#0C121D",
    "carte": "#131B29",
    "texte": "#EEF2F8",
    "texte_2": "#9AA6B8",
    "texte_3": "#7F8B9E",
    "grille": "#1A2333",
    "bordure": "#33415A",
}

# Couleurs « sombres » des graphiques en mode clair -> leur équivalent lisible sur fond bleu nuit
REMPLACEMENTS_NUIT = {
    "#1a1a19": "#e6ebf2",      # texte, courbe de la loi normale, médiane
    "#5f5e5a": "#b4bfcd",      # gris foncé (indice de référence, VaR normale)
    "#898781": "#8fa0b5",      # gris (axes, titres seuls)
    "#e1e0d9": "#1A2333",      # grilles
    "#a3a39e": "#7d8ba0",      # gris clair (lignes inchangées)
    "#0d366b": "#9cc3f5",      # bleu très foncé (échelles)
    "#0f2a4a": "#9cc3f5",
    "#1c5cab": "#4d8fe0",
    "#3047c9": "#8EA6FF",      # bleu de la courbe et des barres (refonte du 22/12/2026)
    "#d8712a": "#DD7D45",      # indice de référence, 2e série
    "#0f9c84": "#1EAE8F",      # Livret A, 3e série
    "#b98709": "#BE9128",      # 4e série
    "#c4508b": "#D4659C",      # 5e série
    "#2f86c5": "#4FA3D9",      # 6e série
    "#13865a": "#3ED58F",      # gains
    "#c23b2a": "#FF8170",      # pertes
    "#e3e7ee": "#1f2a3d",      # nuage de la frontière efficiente
    "#8d98ab": "#63728c",
    "#9aa3ad": "#788596",      # argent investi
    "#dde1dc": "#1A2333",
    "#e7e9ee": "#1A2333",
    "#eef0f3": "#1A2333",
    "white": "#131B29",        # contours blancs des barres et des points
    "#ffffff": "#131B29",
    "#c9cdd3": "#465266",      # part « Autres » des anneaux et des barres
    "#eceef1": "#1d2e47",      # pays sans exposition (carte du monde)
    "#f7f7f5": "#1d2e47",      # milieu de l'échelle des corrélations (corrélation nulle)
}

def couleur(code):
    """Couleur d'un graphique telle qu'affichée : son équivalent de nuit en mode nuit (légendes en HTML)."""
    return REMPLACEMENTS_NUIT.get(str(code).lower(), code) if nuit() else code


CSS_CLAIR = """
<style>
:root {
    --fond-page: #F5F6F8;
    --fond-carte: #FFFFFF;
    --fond-doux: #F0F2F5;
    --fond-barre: #FFFFFF;
    --fond-survol: rgba(15, 26, 43, 0.04);
    --fond-actif: #EEF1FC;
    --bordure: #E4E7EC;
    --bordure-forte: #C9CFD8;
    --texte: #0F1A2B;
    --texte-2: #545E6E;
    --texte-3: #667080;
    --primaire: #3047C9;
    --primaire-texte: #FFFFFF;
    --accent-doux: #EEF1FC;
    --or: #A8812F;
    --or-doux: #FBF6EA;
    --positif: #13865A;
    --positif-fond: #E6F5EE;
    --negatif: #C23B2A;
    --negatif-fond: #FBEAE7;
    --attention: #9A5E0A;
    --attention-fond: #FDF3E2;
    --neutre-fond: #EEF0F3;
    --logo-fond: #0F1A2B;
    --ombre-carte: 0 1px 2px rgba(15, 26, 43, 0.04), 0 8px 24px rgba(15, 26, 43, 0.04);
    --ombre-menu: 0 8px 28px rgba(15, 26, 43, 0.07);
}
.compte-avatar { color: #FFFFFF; }

/* Composants de Streamlit (thème de base : nuit) repeints en clair */
.stApp { color: var(--texte); }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li, .stApp h1, .stApp h2, .stApp h3,
.stApp h4, [data-testid="stWidgetLabel"] p, [data-testid="stRadio"] label p, [data-testid="stCheckbox"] label p,
[data-testid="stToggle"] label p, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] p { color: var(--texte); }
hr { border-color: var(--bordure) !important; }
[data-testid="stExpander"] details { border-color: var(--bordure) !important; background: var(--fond-carte); }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p { color: var(--texte-2) !important; }

/* Champs de saisie, listes déroulantes */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"], [data-baseweb="select"] > div,
[data-testid="stNumberInputContainer"], [data-testid="stSelectbox"] div:has(> input), [data-testid="stMultiSelect"] div:has(> input),
[data-testid="stDateInput"] div:has(> input), [data-testid="stTextInput"] div:has(> input), [data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] .react-aria-ComboBox > div, [data-testid="stMultiSelect"] .react-aria-ComboBox > div {
    background-color: #FFFFFF !important; border-color: var(--bordure-forte) !important; color: var(--texte) !important;
}
[data-baseweb="input"] input, [data-baseweb="base-input"] input, [data-baseweb="textarea"] textarea, [data-baseweb="select"] input,
[data-baseweb="select"] div, [data-testid="stSelectbox"] input, [data-testid="stMultiSelect"] input, [data-testid="stDateInput"] input,
[data-testid="stTextInput"] input, [data-testid="stNumberInputContainer"] input { color: var(--texte) !important; background: transparent !important; }
[data-baseweb="select"] svg, [data-baseweb="input"] svg, [data-testid="stSelectbox"] svg, [data-testid="stMultiSelect"] svg,
[data-testid="stDateInput"] svg { fill: var(--texte-2) !important; color: var(--texte-2) !important; }
[data-testid="stNumberInputStepDown"], [data-testid="stNumberInputStepUp"] { background-color: var(--fond-doux) !important; color: var(--texte) !important; }
[data-baseweb="popover"] [data-baseweb="menu"], [data-baseweb="popover"] ul, [data-baseweb="popover"] li,
[data-testid$="VirtualDropdown"], [data-testid$="VirtualDropdown"] *, [role="listbox"], [role="listbox"] [role="option"],
[data-testid="portal"] [role="dialog"] { background-color: #FFFFFF !important; color: var(--texte) !important; }
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"], [role="listbox"] [role="option"]:hover,
[role="listbox"] [role="option"][aria-selected="true"], [role="listbox"] [role="option"][data-focused="true"],
[role="listbox"] [role="option"][data-hovered="true"] { background-color: var(--fond-actif) !important; }
[data-testid$="VirtualDropdown"] { border: 1px solid var(--bordure) !important; }
[data-baseweb="tag"] { background-color: var(--primaire) !important; }
[data-baseweb="tooltip"] div, [data-testid="stTooltipContent"] { background-color: #FFFFFF !important; color: var(--texte) !important; }

/* Boutons */
button[data-testid="stBaseButton-secondary"], [data-testid="stPopoverButton"], button[kind="secondary"],
[data-testid="stBaseLinkButton-secondary"] { background-color: #FFFFFF !important; border-color: var(--bordure-forte) !important; color: var(--texte) !important; }
:is(button[data-testid="stBaseButton-secondary"], [data-testid="stPopoverButton"], button[kind="secondary"], [data-testid="stBaseLinkButton-secondary"]) :is(p, [data-testid="stIconMaterial"]) { color: var(--texte) !important; }
button[data-testid="stBaseButton-secondary"]:hover { border-color: var(--primaire) !important; }
button[data-variant="segmented_control"], button[data-testid="stBaseButton-segmented_control"] {
    background-color: #FFFFFF !important; border-color: var(--bordure-forte) !important; color: var(--texte-2) !important;
}
button[data-variant="segmented_control"] p { color: var(--texte-2) !important; }
button[data-variant="segmented_control"][aria-checked="true"], button[data-testid="stBaseButton-segmented_controlActive"] {
    background-color: var(--fond-actif) !important; border-color: var(--primaire) !important;
}
button[data-variant="segmented_control"][aria-checked="true"] p { color: var(--texte) !important; }
button[data-testid="stBaseButton-tertiary"], button[data-testid="stBaseButton-tertiary"] p { color: var(--primaire) !important; }
section[data-testid="stSidebar"] [class*="st-key-menu_"] button p { color: var(--texte-2) !important; }
section[data-testid="stSidebar"] [class*="st-key-menu_"] button:hover p { color: var(--texte) !important; }
section[data-testid="stSidebar"] [data-testid="stPopoverButton"] { background-color: transparent !important; }

/* Envoi de fichier, curseurs, alertes, fenêtres */
[data-testid="stFileUploaderDropzone"] { background-color: #FFFFFF !important; }
[data-testid="stFileUploaderDropzone"] :is(span, small) { color: var(--texte-2) !important; }
[data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"], [data-testid="stSliderThumbValue"] { color: var(--texte-2) !important; }
[data-testid="stAlertContainer"] { color: var(--texte) !important; }
[data-testid="stPopoverBody"] { background-color: #FFFFFF !important; border-color: var(--bordure) !important; }
[data-testid="stPopoverBody"], [data-testid="stPopoverBody"] * { color: var(--texte); }

/* Filets des encadrés, onglets défilants, légendes, bouton de la barre latérale */
[data-testid="stVerticalBlock"], [data-testid="stVerticalBlockBorderWrapper"] { border-color: var(--bordure) !important; }
[data-testid^="stTabsScroll"] { background-image: linear-gradient(to right, rgba(245, 246, 248, 0), var(--fond-page) 40%) !important;
                                color: var(--texte-2) !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--texte-3) !important; opacity: 1; }
:is([data-testid="stSidebarCollapseButton"], [data-testid="stExpandSidebarButton"], [data-testid="stSidebarHeader"]) :is(svg, button, [data-testid="stIconMaterial"]) { color: var(--texte-2) !important; }
[data-testid="stTooltipIcon"] :is(svg, button) { color: var(--texte-3) !important; stroke: var(--texte-3) !important; }
[data-testid="stTooltipIcon"] svg { fill: none !important; }
.stApp :is(input, textarea)::placeholder, [data-testid="stPopoverBody"] :is(input, textarea)::placeholder { color: var(--texte-3) !important; opacity: 1 !important; }

/* Tableaux de données : dessinés dans un canvas aux couleurs de nuit, on les inverse (teintes conservées) */
[data-testid="stDataFrame"], [data-testid="stDataEditor"], [data-testid="stTable"] { filter: invert(1) hue-rotate(180deg) contrast(1.22) brightness(1.04); }
</style>
"""
