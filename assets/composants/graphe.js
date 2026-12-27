/* graphe.js — la courbe des blocs interactifs : une ou plusieurs séries datées, qui se lisent à la souris, au doigt ou au
   clavier (flèches), et se transforment quand on change de période.

   graphe(boite, { depart, jours, series, bandes, mouvements, axe, base100, quand })
       series     : [{ valeurs, couleur, trait ("", "pointille"), aire, vers, facultative, etiquette, cachee }]
                    aire : remplir sous la courbe ; vers : jusqu'à cette série plutôt que jusqu'à l'axe ; facultative : tracée
                    seulement si elle n'écrase pas les autres ;
       bandes     : [{ bas, haut, opacite }], des zones entre deux courbes ;
       mouvements : [{ i, plus, moins }], des montants posés en barres sous la courbe (achats vers le haut, ventes vers le bas) ;
       base100    : tout part de 0 % au début de la période ;
       quand(i)   : appelé à chaque lecture (null : plus rien n'est survolé). */
const dateDe = (depart, j, options) => new Date(new Date(depart + "T12:00:00").getTime() + j * 864e5).toLocaleDateString(FR ? "fr-FR" : "en-GB", options);
const LONGUE = { day: "numeric", month: "long", year: "numeric" };
const utiles = x => [0, 1, 2].find(d => Math.abs(x * 10 ** d - Math.round(x * 10 ** d)) < 1e-6)
    ?? (Math.abs(x) < 0.01 ? 1 - Math.floor(Math.log10(Math.abs(x))) : 1);                                          // décimales nécessaires : 1,25 M€ mais 2 M€
const court = x => Math.abs(x) >= 1e6 ? euros(x / 1e6, false, utiles(x / 1e6)).replace("\u00a0€", "\u00a0M€") + (FR ? "" : "m")
    : Math.abs(x) >= 1e4 ? euros(x / 1e3, false, utiles(x / 1e3)).replace("\u00a0€", "\u00a0k€") + (FR ? "" : "k") : euros(x, false, x % 1 ? 2 : 0);
function pas(etendue, combien = 3) {                         // graduations rondes : 1, 2, 2,5 ou 5 × 10ⁿ
    const brut = (etendue || 1) / combien, p = 10 ** Math.floor(Math.log10(brut));
    return [1, 2, 2.5, 5, 10].map(k => k * p).find(k => k >= brut);
}
const etendue = listes => listes.reduce(([a, b], l) => l.reduce(([a, b], x) => x === null ? [a, b] : [Math.min(a, x), Math.max(b, x)], [a, b]), [Infinity, -Infinity]);

