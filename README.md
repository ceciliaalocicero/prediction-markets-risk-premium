# Do prediction markets price financial risk like financial markets do?

Final project, *Finance with Big Data* (Bocconi, 20598).
Group: Cecilia Lo Cicero, Sara Pulidori, Alissa Sharuda, Nico Visentin.

Contents of this repo:
- `README.md`: this file (context and pipeline)
- `pipeline_outline.ipynb`: the skeleton we fill in, section by section
- `pipeline.py`: all shared code in one file (download helper, scoring and calibration functions, one function per pipeline stage); the notebook calls it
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

---

## 1. Project context

**Question.** Do prediction markets price financial risk like financial markets do?

Kalshi and Polymarket let people bet on macro outcomes, such as whether the Fed will hike or whether CPI will come in above a given level. A contract that pays $1 if the event occurs is commonly read as a crowd-sourced probability. In financial markets, though, prices are not pure probabilities: when an event hurts investors (a rate hike that makes stocks fall), people pay extra for assets that pay off in that case, because they work like insurance. So "bad-event" assets end up priced above the true chance of the event.

We ask whether the same happens in prediction markets: **are contracts on bad economic outcomes (Fed hikes, high inflation) priced above how often those outcomes actually occur?**

**Starting point.** Diercks, Katz & Wright (2026), "Kalshi and the Rise of Macro Markets" (Federal Reserve, FEDS 2026-010). They find Kalshi forecasts are accurate and note that prices may overstate the chance of bad outcomes, but do not test it.

**Contribution.** A direct test of that overpricing, plus a machine-learning model that measures **how large** it is and **when** it appears.

**Extension.** Compare Polymarket's Bitcoin price contracts with option-implied probabilities.

**Practical meaning.** Can prediction-market prices be trusted at face value, or must we adjust for risk, as for any other financial asset?

## 2. Research design

**Core quantity.** For a binary contract with price *p* in [0,1], observed some time before resolution, and outcome *y* ∈ {0,1}:

> premium = p − y, averaged over contracts

If prices are unbiased probabilities the average premium is zero (in each price bin, realised frequency ≈ price). If bad-state contracts carry an insurance-style premium, their average premium is positive, and larger than for good-state contracts.

**What is a "bad" outcome.** We report two definitions:
1. *Ex ante:* Fed hike, CPI above a threshold.
2. *Market-based:* an outcome that coincides with falling equities (e.g. S&P 500 return on the release day, conditional on the outcome). Noisy with few events, so used as a robustness check.

**Hypotheses (written before looking at results).**
- H1: the average premium is positive for bad-state contracts and about zero for good-state contracts.
- H2: the premium is larger far from resolution and for tail outcomes, and shrinks as resolution approaches.
- H3: part of any premium is a favourite–longshot bias, not risk aversion; we check whether the bias differs across bad and good states, not only across price levels.

**Methods.**
- Reliability tables: mean price vs realised frequency by price bin, split by bad/good.
- Logit regression of the outcome on logit(price), with a `bad` dummy and its interaction; standard errors clustered by event.
- ML model (gradient boosting) of the outcome given price and covariates (time to resolution, volume, event type, bad label, VIX, regime). Estimated mispricing = price − predicted probability. Validated with leave-one-event-out or rolling-origin cross-validation, never random splits.
- **Limit to state honestly:** there will be tens of independent events, not thousands. The ML model describes the pattern; the simple regression is the headline result. Report event-block bootstrap confidence intervals.

## 3. Pipeline

| # | Stage | Output |
|---|---|---|
| 0 | Setup and config | environment, shared constants |
| 1 | Event calendar (FOMC statement 14:00 ET, CPI 08:30 ET; flag irregular events such as CPI disrupted by the Oct–Nov 2025 shutdown) | events table |
| 2 | Kalshi ingestion: series, events, markets, trades/candles | raw + clean tables |
| 3 | Polymarket ingestion: Fed/CPI and Bitcoin markets, price history, trades | raw + clean tables |
| 4 | Outcomes and "bad-state" labels: first-release CPI, Fed target range, equity reaction | outcomes, labels |
| 5 | Harmonise: one schema, UTC timestamps, YES-equivalent prices, ladder markets turned into distributions | contracts, prices |
| 6 | Panel: one row per contract × horizon (30d, 7d, 1d, 1h before resolution) | analysis panel |
| 7 | Core test: premium by bad/good, by horizon, by price bin; clustered regression | tables, figures |
| 8 | ML: size and timing of overpricing | mispricing estimates, importance plots |
| 9 | Extension: Polymarket Bitcoin vs option-implied probabilities | comparison |
| 10 | Robustness, figures, slides | final deck |

