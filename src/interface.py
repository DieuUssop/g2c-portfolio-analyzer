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
from math import floor, log10

from .langues import anglais, t
from .theme import couleur


# ----------------------------------------------------------------------
# Mise en forme des nombres (à la française, ou à l'anglaise si l'anglais
# est choisi dans la barre latérale)
# ----------------------------------------------------------------------
def euros(x, signe=False):
    """1234.5 -> '1 235 €' (ou '+1 235 €' avec signe=True) ; en anglais '€1,235' ; « — » si le chiffre n'existe pas."""
    if x != x:
        return "—"
    if anglais():
        prefixe = "-" if x < 0 else ("+" if signe else "")
        return f"{prefixe}€{abs(x):,.0f}"
    texte = f"{x:+,.0f}" if signe else f"{x:,.0f}"
    return texte.replace(",", "\u202f") + " €"      # espace fine insécable


def euros_cents(x, signe=False):
    """1234.5 -> '1 234,50 €' (montants d'espèces, frais : au centime) ; en anglais '€1,234.50'."""
    if x != x:
        return "—"
    if anglais():
        prefixe = "-" if x < 0 else ("+" if signe else "")
        return f"{prefixe}€{abs(x):,.2f}"
    texte = f"{x:+,.2f}" if signe else f"{x:,.2f}"
    return texte.replace(",", "\u202f").replace(".", ",") + " €"


def pct(x, signe=True, decimales=2):
    """0.1234 -> '+12,34 %' ; en anglais '+12.34%'."""
    if x != x:
        return "—"
    texte = f"{x * 100:+.{decimales}f}" if signe else f"{x * 100:.{decimales}f}"
    if not texte.strip("+-0."):                                    # jamais « -0,0 % »
        texte = texte.lstrip("+-")
    return texte + "%" if anglais() else texte.replace(".", ",") + " %"


def nombre(x, decimales=2):
    """1.234 -> '1,23' ; en anglais '1.23'."""
    texte = f"{x:.{decimales}f}" if x == x else "—"
    return texte if anglais() else texte.replace(".", ",")


def nombre_signe(x, decimales=1):
    """12.34 -> '+12,3' (points de pourcentage)."""
    if x != x:
        return "—"
    return f"{x:+.{decimales}f}" if anglais() else f"{x:+.{decimales}f}".replace(".", ",")


def nombre_lisible(x, decimales=6):
    """Nombre sans zéros inutiles : 25.295 -> '25,295' ; 1340.6 -> '1 340,60' (deux décimales dès qu'il y en a)."""
    texte = f"{x:,.{decimales}f}"
    if "." in texte:                                 # jamais les zéros de « 2 500 »
        texte = texte.rstrip("0").rstrip(".")
    if "." in texte and len(texte.split(".")[1]) == 1:
        texte += "0"
    return texte if anglais() else texte.replace(",", "\u202f").replace(".", ",")


def decimales_prix(x):
    """Décimales utiles pour le prix d'un titre : deux, ou assez pour garder trois chiffres sous 1 € (Jakarta : 0,00312 €)."""
    return 2 if not x or x != x or abs(x) >= 1 else min(12, 2 - floor(log10(abs(x))))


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


def etat_des_cours(source, date_cours=None):
    """(couleur du point, phrase) : cours en direct, de secours, ou gardés en mémoire hors connexion."""
    if "direct" in source.lower():
        return "point-vert", (t("Cours en direct (sources de secours : Yahoo Finance injoignable)") if "secours" in source.lower()
                              else t("Cours en direct (Yahoo Finance)"))
    if date_cours is not None:
        from .langues import date as date_lisible
        return "point-orange", t("Hors ligne : cours du {date}", date=date_lisible(date_cours))
    return "point-orange", t("Cours en cache (hors ligne)")


def entete(titre, resume="", infos=(), cours=None, chiffres=()):
    """En-tête d'une page : titre, une phrase, puis une ligne d'informations. cours : (couleur, phrase) de etat_des_cours ;
    chiffres : [(texte, sens)], la valeur et le gain, rappelés hors de la Vue d'ensemble ; infos : textes, ou (intitulé, chiffre, sens)."""
    ligne = "".join(f'<b class="{sens}">{escape(x)}</b>' for x, sens in chiffres)
    ligne += f'<span class="entete-badge"><i class="point {cours[0]}"></i>{escape(cours[1])}</span>' if cours else ""
    ligne += "".join(f"<span>{escape(x)}</span>" if isinstance(x, str) else f'<span>{escape(x[0])} <strong class="{x[2]}">{escape(x[1])}</strong></span>' for x in infos)
    phrase = f'<p class="entete-resume">{escape(resume)}</p>' if resume else ""
    return f'<div class="entete"><h1 class="entete-titre">{escape(titre)}</h1>{phrase}<div class="entete-infos">{ligne}</div></div>'


