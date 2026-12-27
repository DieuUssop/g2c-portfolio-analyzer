# Advanced analysis: crises, shocks and PEA
<!-- chapitre: conseil | ordre: 7 -->

The **Advanced analysis** page brings together six analyses, to choose at the top of the page. This chapter describes the [[Crises and shocks]] and [[PEA eligibility]] views; the next chapter describes those that explain where the performance and the risk come from.

## What does the Advanced analysis page contain?
<!-- fiche: conseil-presentation | questions: what does the advanced analysis page contain ; where are the stress tests ; where did wealth advisory go ; where did asset management go ; where did the taxation page go ; what is the advanced analysis for ; where do i see where the performance comes from ; where is the client profile ; i cannot see the advanced analysis | mots: advanced analysis, wealth advisory, asset management, stress tests, crises, attribution, risk budget, strategies, PEA | aller: Analyses avancées -->

| View | The question it answers |
|---|---|
| [[Crises and shocks]] | What would my portfolio lose if 2008 or 2020 happened again, or if the dollar fell? |
| [[Classes and sectors]] | Which part of my portfolio earned me money? |
| [[Sources of return]] | Does my gap with the index come from the regions or from the securities chosen? |
| [[Sources of risk]] | Which holdings make the portfolio move? |
| [[Compare strategies]] | Rebalance or let it run? Invest all at once or gradually? |
| [[PEA eligibility]] | Which securities could be held in a PEA? |

The page only appears when all pages are shown (Expert mode). It analyses the open portfolio, with the benchmark index and the risk-free rate chosen in [[Settings]]. The main results are also in the PDF report.

### What it does not do

- It does not calculate any tax: it depends on your situation.
- It contains no client questionnaire and no regulatory risk profile.
- It is an educational tool, not investment advice.

## What share of my portfolio can go into a PEA?
<!-- fiche: conseil-eligibilite-pea | questions: are my securities eligible for a pea ; why isnt apple eligible for a pea ; pea eligible share ; can a world etf go into a pea ; why is my bond etf not eligible ; are uk shares eligible for a pea ; what can i put in my pea ; pea ceiling | mots: PEA eligibility, eligible, EU, EEA, European shares, eligible ETFs, CW8, ESE, synthetic replication, ineligible | aller: Analyses avancées/Éligibilité au PEA | chiffres: valeur_actuelle, montant_investi -->

[[Advanced analysis]] page, [[PEA eligibility]] view: a bar gives the share of your securities that could be held in a PEA (French equity savings plan); two lists show the eligible securities and those to keep elsewhere.

### The app's rule

A holding is considered eligible if:

- it is a **stock** of a company whose country is in the **European Union or the European Economic Area** (Norway, Iceland and Liechtenstein included); or
- it is a **European ETF**, or an ETF with "PEA" in its name, or one of the ETFs known to be eligible thanks to their synthetic replication (for example CW8.PA, Amundi MSCI World, or ESE.PA, BNP Paribas Easy S&P 500).

```
eligible share = value of eligible holdings / total portfolio value
```

### What is not eligible

- American, British (since Brexit), Swiss or Japanese stocks;
- bond funds and gold (the PEA is reserved for equities);
- ETFs on an index outside Europe without "PEA" in their name;
- securities whose country is not known.

### Example

Portfolio of €100,000: €40,000 of French and German stocks, €30,000 of CW8.PA, €20,000 of American stocks, €10,000 of bond ETF. Eligible share = (40,000 + 30,000) / 100,000 = **70%**.

### Limits

It is a general rule, not a guarantee: check the eligibility of an ETF in its documentation or with your broker. If you have invested more than €150,000, a note recalls the PEA deposit ceiling.

## Historical stress tests: what would my portfolio lose in a crisis?
<!-- fiche: conseil-stress-historiques | questions: what would my portfolio lose in a crash ; what are stress tests ; how much would I have lost in 2008 ; which crises are replayed ; dates of the crises in the stress tests ; the worst historical scenario ; replay covid on my portfolio ; why does the stress test take a while | mots: stress test, crisis, crash, 2008, Covid, European debt, 2022, August 2024, historical scenario, maximum loss | aller: Analyses avancées/Crises et chocs | chiffres: valeur_actuelle, max_drawdown -->

[[Advanced analysis]] page, [[Crises and shocks]] view: the app applies to **each holding in your current portfolio** the change it actually suffered during a past crisis, from the market peak to the market trough.

### The five crises replayed

