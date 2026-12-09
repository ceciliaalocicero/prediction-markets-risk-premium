# Project status and next steps (Mon 30 Nov 2026)

*Based on Nico's update of 30 Nov and on `notebooks/p1_data_cleaning.ipynb` at commit `06a80c6` (branch `p1/data-ingestion`). This replaces `NICO_PROGRESS.md` (22 Nov), which is now out of date.*

## TL;DR

- **All the data is in.** Everything is on the Drive: Kalshi macro, BTC and weather contracts, Deribit options, Bloomberg, FRED/ALFRED, the FOMC calendar and the S&P 500.
- **The macro side works end to end:** clean panel → which contracts pay in the bad state → first premium test.
- **First answer to our question:** Kalshi macro prices are close to fair. The side that pays in the bad state (the "insurance") is overpriced by **+1.7¢ per $1** on average, 1 day before the release. This is **not significant** (95% interval −2.0 to +5.5¢). We can rule out a large premium (above ~5.5¢), and for the Fed a premium above half a cent.
- **Still open:** the weather placebo (risk or betting bias?), how the premium changes with horizon, risk and regime (H3), rates co-movement (H4), ML (H5), the BTC extension and **the live test, for which nothing has been set up yet**.
- **All the work is on the branch `p1/data-ingestion`**, which is not merged into `main` yet.
- **The presentation is in one week (7–8 Dec).** The plan's analysis freeze is Wed 2 Dec.
- **Three ways to split the remaining work** are in section 5, to choose from on Tuesday. All three keep the BTC extension and ML.

---

## 1. Where we are on the calendar

| Date | Plan | Status |
|---|---|---|
| Sun 29 Nov | Data freeze | 🟢 Macro panel done · 🔴 weather, BTC and Deribit not processed |
| **Wed 2 Dec** | Analysis freeze + Dec 9 call pre-registered | 🔴 At risk: H2–H5 not run, no pre-registration |
| Thu 3 Dec | Each person drafts their own two slides | |
| Fri 4 Dec | Deck assembled | |
| Sat 5 – Sun 6 Dec | Two timed run-throughs (≤ 20 min) | |
| **Mon 7 – Tue 8 Dec** | **Presentation** | |
| Wed 9 Dec, 20:00 Rome | Live FOMC | 🔴 No snapshot running |
| Thu 10 Dec, 14:30 Rome | Live CPI | 🔴 No snapshot running |
| **Fri 11 Dec** | Submission | |

---

## 2. What has been done

### 2.1 Data (on the Drive → copy into `data/raw/`)

| Folder | What it is | Used so far? |
|---|---|---|
| `kalshi/macro/` | Kalshi CPI, core CPI, CPI y/y, payrolls, unemployment, GDP, Fed rate and Fed decision contracts: daily prices and outcomes, from 2021 (~4,100 settled contracts) | ✅ The core of everything |
| `bloomberg/` | Survey median (consensus) and actual values for CPI, core CPI, unemployment, payrolls, GDP and the Fed rate | ✅ Main source of surprises |
| `fred/` | FRED series (rates, VIX, credit spreads, NFCI, EPU…) and ALFRED first releases | ✅ Published values, state variables |
| `fed/` | FOMC meeting calendar | ✅ |
| `market/` | S&P 500 daily prices | ✅ Stock reaction on release days |
| `kalshi/weather/` | Daily high-temperature contracts in NYC, Chicago, Miami and Austin (hourly prices) | ❌ Placebo, not cleaned yet |
| `kalshi/btc/` | Hourly BTC above/below contracts, from 2024 | ❌ Extension, not processed |
| `options/` | Deribit BTC option trades with implied volatility, DVOL | ❌ Extension, not processed |

### 2.2 Cleaning: the macro panel (notebook sections 2–5)

Output: `data/processed/macro_panel.parquet`, with one row per contract and horizon (30d, 7d and 1d before the release).

