"""
interface.py — Les "briques" visuelles du tableau de bord.

Chaque fonction renvoie un petit morceau de HTML, mis en forme par le
fichier assets/style.css. app.py les affiche avec :
    st.markdown(morceau_html, unsafe_allow_html=True)

Pourquoi du HTML ? Les composants de base de Streamlit sont pratiques mais
peu personnalisables. Ces briques donnent un rendu plus soigné (cartes,
bandeau, pastilles colorées) tout en gardant app.py lisible.

⚠️ Streamlit interprète le texte comme du Markdown : une ligne HTML qui
commence par 4 espaces serait affichée comme du code. On construit donc
chaque morceau sur une seule ligne, sans indentation.
"""

from html import escape

from .langues import anglais, t, td
from .theme import couleur


# ----------------------------------------------------------------------
# Mise en forme des nombres (à la française, ou à l'anglaise si l'anglais
# est choisi dans la barre latérale)
# ----------------------------------------------------------------------
def euros(x, signe=False):
    """1234.5 -> '1 235 €' (ou '+1 235 €' avec signe=True) ; en anglais '€1,235'."""
    if anglais():
        prefixe = "-" if x < 0 else ("+" if signe else "")
        return f"{prefixe}€{abs(x):,.0f}"
    texte = f"{x:+,.0f}" if signe else f"{x:,.0f}"
    return texte.replace(",", "\u202f") + " €"      # espace fine insécable


def euros_cents(x, signe=False):
    """1234.5 -> '1 234,50 €' (montants d'espèces, frais : au centime) ; en anglais '€1,234.50'."""
    if anglais():
        prefixe = "-" if x < 0 else ("+" if signe else "")
        return f"{prefixe}€{abs(x):,.2f}"
    texte = f"{x:+,.2f}" if signe else f"{x:,.2f}"
    return texte.replace(",", "\u202f").replace(".", ",") + " €"


def pct(x, signe=True, decimales=2):
    """0.1234 -> '+12,34 %' ; en anglais '+12.34%'."""
    texte = f"{x * 100:+.{decimales}f}" if signe else f"{x * 100:.{decimales}f}"
    return texte + "%" if anglais() else texte.replace(".", ",") + " %"


def nombre(x, decimales=2):
    """1.234 -> '1,23' ; en anglais '1.23'."""
    texte = f"{x:.{decimales}f}"
    return texte if anglais() else texte.replace(".", ",")


def tendance(x):
    """Classe CSS selon le signe : 'positive', 'negative' ou 'neutre'."""
    if x > 0:
        return "positive"
    if x < 0:
        return "negative"
    return "neutre"


# ----------------------------------------------------------------------
# Briques HTML
# ----------------------------------------------------------------------
def pastille(texte, sens="neutre"):
    """Petite étiquette colorée : verte (positive), rouge (negative), orange (attention) ou grise."""
    return f'<span class="pastille {sens}">{escape(texte)}</span>'


def decomposition_gain(lignes, format_euros):
    """Sous le gain total : petites cases « LATENTES +1 234 € », « RÉALISÉES −56 € »… sur deux colonnes
    (libellé discret au-dessus, montant en couleur, jamais coupé). lignes : [(libellé, montant, afficher)]."""
    cases = [f'<div class="kpi-decomp"><span class="kpi-decomp-libelle">{escape(libelle)}</span>'
             f'<span class="kpi-decomp-montant {tendance(montant)}">{escape(format_euros(montant, signe=True))}</span></div>'
             for libelle, montant, afficher in lignes if afficher]
    return f'<div class="kpi-decomp-grille">{"".join(cases)}</div>' if cases else ""


def entete(titre, surtitre, sous_titre, source, date_donnees, date_cours=None):
    """En-tête de la page : titre, état des cours (point vert en direct, orange hors connexion, avec la date
    des cours utilisés) et les infos du fichier. surtitre et date_donnees : gardés pour compatibilité."""
    en_direct = "direct" in source.lower()
    point = "point-vert" if en_direct else "point-orange"
    if en_direct and "secours" in source.lower():
        libelle = t("Cours en direct (sources de secours : Yahoo Finance injoignable)")
    elif en_direct:
        libelle = t("Cours en direct (Yahoo Finance)")
    elif date_cours is not None:
        from .langues import date as date_lisible
        libelle = t("Hors ligne : cours du {date}", date=date_lisible(date_cours))
    else:
        libelle = t("Cours en cache (hors ligne)")
    infos = "".join(f'<span>{escape(m.strip())}</span>' for m in sous_titre.split("·") if m.strip())
    return (f'<div class="entete"><div class="entete-titre">{escape(titre)}</div>'
            f'<div class="entete-badge"><span class="point {point}"></span>{escape(libelle)}</div>'
            f'<div class="entete-sous-titre">{infos}</div></div>')


