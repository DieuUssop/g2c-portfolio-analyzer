# Portfolio analysis
<!-- chapitre: analyse | ordre: 5 -->

This chapter goes through the analysis pages one by one: overview, holdings, performance, risk, diversification, news, target allocation and transactions. Each figure has its own entry: the exact formula, the idea behind it, a worked example, how to read it and its limits. Optimisation and projection have their own chapter.

## The analysis pages: what is where?
<!-- fiche: analyse-onglets | questions: what are the tabs in the portfolio analysis ; where do I find volatility ; which tab has the VaR ; where can I see my capital gains ; i am looking for the correlations ; where is the table of my holdings ; what is each tab for ; where are the transactions | mots: pages, menu, Overview, Holdings, Performance, Risk, Diversification, News, Optimisation, Projection, Advanced analysis, Transactions, navigation | aller: Vue d'ensemble -->

| Page | The question it answers |
|---|---|
| [[Overview]] | What is my portfolio worth, how much have I gained, where is my money? |
| [[Holdings]] | What is each security worth, and what has it earned me? |
| [[Performance]] | Did I do better than the index or a Livret A? Month by month, year by year? |
| [[Diversification]] | Where does each euro really go, ETFs included? What should I do with the next deposit? |
| [[Risk]] | How much can I lose on a bad day? (VaR, CVaR, Sharpe, Sortino) |
| [[News]] | What is happening in my companies? |
| [[Target allocation]] | Am I close to my targets? What if I bought this security? |
| [[Projection]], [[Optimisation]] | What could the portfolio be worth? Which split earns the most for the same risk? (next chapter) |
| [[Advanced analysis]] | What would have happened in 2008? Which sectors earned me money? Where does the risk come from? |
| [[Transactions]] | What transactions have I made? |

### Good to know

- Every page analyses the same portfolio, with the benchmark index and the risk-free rate chosen in [[Settings]]; the VaR level is set on the Risk page.
- All amounts are **in euros**, including for securities quoted in another currency.
- The correlations between your holdings are on the [[Diversification]] page, under "Going further".

## What does the Overview page show?
<!-- fiche: analyse-vue-ensemble | questions: what does the overview show ; chart of a single holding ; chart of one etf or share ; see the price with my purchases ; where do i see the breakdown by asset class ; why is the region breakdown a percentage of my stocks ; where did the world map go ; where do i see the breakdown by sector ; the four tiles at the bottom of the overview ; my largest holdings | mots: overview, allocation, asset class, region, main holdings, summary, home | aller: Vue d'ensemble | chiffres: valeur_actuelle, gain_total, dividendes, frais_totaux -->

From top to bottom:

1. **The large block**: the value of the portfolio and its curve, and your real gain since the start (see the entry "The figures of the Overview").
2. **Key takeaways**: three sentences, your gain, the point to watch, a suggestion (dedicated entry).
3. **Where your money is**: one bar by asset class (stocks, bonds, gold, money market), then your stocks by region. Hover over a part to read its amount. ETFs are split according to the index they track.
4. **Main holdings**: your seven largest securities, their one-year curve and their unrealised gain.
5. **Four tiles**: cash balance, expected dividends, volatility, worst fall.

With "All my accounts", a table also gives the value and the gain of each account.

### Where are the world map and the sectors?

On the [[Diversification]] page, with the "See diversification" button.

### Seeing the curve of a single holding

- On the [[Holdings]] page, click a row: it unfolds with its one-year price, your cost price and its details.
- On the [[Performance]] page, in the [[Your transactions]] view, the list lets you choose a security (even one you have sold): its value, its price against your cost price, or its price against the index, with your purchases and sales.

## The "Key takeaways" box
<!-- fiche: analyse-retenir | questions: what is key takeaways ; summary of my portfolio in one sentence ; is my portfolio doing well ; the three sentences at the top of the overview ; where does the point to watch come from ; is the suggestion advice ; automatic summary | mots: Key takeaways, summary, synthesis, point to watch, suggestion, sentences, in short -->

At the top of the [[Overview]], three sentences sum up the portfolio. They are written by **simple rules** from the figures already calculated: no AI, nothing is sent over the Internet.

| Sentence | Where it comes from |
|---|---|
| 1. The gain | Your real gain, in euros and as a percentage of the money invested, and the gap in euros with the same money placed in the index on the same dates ("more", "less", or "as much" within 0.5%) |
| 2. To look at | The benchmark furthest from its comfort zone on the [[Diversification]] page, with the profile chosen; otherwise "Nothing to report" |
| 3. The suggestion | If the cash balance is negative: add the deposits or enter the balance; otherwise the suggestion that goes with sentence 2; otherwise "Nothing urgent" |

The coloured dot to the left of each sentence gives its tone: green, orange, red, or grey (neutral).

### Good to know

- With fewer than 20 trading days, the first sentence gives the gain without comparing it with the index: it would mean nothing.
- The suggestion is a calculated piece of information, not investment advice.

## Reading the portfolio curve
<!-- fiche: analyse-evolution-valeur | questions: what does the dotted line mean ; what is the money invested ; what are net contributions ; why is the dotted line going down ; difference between value and money invested ; my value is below the money invested am i losing ; why does the line move in steps ; negative money invested ; where do i see my purchases on the curve | mots: change in value, market value, net contributions, invested capital, money invested, curve, history, unrealised gain, chart | aller: Performance | chiffres: valeur_actuelle, gain_total -->

The portfolio curve is on the [[Overview]] and, larger, on the [[Performance]] page. It always has the same reference lines.

| Line | Calculation |
|---|---|
| **Portfolio value** (solid line) | Σ quantity held that day × closing price of the day, in euros |
| **Money still invested** (dotted line) | Your deposits minus your withdrawals, added up |

### How the money invested is calculated

Each transaction creates a flow of money:

- **purchase**: `+ (quantity × price + fees)`;
- **sale**: `− (quantity × price − fees)`;
- **dividend**: `− (amount − fees)`.

A sale or a dividend therefore moves the dotted line **down**: that money has come back to you. If you have taken out more than you put in, the line can go below zero.

### The gap between the two lines

It is your **gain on that date**: `value − money invested`. A value below the dotted line means that you were at a loss on that date.

> Example: you buy for €1,000 (fees included), then receive a €30 dividend. The money invested goes to €1,000, then to €970. If the portfolio is worth €1,100, the gain is `1,100 − 970 = €130`.

### Your transactions below the curve

On the [[Performance]] page, choose [[Your transactions]]: your purchases (bars pointing up) and your sales (pointing down) sit below the curve. Hover over them to read the securities and the amounts. A transaction entered on a Saturday is attached to the next trading day.

## The world map
<!-- fiche: analyse-carte-monde | questions: how do i read the world map ; where is the world map ; why is the us coloured when i have no american stocks ; the map doesnt show up ; my bonds are not on the map ; what does not on the map mean ; how do i see the securities of a country ; why isnt gold on the map ; geographic map of my portfolio ; zoom in on europe | mots: world map, geography, country, stocks, not on the map, geographic exposure, Europe, Asia, Americas | aller: Diversification -->

On the [[Diversification]] page, the [[Where each euro goes]] block opens on a map: it shows **where the companies are** whose stocks you hold, directly or through ETFs.

### Reading it

- The more coloured a country, the more it weighs in your **stocks** (not in the whole portfolio). Countries without exposure are dull.
- **Hover over a country**: its share, its amount in euros, its weight in the world market and the securities that put it there.
- The list beside it gives the top countries; the small mark shows their weight in the world market.
- The World, Europe, Americas and Asia buttons bring the map closer.

The map is drawn by the app: it works without the Internet.

### Why the United States is often very coloured

An MSCI World ETF is split according to the composition of its index. For €10,000 invested, the app counts €7,294 in the United States, €591 in Japan, €341 in the United Kingdom, €224 in France, and so on. A portfolio with no American stock held directly can therefore be very exposed to the United States.

### What is not on the map

Bonds, gold and securities whose country is unknown. Their share is written below the map ("Not on the map: Bonds 25%, Gold 5%").

### The other views

The buttons next to the title show the same split by country, sector, currency, asset class or security, as bars or rectangles.

## Why is the world map an approximation?
<!-- fiche: analyse-carte-approximation | questions: is the map accurate ; why is the country breakdown of my etf approximate ; where do the country weights come from ; my etf doesnt have exactly these countries ; are the map figures up to date ; what does approximation at 30/09/2026 mean ; does msci world really contain 73% us | mots: approximation, ETF composition, data as of 30/09/2026, MSCI factsheet, country weights, accuracy, look-through, update | aller: Vue d'ensemble -->

On the [[Diversification]] page, the subtitle of [[Where each euro goes]] says so: ETFs are split by their index, as of 30/09/2026. It is an approximation, for several reasons.

### 1. A typical composition per index, not that of your fund

