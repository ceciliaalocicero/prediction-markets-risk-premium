# Team plan: roles and timeline

*Updated Tue 17 Nov 2026. This replaces the roles and timeline in README section 12, which still assume a 6 Nov kickoff.*

Group: Cecilia Lo Cicero, Sara Pulidori, Alissa Sharuda, Nico Visentin.

Fixed dates: presentation **7–8 Dec** (attendance mandatory) · live FOMC **9 Dec** and CPI **10 Dec** · submission **Fri 11 Dec**. Full-time work starts **Mon 23 Nov**.

---

## 1. Roles

The original split overloaded one person (calendar, outcomes, FRED, labels, core test and PS regressions, H1–H4) and left another with only Polymarket, the thinnest dataset. In the new split, **each person owns one data stage and one analysis stage end to end**, presents their own results, and takes one team chore. Everyone gets some fiddly data work and some real econometrics or ML, and everyone can answer questions on results they produced themselves.

| Role | Name | Data | Analysis | Slides | Chore |
|---|---|---|---|---|---|
| **P1: Kalshi & panel** | _tbd_ | Stage 2 Kalshi ingestion (live + historical, legacy-ticker map, weather placebo series); Stage 6 harmonise (mid prices, filters, ladder → buckets); Stage 7 panel | Stage 12 live capture (snapshots for 9–10 Dec) | Data & pipeline; live test | Stage 0 config, CI, repo hygiene |
| **P2: Outcomes & core test** | _tbd_ | Stage 1 event calendar; Stage 5 outcomes, bad labels, equity validation, badness betas | Stage 8: reliability tables, logit calibration, premium regression with price bins, tail symmetry, placebo DiD (**H1–H2**); shared event-block bootstrap helper | Theory & bad states; core result | `docs/decisions.md`, runs the Gates |
| **P3: Macro & risk** | _tbd_ | Stage 4 FRED/ALFRED, S&P 500, VIX, MOVE, EPU, 2y, SOFR, business-cycle series, Cleveland nowcast | Stage 9: risk interactions, horizon profile, Piazzesi–Swanson regressions, rates co-movement, regime comparison (**H3–H4**, idea I) | Premium & risk; Kalshi vs. rates | Slide template, timed run-throughs |
| **P4: ML & extension** | _tbd_ | Stage 3 Polymarket BTC + Deribit options (feasibility first); `make_fake_panel()` | Stage 10 ML: LightGBM, leave-one-event-out CV, SHAP, change points (**H5**); Stage 11 extension; risk-adjusted Dec 9 call and live scoring | When it appears (ML); BTC extension | `docs/preregistration.md`, `pipeline.py all` |

**Why it's balanced (rough effort units):**
- **P1 ≈ 10:** the hardest data engineering (two API tiers, legacy tickers, ladders), but no heavy econometrics.
- **P2 ≈ 9.5:** the headline test, with lighter data work, since outcomes come mostly from Kalshi's `result` field.
- **P3 ≈ 9:** many small regressions on clean data.
- **P4 ≈ 10:** ML plus the riskiest extension.

**Matching people to roles:** P1 should be comfortable with APIs and pandas, P2 with regressions, P3 with macro-finance and time series, and P4 with ML. P1 is the critical path, so give it to whoever is most confident pulling data.

### Stage owners

| # | Stage | Owner |
|---|---|---|
| 0 | Setup and config | P1 |
| 1 | Event calendar | P2 |
| 2 | Kalshi ingestion | P1 |
| 3 | Polymarket ingestion (BTC) | P4 |
| 4 | Macro, rates & market data | P3 (BTC options: P4) |
| 5 | Outcomes and bad-state labels | P2 |
| 6 | Harmonise | P1 |
| 7 | Panel | P1 |
| 8 | Core test (H1–H2) | P2 |
| 9 | Premium & risk, rates co-movement (H3–H4) | P3 |
| 10 | ML: size and timing (H5) | P4 |
| 11 | Extension: Polymarket BTC vs. options | P4 |
| 12 | Live tests | P1 (capture) / P4 (scoring) |
| 13 | Robustness, figures, slides | all |

## 2. How we avoid waiting on each other

Everyone needs P1's panel, so:
1. **The panel schema (README section 10) is locked at the kickoff.** Changes after that go through `docs/decisions.md`.
2. **P4 pushes `make_fake_panel()` on day one:** synthetic rows in the exact schema. P2, P3 and P4 write and debug their analysis code on it and switch to the real panel when it lands.
3. **P2 delivers the event calendar first**, because P1 needs event times to cut the horizons. P3's and P4's data sources depend on nobody, so they start at once.

Each person writes a short note in `docs/data_notes/` for their dataset (source, coverage, known problems). Someone else reviews it.

## 3. Timeline

| Dates | Milestone | Who |
|---|---|---|
| **17–22 Nov** (light week) | Put names on P1–P4. Everyone: `uv sync`, `.env` with `FRED_API_KEY`, and a **smoke test of their own source** (one Kalshi CPI market, one FRED series, Polymarket BTC + Deribit). Ask the professor about Bloomberg access and the exact deliverable. P2 drafts the calendar. P4 checks whether historical Deribit chains exist; if not, starts the forward snapshot now or plans for fallback B/C. | All |
| **Mon 23 Nov: Kickoff + Gate 1** | Lock the panel schema and the README section 8 decisions. Go/no-go on history depth per block and on the BTC extension. P4 pushes `make_fake_panel()`. | All |
| **Tue 24 Nov** | Event calendar on `main` | P2 |
| 23–26 Nov | Kalshi pulls + harmonise (P1); outcomes, bad labels, equity validation (P2); macro data (P3); Polymarket/Deribit pulls (P4). Analysis code written against the fake panel. Data notes written and reviewed. | All |
| **Thu 26 Nov: Gate 2** | **v0 panel on real data** (CPI, 7d horizon). Enough events per type? Agree the "bad" definitions (incl. equity validation result). Final go/no-go on the extension. | All |
| **Sun 29 Nov: Data freeze** | Full panel: FOMC + CPI + placebo, all horizons. Tag `v-data-freeze`. | P1 |
| 30 Nov – 2 Dec | Core test, premium & risk, ML, extension on the real panel. Live snapshot workflow enabled. | P2, P3, P4 / P1 |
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
- **We are about 11 days behind the original plan**, and every stage in `pipeline.py` is still a stub. The BTC extension is the first big item to drop if we slip further.
- **P3's work (Stages 4 and 9) has no section in `pipeline_outline.ipynb` yet.** P3 adds one when they start.