def carte(label, valeur, detail="", aide=""):
    """Une carte de chiffre clé.

    label  : intitulé (ex. "Volatilité")
    valeur : le chiffre, déjà mis en forme (ex. "9,64 %")
    detail : ligne sous le chiffre, peut contenir une pastille (HTML)
    aide   : texte affiché au survol du petit "?"
    """
    bulle = _bulle(aide)
    ligne_detail = f'<div class="kpi-detail">{detail}</div>' if detail else ""
    return (f'<div class="kpi"><div class="kpi-label">{escape(label)}{bulle}</div>'
            f'<div class="kpi-valeur">{escape(valeur)}</div>{ligne_detail}</div>')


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
    """Liste « intitulé, valeur » en petits caractères (Réglages).

    replie : (titre, lignes) facultatif, affiché replié sous la liste (ex. les taux de change)."""
    en_lignes = lambda x: "".join(f"<div><b>{escape(k)}</b><span>{escape(v)}</span></div>" for k, v in x)
    suite = f'<details class="infos-replie"><summary>{escape(replie[0])}</summary>{en_lignes(replie[1])}</details>' if replie and replie[1] else ""
    return f'<div class="infos">{en_lignes(lignes)}{suite}</div>'


def liste_variations(lignes):
    """Liste défilante : nom, code, variation du jour en barre depuis le centre ; au survol, l'effet en euros sur la ligne détenue.
    lignes : [dict(nom, detail, variation (fraction ou None), texte, survol)]."""
    borne = max((abs(l["variation"]) for l in lignes if l["variation"] is not None), default=0) or 1
    corps = ""
    for l in lignes:
        v = l["variation"] or 0.0
        barre = f'<i class="{tendance(v)}" style="{"left" if v >= 0 else "right"}:50%;width:{abs(v) / borne * 50:.1f}%"></i>'
        corps += (f'<div class="var"><span class="var-nom" title="{escape(l["nom"])}">{escape(l["nom"])}<small>{escape(l["detail"])}</small></span><span class="var-barre">{barre}</span>'
                  f'<span class="var-pct {tendance(v)}">{escape(l["texte"])}</span><span class="var-survol {tendance(v)}">{escape(l["survol"])}</span></div>')
    return f'<div class="variations" tabindex="0">{corps}</div>'


def _montant_part(p):
    return euros(p["montant"]) if p.get("montant") else ""


def barres_parts(parts, reste=""):
    """Répartition en barres horizontales triées : nom, barre proportionnelle à la plus grande part, pourcentage ; au survol, le
    montant en euros. parts : liste de dict(nom, poids, montant) ; reste : ce qui n'est pas dans la liste, en une phrase."""
    plus_grand = max((p["poids"] for p in parts), default=0) or 1
    lignes = "".join(
        f'<div class="barre-part"><span class="barre-part-nom" title="{escape(p["nom"])}">{escape(p["nom"])}</span>'
        f'<span class="barre-part-piste"><span class="barre-part-valeur" style="width:{max(p["poids"] / plus_grand * 100, 1.5):.1f}%"></span></span>'
        f'<span class="barre-part-pct">{escape(pct(p["poids"], signe=False, decimales=1))}</span>'
        f'<span class="barre-part-montant">{escape(_montant_part(p))}</span></div>'
        for p in sorted(parts, key=lambda x: (x["nom"].startswith(("Autres", "Other")), -x["poids"])))
    return f'<div class="barres-parts">{lignes}</div>' + (f'<p class="tableau-pied">{escape(reste)}</p>' if reste else "")


def _texte_css(texte):
    """Texte utilisable dans une propriété CSS content: "..." (sans guillemet ni barre oblique inverse,
    que le Markdown de Streamlit pourrait réinterpréter)."""
    return (str(texte).replace("\\", "/").replace('"', "”").replace("<", "‹").replace(">", "›")
            .replace("\n", " "))


def style_menu(actif):
    """Repère de la page affichée dans le menu (le bouton d'une page porte la clé « menu_<page> »)."""
    if actif is None:
        return ""
    bouton = f'section[data-testid="stSidebar"] .st-key-menu_{actif} button'
    return (f'<style>{bouton} {{ background: var(--fond-actif) !important; }}'
            f'{bouton} :is(p, [data-testid="stIconMaterial"]) {{ color: var(--primaire) !important; font-weight: 600 !important; }}</style>')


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
            # zones d'envoi de la page (« Ajouter des opérations », « Mon compte ») : « Upload » et « 200MB per file » remplacés aussi
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] :is(section, span, div) > button[data-testid="stBaseButton-secondary"]::after,'
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] > button::after {{ content: "{_texte_css(bouton_principal or bouton)}"; }}'
            f'[data-testid="stMain"] [data-testid="stFileUploaderDropzone"]::after {{ content: "{_texte_css(consigne)}"; }}'
            "</style>")


