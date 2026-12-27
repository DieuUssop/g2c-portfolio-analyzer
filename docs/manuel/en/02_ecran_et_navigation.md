# The screen and navigation
<!-- chapitre: ecran | ordre: 2 -->

This chapter describes the screen: the sidebar and its pages, the language and the day or night mode, the choice of portfolio, the analysis settings (benchmark index, risk-free rate), the header and the figures of the Overview, the PDF and Excel exports, refreshing prices, the manual's assistant and how to read the charts.

## How is the screen organised?
<!-- fiche: ecran-organisation | questions: how is the screen laid out ; what is the left bar for ; I'm lost in the software where do I start ; what is the menu on the left ; where are the settings ; the sidebar has disappeared ; description of the interface ; what is in the left column | mots: interface, screen, sidebar, menu, navigation, layout, dashboard -->

On the left, the **sidebar**: your portfolio, the page menu, your account and the settings. On the right, the **page** picked in the menu. One page shows at a time; a click takes you from one to another.

### The sidebar, from top to bottom

1. **The portfolio**: the list of your portfolios and of the samples, then the [[Import a statement]] area (click, or drop a PDF, CSV, Excel file or photo), then [[Add transactions]].
2. **The menu**: [[Overview]], [[Holdings]] and [[Transactions]]; then "Understand" (Performance, Diversification, Risk, News); then "Decide" (Target allocation, Projection, Optimisation, Advanced analysis); then help. The current page is highlighted.
3. **Personal space**: [[Sign in]] or, once signed in, your initials, [[My account]] and [[Sign out]].
4. **[[Settings]]**: pages shown, benchmark index, risk-free rate, file template, details of the file analysed. Next to it, the language and the light or dark mode (sun or moon).
5. **[[Report a problem]]** and the version number.

### At the top of every page

The title, one sentence saying what the page is for, then the portfolio value and your gain. On the right, [[Export]] (PDF report, Excel, your transactions) and a round arrow to refresh prices.

At the bottom right of the screen, the round "?" button asks the manual a question without leaving the page (see the topic on the help bubble).

### On a phone, or if the sidebar is hidden

The double arrow at the top folds the sidebar. On a small screen, a list of pages appears at the top of the content.

### Coming back to the same page

The browser address keeps the page (for example `?page=diversification`): refreshing the window, or bookmarking it, brings you back.

## Switching the software to English (or back to French)
<!-- fiche: ecran-langue | questions: how do I put the software in english ; change the language ; switch to english ; the dashboard is in english how do I put it back in french ; where is the FR EN button ; is there an english version ; can the pdf report be in english ; why do some texts stay in french | mots: language, English, French, translation, FR, EN, bilingual -->

The language button is at the bottom of the sidebar, next to [[Settings]]: it reads **EN** when the screen is in French and **FR** when it is in English. A click changes the language at once, without losing the portfolio or the settings. French is the starting language.

### What changes

- every title, button, tip and comment;
- regions, sectors, asset classes and scenario names;
- the format of numbers and dates: "€1,235", "+12.34%" and "16 Jan 2017" in English; "1 235 €", "+12,34 %" and "16/01/2017" in French.

### What stays in French

- **the PDF report**, whatever the screen language;
- the names of securities and of your portfolios;
- the command-line analysis and the guides in the `docs` folder.

### How long the choice lasts

The language is kept during the session. The next time the app opens, it starts in French again.

## Turning on night mode (dark background)
<!-- fiche: ecran-mode-nuit | questions: how do I turn on dark mode ; dark mode ; the screen is too white it hurts my eyes ; switch to night mode ; go back to light mode ; night mode is not remembered ; why is the pdf white when I'm in night mode ; make the background black | mots: night mode, dark mode, theme, black background, midnight blue, light, display -->

The sun or moon button, at the bottom of the sidebar, switches between dark and light mode. Dark mode is the starting one.

### What changes

The background, cards, fields, menus and chart colours, chosen to stay readable in both cases.

### The choice is remembered in your account

If you are signed in, the mode is saved with your encrypted preferences and restored the next time you sign in. Without an account, it applies to the current session.

### The PDF report stays light

It keeps a white background: it is made to be printed.

## The pages of the app: where to find what
<!-- fiche: ecran-espaces | questions: what are the workspaces ; where do I find taxation ; where is the backtest ; how do I change workspace ; I can't find the risk tab ; what is the difference between analysis advisory and management ; how do I get back to the analysis from my account ; I'm stuck on the add transactions page ; nothing is ticked in the workspace menu | mots: workspace, menu, navigation, tabs, Portfolio analysis, Wealth advisory, Asset management, Manual and help, sections -->

