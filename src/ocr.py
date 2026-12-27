"""
ocr.py — Lire le texte d'un PDF « image » (reconnaissance de caractères, OCR).

Pourquoi ? Un PDF peut contenir du VRAI texte (exporté par la banque : chaque
caractère est enregistré) ou seulement une IMAGE de la page (scan, photo, ou
page web imprimée avec « Microsoft Print to PDF »). Dans le second cas, il
n'y a aucun caractère à lire : il faut d'abord « regarder » l'image et y
reconnaître les lettres et les chiffres.

Moteurs utilisés (le premier disponible) :
    1. RapidOCR (bibliothèque Python, fonctionne hors connexion, installée avec
       requirements-ocr.txt et dans les installateurs) ;
    2. Tesseract, s'il est installé sur l'ordinateur.

Précautions :
    - la page peut être tournée (impression en paysage) : on essaie les 4 sens et
      on garde celui où l'on reconnaît le plus de mots utiles ;
    - un code ISIN mal lu (lettre O au lieu du chiffre 0…) est corrigé, et validé
      par sa clé de contrôle ;
    - les opérations lues ainsi sont TOUJOURS montrées pour vérification.
"""

import io
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

MOTS_UTILES = re.compile(r"quantit|cours|courtage|achat|vente|isin|ex[ée]cut|montant|brut|net|date|d[ée]bit|"
                         r"price|quantity|trade|buy|sell|proceeds|commission|settle|symbol|"
                         r"cr[ée]dit|op[ée]ration|frais", re.IGNORECASE)
_MOTEUR = {}


# ----------------------------------------------------------------------
# Moteurs de reconnaissance
# ----------------------------------------------------------------------
def _rapidocr():
    """Moteur RapidOCR (deux versions de la bibliothèque existent), ou None."""
    if "rapid" not in _MOTEUR:
        moteur = None
        try:
            from rapidocr_onnxruntime import RapidOCR
            moteur = ("ancien", RapidOCR())
        except Exception:
            try:
                from rapidocr import RapidOCR
                moteur = ("nouveau", RapidOCR())
            except Exception:
                moteur = None
        # Le sens de la page est cherché ici (texte_pdf) : le classement ligne par ligne du moteur en retournait à tort. Une bande
        # large et basse reste une page : sans cela, au-delà de 8 pour 1, elle est lue comme une seule ligne.
        for nom, valeur in (("use_angle_cls", False), ("use_cls", False), ("width_height_ratio", -1)):
            if moteur and hasattr(moteur[1], nom):
                setattr(moteur[1], nom, valeur)
        _MOTEUR["rapid"] = moteur
    return _MOTEUR["rapid"]


def _tesseract():
    return shutil.which("tesseract")


def disponible():
    """Vrai si un moteur de reconnaissance de caractères est installé."""
    return _rapidocr() is not None or _tesseract() is not None


COTE_MAX = 2400                             # une page A4 à 200 points par pouce : au-delà, RapidOCR est plus lent et lit moins bien


def _boites_rapidocr(image):
    import numpy as np
    from PIL import Image
    version, moteur = _rapidocr()
    echelle = min(1.0, COTE_MAX / max(image.size))
    if echelle < 1:
        image = image.resize((max(1, round(image.width * echelle)), max(1, round(image.height * echelle))), Image.LANCZOS)
    tableau = np.array(image.convert("RGB"))
    if version == "ancien":
        lus = [(b, t) for b, t, _ in moteur(tableau)[0] or []]
    else:
        sortie = moteur(tableau)
        boites, textes = getattr(sortie, "boxes", None), getattr(sortie, "txts", None)
        lus = [] if boites is None or textes is None else list(zip(boites, textes))
    return [(min(p[0] for p in b) / echelle, min(p[1] for p in b) / echelle, max(p[0] for p in b) / echelle, max(p[1] for p in b) / echelle, t) for b, t in lus]


def _boites_tesseract(image):
    with tempfile.TemporaryDirectory() as dossier:
        chemin = Path(dossier) / "page.png"
        image.save(chemin)
        langues = "fra+eng" if "fra" in subprocess.run([_tesseract(), "--list-langs"], capture_output=True,
                                                         text=True).stdout else "eng"
        sortie = subprocess.run([_tesseract(), str(chemin), "-", "-l", langues, "--psm", "6", "tsv"],
                                capture_output=True, text=True, timeout=120).stdout
    boites = []
    for ligne in sortie.splitlines()[1:]:
        c = ligne.split("\t")
        if len(c) == 12 and c[11].strip():
            x, y, l, h = (int(v) for v in c[6:10])
            boites.append((x, y, x + l, y + h, c[11]))
    return boites