COCHE = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8.5 6.5 11.5 12.5 4.5"/></svg>'


def preuve(texte):
    """Ligne cochée : le calcul trouvé dans le document (quantité × cours = montant)."""
    return f'<div class="preuve">{COCHE}<span>{escape(texte)}</span></div>'


def operations_lues(titre, lignes, reste=""):
    """Ce qui a été lu dans un avis. lignes : [(phrase, date, calcul qui le prouve, frais)]."""
    corps = "".join(
        f'<div class="lu"><span class="lu-coche">{COCHE}</span><div class="lu-texte"><div>{escape(phrase)}</div>'
        f'<small>{escape("  ".join(x for x in (calcul, frais) if x))}</small></div><time>{escape(date)}</time></div>'
        for phrase, date, calcul, frais in lignes)
    pied = f'<div class="lu-reste">{escape(reste)}</div>' if reste else ""
    return f'<div class="lus"><div class="section-titre">{escape(titre)}</div>{corps}{pied}</div>'


def pied_de_page(texte):
    return f'<div class="pied">{escape(texte)}</div>'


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
    """« ? » : la phrase s'affiche au survol et au clavier (assets/style.css)."""
    return f'<span class="kpi-aide" tabindex="0" data-aide="{escape(texte)}">?</span>' if texte else ""


def barre_empilee(parts):
    """« Où est votre argent » : une barre découpée en parts et sa légende ; survoler l'une met l'autre en avant et montre le
    montant. parts : [dict(nom, poids, montant, couleur)]."""
    total = sum(p["poids"] for p in parts) or 1
    barre = "".join(f'<i class="part-{n}" style="flex-grow:{p["poids"] / total * 100:.2f};background:{escape(couleur(p["couleur"]))}"></i>' for n, p in enumerate(parts))
    legende = "".join(f'<span class="part-{n}"><i style="background:{escape(couleur(p["couleur"]))}"></i>{escape(p["nom"])}'
                      f'<b>{escape(pct(p["poids"] / total, signe=False, decimales=1))}</b><em>{escape(_montant_part(p))}</em></span>' for n, p in enumerate(parts))
    return f'<div class="empile-bloc"><div class="empile">{barre}</div><div class="empile-legende">{legende}</div></div>'


# ----------------------------------------------------------------------
# Page Diversification
# ----------------------------------------------------------------------
def entete_diversification(titre, texte, compte, points, titre_bien, bien):
    """Le constat en une phrase, un point par repère (plein : dans la zone de confort), et ce qui va bien."""
    pastilles = "".join(f'<li class="{niveau}"><i></i>{escape(nom)}</li>' for nom, niveau in points)
    atouts = "".join(f"<li>{COCHE}<span>{escape(x)}</span></li>" for x in bien)
    return (f'<div class="div-tete"><div><h2>{escape(titre)}</h2><p>{escape(texte)}</p><div class="div-compte">{escape(compte)}</div><ul class="div-points">{pastilles}</ul></div>'
            + (f'<div><h3>{escape(titre_bien)}</h3><ul class="div-bien">{atouts}</ul></div>' if atouts else "") + "</div>")


def reglettes(lignes):
    """Une réglette par repère : zone de confort, marché mondial, portefeuille. La ligne s'ouvre pour le détail (<details>), elle
    l'est déjà quand le chiffre sort de la zone."""
    blocs = []
    for l in lignes:
        monde = f'<i class="r-monde" style="left:{l["monde"] * 100:.1f}%"><em>{escape(l["texte_monde"])}</em></i>' if l["monde"] else ""
        phrases = "".join(f"<p>{escape(x)}</p>" for x in l["phrases"]) + (f'<p class="r-piste">{escape(l["piste"])}</p>' if l["piste"] else "")
        blocs.append(
            f'<details class="reglette {l["niveau"]}"{"" if l["niveau"] == "ok" else " open"}><summary>'
            f'<span class="r-nom">{escape(l["nom"])}<small>{escape(l["sujet"])}</small></span>'
            f'<span class="r-barre"><i class="r-zone" style="width:{l["confort"] * 100:.1f}%"><em>{escape(l["texte_confort"])}</em></i>{monde}'
            f'<i class="r-point" style="left:{min(l["part"], 1) * 100:.1f}%"></i></span>'
            f'<span class="r-valeur">{escape(l["valeur"])}</span><span class="r-etat">{escape(l["etat"])}</span></summary>'
            f'<div class="r-detail">{phrases}</div></details>')
    return f'<div class="reglettes">{"".join(blocs)}</div>'


