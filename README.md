# Do prediction markets price financial risk like financial markets do?

Final project, *Finance with Big Data* (Bocconi, 20598).

Group: Cecilia Lo Cicero, Sara Pulidori, Alissa Sharuda, Nico Visentin.

We investigate whether Kalshi contracts paying in bad economic states carry an insurance premium beyond favourite–longshot bias. The analysis combines macroeconomic contracts with a comparison of Bitcoin tail contracts and probabilities derived from Deribit options.

The analysis and reproduction workflow are in [notebooks/p1_data_cleaning.ipynb](notebooks/p1_data_cleaning.ipynb). The notebook develops the following findings in detail, with economic interpretation, diagnostic checks and robustness analysis accompanying each stage of the empirical work.

### Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/). On Windows PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close and reopen the terminal, then run these commands from the repository root:

```powershell
uv sync
uv run jupyter lab notebooks/p1_data_cleaning.ipynb
```

- Use the repository's `.venv` kernel in Jupyter or VS Code. Python compatibility is specified in `pyproject.toml` (3.11–3.13); `uv.lock` pins the dependencies.
- Obtain the source data through the team's private sharing channel and preserve the paths in [Section 9](#9-repository-structure). The dataset includes licensed Bloomberg extracts, which are excluded from GitHub.
- For a new FRED extraction, create a local `.env` containing `FRED_API_KEY=your_key`.
- Kalshi public market data, Deribit, the Fed calendar and the Yahoo chart extraction use no API key in the supplied scripts.
- After dependency changes, commit both `pyproject.toml` and `uv.lock`. Run `uv sync` after pulling such changes.

---

## Table of contents

