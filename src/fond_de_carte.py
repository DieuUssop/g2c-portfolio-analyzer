"""
fond_de_carte.py — Contours des pays pour la carte du monde, fournis avec le logiciel (aucune connexion).

assets/pays.geojson.gz : Natural Earth, échelle 1:110 000 000, domaine public ; un contour par pays (identifiant : code ISO
à 3 lettres), coordonnées arrondies à 0,1 degré (40 Ko). L'Antarctique est retirée, et la France est réduite à la
métropole : sinon une action française colorerait aussi la Guyane, en Amérique du Sud.

La projection est « Natural Earth » (Tom Patterson, 2008) : les pays gardent à peu près leur forme et leur taille, au
contraire de Mercator, qui gonfle le Canada et la Russie. Le résultat est un tracé SVG par pays, calculé une seule fois.
"""

import functools
import gzip
import json
from math import radians
from pathlib import Path

FICHIER = Path(__file__).resolve().parent.parent / "assets" / "pays.geojson.gz"
LARGEUR = 10_000                                             # unités du dessin : des entiers, plus courts que des décimales
NORD, SUD = 84.0, -57.0
POINTS = {"HKG": (114.2, 22.3), "SGP": (103.8, 1.35)}        # trop petits pour avoir un contour à cette échelle
ZONES = {"europe": (-13, 35, 36, 70.5), "ameriques": (-128, -56, -34, 60), "asie": (62, -45, 178, 54)}    # ouest, sud, est, nord


def _brut(lon, lat):
    """Projection Natural Earth I, en radians (polynôme de Šavrič, Jenny, Patterson et al., 2011)."""
    l, p = radians(lon), radians(lat)
    p2 = p * p
    p4 = p2 * p2
    return (l * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4))),
            p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4))))


ECHELLE = LARGEUR / (2 * _brut(180, 0)[0])
HAUTEUR = round((_brut(0, NORD)[1] - _brut(0, SUD)[1]) * ECHELLE)


def projeter(lon, lat):
    """Longitude et latitude -> position dans le dessin (x vers la droite, y vers le bas)."""
    x, y = _brut(lon, min(max(lat, SUD), NORD))
    return round(LARGEUR / 2 + x * ECHELLE), round((_brut(0, NORD)[1] - y) * ECHELLE)


def _trace(geometrie):
    """Un tracé SVG en coordonnées relatives, et le milieu du plus grand morceau (pour y poser la bulle)."""
    morceaux = geometrie["coordinates"] if geometrie["type"] == "MultiPolygon" else [geometrie["coordinates"]]
    trace, plus_grand, milieu = [], -1, (0, 0)
    for morceau in morceaux:
        for anneau in morceau:
            points = [projeter(*c[:2]) for c in anneau]
            x, y = points[0]
            pas = [f"M{x} {y}l"]
            for a, b in points[1:-1]:
                if (a, b) != (x, y):
                    pas.append(f"{a - x} {b - y}")
                    x, y = a, b
            trace.append(pas[0] + " ".join(pas[1:]) + "z")
        xs, ys = zip(*(projeter(*c[:2]) for c in morceau[0]))
        surface = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if surface > plus_grand:
            plus_grand, milieu = surface, ((max(xs) + min(xs)) // 2, (max(ys) + min(ys)) // 2)
    return "".join(trace), milieu


@functools.lru_cache(maxsize=1)
def dessin():
    """{"cadre": [largeur, hauteur], "pays": {code ISO: (tracé SVG, milieu)}, "zones": {nom: [x, y, l, h]}} ; None si le fichier manque.
    Le tracé est vide pour Hong Kong et Singapour, dessinés comme un point."""
    if not FICHIER.exists():
        return None
    contours = json.loads(gzip.decompress(FICHIER.read_bytes()).decode("utf-8"))
    pays = {f["id"]: _trace(f["geometry"]) for f in contours["features"]}
    pays.update({iso: ("", projeter(*lieu)) for iso, lieu in POINTS.items()})
    zones = {"monde": [0, 0, LARGEUR, HAUTEUR]}
    for nom, (ouest, sud, est, nord) in ZONES.items():
        xs = [projeter(lon, lat)[0] for lon in (ouest, est) for lat in (sud, (sud + nord) / 2, nord)]
        haut, bas = projeter(0, nord)[1], projeter(0, sud)[1]
        zones[nom] = [min(xs), haut, max(xs) - min(xs), bas - haut]
    return {"cadre": [LARGEUR, HAUTEUR], "pays": pays, "zones": zones}
