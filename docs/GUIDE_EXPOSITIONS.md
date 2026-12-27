# Guide — Diversification et indices de référence

## 1. L'analyse « en transparence »

Un ETF MSCI World est un seul titre, coté à Paris en euros… mais il contient ≈ 1 400 actions
de 23 pays, dont ≈ 73 % aux États-Unis. Pour mesurer les vraies expositions, chaque ETF est
**réparti selon la composition de l'indice qu'il suit** (`src/composition_etf.py`) :

- poids par pays et par secteur des grands indices (MSCI World, ACWI, Emerging Markets,
  Europe, S&P 500, Nasdaq-100, Euro Stoxx 50, CAC 40, DAX…) et des grands indices obligataires ;
- sources : fiches MSCI au 30/09/2026 pour les 5 premiers pays et les secteurs, ordres de
  grandeur pour le reste. C'est une **approximation** (quelques points d'écart au plus), indiquée
  sous le titre « Où va chaque euro ».

La même analyse alimente la répartition par région de la vue d'ensemble, toute la page
**Diversification**, le choc du dollar des analyses avancées et le rapport PDF.

## 2. La page « Diversification »

| Dimension | Ce qui est mesuré | Pourquoi c'est important |
|---|---|---|
| Géographie | Pays et régions de la poche actions, comparés au marché mondial (MSCI ACWI) | Risque politique / économique concentré, biais domestique, part des émergents |
| Secteurs | Secteurs GICS de la poche actions | Dépendance à un seul cycle ; présence de secteurs défensifs |
| Devises | Exposition **réelle** (un ETF monde coté en € reste exposé au dollar, sauf s'il est couvert) | Risque de change : une baisse de 10 % du dollar fait perdre ≈ 10 % × la part en dollars |
| Concentration | Plus grosses lignes, nombre effectif de lignes (1 / Σ poids²), règle UCITS 5/10/40, titres détenus en direct ET via un ETF | Risque propre à une entreprise |
| Taux | Duration moyenne des obligations, perte si les taux montent de 1 point | Sensibilité aux taux (≈ − duration × variation des taux) |
| Diversification réelle | Corrélations : blocs de titres corrélés, corrélation moyenne, ratio de diversification, corrélation les jours de forte baisse | Dix lignes qui bougent ensemble ne valent qu'un seul pari |

### Les repères et la zone de confort

Chaque part (premier pays, premier secteur, plus grosse entreprise, cryptoactifs, monnaies étrangères,
corrélation moyenne, sensibilité aux taux) est comparée à une **zone de confort** : un usage de gérant, qui dépend
du **profil** (prudent, équilibré, dynamique ; `SEUILS` dans `src/diversification.py`), jamais une règle.
Un pays ou un secteur peut aussi peser autant que dans le marché mondial (MSCI ACWI), plus une
tolérance : les États-Unis y pèsent 64 %, et détenir un ETF monde n'est pas un défaut.

Au-delà de la zone, l'écart est chiffré en euros. Avec `A` la valeur mesurée, `p` la part et `c` la limite :

```
argent neuf à investir ailleurs = A × (p / c − 1)        car  p × A / (A + X) = c
ou somme à déplacer             = A × (p − c)            car  (p × A − Y) / A = c
```

Exemple : 10 000 € d'actions dont 60 % en France, profil équilibré (30 %) : 10 000 € à investir ailleurs,
ou 3 000 € à déplacer. Le **prochain versement** est réparti entre les zones les plus en retard sur le
marché mondial, trois au plus, sans rien vendre.

Le logiciel décrit et chiffre ; il ne dit pas quel titre acheter ou vendre.

### Les corrélations, lisibles même avec 50 titres

- titres **regroupés par blocs** qui évoluent ensemble (classification hiérarchique, distance
  = 1 − corrélation) : les blocs apparaissent comme des carrés rouges ;
- **moitié du tableau** seulement, sans la diagonale ; cases carrées ;
- au-delà de 20 titres, vue **par classe d'actifs / région / secteur** par défaut (corrélation
  entre les rendements des sous-portefeuilles) ;
- **ratio de diversification** = Σ wᵢσᵢ / σₚ (1 = aucune diversification) ;
- **paris différents** : groupes de titres corrélés à plus de 0,7, chacun compté pour un pari ;
- corrélation moyenne les **10 % pires jours** : elle monte souvent en crise.

## 3. Les indices de référence (`src/indices.py`)

| Famille | Indices | Ticker utilisé |
|---|---|---|
| Actions | MSCI World, MSCI ACWI, S&P 500, Nasdaq-100, Stoxx Europe 600, Euro Stoxx 50, CAC 40, MSCI Émergents | ETF capitalisants (dividendes réinvestis) ou indices de prix |
| Obligations | Emprunts d'État zone euro, obligations d'entreprises en euros | XGLE.DE (sinon DBXN.DE ou EUNH.DE), EUN5.DE |
| Monétaire | €STR | XEON.DE |
| Mixtes | Prudent 20/80, Équilibré 60/40, Dynamique 80/20 | **calculés** : MSCI World + emprunts d'État €, rééquilibrés chaque mois |

Chaque indice a plusieurs tickers « candidats » : le premier disponible (Yahoo ou base locale)
est utilisé. Face à un indice obligataire ou monétaire, le bêta et l'alpha ont peu de sens : une
note le rappelle sur la page « Performance » (mesures de gérant).

## 4. Tests

`tests/test_expositions.py` : compositions complètes (total 100 %), ETF monde éclaté et devise
réelle, obligations / or / duration, règle 5/10/40, regroupement de deux blocs synthétiques,
ratio de diversification (deux actifs identiques → 1), écarts à l'indice, indice composite.
`tests/test_diversification.py` : zones de confort, sommes qui ramènent exactement dans la zone, prochain versement.
