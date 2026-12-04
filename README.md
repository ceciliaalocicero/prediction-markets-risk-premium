# Do prediction markets price financial risk like financial markets do?

Final project, *Finance with Big Data* (Bocconi, 20598).

Group: Cecilia Lo Cicero, Sara Pulidori, Alissa Sharuda, Nico Visentin.

> **Key dates:** presentation **7–8 Dec 2026** (two more days TBD; attendance mandatory) · final files to the professor **Fri 11 Dec 2026** (confirm the exact deliverable with the professor).

Contents of this repo:
- `README.md`: this file (context, design, pipeline, workflows, plan)
- `pipeline_outline.ipynb`: the skeleton we fill in, section by section (one section per pipeline stage)
- `pipeline.py`: all shared code in one file: download helper, scoring and calibration functions, one function per pipeline stage. The notebook calls it.
- `data/`: local data, not uploaded to GitHub
- `pyproject.toml`, `uv.lock`, `.python-version`: the shared Python environment (managed with `uv`)

### Setup (everyone, once)
Install [uv](https://docs.astral.sh/uv/getting-started/installation/). Windows PowerShell:
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
Close and reopen the terminal, then in the project folder:
```powershell
uv sync                      # creates .venv with the exact versions in uv.lock
uv run jupyter lab           # open pipeline_outline.ipynb
uv run python pipeline.py --help
```
- Add a package with `uv add <package>`, then commit **both** `pyproject.toml` and `uv.lock`. Do not `pip install` by hand.
- After pulling someone else's change, run `uv sync`.
- In VS Code, pick the kernel from the `.venv` folder.
- Copy `.env.example` to `.env` and add your `FRED_API_KEY`. Kalshi public market data needs no key.

---

## Table of contents

1. [Project context](#1-project-context)
2. [Positioning vs. the literature](#2-positioning-vs-the-literature)
3. [Research design & theory](#3-research-design--theory)
4. [Pipeline](#4-pipeline)
5. [Data sources](#5-data-sources)
6. [Methodology, stage by stage](#6-methodology-stage-by-stage)
7. [Live out-of-sample tests](#7-live-out-of-sample-tests)
8. [Open pipeline decisions](#8-open-pipeline-decisions)
9. [Extension & alternative directions](#9-extension--alternative-directions)
10. [Repository structure](#10-repository-structure)
11. [Workflows](#11-workflows)
12. [Team, timeline & presentation](#12-team-timeline--presentation)
13. [Risks & fallbacks](#13-risks--fallbacks)
14. [Definition of done & deliverables](#14-definition-of-done--deliverables)
15. [Working rules](#15-working-rules)
16. [References](#16-references)

---

## 1. Project context

**Question.** Do prediction markets price financial risk like financial markets do?

Kalshi and Polymarket let people bet on macro outcomes, such as whether the Fed will hike or whether CPI will come in above a given level. A contract that pays $1 if the event occurs is commonly read as a crowd-sourced probability. These markets now draw attention from the media, professional traders and central banks. In financial markets, though, prices are not pure probabilities. When an event hurts investors (a rate hike that makes stocks fall), people pay extra for assets that pay off in that case, because those assets work like insurance. So "bad-event" assets end up priced above the true chance of the event.

We ask whether the same happens in prediction markets: **are contracts on bad economic outcomes (Fed hikes, high inflation) priced above how often those outcomes actually occur?**

We compare Kalshi prices with realised FOMC decisions and CPI releases from 2022 to 2026, controlling for betting biases such as the favourite–longshot effect. We also test whether the premium grows with risk, and whether prediction-market expectations move together with rates markets.

**Starting point.** Diercks, Katz & Wright (2026), "Kalshi and the Rise of Macro Markets" (Federal Reserve, FEDS 2026-010). They find Kalshi forecasts are accurate. They note that prices are risk-neutral and may overstate the chance of bad outcomes, and they give suggestive evidence, but they do not formally test it (see Section 2).

**Contribution.** A direct test of that overpricing, following the method Piazzesi & Swanson (2008) applied to interest-rate futures, plus a machine-learning model that measures **how large** the overpricing is and **when** it appears.

**Extension.** Compare Polymarket's Bitcoin price contracts with option-implied probabilities (subject to data availability, Gate 1). Alternatives are in Section 9.

**Live tests.** Extend the sample to the 10 Nov 2026 CPI release (October CPI), the 9 Dec FOMC decision and the 10 Dec CPI release (Section 7).

**Practical meaning.** Can prediction-market prices be trusted at face value, or must we adjust for risk, as for any other financial asset?

### Hypotheses (written before looking at results)

| # | Hypothesis | Test (Section 6) |
|---|------------|------------------|
| **H1** | The average premium (price − outcome) is **positive for bad-state contracts** and about zero for good-state contracts. | Reliability tables, logit calibration regression, premium regressions |
| **H2** | Part of any premium is a **favourite–longshot bias**, not risk aversion. We check whether the bias differs **across bad and good states**, not only across price levels. The bad-state premium survives longshot controls. | Price-bin fixed effects, tail-symmetry test, non-financial placebo markets |
| **H3** | The premium **grows with risk**. It is larger (a) when the contract's payoff covaries more negatively with stocks, (b) when volatility/uncertainty is high, (c) **far from resolution and for tail outcomes**, and (d) it **shrinks as resolution approaches**. | Interaction regressions, horizon profile, Piazzesi–Swanson predictive regressions |
| **H4** | Kalshi-implied rate expectations **co-move with rates markets**, and their premium resembles that of fed funds futures. | Daily co-movement regressions, CPI-day event study, premium comparison |
| **H5** (ML) | A model that adds risk variables to the raw price predicts outcomes better out of sample, and shows *when* the premium appears. | Leave-one-event-out ML calibration, SHAP, change-point detection |
| **HX** (extension) | Polymarket BTC price contracts are priced like option-implied (risk-neutral) probabilities rather than like realised frequencies. | Polymarket vs. option-implied probabilities at matched strikes and expiries |

**Null (efficient, risk-neutral crowd):** E[price − payoff] = 0 for every contract, in every price bin, regardless of state.

---

## 2. Positioning vs. the literature

- **Diercks, Katz & Wright (2026), FEDS 2026-010 / NBER WP 34702.** Kalshi forecasts are accurate. Fed-meeting mode/median matches or beats fed funds futures, and headline CPI beats the Bloomberg consensus. They state explicitly that prices are *risk-neutral (Q), not physical (P), and may be distorted by risk premia*. They also report **suggestive** evidence: (i) a probability-integral-transform (PIT) check shows "some evidence of risk premia overstating the odds of higher inflation and higher unemployment"; (ii) Kalshi puts much more weight than the SPF on stagflation outcomes. They do **not** explicitly discuss the favourite–longshot bias, and they use last-trade prices with no formal liquidity filter.
  - ⚠️ **Framing note for the presentation:** don't claim DKW "never tested it". Say they give **suggestive, distribution-level evidence** and that we provide a **formal, contract-level test**: longshot controls, a covariance-with-risk test, time variation, and an ML measure of size and timing.
- **Piazzesi & Swanson (2008), JME.** Fed funds futures are biased forecasts. Their excess returns are predictable by business-cycle variables (countercyclical risk premia), so futures-implied rates must be risk-adjusted. **We apply the same design to Kalshi.**
- **Bürgi, Deng & Whelan (2025/26), "Makers and Takers: The Economics of the Kalshi Prediction Market".** Covers 300k+ Kalshi contracts. They find a clear **favourite–longshot bias**: cheap contracts win much less often than their price implies, and the pattern is stronger for takers than makers. **This is the main confound for our project.** A bad-state tail is usually also a longshot.
- Background: Wolfers & Zitzewitz (2006) on reading prediction-market prices as probabilities; Snowberg & Wolfers (2010) on the longshot bias as misperception vs. risk-love; Kitsul & Wright (2013) on option-implied inflation densities and pricing kernels; Jackwerth (2000) on the pricing-kernel puzzle.

**Our contribution in one line:** a direct test of whether macro prediction markets embed a *systematic-risk* premium as distinct from a *behavioural* longshot bias. We use the futures risk-premium design of Piazzesi–Swanson plus an ML measure of its size and timing.

---

## 3. Research design & theory

### 3.1 Core quantity

For a binary contract with price *p* ∈ [0,1], observed at horizon *h* before resolution, and outcome *y* ∈ {0,1}:

> **premium = p − y**, averaged over contracts (the excess return to a buyer is −premium = y − p)

If prices are unbiased probabilities, the average premium is zero: in each price bin, realised frequency ≈ price. If bad-state contracts carry an insurance-style premium, their average premium is positive, and larger than for good-state contracts.

### 3.2 Why insurance implies a positive premium

With a stochastic discount factor $m$ (ignoring the small interest Kalshi pays on balances), a contract paying $1 if event $A$ occurs has price

$$
p = \frac{\mathbb{E}^P[m \cdot \mathbf{1}_A]}{\mathbb{E}^P[m]} = \pi + \frac{\mathrm{Cov}^P(m, \mathbf{1}_A)}{\mathbb{E}^P[m]}, \qquad \pi \equiv \Pr^P(A)
$$

- If $A$ is a **bad state** (marginal utility high, $\mathrm{Cov}(m, \mathbf{1}_A) > 0$), then $p > \pi$: the contract is **insurance**, and $\mathbb{E}[p - \mathbf{1}_A] > 0$.
- With the market return as SDF proxy ($m \approx a - b R_m$): $p - \pi \approx -\tfrac{b}{\mathbb{E}[m]}\mathrm{Cov}(R_m, \mathbf{1}_A)$. **The premium should scale with how negatively the event correlates with stocks** (H3a).

### 3.3 What counts as a "bad" outcome

We report two definitions, plus a variant:
1. **Ex ante (main):** Fed hike (hawkish decision); CPI above a threshold.
   - *Variant, relative to expectations:* a contract is bad if its payoff state is above the pre-event Kalshi median (rate or CPI). This matters in the 2024–25 cutting cycle, when "no cut" was the hawkish outcome.
2. **Market-based (robustness):** an outcome that coincides with falling equities, e.g. the S&P 500 return on the release day conditional on the outcome. Noisy with few events, so it is used as a robustness check, and also to **validate** that definition 1 really picks bad states (Stage 5).

### 3.4 Separating risk premium from longshot bias (H2)

| Pattern | Longshot bias predicts | Risk premium predicts |
|---|---|---|
| Cheap **hawkish/hot** tail | overpriced | overpriced |
| Cheap **dovish/cool** tail (same price) | overpriced | **fairly priced or underpriced** |
| Cheap contract on **weather/sports** (no systematic risk) | overpriced | fairly priced |
| Premium varies with VIX / stock–event beta | no | **yes** |

The **tail-symmetry test** (same market, same price level, opposite tails) and the **non-financial placebo** (same platform, same price level, zero systematic risk) are our cleanest identification tools.

### 3.5 Honest limit

There will be **tens of independent events, not thousands** (about 38 FOMC meetings and 56 CPI releases). The simple regression is the headline result and the ML model describes the pattern. We report **event-block bootstrap** confidence intervals and cluster everything by event.

---

## 4. Pipeline

Each stage is **one function in `pipeline.py`** and **one section in `pipeline_outline.ipynb`**.

| # | Stage | Output | Owner |
|---|---|---|---|
| 0 | Setup and config | environment, shared constants (dates, horizons, filters, seeds) | P1 |
| 1 | Event calendar (FOMC statement 14:00 ET, CPI 08:30 ET; flag irregular events such as CPI disrupted by the Oct–Nov 2025 shutdown; regime labels) | events table | P2 |
| 2 | Kalshi ingestion: series (incl. legacy tickers), events, markets, candles, trades; live + historical endpoints | raw + clean tables | P1 |
| 3 | Polymarket ingestion: Fed/CPI and Bitcoin markets, price history, trades | raw + clean tables | P4 |
| 4 | Macro, rates & market data: FRED/ALFRED, S&P 500, VIX, MOVE, Cleveland nowcast, Bloomberg if available, BTC options | raw + clean tables | P3 (BTC options: P4) |
| 5 | Outcomes and bad-state labels: first-release CPI, Fed target range, Kalshi `result`, equity reaction (validation), badness betas | outcomes, labels | P2 |
| 6 | Harmonise: one schema, UTC timestamps, YES-equivalent prices, ladder markets turned into distributions, implied moments | contracts, prices | P1 |
| 7 | Panel: one row per contract × horizon (60d, 30d, 14d, 7d, 1d, 1h before resolution) | analysis panel | P1 |
| 8 | Core test: premium by bad/good, horizon and price bin; logit calibration regression; longshot controls (bins, symmetry, placebo) | tables, figures | P2 |
| 9 | Premium & risk: risk interactions, Piazzesi–Swanson regressions, rates co-movement | tables, figures | P3 |
| 10 | ML: size and timing of overpricing | mispricing estimates, importance plots, change points | P4 |
| 11 | Extension: Polymarket Bitcoin vs option-implied probabilities | comparison | P4 |
| 12 | Live tests: Nov 10 CPI (from candles), Dec 9 FOMC, Dec 10 CPI | live-test table/slide | P1 (capture) / P4 (scoring) |
| 13 | Robustness, figures, slides | final deck, report | all |

```mermaid
flowchart LR
    subgraph Ingest
        K[Kalshi API<br/>live + historical]
        P[Polymarket APIs<br/>Gamma / CLOB / Data]
        F[FRED / ALFRED]
        M[S&P 500, VIX, MOVE]
        C[Cleveland Fed nowcast]
        O[BTC options<br/>e.g. Deribit]
    end
    subgraph Build
        R[(data/raw<br/>as received)]
        E[1 Event calendar]
        L[5 Outcomes &<br/>bad labels]
        H[6 Harmonise &<br/>implied distributions]
        PN[(7 Panel:<br/>contract × horizon)]
    end
    subgraph Analyse
        A1[8 Core test +<br/>longshot controls]
        A2[9 Premium & risk,<br/>PS regs, rates]
        A3[10 ML: size & timing]
        A4[11 BTC vs options]
    end
    subgraph Deliver
        LT[12 Live tests]
        D[13 Figures, slides,<br/>report]
    end
    K & P & F & M & C & O --> R --> E --> L --> H --> PN
    PN --> A1 --> A2 --> A3 --> D
    PN --> A4 --> D
    A3 --> LT --> D
```

### Conventions
- Timestamps in **UTC**; event times defined in ET and converted. Watch the DST change: US clocks changed on 1 Nov 2026, so 08:30 ET = 14:30 Rome and 14:00 ET = 20:00 Rome for the remaining 2026 events.
- Prices are probabilities in [0,1]; a NO trade at price q is stored as a YES trade at 1 − q.
- **Raw API responses are saved as received and never edited** (cached on disk; never re-download what is already in `data/raw`).
- **No look-ahead:** each price is observed strictly before the resolution it predicts. CPI outcomes use the **first-release** value, not the revised one. Rolling quantities (badness betas, ML features) use past data only.
- Ladder markets ("CPI above k" for several k): enforce that probabilities decrease in k before differencing into bucket probabilities.
- **Stale prices:** ignore a contract whose last trade is older than a set window (baseline 24h; test 6h and 72h). As a second filter, drop observations with a bid–ask spread > 10¢.

---

## 5. Data sources

All API details come from public documentation. The Kalshi endpoints below are documented but **not yet smoke-tested by us**. **First task (17–22 Nov), a smoke test:** download one Kalshi CPI market, one Polymarket Fed market and one FRED series, and check where Bitcoin option history can come from.

### 5.1 Overview

| Data | Source | Cost | Status |
|---|---|---|---|
| Fed/CPI contracts, prices, trades | Kalshi public API | Free | ⚠️ endpoints documented (5.2); verify history depth, legacy tickers, rate limits |
| Fed/CPI/Bitcoin contracts | Polymarket APIs (Gamma, CLOB, Data) | Free | ⚠️ verify; fine-grained history for resolved markets may be short; possible geoblocking |
| Weather/sports contracts (placebo) | Kalshi public API | Free | ⚠️ verify series tickers |
| First-release CPI, Fed target range, yields, S&P 500, VIX, business-cycle series | FRED / ALFRED | Free (API key) | OK |
| MOVE index | Yahoo Finance `^MOVE` | Free | ⚠️ verify |
| CPI nowcast benchmark | Cleveland Fed | Free | ⚠️ bulk download unclear |
| Economist consensus, fed funds futures-implied probabilities | Bloomberg | Paid | Check whether Bocconi gives access |
| Bitcoin options (extension) | e.g. Deribit public API | Free | ⚠️ historical option chains may not be available |
| Uncertainty indices | policyuncertainty.com | Free | OK |

### 5.2 Kalshi (core)

- **API base:** `https://api.elections.kalshi.com/trade-api/v2` (public market-data GETs need no key; see the [docs](https://docs.kalshi.com)).
- **Live vs. historical tiers.** Kalshi partitions old settled markets, candlesticks, and trades into separate historical endpoints. Call `GET /historical/cutoff` first, then:
  - `GET /series/{series_ticker}`, `GET /events?series_ticker=...&with_nested_markets=true`: metadata (never partitioned)
  - `GET /markets` / `GET /historical/markets`: market list, strikes, `result`, settlement time
  - `GET /series/{s}/markets/{t}/candlesticks` / `GET /historical/markets/{t}/candlesticks`: OHLC of yes-bid, yes-ask, and trade price, plus volume and open interest (`period_interval` = 1, 60, or 1440 min)
  - `GET /historical/trades`: trade-level data, including **taker side** (needed for the maker/taker extension)
- **Series to pull** (verify exact tickers via `/series`; older contracts use **legacy tickers without the `KX` prefix**, so build a mapping table):

| Concept | Series (current) | Contract structure | Use |
|---|---|---|---|
| Fed decision | `KXFEDDECISION` | Mutually exclusive bins: cut >25, cut 25, hold, hike 25, hike >25 | **Primary FOMC test** (from ~May 2023) |
| Fed target rate | `KXFED` | Cumulative "upper bound above X%" strikes | FOMC 2022–23 coverage; implied expected rate |
| CPI MoM | `KXCPI` | Cumulative "above X%" strikes, 0.1 pp grid | **Primary CPI test** (from 2021) |
| CPI YoY / Core | `KXCPIYOY`, core equivalents | Cumulative strikes | Robustness |
| Placebo (no systematic risk) | e.g. `KXHIGHNY` (NYC daily high temperature), other weather series | Cumulative strikes/bins | Longshot-bias benchmark |
| Optional | Recession, unemployment, payrolls, GDP | Various | Alternatives (Section 9) |

- **Outcome variable:** use each market's Kalshi `result` field. It is the payoff by construction, so the settlement source can't be mismatched. Cross-check against BLS first releases (ALFRED) and Fed statements.
- **Known data gap:** the **October 2025 CPI was never published** because of the federal shutdown. Check how those Kalshi markets settled and **exclude them**.

### 5.3 Macro, rates & financial series

| Variable | Source | Series / ticker | Role |
|---|---|---|---|
| Fed target range | FRED | `DFEDTARU`, `DFEDTARL` | Realised FOMC outcome |
| EFFR, SOFR | FRED | `EFFR`, `SOFR` | Rates co-movement |
| 2y, 3m Treasury | FRED | `DGS2`, `DGS3MO`, `DTB4WK` | Rates co-movement (free substitute for futures) |
| Fed funds futures | Bloomberg (if Bocconi has access): `FF1`–`FF6 Comdty`, `WIRP` | – | Futures-implied path; PS-style premium comparison |
| CPI (real-time vintages) | ALFRED / BLS release text | `CPIAUCSL`, `CPILFESL` | First-release values (Kalshi settles on the initial release) |
| CPI nowcast (P-measure benchmark) | Cleveland Fed Inflation Nowcasting | daily MoM/YoY | Physical-probability benchmark; CPI surprise |
| Consensus | Bloomberg (if available) | ECO survey medians | CPI surprise (alternative) |
| Stocks | FRED `SP500` / Yahoo `^GSPC` | daily | Bad-state validation, betas |
| Volatility | FRED `VIXCLS`; Yahoo `^MOVE` | daily | Risk-state variables |
| Business cycle (PS 2008) | FRED | `PAYEMS` (growth), `CFNAI`, `T10Y3M`, `BAA10Y`, `NFCI` | Predictive regressions |
| Uncertainty | policyuncertainty.com | EPU / monetary-policy EPU | Risk-state variable |

### 5.4 Polymarket & Bitcoin options (extension)
- **Polymarket:** Gamma API (market metadata), CLOB `prices-history` (price series), Data API (trades). Pull Fed-decision and CPI markets (cross-platform check) and **BTC price-threshold markets** ("BTC above $X on date D").
- **Bitcoin options:** e.g. Deribit public API. Current chains are free. Historical chains for expired options may not be. If they aren't available, run a **forward snapshot panel**: the scheduled workflow (Section 11.3) records Polymarket BTC prices and the Deribit chain together from now until December.

### 5.5 Sample size, roughly
- FOMC: about **38 meetings** from Jan 2022 to Oct 2026, × 4–6 bins/strikes, × 6 horizons. `KXFEDDECISION` starts ~May 2023; use `KXFED` for 2022–23.
- CPI: about **56 releases** (minus Oct 2025), × ~8–12 strikes, × 6 horizons.
- **Effective independent observations = number of events, not rows.** Cluster and bootstrap at the event level.

---

## 6. Methodology, stage by stage

### Stage 1 — Event calendar
Build the events table with every FOMC decision (14:00 ET) and CPI release (08:30 ET) from 2022 to 2026. Include the realised outcome, the Kalshi event ticker(s), irregular-event flags, and a regime label: hiking 2022–23 / holding / cutting 2024–25 / hiking again from Sep 2026 (the Fed raised to 3.75–4.00% on 16 Sep 2026 and held on 28 Oct with two dissents in favour of a hike).

### Stage 6 — Prices → probabilities
- **Price measure (default):** daily close of the bid–ask **midpoint**, with last trade as a fallback. Robustness: last trade (DKW's choice) and volume-weighted price. Apply the stale-price and spread filters from the Conventions.
- **Cumulative strikes → bins:** $q(\text{bin}_j) = p(\text{above } K_j) - p(\text{above } K_{j+1})$, after enforcing monotonicity (mode-outward rule as in DKW, or isotonic regression).
- **Normalise** mutually exclusive bins so they sum to 1, and record the raw sum (overround) as a variable.
- **Implied moments:** $\mathbb{E}^Q[\text{rate}_e]$, $\mathbb{E}^Q[\text{CPI}_e]$, variance, skew, and tail mass above/below the median.

### Stage 5 — Bad-state labels and validation
- Apply the definitions in Section 3.3.
- **Validation (crucial, since it is the "insurance" premise):** regress the S&P 500 return on the announcement day on the surprise (realised minus Kalshi median). Expect negative coefficients for hawkish and hot surprises. In 2026, the S&P 500 fell on several Fed decision days. Estimate this **by regime** and on a **rolling** basis: the stock–inflation-surprise correlation is not constant, and that time variation is itself a test of H3.
- **Contract "badness beta":** $\beta_i^{bad} = \mathrm{Cov}(R_m, \mathbf{1}_{A_i}) / \mathrm{Var}(R_m)$ on resolution days, estimated on **past events only**.

### Stage 8 — Core test (H1–H2)
1. **Reliability tables / diagrams:** mean price vs. realised frequency by price bin (0–5¢, 5–10¢, …, 95–100¢), split by bad, good, and placebo contracts. Add Brier score and log loss by state.
2. **Logit calibration regression (headline):**

$$
\mathrm{logit}\Pr(y_{i,e,h}=1) = a + b\,\mathrm{logit}(p_{i,e,h}) + c\,\text{Bad}_i + d\,\text{Bad}_i \times \mathrm{logit}(p_{i,e,h})
$$

   Perfect calibration means $a=0, b=1, c=d=0$. Overpriced bad states show up as $c < 0$ (and/or $d \neq 0$). Standard errors are clustered by event, with event-block bootstrap CIs.
3. **Premium regression with longshot controls:**

$$
\text{premium}_{i,e,h} = p_{i,e,h} - y_{i,e} = \alpha + \beta\,\text{Bad}_i + \sum_k \gamma_k \mathbf{1}[p \in \text{bin}_k] + \delta' X_{e,h} + \varepsilon_{i,e,h}
$$

   Price-bin fixed effects absorb the longshot curve, so **β > 0 is the bad-state premium at a given price level**.
4. **Tail-symmetry test:** restrict to tails (p < 30¢) and compare hawkish vs. dovish tails, and hot vs. cool tails, at the same price.
5. **Placebo diff-in-diff:** pool macro and weather contracts and interact Bad × Macro. The weather longshot curve is the "pure behavioural" benchmark.
6. Report the premium **gross and net** of fees (taker fee ≈ $\lceil 0.07 \cdot P(1-P) \rceil$ per contract; check the current schedule) and half-spread.

### Stage 9 — Premium & risk, rates co-movement (H3–H4)
- **Risk interactions:**

$$
\text{premium}_{i,e,h} = \alpha + \beta_1 \text{Bad}_i + \beta_2\,\text{Bad}_i \times Z_{t-h} + f(p) + \varepsilon
$$

  with $Z$ ∈ {VIX, MOVE, rolling stock–surprise beta, $\beta_i^{bad}$, horizon $h$, tail indicator, regime dummies}. **Horizon profile:** the premium at 60d / 30d / 14d / 7d / 1d / 1h. H3 predicts it shrinks toward resolution.
- **Piazzesi–Swanson analogue** (event level):

$$
\underbrace{\mathbb{E}^Q_{t-h}[\text{rate}_e] - \text{rate}_e}_{rx_{e,h}} = a + b' z_{t-h} + u_{e,h}
$$

  with $z$ = payroll growth, CFNAI, term spread, credit spread, VIX, NFCI. Do the same for CPI. Questions: (i) is $a \neq 0$ (an average premium)? (ii) does $z$ predict $rx$ (a time-varying premium)? (iii) does the premium grow with $h$?
- **Rates co-movement:** regress daily $\Delta \mathbb{E}^Q_{Kalshi}[\text{rate}_{next}]$ on $\Delta$DGS2, $\Delta$SOFR and $\Delta$ futures-implied rate (if Bloomberg is available), with rolling correlations. **CPI-day event study:** how much does the Kalshi FOMC hike probability move per 0.1 pp CPI surprise, compared with the 2y yield? If futures data are available, compare the PS-style futures premium with the Kalshi premium over the same meetings.

### Stage 10 — ML: size and timing (H5)
1. **Model:** gradient boosting (LightGBM/XGBoost, **monotone constraint on price**) of the outcome given price and covariates: time to resolution, volume, spread, open interest, event type, bad label, tail indicator, $\beta^{bad}$, VIX, MOVE, overround, regime. Baselines: the raw price, and a logistic regression with price splines.
2. **Validation:** **leave-one-event-out or rolling-origin cross-validation, never random splits.** Rows from the same event must never appear in both train and test. Metric: out-of-sample Brier and log loss vs. raw price. *If adding the risk features improves on the price-only model, prices are not sufficient statistics and risk adjustment is needed.*
3. **Estimated mispricing** = price − predicted probability. Plot it over calendar time, horizon, VIX and state.
4. **Interpretation:** SHAP values / importance plots, especially the Bad × VIX and Bad × horizon interactions.
5. **"When does it appear?"** Run change-point detection (`ruptures` PELT / Bai–Perron) on the monthly average bad-state mispricing, and look at the horizon profile.
6. With tens of events, ML **describes** the pattern; the simple regression is the headline. Keep models small and regularised.

### Stage 11 — Extension: Polymarket BTC vs. options (HX)
- Pair each Polymarket "BTC above $K on date D" contract with the option-implied probability at the same strike and expiry. Digital ≈ −∂C/∂K (Breeden–Litzenberger), approximated by a tight call spread or by N(d₂) from a smoothed implied-volatility smile.
- Option prices are **risk-neutral by construction**. If Polymarket prices match them, PM traders price risk like option markets. With realised outcomes, compare both against realised frequencies (premium = p − y for each).
- Match timestamps carefully (BTC trades 24/7), and settle on the same reference price/time as the Polymarket rules.

---

## 7. Live out-of-sample tests

| Date (ET) | Rome time | Event | What we do |
|---|---|---|---|
| **Tue 10 Nov 2026, 08:30** | 14:30 | October 2026 CPI | Not captured live (no snapshot was running). Score it from historical candlesticks at T-1d and T-1h as an **illustration only**: no orderbook depth, and not pre-registered. Report raw vs. risk-adjusted distribution and the outcome. |
| **Mon–Tue 7–8 Dec** | – | **Our presentation** | Present a *pre-registered* risk-adjusted probability for Dec 9, before the outcome is known. |
| **Wed 9 Dec 2026, 14:00** | 20:00 | FOMC (with projections) | A hike is live (see Stage 1). Score raw vs. adjusted. |
| **Thu 10 Dec 2026, 08:30** | 14:30 | November 2026 CPI | Second CPI live point. Add to the final submission on 11 Dec. |

Procedure:
1. **Freeze the model at the analysis freeze (Wed 2 Dec)**: git tag `v-analysis-freeze`, with the spec written in `docs/preregistration.md`. No re-fitting after that date.
2. A scheduled GitHub Action (Section 11.3) snapshots orderbooks and prices for the live events, because historical candlesticks do not keep full orderbook depth.
3. Report the raw Kalshi probability, the risk-adjusted probability, the realised outcome, and the Brier/log loss of each. **One event proves nothing statistically.** Present it as an illustration, not as evidence.

---

## 8. Open pipeline decisions

Settle these at **Gate 1 (Mon 23 Nov)**; settle the "bad" definitions at **Gate 2 (Thu 26 Nov)**. Log every choice in `docs/decisions.md`.

| Decision | Options | Recommended default |
|---|---|---|
| Price measure | last trade / mid / VWAP | **Mid**, with last trade as a robustness check |
| Horizons | 60d, 30d, 14d, 7d, 1d, 1h | Main: **7d**; others in the horizon profile |
| FOMC contract type | `KXFEDDECISION` bins / `KXFED` cumulative | Decision bins from 2023; `KXFED` for 2022–23 |
| Bad-state definition | ex ante / relative to median / market-based | **Ex ante (main)**; relative-to-median variant; market-based as robustness and validation |
| Stale/liquidity filter | last trade 6h / 24h / 72h; spread cap | **24h** and spread ≤ 10¢; 6h/72h as robustness |
| Longshot control | price bins / splines / placebo / symmetry | **All** (main: bins; identification: symmetry + placebo) |
| Rates benchmark | Bloomberg futures / FRED 2y & SOFR | Check Bloomberg access **this week**; FRED fallback |
| CPI surprise baseline | Kalshi median / Cleveland nowcast / Bloomberg | Kalshi median; Cleveland as robustness |
| Extension | BTC vs options / alternatives in Section 9 | **BTC vs options** if Gate 1 passes; otherwise I + B or C |
| Scope | FOMC + CPI only / + labour, GDP, recession | **FOMC + CPI** |

---

## 9. Extension & alternative directions

**Planned extension:** Polymarket Bitcoin contracts vs. option-implied probabilities (Stage 11). If historical option chains are unavailable at Gate 1, use a forward snapshot panel (shorter sample, labelled descriptive) or switch to an alternative below.

| ID | Idea | What it adds | Effort | Payoff |
|---|---|---|---|---|
| **X** | *Planned:* **Polymarket BTC vs. options** | Direct comparison of PM prices with risk-neutral probabilities from a mature derivatives market | Medium–High (data risk) | High |
| **B** | **Kalshi pricing kernel.** Physical density from the Cleveland Fed nowcast (with an error model) vs. Kalshi's Q-density. The ratio $m(x) = q(x)/p(x)$ across CPI bins should **increase in inflation** if hot prints are bad states. | Visual of "risk-neutral vs. physical"; links to the pricing-kernel puzzle | Medium | **High** |
| **C** | **Kalshi vs. Polymarket** on the same Fed decisions. Different clienteles (US-regulated/fees vs. crypto-native). If both overprice hawkish outcomes equally, that points to risk; if only one does, to clientele or microstructure. | Separates risk from platform effects | Medium | Medium–High |
| **D** | **Maker vs. taker premium on bad-state contracts** (trade-level `taker_side`). Do the better-informed makers *sell* insurance and earn the premium? | Mechanism; ties to Bürgi et al. | Medium | Medium |
| **E** | **Hedging-demand flows:** do volume and open interest in bad-state contracts rise when VIX rises or after equity drawdowns? | Direct evidence of insurance demand | Low | Medium |
| **F** | **Recession contract as the purest insurance asset.** Compare with the SPF probability of decline and with yield-curve probit probabilities. | The cleanest "bad state" | Low–Medium | Medium |
| **G** | **Extend to unemployment and payrolls.** DKW flag overstated odds of higher unemployment. | More events and power | Medium | Medium |
| **H** | **Price discovery:** do Kalshi FOMC probabilities lead or lag the 2y yield and futures (Granger tests; intraday on CPI days)? | Ties to "central banks watch these" | Medium | Medium |
| **I** | **Regime comparison:** 2022–23 hiking vs. 2024–25 cutting vs. 2026 re-hiking. Does the "bad" tail flip, and does the premium follow it? | A natural experiment for H3 | Low | **High** |

**Suggested scope:** core + I (nearly free) + X. If X fails Gate 1, do B or C instead.

---

## 10. Repository structure

### Current layout (single-file pipeline)

```
finance-big-data-project/
├── README.md
├── pipeline_outline.ipynb      # skeleton, one section per stage (0–13)
├── pipeline.py                 # shared code: download helper, scoring/calibration,
│                               # one function per stage; CLI: uv run python pipeline.py --help
├── pyproject.toml              # dependencies (uv)
├── uv.lock                     # exact versions, commit together with pyproject.toml
├── .python-version
├── .env.example                # FRED_API_KEY=...
├── .gitignore                  # data/ contents, .env, .venv
├── data/                       # git-ignored
│   ├── raw/{kalshi,polymarket,fred,market,cleveland,options}/   # as received, never edited
│   ├── interim/                # cleaned per-source tables
│   ├── processed/              # events.parquet, panel.parquet
│   └── live/                   # snapshots from the scheduled workflow
├── docs/
│   ├── data_notes/             # one note per dataset: source, coverage, known problems (owner + reviewer)
│   ├── decisions.md            # dated log of pipeline choices
│   └── preregistration.md      # live-test spec, frozen 2 Dec
├── reports/
│   ├── figures/
│   ├── tables/
│   └── slides/
├── tests/                      # small checks on fixtures (optional but recommended)
│   └── samples/                # tiny committed fixtures
└── .github/workflows/
    ├── ci.yml
    └── live_snapshot.yml
```

**Suggested `pipeline.py` layout** (mirrors Section 4):
`get_json()` / `cache_raw()` (download helper with backoff) · `brier()`, `log_loss()`, `reliability_table()`, `ladder_to_bins()` (scoring/calibration) · `stage_01_calendar()`, `stage_02_kalshi()`, …, `stage_13_figures()` · a `main()` with subcommands such as `fetch`, `panel`, `analysis`, `figures`, `snapshot`, `all`.

**If `pipeline.py` grows too large** (roughly > 1,000 lines), split it into a package without changing the stage functions: `src/pmrisk/{io,build,analysis,viz}/`. Do this only if needed.

### Processed panel schema (`data/processed/panel.parquet`)

| column | type | description |
|---|---|---|
| `event_id` | str | e.g. `FOMC_2026-12-09`, `CPI_2026-11-10` |
| `event_type` | cat | FOMC / CPI / PLACEBO / BTC |
| `source` | cat | kalshi / polymarket |
| `market_ticker` | str | market identifier |
| `strike_or_bin` | float/str | strike level or bin label |
| `horizon` | cat | 60d / 30d / 14d / 7d / 1d / 1h |
| `obs_ts_utc` | timestamp | price observation time |
| `price_mid`, `price_last`, `bid`, `ask`, `spread` | float | YES-equivalent, in [0,1] |
| `last_trade_age_h` | float | for the stale-price filter |
| `volume_5d`, `open_interest` | float | liquidity |
| `q_bin` | float | normalised implied bin probability |
| `bad_exante`, `bad_relmedian`, `bad_market` | bool | the bad-state definitions |
| `tail` | cat | lower / centre / upper |
| `beta_bad_rolling` | float | ex-ante badness beta |
| `outcome` | {0,1} | from Kalshi `result` / Polymarket resolution |
| `premium`, `premium_net` | float | p − y (gross / net of fees + ½ spread) |
| `vix`, `move`, `epu`, `regime`, … | | state variables, dated ≤ `obs_ts_utc` |

---

## 11. Workflows

### 11.1 Git conventions
- `main` is protected. **One branch per person** (or per feature, e.g. `p1/kalshi-historical`), with a **pull request into `main` and one review before merge**.
- One GitHub Issue per task; Project board with columns *Backlog → In progress → Review → Done*.
- Commit messages: `feat:`, `fix:`, `data:`, `docs:`, `refactor:`.
- **Never commit data or secrets.** Share processed parquet files through a shared Drive folder if needed. Commit only tiny fixtures in `tests/samples/`.
- Tags: `v-data-freeze` (29 Nov), `v-analysis-freeze` (2 Dec, also the live-test freeze), `v-presentation` (7 Dec), `v-final` (11 Dec).

### 11.2 CI — `.github/workflows/ci.yml`

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - run: uv sync --frozen
      - run: uv run ruff check pipeline.py tests
      - run: uv run python pipeline.py --help
      - run: uv run pytest -q
```
Add `ruff` and `pytest` as dev dependencies (`uv add --dev ruff pytest`). Useful tests: bins sum to 1, the ladder CDF is monotone, NO→YES conversion, and no feature dated after `obs_ts_utc`.

### 11.3 Live data capture — `.github/workflows/live_snapshot.yml`
Snapshots Kalshi orderbooks/prices for the live events (Section 7). It also records Polymarket BTC markets and the Deribit option chain as the forward panel for the extension if historical chains are unavailable.

```yaml
name: live-snapshot
on:
  schedule:
    - cron: "*/30 * * * *"      # every 30 min (UTC; GitHub may delay runs)
  workflow_dispatch:
jobs:
  snap:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - run: uv sync --frozen
      - run: uv run python pipeline.py snapshot --out data/live/
      - uses: actions/upload-artifact@v4
        with: { name: live-${{ github.run_id }}, path: data/live/ }
```
Enable it by **Wed 2 Dec**, before the 9 Dec FOMC (this week already if P4 needs the forward BTC panel). Disable it after 10 Dec. As a backup, also run `snapshot` manually from a laptop at T-1d and T-1h, because scheduled Actions can be delayed at busy times.

### 11.4 Reproducibility
- `uv run python pipeline.py all` = fetch → panel → analysis → figures. Every figure in the slides must be reproducible from the repo.
- Set seeds in the config constants. `uv.lock` pins versions.
- Respect API rate limits: exponential backoff and the raw-response cache.

---

## 12. Team, timeline & presentation

### Roles (assign names at the kickoff)

Each person owns **one data stage and one analysis stage end to end**, presents their own results, and takes one team chore. The workload is roughly equal: P1 has the hardest data engineering but no heavy econometrics; P2 has the headline test with lighter data work (outcomes come mostly from Kalshi's `result`); P3 has many small regressions on clean data; P4 has ML plus the riskiest extension.

| Role | Name | Data | Analysis | Slides | Chore |
|---|---|---|---|---|---|
| **P1: Kalshi & panel** | _tbd_ | Stage 2 Kalshi ingestion (live + historical, legacy-ticker map, weather placebo series); Stage 6 harmonise (mid prices, filters, ladder → buckets); Stage 7 panel | Stage 12 live capture (snapshots for 9–10 Dec) | Data & pipeline; live test | Stage 0 config, CI, repo hygiene |
| **P2: Outcomes & core test** | _tbd_ | Stage 1 event calendar; Stage 5 outcomes, bad labels, equity validation, badness betas | Stage 8: reliability tables, logit calibration, premium regression with price bins, tail symmetry, placebo DiD (**H1–H2**); shared event-block bootstrap helper | Theory & bad states; core result | `docs/decisions.md`, runs the Gates |
| **P3: Macro & risk** | _tbd_ | Stage 4 FRED/ALFRED, S&P 500, VIX, MOVE, EPU, 2y, SOFR, business-cycle series, Cleveland nowcast | Stage 9: risk interactions, horizon profile, Piazzesi–Swanson regressions, rates co-movement, regime comparison (**H3–H4**, idea I) | Premium & risk; Kalshi vs. rates | Slide template, timed run-throughs |
| **P4: ML & extension** | _tbd_ | Stage 3 Polymarket BTC + Deribit options (feasibility first); `make_fake_panel()` | Stage 10 ML: LightGBM, leave-one-event-out CV, SHAP, change points (**H5**); Stage 11 extension; risk-adjusted Dec 9 call and live scoring | When it appears (ML); BTC extension | `docs/preregistration.md`, `pipeline.py all` |

**How we avoid blocking on the panel (P1 is the critical path):**
1. The panel schema in Section 10 is **locked at the kickoff**. Changes after that go through `docs/decisions.md`.
2. P4 pushes `make_fake_panel()` (synthetic rows in the exact schema) on day one. P2, P3 and P4 write and debug their analysis code on it and switch to the real panel when it lands.
3. P2 delivers the event calendar first, because P1 needs event times to cut the horizons. P3's and P4's data sources depend on nobody, so they start at once.

Each person writes a short note in `docs/data_notes/` for their dataset (source, coverage, known problems). Someone else reviews it.

### Timeline (updated Tue 17 Nov 2026; full-time work starts Mon 23 Nov)

The original plan (kickoff 6 Nov) slipped. The fixed dates are the presentation (7–8 Dec), the live events (9–10 Dec) and the submission (11 Dec), so the build and analysis phases are compressed into two weeks.

| Dates | Milestone | Who |
|---|---|---|
| **17–22 Nov** (light week) | Put names on P1–P4. Everyone: `uv sync`, `.env` with `FRED_API_KEY`, and a **smoke test of their own source** (one Kalshi CPI market, one FRED series, Polymarket BTC + Deribit). Ask the professor about Bloomberg access and the exact deliverable. P2 drafts the calendar. P4 checks whether historical Deribit chains exist; if not, starts the forward snapshot now or plans for fallback B/C. | All |
| **Mon 23 Nov: Kickoff + Gate 1** | Lock the panel schema and the Section 8 decisions. Go/no-go on history depth per block and on the BTC extension. P4 pushes `make_fake_panel()`. | All |
| **Tue 24 Nov** | Event calendar on `main` | P2 |
| 23–26 Nov | Kalshi pulls + harmonise (P1); outcomes, bad labels, equity validation (P2); macro data (P3); Polymarket/Deribit pulls (P4). Analysis code written against the fake panel. Data notes written and reviewed. | All |
| **Thu 26 Nov: Gate 2** | **v0 panel on real data** (CPI, 7d horizon). Enough events per type? Agree the "bad" definitions (incl. equity validation result). Final go/no-go on the extension. | All |
| **Sun 29 Nov: Data freeze** | Full panel: FOMC + CPI + placebo, all horizons. Tag `v-data-freeze`. | P1 |
| 30 Nov – 2 Dec | Core test, premium & risk, ML, extension on the real panel. Live snapshot workflow enabled. | P2, P3, P4 / P1 |
| **Wed 2 Dec: Analysis freeze** | Tag `v-analysis-freeze`. Dec 9 call pre-registered in `docs/preregistration.md`. No re-fitting after this. | P4 |
| 3–6 Dec | Thu 3: each person drafts their own two slides. Fri 4: deck assembled. **Sat 5 and Sun 6: two timed run-throughs (≤ 20 min)**, mock Q&A, prepare our questions for other groups. | All (P3 leads) |
| **7–8 Dec** (+ two other days TBD) | Presentation (attendance mandatory) | All |
| Tue 8 Dec (T-1d) / Wed 9 Dec 19:00 Rome (T-1h) | Manual snapshot from a laptop as a backup to the scheduled workflow | P1 |
| Wed 9 Dec (20:00 Rome) / Thu 10 Dec (14:30 Rome) | Score the FOMC and CPI live points; update the live-test slide and report | P1, P4 |
| **Fri 11 Dec** | Submission deadline per the slides ("Friday 11/12"). Confirm the exact deliverable and date with the professor. Tag `v-final`. | All |

### Minimum viable project vs. stretch goals
- **MVP (by data freeze + analysis freeze):** FOMC + CPI panel → reliability tables by state → logit and premium regressions with price bins and tail symmetry → PS regression → one rates co-movement figure → Nov 10 CPI scored from historical candles (illustration only; it was not captured live or pre-registered).
- **Stretch:** placebo DiD, ML mispricing + SHAP + change points, BTC vs. options (or B/C), regime comparison (I), Dec 9/10 live points, maker/taker split.
- **If we fall behind, cut in this order:** maker/taker split → change points → BTC extension (fall back to B or C, or drop) → ML SHAP. Never cut the tail-symmetry test: it is our main identification.

### Grading (from the lecture slides)
**40%** presentation, **40%** project quality, **20%** answers to questions *and our own questions to other groups*.

### Slides (~10–12, 20 min)
1. Hook chart ("Central banks read Kalshi as probabilities. Should they?")
2. Question
3. Related work and contribution (DKW framing note!)
4. Data and pipeline
5. Bad outcomes and the premium: theory (insurance → Q ≠ P; longshot confound) + equity validation
6. Core result: reliability by state + regression with longshot controls
7. Premium and risk: VIX, beta, horizon, regimes; Kalshi vs. rates markets
8. When it appears (ML)
9. Bitcoin vs. options (extension)
10. Live test: pre-registered Dec 9 FOMC call (+ Nov 10 CPI from candles as an illustration)
11. Robustness and limits
12. Conclusion and **two questions for the audience**

---

## 13. Risks & fallbacks

| Risk | Why it matters | Fallback / mitigation |
|---|---|---|
| **Too few events** for robust ML and inference (~90 events) | Row-level t-stats overstate significance | Pool strikes within events, cluster by event, event-block / wild-cluster bootstrap; simple regression as the main result, ML as support |
| **Premium is only favourite–longshot bias** | Confounds H1 | H2: price-bin FEs, tail-symmetry (asymmetry across states), weather placebo |
| **"Bad" definition is arbitrary** | Results depend on the label | Report both definitions (+ variant); validate with equity reaction |
| **Peso problem** | Few bad realisations in a short sample (some realised, like the Sep 2026 hike) can create or hide premia | Discuss explicitly; split by regime; rely on symmetry/placebo tests |
| **Stale tail prices** (DKW flag this) | Fake mispricing | Mid prices, 24h staleness window (6h/72h robustness), spread cap |
| **Look-ahead bias** | Badness betas or ML features use future information | Rolling, ex-ante estimation; test that no feature is dated after the price |
| **Settlement mismatch / Oct 2025 CPI not published** | Wrong outcomes | Use Kalshi `result`; cross-check first release; exclude Oct 2025 CPI |
| **Legacy vs. `KX` tickers** | Missing 2022–23 data | Series map in week 1; coverage audit per event |
| **Polymarket Fed/CPI history thin** | Weak cross-platform evidence | Kalshi is the core sample; Polymarket used for Bitcoin and as a case study |
| **No consensus forecast data** | Weaker surprise measure | Use nowcast and model benchmarks, state the limitation |
| **No futures data** | Weaker H4 | 2y/SOFR from FRED; say so |
| **Bitcoin historical options unavailable** | Extension at risk | Forward snapshot panel (shorter sample, labelled descriptive), or switch to B/C |
| **Polymarket geoblocking** | Ingestion fails from Italy | Use the public read-only data endpoints; run pulls from GitHub Actions (US runners); check the terms of service |
| **Fees, spreads, Kalshi interest on balances** | "Overpricing" may sit inside the no-arbitrage band | Report gross and net premia; frame as pricing, not trading profits |
| **API rate limits / downtime** | Lost time | Cache raw responses; start pulls in week 1 |

---

## 14. Definition of done & deliverables

**Definition of done**
- Hypotheses written before results; results reported against them, **including nulls**.
- Every figure has a title, labelled axes, N and source.
- Event-clustered inference everywhere.
- A limitations slide.
- Each teammate can explain every slide.

**Deliverables checklist**
- [ ] Clean repo; `uv run python pipeline.py all` reproduces every figure and table
- [ ] `docs/data_notes/*`, `docs/decisions.md`, `docs/preregistration.md`
- [ ] Slides (PDF + source), presented 7–8 Dec
- [ ] Short report if required (question, theory, data, results, live tests, limitations); confirm the format with the professor
- [ ] Live-test update (Dec 9 FOMC, Dec 10 CPI) added before submission
- [ ] Final package to the professor by **Fri 11 Dec 2026** (repo link + tag `v-final`, slides PDF, report PDF)

---

## 15. Working rules
- Never commit data or secrets (`data/` contents and `.env` are git-ignored).
- One branch per person, pull request into `main`, one review before merge.
- Pull before you start working: `git pull`, then `uv sync`.
- Add packages only with `uv add`; commit `pyproject.toml` and `uv.lock` together.
- Shared logic goes in `pipeline.py`; the notebook only calls it and shows results.

---

## 16. References

- Bürgi, C., Deng, W., & Whelan, K. (2025/2026). *Makers and Takers: The Economics of the Kalshi Prediction Market.* CEPR DP 20631 / CESifo WP 12122.
- Diebold, F. X., Gunther, T. A., & Tay, A. S. (1998). Evaluating density forecasts. *International Economic Review*.
- Diercks, A. M., Katz, J. D., & Wright, J. H. (2026). *Kalshi and the Rise of Macro Markets.* FEDS 2026-010, Federal Reserve Board; NBER WP 34702.
- Jackwerth, J. C. (2000). Recovering risk aversion from option prices and realized returns. *Review of Financial Studies*.
- Kitsul, Y., & Wright, J. H. (2013). The economics of options-implied inflation probability density functions. *Journal of Financial Economics*.
- Piazzesi, M., & Swanson, E. T. (2008). Futures prices as risk-adjusted forecasts of monetary policy. *Journal of Monetary Economics*.
- Snowberg, E., & Wolfers, J. (2010). Explaining the favorite–long shot bias: Is it risk-love or misperceptions? *Journal of Political Economy*.
- Wolfers, J., & Zitzewitz, E. (2006). Interpreting prediction market prices as probabilities. NBER WP 12200.
- Kalshi API documentation: https://docs.kalshi.com (incl. the *Historical data* guide).
