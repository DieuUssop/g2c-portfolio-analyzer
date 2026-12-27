# Analyses avancées : crises, chocs et PEA
<!-- chapitre: conseil | ordre: 7 -->

La page **Analyses avancées** réunit six analyses, à choisir en haut de la page. Ce chapitre décrit les deux vues [[Crises et chocs]] et [[Éligibilité au PEA]] ; le chapitre suivant décrit celles qui expliquent d'où viennent la performance et le risque.

## Que contient la page Analyses avancées ?
<!-- fiche: conseil-presentation | questions: que contient la page analyses avancées ; ou sont les stress tests ; ou est passé le conseil patrimonial ; ou est passée la gestion d'actifs ; ou est passée la fiscalité ; à quoi servent les analyses avancées ; ou voir l'origine de la performance ; ou est le profil client ; je ne vois pas les analyses avancées | mots: analyses avancées, conseil patrimonial, gestion d'actifs, stress tests, crises, attribution, budget de risque, stratégies, PEA | aller: Analyses avancées -->

| Vue | La question à laquelle elle répond |
|---|---|
| [[Crises et chocs]] | Que perdrait mon portefeuille si 2008 ou 2020 se reproduisait, ou si le dollar chutait ? |
| [[Classes et secteurs]] | Quelle partie de mon portefeuille m'a fait gagner de l'argent ? |
| [[Origine de la performance]] | Mon écart avec l'indice vient-il des régions ou des titres choisis ? |
| [[Origine du risque]] | Quelles lignes font varier le portefeuille ? |
| [[Comparer des stratégies]] | Rééquilibrer ou laisser courir ? Investir en une fois ou progressivement ? |
| [[Éligibilité au PEA]] | Quels titres pourraient être logés dans un PEA ? |

La page n'apparaît qu'avec toutes les pages affichées (mode Expert). Elle analyse le portefeuille ouvert, avec l'indice de référence et le taux sans risque choisis dans [[Réglages]]. Les principaux résultats figurent aussi dans le rapport PDF.

### Ce qu'elle ne fait pas

- Elle ne calcule pas d'impôt : il dépend de votre situation.
- Elle ne contient ni questionnaire client, ni profil de risque réglementaire.
- C'est un outil pédagogique, pas un conseil en investissement.

## Quelle part de mon portefeuille peut aller dans un PEA ?
<!-- fiche: conseil-eligibilite-pea | questions: mes titres sont ils éligibles au pea ; pourquoi apple n'est pas éligible au pea ; part éligible au pea ; est ce qu'un etf monde peut aller dans un pea ; pourquoi mon etf obligataire n'est pas éligible ; les actions anglaises sont elles éligibles au pea ; que mettre dans mon pea ; plafond du pea | mots: éligibilité PEA, éligible, UE, EEE, actions européennes, ETF éligibles, CW8, ESE, réplication synthétique, non éligible | aller: Analyses avancées/Éligibilité au PEA | chiffres: valeur_actuelle, montant_investi -->

Page [[Analyses avancées]], vue [[Éligibilité au PEA]] : une barre donne la part de vos titres qui pourrait être logée dans un PEA ; deux listes montrent les titres éligibles et ceux à garder ailleurs.

### La règle du logiciel

Une ligne est jugée éligible si :

- c'est une **action** d'une société dont le pays est dans l'**Union européenne ou l'Espace économique européen** (Norvège, Islande et Liechtenstein compris) ; ou
- c'est un **ETF européen**, ou un ETF qui porte « PEA » dans son nom, ou l'un des ETF connus pour être éligibles grâce à leur réplication synthétique (par exemple CW8.PA, Amundi MSCI World, ou ESE.PA, BNP Paribas Easy S&P 500).

```
part éligible = valeur des lignes éligibles / valeur totale du portefeuille
```

### Ce qui n'est pas éligible

- les actions américaines, britanniques (depuis le Brexit), suisses ou japonaises ;
- les fonds obligataires et l'or (le PEA est réservé aux actions) ;
- les ETF sur un indice hors d'Europe sans « PEA » dans leur nom ;
- les titres dont le pays n'est pas connu.

### Exemple

Portefeuille de 100 000 € : 40 000 € d'actions françaises et allemandes, 30 000 € de CW8.PA, 20 000 € d'actions américaines, 10 000 € d'ETF obligataire. Part éligible = (40 000 + 30 000) / 100 000 = **70 %**.