- **True release time** comes from ALFRED and the FOMC calendar, not from Kalshi's `close_time`. 2021 Fed contracts close two days early, and some markets stayed open after the data came out.
- **Price** = the mid of bid and ask, kept only if bid > 0, ask < 1, the spread is ≤ 10¢, the contract has traded and the quote is at most 3 days old.
- **Exclusions:** Oct 2025 CPI (never published because of the shutdown), contracts that never traded and crossed quotes.
- **Check:** the published values reproduce Kalshi's settlement for all 1,626 "above K" contracts, so the outcomes are right.
- **Limit:** the prices are daily, so "1d" is about 32 h before an 08:30 release, and there is no 1h horizon.

### 2.3 Which contracts pay in the bad state (section 5b)

**Idea:** a contract is **insurance** if it pays when stocks fall. Theory says insurance is priced above its true probability. So for each contract we need to know whether its YES pays in the bad state.

1. **Release table (5b.1).** For every release: the expected value, the published value (ALFRED first release, Fed decision), **surprise = published − Bloomberg consensus**, and the S&P 500 move that day.
   - **Why Bloomberg and not Kalshi:** a surprise measured from Kalshi prices could contain the premium we want to test. In practice the two agree (no systematic gap, correlation 0.86–0.97), so Bloomberg is the cleaner choice and the result doesn't change. The Kalshi version is kept as a robustness check.
   - **Fed:** decisions are almost always fully priced the day before. 93% of Bloomberg Fed surprises are zero.
2. **Hawkish or dovish.** Each surprise is classified once, from the Fed's mandate: hawkish means it pushes the Fed to tighten (higher inflation, stronger jobs or growth, a higher rate). This is fixed in advance, not estimated.
3. **Is hawkish news bad for stocks right now? (5b.2)** Several simple models were compared on how well they predict the S&P reaction out of sample. They are never compared on Kalshi prices, so the choice can't be tuned to the result we test. Models for each release type only worked for CPI, so the chosen model **pools all release types**: S&P reaction = a + b·(hawkish surprise) + c·(hawkish surprise × last known inflation). It beats the past average out of sample (+3.3% out-of-sample R², driven by CPI).
4. **What it shows (5b.3a).** Hawkish news **hurt stocks from mid-2022 to mid-2023**, when inflation was high. The sign **flipped in late 2023**, was small and positive in 2024–25, and is slightly negative again in 2026 as inflation rises toward 4%.
5. **Labels (5b.3b).** Each contract is labelled using only information available the day before:
   - `bad_market` (0/1): does its YES pay in the bad state?
   - `bad_prob` (0–1): the probability that it does. This keeps the uncertainty, which matters because only 30% of the labels are clear-cut.
   - `bad_exante`: the earlier fixed economic rule (a higher rate, higher inflation or higher unemployment is bad).

   The market label and the economic label agree 77% of the time in 2022 but only 44% in 2025, so the results are reported with both.
6. **Robustness.** The results are almost identical with Kalshi surprises instead of Bloomberg ones.

**Side finding:** GDP surprises go the "wrong" way: stronger growth comes with falling stocks ("good news is bad news"). So GDP is not a clean control group, and it only has 20 releases anyway.

### 2.4 First results (section 6)

**6a · Calibration: are Kalshi prices right on average?** Yes. In every price bucket the realised frequency is inside the 95% interval around the price. Overall, the YES is 1.7¢ too expensive (t = 0.97). There is a mild longshot bias for cheap contracts: at ≤ 10¢ they are priced at 4.4¢ but pay 2.8% of the time (t = 1.66).

**6b · Insurance premium: is the bad-state side overpriced?** Measured 1 day before the release, on 1,608 contracts and 140 release days, with standard errors clustered by release day.

| Specification | Premium (¢ per $1) | Significant? |
|---|---|---|
| **Main (b):** price-bucket controls, `bad_market` label | **+1.7** (95%: −2.0 to +5.5) | No |
| Continuous label (`bad_prob`) | +3.1 | No |
| Economic label (`bad_exante`) | +2.5 | No |
| CPI only | +3.1 (95%: −1.8 to +7.9) | No |
| FOMC only | −0.4 (95%: −1.1 to +0.4) | No, a precise zero |