def constats(lignes):
    """Autres points à regarder : [(titre, explication, pistes)]."""
    return '<div class="constats">' + "".join(
        f'<div class="constat"><b>{escape(titre)}</b>' + (f"<p>{escape(texte)}</p>" if texte else "")
        + "".join(f'<p class="r-piste">{escape(p)}</p>' for p in pistes) + "</div>" for titre, texte, pistes in lignes) + "</div>"


def versement(zones):
    """Où irait le prochain versement : une ligne par zone, sa part avant et après, et son poids dans le monde."""
    echelle = max([z["monde"] for z in zones] + [z["apres"] for z in zones] + [0.01]) * 1.1
    pour = lambda x: f"{x / echelle * 100:.1f}%"
    return '<div class="versement">' + "".join(
        f'<div class="v-zone"><div class="v-tete"><b>{escape(z["zone"])}</b><strong>{escape(z["montant"])}</strong></div>'
        f'<div class="v-barre"><i class="v-avant" style="width:{pour(z["avant"])}"></i>'
        f'<i class="v-gain" style="left:{pour(z["avant"])};width:{pour(max(z["apres"] - z["avant"], 0))}"></i><i class="v-monde" style="left:{pour(z["monde"])}"></i></div>'
        f'<p>{escape(z["texte"])}</p><p class="v-ligne">{escape(z["ligne"])}</p></div>' for z in zones) + "</div>"


def chocs(lignes):
    """Une ligne par scénario (ou par groupe de titres) : son nom, une barre proportionnelle à la perte ou au gain, le chiffre ; au
    survol, l'autre chiffre. lignes : [dict(nom, detail, variation, montant, texte, sens)] ; texte : remplace la variation en % ;
    sens : « neutre » quand la barre n'est ni un gain ni une perte."""
    borne = max((abs(l["variation"]) for l in lignes if l["variation"] == l["variation"]), default=0) or 1
    largeur = lambda x: f"{abs(x) / borne * 100:.1f}%" if x == x else "0"
    return '<div class="chocs">' + "".join(
        f'<div class="choc {l.get("sens") or tendance(l["variation"])}"><span class="choc-nom">{escape(l["nom"])}<small>{escape(l["detail"])}</small></span>'
        f'<b>{escape(l.get("texte") or pct(l["variation"], decimales=1))}</b><em>{escape(l["montant"])}</em><span class="choc-barre"><i style="width:{largeur(l["variation"])}"></i></span></div>' for l in lignes) + "</div>"


def tableau(entetes, lignes, textes=1, teintes=(), pied="", haut=False):
    """Tableau de résultats : les `textes` premières colonnes à gauche, les chiffres à droite, la ligne survolée éclairée. lignes : textes
    déjà mis en forme ; teintes : rangs des colonnes en vert ou rouge selon leur signe ; pied : phrase en dessous ; haut : défile s'il est long."""
    couleur_de = lambda k, x: (" negative" if str(x).startswith(("-", "\u2212")) else " positive" if str(x).startswith("+") else "") if k in teintes else ""
    cellules = lambda ligne, balise: "".join(f'<{balise} class="{"texte" if k < textes else "chiffre"}{couleur_de(k, x) if balise == "td" else ""}"' + (f' title="{escape(str(x))}"' if k == 0 and balise == "td" else "")
                                             + f">{escape(str(x))}</{balise}>" for k, x in enumerate(ligne))
    corps = "".join(f"<tr>{cellules(l, 'td')}</tr>" for l in lignes)
    phrase = f'<p class="tableau-pied">{escape(pied)}</p>' if pied else ""
    return f'<div class="tableau{" haut" if haut else ""}" tabindex="0"><table><thead><tr>{cellules(entetes, "th")}</tr></thead><tbody>{corps}</tbody></table></div>{phrase}'


def ecarts_cible(lignes, legende):
    """Une ligne par poche : part actuelle en barre, cible en trait, écart ; au survol, l'écart en euros.
    lignes : [dict(nom, actuel, cible (fractions), texte, ecart, survol)]."""
    echelle = max([l["actuel"] for l in lignes] + [l["cible"] for l in lignes] + [0.01]) * 1.06
    pour = lambda x: f"{x / echelle * 100:.1f}%"
    return '<div class="ecarts">' + "".join(
        f'<div class="ecart"><span class="ecart-nom" title="{escape(l["nom"])}">{escape(l["nom"])}</span><span class="ecart-barre"><i style="width:{pour(l["actuel"])}"></i><u style="left:{pour(l["cible"])}"></u></span>'
        f'<b>{escape(l["texte"])}</b><span class="ecart-ecart">{escape(l["ecart"])}</span><span class="ecart-survol">{escape(l["survol"])}</span></div>' for l in lignes) + f'<p>{escape(legende)}</p></div>'

