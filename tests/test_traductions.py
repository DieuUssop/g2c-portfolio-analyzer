"""Version anglaise : chaque texte affiché a sa traduction, avec les mêmes valeurs entre accolades."""

import ast
import re
from pathlib import Path

from src import langues
from src.traductions import DONNEES, TEXTES
from tests import RETIRES

RACINE = Path(__file__).resolve().parent.parent


def _constantes(noeud):
    """Les textes possibles du premier argument de t() : une constante, ou les branches d'un « si »."""
    if isinstance(noeud, ast.Constant) and isinstance(noeud.value, str):
        return [noeud.value]
    if isinstance(noeud, ast.IfExp):
        return _constantes(noeud.body) + _constantes(noeud.orelse)
    return []


def _textes_affiches():
    for fichier in [RACINE / "app.py", *sorted(f for f in (RACINE / "src").glob("*.py") if f.name not in RETIRES)]:
        for n in ast.walk(ast.parse(fichier.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("t", "_t") and n.args:
                for texte in _constantes(n.args[0]):
                    yield f"{fichier.name}:{n.lineno}", texte


def _phrases(module):
    """Les phrases d'un module qui les compose loin de l'affichage (constats, « Ce qu'il faut retenir »)."""
    arbre = ast.parse((RACINE / "src" / module).read_text(encoding="utf-8"))
    ecartees = {id(v) for n in ast.walk(arbre) if isinstance(n, (ast.JoinedStr, ast.Expr)) for v in ast.walk(n) if isinstance(n, ast.JoinedStr) or isinstance(n.value, ast.Constant)}
    for n in ast.walk(arbre):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in ecartees and re.search(r"[a-zà-ÿ]{2} [^<>]*[.:]$", n.value):
            yield f"{module}:{n.lineno}", n.value


def test_chaque_texte_affiche_est_traduit():
    oublies = [f"{lieu} : {texte[:90]}" for lieu, texte in [*_textes_affiches(), *_phrases("synthese.py"), *_phrases("diversification.py")]
               if texte not in TEXTES and texte not in DONNEES and re.search(r"[A-Za-zÀ-ÿ]{2}", texte)]
    assert not oublies, "À ajouter dans src/traductions.py :\n" + "\n".join(oublies)


def test_memes_valeurs_entre_accolades():
    valeurs = lambda texte: sorted(re.findall(r"\{[^{}]*\}", texte))
    ecarts = [cle for cle, traduction in TEXTES.items() if valeurs(cle) != valeurs(traduction)]
    assert not ecarts, ecarts


def test_langue_du_visiteur():
    try:
        langues.definir("en")
        assert langues.t("Réglages") == "Settings" and langues.td("États-Unis") == "United States"
    finally:
        langues.definir("fr")
    assert langues.t("Réglages") == "Réglages"