function graphe(boite, { depart, jours, series, bandes = [], mouvements = null, axe = court, base100 = false, quand = () => {} }) {
    const dessin = boite.appendChild(svg("svg")), N = 360, fin = jours.length - 1, droite = 58, RAIL = mouvements ? 44 : 0;
    let debut = 0, vue = null, image = 0, viseur = null, barres = [];
    const base = s => { if (!base100) return 1; for (let i = debut; i <= fin; i++) if (s.valeurs[i]) return s.valeurs[i]; return 1; };
    const lire = (s, i) => s.valeurs[i] === null ? null : base100 ? s.valeurs[i] / base(s) - 1 : s.valeurs[i];

    function echantillon(valeurs, b) {                       // même nombre de points pour toutes les périodes : la courbe peut se transformer
        const x0 = jours[debut], x1 = jours[fin] || 1, sortie = [];
        for (let k = 0, i = debut; k < N; k++) {
            const x = x0 + (x1 - x0) * k / (N - 1);
            while (i < fin - 1 && jours[i + 1] < x) i++;
            const j = Math.min(i + 1, fin), u = valeurs[i], v = valeurs[j], t = jours[j] === jours[i] ? 0 : Math.max(0, Math.min((x - jours[i]) / (jours[j] - jours[i]), 1));
            sortie.push(u === null || v === null ? null : (u + (v - u) * t) / b - (base100 ? 1 : 0));
        }
        return sortie;
    }
    function viserEtat() {
        const lignes = series.map(s => echantillon(s.valeurs, base(s))), zones = bandes.map(b => [echantillon(b.bas, 1), echantillon(b.haut, 1)]);
        const tracees = series.map((s, n) => !s.cachee), sure = n => tracees[n] && !series[n].facultative;
        let [bas, haut] = etendue([...lignes.filter((l, n) => sure(n)), ...zones.filter((z, n) => !bandes[n].cachee).flat()]);
        if (bas > haut) [bas, haut] = [0, 1];
        series.forEach((s, n) => {
            if (!s.facultative || !tracees[n]) return;
            const [b, h] = etendue([lignes[n]]), large = Math.max(haut, h) - Math.min(bas, b);
            if (large <= 3 * (haut - bas || 1)) { bas = Math.min(bas, b); haut = Math.max(haut, h); } else tracees[n] = false;
        });
        const marge = (haut - bas || Math.abs(haut) || 1) * 0.08;
        const zero = !base100 && bas >= 0 && bas < 0.5 * haut;
        return { lignes, zones, tracees, bas: zero ? 0 : bas - marge, haut: haut === 0 ? 0 : haut + marge };
    }
    function dessiner(etat) {
        const L = boite.clientWidth, H = boite.clientHeight, plancher = H - 24 - RAIL, { bas, haut } = etat;
        const x = k => k * (L - droite) / (N - 1), y = v => 8 + (haut - v) / (haut - bas || 1) * (plancher - 8);
        const points = (s, sens = 1) => s.map((v, k) => v === null ? null : x(k).toFixed(1) + " " + y(v).toFixed(1)).filter(Boolean)[sens > 0 ? "slice" : "reverse"]();
        const chemin = s => { let t = "", libre = true; s.forEach((v, k) => { if (v === null) { libre = true; return; } t += (libre ? "M" : "L") + x(k).toFixed(1) + " " + y(v).toFixed(1); libre = false; }); return t; };
        dessin.replaceChildren();
        const p = pas(haut - bas, H > 280 ? 4 : 3);
        for (let v = Math.ceil(bas / p - 1e-9) * p; v <= haut + p * 1e-6; v += p) {
            const e = svg("text", { x: L, y: y(v) + 4, "text-anchor": "end" }); e.textContent = axe(Math.abs(v) < p * 1e-6 ? 0 : v);
            dessin.append(svg("line", { class: "regle", x1: 0, x2: L - droite, y1: y(v), y2: y(v) }), e);
        }
        const j0 = jours[debut], j1 = jours[fin], nb = Math.max(2, Math.min(6, Math.floor(L / 130)));
        for (let k = 0, precedente = ""; k < nb; k++) {
            const e = svg("text", { x: k * (L - droite) / (nb - 1), y: H - 4, "text-anchor": k === 0 ? "start" : k === nb - 1 ? "end" : "middle" });
            e.textContent = dateDe(depart, j0 + (j1 - j0) * k / (nb - 1), j1 - j0 > 400 ? { month: "short", year: "numeric" } : { day: "numeric", month: "short" });
            if (e.textContent !== precedente) dessin.append(e);                            // historique de deux jours : chaque date une seule fois
            precedente = e.textContent;
        }
        bandes.forEach((b, n) => { if (!b.cachee) dessin.append(svg("path", { class: "bande", "data-n": n, fill: b.couleur, "fill-opacity": b.opacite, d: "M" + points(etat.zones[n][1]).join("L") + "L" + points(etat.zones[n][0], -1).join("L") + "Z" })); });
        series.forEach((s, n) => {
            if (!s.aire || !etat.tracees[n]) return;
            const sol = Math.max(bas, Math.min(0, haut)), jusque = s.vers !== undefined && etat.tracees[s.vers] ? etat.lignes[s.vers].map((v, k) => v === null || etat.lignes[n][k] === null ? null : Math.min(v, etat.lignes[n][k])) : etat.lignes[n].map(v => v === null ? null : sol);
            const id = "degrade" + n, g = svg("linearGradient", { id, x1: 0, y1: sol >= haut ? 1 : 0, x2: 0, y2: sol >= haut ? 0 : 1 });
            g.append(svg("stop", { offset: 0, "stop-color": s.couleur, "stop-opacity": 0.28 }), svg("stop", { offset: 1, "stop-color": s.couleur, "stop-opacity": sol >= haut ? 0.12 : 0 }));
            dessin.append(g, svg("path", { class: "aire", fill: `url(#${id})`, d: "M" + points(etat.lignes[n]).join("L") + "L" + points(jusque, -1).join("L") + "Z" }));
        });
        for (let n = series.length - 1; n >= 0; n--) {       // la première série passe au-dessus des autres
            const s = series[n]; if (!etat.tracees[n]) continue;
            dessin.append(svg("path", { class: "serie " + (s.trait || "") + (n ? "" : " premiere"), "data-n": n, stroke: s.couleur, d: chemin(etat.lignes[n]) }));
            const dernier = etat.lignes[n].at(-1);
            if (s.etiquette && dernier !== null) {
                const e = svg("text", { class: "etiquette", x: L - droite - 4, "text-anchor": "end", y: y(dernier) + (y(dernier) > plancher - 18 ? -8 : 18) }); e.textContent = s.etiquette; dessin.append(e);
            }
        }
        if (mouvements) volumes(L - droite, H - 24);
        viseur = svg("g", { class: "viseur" }); viseur.append(svg("line", { y1: 0, y2: H - 24 }), ...series.map(s => svg("circle", { r: 4.5, fill: s.couleur }))); dessin.append(viseur);
        vue = { ...etat, L, x, y };
    }
    function volumes(l, sol) {                               // achats et ventes regroupés par tranche de 9 pixels, en barres
        const j0 = jours[debut], total = (jours[fin] - j0) || 1, nb = Math.max(1, Math.floor(l / 9)), axeY = sol - RAIL / 2 + 6;
        barres = [];
        for (const m of mouvements) {
            if (m.i < debut) continue;
            const n = Math.min(nb - 1, Math.floor((jours[m.i] - j0) / total * nb));
            (barres[n] ||= { n, plus: 0, moins: 0, jours: [] }).jours.push(m); barres[n].plus += m.plus; barres[n].moins += m.moins;
        }
        const tailles = barres.filter(Boolean).flatMap(b => [b.plus, b.moins]).filter(Boolean).sort((a, b) => a - b), grand = tailles[Math.floor(tailles.length * 0.9)] || 1;      // un gros achat isolé n'écrase pas les autres
        const h = v => v ? Math.max(2, Math.min(Math.sqrt(v / grand), 1.15) * (RAIL / 2 - 6)) : 0;
        dessin.append(svg("line", { class: "regle", x1: 0, x2: l, y1: axeY, y2: axeY }));
        for (const b of barres.filter(Boolean)) {
            b.formes = [svg("rect", { class: "volume", x: b.n * l / nb + 1, width: l / nb - 2, y: axeY - h(b.plus), height: h(b.plus), rx: 1.5 }),
                        svg("rect", { class: "volume sortie", x: b.n * l / nb + 1, width: l / nb - 2, y: axeY, height: h(b.moins), rx: 1.5 })];
            dessin.append(...b.formes);
        }
        barres.nb = nb;
    }
    const tranche = i => {                                   // la barre visée, ou sa voisine : elles sont fines
        if (!barres.nb) return null;
        const n = Math.min(barres.nb - 1, Math.floor((jours[i] - jours[debut]) / ((jours[fin] - jours[debut]) || 1) * barres.nb));
        return barres[n] || barres[n - 1] || barres[n + 1] || null;
    };
    function viser(i) {
        boite.classList.toggle("vise", i !== null);
        for (const b of barres.filter(Boolean)) b.formes.forEach(f => f.classList.remove("vue"));
        if (i !== null) {
            const x = (jours[i] - jours[debut]) / ((jours[fin] - jours[debut]) || 1) * (vue.L - droite), [trait, ...ronds] = viseur.children;
            trait.setAttribute("x1", x); trait.setAttribute("x2", x);
            ronds.forEach((r, n) => { const v = lire(series[n], i), oui = vue.tracees[n] && v !== null; r.style.display = oui ? "" : "none"; if (oui) { r.setAttribute("cx", x); r.setAttribute("cy", vue.y(v)); } });
            tranche(i)?.formes.forEach(f => f.classList.add("vue"));
            boite.dataset.i = i;
        }
        quand(i, i === null ? null : tranche(i));
    }
    function choisir(nouveau, anime = true) {
        debut = Math.max(0, nouveau); cancelAnimationFrame(image);
        const avant = vue, but = viserEtat();
        viser.actif = false; boite.classList.remove("vise");
        if (!anime || calme || !avant) { dessiner(but); return quand(null, null); }
        const t0 = performance.now(), melange = (a, b, k) => a === null || b === null || a === undefined ? b : a + (b - a) * k, liste = (a, b, k) => b.map((v, n) => melange(a?.[n], v, k));
        quand(null, null);
        (function pasSuivant(t) {
            const u = Math.max(0, Math.min((t - t0) / 300, 1)), k = 1 - (1 - u) ** 3;
            dessiner(u === 1 ? but : { ...but, bas: melange(avant.bas, but.bas, k), haut: melange(avant.haut, but.haut, k), lignes: but.lignes.map((l, n) => liste(avant.lignes[n], l, k)),
                                       zones: but.zones.map((z, n) => [liste(avant.zones[n][0], z[0], k), liste(avant.zones[n][1], z[1], k)]) });
            if (u < 1) image = requestAnimationFrame(pasSuivant);
        })(t0);
    }
    boite.addEventListener("pointermove", e => {
        const j = jours[debut] + (e.clientX - boite.getBoundingClientRect().left) / (vue.L - droite) * (jours[fin] - jours[debut]);
        let a = debut, b = fin;
        while (b - a > 1) { const m = (a + b) >> 1; jours[m] < j ? a = m : b = m; }
        viser(Math.abs(jours[a] - j) < Math.abs(jours[b] - j) ? a : b);
    });
    boite.addEventListener("pointerleave", () => viser(null));
    boite.addEventListener("blur", () => viser(null));
    boite.addEventListener("keydown", e => {
        const saut = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
        if (e.key === "Escape") return viser(null);
        if (!saut) return;
        e.preventDefault();
        viser(Math.max(debut, Math.min(fin, (boite.classList.contains("vise") ? +boite.dataset.i : fin) + saut * (e.shiftKey ? 20 : 1))));
    });
    boite.tabIndex = 0; boite.setAttribute("role", "img");
    new ResizeObserver(() => { if (vue && vue.L !== boite.clientWidth) { cancelAnimationFrame(image); dessiner(viserEtat()); } }).observe(boite);
    dessin.classList.add("entree");
    return { choisir, lire, fin, get debut() { return debut; }, get tracees() { return vue.tracees; },
             redessiner: () => choisir(debut),
             montrer: n => { boite.classList.toggle("estompe", n !== null); for (const f of dessin.querySelectorAll("[data-n]")) f.classList.toggle("vue", f.dataset.n === String(n)); } };
}