def _lignes(boites):
    """Boîtes de mots -> lignes de texte (même hauteur = même ligne, de gauche à droite)."""
    if not boites:
        return ""
    hauteurs = sorted(b[3] - b[1] for b in boites)
    tolerance = max(4, hauteurs[len(hauteurs) // 2] * 0.6)
    lignes = []
    for b in sorted(boites, key=lambda b: (b[1] + b[3]) / 2):
        centre = (b[1] + b[3]) / 2
        if lignes and abs(lignes[-1]["centre"] - centre) <= tolerance:
            lignes[-1]["boites"].append(b)
        else:
            lignes.append({"centre": centre, "boites": [b]})
    return "\n".join("  ".join(b[4] for b in sorted(l["boites"], key=lambda b: b[0])) for l in lignes)


def texte_image(image):
    """Texte reconnu dans une image (PIL), lignes reconstituées."""
    boites = _boites_rapidocr(image) if _rapidocr() is not None else _boites_tesseract(image)
    return _lignes(boites)


def _score(texte):
    from .import_fichier import MOTIF_ISIN_TEXTE, isin_plausible
    isins = sum(1 for c in MOTIF_ISIN_TEXTE.findall(reparer_isin(texte)) if isin_plausible(c))
    return 5 * isins + len(MOTS_UTILES.findall(texte)) + len(texte) / 2000


def ameliorer(image):
    """Image plus facile à lire : niveaux de gris, contraste étiré, page redressée (inclinaison
    estimée par le profil des lignes, de −3° à +3°), puis noir et blanc (seuil d'Otsu)."""
    import numpy as np
    from PIL import ImageOps
    # le texte d'un avis couvre moins de 2 % de la page : couper autant du côté sombre noircirait les mots et leur contour
    gris = ImageOps.autocontrast(image.convert("L"), cutoff=(0.05, 2))
    # inclinaison : l'angle qui rend les lignes de texte les plus nettes (variance des sommes par ligne)
    petit = gris.resize((max(1, gris.width // 4), max(1, gris.height // 4)))
    meilleur, variance_max = 0.0, -1.0
    for angle in [a / 2 for a in range(-6, 7)]:
        essai = np.asarray(petit.rotate(angle, expand=False, fillcolor=255), dtype=float)
        variance = float(np.var((essai < 128).sum(axis=1)))
        if variance > variance_max:
            meilleur, variance_max = angle, variance
    if meilleur:
        gris = gris.rotate(meilleur, expand=True, fillcolor=255)
    # seuil d'Otsu
    histogramme = np.bincount(np.asarray(gris).ravel(), minlength=256).astype(float)
    total, moyenne_totale = histogramme.sum(), (np.arange(256) * histogramme).sum()
    poids_fond, somme_fond, seuil, ecart_max = 0.0, 0.0, 128, -1.0
    for niveau in range(256):
        poids_fond += histogramme[niveau]
        if poids_fond == 0 or poids_fond == total:
            continue
        somme_fond += niveau * histogramme[niveau]
        m1, m2 = somme_fond / poids_fond, (moyenne_totale - somme_fond) / (total - poids_fond)
        ecart = poids_fond * (total - poids_fond) * (m1 - m2) ** 2
        if ecart > ecart_max:
            seuil, ecart_max = niveau, ecart
    return gris.point(lambda v: 255 if v > seuil else 0)


def fond_sombre(image):
    """Vrai si une bonne part de la page a un fond sombre (page imprimée en « mode sombre »,
    lignes de tableau en couleur foncée) : texte clair sur fond foncé, mal lu tel quel."""
    import numpy as np
    gris = np.asarray(image.convert("L").resize((max(1, image.width // 8), max(1, image.height // 8))))
    return float((gris < 100).mean()) > 0.25


def normaliser_polarite(image):
    """Texte noir sur fond blanc partout, quelle que soit la couleur du fond de chaque zone :
    un point est du texte s'il s'écarte nettement du fond qui l'entoure (fond estimé par un
    filtre médian puis un flou). Les longs traits (bordures de tableau) sont ensuite effacés,
    car ils gênent la reconnaissance des cases."""
    import numpy as np
    from PIL import Image, ImageFilter
    gris = image.convert("L")
    pixels = np.asarray(gris).astype(np.int16)
    fond = np.asarray(gris.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.BoxBlur(6))).astype(np.int16)
    texte = np.abs(pixels - fond) > 55
    # traits : suites de points alignés bien plus longues qu'une lettre (≈ 4 hauteurs de ligne)
    try:
        from scipy.ndimage import binary_opening
        longueur = max(40, gris.height // 40)
        traits = binary_opening(texte, structure=np.ones((longueur, 1), dtype=bool)) | \
            binary_opening(texte, structure=np.ones((1, longueur * 3), dtype=bool))
        texte &= ~traits
    except ImportError:
        texte[texte.mean(axis=1) > 0.35, :] = False
    return Image.fromarray(np.where(texte, 0, 255).astype(np.uint8))


# ----------------------------------------------------------------------
# Lecture rapide et lecture ciblée
# ----------------------------------------------------------------------
# Un premier coup d'œil à basse résolution (≈ 90 points par pouce) trouve le sens de chaque page,
# saute les pages sans intérêt et repère la bande utile ; seule cette bande est ensuite lue en haute
# résolution. Les chiffres du coup d'œil ne sont JAMAIS retenus : une date mal lue (« 2028 » pour
# « 2026 ») ne serait contrôlée par aucune équation.
ECHELLE_RAPIDE = 1.25
_APERCUS = {}                               # (empreinte du PDF, page) -> boîtes du coup d'œil
_MOTIF_DATE_OCR = re.compile(r"\d{1,2}\s*[/.\-]\s*\d{1,2}\s*[/.\-]\s*\d{2,4}|\d{4}-\d{2}-\d{2}")
_MOTIF_MONTANT_OCR = re.compile(r"\d[.,]\d{2}(?!\d)")
_MOTIF_ISIN_OCR = re.compile(r"\b[A-Z]{2}[A-Z0-9]{9}\d\b")
_MOTS_SENS_OCR = re.compile(r"achat|vente|buy|sell|bought|sold|kauf|souscription|rachat|dividend|coupon",
                            re.IGNORECASE)
_PROSE = re.compile(r"\b(?:le|la|les|des|du|et|en|au|aux|une|un|pour|par|sur|dans|qui|que|est|sont|"
                    r"the|of|and|to|in|is|are|for|with)\b", re.IGNORECASE)


def _ligne_utile(texte):
    """Une ligne qui peut porter une donnée d'opération : une date, un montant, un ISIN, un mot
    de sens, ou un intitulé court (« Quantité », « Cours »). Une ligne de phrases n'en est pas une."""
    if _MOTIF_DATE_OCR.search(texte) or _MOTIF_MONTANT_OCR.search(texte) or _MOTIF_ISIN_OCR.search(texte):
        return True
    if len(_PROSE.findall(texte)) >= 3 or len(texte.split()) > 6:
        return False                        # une phrase : pas un intitulé
    return bool(re.search(r"\d", texte) or MOTS_UTILES.search(texte) or _MOTS_SENS_OCR.search(texte))


def coup_d_oeil(image, boites=None):
    """Lecture rapide d'une page (image à basse résolution). Renvoie (décision, zone, texte) :
    - ("sauter", None, texte) : page de texte suivi (conditions générales, courrier…) sans date,
      ni montant, ni code ISIN : rien à y lire ;
    - ("zone", (haut, bas), texte) : la bande verticale (en fraction de la hauteur) qui contient
      les lignes utiles — seule cette bande sera relue finement ;
    - ("tout", None, texte) : on ne sait pas (page presque vide, tournée…) : page entière."""
    if boites is None:
        boites = _boites_rapidocr(image) if _rapidocr() is not None else _boites_tesseract(image)
    texte = _lignes(boites)
    if len(boites) < 6 or len(_PROSE.findall(texte)) < 4:
        return "tout", None, texte          # trop peu de mots ou pas de phrases : sens de lecture douteux
    if not (_MOTIF_DATE_OCR.search(texte) or _MOTIF_MONTANT_OCR.search(texte) or _MOTIF_ISIN_OCR.search(texte)):
        return "sauter", None, texte
    # lignes (boîtes de même hauteur) utiles
    lignes = []
    for b in sorted(boites, key=lambda b: (b[1] + b[3]) / 2):
        centre = (b[1] + b[3]) / 2
        if lignes and abs(lignes[-1]["centre"] - centre) <= max(4, (b[3] - b[1]) * 0.6):
            lignes[-1]["boites"].append(b)
        else:
            lignes.append({"centre": centre, "boites": [b]})
    utiles = [l for l in lignes if _ligne_utile(" ".join(b[4] for b in sorted(l["boites"], key=lambda b: b[0])))]
    if not utiles:
        return "tout", None, texte
    hauteur = float(image.height)
    marge = 0.03 * hauteur
    haut = max(0.0, (min(b[1] for l in utiles for b in l["boites"]) - marge) / hauteur)
    bas = min(1.0, (max(b[3] for l in utiles for b in l["boites"]) + marge) / hauteur)
    if bas - haut > 0.85:
        return "tout", None, texte          # presque toute la page : pas de gain à recadrer
    return "zone", (haut, bas), texte


def texte_pdf(brut, echelle=3, pretraitement=False, pages=None, cible=True):
    """Texte de chaque page d'un PDF image (liste de textes, une par page du document).

    pages : numéros des pages à lire (les autres renvoient "") ; par défaut toutes.
    cible : lecture ciblée en haute résolution : une page sans date, montant ni ISIN
    (conditions générales) n'est pas relue, et seule la bande utile des autres l'est.
    Page à fond sombre (texte clair) : polarité ramenée à « noir sur blanc » et bordures de
    tableau effacées, en résolution plus fine. Orientation : la page droite est lue d'abord ;
    les 3 autres sens ne sont essayés que si elle ne donne presque rien (impression en paysage).
    pretraitement : redresser et nettoyer l'image avant lecture (seconde tentative, plus lente)."""
    import hashlib
    import pypdfium2
    empreinte = hashlib.md5(brut).hexdigest()
    document = pypdfium2.PdfDocument(io.BytesIO(brut))
    a_lire = list(range(len(document))) if pages is None else [i for i in pages if 0 <= i < len(document)]

    # rendu des pages, une par une (pdfium n'aime pas le parallélisme)
    elements = []
    for i in a_lire:
        page = document[i]
        apercu = page.render(scale=ECHELLE_RAPIDE).to_pil()
        if fond_sombre(apercu):
            elements.append((i, "sombre", page.render(scale=max(echelle, 4)).to_pil(), None))
        else:
            elements.append((i, "clair", page.render(scale=echelle).to_pil(),
                             apercu if cible and not pretraitement else None))

    def regarder(i, apercu):
        """Coup d'œil sur la page, dans le bon sens : (angle, décision, zone, texte). Les boîtes
        sont gardées en mémoire pour la lecture fine qui suit."""
        cle = (empreinte, i)
        if cle not in _APERCUS:
            if len(_APERCUS) > 200:
                _APERCUS.clear()
            meilleur = None
            for angle in (0, 90, 270, 180):              # page imprimée en paysage : on la redresse
                image = apercu.rotate(angle, expand=True) if angle else apercu
                boites = _boites_rapidocr(image) if _rapidocr() is not None else _boites_tesseract(image)
                texte = _lignes(boites)
                score = _score(texte) + len(_PROSE.findall(texte)) / 4
                if meilleur is None or score > meilleur[0]:
                    meilleur = (score, angle, boites, image)
                if score >= 6:
                    break
            _APERCUS[cle] = meilleur[1:]
        angle, boites, image = _APERCUS[cle]
        return (angle,) + coup_d_oeil(image, boites)

    def lire(element):
        i, nature, image, apercu = element
        if apercu is not None:
            angle, decision, zone, _ = regarder(i, apercu)
            if decision == "sauter":
                return ""
            if angle:
                image = image.rotate(angle, expand=True)
            if decision == "zone":
                haut, bas = zone
                image = image.crop((0, int(haut * image.height), image.width, int(bas * image.height)))
            if decision == "zone" or angle:
                nature = "droite"
        if nature == "sombre":
            image = normaliser_polarite(image)
        elif pretraitement:
            image = ameliorer(image)
        if nature == "droite":                         # sens de lecture déjà vérifié au coup d'œil
            return reparer_nombres(reparer_isin(texte_image(image)))
        meilleur, score_max = "", -1
        for angle in (0, 90, 270, 180):
            texte = texte_image(image.rotate(angle, expand=True) if angle else image)
            score = _score(texte)
            if score > score_max:
                meilleur, score_max = texte, score
            # orientation manifestement bonne : des codes ISIN, ou un long texte avec des mots attendus
            if score >= 8 or (len(texte.strip()) >= 300 and len(MOTS_UTILES.findall(texte)) >= 4):
                break
        return reparer_nombres(reparer_isin(meilleur))

    # la reconnaissance, hors de Python, est lancée en parallèle (gain réel)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=max(1, min(4, len(elements)))) as executeur:
        lus = dict(zip([e[0] for e in elements], executeur.map(lire, elements)))
    return [lus.get(i, "") for i in range(len(document))]


_CONFUSIONS = str.maketrans({"O": "0", "o": "0", "I": "1", "l": "1", "|": "1", "S": "5", "B": "8"})


def reparer_nombres(texte):
    """Chiffres lus comme des lettres dans un nombre (« 1O5,OO » -> « 105,00 », « 65O,2O »
    -> « 650,20 ») : seulement dans un groupe qui contient déjà au moins deux vrais chiffres,
    une virgule ou un point décimal, et aucune autre lettre ; les mots ne sont jamais modifiés."""
    def corriger(m):
        groupe = m.group(0)
        if sum(ch.isdigit() for ch in groupe) < 2 or not re.search(r"[.,]", groupe):
            return groupe
        return groupe.translate(_CONFUSIONS)
    texte = re.sub(r"(?<![A-Za-z0-9])[0-9OoIl|SB][0-9OoIl|SB ]*[.,][0-9OoIl|SB]{1,4}(?![A-Za-z0-9])", corriger, texte)
    return re.sub(r"(?<=\d[.,]\d\d) ?(?:E|[\u4e00-\u9fff])(?![A-Za-z0-9])", " EUR", texte)            # « 62,10E » : le signe € mal lu


# ----------------------------------------------------------------------
# Corrections des erreurs de lecture classiques
# ----------------------------------------------------------------------
_CHIFFRES = str.maketrans({"O": "0", "o": "0", "I": "1", "l": "1", "S": "5", "B": "8", "Z": "2"})


def reparer_isin(texte):
    """« FRO013380607 » (lettre O lue à la place du chiffre 0), ou « FRO0013380607 » (un
    caractère en trop) -> « FR0013380607 ». Une correction n'est retenue que si la clé de
    contrôle de l'ISIN corrigé est valide : une mauvaise correction est impossible."""
    from .import_fichier import isin_plausible as isin_valide

    def candidats(code):
        """(ISIN possible, nombre de caractères du texte qu'il remplace)."""
        traduit = code[:2] + code[2:].translate(_CHIFFRES)
        prefixes = [(code[:12], 12), (traduit[:12], 12)]
        suppressions = [(c[:13][:i] + c[:13][i + 1:], 13) for c in (code, traduit) if len(c) >= 13
                        for i in range(12, 1, -1)]
        # un chiffre (ou un O, un I…) juste après les 12 caractères : sans doute un caractère lu en double
        en_double = len(code) > 12 and code[12] in "0123456789OoIlSBZ"
        return suppressions + prefixes if en_double else prefixes + suppressions

    def corriger(m):
        brut = m.group(0)
        if sum(ch.isdigit() for ch in brut[2:14]) < 5:       # un mot (« EURONEXTPARIS »), pas un code
            return brut
        for candidat, longueur in candidats(brut):
            if len(candidat) == 12 and isin_valide(candidat):
                reste = brut[longueur:]
                return candidat + (" " + reste if reste else "")
        return brut

    from .lecteur_avis import detacher_isins                  # « LVMHFR0000121014 » : un code juste collé à un mot, rien à réparer
    return re.sub(r"(?<![A-Z0-9])[A-Z]{2}[A-Z0-9OoIlSBZ]{10}[A-Z0-9OoIlSBZ.]*", corriger, detacher_isins(texte))