The sidebar menu leads to twelve pages. Click one to show it.

| Page | What it shows |
|---|---|
| [[Overview]] | The value, the actual gain, the key takeaways, where your money is |
| [[Holdings]] | Each security held, its one-year curve, its gain; dividends |
| [[Transactions]] | The log of purchases, sales, dividends and cash movements |
| [[Performance]] | The gain compared with the index and a Livret A, month by month, year by year |
| [[Diversification]] | Where each euro goes (map, countries, sectors, currencies) and how to spread the next ones |
| [[Risk]] | What you could lose on a bad day, based on past prices |
| [[News]] | News about your companies, the watchlist, price alerts |
| [[Target allocation]] | Your allocation goals and the next deposit; the purchase simulator |
| [[Projection]] | What the portfolio could be worth in a few years |
| [[Optimisation]] | The best return for the risk with the same securities (Markowitz) |
| [[Advanced analysis]] | Crises replayed, gain by class and sector, sources of return and risk, strategies compared, PEA eligibility |
| [[Manual and help]] | The "Ask a question" assistant and the table of contents |

### Where did the old pages go?

- "Diversification" is now [[Diversification]]; the world map and the sectors are there;
- "Wealth advisory" and "Asset management" are merged into [[Advanced analysis]];
- the exit tax calculation was removed: it depends on each situation (see the topic on taxes).

### Coming back to a page from "My account" or "Add transactions"

When [[My account]] or [[Add transactions]] is open, no page is highlighted in the menu: clicking any of them closes it.

## Choosing the portfolio to analyse
<!-- fiche: ecran-choisir-portefeuille | questions: how do I change portfolio ; where do I choose my portfolio ; what are the sample portfolios ; I can't see my portfolio in the list ; what does my space in front of the name mean ; the list doesn't change when I pick another portfolio ; how do I go back to the sample after uploading a file ; default portfolio at startup | mots: portfolio, selection, drop-down list, sample, My space, demo, file, portfolio choice -->

Pick the portfolio to analyse in the list at the very top of the sidebar. The app analyses the first one straight away.

### What the list contains

1. **Your portfolios**, if you are signed in, in alphabetical order, with their account type in brackets (for example "Boursorama (PEA)"). As soon as you have two, "All my accounts" brings them together.
2. **The sample portfolios** shipped with the app, whose name starts with "Sample".

### An uploaded file comes first

If a file sits in the [[Import a statement]] area, **that file** is analysed, whatever the list says. To go back to a portfolio in the list, remove the file with the cross next to its name.

### My portfolio is not in the list

- Check that you are signed in: otherwise only the samples are offered.
- An uploaded file that was not saved does not appear in the list. To find it next time, save it to your space with the [[Save]] button that appears under the upload area once the file is read.

### Going further

Renaming, downloading or deleting a portfolio is done on the [[My account]] page.

## Where do I set the analysis settings?
<!-- fiche: ecran-parametres | questions: where are the settings ; how do I change the benchmark index ; I can't find the risk-free rate ; what does the line settings msci world 2.50% mean ; are the settings saved ; why do all the figures change when I change a setting ; analysis settings | mots: settings, options, benchmark index, risk-free rate, VaR, confidence level -->

The settings are at the bottom of the sidebar, in the [[Settings]] menu.

| Setting | Starting value | Used for |
|---|---|---|
| [[Pages shown]] | Expert | Show every page, or only the everyday ones (Essential) |
| [[Benchmark index]] | MSCI World (CW8 ETF, dividends reinvested) | Compare returns, compute beta, alpha and tracking error |
| [[Risk-free rate (% per year)]] | 2.50% | Sharpe and Sortino ratios, Jensen's alpha |

The same menu holds [[Download template]], [[Open the import assistant]] (when a file is uploaded) and the details of what is analysed: file, period, number of transactions, source of prices, exchange rates.

The VaR confidence level (95% at first) is set at the top of the [[Risk]] page, where it is used.

### Effect of a change

Any change runs the analysis again: every page and the PDF report use the new settings. A report prepared with the old ones is no longer offered for download.

### How long settings last

They are kept during the session, even if you change portfolio or page. The next time the app opens, the starting values come back (except the Essential or Expert choice, remembered in your account if you are signed in).

## Choosing the benchmark index: the 14 indices offered
<!-- fiche: ecran-indice-reference | questions: which benchmark index should I choose ; what is the benchmark ; compare my portfolio to the cac 40 ; set the s&p 500 as the reference ; why msci world by default ; list of available indices ; dividends reinvested or excluding dividends what is the difference ; my portfolio is bonds which index should I take ; can another index be added | mots: benchmark index, benchmark, MSCI World, CAC 40, S&P 500, Euro Stoxx 50, ACWI, Nasdaq, bonds, €STR, comparison -->