- **The sign is positive in every specification but never significant.** For the Fed, a premium above half a cent is ruled out, which is consistent with Diercks, Katz & Wright (2026).
- **The longshot bias doesn't drive the result:** controlling for the price bucket changes nothing.
- **Tail check (suggestive only, because it was found by looking at the figure):** cheap YES contracts (≤ 10¢) that pay in the bad state are priced at 4.3¢ but pay 1.1% of the time (+3.2¢). However, this rests on only 2 payoffs on 2 days.

**What this means for our story:** so far, Kalshi prices are close to fair probabilities. Any insurance premium is small, and for the Fed it is zero. That is a legitimate result, and the README requires us to report nulls. The remaining tests should check whether it still holds **at longer horizons and in the high-risk 2022–23 regime**, which is where theory predicts the premium is largest.

### 2.5 Figures (`reports/figures/`)

- `kalshi_vs_official_calendar.png`: Kalshi dates compared with the official release dates
- `bad_state_beta.png`: the real-time hawkish beta over time
- `calibration_macro.png`: price vs. realised frequency
- `premium_by_insurance_side.png`: calibration split by which side is the insurance

---

## 3. What is still missing

### By hypothesis

| | Hypothesis | Status | What's missing |
|---|---|---|---|
| **H1** | The bad-state premium is > 0 | 🟡 Tested at 1d: positive, not significant | Runs at **7d (the README's main horizon)** and 30d; logit calibration regression (README Stage 8.2); event-block bootstrap |
| **H2** | Longshot bias vs. risk | 🟡 Price-bucket controls; YES-vs-NO insurance gap +3.4¢ (t = 1.7) | **Weather placebo**: downloaded but not cleaned. It is the cleanest test of H2 |
| **H3** | The premium grows with risk | 🟡 The beta varies over time (5b.3a) | Premium by horizon, by regime and × VIX; Piazzesi–Swanson regressions |
| **H4** | Kalshi co-moves with rates | 🔴 Not started | Daily Kalshi expected Fed rate vs. 2y yield / SOFR (both already downloaded from FRED) |
| **H5** | ML | 🔴 Not started | LightGBM vs. raw price, SHAP; needs the state variables merged (notebook section 9). **Kept** (team decision, 30 Nov) |
| **HX** | BTC vs. options | 🔴 Raw data only (notebook sections 7–8 are `# TODO`) | Kalshi BTC panel and Deribit risk-neutral probabilities. **Kept** (team decision, 30 Nov) |
| **Live** | Dec 9 FOMC, Dec 10 CPI, Nov 10 CPI as an illustration | 🔴 **Nothing set up** | Snapshot script, pre-registration, scoring |

### Repo and admin

- `p1/data-ingestion` is not merged into `main`, and there's no pull request yet.
- Nico is tidying up the Bloomberg part (5b.1d), so some numbers may still move slightly. Two small things to clean in the notebook: a leftover French note ("PAS CONCLUANT DU TOUT…") above 5b.2c, and a rule listed twice in the 5b.2 rules.
- `pipeline.py`: every stage still raises `NotImplementedError`; all the logic is in the notebook.
- Missing files: `docs/` (`decisions.md`, `preregistration.md`, `data_notes/`), `.env.example` and `.github/workflows/`.
- Roles P2–P4 in `TEAM_PLAN.md` still have no names.

---

## 4. Next steps for the team (in priority order)

**Must do (before the slides on Thu 3 Dec)**
1. **Choose one of the three splits in section 5 and put names on it (Tue morning).** The roles are still unassigned.
2. **Get the live snapshot running by Tue 8 Dec at the latest.** It can't be redone after 9–10 Dec. A laptop script run at T-1d and T-1h is the minimum; a GitHub Action is nicer.
3. **Pre-register the Dec 9 call** in `docs/preregistration.md` before the presentation. With an FOMC premium of −0.4¢, the risk-adjusted probability is about the raw Kalshi price. Say so explicitly, because that is itself a result.
4. **Run the 6b test at 7d and 30d.** The README's main horizon is 7d, and H3 says the premium is larger far from resolution.
5. **Weather placebo** (H2).
6. **Merge `p1/data-ingestion` into `main`** after Nico's tidy-up, so new work branches off `main`.
7. **Agree a realistic analysis-freeze date.** Wed 2 Dec is too early for H2–H5 and the BTC extension. Fri 4 Dec is the latest date that still leaves the weekend for run-throughs.

**Should do**
8. Regime split and VIX interaction (H3).
9. One rates co-movement figure and the Piazzesi–Swanson regression (H4; both are in the MVP).
10. Score the Nov 10 CPI from historical prices (as an illustration only).
11. `docs/decisions.md`: write down the choices already made. These are Bloomberg surprises, the pooled hawkish model with λ = 0.97, both labels, Kalshi BTC instead of Polymarket, horizons 30d/7d/1d, and a scope extended to jobs and GDP.

**Also kept (team decision, 30 Nov): the BTC extension (notebook sections 7–8) and ML (H5).** Both are in every option in section 5, each with a minimum version to do first.

**After the presentation:** move the notebook code into `pipeline.py` before the 11 Dec submission. The maker/taker split (a stretch goal) is not planned.

---

## 5. Three ways to split the remaining work

All three options do **everything**: H1–H5, the BTC extension and the live test. They differ in where Nico's time goes, because Nico knows both the data and the results best.

### The work packages

The days are rough guesses for one person.

| Package | What it includes | Minimum version (do this first) | Days: full / min |
|---|---|---|---|
| **Tidy & merge** | Tidy 5b.1d (Bloomberg) and merge `p1/data-ingestion` into `main`. Nico does it on Tuesday morning, in every option | — | 0.5 / 0.5 |
| **Core** (H1) | 6b at 7d and 30d, logit calibration regression (README Stage 8.2), event-block bootstrap, tail-symmetry test | 6b at 7d and 30d + logit regression | 2 / 1.5 |
| **Placebo** (H2) | Clean the weather contracts, calibration by price bucket, compare cheap contracts with macro ones, diff-in-diff | Calibration table vs. macro | 2 / 1.5 |
| **Risk** (H3) | State-variable merge (notebook section 9) as a function in `pipeline.py`, horizon profile, regimes, VIX interaction | State-variable function + horizon profile + regimes | 1.5 / 1 |
| **Rates** (H4) | Daily Kalshi expected Fed rate vs. the 2y yield and SOFR, CPI-day event study, Piazzesi–Swanson regression | One co-movement figure + the PS regression | 2 / 1.5 |
| **ML** (H5) | LightGBM (already installed) with a monotone constraint on price, validated by leaving out one release at a time and compared with the raw price (Brier, log loss); SHAP; change points in the monthly mispricing | LightGBM vs. raw price + SHAP | 2 / 1.5 |
| **BTC panel** (HX) | Notebook section 7: Kalshi BTC contracts, mid price at fixed hours to expiry, outcome | Daily 5pm ET contracts only, not every hourly expiry | 2 / 1.5 |
| **BTC vs. options** (HX) | Notebook section 8: Deribit risk-neutral probability at each Kalshi strike and time; compare Kalshi, options and the realised frequency | N(d₂) using the implied volatility of the nearest Deribit trades and Kalshi's own time to expiry (Deribit options expire at 08:00 UTC, not at 5pm ET), at two fixed times, e.g. 24h and 1h before expiry | 3.5 / 2.5 |
| **Live** | Snapshot script running now, Nov 10 CPI illustration, pre-registered Dec 9 call; the scoring on 9–10 Dec comes after the presentation | Laptop snapshots at T-1d and T-1h + the pre-registration | 2 / 1.5 |
| **Deck** | Template, introduction slides, timed run-throughs, `docs/decisions.md` | — | 1.5 / 1.5 |

**The arithmetic:**
- **Work:** everything in full comes to about 19 person-days; the minimum versions come to about 14.5.
- **Time:** four people from Tue to Fri, minus half a day each to draft slides on Thursday, gives about 14 person-days (13 if someone starts on Wednesday).

So the minimum versions only just fit. **Every package does its minimum version first**, and the rest only if there's time. Saturday morning, before the run-through, is the only buffer.

### Rules for every option

- **The live test has one owner and one backup.** The snapshots can't be redone after 9–10 Dec.
- **Only Nico edits `p1_data_cleaning.ipynb`.** Everyone else works on their own branch, in their own notebook that reads `data/processed/macro_panel.parquet`. That way nobody gets notebook merge conflicts, and nobody waits on anybody.
- **Shared code goes in `pipeline.py`**, starting with the state-variable merge, which both Risk and ML need.
- **Each person presents the slides for their own results** and drafts them on Thu 3 Dec. Everyone must be able to explain every slide (README definition of done), so walk through each other's results at the Saturday run-through.

Slide numbers follow the outline in README section 12: 1 hook · 2 question · 3 related work · 4 data & pipeline · 5 bad states · 6 core result · 7 premium & risk, rates · 8 ML · 9 BTC · 10 live test · 11 robustness & limits · 12 conclusion (written together).

### At a glance

| | **A: keep the plan's roles** | **B: Nico on Bitcoin (recommended)** | **C: two pairs** |
|---|---|---|---|
| Nico works on | The BTC panel and the live snapshots (the data side, as P1 in the plan) | The whole BTC extension | The core result and the live test |
| The macro results are taken over by | P2 | Persons 2 and 3 | Nico stays on them, with Person 2 |
| The BTC extension is done by | Nico (panel) + P4 (options) | Nico | Person 3, with Nico on call |
| Load in days, full versions (Nico / 2 / 3 / 4) | 3.5 / 4 / 5 / **6.5** | **6** / 3.5 / 4 / 5.5 | 4.5 / 3.5 / **5.5** / **5.5** |
| Main risk | P4 is overloaded: options, ML and live scoring | Nico has the most work, and the macro results change hands | Someone new to the data builds the hardest package |

### Option A: keep the plan's roles (P1–P4)

| Person | Packages | Days | Presents |
|---|---|---|---|
| **Nico (P1)** | Tidy & merge, BTC panel, live snapshots | 3.5 | 4 Data & pipeline, 10 Live test (with P4) |
| **P2: core test** | Core, Placebo | 4 | 5 Bad states, 6 Core result, 11 Robustness |
| **P3: risk & rates** | Risk, Rates, Deck | 5 | 1–3 Introduction, 7 Premium & risk; rates |
| **P4: ML & extension** | BTC vs. options, ML, live pre-registration and scoring | 6.5 | 8 ML, 9 BTC, 10 Live test |

Live test: Nico captures the snapshots and P4 pre-registers and scores; each is the other's backup.

- **For:** it matches the plan everyone has read, and Nico keeps the data role.
- **Against:**
  - P4 gets the two hardest packages, on data they haven't used yet.
  - P2 has to learn Nico's 6b code from scratch.
  - Nico's knowledge of the results is used least.
- **Fix if we choose it:** Nico joins P4 on the options package once the BTC panel is done.

### Option B: Nico on Bitcoin (recommended)

**Why:** the BTC extension is the biggest and riskiest package, and it starts from raw data that Nico downloaded. The macro results are already written up in Nico's notebook and saved in `macro_panel.parquet`, so the others can build on them without waiting.

| Person | Packages | Days | Presents |
|---|---|---|---|
| **Nico** | Tidy & merge (Tue morning), BTC panel, BTC vs. options | 6 | 4 Data & pipeline, 5 Bad states, 9 BTC |
| **Person 2: robustness** | Risk, Placebo (the plan in section 6) | 3.5 | 7 Premium & risk (horizons, regimes, VIX), 11 Robustness |
| **Person 3: core & rates** | Core, Rates | 4 | 6 Core result, 7 Kalshi vs. rates |
| **Person 4: ML, live, deck** | ML, Live, Deck | 5.5 | 1–3 Introduction, 8 ML, 10 Live test |

Live test: Person 4 owns it and Person 3 is the backup (both work with the Kalshi Fed contracts).

- **For:**
  - The riskiest package goes to the person who knows the data.
  - Every macro package reads the existing panel, so nobody waits.
  - Person 2 is the lightest slot, which suits someone starting late.
- **Against:** Nico has the most work.
- **Fix:** once the BTC panel exists, Person 2 runs the BTC calibration by price bucket on Friday. It is the same code as the weather placebo.

### Option C: two pairs

| Pair | Person | Packages | Days | Presents |
|---|---|---|---|---|
| **Macro** | Nico | Tidy & merge, Core, Live | 4.5 | 4 Data & pipeline, 5 Bad states, 6 Core result, 10 Live test |
| | Person 2 | Risk, Placebo (the plan in section 6) | 3.5 | 7 Premium & risk, 11 Robustness |
| **Other markets & ML** | Person 3 | BTC panel, BTC vs. options (Nico on call for data questions) | 5.5 | 9 BTC |
| | Person 4 | Rates, ML, Deck | 5.5 | 1–3 Introduction, 7 Kalshi vs. rates, 8 ML |

Within each pair, the two review each other's code. Live test: Nico owns it and Person 2 is the backup.

- **For:**
  - Nico stays on the results Nico knows best.
  - Each pair has a clear theme: how Kalshi prices macro risk, and how Kalshi compares with other markets.
  - Review is built in.
- **Against:** the hardest package goes to someone who has never touched the BTC or Deribit data, so it's the one most likely to slip.
- **Fix:** Person 2 helps with the BTC calibration on Friday.

### Where you fit

Your plan in section 6 is the **Person 2** slot in Options B and C. It's the lightest slot (about 3.5 days), so it works even if you start on Wednesday. If you start on Tuesday, you'll have Friday free to help with the BTC calibration. In Option A, your plan is split between P2 (placebo) and P3 (risk).

### How to choose (10 minutes on the Tuesday call)

1. **Where is Nico most useful this week?** On the Bitcoin data Nico downloaded → **B**. On the macro results → **C**. Following the original plan → **A**.
2. **Who starts late?** Give them the Person 2 slot in B or C.
3. **Who owns the live test, and who is the backup?** Write both names down before ending the call.

---

## 6. Your plan (starting Tue 1 or Wed 2 Dec)

**Recommended track: test how robust the core result is (H2–H3), with horizons, regimes, VIX and the weather placebo.** This is the Person 2 slot in Options B and C of section 5.

Why this track:
- It builds directly on Nico's finished 6b and uses data already on the Drive.
- Nobody owns it yet.
- It gives you two clear slides: the core result, and "is it risk or betting bias?".
- You can work in your own notebook, so there are no merge conflicts with Nico.

Agree it with the team first. If someone else takes it, the other self-contained piece is the live test (6.2).

### 6.1 Day by day

**Day 1 (Tue 1 Dec): setup and catch-up**
```bash
git checkout p1/data-ingestion
git pull                                   # picks up Nico's Bloomberg tidy-up
uv sync
git checkout -b analysis/premium-robustness
```
- Copy the Drive data into `data/raw/` (the folders listed in 2.1).
- Run `notebooks/p1_data_cleaning.ipynb` from top to bottom. It writes `data/processed/macro_panel.parquet`, with the `bad_exante`, `bad_market` and `bad_prob` columns.
- Read the **Reading** cells in sections 5b and 6, and open the four figures.
- Start `notebooks/premium_robustness.ipynb`. It should only **read** `macro_panel.parquet`; don't edit Nico's notebook.
- Copy the 6b main regression (spec (b): insurance side + price-bucket fixed effects, standard errors clustered by release day) into a function, so you can re-run it on any subset.

**Day 2 (Wed 2 Dec): horizons, regimes, risk (H3)**
- **Horizon profile:** run the same 6b specification at 30d, 7d and 1d. Make one table with the premium and its 95% interval by horizon, overall and for CPI and FOMC separately.
- **Regimes:** 2022–23 hiking, 2024–25 cutting, 2026 re-hiking. Theory says the premium should be largest in 2022–23, when hawkish news hurt stocks most.
- **VIX:** take `VIXCLS` from `data/raw/fred/fred_daily_monthly.parquet` on **the day before the price observation**, so there's no look-ahead. Add it as an interaction: premium ~ insurance side + insurance side × VIX + bucket fixed effects.
- Write this state-variable merge as a function in `pipeline.py` (e.g. `add_state_vars(panel)`) and push it early, because the ML package needs it too.
- Run everything with both `bad_market` and `bad_exante`.

**Day 3 (Thu 3 Dec): weather placebo (H2) and slides**
- Load `data/raw/kalshi/weather/kalshi_weather_markets.parquet` and `kalshi_weather_candles.parquet` (hourly prices).
- Apply the same price rules as the macro panel (mid; bid > 0, ask < 1, spread ≤ 10¢; the contract has traded), 1 day before the market closes.
- Build the calibration table with the same price buckets as 6a. This is the **pure betting-bias benchmark**, because temperature has no link to stocks.
- Compare cheap contracts (≤ 10¢). If weather longshots are overpriced as much as macro ones, the macro tail premium is betting bias, not insurance.
- Draft your two slides: (1) the horizon/regime table and (2) placebo vs. macro calibration. Save figures to `reports/figures/` with a title, labelled axes, N and the source.

**Fri 4 Dec:** push your branch, open a pull request into `main`, add your choices to `docs/decisions.md` and help assemble the deck. If you're ahead, run the price-bucket calibration on the BTC panel: it's the same code as the placebo.

**Sat 5 – Sun 6 Dec:** run-throughs. Be ready to explain 6b, since it is the core result, and suggest two questions to ask other groups (they count for 20% of the grade).

**If you start on Wednesday:** on Wed, do Day 1, the horizon profile and the state-variable function (the ML package needs it early). Do the weather placebo on Thu, and the regimes and VIX interaction on Fri.

### 6.2 Alternative: the live test (if nobody else owns it)

1. Write a script (e.g. `scripts/live_snapshot.py`) that saves the price and orderbook of every contract in the Dec 9 FOMC (`KXFED`, `KXFEDDECISION`) and Dec 10 CPI (`KXCPI`, `KXCPICORE`) events, with a timestamp, into `data/live/`. Reuse the request helper from `scripts/fetch_kalshi_macro.py`.
2. Run it regularly from now on, and by hand at T-1d and T-1h:
   - FOMC: Tue 8 Dec 20:00 and Wed 9 Dec 19:00 (Rome)
   - CPI: Wed 9 Dec 14:30 and Thu 10 Dec 13:30 (Rome)
3. Score the Nov 10 CPI from historical prices, as an illustration only.
4. Write `docs/preregistration.md` before 7 Dec. It should define the risk-adjusted probability (Kalshi price − the premium estimated in 6b) and how it will be scored (Brier score, log loss).

---

## 7. Quick glossary

- **Surprise:** published value − Bloomberg consensus.
- **Hawkish / dovish:** news that pushes the Fed to tighten / to ease.
- **Bad state:** an outcome that comes with falling stocks.
- **Insurance side:** the YES or the NO, whichever pays in the bad state.
- **Premium (¢):** the price of the insurance side minus what it paid out, per $1 contract. Positive = overpriced.
- **Out-of-sample R²:** how much better a model predicts new data than the past average. Negative means it does worse.
- **Clustered by release day:** all contracts of one release depend on the same published number, so they count as one independent observation, not many.