def carte(label, valeur, detail="", aide="", courbe=""):
    """Une carte de chiffre clé.

    label  : intitulé (ex. "Volatilité")
    valeur : le chiffre, déjà mis en forme (ex. "9,64 %")
    detail : ligne sous le chiffre, peut contenir une pastille (HTML)
    aide   : texte affiché au survol du petit "?"
    courbe : mini-courbe à droite (HTML de mini_courbe), facultative
    """
    bulle = f'<span class="kpi-aide" title="{escape(aide)}">?</span>' if aide else ""
    ligne_detail = f'<div class="kpi-detail">{detail}</div>' if detail else ""
    return (f'<div class="kpi"><div class="kpi-label">{escape(label)}{bulle}</div>'
            f'<div class="kpi-valeur">{escape(valeur)}</div>{courbe}{ligne_detail}</div>')


def mini_courbe(valeurs, couleur="var(--primaire)", points=60):
    """Petite courbe SVG (88 × 36 px) d'une série de nombres, sans axe : la tendance d'un coup d'œil.
    La série est réduite à 60 points au plus (le HTML reste léger)."""
    v = [float(x) for x in valeurs if x == x]                      # sans les NaN
    if len(v) < 2:
        return ""
    if len(v) > points:
        pas = (len(v) - 1) / (points - 1)
        v = [v[round(i * pas)] for i in range(points)]
    bas, haut = min(v), max(v)
    etendue = (haut - bas) or 1.0
    xy = [(i * 88 / (len(v) - 1), 33 - (y - bas) / etendue * 30) for i, y in enumerate(v)]
    trace = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in xy)
    return (f'<svg class="kpi-courbe" viewBox="0 0 88 36" preserveAspectRatio="none" aria-hidden="true">'
            f'<path class="aire" d="{trace} L88 36 L0 36Z" style="fill:{couleur}"/>'
            f'<path d="{trace}" style="stroke:{couleur}"/></svg>')


def grille(cartes, colonnes=None):
    """Aligne plusieurs cartes sur une ligne (elles passent à la ligne sur petit écran) ; colonnes=1 : en pile."""
    return f'<div class="kpi-grille" style="--colonnes:{colonnes or len(cartes)}">' + "".join(cartes) + '</div>'


def titre_section(titre, sous_titre=""):
    """Titre (et sous-titre facultatif) placé en haut d'un encadré."""
    ligne = f'<div class="section-sous-titre">{escape(sous_titre)}</div>' if sous_titre else ""
    return f'<div class="section"><div class="section-titre">{escape(titre)}</div>{ligne}</div>'


def note(texte, attention=False):
    """Encadré discret pour une remarque ou un avertissement."""
    classe = "note attention" if attention else "note"
    return f'<div class="{classe}">{escape(texte)}</div>'


# Logo (refonte du 21/12/2026) : un P dont la boucle est un anneau de répartition en deux parts.
# Le fond suit le thème (encre en clair, bleu de Prusse en nuit) ; même dessin que assets/logo.svg.
LOGO_SVG = ('<svg class="logo" viewBox="0 0 64 64" aria-hidden="true">'
            '<rect width="64" height="64" rx="14" class="logo-fond"/>'
            '<rect x="17" y="11" width="7.5" height="42" rx="1.5" fill="#FFFFFF"/>'
            '<path d="M24 14.5 H31 A9.5 9.5 0 0 1 40.5 24" fill="none" stroke="#FFFFFF" stroke-width="7"/>'
            '<path d="M40.13 26.62 A9.5 9.5 0 0 1 31 33.5 H24" fill="none" class="logo-or" stroke="#D8B873" stroke-width="7"/>'
            '</svg>')


def marque(nom, sous_titre, monogramme="PT"):
    """En-tête de la barre latérale : logo, nom et sous-titre (monogramme gardé pour compatibilité)."""
    return (f'<div class="marque">{LOGO_SVG}'
            f'<div><div class="marque-nom">{escape(nom)}</div>'
            f'<div class="marque-sous-titre">{escape(sous_titre)}</div></div></div>')


def initiales(identifiant):
    """'kevin.brule' -> 'KB' ; 'kevin' -> 'KE'."""
    import re
    morceaux = [m for m in re.split(r"[._\-\s]+", str(identifiant)) if m]
    if len(morceaux) >= 2:
        return (morceaux[0][0] + morceaux[1][0]).upper()
    return str(identifiant)[:2].upper() or "?"