The benchmark index serves as a point of comparison: the same money placed elsewhere, the year by year comparison, beta, alpha, correlation, tracking error and information ratio. It is chosen at the bottom of the sidebar, under [[Settings]], in the [[Benchmark index]] list. Each entry in the menu shows its family first, then its name (for example "Equities · CAC 40 (price index, excl. dividends)").

### The full list

| Family | Index offered | What it represents |
|---|---|---|
| Equities | MSCI World (CW8 ETF, dividends reinvested) | Large and mid caps of developed countries. **Default choice** |
| Equities | MSCI ACWI, world including emerging markets | Developed and emerging countries, dividends reinvested |
| Equities | S&P 500 (ESE ETF, dividends reinvested) | 500 large US companies |
| Equities | Nasdaq-100 | 100 large non-financial Nasdaq companies, very technology-heavy, dividends reinvested |
| Equities | Stoxx Europe 600 | 600 European companies, dividends reinvested |
| Equities | Euro Stoxx 50 (price index, excl. dividends) | 50 large eurozone companies |
| Equities | CAC 40 (price index, excl. dividends) | 40 large French companies |
| Equities | MSCI Emerging Markets | Emerging-country equities, dividends reinvested |
| Bonds | Euro area government bonds (coupons reinvested) | Debt of eurozone governments |
| Bonds | Euro corporate bonds (excluding coupons) | Corporate debt issued in euros |
| Money market | Money market €STR (interest reinvested) | Overnight investment at the ECB's €STR rate |
| Multi-asset | Conservative mix: 20% world equities / 80% € bonds | Composite index calculated by the software |
| Multi-asset | Balanced mix: 60% world equities / 40% € bonds | Composite index calculated by the software |
| Multi-asset | Growth mix: 80% world equities / 20% € bonds | Composite index calculated by the software |

### How the index is tracked

Most indices are tracked by means of a listed ETF that replicates them. For each one, several codes are provided: the first one whose history is available is used (for example CW8.PA, otherwise IWDA.AS for the MSCI World).

### Dividends reinvested or excluding dividends

An accumulating ETF reinvests dividends: its performance is "including dividends". The Euro Stoxx 50 and the CAC 40 are price indices, **excluding dividends**: they put the index at a disadvantage of about 3% a year against a portfolio that does collect its dividends. Prefer a dividends-reinvested index for a fair comparison.

### Which index should you choose?

Choose the index that most resembles your portfolio: MSCI World for world equities, CAC 40 or Stoxx Europe 600 for French or European equities, a multi-asset index for a portfolio that mixes equities and bonds.

With a bond or money-market index, the Performance page displays a warning: beta, alpha and correlation measure sensitivity to an equity market and then make little sense. Mainly compare returns and volatilities.

### Limitation

The list is fixed: it is not possible to add another index from the screen.

## What are the 20/80, 60/40 and 80/20 multi-asset indices?
<!-- fiche: ecran-indices-mixtes | questions: what is the 60 40 mixed index ; what does composite index mean ; conservative balanced growth mix ; how is the mixed index calculated ; why rebalanced every month ; which index for an equity and bond portfolio ; 60/40 benchmark | mots: multi-asset index, composite, 60/40, 20/80, 80/20, monthly rebalancing, allocation, conservative, balanced, growth -->

The three indices of the "Multi-asset" family do not exist on the stock market: the software **calculates** them from two components.

| Index | World equities | € government bonds | Short label |
|---|---|---|---|
| Conservative mix | 20% | 80% | Mix 20/80 |
| Balanced mix | 60% | 40% | Mix 60/40 |
| Growth mix | 80% | 20% | Mix 80/20 |

### The components

- **World equities**: the MSCI World, tracked by the first available ETF among CW8.PA, IWDA.AS and EUNL.DE;
- **Bonds**: eurozone government bonds, tracked by XGLE.DE (coupons reinvested), otherwise EUNH.DE.

### The calculation

The index starts at 100. Each day, its value follows that of the two components, each in proportion to the units held. At the **close of the last day of each month**, the units are recalculated to return exactly to the target weights (for example 60% and 40%): this is the monthly rebalancing.

Example: a 60/40 index is worth 100 at the start of a month. If equities rise by 10% and bonds do not move, it is worth `60 × 1.10 + 40 = 106`. Equities then weigh `66 / 106 ≈ 62.3%`. At month end, the index returns to 60% equities (63.60) and 40% bonds (42.40).

### Why use them

