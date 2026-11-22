# Team plan: roles and timeline

*Updated Sun 22 Nov 2026 with the progress made so far (see "Status" below). This replaces the roles and timeline in README section 12, which still assume a 6 Nov kickoff.*

Group: Cecilia Lo Cicero, Sara Pulidori, Alissa Sharuda, Nico Visentin.

Fixed dates: presentation **7–8 Dec** (attendance mandatory) · live FOMC **9 Dec** and CPI **10 Dec** · submission **Fri 11 Dec**. Full-time work starts **Mon 23 Nov**.

---

## Status (Sun 22 Nov)

**Done (Nico, 18 Nov, branch `p1/data-ingestion`, not yet merged into `main`):**
- **Download scripts** in `scripts/`: Kalshi macro (Fed, CPI, payrolls, unemployment, GDP; daily candles), Kalshi BTC (`KXBTCD`; hourly candles), Kalshi weather placebo (NYC, Chicago, Miami, Austin; hourly candles), Deribit BTC option trades + DVOL, FRED/ALFRED (~30 series + first releases), FOMC meeting calendar.
- **Cleaning notebook** `notebooks/p1_data_cleaning.ipynb`: exact strikes, exclusions (Oct 2025 CPI, never-traded contracts), **true release times** from ALFRED and the FOMC calendar (Kalshi's `close_time` is often wrong), mid prices with spread ≤ 10¢, ladder checks.
- **v0 macro panel** `data/processed/macro_panel.parquet`: FOMC + CPI + jobs + GDP, horizons **30d / 7d / 1d**, with `premium`, `bad_exante`, `bad_relmedian`, implied median and `tail`.
- **Figure** `reports/figures/kalshi_vs_official_calendar.png`.
- Raw data is git-ignored and **shared through Drive**.

**Not done yet:**
- Notebook sections still TODO: 5b bad-state beta (plan written, models A–E), 6 BTC panel, 7 Deribit risk-neutral probabilities, 8 FRED state-variable merge. Weather is downloaded but not cleaned.
- Horizons **60d, 14d and 1h** are missing, because the macro candles are daily (1h needs hourly candles).
- Missing data: **Polymarket** (no script), **MOVE**, **Cleveland nowcast**, monthly monetary-policy EPU, Kalshi trades (maker/taker), Bloomberg (access still unknown).
- **No analysis code yet:** every stage in `pipeline.py` is still a stub, and the cleaning logic lives in the notebook.
- Not created yet: `docs/` (`decisions.md`, `data_notes/`, `preregistration.md`), `.env.example`, `.github/workflows/` (CI, **live snapshot**), `make_fake_panel()`.

---

## 1. Roles

The original split overloaded one person (calendar, outcomes, FRED, labels, core test and PS regressions, H1–H4) and left another with only Polymarket, the thinnest dataset. In the new split, **each person owns one data stage and one analysis stage end to end**, presents their own results, and takes one team chore. Everyone gets some fiddly data work and some real econometrics or ML, and everyone can answer questions on results they produced themselves.

| Role | Name | Data | Analysis | Slides | Chore |
|---|---|---|---|---|---|
| **P1: Kalshi & panel** | Nico Visentin (confirm at kickoff) | Stage 2 Kalshi ingestion (live + historical, legacy-ticker map, weather placebo series); Stage 6 harmonise (mid prices, filters, ladder → buckets); Stage 7 panel | Stage 12 live capture (snapshots for 9–10 Dec) | Data & pipeline; live test | Stage 0 config, CI, repo hygiene |
| **P2: Outcomes & core test** | _tbd_ | Stage 1 event calendar; Stage 5 outcomes, bad labels, equity validation, badness betas | Stage 8: reliability tables, logit calibration, premium regression with price bins, tail symmetry, placebo DiD (**H1–H2**); shared event-block bootstrap helper | Theory & bad states; core result | `docs/decisions.md`, runs the Gates |
| **P3: Macro & risk** | _tbd_ | Stage 4 FRED/ALFRED, S&P 500, VIX, MOVE, EPU, 2y, SOFR, business-cycle series, Cleveland nowcast | Stage 9: risk interactions, horizon profile, Piazzesi–Swanson regressions, rates co-movement, regime comparison (**H3–H4**, idea I) | Premium & risk; Kalshi vs. rates | Slide template, timed run-throughs |
| **P4: ML & extension** | _tbd_ | Stage 3 Polymarket BTC + Deribit options (feasibility first); `make_fake_panel()` | Stage 10 ML: LightGBM, leave-one-event-out CV, SHAP, change points (**H5**); Stage 11 extension; risk-adjusted Dec 9 call and live scoring | When it appears (ML); BTC extension | `docs/preregistration.md`, `pipeline.py all` |

**Why it's balanced (rough effort units):**
- **P1 ≈ 10:** the hardest data engineering (two API tiers, legacy tickers, ladders), but no heavy econometrics.
- **P2 ≈ 9.5:** the headline test, with lighter data work, since outcomes come mostly from Kalshi's `result` field.
- **P3 ≈ 9:** many small regressions on clean data.
- **P4 ≈ 10:** ML plus the riskiest extension.

**Matching people to roles:** P1 should be comfortable with APIs and pandas, P2 with regressions, P3 with macro-finance and time series, and P4 with ML. P1 is the critical path, so give it to whoever is most confident pulling data.

**Overlap to sort out at the kickoff:** P1's branch already contains work that belongs to other roles: the FRED/ALFRED script (P3, Stage 4), the FOMC calendar and release dates (P2, Stage 1), the bad-state beta plan (P2, Stage 5) and the Deribit + Kalshi BTC pulls (P4, Stages 3–4). Each owner takes over their piece from Nico's code instead of starting again.

### Stage owners

| # | Stage | Owner | Status (22 Nov) |
|---|---|---|---|
| 0 | Setup and config | P1 | 🟡 `uv` env done; `.env.example`, CI, `docs/` missing |
| 1 | Event calendar | P2 | 🟡 FOMC calendar + ALFRED release dates exist; turn them into `events.parquet` |
| 2 | Kalshi ingestion | P1 | 🟢 Macro, BTC, weather downloaded; trades and hourly macro candles not pulled |
| 3 | Polymarket ingestion (BTC) | P4 | 🔴 Not started; Kalshi BTC pulled instead (decide at Gate 1) |
| 4 | Macro, rates & market data | P3 (BTC options: P4) | 🟢 FRED/ALFRED + Deribit done; MOVE, Cleveland nowcast, monthly EPU, Bloomberg missing |
| 5 | Outcomes and bad-state labels | P2 | 🟡 Outcomes, `bad_exante`, `bad_relmedian` done; `bad_market` / badness beta TODO |
| 6 | Harmonise | P1 | 🟡 Done for macro; BTC, weather, Deribit TODO |
| 7 | Panel | P1 | 🟡 v0 `macro_panel.parquet` (30d/7d/1d); schema gaps vs. README section 10 |
| 8 | Core test (H1–H2) | P2 | 🔴 Not started |
| 9 | Premium & risk, rates co-movement (H3–H4) | P3 | 🔴 Not started |
| 10 | ML: size and timing (H5) | P4 | 🔴 Not started |
| 11 | Extension: BTC (Kalshi or Polymarket) vs. options | P4 | 🔴 Raw data in; analysis not started |
| 12 | Live tests | P1 (capture) / P4 (scoring) | 🔴 No snapshot workflow yet |
| 13 | Robustness, figures, slides | all | 🟡 One figure (release calendar) |

## 2. How we avoid waiting on each other

Everyone needs P1's panel, so:
1. **The panel schema (README section 10) is locked at the kickoff.** Start from the columns of the v0 `macro_panel.parquet` and add what's missing (`volume_5d`, `q_bin`, `bad_market`, `beta_bad_rolling`, `premium_net`, state variables). Changes after that go through `docs/decisions.md`.
2. **P4 pushes `make_fake_panel()` on day one:** synthetic rows in the exact schema. P2, P3 and P4 write and debug their analysis code on it and switch to the real panel when it lands. The v0 macro panel can already be used to check the code.
3. **The event calendar is mostly there** (FOMC calendar + ALFRED release dates in P1's notebook). P2 turns it into the events table. P3's and P4's remaining data sources depend on nobody, so they start at once.

Each person writes a short note in `docs/data_notes/` for their dataset (source, coverage, known problems). Someone else reviews it. Everyone needs the raw data from Drive in `data/raw/` to run the notebook.

## 3. Timeline

| Dates | Milestone | Who |
|---|---|---|
| **17–22 Nov** (light week) | ✅ Kalshi, FRED/ALFRED, Deribit and FOMC calendar pulled; v0 macro panel built (Nico). Still open: names on P2–P4, smoke tests for Polymarket, asking the professor about Bloomberg and the exact deliverable. | All |
| **Mon 23 Nov: Kickoff + Gate 1** | Confirm roles. Review `p1/data-ingestion` and merge it into `main` via PR. Lock the panel schema and the README section 8 decisions, plus: which horizons (60d/14d/1h need more data), Kalshi BTC vs. Polymarket BTC, label for big Fed cuts. Go/no-go on the BTC extension. Create `docs/`. P4 pushes `make_fake_panel()`. | All |
| **Tue 24 Nov** | Event calendar (`events.parquet`) on `main`, built from the FOMC calendar + ALFRED dates | P2 |
| 23–26 Nov | P1: clean the weather placebo, hourly candles if we keep 1h, move cleaning code into `pipeline.py`. P2: bad-state beta (notebook 5b) → `bad_market`. P3: MOVE, Cleveland nowcast, monthly EPU. P4: BTC panel + Deribit risk-neutral probabilities (Polymarket only if we keep it). Analysis code written against the fake / v0 panel. Data notes written and reviewed. | All |
| **Thu 26 Nov: Gate 2** | v0 panel already exists → check it: enough events per type? Agree the "bad" definitions (incl. equity validation result). Final go/no-go on the extension. | All |
| **Sun 29 Nov: Data freeze** | Full panel: FOMC + CPI + placebo, agreed horizons, state variables merged. Tag `v-data-freeze`. **Live snapshot workflow running.** | P1 |
| 30 Nov – 2 Dec | Core test, premium & risk, ML, extension on the real panel. | P2, P3, P4 / P1 |
| **Wed 2 Dec: Analysis freeze** | Tag `v-analysis-freeze`. Dec 9 call pre-registered in `docs/preregistration.md`. No re-fitting after this. | P4 |
| 3–6 Dec | Thu 3: each person drafts their own two slides. Fri 4: deck assembled. **Sat 5 and Sun 6: two timed run-throughs (≤ 20 min)**, mock Q&A, prepare our questions for other groups. | All (P3 leads) |
| **7–8 Dec** (+ two other days TBD) | Presentation | All |
| Tue 8 Dec (T-1d) / Wed 9 Dec 19:00 Rome (T-1h) | Manual snapshot from a laptop as a backup to the scheduled workflow | P1 |
| Wed 9 Dec (20:00 Rome) / Thu 10 Dec (14:30 Rome) | Score the FOMC and CPI live points; update the live-test slide and report | P1, P4 |
| **Fri 11 Dec** | Submission. Confirm the exact deliverable with the professor. Tag `v-final`. | All |

Git tags: `v-data-freeze` (29 Nov), `v-analysis-freeze` (2 Dec, also the live-test freeze), `v-presentation` (7 Dec), `v-final` (11 Dec).

## 4. Scope

- **MVP (by the freezes):** FOMC + CPI panel → reliability tables by state → logit and premium regressions with price bins and tail symmetry → PS regression → one rates co-movement figure → Nov 10 CPI scored from historical candles.
- **Stretch:** placebo DiD, ML mispricing + SHAP + change points, BTC vs. options (or B/C), regime comparison (I), Dec 9/10 live points, maker/taker split.
- **If we fall behind, cut in this order:** maker/taker split → change points → BTC extension (fall back to B or C, or drop) → ML SHAP. **Never cut the tail-symmetry test:** it is our main identification.

## 5. Things to know

- **Nov 10 CPI:** no snapshot was running, so it was not captured live or pre-registered. Score it from Kalshi's historical candlesticks (no orderbook depth) and present it as an illustration only.
- **The data side has caught up** (Kalshi, FRED/ALFRED, Deribit pulled; v0 macro panel built), but **the analysis has not started** and every stage in `pipeline.py` is still a stub. The BTC extension is still the first big item to drop if we slip.
- **Release times:** never use Kalshi's `close_time` as the announcement time. 2021 Fed contracts close two days early, and some markets stayed open after the release. Use `release_ts_utc` from the panel.
- **The live snapshot is the most time-critical missing piece:** it has to run before 9–10 Dec and can't be redone afterwards.
- **P3's work (Stages 4 and 9) has no section in `pipeline_outline.ipynb` yet.** P3 adds one when they start.