def compte_connecte(identifiant):
    """Pastille aux initiales et identifiant de l'utilisateur connecté."""
    return (f'<div class="compte"><div class="compte-avatar">{escape(initiales(identifiant))}</div>'
            f'<div class="compte-ident">{escape(identifiant)}</div></div>')


def separateur():
    """Fine ligne de séparation (barre latérale)."""
    return '<div class="separateur"></div>'


def bloc_titre(texte):
    """Petit titre de rubrique dans la barre latérale."""
    return f'<div class="bloc-titre">{escape(texte)}</div>'


def infos(lignes, replie=None):
    """Liste "intitulé : valeur" en petits caractères (barre latérale).

    replie : (titre, lignes) facultatif, affiché replié sous la liste (ex. les taux de change)."""
    contenu = "<br>".join(f"<b>{escape(k)}</b> · {escape(v)}" for k, v in lignes)
    if replie and replie[1]:
        titre, details = replie
        corps = "<br>".join(f"<b>{escape(k)}</b> · {escape(v)}" for k, v in details)
        contenu += f'<details class="infos-replie"><summary>{escape(titre)}</summary>{corps}</details>'
    return f'<div class="infos">{contenu}</div>'


def legende_parts(parts):
    """Légende d'un anneau, sous le graphique : pastille de couleur, nom, pourcentage aligné à droite.
    parts : liste de dict(nom, poids, couleur) (graphiques_interactifs.parts_anneau)."""
    lignes = "".join(
        f'<div class="legende-ligne"><span class="legende-pastille" style="background:{escape(couleur(p["couleur"]))}"></span>'
        f'<span class="legende-nom">{escape(p["nom"])}</span>'
        f'<span class="legende-pct">{escape(pct(p["poids"], signe=False, decimales=1))}</span>'
        f'</div>' for p in parts)
    return f'<div class="legende-parts">{lignes}</div>'


def barres_parts(parts):
    """Répartition en barres horizontales triées (refonte du 21/12/2026, skill data-display : un anneau seulement
    pour 2 à 4 parts) : nom, barre proportionnelle à la plus grande part, pourcentage aligné à droite."""
    plus_grand = max((p["poids"] for p in parts), default=0) or 1
    lignes = "".join(
        f'<div class="barre-part"><span class="barre-part-nom" title="{escape(p["nom"])}">{escape(p["nom"])}</span>'
        f'<span class="barre-part-piste"><span class="barre-part-valeur" '
        f'style="width:{max(p["poids"] / plus_grand * 100, 1.5):.1f}%"></span></span>'
        f'<span class="barre-part-pct">{escape(pct(p["poids"], signe=False, decimales=1))}</span></div>'
        for p in sorted(parts, key=lambda x: (x["nom"].startswith(("Autres", "Other")), -x["poids"])))
    return f'<div class="barres-parts">{lignes}</div>'


def _texte_css(texte):
    """Texte utilisable dans une propriété CSS content: "..." (sans guillemet ni barre oblique inverse,
    que le Markdown de Streamlit pourrait réinterpréter)."""
    return (str(texte).replace("\\", "/").replace('"', "”").replace("<", "‹").replace(">", "›")
            .replace("\n", " "))


def style_menu(legendes, actif):
    """Feuille de style du menu des espaces : la légende grise sous chaque titre (le bouton
    n° i porte la clé « menu_i »), et le repère de l'espace actif (aucun si actif est None)."""
    regles = [f'section[data-testid="stSidebar"] .st-key-menu_{i} button p::after {{ content: "{_texte_css(l)}"; }}'
              for i, l in enumerate(legendes)]
    if actif is not None:
        regles.append(f'section[data-testid="stSidebar"] .st-key-menu_{actif} button {{ '
                      f'background: var(--fond-actif) !important; border-left-color: var(--primaire) !important; }}')
        regles.append(f'section[data-testid="stSidebar"] .st-key-menu_{actif} button p {{ '
                      f'font-weight: 600 !important; color: var(--primaire-fonce) !important; }}')
    return "<style>" + "\n".join(regles) + "</style>"