1. [Project context](#1-project-context)
2. [Positioning vs. the literature](#2-positioning-vs-the-literature)
3. [Research design & theory](#3-research-design--theory)
4. [Pipeline](#4-pipeline)
5. [Data sources](#5-data-sources)
6. [Methodology](#6-methodology)
7. [Empirical specification](#7-empirical-specification)
8. [Bitcoin analysis & future research](#8-bitcoin-analysis--future-research)
9. [Repository structure](#9-repository-structure)
10. [Workflows](#10-workflows)
11. [Risks & limitations](#11-risks--limitations)
12. [Research outputs](#12-research-outputs)
13. [References](#13-references)

---

## 1. Project context

A binary prediction-market contract pays $1 when an event occurs. A payoff in an adverse economic state may also provide insurance, making its price higher than the event's physical probability. We examine this relationship in two settings:

1. **Macro:** Kalshi contracts on FOMC decisions and rate levels, CPI, unemployment, payrolls and GDP. We build market-based bad-state labels from stock responses to macro surprises, then test for an insurance-side premium.
2. **Bitcoin:** daily Kalshi threshold contracts compared with realised tail frequencies and probabilities derived from Deribit option trades, adjusted to the Kalshi horizon.

The available macro history extends from 2021 into 2026, with different start dates across series. The BTC extraction begins in March 2024; 2026 is a partial year in the analysis sample. Usable observations depend on the quote, outcome and model-coverage filters.

**Main findings.** Macro prices are broadly calibrated on average. BTC tail prices exceed realised payout frequencies on both sides, with no detectable additional crash-insurance premium. Kalshi also prices the far tails above the option-derived benchmark. [Section 6.4](#64-macro-versus-bitcoin) compares the two samples; Section 8 presents the BTC tests and practical implications.

---

## 2. Positioning vs. the literature

- **Diercks, Katz & Wright (2026), “Kalshi and the Rise of Macro Markets”.** The starting point is their evidence on macro forecasting and their discussion of risk-neutral probabilities and possible risk premia. Our analysis focuses on contract-level pricing errors, insurance-side labels and price-level controls.
- **Piazzesi & Swanson (2008).** Their analysis of time-varying premia in fed funds futures motivates our distinction between market-implied expectations and physical probabilities.
- **Bürgi, Deng & Whelan (2025/26), “Makers and Takers”.** Favourite–longshot bias is a central competing explanation: a bad-state contract is often also cheap. Our comparisons control for price levels and compare the two tail directions.
- **Background:** Wolfers & Zitzewitz on interpreting prediction-market prices; Snowberg & Wolfers on longshot bias; Kitsul & Wright and Jackwerth on option-implied distributions and pricing kernels.

**Contribution.** We distinguish common tail overpricing from an additional premium associated with insurance payoffs. The analysis combines contract-level tests using stock-based classifications of macro states with BTC crash–rally comparisons and an options-market benchmark.

---

## 3. Research design & theory

### 3.1 Core quantity

For a binary contract paying one dollar, with price $p$ and settlement outcome $y\in\{0,1\}$:

$$
\mathrm{premium}=p-y.
$$

A positive average means the contract cost more than its realised payout frequency. The buyer's payoff less purchase price is $y-p$, before trading costs. We use this pricing-error measure to test whether bad-state payoffs carry an additional insurance component.

### 3.2 Hypotheses

| Hypothesis | Prediction | How we test it |
|---|---|---|
| **H1 — Bad-state overpricing** | Cheap bad-state contracts have positive average premiums, as predicted by both insurance demand and longshot bias. | Compare prices with realised payout frequencies. |
| **H2 — Insurance beyond longshot bias** | At comparable prices, bad-state contracts have larger premiums than good-state contracts. Insurance demand predicts fair or underpriced good-state contracts; longshot bias predicts overpricing on both sides. | Macro regressions with price-bucket controls and comparisons across insurance directions. |
| **H3 — Bitcoin crash asymmetry** | At comparable prices, crash-tail contracts have larger premiums than rally-tail contracts. | Crash–rally comparisons, including regressions with tail-price-bucket controls. |
| **H Ext. — Variation with risk and horizon** | Insurance premiums rise with volatility and time to resolution. | Comparisons across volatility regimes and observation horizons. |

### 3.3 Why insurance can imply a positive premium

Let $m$ be the stochastic discount factor and $D=\mathbb{E}^P[m]$ the risk-free discount factor. For a contract paying $1_A$, its price after removing risk-free discounting is

$$
\frac{p}{D}=\frac{\mathbb{E}^P[m1_A]}{\mathbb{E}^P[m]}
=\Pr^P(A)+\frac{\mathrm{Cov}^P(m,1_A)}{\mathbb{E}^P[m]}.
$$

A payoff when marginal utility is high can command a price above its physical probability. Using stock returns as a proxy for economic conditions, we identify insurance directions from adverse stock-market responses to macro news.

### 3.4 What counts as a “bad” outcome

The macro panel contains three constructions:

1. **Fixed economic label, `bad_exante`:** higher rates, inflation and unemployment are labelled bad; stronger payrolls and GDP are labelled good. Fed decision bins distinguish hikes, cuts and a neutral hold.
2. **Relative-to-median variant, `bad_relmedian`:** an auxiliary panel label constructed from each usable threshold ladder's implied median and fixed economic direction.
3. **Market-based label, `bad_market` (main test):** the direction of the YES payoff is combined with a pooled estimate of the S&P response to hawkish news. The stock-response coefficients use releases strictly before the release day being labelled. This pooled rule also applies to directional Fed contracts; hold bins have no direction.

The label model is

$$
R_e=a+b h_e+c\,h_e z_e+\varepsilon_e,\qquad
\beta_e=b+c z_e,
$$

where $h_e$ is the headline surprise scaled by its type's past standard deviation and $z_e$ is the last published CPI y/y reading. Higher CPI, payrolls, GDP and rates are oriented as hawkish; higher unemployment is dovish.

The notebook also derives `bad_prob` from the fitted slope and its standard error. It summarises uncertainty about the sign under the normal approximation used in the code.

**Timing distinction:** these labels are determined before the release, rather than separately at every earlier quote time. The 7d/30d robustness exercises reuse the release-day label.

### 3.5 Separating insurance premia from price-level effects

Macro regressions include YES-price-bucket effects and a signed insurance indicator. BTC comparisons examine crash and rally contracts at similar distances and, separately, control for tail-price buckets.

### 3.6 Statistical inference

Many strikes share one outcome. Macro premium regressions cluster by `event_id`, which combines release type and date. BTC regressions cluster by daily event, with week/month clustering as robustness.

---

## 4. Pipeline

Download scripts supply the source extracts; the analysis notebook carries out the following steps. Notebook references identify its own section numbering.

| Step | Content | Location |
|---|---|---|
| **1** Source extraction | Kalshi contracts/candles, FRED/ALFRED, S&P, Fed calendar and Deribit data; Bloomberg inputs | `scripts/` and source CSVs |
| **2** Macro calendar and panel | Release matching, strikes, prices, ladder checks and implied moments | Notebook §§2–5 |
| **3** Bad-state labels | Settlement checks, surprises and pooled stock-response estimates | Notebook §5b |
| **4** Macro premium tests | Calibration, insurance regressions, tail comparison and robustness | Notebook §6 |
| **5** BTC panel | Daily contracts, quote selection and data-quality checks | Notebook §7 |
| **6** Option benchmark | Smile estimation, horizon adjustment and sensitivity diagnostics | Notebook §8 |
| **7** BTC premium tests | Realised frequencies, option comparison and robustness | Notebook §9 |
| **8** Research outputs | Regression tables, diagnostic tables and figures | Notebook and `reports/figures/` |

```mermaid
flowchart LR
    K[Kalshi macro candles] --> MC[Calendar and macro cleaning]
    F[FRED / ALFRED and Fed calendar] --> MC
    MC --> MP[Macro panel]
    MP --> L[Surprises and pooled labels]
    B[Bloomberg consensus] --> L
    S[S&P daily returns] --> L
    L --> MT[Macro premium tests]
    KB[Kalshi BTC candles] --> BP[Daily BTC panel]
    D[Deribit options, perpetual and DVOL] --> Q[Horizon-adjusted probabilities]
    BP --> Q
    Q --> BT[BTC tail tests and robustness]
    MT --> R[Tables and figures]
    BT --> R
```

### Conventions

- Datetimes are handled in UTC, with `America/New_York` used for announcement and settlement conventions.
- Prices are in dollars per $1 payoff. Complementing a YES contract gives NO price `1 − p` and outcome `1 − y`.
- Macro prices precede both trading close and official release. BTC quotes are strictly before the daily close.
- Large ladder reversals are flagged and removed from the premium-test samples. The macro implied-mean calculation separately uses a cumulative minimum.
- Quote-selection parameters and robustness variants are summarised in [Section 7](#7-empirical-specification).

---

## 5. Data sources

### 5.1 Overview

| Data | Source | Role |
|---|---|---|
| Macro contracts and daily candles | Kalshi | Main macro panel and settlement outcomes |
| BTC contracts and hourly candles | Kalshi, `KXBTCD` and legacy `BTCD` | Daily 17:00 ET events selected for analysis |
| First releases and release dates | ALFRED/FRED | Macro outcomes and calendar matching |
| Rates and macro state series | FRED | Includes 2y yield, policy rate, VIX and inflation inputs to labels |
| Survey medians and actual prints | Bloomberg | Main macro surprise benchmark |
| S&P daily open/close | Yahoo Finance | Stock responses |
| BTC option trades | Deribit history API | Fitted implied-volatility smiles |
| BTC perpetual hourly OHLC and DVOL | Deribit | Price proxy, intraday variance profile and volatility regimes |

### 5.2 Kalshi

The scripts query public live and historical market-data endpoints. They extract contract metadata and candle bid/ask closes, last price, volume and open interest.

| Family | Series | Role |
|---|---|---|
| Fed rate / decision | `KXFED`, `KXFEDDECISION` | Threshold ladders and directional decision bins |
| CPI | `KXCPI`, `KXCPICORE`, `KXCPIYOY`, `KXCPICOREYOY` | Headline/core, m/m and y/y contracts |
| Labour | `KXPAYROLLS`, `KXU3` | Payrolls and unemployment |
| GDP | `KXGDP` | Advance GDP growth |
| BTC | `KXBTCD`, legacy `BTCD` | Threshold contracts; analysis restricted to daily 17:00 ET closes |

Calendar and outcome checks matter because market close is not always the announcement time. The notebook flags early closes, trading after release and shutdown-related disruption. October 2025 CPI contracts are excluded explicitly. November 2025 CPI m/m also lacks a published m/m value; no macro surprise is assigned where the published value is missing.

### 5.3 Macro, rates and market data

`fetch_fred.py` saves latest-vintage series and an ALFRED first-release table. Monthly changes are queried using the release-day vintage. CPI y/y is constructed from NSA indexes and assigned the corresponding publication date.

The notebook matches monthly observations by reference period, GDP by release day and Fed decisions to the target upper bound after the meeting. It checks published outcomes against Kalshi settlements and Bloomberg actual prints.

Bloomberg files are read from `data/raw/bloomberg/`:

| File | Series | Conversion |
|---|---|---|
| `bbg_cpi_chng.csv` | Headline CPI m/m | Percentage points |
| `bbg_cpupxchg.csv` | Core CPI m/m | Percentage points |
| `bbg_usurtot.csv` | Unemployment | Percentage points |
| `bbg_nfp_tch.csv` | Payroll change | Thousands multiplied by 1,000 |
| `bbg_gdp_advance.csv` | Advance GDP growth | Percentage points |
| `bbg_fdtr.csv` | Fed target rate | Percentage points |

The required CSV columns are `period`, `survey_median` and `actual`.

`fetch_spx.py` supplies daily S&P open and close values. The response used for labels is the close-to-close log return covering the release day. Daily state variables are taken as of the preceding day; the last CPI reading is dated by publication.

### 5.4 Bitcoin options

`fetch_deribit.py` extracts BTC option trades with no more than 14 days to expiry, plus hourly perpetual and DVOL data. The probability calculation uses the first 08:00 UTC expiry after each Kalshi daily close.

### 5.5 Sample coverage

The table distinguishes source coverage from the samples retained at successive filtering stages.

| Sample | Coverage |
|---|---|
| Macro release table | 171 event identifiers; four CPI series share a CPI event, and labour series share a JOBS event |
| Macro labels | A beta for 140 events, starting 8 July 2022 after burn-in |
| Main macro insurance test | 1,608 observations across 140 event identifiers at `1d` |
| Settled daily BTC metadata | 44,385 contracts across 894 days |
| Usable BTC quotes at `6h` | 14,487 quotes across 885 days |
| Matched BTC quotes, all three analysed horizons | 35,624 quotes across 866 days before removing ladder flags |
| Deribit option extraction | Approximately 7.9 million trades |

---

## 6. Methodology

### 6.1 Calendar, cleaning and macro panel

Notebook §§2–5 convert strikes and volumes, recover strikes from tickers where necessary, exclude never-traded contracts and the specified unpublished CPI event, and remove crossed quotes.

Release times are set to 08:30 ET for CPI/labour/GDP and 14:00 ET for scheduled FOMC decisions. ALFRED and the Fed calendar provide the dates; the notebook retains both trading close and release timestamps.

For each contract and target horizon, the code selects the last usable daily candle at or before the target, subject to the tolerance in [Section 7](#7-empirical-specification). Thus `1d` denotes a target, rather than an exact 24-hour observation; `hours_before` records actual timing. Trade age is measured from the end of the last positive-volume daily candle, not an individual transaction timestamp.

Ladder checks compare adjacent available strikes and flag reversals exceeding `max(spread, 0.02)`. Fed decision-bin sums and calendar coverage are inspected. The base panel is saved to `data/processed/macro_panel.parquet`.

### 6.2 Surprises and bad-state labels

Notebook §5b:

1. Computes Kalshi ladder means from the `1d` sample, using a cumulative minimum and endpoint assumptions. Ladders with fewer than three usable strikes have no mean, except `KXFED`.
2. Matches first-release outcomes and Bloomberg consensus. Bloomberg is the main surprise source; Kalshi expected values supply the robustness source.
3. Constructs stock responses and state variables.
4. Compares type-specific models: headline surprise alone (0), an additional same-release surprise (A), and interactions with the 2y yield (B), last CPI inflation (C) or policy rate (D). Type-specific weighting uses λ = 0.97 per release, with a sensitivity grid.
5. Adds a pooled model after examining those comparisons. Surprises are standardised by type; pooled weights decay at λ = 0.97 per month. Model development uses stock-response performance, rather than Kalshi premium estimates.
6. Estimates the label coefficients using strictly earlier release days, after a 20-release burn-in and with at least five past observations per included type. It saves `bad_market` and `bad_prob` to `macro_panel_labelled.parquet`.

The estimated stock response is strongly negative in 2022–23 and close to zero, often positive, later. This changing direction motivates the market-based labels.

<img src="reports/figures/readme_bad_state_beta.png" alt="Stock responses to hawkish news and the inflation regime" width="600">

*Pooled stock-response slopes use only earlier release days. Negative values identify hawkish news as adverse for stocks.*

### 6.3 Macro calibration and insurance premium

Notebook §6 first compares YES prices with payout frequencies in buckets bounded by 0, 10, 25, 50, 75, 90 and 100¢. The unconditional YES pricing error is +1.7¢ (t = 0.97), and each bucket's 95% confidence interval contains the calibration diagonal.

The main insurance specification is

$$
\begin{aligned}
p_{i,e}-y_{i,e}&=\alpha_{\mathrm{bucket}(p_{i,e})}+\gamma s_{i,e}+\varepsilon_{i,e},\\
s_{i,e}&=2B_{i,e}-1.
\end{aligned}
$$

Here $B_{i,e}$ is `bad_market`: $s_{i,e}=+1$ when YES is labelled insurance and $s_{i,e}=-1$ when NO is. The coefficient $\gamma$ is half the fitted difference in YES premiums between these groups within a price bucket, representing the insurance component under the symmetric specification. The uncontrolled comparison averages $s_{i,e}(p_{i,e}-y_{i,e})$.

| Macro result | Estimate | Interpretation |
|---|---|---|
| Main insurance coefficient | +1.7¢; 95% CI −2.0 to +5.5¢ | Positive estimate; no statistically significant aggregate premium |
| CPI component | +3.1¢; CI −1.8 to +7.9¢ | Positive and imprecise |
| Fed component | −0.4¢; CI −1.1 to +0.4¢ | Estimate close to zero |
| Cheap YES labelled insurance | +3.2¢; two winning release events | Exploratory tail evidence |
| Horizon/filter/source variants | Main coefficient +1.1 to +2.2¢ | No statistically significant coefficient in the reported variants |

The main test uses **OLS with price-bucket fixed effects**. Other specifications use the continuous label, confident labels, the fixed economic label, separate YES/NO insurance terms and expected-value tilt relative to outcomes or Bloomberg consensus. Liquidity checks tighten the spread or apply candle-based activity thresholds.

![Macro insurance-premium estimates and robustness checks](reports/figures/readme_macro_premium.png)

*Main estimates with 95% confidence intervals, followed by horizon, label and surprise-source variants. Values are cents per $1 contract.*

### 6.4 Macro versus Bitcoin

The two samples differ in calibration, while reaching a similar conclusion on an additional insurance premium.

| Dimension | Macro | Bitcoin |
|---|---|---|
| Prices versus outcomes | Prices are broadly calibrated across the reported buckets; each 95% interval contains the diagonal. | Both crash and rally tails are priced significantly above realised frequencies in the main 6h, 1–3 sd sample. |
| Additional insurance component | The main stock-label coefficient is positive but statistically imprecise. | Price-bucket regressions do not detect a larger crash premium. |
| Outcome coverage | 140 release events in the main insurance test. | About 810 daily outcomes per side in the main tail tests. |

![Macro and Bitcoin calibration using common price buckets](reports/figures/calibration_macro_vs_btc.png)

*YES price against the share of YES contracts that paid, in common price buckets; error bars show 95% confidence intervals. Macro buckets sit on the diagonal; Bitcoin traces an S, with both tails priced above their payout frequencies.*

Macro prices therefore remain useful as forecasting inputs, while BTC tail prices show a common markup on rare events. The options comparison in [Section 8](#8-bitcoin-analysis--future-research) examines how much of that tail pricing is shared with derivatives markets.

---

## 7. Empirical specification

The table summarises the main specification and sensitivity checks.

| Parameter | Specification |
|---|---|
| Venue | Kalshi for macro and BTC; Deribit for the BTC option benchmark |
| Macro scope | FOMC rate/decision, headline/core CPI, unemployment, payrolls and GDP |
| Main macro horizon | `1d` target; `7d` and `30d` robustness |
| BTC scope and horizon | Daily 17:00 ET events; `6h` main, `1h`/`12h` robustness; `24h` built but omitted from premium tests |
| Prices | Two-sided bid/ask midpoint |
| Main quote filter | Bid > 0, ask < 1, spread ≤ 10¢ and cumulative volume > 0; BTC also requires ask > bid |
| Quote tolerance | Last usable candle at or before target; up to 3 days earlier for macro, 3 hours for BTC |
| Activity and spread checks | Macro: spread ≤ 5¢ and candle-based trade-age thresholds of 6h/24h/72h; main sample uses prior activity without a fixed trade-age cutoff |
| Main bad-state label | Pooled stock-response label; fixed economic label as robustness |
| Surprise source | Bloomberg survey median; Kalshi ladder mean as robustness |
| Main macro estimator | OLS premium regression with YES-price-bucket effects and a signed insurance indicator |
| Inference | Macro `event_id` clusters; BTC daily clusters, plus weekly/monthly robustness |
| BTC option method | Quadratic IV smile, slope-adjusted digital, maturity mapping and intraday variance factor |
| Main BTC tails | 1–3 sd; 2–3 sd also checked without quotes at the sample's 1.5¢ midpoint floor |
| Fees | Not deducted in reported estimates; BTC bid/ask comparisons are before fees |

---

## 8. Bitcoin analysis & future research

### 8.1 Kalshi BTC versus Deribit

**Kalshi panel (notebook §7).** Daily 17:00 ET threshold contracts are selected from the larger extraction. Unsettled contracts are removed. Missing strike metadata are repaired from tickers only after checking Kalshi rule text. The daily subset has 24 such repairs; the rule-text check covers 341 contracts across the wider extraction.

Hourly quotes are selected using the filters and backward-join tolerance in [Section 7](#7-empirical-specification). Actual quote-to-close time enters the option calculation.

**Deribit benchmark (notebook §8).** For each quote time, the code:

1. Selects the next 08:00 UTC expiry after the Kalshi close, 10–11 hours later.
2. Uses option trades in the preceding two hours, with IV between 5% and 300%.
3. Takes median IV and log-moneyness by strike; requires at least five strikes within ±0.20 log-moneyness.
4. Fits the quadratic smile $\sigma_D(m)=c_0+c_1m+c_2m^2$.
5. Applies an intraday variance factor `f`, estimated from past perpetual-return profiles. The main version is expanding, with at least 60 past observations per hourly profile; 180-day, full-sample and sensitivity cases are also reported.
6. Maps the strike to the longer-maturity smile and computes a digital probability with its slope correction.

Let $m_K=\log(K/I_t)$, with strike $K$ and current index price $I_t$. Times $\tau_K$ and $\tau_D$ are measured in years to the Kalshi close and Deribit expiry; volatilities are annualised decimals. The horizon mapping is

$$
m_D=\frac{m_K}{f}\sqrt{\frac{\tau_D}{\tau_K}},\qquad
\sigma_K=f\,\sigma_D(m_D).
$$

For an above-strike YES contract, the digital probability is

$$
\begin{aligned}
d_2&=\frac{-m_K-\tfrac12\sigma_K^2\tau_K}{\sigma_K\sqrt{\tau_K}},\\
p_D^{\mathrm{YES}}&=\Phi(d_2)-\phi(d_2)\,\sigma_D'(m_D)\sqrt{\tau_D}.
\end{aligned}
$$

Here $\Phi$ and $\phi$ are the standard normal CDF and density, and $\sigma_D'(m_D)=c_1+2c_2m_D$ is the smile slope with respect to log-moneyness. The calculation uses zero drift and no discounting. $I_t$ comes from the latest option trade in the window. Probabilities are clipped to [0,1] and retained only when volatility is positive and the mapped strike is within 0.02 log-moneyness of the traded range.

The mapping transfers smile shape across maturities in standard-deviation units and adjusts for intraday variance. Maturity comparisons and hour-of-day diagnostics assess these assumptions.

### 8.2 Three BTC tests and findings

Each threshold is turned into its tail event: NO for a strike below the current price (crash side), YES for a strike above it (rally side). Price, option probability and outcome are complemented together; the resulting tail probabilities are denoted $p_D$ below. NO includes equality at $K$.

The tail-distance measure uses adjusted at-the-money volatility over the actual Kalshi window. Observations with ladder flags are excluded. The main zone is 1–3 sd at the `6h` target.

The three tests separate Kalshi's pricing error into the option benchmark's pricing error and the gap between the two markets:

$$
\underbrace{p_K-y}_{\text{Kalshi pricing premium}}
=\underbrace{p_D-y}_{\text{option-benchmark premium}}
+\underbrace{p_K-p_D}_{\text{cross-market gap}}.
$$

Here $p_K$ is the Kalshi tail price, $p_D$ is the horizon-adjusted Deribit tail probability and $y$ is the same tail outcome. Tests 1 and 2 compare each market with realised outcomes; test 3 compares the two markets directly.

| Test | Crash | Rally | Reading |
|---|---|---|---|
| **1. Kalshi price − realised outcome**, 1–3 sd | +2.51¢, t = 5.71 | +3.01¢, t = 6.97 | Both tails priced above their frequencies; crash minus rally −0.50¢, t = −0.80 |
| **2. Deribit probability − same outcome**, 1–3 sd | +2.00¢, t = 4.58 | +1.92¢, t = 4.48 | Similar overpricing under the fitted option benchmark; no additional crash premium detected |
| **3. Kalshi midpoint − Deribit probability**, 2–3 sd | +1.31¢ | +1.62¢ | Positive model-dependent gap on both sides, larger on the rally side |

A separate price-bucket regression, using all distances in the matched `6h` sample, estimates an additional crash coefficient of −0.58¢ for Kalshi (t = −0.60) and −0.31¢ for Deribit (t = −0.32).

![BTC tail premiums and the price-controlled crash–rally comparison](reports/figures/readme_btc_premiums.png)

*Left: 6h quotes at 1–3 sd. Right: the additional crash coefficient after price-bucket controls, using all distances in the matched 6h sample. Error bars show 95% confidence intervals clustered by day.*

### 8.3 Method sensitivity and robustness

The maturity and hour-of-day diagnostics yield an estimated method-bias threshold of **0.56¢** (`BOUND_C`). Gap tests compare the estimates with both zero and this threshold.

![Kalshi–Deribit pricing gaps by tail distance and year](reports/figures/readme_btc_gap.png)

*Gaps are cents per $1 contract at the 6h horizon. Left: 1–2 and 2–3 sd tails. Right: the 1–3 sd gap by year (2024, 2025 and partial-year 2026); the dashed line marks the 0.56¢ method-bias threshold.*

| Check | Finding |
|---|---|
| Intraday `f` variants | The 2–3 sd gap remains positive across tested cases; the broader 1–3 sd comparison is more sensitive |
| DVOL regimes | The raw gap increases on volatile days; after regime-specific `f` and estimated cell-bias adjustments, the remaining increase is not statistically significant |
| Price floor | Removing 1.5¢ midpoint-floor quotes does not remove the 2–3 sd gap |
| Horizons | Both tails show positive pricing errors at 1h and 6h; 12h is weaker and has different coverage |
| Executable bid/ask | At the bid, Kalshi price minus realised frequency remains positive in the reported groups, before fees; the cross-market gap is not above the sensitivity threshold |
| Years | Spreads and the midpoint gap shrink from 2024 to partial-year 2026; pricing errors against outcomes do not show the same decline |
| Smile extrapolation | Restricting readings to the traded strike range leaves the 2–3 sd gaps close to the main estimates |
| Multiple testing | Holm and BH corrections are applied to nine main tests; the six significant tests remain significant |
| Serial dependence | Week/month clusters reduce the precision of the gap; weekly Holm results retain the same main rejection pattern |

The nine-test family comprises the Kalshi premium, Deribit premium and cross-market gap, each for crash, rally and crash minus rally.

![BTC premiums by volatility regime and at the bid, midpoint and ask](reports/figures/readme_btc_regimes_spread.png)

*Kalshi price minus realised frequency, 6h horizon, 1–3 sd. Left: days split by DVOL tercile; the calm-to-volatile change is not significant and the crash side is never dearer. Right: premium at the bid, midpoint and ask, before Kalshi fees.*

### 8.4 Practical implications

**For policymakers.** The macro tests do not identify a systematic insurance adjustment to apply to Fed or CPI prices. The results support using these prices as forecasting inputs.

**For readers of BTC tail prices.** In the main 6h, 1–3 sd sample, an average midpoint of about 5.6¢ corresponds to realised payout frequencies of 2.6–3.1%. The average gap of roughly 2–3¢ matters when reporting rare-event prices as probabilities.

**For market development.** Median spreads fall from 4¢ in 2024 to 1¢ in partial-year 2026, while the 1–3 sd gap with Deribit narrows by about 0.45¢ on each side. Kalshi moves closer to options-market pricing as liquidity improves.

**For traders.** In the same 6h, 1–3 sd sample, the reported premium is about 1.0–1.5¢ at the bid and 4.0–4.5¢ at the ask, before fees. Crossing the spread substantially reduces the seller's premium, and the midpoint gap with Deribit does not translate into a comparable gap at the bid.

### 8.5 Future research

Weather-market placebo tests, comparisons across prediction-market platforms and maker/taker distinctions could help separate risk compensation from behavioural and microstructure effects. The repository includes `fetch_kalshi_weather.py` for extracting the placebo data.

Rates-market comparisons and predictive forecast-error regressions could examine time-varying premia, while a physical-density benchmark based on nowcasts could support a pricing-kernel analysis. Machine-learning calibration could assess whether risk variables improve probability forecasts. Prospective data collection would also allow live out-of-sample evaluation.

---

## 9. Repository structure

### Repository layout

```text
prediction-markets-risk-premium/
├── README.md
├── pyproject.toml
├── uv.lock
├── .gitignore
├── data/
│   └── .gitkeep                   # data contents intentionally excluded
├── notebooks/
│   └── p1_data_cleaning.ipynb     # working cleaning and analysis notebook
├── scripts/
│   ├── fetch_kalshi_macro.py
│   ├── fetch_kalshi_btc.py
│   ├── fetch_kalshi_weather.py
│   ├── fetch_deribit.py
│   ├── fetch_fred.py
│   ├── fetch_fomc_calendar.py
│   └── fetch_spx.py
└── reports/
    └── figures/                  # analysis and summary figures
```

### Local data layout

```text
data/
├── raw/
│   ├── kalshi/{macro,btc,weather}/
│   ├── fred/
│   ├── fed/
│   ├── market/
│   ├── bloomberg/
│   └── options/
├── interim/
│   └── releases.parquet
└── processed/
    ├── macro_panel.parquet
    └── macro_panel_labelled.parquet
```

The notebook saves the macro panels and release table to the paths above. BTC analysis objects (`bp`, `q`, `pn` and test subsets) are retained in memory during execution.

### Saved macro panel schema

The unit is one market contract × horizon. The base file contains:

| Fields | Meaning |
|---|---|
| `event_id`, `event_type` | Type/date identifier; FOMC, CPI, JOBS or GDP |
| `source`, `series`, `event_ticker`, `market_ticker`, `title` | Venue and contract metadata |
| `strike_or_bin`, `strike`, `strike_type` | Threshold or Fed decision-bin code |
| `horizon` | `30d`, `7d` or `1d` target |
| `obs_ts_utc`, `release_ts_utc`, `close_ts_utc`, `hours_before` | Actual observation, official release and trading close |
| `price_mid`, `price_last`, `bid`, `ask`, `spread` | YES-equivalent prices |
| `last_trade_age_h`, `volume`, `open_interest` | Candle-based activity and liquidity |
| `outcome`, `premium` | Settlement result and `price_mid − outcome` |
| `bad_exante`, `bad_relmedian`, `implied_median`, `tail` | Economic/relative labels and ladder summaries |
| `flag`, `release_delayed`, `trades_after_release` | Quality and timing flags |

`macro_panel_labelled.parquet` adds `yes_dir`, `beta_pool`, `beta_se`, `bad_market` and `bad_prob`. The base file is preserved.

Release-level state variables are stored in `data/interim/releases.parquet`.

---

## 10. Workflows

### 10.1 Reproduce the analysis with the shared data

1. Run `uv sync` from the repository root.
2. Place the team's frozen source files in the local paths above.
3. Open `notebooks/p1_data_cleaning.ipynb` and run all cells from a fresh kernel in order.
4. The notebook writes the macro panels, release table and figures; regression and diagnostic tables are displayed in cells.

Notebook §7c.0 reads cached Kalshi rule text from `kalshi_btc_missing_strike_rules.parquet`; if absent, that cell makes public API requests and saves the result. Include the cached file in the shared extraction for a fixed-data run.

### 10.2 Source extraction

These scripts create local source files. Use the shared dataset for reproduction, or run the commands below to assemble a new extraction.

```powershell
uv run python scripts/fetch_fred.py
uv run python scripts/fetch_fomc_calendar.py
uv run python scripts/fetch_spx.py
uv run python scripts/fetch_kalshi_macro.py
uv run python scripts/fetch_kalshi_btc.py --all
uv run python scripts/fetch_deribit.py
```

`fetch_spx.py` preserves an existing extraction unless `--force` is supplied. Other scripts have source-specific caching/resume behaviour. Fresh downloads may cover later dates or reflect source revisions and API changes, so their sample counts can differ.

### 10.3 Collaboration and data handling

- Keep data, Bloomberg extracts and credentials out of version control; `data/` contents and `.env` are ignored.
- Preserve the dataset version when comparing results, and separate data refreshes from code/documentation changes.
- Use feature branches and reviewable commits for collaborative work.
- Keep documentation aligned with the analysis, actual file paths and dataset version.

---

## 11. Risks & limitations

| Limitation | Scope of the evidence |
|---|---|
| Few independent macro events | The main test contains 140 release events. Precision depends on the number of releases, rather than the number of contract rows, and is lower for individual release types. |
| Regime-dependent insurance direction | Macro insurance labels use stock responses to news. Their direction varies with inflation, and periods with a stock-response slope near zero provide less separation between insurance and good-state payoffs. |
| Rare BTC tail outcomes | Even with daily observations, far-tail payouts are infrequent. Conclusions focus on 1–3 sd; results beyond 3 sd are descriptive. |
| Quote coverage | Spread and activity filters define the analysed sample. Coverage differs across horizons, so horizon comparisons also reflect sample composition. |
| Different instruments and horizons | Kalshi and Deribit have different expiries and settlement references. Their comparison uses the smile and intraday-variance mapping, assessed through the sensitivity checks in Section 8. |
| Trading interpretation | Bid/ask comparisons are reported before fees. They measure historical pricing differences rather than net strategy returns. |

---

## 12. Research outputs

The notebook produces the macro panels and release table described in [Section 9](#9-repository-structure), displays regression and robustness tables, and saves the analysis figures below. The README also uses chart panels exported from the final project presentation (`FBD_presentation.pdf`).

### README figures

| Figure | README section | Source |
|---|---|---|
| [readme_bad_state_beta.png](reports/figures/readme_bad_state_beta.png) | §6.2 | Presentation slide 7: stock-response slope and inflation |
| [readme_macro_premium.png](reports/figures/readme_macro_premium.png) | §6.3 | Presentation slide 8: macro estimates and robustness |
| [calibration_macro_vs_btc.png](reports/figures/calibration_macro_vs_btc.png) | §6.4 | Notebook §9c.3 and presentation slide 14: calibration using common price buckets |
| [readme_btc_premiums.png](reports/figures/readme_btc_premiums.png) | §8.2 | Presentation slide 12: BTC premiums and crash–rally comparison |
| [readme_btc_gap.png](reports/figures/readme_btc_gap.png) | §8.3 | Presentation slide 13: pricing gap by tail distance and year |
| [readme_btc_regimes_spread.png](reports/figures/readme_btc_regimes_spread.png) | §8.3 | Presentation slide 18: premium by volatility regime and at bid/mid/ask |

### Notebook figures

| Figure | Notebook section | Content |
|---|---|---|
| [kalshi_vs_official_calendar.png](reports/figures/kalshi_vs_official_calendar.png) | §4 | Market close versus official release calendar |
| [bad_state_beta.png](reports/figures/bad_state_beta.png) | §5b.3 | Pooled stock-response slope and last published inflation |
| [calibration_macro.png](reports/figures/calibration_macro.png) | §6a | Macro YES prices versus payout frequencies |
| [premium_by_insurance_side.png](reports/figures/premium_by_insurance_side.png) | §6b | Calibration split by insurance direction |
| [smile_maturity_hour_C.png](reports/figures/smile_maturity_hour_C.png) | §8a.5 | Smile maturity and hour-of-day diagnostics |
| [calibration_btc_tails.png](reports/figures/calibration_btc_tails.png) | §9b | Kalshi BTC tail pricing errors |
| [calibration_btc_kalshi_vs_deribit.png](reports/figures/calibration_btc_kalshi_vs_deribit.png) | §9c | Kalshi and Deribit versus the same outcomes |
| [calibration_macro_vs_btc.png](reports/figures/calibration_macro_vs_btc.png) | §9c.3 | Macro and Bitcoin YES calibration using common price buckets |
| [calibration_macro_vs_btc_joined.png](reports/figures/calibration_macro_vs_btc_joined.png) | §9c.3 | The same calibration comparison with bucket averages joined |
| [gap_kalshi_deribit.png](reports/figures/gap_kalshi_deribit.png) | §9d | Midpoint gap and estimated bias allowance |

---

## 13. References

- Bürgi, C., Deng, W., & Whelan, K. (2025/2026). *Makers and Takers: The Economics of the Kalshi Prediction Market.* CEPR DP 20631 / CESifo WP 12122.
- Diercks, A. M., Katz, J. D., & Wright, J. H. (2026). *Kalshi and the Rise of Macro Markets.* FEDS 2026-010; NBER WP 34702.
- Jackwerth, J. C. (2000). Recovering risk aversion from option prices and realized returns. *Review of Financial Studies*.
- Kitsul, Y., & Wright, J. H. (2013). The economics of options-implied inflation probability density functions. *Journal of Financial Economics*.
- Piazzesi, M., & Swanson, E. T. (2008). Futures prices as risk-adjusted forecasts of monetary policy. *Journal of Monetary Economics*.
- Snowberg, E., & Wolfers, J. (2010). Explaining the favorite–long shot bias: Is it risk-love or misperceptions? *Journal of Political Economy*.
- Wolfers, J., & Zitzewitz, E. (2006). Interpreting prediction market prices as probabilities. NBER WP 12200.
- [Kalshi API documentation](https://docs.kalshi.com).
- [Deribit API documentation](https://docs.deribit.com).
- [FRED / ALFRED](https://fred.stlouisfed.org).
- [Federal Reserve FOMC calendars](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm).