A portfolio that mixes equities and bonds, compared with the MSCI World alone, always looks less profitable in rising markets and less risky in falling ones. A multi-asset index with the same mix gives a fairer comparison. The three mixes correspond to the conservative, balanced and growth profiles.

### Limitation

The rebalancing is assumed to be free and perfect, with no fees or tax.

## Which risk-free rate should I use?
<!-- fiche: ecran-taux-sans-risque | questions: what is the risk-free rate ; why 2.50% ; where does the risk-free rate come from ; change the risk-free rate ; does the risk-free rate change the sharpe ; should I put the livret A ; ecb rate estr ; is the risk-free rate constant over the whole period | mots: risk-free rate, risk free rate, ECB, deposit facility, €STR, Sharpe, Sortino, alpha, risk-free return -->

The risk-free rate is the return on a euro investment regarded as risk-free. It is set at the bottom of the sidebar, under [[Settings]], in the [[Risk-free rate (% per year)]] field.

### Default value and source

The starting value is **2.50% per year**: the European Central Bank (ECB) deposit facility rate, in force since 16 Sep 2026, as the field's help text recalls. The €STR, the overnight interbank rate, is very close to it.

### What it affects

- the **Sharpe ratio** and the **Sortino ratio**, which measure the return obtained above this rate;
- **Jensen's alpha**;
- the optimisation, the advanced analysis and the PDF report, which use it too.

For daily calculations, the annual rate is converted into a rate per trading day:

`daily rate = (1 + annual rate)^(1/252) − 1`

With 2.50%: `1.025^(1/252) − 1 ≈ 0.0098%` per trading day.

### Setting

The field accepts from 0% to 10%, in steps of 0.25 points (the + and − buttons), or any value typed on the keyboard.

### A limitation to know about

The same rate is applied to the **whole period** analysed, whereas in reality it has varied. Over a long history, the Sharpe ratio is therefore approximate. For a study of an earlier period, you can enter the average rate for that period.

## Setting the VaR confidence level (90, 95 or 99%)
<!-- fiche: ecran-niveau-var | questions: change the var level ; var 95 or 99 which one to choose ; what is the confidence level ; set the var to 99% ; why does the var go up when I switch to 99 ; where do I set the value at risk ; var 90% | mots: VaR, value at risk, confidence level, 95%, 99%, 90%, CVaR, expected shortfall, maximum loss -->

The VaR (Value at Risk) indicates the loss on a bad day. Its confidence level is set **at the top of the [[Risk]] page**, with [[VaR confidence level]]: **90%**, **95%** (at the start) or **99%**. The chosen level is kept for the whole session, even if you change page.

### What the level means

With a 1-day VaR at 95%, the loss exceeds this amount only 5% of days, or about one trading day in twenty. At 99%, it is exceeded only one day in a hundred.

For the historical method, the software takes the quantile of daily returns at the threshold `1 − level`: the 5th percentile at 95%, the 1st percentile at 99%, the 10th percentile at 90%.

### Effect of the setting

The higher the level, the further into the bad days you look: VaR and CVaR **increase**. The setting applies to:

- the "A bad day" (VaR) and "A very bad day" (CVaR) cards;
- the tinted area of the hundred days and the distribution chart;
- the comparison of the four methods, folded below;
- the PDF report.

### Which one to choose?

95% is the most common practice in portfolio management. 99% is that of banking regulation, and is more demanding. Over a short history, the 99% VaR rests on very few days: it is less reliable.

The details of the VaR calculation methods are explained in the chapter on risk.

## The page header and the "Live prices" dot
<!-- fiche: ecran-bandeau | questions: what does cached prices offline mean ; orange badge at the top right ; green dot live prices ; data as of which date ; what does the blue banner at the top show ; why are my prices not up to date ; number of lines in the banner ; what is the date at the top right | mots: banner, header, live prices, cached prices, offline, badge, green dot, orange dot, data date -->

At the top of the [[Overview]], a line tells where prices come from, what the last session brought you and the period analysed.

| Dot | Meaning |
|---|---|
| Green dot, "Live prices (Yahoo Finance)" | The latest prices were downloaded during the analysis |
| Orange dot, "Offline: prices of 08 Oct 2026" | Yahoo Finance did not answer: the app uses the latest prices saved on the computer, at the date shown |

"Last session" gives the gain or loss between the last two known trading days, deposits excluded.

### On the other pages

The header recalls the portfolio value and your gain since the start, in euros and as a share of the money invested.

### If the dot is orange

The figures are still right, but as of the last known prices. Check your Internet connection, then click the round arrow at the top right ([[Refresh prices (Internet required)]]).

### Good to know

Results are kept in memory for one hour. A green dot from forty minutes ago does not guarantee prices of the last minute: the round arrow forces a new download.