**Conventions.**
- Timestamps in UTC; event times defined in ET and converted.
- Prices are probabilities in [0,1]; a NO trade at price q is stored as a YES trade at 1 − q.
- Raw API responses are saved as received and never edited.
- No look-ahead: each price is observed strictly before the resolution it predicts; CPI outcomes use the first-release value, not the revised one.
- Ladder markets ("CPI above k" for several k): enforce that probabilities decrease in k before differencing into bucket probabilities.
- Stale prices: ignore a contract whose last trade is older than a set window (baseline 24h; test 6h and 72h).

## 4. Data sources

| Data | Source | Cost | Status |
|---|---|---|---|
| Fed/CPI contracts, prices, trades | Kalshi public API | Free | ⚠️ verify endpoints, history depth, rate limits |
| Fed/CPI/Bitcoin contracts | Polymarket APIs (Gamma, CLOB, Data) | Free | ⚠️ verify; fine-grained history for resolved markets may be short; possible geoblocking |
| First-release CPI, Fed target range, yields, S&P 500 | FRED / ALFRED | Free (API key) | OK |
| CPI nowcast benchmark | Cleveland Fed | Free | ⚠️ bulk download unclear |
| Economist consensus, futures-implied probabilities | Bloomberg | Paid | Check whether Bocconi gives access |
| Bitcoin options (extension) | e.g. Deribit public API | Free | ⚠️ historical option chains may not be available |

All API details come from public documentation and have **not** been verified yet. The first task is a smoke test: download one Kalshi CPI market, one Polymarket Fed market, one FRED series, and check where Bitcoin option history can come from.

## 5. Team and timeline

Four roles (assign names in the first meeting):

| Role | Data phase | Analysis phase |
|---|---|---|
| P1: Kalshi | Kalshi ingestion, ladder → distribution, quality checks | premium tables for Fed and CPI |
| P2: Polymarket | Polymarket ingestion, mapping to Kalshi buckets where possible | Bitcoin contracts (extension) |
| P3: Outcomes and core test | calendar, first-release CPI, Fed outcomes, bad labels | regression with bad interaction, H1–H3 |
| P4: ML and integration | structure, QA of all datasets, options-data feasibility | ML model, Bitcoin vs options |

Each person owns their dataset end to end and writes a short note (source, coverage, known problems); someone else reviews it.

| Dates | Milestone |
|---|---|
| 6–8 Nov | Smoke tests on all data sources |
| **11 Nov: Gate 1** | Go/no-go per block: is history deep enough? Is Bitcoin options history available? If not, use a forward snapshot panel or drop the extension |
| 9–20 Nov | Ingestion, calendar, outcomes |
| **20 Nov: Gate 2** | Enough events per type? Agree the "bad" definitions |
| 21–25 Nov | Harmonise, panel. **Data freeze 25 Nov** |
| 21 Nov – 1 Dec | Core test, ML, extension. **Analysis freeze 1 Dec** |
| 2–6 Dec | Slides, two timed run-throughs (≤ 20 min), mock Q&A |
| 7–8 Dec (+ two other days TBD) | Presentation (attendance mandatory) |
| Fri 11 Dec | Submission deadline per the slides ("Friday 11/12"); confirm the exact deliverable and date with the professor |

**Grading (from the lecture slides):** 40% presentation, 40% project quality, 20% answers to questions and our own questions to other groups.

**Slides (~10, 20 min):** hook chart · question · related work and contribution · data and pipeline · bad outcomes and the premium · core result · when it appears (ML) · Bitcoin vs options · robustness and limits · conclusion and two questions for the audience.

## 6. Risks and fallbacks

| Risk | Fallback |
|---|---|
| Too few events for robust ML | Pool strikes within events, cluster by event; simple regression as the main result, ML as support |
| Polymarket Fed/CPI history thin | Kalshi is the core sample; Polymarket used for Bitcoin and as a case study |
| No consensus forecast data | Use nowcast and model benchmarks, state the limitation |
| Bitcoin historical options unavailable | Forward snapshot panel, shorter sample, labelled descriptive |
| "Bad" definition is arbitrary | Report both definitions |
| Premium is only favourite–longshot bias | H3: test asymmetry across states |

## 7. Definition of done
- Hypotheses written before results; results reported against them, including nulls.
- Every figure has a title, labelled axes, N and source.
- Event-clustered inference everywhere.
- A limitations slide.
- Each teammate can explain every slide.

## 8. Working rules
- Never commit data or secrets (`data/` contents and `.env` are git-ignored).
- One branch per person, pull request into `main`, one review before merge.
- Pull before you start working: `git pull`.