The software does not read the actual holdings of your ETF. It recognises the **index tracked** (by the security's code, otherwise by words in its name such as "World", "S&P 500", "Emerging") and applies that index's composition.

### 2. Simplified sources

- MSCI World, ACWI, Emerging Markets and Europe: the top five countries and the sectors come from the MSCI factsheets as of 30/09/2026; the following countries are orders of magnitude, scaled to the "other countries" total in the factsheet.
- S&P 500, Nasdaq-100, Euro Stoxx 50, CAC 40, DAX and bond indices: 2025-2026 orders of magnitude.
- The MSCI ACWI is rebuilt by combining 88% MSCI World and 12% Emerging Markets.

### 3. An assumption about sectors

For an equity ETF, each country receives the **same sector mix** as the whole index. In reality, Japanese companies do not have the same sector breakdown as American ones.

### 4. Unrecognised ETFs

A fund whose index cannot be identified from either its code or its name keeps the country on its record; if that country is not a real country ("World", for example), it is counted as "Unclassified" and does not appear on the map.

### Is this a problem?

The weights of the major indices change little from one year to the next: the gap stays within a few points at most, which is enough to judge an exposure. For an exact figure, consult your ETF's monthly factsheet from its issuer.

## What does "look-through" mean?
<!-- fiche: analyse-transparence | questions: what does look-through mean ; what is look-through analysis ; why is my etf split into several countries ; look through ; my world etf is counted as a french stock ; why does the region breakdown differ from the holdings table ; how are etfs broken down | mots: look-through, transparency, ETF breakdown, composition, real exposure, ETF, tracked index, allocation | aller: Diversification -->

An ETF is recorded as **a single security**: for example an MSCI World ETF listed in Paris, in euros. But it contains hundreds of shares from many countries. "Look-through" analysis looks **through** the fund to measure the true exposures.

### How the software proceeds

For each holding in the portfolio:

1. **Directly held share**: it keeps its country, its sector and its trading currency.
2. **ETF or equity fund**: its value is split between the countries of the tracked index, then, within each country, between the sectors of the index. The currency used is that of each country (dollar for the United States, yen for Japan, etc.), unless the fund's name indicates currency hedging ("Hedged", "couvert"), in which case everything is counted in euros.
3. **Bond fund**: split between the countries of the bond index; euro currency for a euro-zone index, dollar otherwise.
4. **Gold**: counted separately, with no country or sector, with "Gold" as its "currency".

### Example

A €10,000 MSCI World ETF becomes about €7,294 of American shares (in dollars), €591 of Japanese shares (in yen), €341 of British shares (in pounds), €224 of French shares (in euros), and so on.

### Where look-through is used

- the bar by region on the overview;
- the whole [[Diversification]] page: map, countries, sectors, currencies, companies held twice;
- the "Diversification" part of the PDF report.

By contrast, the [[Holdings]] page shows the classification **of the holding itself** (region "World" for a world ETF), without splitting it.

## Current value, invested capital and cost basis (PRU)
<!-- fiche: analyse-valeur-pru | questions: how is the pru calculated ; what is the average cost per share ; are fees included in the pru ; why is my pru different from my brokers ; does the pru change after a sale ; invested at pru what does it mean ; how is the current value calculated ; why did the amount invested drop after a sale | mots: PRU, cost basis, average cost, average price, cost price, amount invested, current value, purchase fees, weighted average | aller: Positions | chiffres: valeur_actuelle, montant_investi -->

### Current value

`Value of a holding = quantity held × latest price (converted into euros)`

The current value is the sum of the values of the holdings still held. The latest price is the one downloaded from Yahoo Finance during the analysis, or the last stored price if the Internet is unavailable.

### The PRU (cost basis, "prix de revient unitaire")

The software replays all your transactions in date order, using the weighted average price method used in France.

- **Purchase**: `new PRU = (quantity held × old PRU + quantity bought × price + fees) / (quantity held + quantity bought)`. Purchase fees are **included** in the PRU.
- **Sale**: the PRU **does not change**. If you sell everything, it starts again from zero.
- **Dividend**: no effect on the PRU.

### Invested capital at cost (PRU)

`Amount invested = Σ quantity held × PRU`

This is the cost basis of the securities still in the portfolio. It appears in the large block at the top of the page, under the name "Cost of the securities" (formerly "Invested at average cost"). It falls after a sale, because the securities sold drop out of the calculation.

### Example

| Transaction | Calculation | PRU |
|---|---|---|
| Buy 10 shares at €100, €5 fees | `(10 × 100 + 5) / 10` | €100.50 |
| Buy 10 shares at €120, €5 fees | `(1,005 + 1,205) / 20` | €110.50 |
| Sell 5 shares at €130 | PRU unchanged | €110.50 |

15 shares remain: amount invested `15 × 110.50 = €1,657.50`. At a price of €125, the value is `15 × 125 = €1,875`.

### Limits

- If your broker calculates a PRU excluding fees, theirs will be lower.
- For a security in a foreign currency, the PRU is in euros, each purchase being converted at the exchange rate of its day (see the entry on securities in foreign currencies).

## Unrealised gains
<!-- fiche: analyse-plus-values-latentes | questions: what is an unrealised gain ; how is the percentage gain calculated ; why is my unrealised gain negative ; paper gain ; the gain / loss column ; the green and red gains chart ; does the gain take selling fees into account ; unrealised loss | mots: unrealised gain, unrealised loss, paper gain, gain / loss, latent gain, PRU, potential, gains chart | aller: Positions | chiffres: gain_total, montant_investi -->

An **unrealised** gain is a gain that has not yet been cashed in: it is what you would gain (or lose) by selling today.

### Formulas

```
Unrealised gain   = value − amount invested = quantity × (price − PRU)
Unrealised gain % = unrealised gain / amount invested × 100
```

### Example

15 shares at a PRU of €110.50, current price €125: unrealised gain `15 × (125 − 110.50) = €217.50`, or `217.50 / 1,657.50 = +13.12%`.

### Where to see it

- [[Overview]] page, below your gain: the "Current holdings" part, all holdings combined.
- [[Holdings]] page, "Gain" column: in euros and as a percentage, holding by holding.
- Below the list, folded, the **unrealised gains by holding** as a chart: one bar per holding, green for a gain, red for a loss, sorted from the largest loss to the largest gain. Hovering gives the amount and the percentage.

### What it includes and does not include

- **Purchase fees** are already in it, since they are included in the PRU.
- **Fees on a future sale** are not deducted.
- **Taxes** are not deducted: the app does not calculate the tax on a sale.
- For a security in a foreign currency, it includes the effect of the exchange rate.
- Dividends already received are not part of the unrealised gain: they are counted separately.

## Realised gains (and sold holdings)
<!-- fiche: analyse-plus-values-realisees | questions: what is a realised gain ; how is the gain on a sale calculated ; i sold a holding and it disappeared from the table ; where can i see the gain on a sold holding ; are my sales taken into account ; cashed in gain ; does a partial sale change the pru ; realised loss | mots: realised gain, realised loss, sale, cashed in, closed position, sold holding, PRU, disposal | aller: Vue d'ensemble | chiffres: gain_total -->

A **realised** gain is the gain (or loss) cashed in on a sale.

### Formula

`Realised gain = quantity sold × (sale price − PRU) − selling fees`

The PRU used is the one at the time of the sale; it remains unchanged after a partial sale.

### Example

You hold 20 shares at a PRU of €110.50 and sell 5 at €130, with €4 in fees: `5 × (130 − 110.50) − 4 = €93.50`. You have 15 shares left, still at a PRU of €110.50.

### Where to see it

[[Overview]] page, below your gain: the "Sold securities" part adds up the gains and losses of all sales, since the start. On the [[Holdings]] page, below the list, the **Sold holdings** panel gives them security by security.

### A holding sold in full

A holding sold in full leaves the list of holdings, which only shows securities still held. It is in the "Sold holdings" panel, with its realised gain, its dividends and its fees. It also remains counted elsewhere:

- its realised gain and its dividends remain counted in the total gain;
- its history remains used for the value curve and the performance indicators;
- its transactions remain visible on the [[Transactions]] page.

On the other hand, it no longer enters the allocations, exposures or correlations, which cover the holdings held today.

### Limit

The calculation follows the weighted average PRU method. It deducts no tax.

## How is my gain calculated?
<!-- fiche: analyse-gain-total | questions: how is my gain calculated ; how is the total gain calculated ; what is the real gain ; what is my percentage gain based on ; why is the gain percentage different from my bank ; why is the total gain different from my capital gain ; does the total gain include dividends ; my total gain is positive but my holdings are at a loss ; what does money invested mean ; what does already taken out mean | mots: gain, real gain, total gain, money invested, already taken out, unrealised gains, realised gains, dividends, percentage, profit | aller: Vue d'ensemble | chiffres: gain_total, argent_investi, argent_recupere, rendement_reel, dividendes -->

The app shows **your real gain**: what you have really earned, in euros and as a percentage of the money you put in. It is the same figure everywhere.

### The formula

```
Gain = value today + already taken out − money invested
Percentage = gain / money invested
```

- **Money invested**: the most money you have had out of your pocket at any one time (the maximum of your deposits minus your withdrawals). A sale you reinvest, or a dividend you put back to work, is not counted twice.
- **Already taken out**: what has come back out since then (sales and dividends that were not reinvested).

Fees are included: they are in the price paid when you buy and deducted from the price received when you sell.

### Example

| Item | Amount |
|---|---|
| Two purchases, fees included | €2,210 |
| One sale, fees deducted | €646 |
| One dividend | €30 |
| Value today | €1,875 |

Money invested €2,210, already taken out €676. Gain: `1,875 + 676 − 2,210 = +€341`, i.e. `341 / 2,210 = +15.4%`.

### Where this gain comes from

Below the gain, a bar splits it: **current holdings** (unrealised gains), **securities sold** (realised gains), **dividends and coupons**, minus account fees. Their sum gives the gain.

### Over a period

Same calculation: the change in value, minus the money added in the meantime; as a percentage of the value at the start plus the money added. The gains of the months therefore add up exactly to the total gain (calendar on the [[Performance]] page).

### Why not the TWR?

The TWR, used by fund managers, removes the effect of the dates of your deposits: it can be positive even though you have lost money. It is only used to judge the choice of securities, under "Fund manager measures" (Performance page).

## Dividends, coupons and fees: how are they counted?
<!-- fiche: analyse-dividendes-frais | questions: are dividends counted in the performance ; gross amounts received what does it mean ; are dividends net of tax ; where can i see my brokerage fees ; are fees deducted from performance ; dividend on a holding that was sold ; are bond coupons included ; why do my total fees look high | mots: dividends, coupons, distributions, brokerage fees, total fees, gross, net, withholding, performance, cost | aller: Vue d'ensemble | chiffres: dividendes, dividendes_bruts, retenues, frais_totaux, gain_total -->

### Dividends and coupons

- They are entered as DIVIDENDE (dividend) transactions, with the **total amount received** in the price.
- The amount shown is **net** (gross − amounts withheld entered in the `frais` column): in the bar below your gain ([[Overview]]) and, year by year, on the [[Holdings]] page. The app calculates **no tax**: only the amounts withheld shown on your rows (or read from your dividend notices) are deducted.
- The total per holding is in the unfolded details of the security and in the full table.
- Dividends from a holding sold since then remain counted in the total.

They enter the performance in two ways: in your gain, and in the IRR, where a dividend is a cash flow coming back to you. A distributing portfolio is therefore not at a disadvantage against an accumulating ETF.

### Brokerage fees

The **Fees paid** card on the [[Performance]] page adds up the fees on purchases and sales, and account fees if any. They are entered **in euros**, even for a security in dollars. Amounts withheld on dividends are not brokerage fees: they are counted separately.

They are not deducted a second time: they are already taken into account in the PRU (purchases), in the realised gain (sales) and in the net amount of dividends. In daily returns, the fees on a purchase appear on the day of the transaction, since the money paid out (fees included) exceeds the value of the securities received.

### What is not counted

The software only knows what is in your transactions: custody fees, account-keeping fees, taxes and social contributions are not taken into account unless they are entered.

## Dividends per year and estimate for the next 12 months
<!-- fiche: analyse-dividendes | questions: how much in dividends will I receive ; estimate of future dividends ; dividends per year ; income from my portfolio ; dividend yield ; why does my etf pay nothing ; last year's dividends | mots: dividends, coupons, income, estimate, 12 months, yield, per year, accumulating, distributing -->

At the bottom of the [[Holdings]] page, the **Dividends and coupons** block shows the **net** amounts (after withholding tax) received each year, and an estimate for the next 12 months.

### Reading the chart

One bar per year, and a last, lighter bar for the next 12 months. Beside it: the total since the start and the estimate. "Who pays them" unfolds the detail by security (amount per share, yield, estimate).

### How the estimate is made

For each holding still held: the dividends received over the last 12 months, **per share** (amount ÷ quantity held on the payment date), multiplied by the quantity held today.

> Example: €150 gross received in April for 20 shares, of which €30 withheld, i.e. €6 net per share. With 20 shares today, the estimate is €120.

A holding that has paid nothing for a year (**accumulating** ETF, recent purchase, share without dividend) counts as 0: nothing is guessed.

### Limits

Future dividends are never guaranteed: a company can cut or scrap its dividend. Dividends missing from the file are not counted.

## Securities quoted in dollars or another currency: how are they valued?
<!-- fiche: analyse-titres-devises | questions: how are my dollar securities converted ; my performance in euros is different from the one in dollars ; which exchange rate is used ; my american stock went up but im losing money ; currency effect on my portfolio ; the pru of a dollar stock is in euros ; currency column of the holdings table ; currency risk | mots: currency, exchange rate, dollar, USD, conversion into euros, currency effect, currency risk, trading currency, EURUSD | aller: Positions -->

All calculations are done **in euros**. A security quoted in another currency is converted as follows:

- each **transaction** is converted at the exchange rate of its day (last known rate at that date);
- each **historical price** is converted at the rate of the same day;
- the **current price** is converted at the day's rate; this rate appears in the information at the bottom of the sidebar (for example "€1 in USD").

`Price in euros = price in currency / rate (number of currency units for €1)`

London shares, quoted in pence, are first divided by 100; likewise Johannesburg (quoted in rand cents) and Tel Aviv (in agorot). Fees remain in euros.

### Exchanges outside Europe and the United States

The software knows about forty exchanges: Seoul (won, KRW), Taiwan, Shanghai, Shenzhen, Hong Kong, Tokyo, India, Singapore, Australia, Brazil, Mexico, South Africa, Poland, Turkey… For each one it knows the trading currency, the country and the region (useful without Internet), and finds the Yahoo ticker from an ISIN of that country (KR7005930003 → 005930.KS, Samsung Electronics). The Samsung certificate listed in London (SMSN.IL) is in dollars.

### Two effects in performance

The performance of a foreign security, seen in euros, combines the change in its price **and** that of its currency.

Example: you buy a share at USD 100 when €1 is worth USD 1.00, i.e. €100. A year later, it is quoted at USD 110 (+10%) but €1 is worth USD 1.10: it is worth `110 / 1.10 = €100`. In euros, the gain is nil.

### Where to see it

- [[Holdings]] page: the price, the cost price and the value are in euros; the trading currency is in the details of the holding and in the full table. At the bottom of the page, "Securities in another currency" separates the currency effect from the market effect (next entry).
- [[Transactions]] page: below the amount in euros, the original price and the exchange rate of the day.
- [[Diversification]] page, [[Currencies and rates]] view: the real currency exposure, ETFs included.

### Limit

The rate used is a daily market rate, not the one actually applied by your broker, which often adds a margin. The details of the conversion are explained in the chapter on sources and reliability.

## Market effect and currency effect: where does a foreign security's gain come from?
<!-- fiche: analyse-effet-change | questions: what is the currency effect ; market effect and currency effect ; does my gain come from the dollar ; how much did the fall of the dollar cost me ; break down the performance of a us share ; purchase rate current rate ; of which currency effect on the gains card ; isolate the exchange-rate effect | mots: currency effect, market effect, exchange effect, currency risk, purchase exchange rate, current rate, breakdown, unrealised gain, dollar, Positions | aller: Positions | chiffres: effet_change, pv_latentes -->

For each security listed outside the euro area, the unrealised gain (in euros) is split in two:

- the **market effect**: what the security gained **in its own currency**, valued at the purchase exchange rate (purchase fees deducted);
- the **currency effect**: what the currency's move against the euro gained or lost.

### The formulas

With q the quantity held, P₁ the current price in currency, X₀ the exchange rate at purchase and X₁ the current rate (€1 = X units of the currency):

```
currency effect = q × P₁ × (1 / X₁ − 1 / X₀)
market effect   = unrealised gain − currency effect
```

X₀ is the **average rate of the purchases still held**: total cost in currency ÷ total cost in euros (PRU method: a sale removes its share of the cost without changing this rate). The rate of each transaction's day is written below its amount, on the [[Transactions]] page.

### Example

10 shares bought at $100 when €1 = $1.25 (cost €800). Today the share is worth $120 (+20%) but €1 = $1.50: the holding is worth 1,200 / 1.50 = €800, a nil gain. Market effect: 10 × (120 − 100) / 1.25 = **+€160**; currency effect: 10 × 120 × (1/1.50 − 1/1.25) = **−€160**. The share did rise, but the fall of the dollar wiped it all out.

### Where to see it

- [[Holdings]] page, at the bottom: "Foreign-currency holdings: currency effect …", to unfold in order to read, security by security, the purchase rate, the current rate, the market effect, the currency effect and the gain.
- [[Diversification]] page, [[Currencies and rates]] view: the share of each currency in the whole portfolio.
- PDF report: the card "Dont effet change (titres en devise)".

### Remember

A currency that **falls** against the euro (the "€1 in currency" rate rises) gives a **negative** currency effect. The currency effect only concerns the unrealised gain of the securities still held; the rate used is the day's market rate, not your broker's.

## Why do my figures differ from my broker's?
<!-- fiche: analyse-ecart-courtier | questions: why are my figures different from my bank ; my broker doesnt show the same capital gain ; the pru is not the same as on my broker app ; valuation gap with my statement ; my portfolio value doesnt match my account ; my performance is different from my life insurance ; are the figures wrong | mots: gap, broker, bank, statement, difference, reconciliation, valuation, PRU, exchange rate, reliability | aller: Positions | chiffres: valeur_actuelle, gain_total -->

A difference from your broker does not necessarily point to an error. Here are the most frequent causes, in the order in which to check them.

1. **A transaction is missing or entered incorrectly.** Compare the [[Transactions]] page with your statements: quantity, price, fees, date. This is the most common cause.
2. **The PRU includes purchase fees.** If your broker shows a PRU excluding fees, theirs is lower and their gain higher.
3. **The price is not taken at the same moment.** The software uses the latest price downloaded during the analysis, kept in memory for one hour; your broker may show a more recent price or the previous evening's.
4. **The exchange rate differs.** The software converts at the day's market rate; your broker applied its own rate, with its margin.
5. **Dividends.** The software counts the amounts entered, without tax. A broker may show amounts net of withholding, or may not include them in the gain.
6. **The percentage.** The app relates your gain to all the money invested, sales and dividends included; a broker often shows only the unrealised gain of current holdings, or the return for the year.
7. **Fees not entered** (custody fees, account-keeping fees) are not known to the software.

### What to do

Correct the erroneous transactions on the [[Transactions]] page (see the chapter on importing), then click the round arrow at the top right to start again from the most recent prices.

## Reading the list of holdings
<!-- fiche: analyse-positions | questions: how do i read the list of holdings ; what do the columns of the holdings table mean ; how do i sort my holdings ; what is the weight column ; why is the region of my etf world ; is the price in euros or dollars ; table of my holdings ; download my holdings as csv ; unfold a row ; where do i see the securities i sold | mots: holdings, table, columns, weight, PRU, price, quantity, ticker, class, sector, region, sorting | aller: Positions | chiffres: nb_titres, valeur_actuelle -->

The [[Holdings]] page starts with four figures: the purchase cost of the securities held, the largest holding, the best one and the worst one. Then comes the list of your securities.

### The list

| Column | Content |
|---|---|
| Holding | Name, code and country (or class) of the security |
| Over 1 year | Its curve; hover over it to read a price on a date |
| Price | The latest price, in euros, and your cost price (PRU) below |
| Value | Quantity × price, and the number of securities |
| Gain | In euros and as a percentage of the cost price |
| Weight | Share of the holding in the total value |

- **Sort**: click a column title; a second click reverses the order.
- **Filter**: by asset class, or with the search box (name or code).
- **Unfold**: click a row to see its one-year price against your cost price, its sector, its currency, the dividends received and the fees paid.

### Below the list

- [[Full table, with every column]]: sortable, and downloadable as CSV from the table menu;
- unrealised gains as a chart, securities already sold and what they earned;
- your dividends by year, and the estimate for the next 12 months;
- for securities in another currency, the currency effect separated from the market effect.

### Region and sector different from the Diversification page?

A world ETF is filed here under the "World" region; the [[Diversification]] page splits it between the countries of its index. Both are right: they answer two different questions.

## What does the Performance page contain?
<!-- fiche: analyse-onglet-performance | questions: what does the performance page contain ; how do i read the performance page ; how do i know if im beating the index ; where is the calendar of gains ; gain month by month ; where did beta and alpha go ; why do the fund manager measures give another percentage ; what does the warning about the bond index mean ; where do i see my performance by year | mots: performance, gain, calendar, month by month, IRR, benchmark index, Livret A, drawdown, beta, alpha, comparison | aller: Performance | chiffres: gain_total, rendement_reel, tri_annuel, frais_totaux -->

The [[Performance]] page answers two questions: how much have you gained, and would you have done better elsewhere?

### From top to bottom

1. **Four figures**: your real gain, the return per year (IRR), the gap in euros with the same money placed in the index, the fees paid.
2. **The large curve**, with two views:
   - [[The same money elsewhere]]: your portfolio, the same money in the index, and in a Livret A, with the same deposits on the same dates;
   - [[Your transactions]]: the value, the money invested, and your purchases and sales below, for the whole portfolio or a single holding.
3. **[[Gain month by month]]**: one square per month, green or red, as a percentage or in euros. The "Year" column gives the total.
4. **[[Year by year, against the index]]**: your gain for each year, and that of the same money in the index.
5. **[[Falls from the highest point]]**: the gap to the last peak, with the dates of the worst fall and of the return to the peak.
6. **[[Fund manager measures: beta, alpha, correlation with the index]]**, folded: gap with the index excluding deposits, beta, Jensen's alpha, correlation, tracking error, information ratio.

### Why the fund manager measures give other percentages

They remove the effect of the dates of your deposits, to judge the choice of securities alone. Your real gain takes it into account.

### If the index is a bond or money market index

Beta, alpha and correlation measure sensitivity to a stock market: against such an index they mean little, and a note says so.

## The same money elsewhere (index and Livret A)
<!-- fiche: analyse-livret-a | questions: would I have done better putting everything in a livret a ; would I have done better buying the index ; the same money in a world etf ; compared with the index in euros ; compare my portfolio with the livret a ; livret a or stock market ; how much would I have in a livret a ; livret a rate used ; does the stock market pay more than the livret a | mots: Livret A, regulated savings, comparison, risk-free, Livret A rate, Banque de France -->

On the [[Performance]] page, the [[The same money elsewhere]] view answers the question: "what if I had put the same money in the benchmark index, or in a Livret A?" (the French tax-free savings account).

### The calculation

The index and the Livret A receive **the same deposits and the same withdrawals, on the same dates**, as the portfolio (purchases, sales, dividends cashed). In the index, each deposit buys index "units" at that day's price; their value then follows the index. Each day the Livret A earns the official rate in force that day: 3% in 2023 and 2024, 2.4% in February 2025, 1.7% in August 2025, 1.5% in February 2026, 1.7% since 1 August 2026 (Banque de France, info.gouv.fr; table since 2008).

The chart shows the three curves and the money invested; move the mouse to read the amounts and the gap on any date. The [[Against the index]] card, at the top of the page, and the first sentence of "Key takeaways" repeat the difference with the index.

### Simplifications

- interest counted daily (the real rule works by fortnights) and added to the capital on 31 December; interest for the current year is included;
- the deposit ceiling (€22,950) is ignored, to compare the same amount.

### How to read it

The Livret A is **risk-free** and available at any time: the difference is what the risk taken on the stock market has earned (or cost) over the period. The index shows what a simple ETF on the index would have given, with the same deposit dates: the difference measures your choice of securities **and** of timing, in euros. Over a few months it can be negative even for a good portfolio.

## "Contribution-neutral" daily returns
<!-- fiche: analyse-rendements-quotidiens | questions: how are daily returns calculated ; why does a purchase not count as a gain ; what does neutralising contributions mean ; my deposit makes the line go up but not the performance ; why is the first day return negative ; basis of calculation of the indicators ; daily return | mots: daily return, cash flows, contributions, withdrawals, neutralisation, base 100, end of day | aller: Performance -->

Almost all indicators (TWR, volatility, Sharpe, VaR, beta, etc.) rest on one series: the return of each trading day, **without the effect of your contributions and withdrawals**.

### The problem

If you buy €1,000 of securities today, the portfolio's value rises by €1,000, but you have gained nothing. The effect of that money must be removed.

### The software's formula

```
r(t) = (value(t) − flow(t)) / value(t−1) − 1
```

where `flow(t)` = money contributed that day (positive for a purchase, negative for a sale or a dividend). Transactions are assumed to be made **at the end of the day**, at the day's price: money contributed today has not yet "worked".

**First day** (or restart after selling everything): the previous day was worth 0, so the software compares the end-of-day value with the money contributed: `r = value(t) / flow(t) − 1`. This return captures purchase fees and the gap between the price paid and the closing price: it is often slightly negative.

Days when nothing was invested are not counted.

### Example

The portfolio was worth €10,000 last night. You buy €1,000 of securities today, and it is worth €11,150 tonight.
`r = (11,150 − 1,000) / 10,000 − 1 = +1.50%`.
Without neutralisation, you would have read +11.5%.

### The base-100 curve

Chaining these returns gives an index starting at 100: `index(t) = 100 × (1 + r1) × (1 + r2) × … × (1 + rt)`. It is the "pure performance" of your choices, comparable to a stock market index; the drawdown is calculated on it.

### Limit

Transactions are attached to a trading day and assumed to be made at the closing price. A purchase made during the session at a different price creates a small gap on the same day.

## The TWR (time-weighted return) and its annualisation
<!-- fiche: analyse-twr | questions: what is the twr ; how is annualised performance calculated ; time weighted return ; why is my annualised perf huge when i started 3 months ago ; total twr vs annualised twr what is the difference ; why 365 days and not 252 ; performance of my portfolio excluding deposits | mots: TWR, time-weighted return, performance, annualisation, 365 basis, GIPS, compound return | aller: Performance | chiffres: twr_total, twr_annualise -->

### The total TWR

`TWR = (1 + r1) × (1 + r2) × … × (1 + rn) − 1`

where the `r` are the daily returns, unaffected by deposits. The TWR measures the **quality of investment choices**, regardless of when and how much you deposited. It is the measure used by fund managers (GIPS standard): a manager does not decide when clients deposit money.

Example: +10% then −5% give `1.10 × 0.95 − 1 = +4.50%`, not +5%.

### The annualised TWR

`Annualised TWR = (1 + total TWR) ^ (365 / number of days) − 1`

Examples: +21% in 730 days give `1.21 ^ (1/2) − 1 = +10.00%` a year; +4.50% in 200 days, `1.045 ^ (365/200) − 1 = +8.36%` a year. Returns are annualised in **calendar** days; 252 trading days are only used to annualise volatility.

### Where to see it

The TWR is shown neither at the top of the pages nor in the cards: there, the app shows your **real gain**. It is used for the curve under [[Fund manager measures: beta, alpha, correlation with the index]] ([[Performance]] page), which compares your securities with the index without the effect of your deposits.

### Limits

- **Short period**: annualising amplifies everything. +5% in 91 days gives `1.05 ^ (365/91) − 1 ≈ +21.6%` a year, which does not mean that the year will make +21.6%.
- The TWR ignores your real money: an excellent TWR on a small sum can coexist with a loss in euros if you invested a lot just before a fall.

## The IRR (internal rate of return)
<!-- fiche: analyse-tri | questions: what is the irr ; how is the internal rate of return calculated ; irr money weighted return ; return on the money invested ; why is my irr negative ; irr not available ; does the irr take the dates of my payments into account ; xirr like in excel | mots: IRR, TRI, internal rate of return, XIRR, money-weighted return, return on invested money, discounting, cash flows | aller: Performance | chiffres: tri_annuel -->

The IRR (TRI in French) is the annual return **on your money**, as you experienced it, taking into account the dates and amounts of your payments.

### The formula

The IRR is the annual rate `i` that brings the present value of all cash flows to zero:

```
Σ CF_k / (1 + i) ^ (days_k / 365) = 0
```

From the investor's point of view:

- a purchase is money **leaving** your pocket: negative flow (fees included);
- a sale or a dividend is money **coming in**: positive flow;
- on the last day, the software acts as if you sold everything: `+ final value`.

`days_k` is the number of days between the first flow and flow k; flows on the same day are added together.

### The calculation

There is no direct formula. The software searches for `i` by **bisection** between −99% and +1,000% per year, halving the interval 200 times. If there is no solution in this interval, the IRR is not calculated. It is the same principle as the XIRR function of a spreadsheet.

### Example

You invest €1,000 on 02/01/2023; a year later it is worth €1,200 and you add €10,000. The following year, the portfolio falls by 10% and is worth €10,080 on 01/01/2025.
Flows: −€1,000 (day 0), −€10,000 (day 365), +€10,080 (day 730). The IRR is **−7.72% per year**: you lost money, because the largest sum suffered the fall.

### Where to see it

"Return per year" card on the [[Performance]] page, and "Return per year (IRR)" line on the [[Overview]].

### Limits

The IRR depends on your payment schedule: it cannot be used to judge a manager or to compare yourself with an index. Over a very short period, it can take extreme values.

## Why are the TWR and the IRR different?
<!-- fiche: analyse-twr-tri | questions: why are the twr and irr different ; positive twr and negative irr is that possible ; which figure should i trust twr or irr ; my performance is good but i lost money ; difference between time-weighted and money-weighted return ; which one to compare with the index ; irr higher than twr why | mots: TWR, IRR, TRI, difference, time-weighted, money-weighted, timing of contributions, comparison, payments | aller: Performance | chiffres: twr_annualise, tri_annuel -->

The two indicators answer two different questions.

| | TWR | IRR |
|---|---|---|
| Question | Were my investment choices good? | How much has my money earned? |
| Effect of payments | Neutralised | Taken into account (amounts and dates) |
| Used for | Comparing with an index or a fund | Measuring your personal result |

### Example: positive TWR, negative IRR

- Year 1: €1,000 invested, +20%: it is worth €1,200.
- Start of year 2: you add €10,000. The portfolio is worth €11,200.
- Year 2: −10%: it is worth €10,080.

**TWR**: `1.20 × 0.90 − 1 = +8.00%` over two years. Your investments, on average, worked well.
**IRR**: −7.72% per year. You contributed €11,000 and €10,080 remains: the bad year hit the large payment, the good year benefited only the small one.

### Reading the gap

- **IRR > TWR**: you invested more before the rising periods (good timing, or luck).
- **IRR < TWR**: you invested more before the falls.
- **IRR ≈ TWR**: few payments, or regular payments without a marked timing effect.

Note: the IRR is already annual, whereas the TWR exists in total and annualised versions. Compare the IRR with the **annualised TWR**.

### Which one to believe?

To know what your savings have earned, look at your **real gain** and the IRR: they are the ones the app highlights. The TWR is only used to judge the choice of securities against an index (fund manager measures, Performance page).

## Did I do better than the index?
<!-- fiche: analyse-comparaison-indice | questions: how do i know if im beating the market ; portfolio vs index chart ; what is base 100 ; how is the gap with msci world calculated ; outperformance or underperformance ; the two curves dont start on the same day ; the gap with the index doesnt match the difference of the annualised twrs | mots: comparison, benchmark index, benchmark, base 100, outperformance, underperformance, gap, MSCI World, curve | aller: Performance | chiffres: twr_total -->

### In euros: the same money elsewhere

This is the comparison to look at first. On the [[Performance]] page, the [[The same money elsewhere]] view places **your deposits and withdrawals, on the same dates**, in the benchmark index. The legend gives the gap in euros on each date, and the [[Against the index]] card gives today's gap. The "Year by year" chart gives the same comparison for each year.

### In points: the choice of securities

Folded at the bottom of the page, the [[Fund manager measures: beta, alpha, correlation with the index]] section compares your securities with the index **without the effect of your deposits** (TWR):

`Gap = TWR of the portfolio − TWR of the index, over the same period`

Example: +30.0% for your securities, +25.0% for the index: gap **+5.0 points**.

Both curves start at 0% the day before the first common day; the 1M, 6M, 1Y… buttons restart them at 0% at the beginning of the chosen period.

### A fair comparison

- Choose an index that looks like the portfolio (a mixed index for a stock and bond portfolio).
- "Price" indices, without dividends (CAC 40, Euro Stoxx 50), put the index at a disadvantage, since your own dividends are counted.
- The index is converted into euros, like the portfolio.

### Limit

A gap over a short period is often down to chance.

## My gain, year by year
<!-- fiche: analyse-rendements-annuels | questions: performance by year ; return of my portfolio in 2025 ; why is the first year low ; is the current year complete ; compare each year with the index ; bar chart of the years ; annual performance | mots: annual gain, year by year, performance by year, since 1 January, bars, annual comparison, calendar | aller: Performance -->

The [[Year by year, against the index]] chart on the [[Performance]] page shows, for each year, your real gain and that of the same money placed in the index.

### The calculation

`Gain of the year = change in value − money added during the year`

`As a percentage = gain / (value on 1 January + money added)`

The index is treated the same way, with your deposits and withdrawals on the same dates. The figures are those of the "Year" column of the "Gain month by month" calendar.

> Example: €10,000 on 1 January, €2,000 deposited in June, €12,900 on 31 December. Gain: `12,900 − 10,000 − 2,000 = €900`, i.e. `900 / 12,000 = +7.5%`.

### Good to know

- The **first year** only starts with your first investment: it is partial.
- The **current year** runs from 1 January to the latest known price.

### How to read it

A steady lead, year after year, is more convincing than a single excellent year. A year far from the index in both directions points to a portfolio that is far from its reference.

## Max drawdown (worst fall)
<!-- fiche: analyse-drawdown | questions: what is the max drawdown ; worst fall of my portfolio ; peak not yet recovered what does it mean ; how do i read the red drawdown chart ; how long to recover ; maximum loss from a peak ; is drawdown calculated on value or on performance | mots: drawdown, max drawdown, maximum loss, fall from a peak, trough, peak, recovery | aller: Performance | chiffres: max_drawdown -->

The drawdown measures, each day, the fall from the highest level reached so far. The max drawdown is the worst of these falls.

### Formulas

```
drawdown(t) = index(t) / peak of the index up to t − 1   (always ≤ 0)
max drawdown = the smallest drawdown over the period
```

The calculation is done on the **base-100 curve** (contribution-neutral performance), not on the value in euros: otherwise a withdrawal would look like a loss, and a contribution would mask a genuine fall.

### Example

The curve goes through 100, 120, 90, 110, then 130. The peak before the fall is 120; the trough is 90. Max drawdown: `90 / 120 − 1 = −25.00%`. The peak is recovered when the curve returns to 120 or more: here, at the 130 point (110 is not enough).

### Reading the chart

On the [[Performance]] page, the [[Falls from the highest point]] chart shows the gap to the last peak, day by day; move the mouse to read a given day. The subtitle gives the dates of the worst fall and of the return to the peak (or says that it has not been reached again). The "Worst decline" tile of the Overview repeats the figure.

### Interpretation

It is the most telling risk indicator: "at the worst moment, I would have lost 25% from the peak". A 25% fall needs a rise of `1 / 0.75 − 1 = 33.3%` to be wiped out.

### Limits

It depends on the period observed: a two-year history may not have seen any real crisis. It does not tell you how many times or for how long you were in a decline.

## Beta and correlation with the index
<!-- fiche: analyse-beta | questions: what is beta ; my beta is 1.2 what does that mean ; beta below 1 ; how is beta calculated ; correlation with the index what is it ; is my portfolio defensive ; negative beta possible ; sensitivity to the market | mots: beta, market sensitivity, correlation, CAPM, MEDAF, systematic risk, defensive, aggressive | aller: Performance | chiffres: beta -->

### Beta

`Beta = covariance(portfolio returns, index returns) / variance(index returns)`

It is calculated on the daily returns of the days common to the portfolio and the index.

**Intuition**: when the index makes +1%, the portfolio makes on average `beta × 1%`.

| Beta | Reading |
|---|---|
| 1 | The portfolio moves like the index ("1 = same as the index") |
| 1.2 | It amplifies movements: +1.2% when the index makes +1%, and vice versa on the downside |
| 0.8 | More defensive than the index |
| Close to 0 | Little linked to the index |

**Example**: over five days, the index makes +1%, −1%, +2%, −2%, 0% and the portfolio +1.2%, −1.1%, +2.5%, −2.4%, +0.1%. Covariance 0.0003025, index variance 0.00025: beta = `0.0003025 / 0.00025 = 1.21`.

### Correlation

The "Correlation" card measures, between −1 and +1, how far the two move **in the same direction**, regardless of magnitude. A correlation of 0.95 means the index explains almost all of the portfolio's movements; 0.5, that a large part of its movements is its own.

`Beta = correlation × portfolio volatility / index volatility`

Example: correlation 0.9, volatility 18% against 15% for the index: beta `0.9 × 18 / 15 = 1.08`.

### Limits

- Beta only makes sense against an index that resembles the portfolio; with a bond or money-market index, a warning is displayed.
- With a low correlation, beta explains little.
- It is estimated on the past and changes over time.

## Jensen's alpha
<!-- fiche: analyse-alpha | questions: what is alpha ; jensens alpha how to calculate ; my alpha is negative is that bad ; positive alpha means i beat the market ; difference between alpha and gap with the index ; value created by stock picking ; capm alpha | mots: alpha, Jensen's alpha, CAPM, MEDAF, risk-adjusted outperformance, stock selection, excess return | aller: Performance | chiffres: alpha, beta -->

Alpha measures the performance that is **not explained** by exposure to the market (CAPM model).

### The software's formula

```
daily alpha  = mean(r_portfolio − rf) − beta × mean(r_index − rf)
annual alpha = daily alpha × 252
```

`rf` is the daily risk-free rate: `(1 + annual rate) ^ (1/252) − 1`, about 0.0098% per day with 2.50% per year. The means are arithmetic, over the days common to the portfolio and the index.

### Intuition

A portfolio with a beta of 1.1 "should" make 1.1 times the index's excess return. Alpha is what it made on top (or fell short).

### Example

Portfolio's average annualised excess return: 8%; the index's: 6%; beta: 1.1.
`Alpha = 8% − 1.1 × 6% = +1.40%` per year.

### Reading

- **Alpha > 0**: your choices created value beyond the market risk taken.
- **Alpha < 0**: for the same market risk, the index did better.

Alpha differs from the gap with the index: a portfolio with a beta of 1.3 that beats the index in a rising market can have a zero alpha, because it only took more risk.

### Limits

- The risk-free rate is assumed constant over the whole period.
- Over less than two or three years, alpha is very unstable.
- It only makes sense against an equity index comparable to the portfolio.

## Tracking error and information ratio
<!-- fiche: analyse-tracking-error | questions: what is tracking error ; does my portfolio stick to the index ; what is the information ratio ; how to calculate tracking error ; passive or active management ; is a tracking error of 5% a lot ; a good information ratio ; tracking difference | mots: tracking error, information ratio, active management, passive management, relative risk, deviation from the index | aller: Performance | chiffres: tracking_error -->

### Tracking error

`Tracking error = standard deviation(r_portfolio − r_index) × √252`

It is the volatility of the daily return **gap** with the index, scaled to the year ("Tracking error" card, "Annualised").

| Tracking error | Reading |
|---|---|
| Less than 2% | The portfolio sticks to the index (passive management) |
| More than 5% | Management very different from the index |

### Information ratio

`Information ratio = mean(r_portfolio − r_index) × 252 / tracking error`

It answers the question: has the gap with the index been "paid for"? It is the equivalent of the Sharpe ratio, but relative to the index. A ratio above 0.5 is considered good.

### Example

Average daily gap of 0.004% and standard deviation of the gap of 0.30%:

- tracking error: `0.30% × √252 = 4.76%`;
- information ratio: `0.004% × 252 / 4.76% = 1.008% / 4.76% = 0.21`.

The portfolio departs markedly from the index, but that gap has earned little.

### Good to know

The mean used by the information ratio is **arithmetic** (daily mean × 252). It therefore does not exactly match the "Gap with the index" card, which compares compounded, non-annualised TWRs.

### Limits

Same reservations as for beta: choose a comparable index, and beware of short periods.

## What does the Risk page contain?
<!-- fiche: analyse-onglet-risque | questions: what does the risk page contain ; how do i read the risk page ; where is the var ; what does a bad day mean ; the hundred bars from worst to best day ; what does n/a mean in the var table ; where did the correlations go ; the sentences under the distribution chart | mots: risk, VaR, CVaR, Sharpe, Sortino, distribution, skewness, kurtosis, Jarque-Bera, loss on a bad day | aller: Risque | chiffres: sharpe, sortino, var_historique, cvar -->

The [[Risk]] page shows what you could lose on a bad day, based on the history of your portfolio.

### At the top

| Card | Content |
|---|---|
| A bad day | The 1-day historical VaR, in euros and as a percentage |
| A very bad day | The CVaR: the average loss when the VaR is exceeded |
| Sharpe ratio | Return per unit of risk, and that of the index |
| Sortino ratio | The same, penalising falls only |

The VaR level (90, 95 or 99%) is set above the cards ([[VaR confidence level]]).

With fewer than 20 trading days, the page explains it instead of showing these figures: they would not mean anything yet.

### A hundred trading days

All the days of your history are sorted from worst to best, in a hundred bars. The tinted area holds the days beyond the VaR. Hover over a bar to read what it stands for ("The 3rd worst day out of 100").

### The distribution of returns

The histogram of daily returns, the normal curve and the VaR lines. Below, a few sentences interpret it: skewness, fat tails, Jarque-Bera test, comparison of the VaRs.

### Folded below

- **Four ways to estimate a bad day's loss**: historical VaR, normal distribution, Cornish-Fisher and CVaR. "n/a" means that the Cornish-Fisher VaR is not reliable here.
- **Shape of the distribution**: skewness, kurtosis, extreme days, normality test.

## Volatility
<!-- fiche: analyse-volatilite | questions: what is volatility ; how is annualised volatility calculated ; why square root of 252 ; my volatility is 15% is that a lot ; index volatility under the card ; standard deviation of returns ; is my portfolio risky | mots: volatility, standard deviation, risk, √252, annualisation, dispersion, variability | aller: Risque | chiffres: volatilite -->

### The formula

`Annual volatility = standard deviation of daily returns × √252`

The standard deviation is the sample one (division by n − 1), calculated on the contribution-neutral daily returns.

### Why √252

There are 252 trading days in a year. If daily returns are independent, their variances add up: `annual variance = 252 × daily variance`, so `annual standard deviation = √252 × daily standard deviation`.

### Example

A daily standard deviation of 1.00% gives `1% × √252 = 1% × 15.87 = 15.87%` per year.

### Interpretation

With a volatility of 15%, a year's return "typically" deviates by ± 15% from its mean. The most useful thing is the comparison with the benchmark index, whose volatility is shown in the "Volatility" tile of the Overview.

### Limits

- Volatility counts rises as risk, just like falls (the Sortino ratio corrects this flaw).
- The √252 rule assumes returns are independent from one day to the next.
- It describes usual deviations, not crashes: for extreme losses, look at the VaR, the CVaR and the max drawdown.

## The Sharpe ratio
<!-- fiche: analyse-sharpe | questions: what is the sharpe ratio ; what does the sharpe ratio mean ; what is a good sharpe ; my sharpe is negative ; how is sharpe calculated ; why does my sharpe change when i change the risk-free rate ; index sharpe under the card ; return per unit of risk | mots: Sharpe, Sharpe ratio, risk-adjusted return, risk-free rate, excess return, volatility, reward to variability | aller: Risque | chiffres: sharpe, volatilite -->

The Sharpe ratio answers the question: **was the risk taken well rewarded?**

### The software's formula

```
daily excess = r_day − rf_day,   with rf_day = (1 + risk-free rate) ^ (1/252) − 1
Sharpe = mean(excess) × 252 / (standard deviation(excess) × √252)
```

The return is the **arithmetic** mean of the daily returns, annualised by 252; it is not the annualised TWR. The risk-free rate is the one in the [[Settings]] menu (2.50% by default).

### Example

Average daily return of 0.040%, daily standard deviation of 1.00%, risk-free rate of 2.50% (i.e. 0.0098% per day):

- annualised excess: `(0.040% − 0.0098%) × 252 = 7.61%`;
- volatility: `1% × √252 = 15.87%`;
- Sharpe: `7.61 / 15.87 = 0.48`.

### Orders of magnitude

| Sharpe | Reading |
|---|---|
| Less than 0 | The portfolio did worse than a risk-free investment |
| Around 0.5 | Decent |
| More than 1 | Very good |

Above all, compare with the index's Sharpe, shown under the card.

### Limits

- It penalises large rises as much as large falls (see the Sortino).
- It assumes a constant risk-free rate over the whole period.
- Over a short period, it varies a lot; a rise in the risk-free rate lowers it.

## The Sortino ratio
<!-- fiche: analyse-sortino | questions: what is the sortino ratio ; difference between sharpe and sortino ; why is my sortino higher than my sharpe ; what is semi deviation ; ratio that only penalises falls ; how is sortino calculated ; downside deviation | mots: Sortino, semi-deviation, downside deviation, downside risk, Sharpe, adjusted return, negative volatility | aller: Risque | chiffres: sortino, sharpe -->

The Sortino ratio is a Sharpe that **only penalises falls**: an investor does not complain about large rises.

### The software's formula

```
excess = r_day − rf_day
semi-deviation = √( mean( min(excess, 0)² ) ) × √252
Sortino = mean(excess) × 252 / semi-deviation
```

Days above the risk-free rate are replaced by 0, then the mean of the squares is taken over **all** days.

### Example (risk-free rate at 0% for simplicity)

Six days: +1.2%, −2.0%, +0.6%, −0.8%, +1.5%, +0.3%.

- mean: 0.1333% per day, i.e. `33.60%` annualised;
- volatility: 20.91%, so Sharpe = `33.60 / 20.91 = 1.61`;
- semi-deviation: `√((0.020² + 0.008²) / 6) = 0.879%` per day, i.e. `13.96%` annualised;
- Sortino: `33.60 / 13.96 = 2.41`.

The Sortino is higher than the Sharpe: part of the volatility came from rises.

### Reading

- Sortino clearly above the Sharpe: the portfolio's swings are mostly rises.
- Sortino close to the Sharpe: falls and rises are of comparable size.

### Limits

With few down days, the semi-deviation rests on few observations and the ratio becomes unstable. It also inherits the limits of the Sharpe (constant risk-free rate, period observed).

## Historical VaR (and VaR in euros)
<!-- fiche: analyse-var-historique | questions: what is the var ; how does historical value at risk work ; what does var 95% 1 day mean ; how much can i lose in a day ; how is var in euros calculated ; is the var a maximum loss ; why did my var change ; 99% var | mots: VaR, value at risk, historical VaR, loss on a bad day, quantile, percentile, confidence level, loss risk | aller: Risque | chiffres: var_historique, valeur_actuelle -->

The VaR (Value at Risk) answers: **how much can I lose on a bad day?**

### The formula

`Historical VaR = − quantile of daily returns at the threshold (1 − level)`

At 95%, it is the 5th percentile of past returns, with the sign changed so that it reads as a loss. No assumption is made about the shape of the distribution: the software takes the actual days.

`VaR in euros = historical VaR × current portfolio value`

### Example

Over 1,000 days, the 5th percentile lies between the 50th and 51st worst day. If it is −1.60%, the 95% historical VaR is 1.60%. For a €100,000 portfolio, the card shows **€1,600**.

Reading: "on 95% of days, the loss does not exceed €1,600"; in other words, about one trading day in twenty, roughly once a month, the loss is larger.

### Where to see it

- [[Risk]] page, "A bad day" card: the amount in euros, and the percentage below. The "hundred trading days" show where it stands.
- In the [[Four ways to estimate a bad day's loss]] panel.
- Dashed orange line on the distribution chart.

### What the VaR is not

It is **not** a maximum loss: it says where the zone of bad days begins, not how far it extends. For that, look at the CVaR.

### Limits

- It assumes the past repeats itself: a calm history gives a low VaR.
- At 99%, it rests on 1% of days, which is very few observations over a short history.
- It is a **one-day** VaR, calculated on the current value.

## The "normal distribution" (parametric) VaR
<!-- fiche: analyse-var-normale | questions: what is parametric var ; gaussian var ; how is normal distribution var calculated ; why 1.645 ; difference between historical var and normal var ; does the normal distribution underestimate crashes ; variance covariance var | mots: parametric VaR, Gaussian VaR, normal distribution, 1.645, quantile, standard deviation, mean, variance-covariance | aller: Risque | chiffres: var_parametrique, var_historique -->

### The formula

`Normal VaR = −(mean of daily returns + z × standard deviation)`

where `z` is the quantile of the normal distribution at the threshold `1 − level`:

| Level | z |
|---|---|
| 90% | −1.2816 |
| 95% | −1.6449 |
| 99% | −2.3263 |

### Intuition

We assume daily returns follow a normal distribution (a "bell curve") with the same mean and standard deviation as yours, and read the loss at the desired threshold.

### Example

Daily mean 0.04%, standard deviation 1.00%:

- at 95%: `−(0.04% − 1.6449 × 1%) = 1.60%`;
- at 99%: `−(0.04% − 2.3263 × 1%) = 2.29%`;
- at 90%: `1.24%`.

### Reading

It is the simplest method, and it can be calculated even with little data. But real returns have **fat tails**: large falls are more frequent than the normal distribution predicts. At 99%, the normal VaR therefore often underestimates the risk.

The software automatically compares the two methods: if the historical VaR exceeds the normal VaR by more than 5%, the reading under the chart says so ("the normal distribution underestimates the loss on a bad day here").

### Limits

- The normality assumption is almost always rejected by the Jarque-Bera test on market data.
- The Cornish-Fisher VaR partly corrects this flaw.

## The Cornish-Fisher VaR and its domain of validity
<!-- fiche: analyse-var-cornish-fisher | questions: what is the cornish fisher var ; why is the cornish fisher var n/a ; var corrected for skewness and kurtosis ; skewness or kurtosis too high the correction is no longer reliable ; cornish fisher lower than normal var why ; modified var ; priips method | mots: Cornish-Fisher, modified VaR, adjusted VaR, skewness, kurtosis, PRIIPs, n/a, domain of validity, adjusted quantile | aller: Risque | chiffres: var_cornish_fisher, asymetrie, kurtosis -->

The Cornish-Fisher VaR keeps the normal distribution formula, but **corrects the quantile z** using the skewness S and the excess kurtosis K of the returns.

### The formula

```
z_cf = z + (z² − 1) × S/6 + (z³ − 3z) × K/24 − (2z³ − 5z) × S²/36
Cornish-Fisher VaR = −(mean + z_cf × standard deviation)
```

This is the method used for the regulatory risk indicator of investment products (PRIIPs).

### Examples (mean 0.04%, standard deviation 1%)

| Level | S | K | z_cf | Cornish-Fisher VaR | Normal VaR |
|---|---|---|---|---|---|
| 95% | −0.5 | 3 | −1.7217 | 1.68% | 1.60% |
| 95% | 0 | 3 | −1.5843 | 1.54% | 1.60% |
| 99% | −0.5 | 3 | −3.3013 | 3.26% | 2.29% |
| 99% | 0 | 3 | −3.0277 | 2.99% | 2.29% |

### Reading

- A **negative skewness** always makes the VaR more cautious.
- **Fat tails** (K > 0) increase the 99% VaR, but may lower it slightly at 95%: a fat-tailed distribution also has a more peaked centre, with more calm days.

### The domain of validity: why "n/a"

The correction only makes sense if it respects the order of the quantiles: the smaller z is, the smaller z_cf must be. The software checks that the derivative of z_cf stays strictly positive for z from −4 to +4, in steps of 0.1:

`derivative = 1 + z × S/3 + (3z² − 3) × K/24 − (6z² − 5) × S²/36`

If this is not the case, the VaR is not calculated: the table shows "n/a", the purple line disappears from the chart, and a note states "skewness or kurtosis too high, the correction is no longer reliable". The VaR is also not calculated with fewer than four returns.

Examples of valid pairs (checked on a grid of K in steps of 0.1):

| Skewness S | Valid excess kurtosis K |
|---|---|
| 0 | from 0 to 7.9 |
| −0.5 | from 0.2 to 8.2 |
| −1 | from 1.6 to 8.8 |
| −2 | from 6.6 to 11.2 |

A strong skewness with tails that are too **thin** is therefore also outside the domain.

### Limit

It is an approximation: with a distribution very far from the normal distribution, prefer the historical VaR and the CVaR.

## The CVaR (Expected Shortfall)
<!-- fiche: analyse-cvar | questions: what is the cvar ; expected shortfall ; difference between var and cvar ; average loss beyond the var ; when things go badly how bad is it ; cvar in euros ; why is the cvar bigger than the var ; conditional value at risk | mots: CVaR, Expected Shortfall, ES, average loss, tail of the distribution, beyond the VaR, Basel III, extreme risk | aller: Risque | chiffres: cvar, var_historique -->

The CVaR (Conditional Value at Risk), or Expected Shortfall, answers: **and when things go badly, how badly?**

### The formula

`CVaR = − mean of daily returns less than or equal to −historical VaR`

It is the **average** loss on the days when the historical VaR is reached or exceeded.

`CVaR in euros = CVaR × current value`

### Example (twenty days, for illustration)

Ranked returns: −3.1%, −2.2%, −1.5%, −1.2%, … , +2.0%.

- The 95% historical VaR is interpolated between the two worst days: `−(−3.1% + 0.95 × 0.9%) = 2.245%`.
- Only one day is below −2.245%: −3.1%. The CVaR is therefore **3.10%**.

On a real history of 1,000 days, the 95% CVaR is the average of about 50 days.

### Where to see it

- [[Risk]] page, "A very bad day" card: the amount in euros, and the percentage below.
- In the [[Four ways to estimate a bad day's loss]] panel, and in red on the distribution.

### Reading

The CVaR is always at least equal to the historical VaR. A large gap between the two signals a fat distribution tail: bad days are rare but violent. It is the measure favoured by banking regulators (Basel III), because it looks beyond the threshold.

### Limits

It rests on few days, especially at 99%: over a year of data (about 252 days), the 99% CVaR is the average of two or three days.

## Three different VaRs: which one to believe?
<!-- fiche: analyse-trois-var | questions: why three different vars ; which var should i use ; historical var lower than normal var ; the vars disagree ; which is the right var ; comparison of var methods ; loss on a bad day table | mots: VaR, comparison, historical VaR, normal VaR, Cornish-Fisher, CVaR, methods, choice of method, loss on a bad day | aller: Risque | chiffres: var_historique, var_parametrique, var_cornish_fisher, cvar -->

On the [[Risk]] page, the [[Four ways to estimate a bad day's loss]] panel shows three VaRs and the CVaR, in % and in euros. They answer the same question under three assumptions.

| Method | Assumption | Strength | Weakness |
|---|---|---|---|
| Historical VaR | The past repeats itself | No assumption about shape | Depends on the period observed |
| Normal VaR | Bell-shaped returns | Simple, stable | Underestimates crashes |
| Cornish-Fisher VaR | Bell curve corrected for skewness and kurtosis | Takes the real shape into account | Approximation, sometimes "n/a" |
| CVaR | The past repeats itself | Measures the severity of bad days | Rests on few days |

### What the automatic reading says

Under the chart, a sentence compares the historical VaR and the normal VaR:

- historical **more than 5% higher**: the normal distribution underestimates the loss on a bad day here;
- historical **more than 5% lower**: extreme losses are concentrated on a few days, which the CVaR measures better;
- otherwise: the two are close.

### How to decide

1. Look at the Jarque-Bera test: if normality is rejected, treat the normal VaR with caution.
2. Take the **higher** of the historical and Cornish-Fisher VaRs as a cautious order of magnitude.
3. Complete with the CVaR to see how far bad days go, and with the max drawdown for a fall over several days.

No VaR is a maximum loss. All are one-day estimates, drawn from the portfolio's history.

## Reading the return distribution chart
<!-- fiche: analyse-distribution | questions: how do i read the distribution chart ; what is the black curve ; what do the vertical lines correspond to ; histogram of daily returns ; var legend orange purple red ; why are there bars far to the left ; compare my returns with the normal distribution ; a var line disappeared from the chart | mots: distribution, histogram, normal distribution, bell curve, fat tails, VaR lines, legend, daily returns, Gaussian | aller: Risque | chiffres: asymetrie, kurtosis -->

The **Distribution of daily returns** chart on the [[Risk]] page compares your actual days with what a normal distribution would predict.

### The blue bars: "Observed days"

Each bar counts the number of days whose return falls in a class. All classes have the same width; their number is `√n × 1.2`, bounded between 20 and 80 (n = number of days). Example: 1,000 days give 37 classes. Hovering shows "Return …" and the number of days.

### The dark curve: "Normal distribution (same mean and volatility)"

It is the bell that would be obtained if your returns followed a normal distribution with the **same mean and standard deviation**. It is scaled to the bars:

`expected days = normal density × number of days × class width`

Hovering gives the number of expected days.

### The vertical lines

Each is placed at `−VaR` (loss side) and carries its name on the chart.

| Line | Style |
|---|---|
| Historical VaR (level) | Orange, dashed |
| Normal VaR (level) | Dark grey, dotted |
| Cornish-Fisher VaR (level) | Purple, dash-dot |
| CVaR (Expected Shortfall) | Red, solid line |

A missing line corresponds to a value that was not calculated (Cornish-Fisher VaR "n/a"). Clicking a legend name hides or shows the line.

### What to look at

- **The centre**: bars that exceed the bell around zero indicate more calm days than expected.
- **The extremes**: isolated bars far to the left, where the bell is almost zero, are the crashes the normal distribution does not predict ("fat tails").
- **The gap between the lines**: an orange line to the left of the grey line means the historical VaR exceeds the normal VaR.

The sentences under the chart summarise these observations.

## Skewness
<!-- fiche: analyse-asymetrie | questions: what is skewness ; negative skewness what does it mean ; my skewness is -0.5 is that bad ; asymmetric distribution ; large falls are more frequent than large rises ; skewness 0 for a normal distribution ; skewness coefficient | mots: skewness, asymmetry, skewness coefficient, distribution, left tail, large falls, normal distribution, third moment | aller: Risque | chiffres: asymetrie -->

Skewness measures whether the distribution of daily returns leans to one side.

### The calculation

The software uses the sample skewness coefficient, bias-corrected (third moment of the deviations from the mean, divided by the cube of the standard deviation). It is **0 for a normal distribution**.

### Reading (thresholds of the automatic reading)

| Skewness | Sentence displayed |
|---|---|
| Below −0.3 | Large falls are more frequent or more violent than large rises |
| Between −0.3 and +0.3 | The distribution is roughly symmetric |
| Above +0.3 | Large rises outweigh large falls |

### Example

An equity portfolio often shows a negative skewness, for example −0.5: markets rise in small steps and fall in jolts. At 95%, with an excess kurtosis of 3, the Cornish-Fisher VaR then goes from 1.54% (zero skewness) to 1.68% (skewness −0.5), for a mean of 0.04% and a standard deviation of 1%.

### Why it matters

A negative skewness means the risk is concentrated on the bad side: volatility and the normal VaR, which assume a symmetric distribution, then underestimate losses.

### Limits

Skewness is very sensitive to a few extreme days: a single crash in the history can tip it. It needs a long history to be reliable.

## Excess kurtosis and extreme days
<!-- fiche: analyse-kurtosis | questions: what is kurtosis ; what does excess kurtosis mean ; what are fat tails ; days beyond 3 standard deviations ; why 0.27% under the normal distribution ; fat tails ; peakedness ; my kurtosis is 5 | mots: kurtosis, excess kurtosis, peakedness, fat tails, leptokurtic, extreme days, 3 standard deviations, fourth moment | aller: Risque | chiffres: kurtosis -->

### Excess kurtosis

It measures the thickness of the distribution's tails: the frequency of extreme days, in both directions. The software calculates the sample **excess** kurtosis, bias-corrected: it is **0 for a normal distribution**.

| Excess kurtosis | Automatic reading sentence |
|---|---|
| Above 1 | "Fat tails", with the number of extreme days observed and expected |
| Between 0 and 1 | Tails slightly fatter than the normal distribution |
| 0 or less | No more extreme days than the normal distribution predicts |

### Days beyond 3 standard deviations

`Share of extreme days = share of days where |return − mean| > 3 × standard deviation`

Under the normal distribution, this share is `2 × (1 − Φ(3)) = 0.27%`, about one day in 370. The "Days beyond 3 standard deviations" card compares the observed share with this theoretical figure.

### Example

Over 1,000 days, the normal distribution predicts 2 to 3 extreme days. If you observe 12 (1.20%), there are about 4.4 times more than predicted: the automatic reading says so ("×4.4").

### Why it matters

Financial markets almost always have a positive kurtosis. Volatility and the normal VaR describe ordinary days well, but underestimate crashes: at 99%, prefer the historical VaR, the Cornish-Fisher VaR and the CVaR.

### Limits

Like skewness, kurtosis is dominated by a few days. A short history without a crisis can show a low kurtosis that guarantees nothing.

## The Jarque-Bera test
<!-- fiche: analyse-jarque-bera | questions: what is the jarque bera test ; normality rejected what does it mean ; jarque bera p-value ; how do i read p < 0.001 ; do my returns follow a normal distribution ; normality test ; why is normality always rejected | mots: Jarque-Bera, normality test, p-value, normal distribution, chi-squared, normality rejected, JB statistic, hypothesis | aller: Risque | chiffres: asymetrie, kurtosis -->

The Jarque-Bera test checks whether your daily returns can reasonably follow a normal distribution.

### The formula

```
JB = n / 6 × (S² + K² / 4)
p-value = exp(−JB / 2)
```

with n the number of days, S the skewness and K the excess kurtosis. Under the normality hypothesis, JB follows a chi-squared distribution with 2 degrees of freedom, whose exceedance probability is exactly `exp(−JB/2)`.

### Reading

In the "Shape of the distribution" panel of the [[Risk]] page, the "Jarque-Bera test" card shows the p-value ("p < 0.001" when it is tiny) and how to read it:

- **p < 0.05**: "Normality rejected". VaRs based on the normal distribution should be treated with caution.
- **p ≥ 0.05**: "Normality not rejected". This does not prove the distribution is normal: the data simply do not allow it to be ruled out.

### Examples

- 1,000 days, S = −0.5, K = 3: `JB = 1,000 / 6 × (0.25 + 2.25) = 416.7`; p-value almost zero, displayed "< 0.001": normality rejected.
- 250 days, S = −0.1, K = 0.3: `JB = 250 / 6 × (0.01 + 0.0225) = 1.35`; `p = exp(−0.677) = 0.508`: normality not rejected.

### Why normality is almost always rejected

With many days, the slightest departure in skewness or kurtosis becomes significant. On several years of market data, rejection is the rule: this is precisely why the software offers the historical VaR and the Cornish-Fisher VaR.

### Limit

With fewer than four returns, the test is not calculated (p-value set to 1).

## What does the Diversification page contain?
<!-- fiche: analyse-onglet-expositions | questions: what does the diversification page contain ; how do i read the diversification page ; is my portfolio well diversified ; what do the green orange red dots mean ; what does different bets mean ; how much should i invest to be better diversified ; where should i invest my next deposit ; how do i read a ruler ; against the world market | mots: diversification, benchmarks, comfort zone, different bets, next deposit, countries, sectors, currencies, concentration, rates, correlations | aller: Diversification -->

The [[Diversification]] page answers three questions: where does each euro go, is it well spread, and what should you do with the next deposit?

### 1. In two figures

"12 holdings, 8 different bets": holdings that rise and fall together only count as one bet. Beside it, what is going well. The dots say whether each benchmark is in the comfort zone.

At the top right, choose a profile: Cautious, Balanced or Dynamic. It widens or narrows the comfort zones, without changing any calculation.

### 2. [[Where each euro goes]]

The world map, then countries, sectors, currencies, asset classes and securities. Each ETF is split according to the index it tracks.

### 3. [[Your benchmarks]]

One ruler per question, when it applies to your portfolio: top country, top sector, largest company, crypto-assets, foreign currencies, holdings that move together, sensitivity to interest rates. The light band is the comfort zone, the mark is the world market, the dot is your portfolio. Open a row to know **where the figure comes from**, what it could cost, and **how much it would take** to get back into the zone: with new money invested elsewhere, or by moving a sum.

### 4. [[Your next deposit]]

Enter an amount: the app splits it between the regions furthest behind the world market, three at most, and reminds you of the holding you already have there. Nothing to sell. If you are aiming for another split, set your own targets on the [[Target allocation]] page.

### 5. [[Going further]]

- [[Against the world market]]: your regions and sectors next to those of the index, the gaps by country, the share of risk of each region;
- [[Currencies and rates]]: real currency exposure, sensitivity of your bonds to interest rates;
- [[Largest holdings]]: concentration, 5/10/40 rule;
- [[Correlations]]: what moves with what.

## Are the findings of the Diversification page advice?
<!-- fiche: analyse-diagnostic | questions: is the diagnosis investment advice ; should i follow the suggestions ; how are the findings produced ; why does the software tell me to diversify ; to fix does that mean i have to sell ; are the suggestions personalised ; what is the diagnosis based on | mots: diagnosis, finding, suggestions, investment advice, rules, thresholds, educational, recommendation, disclaimer | aller: Diversification -->

**No.** The app describes and gives figures; it does not say which security to buy or sell.

### How the findings are produced

Fixed rules, written in advance, compare the figures of the portfolio with a comfort zone: weight of a country and of a sector (against the world market), share outside the euro, weight of a company, sensitivity to interest rates, correlations. Depending on the gap, the finding is green, orange or red. It says where the figure comes from, what a shock would cost, and the sum that would bring you back into the zone. The limits of each profile are in the next entry.

### What the app does not know

- your situation: wealth outside this portfolio, income, horizon, objectives, taxes;
- your reasons: a gap may be a deliberate choice;
- the future: correlations and compositions come from the past and from index factsheets.

### How to use it

Read each finding as a question: "is this gap intended?". If so, there is nothing to do. If not, the simplest way is to steer your next deposits: nothing is sold, so there are no selling costs and no tax. Before an important decision, consult a qualified professional.

### The PDF report

It repeats these findings with the limits of the **Balanced** profile, whatever the profile chosen on screen.

## The comfort zones: Cautious, Balanced, Dynamic
<!-- fiche: analyse-seuils-profil | questions: what is the comfort zone ; what is the profile choice for ; what are the cautious balanced dynamic limits ; why does a benchmark turn red in cautious profile ; what does changing profile change ; how is the sum to invest elsewhere calculated ; is my profile saved ; why is the united states at 60% in green | mots: profile, Cautious, Balanced, Dynamic, comfort zone, limits, benchmarks, tolerance, new money | aller: Diversification -->

The choice of profile, at the top right of the [[Diversification]] page, sets the width of the comfort zones. It does not change any calculation.

### The comfort zones

| Benchmark | Cautious | Balanced | Dynamic |
|---|---|---|---|
| Top country (share of your stocks) | 25% | 30% | 40% |
| Top sector (share of your stocks) | 25% | 30% | 40% |
| Largest company held directly | 5% | 10% | 12% |
| Crypto-assets | 1% | 2% | 4% |
| Foreign currencies | 50% | 75% | 93% |
| Emerging countries (share of your stocks) | 15% | 22% | 30% |
| Average correlation between holdings | 0.40 | 0.50 | 0.60 |
| Sensitivity of bonds to interest rates | 5 years | 7 years | 9 years |

For crypto-assets, the limits follow the orders of magnitude published by large asset managers: 1 to 2% at BlackRock (December 2024), 0 to 4% depending on the profile at Morgan Stanley (October 2025).

### A country or a sector can weigh as much as it does in the world

The United States already makes up 64% of the world market: holding a world ETF is not a flaw. For a country or a sector, the zone therefore goes at least up to **its world weight, plus a tolerance**: 10, 15 or 25 points for a country, 8, 12 or 20 points for a sector, depending on the profile.

### Three colours

- green, "In the zone";
- orange, "Slightly beyond";
- red, "Well beyond", when the share exceeds a second limit (for example 40, 50 or 60% for a country other than the United States).

### How much it would take to get back into the zone

With `A` the value measured (your stocks, or the whole portfolio), `p` your share and `c` the comfort limit:

`new money invested elsewhere = A × (p / c − 1)`

`or sum to move = A × (p − c)`

> Example: €10,000 of stocks, 60% of them in France, Balanced profile (comfort 30%). You would have to invest `10,000 × (0.60 / 0.30 − 1) = €10,000` elsewhere, or move `10,000 × 0.30 = €3,000`.

### How long the choice lasts

The profile is kept for the session. The PDF report always uses the Balanced profile.

## Countries and sectors: the comparison with the world market
<!-- fiche: analyse-geographie-secteurs | questions: why is france in orange ; how is the gap with the world market calculated ; few defensive sectors what does it mean ; is my portfolio too concentrated in technology ; compare my regions with the index ; share of value and share of risk by region ; gaps by country ; too many french stocks | mots: geography, country, region, sectors, home bias, emerging, defensive sectors, overweight, underweight, MSCI ACWI, gaps | aller: Diversification -->

On the [[Diversification]] page, two of the benchmarks are about your **stocks**: the top country and the top sector. They are compared with a comfort zone and with their weight in the **world market** (MSCI ACWI).

### Reading a benchmark

Open the "Top country" row: it says where the share comes from (for example "mainly from LVMH and Air Liquide"), what a 20% fall of that stock market would cost, and how much you would have to invest elsewhere to get back into the zone.

### The other findings

- **Emerging countries**: their share is compared with a limit that depends on the profile;
- **Defensive sectors**: health care, consumer staples and utilities often cushion falls; a finding appears when they make up less than 12, 8 or 5% of your stocks, depending on the profile.

### Comparing with the index

Under [[Going further]], the [[Against the world market]] view places your regions and sectors next to those of the index chosen in the settings (or of the MSCI ACWI if that index has no stocks). Below, folded: the gaps by country, in points, and the share of risk of each region. A region that brings more risk than value is more volatile than the others, or more closely tied to the rest.

### Example

MSCI World ETF €60,000, LVMH €15,000, TotalEnergies €10,000, Airbus €8,000, Sanofi €7,000. Looking through the ETF, France makes up 41% of the stocks, against 2% of the world market. With the Balanced profile, the comfort zone stops at 30%: "Slightly beyond". Getting back to 30% would take about €37,000 invested elsewhere, or €11,000 to move.

### Limit

The weights of countries and sectors in ETFs and in the world market are approximations (see the entry about the world map).

## Real currency exposure
<!-- fiche: analyse-devises-exposition | questions: why am i exposed to the dollar when my etf is in euros ; how is currency exposure calculated ; currency risk of my portfolio ; eur hedged etf ; how much would a fall in the dollar cost me ; is gold in dollars ; share outside the euro | mots: currencies, currency risk, dollar exposure, EUR Hedged, currency hedging, share outside the euro, USD, gold, real currency | aller: Diversification -->

An MSCI World ETF quoted in euros is still exposed to the **dollar**, the yen, the pound and so on: it holds stocks whose value is set in those currencies. The [[Diversification]] page measures this real exposure, in the "Foreign currencies" benchmark and in the [[Currencies and rates]] view.

### The calculation

Each piece of a stock ETF gets the currency of its country; a stock held directly keeps its trading currency; a fund whose name mentions hedging ("Hedged", "couvert") is counted in euros; bonds are in euros for a euro area index, in dollars otherwise; gold is counted separately.

`Share outside the euro = sum of the weights of all currencies except the euro and gold`

### Example

MSCI World ETF €60,000 and €40,000 of French stocks. Dollar: `60% × 72.94% = 43.8%`; yen 3.5%; pound 2.0%; Canadian dollar 2.0%; and so on. Share outside the euro: **55%**, in the comfort zone of the Balanced (75%) and Dynamic (93%) profiles, slightly beyond for a Cautious profile (50%). If the dollar lost 10%, the portfolio would lose about `43.8% × 10% ≈ 4%`.

### Reading it

Currency risk is not only negative: the dollar often rises in a crisis, which cushions falls. Units hedged in euros ("EUR Hedged") remove it, at a cost.

### Limits

The currency of a country is an approximation: an American company earns part of its revenue in other currencies. Hedging is only recognised when it is in the name of the fund.

## Duration and interest-rate sensitivity
<!-- fiche: analyse-duration | questions: what is duration ; if rates rise by 1 point how much do i lose ; sensitivity of my bonds to rates ; why no bonds in rates ; average duration of my portfolio ; interest rate risk ; my bonds fell because of rates | mots: duration, sensitivity, interest rates, bonds, rate risk, rate rise, bond portion, estimated loss | aller: Diversification -->

### Duration

It is the weighted average life of a bond's cash flows, in years. It measures **sensitivity to rates**: the longer it is, the more the price falls when rates rise (and rises when they fall).

The software reads the duration of each bond fund from its descriptive record, then calculates:

```
Average duration = Σ (duration × value) / Σ value, over the bond holdings whose duration is known
Loss if rates rise by 1 point ≈ Σ (duration × value) × 1%
```

### Example

€100,000 portfolio; bonds A: €30,000, duration 4 years; bonds B: €10,000, duration 8 years.

- average duration: `(4 × 30,000 + 8 × 10,000) / 40,000 = 5.0 years`;
- estimated loss: `(4 × 30,000 + 8 × 10,000) × 1% = €2,000`, i.e. **−2.0%** of the portfolio.

### Where to see it

[[Diversification]] page: the "Interest-rate sensitivity" benchmark, then [[Going further]], [[Currencies and rates]] view (average sensitivity, and effect of a one-point rise in rates, in euros). With no bonds, the benchmark is not shown.

### The finding

The comfort zone depends on the profile: 5 years (Cautious), 7 years (Balanced) or 9 years (Dynamic); "well beyond" from 8, 10 or 13 years. In the example (5.0 years), the benchmark is green for all profiles.

### Limits

- First-order approximation: `price change ≈ − duration × change in rates`, valid for small changes.
- A bond whose duration is not known is excluded from the average and the estimated loss.
- After a rise in rates, bonds then offer a higher yield, which gradually offsets the loss.

## Concentration, effective number of holdings and the 5/10/40 rule
<!-- fiche: analyse-concentration | questions: what is the 5 10 40 rule ; is my portfolio too concentrated ; effective number of holdings ; equivalent to 3 equal-weight holdings what does it mean ; ucits 40% limit ; a single share represents too much ; likely duplicates etf and directly held share ; held directly and via your etf | mots: concentration, 5/10/40 rule, UCITS, effective number, Herfindahl, largest holdings, duplicates, specific risk | aller: Diversification -->

### The effective number of holdings

`Effective number = 1 / Σ weight²` (inverse of the Herfindahl index)

It tells you how many **equal-weight** holdings your portfolio is equivalent to. Example: four holdings of 40%, 30%, 20% and 10%: `1 / (0.16 + 0.09 + 0.04 + 0.01) = 3.33`, displayed as "equivalent to 3 equal-weight positions".

### Where to see it

[[Diversification]] page: the "Largest company" benchmark, then [[Going further]], [[Largest holdings]] view. Four cards: the number of holdings (and how many equal-weight holdings it amounts to), the 5 and the 10 largest holdings, the stocks above 5%. Below, the table of the fifteen largest holdings, with the cumulative weight.

### The 5/10/40 rule

A rule for European retail funds (UCITS): no holding exceeds 10%, and the holdings above 5% do not total more than 40%. The app uses it as a point of comparison, for **directly held stocks** only: a diversified ETF is not a concentration.

- Stocks above 5% total more than 40%: orange finding (red above 60%).
- The largest stock exceeds the comfort zone of the profile (5, 10 or 12%): the finding gives the effect of a 30% fall of the stock, and the sum that would bring you back into the zone.

Example: LVMH 15%, TotalEnergies 10%, Airbus 8%, Sanofi 7% total **exactly 40%**: no finding (it must be more than 40%). However, LVMH at 15% is "Slightly beyond" with the Balanced profile; a 30% fall of the stock would cost `15% × 30% ≈ 4%` of the portfolio.

### Likely duplicates

A directly held share may also be in an ETF that you hold: your exposure to that company is then greater than its line alone. The software flags it (orange finding "held directly, and probably also in your ETF") when:

- the ETF tracks the MSCI World, the ACWI or the EAFE and the share's country is part of the index, unless the security's record indicates it belongs to no major index;
- the ETF tracks the MSCI Europe and the share is European, British or Swiss, with the same reservation;
- the ETF tracks the S&P 500 or the US market and the share is American, unless the security's record lists indices without mentioning the S&P 500;
- or the security's record explicitly mentions the ETF's index.

This is a **probability**: the software does not read the fund's actual holdings.

## Reading the correlation matrix
<!-- fiche: analyse-matrice-correlation | questions: how do i read the correlation matrix ; what do the red and blue cells mean ; why is half the table empty ; correlation between my securities ; most correlated pairs ; holdings that diversify best ; view by asset class or by security ; why are the securities not in order | mots: correlation, correlation matrix, heatmap, pairs, diversifiers, blocks, hierarchical clustering, co-movement | aller: Diversification -->

The matrix is on the [[Diversification]] page, under [[Going further]], [[Correlations]] view.

### Correlation

It measures, between −1 and +1, how far the daily returns of two securities move together:

| Value | Reading | Qualifier displayed |
|---|---|---|
| 0.8 to 1 | Almost always rise and fall together | very strong |
| 0.6 to 0.8 | Often move together | strong |
| 0.3 to 0.6 | Partial link | moderate |
| Less than 0.3 | Little link | weak |
| Negative | When one rises, the other tends to fall | (same scale, in absolute value) |

It is calculated on the euro prices of the holdings still held, over the days when all have a return. The note under the chart gives this number of days.

### Reading the map

- **Colours**: red = move together; white = no link; blue = opposite directions.
- **Half of the table**: only the lower triangle is displayed, without the diagonal (always 1); the other half would repeat the same information.
- **Order**: securities are arranged in blocks that move together (hierarchical clustering, distance = 1 − correlation). Blocks appear as red squares.
- **Values**: written in the cells up to 13 securities; beyond that, hover over a cell to read the two names, the value and its qualifier.

### Changing view

The [[Show]] selector offers [[By security]], [[By asset class]], [[By region]] and [[By sector]] (group views only appear if the portfolio has several groups). A group view shows the correlation between the returns of the sub-portfolios, each holding weighted by its weight; groups follow the classification of the holdings, without ETF look-through. Beyond 20 securities, a group view opens by default.

### Below the matrix

- **The most closely linked pairs**: the five pairs of securities that follow each other most.
- **The holdings that diversify best**: the five holdings least correlated with the **rest** of the portfolio (the portfolio without them).

### Limit

Correlations are historical: they are not guaranteed in the future and often rise during crises.

## Average correlation, in normal times and on sharp-decline days
<!-- fiche: analyse-correlation-moyenne | questions: what is the weighted average correlation ; is a high average correlation bad ; correlation on sharp-decline days ; why does correlation rise in a crisis ; the card shows a dash for sharp-decline days ; correlation in a crisis ; does my diversification protect me in a crash | mots: average correlation, weighted correlation, crisis, sharp-decline days, worst 10% of days, contagion, diversification, crash | aller: Diversification -->

### The weighted average correlation

```
Average correlation = Σ_{i≠j} wᵢ × wⱼ × ρᵢⱼ / Σ_{i≠j} wᵢ × wⱼ
```

where `w` are the holdings' weights and `ρ` their correlations. It is the "typical" correlation between two euros invested in two different holdings: large holdings count for more.

**Example**: three holdings of 50%, 30% and 20%; correlations 0.8 (A-B), 0.2 (A-C), 0.3 (B-C).
`(0.15 × 0.8 + 0.10 × 0.2 + 0.06 × 0.3) / (0.15 + 0.10 + 0.06) = 0.158 / 0.31 = 0.51`.

**Comfort zone**: up to 0.40, 0.50 or 0.60 depending on the profile; "well beyond" from 0.55, 0.65 or 0.75: the portfolio behaves almost like a single investment.

### Sharp-decline days

The software reconstructs the portfolio's daily return **with its current weights**, keeps its worst 10% of days, and recalculates the weighted average correlation on those days alone.

- "On sharp-decline days" card, [[Correlations]] view of the [[Diversification]] page.
- At least 30 sharp-decline days are needed, i.e. about 300 days of common history: otherwise the card shows a dash.
- If it exceeds the average correlation by more than 0.15, an orange finding says so: the spread protects a little less during crises.

### Why correlation rises in a crisis

In a crash, investors sell a bit of everything at the same time: assets that are usually independent fall together. Diversification that looks good in normal times can then evaporate. The [[Advanced analysis]] page, [[Crises and shocks]] view, replays 2008 and 2020 on your portfolio.

### Limit

Current weights are applied to the whole history: it is the behaviour of **today's** portfolio in past crises, not that of your real portfolio at the time.

## The diversification ratio
<!-- fiche: analyse-ratio-diversification | questions: what is the diversification ratio ; diversification ratio of 1 what does it mean ; how is the diversification ratio calculated ; what is a good diversification ratio ; is my portfolio really diversified ; diversification ratio choueifaty | mots: diversification ratio, weighted volatility, portfolio volatility, risk reduction, correlation | aller: Diversification -->

### The formula

`Diversification ratio = Σ wᵢ × σᵢ / σₚ`

- `Σ wᵢ × σᵢ`: the weighted average of the holdings' volatilities, i.e. the volatility the portfolio would have if all holdings moved exactly together;
- `σₚ`: the portfolio's real volatility, which takes correlations into account.

Both are calculated on daily returns in euros, with current weights.

### Intuition

The ratio measures **how far risk offsets itself** between holdings. It equals 1 when there is no diversification (perfectly correlated holdings) and increases as holdings offset each other.

### Example

Two holdings of 50%, each with volatility 20%:

| Correlation | Portfolio volatility | Ratio |
|---|---|---|
| 1 | 20.00% | 1.00 |
| 0.5 | 17.32% | 1.15 |
| 0 | 14.14% | 1.41 |

With a correlation of 0.5: `σₚ = √(0.25 × 0.04 + 0.25 × 0.04 + 2 × 0.25 × 0.5 × 0.04) = √0.03 = 17.32%`, and `20 / 17.32 = 1.15`.

### Where to see it

[[Diversification]] page, [[Going further]], [[Correlations]] view: the "Diversification ratio" card (1 = no diversification).

### Limits

- The ratio has no alert threshold in the diagnosis: it is read by comparison, from one version of the portfolio to another.
- It depends on past correlations.
- Adding a very low-risk holding (money market) changes it little: it measures the offsetting between holdings, not the level of risk.

## Blocks of correlated securities (independent blocks)
<!-- fiche: analyse-blocs-correles | questions: what are independent blocks ; a single bet what does it mean ; blocks of securities correlated above 0.7 ; my 10 holdings are only worth one bet ; how are the blocks formed ; why are my tech stocks in the same block ; number of blocks for my holdings | mots: correlated blocks, independent blocks, bets, hierarchical clustering, clustering, grouping, correlation 0.7, apparent diversification | aller: Diversification -->

Ten holdings that rise and fall together are worth only **one bet**. Blocks measure this real diversification.

### How blocks are formed

1. Distance between two securities = `1 − correlation`.
2. Hierarchical clustering by average linkage: the closest securities are grouped, then the groups with each other.
3. Grouping stops at a distance of 0.3: a block gathers securities whose average correlation exceeds about **0.7**.

A security that resembles no other forms a block on its own.

### Where to see it

- At the top of the [[Diversification]] page: "8 holdings, 5 different bets".
- [[Correlations]] view under [[Going further]]: the "Different bets" card (isolated securities included). Blocks also appear there as red squares in the matrix.

### Example

An 8-holding portfolio shows "5 different bets". Three semiconductor stocks, with an average correlation of 0.78 and a weight of 28%, form a block. The finding says: "3 holdings move almost together and weigh 28%".

### The findings

The two largest blocks are examined: no finding below 20% of the portfolio, orange from 20%, red from 45%. Grouping these holdings would make them easier to follow without changing the risk; another region or another asset class would reduce it.

### Limits

The 0.7 threshold is a convention. Blocks rest on past correlations and may change from one period to another.

## The Target allocation page: where to invest the next contribution
<!-- fiche: analyse-allocation-cible | questions: how should I split my next contribution ; target allocation ; set my 70 30 targets ; rebalance without selling ; how much to put on each etf ; is my portfolio in line with my target ; where to invest 500 euros this month | mots: target allocation, target, allocation, rebalancing, contribution, buckets, World equities, without selling -->

The [[Target allocation]] page compares your allocation with **your targets** and works out where to invest the next contribution.

### The buckets

Each holding is placed in a bucket, as it is held: World equities (an MSCI World or ACWI ETF), North American equities, European equities, Asia-Pacific equities, Emerging-market equities, Other equities, Bonds, Money market, Gold and commodities.

### Setting your targets

The table starts by proposing your current allocation, rounded to 5 points. Edit the **Target** column: the total must be 100%. Click [[Save these targets]]: they are kept with the portfolio (encrypted in your space if you are signed in, for the session otherwise).

### The next contribution

Enter the [[Amount of the next contribution (€)]]. The buckets **behind** their target receive the money, in proportion to their shortfall; if the contribution covers all shortfalls, the rest follows the target. Nothing is sold: no selling costs, no tax on a capital gain.

> Example: €10,000 of which €7,000 in World equities, target 60% World, 20% emerging, 20% bonds. With €2,000 more (€12,000 in total), the shortfalls are €200 (World), €1,400 (emerging) and €1,400 (bonds): the €2,000 is split pro rata, €133, €933 and €933.

For each bucket, the app reminds you of the largest holding you already have in it. A note gives the gap to the target before and after this contribution, and the sum you would have to pay in to reach it **exactly** without selling anything.

Below your targets, one bar per bucket compares your share (in colour) and your target (the mark); hover over it to read the gap in euros.

## The "What if I bought…" simulator
<!-- fiche: analyse-simulateur | questions: test a purchase before making it ; what if I bought ; simulate a purchase ; effect of a new etf on my portfolio ; does this purchase diversify ; purchase simulation ; what happens if I add a share | mots: simulator, simulation, hypothetical purchase, what if, test, before buying, effect, diversification -->

At the bottom of the [[Target allocation]] page, the simulator shows the effect of a purchase **before** you place the order. Nothing is saved.

### How to use it

1. Choose a security you already hold, or **Other security (Yahoo Finance ticker)…** then type its ticker (CW8.PA, AAPL, PAEJ.PA…).
2. Enter the **Amount (€)**, then click [[Simulate]].

The purchase is hypothetical, at the last known price, on the portfolio's last date. For a security already held, the result is instant; a new security requires downloading its prices.

### What is compared

| Row | Before / after |
|---|---|
| Value of the securities | Rises by the amount |
| Allocation volatility (3 years) | Volatility the allocation would have had over the last three years |
| Largest holding, top country, top sector | Concentration, on a look-through basis |
| Alerts and points to watch | Number of findings of the diagnosis (profile of the Diversification page) |

The **Change** column gives the difference between before and after. The **new** findings and those **solved by this purchase** are listed below.

### Why an "allocation" volatility?

The purchase has no history: the portfolio's past volatility would hardly move. So the volatility of the new allocation is calculated (today's weights × covariances of the securities over 3 years). A new security needs the Internet for its prices.

## The News page: articles about your companies
<!-- fiche: analyse-actualites | questions: where can I see news about my shares ; articles about the companies in my portfolio ; news of my securities ; like tradingview ; next results date ; when is the next dividend ; why did my share jump today ; company profile ; the news does not show | mots: news, articles, press, feed, company profile, calendar, results, dividend, Yahoo Finance, Google News | aller: Actualités -->

The [[News]] page gathers what is happening in the companies you hold or follow.

### From top to bottom

1. **Four figures**: the number of articles in the last 7 days, the largest move of the last session, the next known results and the next known dividend.
2. **News feed**: the articles, most recent first, grouped by day. Filter by company or by a word in the title; a click opens the article on the publisher's site. If a holding has moved a lot, a note gives the effect in euros for you.
3. **On the right**: the **watchlist** (hover over a row to read the effect in euros), the **price alerts**, the **calendar** of results and dividends.
4. **Company profile**: business, market capitalisation, P/E, dividend yield, one-year change, your weight and your gain.

### Sources

Yahoo Finance and, if the box is ticked, Google News (free public feed, in French or English). Only the **title, source, date and link** are shown: the text stays on the publisher's site. No automatic summary is produced.

### When is the feed downloaded?

Only when you click [[Update the news]] (Internet required). The last feed is kept on the computer: it can be read again without the Internet, with the date of the update.

### Limits

Yahoo Finance articles are often in English, and not all results dates are known. The move shown is that of the last session, in euros (currency effect included for a foreign security).

## The watchlist and price alerts
<!-- fiche: analyse-surveillance | questions: follow a share I do not own ; add a company to watch ; watchlist ; remove a holding from the news ; be warned when a share falls below a price ; create a price alert ; why are my etfs not in the news ; alert when a share falls 5 % | mots: watchlist, follow, alert, price alert, threshold, warn, hide, show again | aller: Actualités -->

### The list

Your holdings are added **automatically**. ETFs and funds, which have little news of their own, are unticked at first. The securities that moved the most during the day are at the top.

Click [[Edit the list]] to:

- **add a company** you do not own (name, code or ISIN): it is marked "followed";
- **untick a company** whose news you no longer want to see. A holding stays in the portfolio; a followed company leaves the list, with its alerts.

The list is kept with the portfolio: encrypted if you are signed in to your account, for the session otherwise.

### Alerts

Click [[Add an alert]], then choose the company, the condition and the threshold:

| Condition | Threshold |
|---|---|
| Price above / below | A price, in the trading currency (won for Samsung, dollars for Apple) |
| Daily fall / rise of at least | A percentage, for example 5 |

Alerts are checked **each time the app opens** (Internet required); an alert that is reached is shown at the top of the Overview. Nothing is sent: no e-mail, no notification.

## Viewing the transaction history (Transactions page)
<!-- fiche: analyse-transactions | questions: where do i see all my transactions ; filter transactions by security ; show only dividends ; export my transactions to csv ; why is the price in euros in the history ; price in currency column ; how many transactions in my portfolio ; history of purchases and sales | mots: transactions, history, filter, CSV export, purchases, sales, dividends, viewing, price in currency | aller: Transactions | chiffres: nb_operations -->

The [[Transactions]] page is the journal of your transactions, most recent first, grouped by month. The total to the right of each month is what you received minus what you paid.

### Filtering and searching

- **By type**: all, purchases, sales, dividends, cash, account fees; the number of transactions is beside each.
- **By year**, in the list.
- **By word**: a name, a code or an amount.

One line sums up what is shown: number of purchases and total paid, sales and total received, dividends.

### Reading a row

The date, the security, the detail (quantity × price, fees) and the amount: in green what came into your account, uncoloured what went out. For a security in another currency, the original price and the exchange rate of the day are shown.

### Exporting

The download arrow saves the transactions shown ([[Download these transactions (CSV)]]). For the complete file of the portfolio, in the app's format, use [[Export]] then [[My transactions (CSV)]].

### Changing a transaction

The [[Edit transactions]] button, at the top right, lets you delete or correct any transaction. Its checks and how to undo are described in the import chapter.