## The figures of the Overview
<!-- fiche: ecran-chiffres-cles | questions: what do the figures at the top mean ; what are the cards at the top ; what is the cost of the securities ; what is invested at average cost ; how is the current value calculated ; does total gain include dividends ; what is annualised performance ; what is the question mark on the cards for ; what is the figure under volatility ; max drawdown at the top of the page | mots: key figures, KPI, indicators, cards, current value, total gain, annualised performance, volatility, Sharpe, max drawdown, summary | aller: Vue d'ensemble | chiffres: valeur_actuelle, gain_total, argent_investi, argent_recupere, rendement_reel, tri_annuel, volatilite, max_drawdown -->

The [[Overview]] opens with a large block: the portfolio value and its curve on the left, your gain on the right. Both sides give the same figures when the period is "All".

### On the left: value and period

The curve shows the value day by day; the dotted line is the money still committed (your deposits minus your withdrawals). The 1M, 6M, current year, 1Y, 3Y and All buttons change the period. Under the value, a badge gives what you **earned over that period**, in euros and as a percentage, not counting your deposits. Move the mouse over the curve to read a date.

### On the right: your gain since the start

It is a subtraction: **value today + already taken out − money invested**.

- *already taken out*: what came out (sales and dividends not reinvested);
- *money invested*: the most money you had put in from your own pocket at any time. A sale that is reinvested is therefore not counted twice.

The percentage is the gain divided by the money invested. Below, the return per year (IRR) and where the gain comes from: securities held, securities sold, dividends.

### The tiles at the bottom

| Tile | Content |
|---|---|
| [[Cash balance]] | Deposits − withdrawals − purchases + sales + dividends − fees; the pencil lets you enter the balance from your statement |
| [[Expected dividends]] | Estimate for the next 12 months, from the last 12 |
| [[Volatility]] | Usual size of the swings over a year, and that of the index |
| [[Worst decline]] | Largest fall from a high |

Hover over a small curve to read its value on each date, and over the "?" next to a label for its definition.

### Example

You put in €10,000, sold €2,000 worth and kept the money, and €9,500 of securities remain. Gain = 9,500 + 2,000 − 10,000 = **+€1,500**, or +15% of the money invested.

## First launch: the "Welcome" card
<!-- fiche: ecran-bienvenue | questions: where do I start ; where do I start with the software ; first launch of the software ; what is the welcome card ; how do I analyse my own portfolio ; why do I see a portfolio that is not mine ; how to close the welcome message ; sample portfolio or mine | mots: welcome, first launch, getting started, start, sample, sample portfolio, steps, begin -->

On first launch, a **Welcome to Portfolio Tracker** card appears above a sample portfolio. It gives the three steps to analyse yours:

1. **Import your transactions**: drop your broker statement (PDF, CSV, Excel or photo) in the [[Import a statement]] area of the sidebar. This area pulses gently so you can spot it.
2. **Check the cash balance**: in the "Cash balance" box of the Overview, the pencil lets you copy the balance from your statement.
3. **Read the Overview**: the "Key takeaways" box sums up what matters.

### The buttons of the card

- [[Hide this guide]] closes the card. It will not come back on this computer (nor in your account, if you are signed in).
- [[Download template]] downloads a CSV file ready to fill in.
- [[Read the manual]] opens this help page.

### The "sample portfolio" reminder

Once the card is closed, a line at the top of the page reminds you while a sample is shown. It disappears as soon as you upload a file or pick one of your portfolios.

## Pages shown: Essential or Expert
<!-- fiche: ecran-mode-essentiel | questions: too many tabs I am lost ; what is essential mode ; expert mode ; hide the complicated tabs ; where did the risk and optimisation tabs go ; show fewer things ; beginner mode ; simplify the screen | mots: Essential mode, Expert mode, beginner, simplify, tabs, display, hide -->

In [[Settings]], at the bottom of the sidebar, **[[Pages shown]]** chooses what the menu displays.

| Choice | Pages in the menu |
|---|---|
| Expert (default) | Every page |
| Essential | Overview, Holdings, Transactions, Diversification, News, Target allocation, Manual and help |

### Good to know

- Essential removes nothing: the calculations are the same, and the PDF report and Excel export stay complete. Switch back to Expert to find Performance, Risk, Projection, Optimisation and Advanced analysis.
- If you are signed in, your choice is remembered for the next visits.

## Exporting the portfolio to Excel
<!-- fiche: ecran-export-excel | questions: export to excel ; download my holdings as xlsx ; get my data in a spreadsheet ; excel export of the performance ; excel button ; redo my calculations in excel ; download the holdings table | mots: Excel, xlsx, export, spreadsheet, download, workbook, sheets -->