### Limites

C'est une règle générale, pas une garantie : vérifiez l'éligibilité d'un ETF dans sa documentation ou auprès de votre courtier. Si vous avez investi plus de 150 000 €, une note rappelle le plafond de versements du PEA.

## Les stress tests historiques : que perdrait mon portefeuille lors d'une crise ?
<!-- fiche: conseil-stress-historiques | questions: que perdrait mon portefeuille en cas de krach ; c'est quoi les stress tests ; combien j'aurais perdu en 2008 ; quelles crises sont rejouées ; dates des crises dans les stress tests ; le pire scénario historique ; rejouer le covid sur mon portefeuille ; pourquoi le stress test prend du temps | mots: stress test, crise, krach, 2008, Covid, dette européenne, 2022, août 2024, scénario historique, perte maximale | aller: Analyses avancées/Crises et chocs | chiffres: valeur_actuelle, max_drawdown -->

Page [[Analyses avancées]], vue [[Crises et chocs]] : le logiciel applique à **chaque ligne de votre portefeuille actuel** la variation qu'elle a réellement subie pendant une crise passée, du plus haut au plus bas du marché.

### Les cinq crises rejouées

| Crise | Du (plus haut) | Au (plus bas) |
|---|---|---|
| Crise financière (2008-2009) | 01/09/2008 | 09/03/2009 |
| Crise de la dette européenne (2011) | 01/07/2011 | 22/09/2011 |
| Krach du Covid (2020) | 19/02/2020 | 23/03/2020 |
| Inflation et hausse des taux (2022) | 03/01/2022 | 12/10/2022 |
| Mini-krach d'août 2024 | 16/07/2024 | 05/08/2024 |

### La formule

```
variation d'une ligne = cours à la date de fin / cours à la date de début − 1
variation du portefeuille = Σ poids actuel de la ligne × variation de la ligne
perte en euros = variation du portefeuille × valeur actuelle
```

Le cours retenu à chaque date est le dernier cours connu à cette date.

### Exemple

50 % d'une ligne qui a perdu 45 %, 30 % d'une ligne qui a perdu 40 % et 20 % d'un fonds obligataire qui a gagné 5 % : variation = −22,5 % − 12 % + 1 % = **−33,5 %**, soit −33 500 € sur 100 000 €.

### Ce qui est affiché

- trois cartes : la pire crise rejouée, la perte correspondante en euros, et le bêta du portefeuille ;
- [[Crises rejouées sur votre portefeuille]] : une barre par crise, avec ses dates, la variation et le montant en euros ;
- repliée dessous, [[Ligne par ligne]] : pour la crise choisie, la variation de chaque titre et d'après quoi elle est calculée (son propre cours, ou un indice).

### Premier affichage

Il faut télécharger les cours depuis 2008 : le message « Rejeu des crises passées (historique depuis 2008)... » s'affiche le temps du calcul. Les cours sont ensuite gardés dans un fichier de cache séparé. Sans Internet au premier affichage, le message « Stress tests indisponibles » peut apparaître.

### Interprétation

« Au pire moment de 2008, ce portefeuille aurait perdu 33,5 %, soit 33 500 € » parle davantage qu'une volatilité. Les poids sont ceux d'**aujourd'hui** : on teste la composition actuelle, pas le portefeuille que vous déteniez à l'époque.

## Titre non coté à l'époque : comment le stress test l'estime-t-il ?
<!-- fiche: conseil-stress-proxy | questions: mon etf n'existait pas en 2008 comment est calculé le stress test ; c'est quoi part estimée par un indice ; pourquoi la source indique indice gspc ; quel indice remplace un titre récent ; comment sont traitées les obligations dans les stress tests ; le stress test est il fiable si mes titres sont récents ; proxy stress test | mots: proxy, approximation, indice régional, S&P 500, Euro Stoxx 50, fonds obligataire, part estimée, titre récent, historique manquant | aller: Analyses avancées/Crises et chocs -->

Beaucoup de titres n'existaient pas lors des crises anciennes. Le logiciel remplace alors la variation du titre par celle d'un **indice ou d'un fonds représentatif** (un « proxy »).

### Quand un titre est-il remplacé ?

Quand il n'a pas de cours, ou quand son premier cours connu est postérieur de plus de 7 jours au début de la crise.

### Quel remplaçant ?