| Crisis | From (peak) | To (trough) |
|---|---|---|
| Financial crisis (2008-2009) | 01/09/2008 | 09/03/2009 |
| European debt crisis (2011) | 01/07/2011 | 22/09/2011 |
| Covid crash (2020) | 19/02/2020 | 23/03/2020 |
| Inflation and rate hikes (2022) | 03/01/2022 | 12/10/2022 |
| August 2024 mini-crash | 16/07/2024 | 05/08/2024 |

Dates are in DD/MM/YYYY format.

### The formula

```
change of a holding = price at end date / price at start date − 1
portfolio change    = Σ current weight of the holding × change of the holding
loss in euros       = portfolio change × current value
```

The price used at each date is the last known price at that date.

### Example

50% in a holding that lost 45%, 30% in a holding that lost 40% and 20% in a bond fund that gained 5%: change = −22.5% − 12% + 1% = **−33.5%**, i.e. −€33,500 on €100,000.

### What is displayed

- three cards: the worst crisis replayed, the corresponding loss in euros, and the portfolio's beta;
- [[Past crises replayed on your portfolio]]: one bar per crisis, with its dates, the change and the amount in euros;
- folded below, [[Holding by holding]]: for the crisis chosen, the change of each security and what it is based on (its own price, or an index).

### First display

Prices since 2008 have to be downloaded: the message "Replaying past crises (history since 2008)..." is shown while the calculation runs. The prices are then kept in a separate cache file. Without Internet on the first display, the message "Stress tests unavailable" may appear.

### Interpretation

"At the worst point of 2008, this portfolio would have lost 33.5%, or €33,500" says more than a volatility figure does. The weights are those of **today**: the test applies to the current composition, not to the portfolio you held at the time.

## A security not listed at the time: how does the stress test estimate it?
<!-- fiche: conseil-stress-proxy | questions: my ETF didnt exist in 2008 so how is the stress test calculated ; what does share estimated with an index mean ; why does the source say GSPC index ; which index replaces a recent security ; how are bonds treated in the stress tests ; is the stress test reliable if my securities are recent ; stress test proxy | mots: proxy, approximation, regional index, S&P 500, Euro Stoxx 50, bond fund, estimated share, recent security, missing history | aller: Analyses avancées/Crises et chocs -->

Many securities did not exist during the older crises. The software then replaces the security's change with that of a **representative index or fund** (a "proxy").

### When is a security replaced?

When it has no price history, or when its first known price is more than 7 days after the start of the crisis.

### Which substitute?

**For a bond or gold** (an asset class other than "Equities"), a fund of the same category, listed since 2007 at the latest:

| Category | Fund used |
|---|---|
| Government bonds | IEF |
| Inflation-linked bonds | TIP |
| Corporate bonds | LQD |
| High-yield bonds | HYG |
| Emerging-market bonds | EMB |
| Gold | GLD |

An equity index would be a poor approximation: in 2008, government bonds rose while equities fell.

**For an equity** (or if the category is not recognised), the index of its region:

| Region | Index |
|---|---|
| United States, World (ETF) | ^GSPC (S&P 500) |
| Europe | ^STOXX50E (Euro Stoxx 50) |
| United Kingdom | ^FTSE |
| Switzerland | ^SSMI |
| Japan | ^N225 |
| Asia-Pacific | ^AXJO |
| Canada | ^GSPTSE |
| Emerging markets | EEM |

If the region is unknown, or if the substitute has no price history either, the S&P 500 is used. If no price is available at all, the change of the holding is counted as 0.

### What share is an approximation?

Below the [[Holding by holding]] detail, a sentence gives the share of the portfolio estimated from an index for the crisis chosen:

`estimated share = Σ current weights of the holdings replaced by an index or a fund`

Example: a 30% holding replaced by ^GSPC and a 10% holding replaced by IEF give **40%**. The higher this figure, the more the result is an approximation.

### Limitations

A "world" ETF approximated by the S&P 500 ignores the rest of the world; a small-cap approximated by a large index often underestimates its fall.

## Hypothetical shocks: a fall in equities and in the dollar
<!-- fiche: conseil-chocs-hypothetiques | questions: what happens if the stock market falls 20% ; how is the equity shock calculated ; why use beta in the stress tests ; impact of a fall in the dollar on my portfolio ; my S&P 500 ETF in euros isnt counted in the dollar fall ; hypothetical scenarios stress test ; 35% market drop | mots: hypothetical shock, beta, equity fall, dollar, currency, USD, sensitivity, scenario, 10%, 20%, 35% | aller: Analyses avancées/Crises et chocs | chiffres: beta, valeur_actuelle -->

Beside the crises replayed, a second block applies simple scenarios: a fall in stocks, a fall in the dollar, a rise in interest rates.

### Equities falling by 10%, 20% and 35%

```
portfolio change ≈ beta × shock
```