The [[Export]] button, at the top right of every page, contains [[Export to Excel]]: one click downloads a workbook named `portefeuille_YYYYMMDD.xlsx`.

| Sheet | Content |
|---|---|
| Summary | Value, total gain, money invested, already taken out, gain as % of the money invested, gains, dividends, fees, cash balance, return per year (IRR), volatility, worst decline, period |
| Holdings | One row per security held: class, region, sector, quantity, average cost, price, value, gains, dividends, fees, weight |
| Monthly performance | Value and money committed at each month end, return of the month |
| Transactions | Every transaction, in euros |
| Dividends | Net dividends per year |
| Diagnosis | The findings of the Diversification page (chosen profile) and their first suggestion |

Amounts are real numbers: you can sort, filter and redo your calculations. Column titles follow the screen language.

The same menu also offers [[My transactions (CSV)]]: your portfolio file, to keep or to open again in the app later.

## Getting the PDF report
<!-- fiche: ecran-rapport-pdf | questions: how do I download the pdf report ; generate a pdf of my portfolio ; the pdf report button downloads nothing ; where is the report ; export the analysis to pdf ; the download report button has disappeared ; print the report ; pdf report in english ; install reportlab | mots: PDF report, export, print, download, summary, document, reportlab, write-up -->

The PDF report gathers the complete portfolio analysis in a document ready to print or pass on.

### In two steps

1. At the top right of the page, click [[Export]], then [[Create PDF report]]. Preparing it takes a few seconds.
2. The button becomes [[Download the PDF report]]. Click it: the file is saved by your browser, usually in the Downloads folder.

The file is called `rapport_portefeuille_` followed by the date of the latest data, for example `rapport_portefeuille_20261006.pdf`.

### The download button has disappeared

Download is only offered if the report matches the current settings exactly. If you change portfolio, benchmark index, risk-free rate or VaR level, the [[Create PDF report]] button reappears: click again to prepare an up-to-date report.

### Always in French and light

The report is written in French even if the screen is in English, and keeps a white background even in night mode.

### Settings used

The report uses the chosen portfolio, benchmark index, risk-free rate and VaR level. By contrast, for optimisation and projection, it uses fixed settings, not those of the on-screen sliders: maximum weight of 30% per security, 10-year horizon, 5,000 scenarios, normal distribution, no monthly contribution.

### Where is the button?

[[Export]] is at the top right of every analysis page, as soon as a portfolio is open. It is absent from the manual, from "My account" and from "Add transactions".

### "Install reportlab" message

This message only concerns launching from the source code: the library that produces PDFs is missing. Install it with `python -m pip install reportlab`. The Windows and Mac versions already contain it.

## What does the PDF report contain?
<!-- fiche: ecran-rapport-contenu | questions: what is in the pdf report ; how many pages is the report ; does the report include taxation ; does the report show the holdings ; outline of the pdf report ; is the report complete ; methodology in the pdf ; why is the optimisation not in my report | mots: PDF report, contents, table of contents, pages, summary, holdings, risk, methodology, appendix, outline -->

The report is an A4 document, divided into parts that each start on a new page. Each page carries in its footer the line "Rapport de suivi de portefeuille" (Portfolio tracking report), the date of the day, the reminder "Outil pédagogique, ne constitue pas un conseil en investissement" (Educational tool, not investment advice) and the page number.

### The parts

1. **Summary**: the period, the number of holdings and the benchmark index; your gain and its percentage of the money invested, the value, the money invested and already taken out, the return per year (IRR), volatility, Sharpe, the worst fall and the 1-day VaR; the portfolio curve.
2. **Current holdings**: the table of holdings, then the split by asset class, region and sector (each ETF split according to its index).
3. **Diversification**: the benchmarks and their findings, the sums that would bring you back into the comfort zone, the correlations between holdings.
4. **Performance**: the comparison with the index, year by year, beta, alpha, correlation, tracking error and information ratio.
5. **Risk**: worst fall, volatility, Sharpe, Sortino, the three VaRs, CVaR, distribution of returns.
6. **Markowitz optimisation**: efficient frontier and allocations compared.
7. **Projection**: 10-year Monte Carlo simulation, unfavourable, median and favourable scenarios, probability of loss.
8. **Advanced analysis**: crises replayed and shocks, origin of the performance and of the risk, rebalancing strategies, investing all at once or gradually.
9. **Methodology**: the definition of each indicator and the limits of the analysis.

### Parts sometimes missing

If a calculation is impossible (for example optimisation, with too few securities for the 30% maximum weight), the corresponding part is omitted or shortened. The number of pages therefore depends on the portfolio.

