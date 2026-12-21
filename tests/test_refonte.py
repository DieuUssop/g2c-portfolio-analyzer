"""Refontes visuelles des 21 et 22/12/2026 : règles des skills UX gardées par des tests (police fournie avec le
logiciel, mode nuit par défaut, 3 graisses au plus, texte de 12 px au moins, animations sur transform / opacity
seulement, répartitions de plus de 4 parts en barres triées)."""

import re
from pathlib import Path

from src import interface as ui

RACINE = Path(__file__).resolve().parent.parent
CSS = (RACINE / "assets" / "style.css").read_text(encoding="utf-8")


def test_polices_et_logo_fournis_avec_le_logiciel():
    config = (RACINE / ".streamlit" / "config.toml").read_text(encoding="utf-8")
    assert "enableStaticServing = true" in config and 'base = "dark"' in config      # nuit par défaut
    police = RACINE / "static" / "polices" / "DMSans.woff2"
    assert police.exists() and police.stat().st_size > 10_000
    assert "app/static/polices/DMSans.woff2" in config and "app/static/polices/DMSans.woff2" in CSS
    assert (RACINE / "static" / "polices" / "OFL.txt").exists()          # licence de la police
    for fichier in ("logo.svg", "favicon.png", "icone.ico"):
        assert (RACINE / "assets" / fichier).exists()
    assert "<svg" in ui.marque("Portfolio Tracker", "Master G2C") and "logo-or" in ui.LOGO_SVG


def test_typographie_graisses_et_tailles():
    regles = re.sub(r"@font-face\s*\{[^}]*\}", "", CSS)                 # la police elle-même : graisses 100 à 1000
    graisses = {int(g) for g in re.findall(r"font-weight:\s*(\d+)", regles)}
    assert graisses <= {400, 500, 600}, graisses                           # skill typography : 3 graisses, ≤ 600
    tailles = [float(x) for x in re.findall(r"font-size:\s*([0-9.]+)rem", CSS)]
    assert min(tailles) >= 0.75                                            # 12 px au moins


def test_animations_sur_transform_et_opacite_seulement():
    for regle in re.findall(r"transition:\s*([^;]+);", CSS):
        if regle.strip().startswith("none"):
            continue
        proprietes = [p.strip().split()[0] for p in regle.split(",")]
        assert set(proprietes) <= {"transform", "opacity"}, regle          # skill motion
    assert "prefers-reduced-motion" in CSS


def test_repartition_en_barres_triees():
    parts = [{"nom": "Autres (3)", "poids": 0.30, "couleur": "#ccc"}, {"nom": "Europe", "poids": 0.10, "couleur": "#aaa"},
             {"nom": "États-Unis", "poids": 0.45, "couleur": "#bbb"}, {"nom": "Japon", "poids": 0.15, "couleur": "#ddd"}]
    rendu = ui.barres_parts(parts)
    ordre = re.findall(r'barre-part-nom" title="([^"]+)"', rendu)
    assert ordre == ["États-Unis", "Japon", "Europe", "Autres (3)"]       # triées, « Autres » en dernier
    assert 'style="width:100.0%"' in rendu                                 # la plus grande part : barre pleine