The **beta** is the one from the fund manager measures, on the Performance page: the portfolio's sensitivity to the index chosen in the settings ([[Benchmark index]]). A beta of 0.85 means the portfolio moves on average by 0.85% when the index moves by 1%.

Example: beta 0.85, shock −20%: change = 0.85 × −20% = **−17%**, i.e. −€17,000 on €100,000.

### The dollar falling by 10%

```
change = −10% × share of the portfolio invested in dollars
```

ETFs are split according to the index they track: a world ETF quoted in euros is invested in dollars for nearly three quarters, and counts for that share. It is the same measure as on the [[Diversification]] page; units hedged in euros ("EUR Hedged") do not count.

Example: €10,000 of an MSCI World ETF, 72.9% of it in dollars: change = −10% × 72.9% = **−7.3%**, i.e. −€730.

### Interpretation

Beta summarises market risk in a single figure. It is convenient but linear: in a crisis, correlations rise and the actual loss may exceed beta × shock. This is why the historical scenarios, which use real changes, complement these shocks.

### Limitations

- beta is estimated over your analysis period;
- the dollar shock ignores the effect on the companies themselves (exporters, etc.);
- a shock to an index says nothing about a shock specific to one sector.

## The interest-rate rise shock and duration
<!-- fiche: conseil-hausse-taux | questions: what happens if interest rates rise by 1% ; what is duration ; why do my bonds fall when rates rise ; the rate rise scenario doesnt appear ; how is the loss on my bond funds calculated ; interest rate sensitivity of my portfolio | mots: rate rise, duration, sensitivity, bonds, interest rates, bond fund, 1 point, interest rate risk | aller: Analyses avancées/Crises et chocs | chiffres: valeur_actuelle -->

The "Rates up 1 point" scenario estimates the loss on the **bond funds** in your portfolio if interest rates rose by 1 percentage point (for example from 3% to 4%).

### Duration

A bond's **duration** (in years) measures its sensitivity to rates: a duration of 7 years means that a 1-point rise in rates lowers its price by about 7%. When rates rise, older bonds, which pay less than new ones, lose value.

### The formula

```
portfolio change = −1% × Σ (weight of the holding × duration of the holding)
```

Holdings with no duration (equities, gold) count as 0. The duration of each fund comes from the software's securities reference data.

### Example

15% of the portfolio in a fund with a duration of 7 years and 5% in a fund with a duration of 3 years:

- change = −1% × (0.15 × 7 + 0.05 × 3) = −1% × 1.2 = **−1.2%**, i.e. −€1,200 on €100,000;
- average bond duration = 1.2 / 0.20 = 6 years.

### When does this scenario appear?

Only if at least one holding has a known duration. A 100% equity portfolio, or bond funds absent from the reference data, will not show it.

### Limitations

- the relationship is linear: for a large shock, convexity makes the actual loss somewhat smaller;
- the effect of a rate rise on **equities** is not taken into account in this scenario (see instead the "Inflation and rate hikes (2022)" crisis among the historical scenarios);
- the durations in the reference data are fixed values, which in reality change over time.

## The limitations of the stress tests
<!-- fiche: conseil-stress-limites | questions: are the stress tests reliable ; why is the loss shown different from what I really lost in 2020 ; are dividends included in the stress tests ; currency effect in past crises ; stress tests unavailable what do I do ; can the worst scenario be worse | mots: limitations, reliability, local currency, excluding dividends, currency, approximation, cache, unavailable | aller: Analyses avancées/Crises et chocs -->

The stress tests give orders of magnitude, not exact figures.

### The simplifications

- **Local currency**: in the historical scenarios, changes are calculated in each security's trading currency. The currency effect for a euro-based investor is ignored: a rise or fall of the dollar during the crisis would have cushioned or worsened the actual loss in euros.
- **Excluding dividends**: prices are not adjusted for dividends. Over a crisis lasting a few months, the difference is small.
- **Current weights**: the test applies to today's composition, not the one you had at the time. It is therefore not what you actually lost.
- **From market peak to market trough**: the dates are those of the market as a whole; a security may have hit its low on a different day.
- **Proxies**: a recent security is replaced by an index or a fund (the share concerned is given below the holding by holding detail).
- **Linear shocks**: beta × shock and duration × rate rise are first-order approximations.

### The worst can be worse

The five crises do not cover every risk: a future crisis may be different (lasting inflation, geopolitical shock, sector crash). The worst scenario displayed is not a limit.

### If the message "Stress tests unavailable" appears

The most frequent cause is the lack of an Internet connection on the first display: the history since 2008 has not yet been downloaded. Reconnect and reopen the page. After that, the cache takes over.