## Refreshing prices
<!-- fiche: ecran-actualiser-cours | questions: how do I update the prices ; the prices are not today's ; refresh the data ; the refresh prices button does nothing ; force the download of prices ; refresh ; the prices are from yesterday ; reload the page | mots: refresh, update, price update, cache, reload, today's prices, Yahoo Finance -->

The round arrow, at the top right of every page, refreshes prices ([[Refresh prices (Internet required)]]).

### What it does

To stay fast, the app keeps the results of each analysis in memory for **one hour**. The arrow clears these results and reloads the page: prices are downloaded again and everything is recomputed.

### When to use it

- the Overview says "Offline: prices of …" and the Internet connection is back;
- you leave the app open for a long time and want the latest prices;
- a security added recently had no price yet.

### Internet is needed

Without a connection, the app uses the last saved prices and the dot stays orange.

### Good to know

- Refreshing takes a few seconds longer than usual, since everything is recomputed.
- A PDF report already prepared does not change: prepare it again if you want the latest prices.

## Details of what is analysed
<!-- fiche: ecran-informations | questions: what is the info at the bottom left ; what does 1 € in usd mean ; which period is analysed ; how many transactions does my portfolio have ; where do the prices come from ; the prices line local cache of ; which exchange rate is used ; file updated in the sidebar | mots: information, file, period, transactions, price source, exchange rate, currency, local cache, Yahoo Finance | chiffres: nb_operations -->

The [[Settings]] menu, at the bottom of the sidebar, ends with the details of what is analysed.

| Line | Content |
|---|---|
| File | The name of the portfolio or file. "(updated)" means that transactions were added to it during the session without being saved |
| Period | First and last date of the valued history |
| Transactions | The number of transactions read |
| Prices | Where the latest prices come from: "Yahoo Finance (live)", or the date of the local cache if Yahoo Finance is unreachable |
| Exchange rates (n) | Folded by default: one line per foreign currency in the portfolio ("€1 in USD"), with four decimals |

### Reading an exchange rate

"€1 in USD: 1.0850" means that one euro is worth 1.0850 dollars. A share quoted at 200 USD is therefore worth `200 / 1.0850 ≈ €184.33`. A portfolio entirely in euros has no rate line.

### After uploading a file

Under the upload area, a note gives the number of transactions and securities recognised, and mentions for instance that an image PDF was read by character recognition.

## Asking the manual's assistant a question
<!-- fiche: ecran-assistant | questions: how do I use the help ; ask the software a question ; the assistant can't find my answer ; is it artificial intelligence ; does the help work without internet ; where is the chatbot ; the go to button doesn't open the right tab ; why does the assistant show my figures | mots: assistant, help, question, search, FAQ, chatbot, manual, offline, Manual and help | aller: Manuel et aide -->

The assistant is at the top of the **Manual and help** page, in the [[Ask a question]] field.

### How to do it

1. In the menu, click [[Manual and help]].
2. Type your question in your own words, for example "how do I delete a transaction?", then press Enter.
3. The manual entry that best answers is displayed in full, with the name of its chapter.

Three clickable examples are offered under the field, such as [[How do I delete a transaction?]] or [[What does the Sharpe ratio mean?]].

### What accompanies the answer

- **See also**: up to three other related entries; a click opens the entry.
- **For your portfolio**: some entries display your own figures (for example your Sharpe ratio). They are those of the last portfolio opened during the session.
- **The "Open" button**: it goes straight to the page the entry is about.

### It is not artificial intelligence

The assistant writes nothing: it searches the manual for the entry closest to your question (title words, common phrasings, synonyms, text) and displays it as written. It tolerates typing mistakes and missing accents. It works without Internet and sends nothing.

### If it does not find anything

It says so and offers the closest entries. Try other words, simpler or more technical. Your question is then recorded on the computer to complete the manual (see the entry on unanswered questions).

## The help bubble at the bottom right of the screen
<!-- fiche: ecran-bulle-aide | questions: what is the help button at the bottom right ; ask a question without leaving my tab ; where is the help bubble ; how do i close the small help window ; the bubble does not find my answer ; see my previous questions again ; the help button hides part of the screen ; quick help while looking at my charts | mots: bubble, help, chat, help window, floating button, quick question, assistant, popup, panel | aller: Manuel et aide -->

The round "?" button ([[Help]]), at the bottom right of the screen, is visible on every page. It lets you ask the manual a question without leaving the current page.

### How to do it

1. Click "?": a small panel opens above the button.
2. Type your question in your own words, then press Enter or click [[Send]].
3. The panel shows the title of the article that answers, its beginning (with the formula if there is a short one) and, where the article allows, your own figures.
4. Click outside the panel, or on "?" again, to close it.

