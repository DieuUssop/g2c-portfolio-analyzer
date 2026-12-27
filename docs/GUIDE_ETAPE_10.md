# Étape 10 — Les analyses avancées

## Ce que contient cette étape

Des outils d'aide à la décision, réunis sur la page **Analyses avancées** du tableau de bord.

| Vue | Question à laquelle elle répond |
|---|---|
| Crises et chocs | Que perdrait-on si une crise passée se reproduisait ? |
| Classes et secteurs | Quelle partie du portefeuille a fait gagner de l'argent ? |
| Origine de la performance | Pourquoi a-t-on battu (ou non) l'indice ? |
| Origine du risque | Quelles lignes font varier le portefeuille ? |
| Comparer des stratégies | Quelle stratégie de gestion aurait le mieux marché ? |
| Éligibilité au PEA | Quels titres peuvent être logés dans un PEA ? |

Les résultats apparaissent aussi dans `python main.py` et dans le rapport PDF.

## A. Avant de commencer

Au premier affichage des crises, l'outil télécharge l'historique depuis 2008 (30 secondes à 1 minute pour le portefeuille mondial). Ensuite, le cache prend le relais.

---

## B. Crises, chocs et PEA

### 1. L'éligibilité au PEA

Seules les actions de sociétés européennes (UE/EEE) et certains fonds sont éligibles. Pour le portefeuille mondial, la part éligible est faible, ce qui en fait un bon sujet de discussion.

### 2. Les stress tests

On rejoue **5 crises réelles** sur le portefeuille **actuel**, du plus haut au plus bas du marché :

| Crise | Période |
|---|---|
| Crise financière | 01/09/2008 → 09/03/2009 |
| Dette européenne | 01/07/2011 → 22/09/2011 |
| Covid | 19/02/2020 → 23/03/2020 |
| Inflation et hausse des taux | 03/01/2022 → 12/10/2022 |
| Mini-krach d'août 2024 | 16/07/2024 → 05/08/2024 |

Si un titre n'était pas coté à l'époque, on utilise l'**indice de sa région** (S&P 500, Euro Stoxx 50, FTSE 100, etc.). La part concernée est indiquée sous le détail ligne par ligne.

**Chocs hypothétiques** : baisse des actions de 10, 20 et 35 %, traduite par le **bêta** du portefeuille (perte ≈ β × choc), et baisse du dollar de 10 % sur la part investie en dollars (chaque ETF réparti selon son indice).

**Intérêt pour l'oral** : « au pire moment de 2008, ce portefeuille aurait perdu X % soit Y € » parle bien plus à un client qu'une volatilité.

---

## C. Performance, risque et stratégies

### 3. L'attribution de performance (Brinson-Fachler, 1985)

Elle explique l'écart de performance avec l'indice de référence, région par région, en trois effets :

- **Allocation** = (wₚ − w_b) × (r_b − R_b) : a-t-on surpondéré les régions qui ont fait mieux que l'indice ?
- **Sélection** = w_b × (rₚ − r_b) : dans chaque région, a-t-on choisi de meilleurs titres que l'indice ?
- **Interaction** = (wₚ − w_b) × (rₚ − r_b) : l'effet croisé des deux.

**Indice de référence** : les poids régionaux du **MSCI ACWI IMI** au 30/06/2026 (États-Unis 62,7 %, Émergents 12,3 %, Europe 8,7 %, Japon 5,6 %…), avec un indice boursier par région, converti en euros.

**Point de rigueur à expliquer** : le calcul est fait mois par mois. Or les rendements se composent : +10 % puis +10 % donnent +21 %, pas +20 %. Additionner simplement les effets mensuels ne redonne donc pas l'écart total. La méthode de **Cariño (1999)** pondère chaque mois pour que la somme des effets soit **exactement** égale à l'écart. Un test automatique le vérifie.

**Limites** : indices régionaux hors dividendes (l'indice est donc désavantagé d'environ 2 % par an), et attribution par région seulement (pas par secteur).

### 4. Le budget de risque et la parité des risques

**Contribution au risque** : le poids d'une ligne ne dit pas quelle part du **risque** elle apporte. Pour chaque ligne :

```
contribution = wᵢ × (Σ w)ᵢ / σₚ        la somme des contributions = σₚ (propriété d'Euler)
```

Une ligne dont la part du risque dépasse sa part de la valeur est plus volatile ou plus corrélée au reste que la moyenne.

**Parité des risques** : chaque ligne contribue **autant** au risque. Cette allocation n'utilise **pas les rendements espérés**, qui sont très mal estimés : c'est la réponse directe à la limite de Markowitz. Elle a été popularisée par le fonds « All Weather » de Bridgewater. Calcul : méthode de Spinu (2013).

**Nombre effectif de paris** = 1 / Σ(part de risqueᵢ)². Il indique combien de lignes « indépendantes » le portefeuille représente vraiment : 69 lignes peuvent ne valoir qu'une trentaine de paris.

### 5. Le backtest de stratégies

Avec les **mêmes titres et les mêmes poids de départ** que le portefeuille actuel :

- **Rééquilibrer ou non ?** Achat-conservation, ou retour aux poids cibles chaque mois, trimestre ou année, avec 0,1 % de frais. Le rééquilibrage maintient le risque voulu, mais coûte des frais (voir la colonne « Rotation par an ») et freine la performance quand une tendance dure.
- **Investir en une fois ou progressivement (DCA) ?** Sur un marché haussier, investir en une fois rapporte en général plus (l'argent travaille plus tôt). L'investissement progressif réduit le risque d'investir juste avant une baisse. C'est une question que posent très souvent les clients.

**Limite** : cours hors dividendes, et un seul historique (depuis 2024). Un résultat de backtest ne garantit rien pour l'avenir.

---

## D. Exercices

1. Quelle part du portefeuille mondial peut être logée dans un PEA ? Pourquoi si peu ?
2. Quelle crise aurait coûté le plus cher au portefeuille actuel ? Pourquoi (régions, secteurs) ?
3. Dans l'attribution, l'écart avec l'indice vient-il surtout de l'allocation ou de la sélection ? Relie ta réponse à l'équipondération des titres du fonds mondial (les grandes capitalisations, très lourdes dans l'indice, sont sous-pondérées).
4. Compare « Portefeuille actuel » et « Parité des risques » : laquelle des deux allocations a le meilleur Sharpe ? Le plus grand nombre effectif de paris ?
5. Le rééquilibrage a-t-il amélioré la performance sur la période ? Explique pourquoi avec le comportement des marchés depuis 2024.

## E. Si ça ne marche pas

| Problème | Solution |
|---|---|
| « Stress tests indisponibles » | Pas d'Internet au premier chargement : il faut télécharger l'historique depuis 2008 une fois |
| « Attribution indisponible » | Même cause (indices régionaux) ; ou historique de moins de deux fins de mois |
| Note « … n'est pas classé dans une région de l'indice » | Normal pour ton portefeuille personnel (ETF monde) : l'attribution est faite pour le fonds mondial |
| Le premier affichage des stress tests est long | Normal (historique depuis 2008) ; ensuite, c'est instantané grâce au cache |