**Pour une obligation ou de l'or** (classe d'actifs autre que « Actions »), un fonds de la même catégorie, coté depuis 2007 au plus tard :

| Catégorie | Fonds utilisé |
|---|---|
| Obligations d'État | IEF |
| Obligations indexées sur l'inflation | TIP |
| Obligations d'entreprises | LQD |
| Obligations à haut rendement | HYG |
| Obligations émergentes | EMB |
| Or | GLD |

Un indice actions serait une mauvaise approximation : en 2008, les emprunts d'État ont monté pendant que les actions chutaient.

**Pour une action** (ou si la catégorie n'est pas reconnue), l'indice de sa région :

| Région | Indice |
|---|---|
| États-Unis, Monde (ETF) | ^GSPC (S&P 500) |
| Europe | ^STOXX50E (Euro Stoxx 50) |
| Royaume-Uni | ^FTSE |
| Suisse | ^SSMI |
| Japon | ^N225 |
| Asie-Pacifique | ^AXJO |
| Canada | ^GSPTSE |
| Émergents | EEM |

Si la région est inconnue, ou si le remplaçant n'a pas non plus de cours, le S&P 500 est utilisé. Si aucun cours n'est disponible du tout, la variation de la ligne est comptée à 0.

### Quelle part est une approximation ?

Sous le détail [[Ligne par ligne]], une phrase donne la part du portefeuille estimée d'après un indice pour la crise choisie :

`part estimée = Σ poids actuels des lignes remplacées par un indice ou un fonds`

Exemple : une ligne de 30 % remplacée par ^GSPC et une ligne de 10 % remplacée par IEF donnent **40 %**. Plus ce chiffre est élevé, plus le résultat est une approximation.

### Limites

Un ETF « monde » approché par le S&P 500 ignore le reste du monde ; une petite capitalisation approchée par un grand indice sous-estime souvent sa baisse.

## Les chocs hypothétiques : baisse des actions et du dollar
<!-- fiche: conseil-chocs-hypothetiques | questions: que se passe t il si la bourse baisse de 20 % ; comment est calculé le choc sur les actions ; pourquoi utiliser le bêta dans les stress tests ; impact d'une baisse du dollar sur mon portefeuille ; mon etf sp500 en euros n'est pas compté dans la baisse du dollar ; scénarios hypothétiques stress test ; baisse de 35 % des marchés | mots: choc hypothétique, bêta, baisse des actions, dollar, change, USD, sensibilité, scénario, 10 %, 20 %, 35 % | aller: Analyses avancées/Crises et chocs | chiffres: beta, valeur_actuelle -->

À côté des crises rejouées, un second bloc applique des scénarios simples : une baisse des actions, une baisse du dollar, une hausse des taux.

### Baisse des actions de 10 %, 20 % et 35 %

```
variation du portefeuille ≈ bêta × choc
```

Le **bêta** est celui des mesures de gérant, page Performance : la sensibilité du portefeuille à l'indice choisi dans les réglages ([[Indice de référence]]). Un bêta de 0,85 signifie que le portefeuille bouge en moyenne de 0,85 % quand l'indice bouge de 1 %.

Exemple : bêta 0,85, choc −20 % : variation = 0,85 × −20 % = **−17 %**, soit −17 000 € sur 100 000 €.

### Baisse du dollar de 10 %

```
variation = −10 % × part du portefeuille investie en dollars
```

Les ETF sont répartis selon l'indice qu'ils suivent : un ETF monde coté en euros est investi en dollars pour près des trois quarts, et compte donc pour cette part. C'est la même mesure que sur la page [[Diversification]] ; une part couverte en euros (« EUR Hedged ») ne compte pas.

Exemple : 10 000 € d'un ETF MSCI World, dont 72,9 % en dollars : variation = −10 % × 72,9 % = **−7,3 %**, soit −730 €.

### Interprétation

Le bêta résume le risque de marché en un seul chiffre. Il est pratique, mais linéaire : en crise, les corrélations montent et la perte réelle peut dépasser bêta × choc. C'est pourquoi les scénarios historiques, qui utilisent les vraies variations, complètent ces chocs.

### Limites

- le bêta est estimé sur votre période d'analyse ;
- le choc dollar ignore l'effet sur les entreprises elles-mêmes (exportateurs, etc.) ;
- un choc sur un indice ne dit rien d'un choc propre à un secteur.

## Le choc de hausse des taux et la duration
<!-- fiche: conseil-hausse-taux | questions: que se passe t il si les taux montent de 1 % ; c'est quoi la duration ; pourquoi mes obligations baissent quand les taux montent ; le scénario hausse des taux n'apparait pas ; comment est calculée la perte de mes fonds obligataires ; sensibilité aux taux de mon portefeuille | mots: hausse des taux, duration, sensibilité, obligations, taux d'intérêt, fonds obligataire, 1 point, risque de taux | aller: Analyses avancées/Crises et chocs | chiffres: valeur_actuelle -->

Le scénario « Hausse des taux de 1 point » estime la perte des **fonds obligataires** de votre portefeuille si les taux d'intérêt montaient de 1 point (par exemple de 3 % à 4 %).

### La duration

La **duration** d'une obligation (en années) mesure sa sensibilité aux taux : une duration de 7 ans signifie qu'une hausse des taux de 1 point fait baisser son prix d'environ 7 %. Quand les taux montent, les obligations anciennes, qui rapportent moins que les nouvelles, perdent de la valeur.

### La formule

```
variation du portefeuille = −1 % × Σ (poids de la ligne × duration de la ligne)
```

Les lignes sans duration (actions, or) comptent pour 0. La duration de chaque fonds vient du référentiel de titres du logiciel.

### Exemple

15 % du portefeuille dans un fonds de duration 7 ans et 5 % dans un fonds de duration 3 ans :

- variation = −1 % × (0,15 × 7 + 0,05 × 3) = −1 % × 1,2 = **−1,2 %**, soit −1 200 € sur 100 000 € ;
- duration moyenne des obligations = 1,2 / 0,20 = 6 ans.

### Quand ce scénario apparaît-il ?

Seulement si au moins une ligne a une duration connue. Un portefeuille 100 % actions, ou des fonds obligataires absents du référentiel, ne l'affichent pas.

### Limites

- la relation est linéaire : pour un gros choc, la convexité rend la perte réelle un peu plus faible ;
- l'effet d'une hausse des taux sur les **actions** n'est pas pris en compte dans ce scénario (voir plutôt la crise « Inflation et hausse des taux (2022) » dans les scénarios historiques) ;
- les durations du référentiel sont des valeurs fixes, qui évoluent en réalité avec le temps.

## Les limites des stress tests
<!-- fiche: conseil-stress-limites | questions: les stress tests sont ils fiables ; pourquoi la perte affichée est différente de ce que j'ai vraiment perdu en 2020 ; les dividendes sont ils pris en compte dans les stress tests ; effet de change dans les crises passées ; stress tests indisponibles que faire ; le pire scénario peut il être pire | mots: limites, fiabilité, devise locale, hors dividendes, change, approximation, cache, indisponible | aller: Analyses avancées/Crises et chocs -->

Les stress tests donnent des ordres de grandeur, pas des chiffres exacts.

### Les simplifications

- **Devise locale** : dans les scénarios historiques, les variations sont calculées dans la devise de cotation de chaque titre. L'effet de change pour un investisseur en euros est ignoré : une hausse ou une baisse du dollar pendant la crise aurait amorti ou aggravé la perte réelle en euros.
- **Hors dividendes** : les cours ne sont pas ajustés des dividendes. Sur une crise de quelques mois, l'écart reste faible.
- **Poids actuels** : on teste la composition d'aujourd'hui, pas celle que vous aviez à l'époque. Ce n'est donc pas ce que vous avez réellement perdu.
- **Du plus haut au plus bas du marché** : les dates sont celles du marché dans son ensemble ; un titre peut avoir touché son plus bas un autre jour.
- **Proxies** : un titre récent est remplacé par un indice ou un fonds (la part concernée est indiquée sous le détail ligne par ligne).
- **Chocs linéaires** : bêta × choc et duration × hausse des taux sont des approximations au premier ordre.

### Le pire peut être pire

Les cinq crises ne couvrent pas tous les risques : une crise future peut être différente (inflation durable, choc géopolitique, krach sectoriel). Le pire scénario affiché n'est pas une borne.

### En cas de message « Stress tests indisponibles »

La cause la plus fréquente est l'absence d'Internet au premier affichage : l'historique depuis 2008 n'a pas encore été téléchargé. Reconnectez-vous et rouvrez la page. Ensuite, le cache prend le relais.
