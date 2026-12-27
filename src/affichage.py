"""affichage.py — Ce que toutes les pages utilisent pour écrire à l'écran : un morceau de HTML, un graphique, une carte."""

import inspect
import re

import pandas as pd
import streamlit as st

from . import graphiques_interactifs as gi
from . import langues
from .import_fichier import convertir_nombres
from .interface import nombre_lisible

TOUTE_LA_LARGEUR = {"width": "stretch"} if "width" in inspect.signature(st.plotly_chart).parameters else {"use_container_width": True}    # Streamlit < 1.51

_INSECABLES = re.compile(r"(?<=«) | (?=[»:;?%€])")


def html(morceau):
    """Affiche un morceau de HTML produit par src/interface.py. En français, l'espace qui suit « ou précède » : ; ? % € est
    insécable : la ponctuation ne se retrouve jamais seule en bout de ligne."""
    st.markdown(morceau if "<style" in morceau else _INSECABLES.sub("\u00a0", morceau), unsafe_allow_html=True)


def graphique(figure):
    """Affiche un graphique Plotly, aux couleurs du thème, sur toute la largeur disponible."""
    st.plotly_chart(gi.theme_figure(figure), config=gi.CONFIG_PLOTLY, **TOUTE_LA_LARGEUR)


def colonne_nombre(libelle, **options):
    """Colonne de nombres d'un tableau à remplir. Du texte, parce qu'une colonne « nombre » de Streamlit oublie sans rien dire un
    « 12,50 » tapé avec sa virgule, et n'affiche que trois décimales en français."""
    droite = {"alignment": "right"} if "alignment" in inspect.signature(st.column_config.TextColumn).parameters else {}     # Streamlit < 1.56
    return st.column_config.TextColumn(libelle, validate=r"^[\d\s.,]*$", **droite, **options)


def _nombre_saisi(texte):
    if langues.anglais() and re.fullmatch(r"\d{1,3}(,\d{3})+", str(texte).strip()):             # « 1,234 » : mille deux cent trente-quatre
        texte = texte.replace(",", "")
    return convertir_nombres(pd.Series([texte])).iloc[0]


def tableau_a_remplir(tableau, nombres, vide=None, **options):
    """st.data_editor dont les colonnes « nombres » s'écrivent et se lisent dans la langue affichée ; renvoie le tableau rempli.
    vide : texte des cases vides (Streamlit < 1.52 : la case reste blanche)."""
    indication = {"placeholder": vide} if vide and "placeholder" in inspect.signature(st.data_editor).parameters else {}
    textes = {c: pd.Series([nombre_lisible(x, 8) if pd.notna(x) else None if indication else "" for x in tableau[c]], index=tableau.index, dtype=object) for c in nombres}
    rempli = pd.DataFrame(st.data_editor(tableau.assign(**textes), hide_index=True, width="stretch", num_rows="fixed", **indication, **options)).set_axis(tableau.index)
    for c in nombres:                                                                              # une case inchangée garde toutes ses décimales
        rempli[c] = [avant if apres == texte else _nombre_saisi(apres) for avant, texte, apres in zip(tableau[c], textes[c], rempli[c])]
    return rempli.astype(dict.fromkeys(nombres, float))


def cadre(nom, cle=""):
    """Une carte : à utiliser avec « with ». Streamlit ne marque pas ses encadrés ; la clé permet à la feuille de style de les
    reconnaître (.st-key-cadre_…). cle : pour distinguer les cartes d'une même boucle."""
    return st.container(border=True, key=f"cadre_{nom}{f'_{cle}' if cle else ''}")


def choisir(intitule, options, cle, defaut=None, **reglages):
    """Choix à boutons dont une option est toujours active : cliquer sur celle qui l'est déjà ne la retire pas. Le choix est gardé
    sous `cle` (st.session_state)."""
    dernier = st.session_state.get(f"{cle}_dernier")
    if st.session_state.get(cle) not in options:
        st.session_state[cle] = dernier if dernier in options else defaut if defaut is not None else options[0]
    st.session_state[f"{cle}_dernier"] = st.session_state[cle]
    st.segmented_control(intitule, options, key=cle, **{"label_visibility": "collapsed", **reglages})
    return st.session_state[cle]