def style_depot(bouton, consigne, bouton_principal=None):
    """Textes de la zone d'envoi de fichier (ceux de Streamlit sont en anglais et ne se traduisent pas)."""
    # « Parcourir » seulement sur le bouton d'ouverture : les boutons de suppression des fichiers déjà
    # envoyés (dans la même zone) gardent leur croix (assets/style.css)
    return ("<style>"
            f'section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button'
            f':not([data-testid="stFileUploaderDeleteBtn"] button):not([data-testid="stBaseButton-minimal"])'
            f':not([data-testid*="Delete"]):not([data-testid*="Delete"] button)::after '
            f'{{ content: "{_texte_css(bouton)}"; }}'
            f'section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]::after '
            f'{{ content: "{_texte_css(consigne)}"; }}'
            # zones d'envoi de la page principale (« Ajouter des opérations », « Mon compte ») : textes de
            # Streamlit (« Upload », « 200MB per file ») remplacés aussi (revue du 23/11/2026)
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] > button,'
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] > span > button'
            f'{{ font-size: 0 !important; }}'
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] > button::after,'
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] > span > button::after'
            f'{{ content: "{_texte_css(bouton_principal or bouton)}"; font-size: 0.85rem; }}'
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] > button svg,'
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] > span > button svg {{ display: none; }}'
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzoneInstructions"] {{ display: none !important; }}'
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"]::after'
            f'{{ content: "{_texte_css(consigne)}"; font-size: 0.8rem; color: var(--texte-3); }}'
            "</style>")


def pied_de_page(texte):
    return f'<div class="pied">{escape(texte)}</div>'


NIVEAUX = {"ok": ("Bon", "positive"), "attention": ("À surveiller", "attention"), "alerte": ("À corriger", "negative")}


def pastille_niveau(niveau):
    """Pastille verte « Bon », orange « À surveiller » ou rouge « À corriger »."""
    if niveau is None:
        return pastille(t("Non concerné"), "neutre")
    texte, sens = NIVEAUX[niveau]
    return pastille(t(texte), sens)


def synthese(cases):
    """Cases de synthèse : [(nom, niveau, chiffre clé), ...]."""
    contenu = "".join(
        f'<div class="synthese-case"><div class="synthese-nom">{escape(nom)}</div>{pastille_niveau(niveau)}'
        f'<div class="synthese-chiffre">{escape(chiffre)}</div></div>' for nom, niveau, chiffre in cases)
    return f'<div class="synthese">{contenu}</div>'


def constat(niveau, dimension, titre, risque="", pistes=()):
    """Un constat du diagnostic : niveau, ce qu'on observe, le risque, les pistes."""
    liste = "".join(f"<li>{escape(p)}</li>" for p in pistes)
    return (f'<div class="constat {niveau}"><div class="constat-entete">{pastille_niveau(niveau)}'
            f'<span class="constat-dimension">{escape(dimension)}</span></div>'
            f'<div class="constat-titre">{escape(titre)}</div>'
            + (f'<div class="constat-risque">{escape(risque)}</div>' if risque else "")
            + (f'<ul class="constat-pistes">{liste}</ul>' if liste else "") + '</div>')


# ----------------------------------------------------------------------
# Prise en main (revue du 14/11/2026) : bienvenue, « Ce qu'il faut retenir »
# ----------------------------------------------------------------------
def bienvenue(titre, sous_titre, etapes):
    """Carte d'accueil du premier lancement : étapes numérotées [(titre, texte)]."""
    cases = "".join(f'<div class="bienvenue-etape"><div class="bienvenue-num">{i}</div>'
                    f'<div><div class="bienvenue-etape-titre">{escape(a)}</div>'
                    f'<div class="bienvenue-etape-texte">{escape(b)}</div></div></div>'
                    for i, (a, b) in enumerate(etapes, start=1))
    return (f'<div class="bienvenue"><div class="bienvenue-titre">{escape(titre)}</div>'
            f'<div class="bienvenue-sous-titre">{escape(sous_titre)}</div>'
            f'<div class="bienvenue-etapes">{cases}</div></div>')


def bandeau_exemple(texte):
    """Bandeau discret « Vous regardez un portefeuille d'exemple »."""
    return f'<div class="bandeau-exemple">{escape(texte)}</div>'


def retenir(titre, lignes):
    """Encadré « Ce qu'il faut retenir » : lignes [(niveau, texte)], niveau = couleur du point."""
    couleurs = {"positive": "positive", "ok": "positive", "negative": "negative", "alerte": "negative",
                "attention": "attention", "neutre": "neutre"}
    items = "".join(f'<li><span class="retenir-point {couleurs.get(n, "neutre")}"></span>{escape(texte)}</li>'
                    for n, texte in lignes)
    return f'<div class="retenir"><div class="retenir-titre">{escape(titre)}</div><ul>{items}</ul></div>'


