/* commun.js — outils partagés des blocs interactifs : données, nombres, bulle d'aide, hauteur du cadre. */
const D = JSON.parse(document.getElementById("donnees").textContent);
const $ = (selecteur, racine = document) => racine.querySelector(selecteur);
const FR = D.langue !== "en", calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
const format = (x, d = 0, signe = false) => new Intl.NumberFormat(FR ? "fr-FR" : "en-GB",
    { minimumFractionDigits: d, maximumFractionDigits: d, signDisplay: signe ? "exceptZero" : "negative" }).format(x).replace("\u2212", "-");
const euros = (x, signe = false, d = 0) => FR ? format(x, d, signe) + "\u00a0€" : format(x, d, signe).replace(/^([+-]?)/, "$1€");
/* prix d'un titre : trois chiffres utiles sous 1 € (une action de Jakarta à 0,00312 €), pas de centimes au-delà de 1 000 € */
const precision = x => { const a = Math.abs(x); return a >= 1000 ? 0 : a >= 1 || !a ? 2 : Math.min(12, 2 - Math.floor(Math.log10(a))); };
const prix = x => euros(x, false, precision(x));
const pct = (x, d = 1, signe = true) => format(x * 100, d, signe) + (FR ? "\u00a0%" : "%");
const sens = x => x > 0 ? "positive" : x < 0 ? "negative" : "";
const el = (nom, classe = "", texte = null) => {
    const e = document.createElement(nom);
    if (classe) e.className = classe;
    if (texte !== null) e.textContent = texte;              // jamais innerHTML : les noms viennent de fichiers envoyés
    return e;
};
const svg = (nom, attributs = {}) => {
    const e = document.createElementNS("http://www.w3.org/2000/svg", nom);
    for (const [cle, valeur] of Object.entries(attributs)) e.setAttribute(cle, valeur);
    return e;
};

/* Bulle : tout élément qui porte data-aide l'affiche au survol et au clavier */
const bulle = document.body.appendChild(el("div"));
bulle.id = "bulle"; bulle.setAttribute("role", "tooltip");
function montrerBulle(cible) {
    bulle.textContent = cible.dataset.aide;
    const c = cible.getBoundingClientRect(), b = bulle.getBoundingClientRect(), large = document.documentElement.clientWidth;
    bulle.style.left = Math.max(8, Math.min(c.left + c.width / 2 - b.width / 2, large - b.width - 8)) + "px";
    const dessous = c.bottom + 8 + b.height < document.documentElement.scrollHeight;
    bulle.style.top = (dessous ? c.bottom + 8 : Math.max(4, c.top - b.height - 8)) + "px";
    bulle.classList.add("visible");
}
for (const [debut, fin] of [["mouseover", "mouseout"], ["focusin", "focusout"]]) {
    document.addEventListener(debut, e => { const c = e.target.closest("[data-aide]"); if (c) montrerBulle(c); });
    document.addEventListener(fin, e => { if (e.target.closest("[data-aide]")) bulle.classList.remove("visible"); });
}

/* Le cadre prend la hauteur de son contenu, aussi quand on déplie une ligne ou qu'on tourne le téléphone */
const memoire = { lire(cle) { try { return localStorage.getItem("pt_" + cle); } catch { return null; } },
                  ecrire(cle, v) { try { localStorage.setItem("pt_" + cle, v); } catch { /* navigation privée */ } } };
function ajusterHauteur() {
    const h = Math.ceil($(".bloc").getBoundingClientRect().height) + 2;
    try { frameElement.style.height = h + "px"; frameElement.parentElement.style.height = "auto"; } catch { /* cadre protégé */ }
}
addEventListener("load", () => { new ResizeObserver(ajusterHauteur).observe($(".bloc")); ajusterHauteur(); });