### The links under the answer

- [[Read the full article]]: opens the "Manual and help" page on the whole article.
- [[Go to the screen]]: shows the page the article is about.
- **See also**: up to three related articles; a click shows their beginning in the panel.
- [[This is not the answer I was looking for]]: records the question on the computer to improve the manual.
- **Your previous questions**: the last five questions of the session; a click shows the answer again. They are forgotten when the software is closed.

### Same engine as the manual's assistant

The bubble uses exactly the same search as the [[Ask a question]] field on the "Manual and help" page: offline, without artificial intelligence, tolerant of typing errors. A question without a reliable answer is recorded in the same way (see the article on unanswered questions). The button does not appear in the PDF report or when printing.

## Browsing the manual's contents
<!-- fiche: ecran-sommaire-manuel | questions: where is the manual ; read the whole manual ; help contents ; download the manual as pdf ; manual in word ; how do I move from one chapter to another ; user guide for the software ; full documentation | mots: manual, contents, chapters, user guide, documentation, entries, Word, PDF | aller: Manuel et aide -->

Under the assistant, the **Manual contents** box gives access to the whole manual. Its subtitle shows the number of chapters and entries.

### How to browse it

1. Choose a chapter in the [[Chapter]] list (chapters are numbered in the recommended reading order).
2. The chapter's introduction is displayed, followed by its entries, one per question.
3. Click an entry's title to expand it, and again to collapse it.

An entry opened from "See also" is already expanded in the contents.

### The bold elements

In the entries, the names of buttons, pages or fields are written in bold, exactly as they appear on screen: search for them as they are.

### Downloading the full manual

When your version of the software is supplied with the exported manual, "Full manual (Word)" and "Full manual (PDF)" buttons appear under the entries. Otherwise, these buttons are absent and the manual can only be consulted on screen.

### Language

The manual is displayed in the screen language if its translation is installed, otherwise in French.

## Unanswered questions and exporting them
<!-- fiche: ecran-questions-sans-reponse | questions: where are the unanswered questions ; export unresolved questions ; is my question sent anywhere ; how can I help improve the manual ; delete my question history ; questions_sans_reponse.csv file ; send my questions to the teacher | mots: unanswered questions, log, export, CSV, manual improvement, user feedback, privacy | aller: Manuel et aide -->

When the assistant does not find a reliable answer, your question is recorded in a file, **on this computer only**. It is never sent automatically.

### Viewing them

At the bottom of the "Manual and help" page, a collapsed panel titled "Unanswered questions", followed by their number in brackets, appears as soon as at least one question has been recorded. Open it to see the 30 most recent, with their date and time.

### Exporting them

The [[Export the questions (CSV)]] button downloads the complete file, `questions_sans_reponse.csv`, with two columns: date and question. Pass it on to the software's creator or to your teacher: each question added to the manual improves the assistant.

### Details

- Each question is limited to 300 characters.
- The same question typed several times in a row is recorded only once.
- The file is stored in the software's `data` folder, under the name `questions_sans_reponse.csv`. Deleting it erases the history; the software has no button to do this.

## Reading the charts: hover, legend, periods
<!-- fiche: ecran-graphiques | questions: how do I zoom in on a chart ; go back to the full chart after zooming ; hide a curve ; show the exact value of a point ; the chart is too small ; how do I see only the last year ; save the chart as an image ; I can't zoom on the map | mots: chart, zoom, hover, tooltip, legend, double-click, Plotly, period, 1M, 6M, YTD, interactive -->

Curves are read by moving the mouse over them, sliding a finger, or with the left and right arrow keys.

### The legend gives the figures

Above each curve, the legend shows the value of every series on the date pointed at, and its gap with your portfolio. Without hovering, it gives today's values. No bubble hides the chart.

### Isolate or hide a curve

Hovering over a name in the legend brings its curve forward; clicking hides it, clicking again shows it.

### Choose a period

The 1M, 6M, current year, 1Y, 3Y and All buttons are above the curve, on the right. The choice is remembered from one visit to the next in the same browser.

### Your transactions under the curve

In [[Performance]], the [[Your transactions]] view places your purchases (up) and sales (down) under the curve. Hover over a bar to read what you bought or sold.

### The other charts

- **World map** (Diversification page): hover over a country to read its share, its amount and the securities behind it; "Zoom" moves to Europe, the Americas or Asia.
- **Gain calendar** (Performance page): one square per month; hover to read the gain in euros and as a percentage.
- **Analysis charts** (efficient frontier, correlations, distribution): click and drag to zoom, double-click to go back to the full view.

### Keep an image

Use the PDF report ([[Export]]) or a screenshot.