def surligner_depot():
    """Fait clignoter doucement la zone d'envoi de fichier de la barre latérale (premier lancement)."""
    return ('<style>section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]'
            '{ animation: depot-pulse 1.8s ease-in-out 4; outline: 2px solid var(--primaire); }</style>')


def _bulle(texte):
    return f'<span class="kpi-aide" title="{escape(texte)}">?</span>' if texte else ""


def heros(libelle, valeur, delta=None, detail="", aide=""):
    """Haut du grand bloc : valeur du portefeuille en très grand (le symbole € en gris), puis la variation
    sur la période choisie. delta : (texte de la puce, sens « positive / negative / neutre », phrase)."""
    texte = escape(valeur)
    if texte.endswith(" €"):                                     # « 1 316 760 € » : symbole plus discret
        texte = texte[:-2] + '<span>\u202f€</span>'
    ligne_delta = ""
    if delta:
        puce, sens, phrase = delta
        fleche = {"positive": "▲ ", "negative": "▼ "}.get(sens, "")
        ligne_delta = (f'<div class="heros-delta"><span class="puce {sens}">{fleche}{escape(puce)}</span>'
                       f'<span>{escape(phrase)}</span></div>')
    ligne_detail = f'<div class="heros-detail">{escape(detail)}</div>' if detail else ""
    return (f'<div class="heros"><div class="heros-libelle">{escape(libelle)}{_bulle(aide)}</div>'
            f'<div class="heros-grand">{texte}</div>{ligne_delta}{ligne_detail}</div>')


def synthese_heros(chiffres, decomposition, format_euros):
    """Colonne de droite du grand bloc. chiffres : [(libellé, valeur mise en forme, détail, sens, aide)] ;
    decomposition : [(libellé, montant, afficher)], alignée comme sur un relevé."""
    blocs = "".join(
        f'<div><div class="synth-libelle">{escape(l)}{_bulle(aide)}</div>'
        f'<div class="synth-valeur {sens}">{escape(v)}</div><div class="synth-detail">{escape(d)}</div></div>'
        for l, v, d, sens, aide in chiffres)
    lignes = "".join(f'<div><span>{escape(l)}</span><b class="{tendance(m)}">{escape(format_euros(m, signe=True))}</b></div>'
                     for l, m, afficher in decomposition if afficher)
    return f'<div class="synth">{blocs}' + (f'<div class="synth-decomp">{lignes}</div>' if lignes else "") + '</div>'


def barre_empilee(parts, constat=""):
    """« Où est votre argent » : une barre découpée en parts, la légende (nom, %) et une phrase.
    parts : [dict(nom, poids, couleur)] ; constat : phrase déjà en HTML (chiffres en <b>)."""
    total = sum(p["poids"] for p in parts) or 1
    barre = "".join(f'<i style="width:{p["poids"] / total * 100:.2f}%;background:{escape(couleur(p["couleur"]))}" '
                    f'title="{escape(p["nom"])}"></i>' for p in parts)
    legende = "".join(f'<span><i style="background:{escape(couleur(p["couleur"]))}"></i>{escape(p["nom"])}'
                      f'<b>{escape(pct(p["poids"] / total, signe=False, decimales=1))}</b></span>' for p in parts)
    phrase = f'<div class="constat-court">{constat}</div>' if constat else ""
    return f'<div class="empile">{barre}</div><div class="empile-legende">{legende}</div>{phrase}'


def principales_lignes(lignes, entetes, pied=""):
    """Liste des plus grosses lignes : sigle, nom (et sa place), poids, plus-value latente.
    lignes : [dict(sigle, nom, sous, poids, pv, sens)] ; entetes : (nom, poids, plus-value)."""
    tete = (f'<div class="lignes-tete"><span></span><span>{escape(entetes[0])}</span>'
            f'<span>{escape(entetes[1])}</span><span>{escape(entetes[2])}</span></div>')
    corps = "".join(
        f'<div class="ligne-top"><span class="ligne-sigle">{escape(l["sigle"])}</span>'
        f'<span class="ligne-nom" title="{escape(l["nom"])}">{escape(l["nom"])}<small>{escape(l["sous"])}</small></span>'
        f'<span class="num">{escape(l["poids"])}</span><span class="num {l["sens"]}">{escape(l["pv"])}</span></div>'
        for l in lignes)
    return tete + corps + (f'<div class="lignes-pied">{escape(pied)}</div>' if pied else "")


def sous_ligne(texte):
    """Petite ligne grise sous un bouton de la barre latérale (résumé de « Outils et paramètres »…)."""
    return f'<div class="sous-ligne">{escape(texte)}</div>'