/* Boutons de période ; le choix est retenu d'une visite à l'autre */
function periodes(boite, liste, nom, choisir) {
    const garde = memoire.lire("periode"), depart = liste.some(p => p.code === garde) ? garde : liste.at(-1).code;
    boite.setAttribute("role", "group"); boite.setAttribute("aria-label", nom);
    const activer = (code, anime) => {
        for (const b of boite.children) b.setAttribute("aria-pressed", b.dataset.code === code);
        memoire.ecrire("periode", code); choisir(liste.find(p => p.code === code), anime);
    };
    for (const p of liste) { const b = el("button", "", p.nom); b.type = "button"; b.dataset.code = p.code; b.onclick = () => activer(p.code, true); boite.append(b); }
    activer(depart, false);
}

/* Une case de la légende : couleur, nom, valeur, écart. trait : "", "pointille" ou "zone" ; action : fait de la case un bouton */
const ECRIRE = { eur: x => euros(x), prix, pct: x => pct(x, 1), part: x => pct(x, 1, false) };
const AXE = { eur: court, prix: x => euros(x, false, utiles(x)), pct: x => pct(x, utiles(x * 100), false), part: x => pct(x, utiles(x * 100), false) };
function caseLegende(legende, s, trait, action) {
    const e = el(action ? "button" : "div"), nom = el("div", "nom"), i = el("i", trait); i.style.background = s.couleur; i.style.borderColor = s.couleur;
    if (trait === "zone") i.style.opacity = Math.min(1, (s.opacite ?? 1) * 2.2);
    nom.append(i, s.nom); if (s.aide) { const a = el("span", "aide", "?"); a.dataset.aide = s.aide; a.tabIndex = 0; nom.append(a); }
    e.append(nom, el("b", s.opacite ? "long" : ""), el("small")); legende.append(e);
    if (action) { e.type = "button"; action(e); }
    return e;
}
