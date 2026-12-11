# Status: Nico's work and what's next

*Written 22 Nov 2026, the day before the kickoff (Mon 23 Nov). Covers everything on GitHub as of today.*

## TL;DR

- Nico pushed **6 commits on 18 Nov** to the branch **`p1/data-ingestion`**. It is **not merged into `main`** and has no pull request yet.
- He wrote **6 download scripts** (Kalshi macro, Kalshi BTC, Kalshi weather, Deribit, FRED/ALFRED, FOMC calendar) and a **cleaning notebook** that already produces a first **macro panel** (`data/processed/macro_panel.parquet`).
- So the Kalshi data side (P1) is well ahead of plan. **Analysis has not started**: every stage in `pipeline.py` is still a stub.
- The raw data is **not on GitHub** (`data/` is git-ignored). It is shared **through Drive**, and you need it to run anything.

---

## 1. What Nico pushed

### Scripts (`scripts/`)

| Script | What it downloads | Saved to |
|---|---|---|
| `fetch_kalshi_macro.py` | Settled contracts + **daily** candles for Fed (`KXFED`, `KXFEDDECISION`), CPI (`KXCPI`, `KXCPIYOY`, `KXCPICORE`, `KXCPICOREYOY`), plus a control group: payrolls, unemployment, GDP | `data/raw/kalshi/macro/` |
| `fetch_kalshi_btc.py` | Kalshi BTC "above/below" contracts (`KXBTCD`, 5pm ET daily since Mar 2024; `--all` gets every hourly expiry) + **hourly** candles | `data/raw/kalshi/btc/` |
| `fetch_kalshi_weather.py` | Weather placebo: daily high temperature in NYC, Chicago (from 2021), Miami, Austin (from 2023) + hourly candles. `--reverse` lets a second laptop download in parallel. | `data/raw/kalshi/weather/` |
| `fetch_deribit.py` | Deribit BTC **option trades** (expiry ≤ 14 days, since Mar 2024), BTC perpetual hourly, DVOL index | `data/raw/options/` |
| `fetch_fred.py` | ~30 FRED series (rates, curve, S&P 500, VIX, credit spreads, NFCI, business cycle, CPI, breakevens, GDP, daily EPU) + **ALFRED first releases** for CPI, core CPI, payrolls, unemployment, GDP | `data/raw/fred/` |
| `fetch_fomc_calendar.py` | FOMC meeting dates scraped from federalreserve.gov | `data/raw/fed/fomc_meetings.csv` |

All Kalshi scripts are resumable: you can stop them and re-run, and they skip what's already downloaded.

### Notebook (`notebooks/p1_data_cleaning.ipynb`)

| Section | Status |
|---|---|
| 0–1 Setup, inventory, exploration | ✅ Done |
| 2 Kalshi macro contracts: strikes, exclusions, **true release times** | ✅ Done |
| 3 Prices at fixed horizons (**30d, 7d, 1d**) | ✅ Done |
| 4 Quality checks (coverage, ladder monotonicity, Fed bins summing to 1) + calendar figure | ✅ Done |
| 5 Build `macro_panel.parquet` (premium, `bad_exante`, `bad_relmedian`, implied median, tail) | ✅ Done |
| 5b Bad-state beta (S&P reaction to surprises, models A–E) | 📝 Plan written, code is `# TODO` |
| 6 Kalshi BTC panel | ❌ TODO |
| 7 Deribit risk-neutral probabilities at Kalshi strikes | ❌ TODO |
| 8 Merge FRED state variables onto the panels | ❌ TODO |

Notebook outputs were cleared before pushing, so you only see results once you run it on the Drive data.

### Figure
`reports/figures/kalshi_vs_official_calendar.png`: every Kalshi event compared with the official BLS/BEA/FOMC release date, flagging the 2025 shutdown, the Oct 2025 CPI that was never published, and markets that closed early or stayed open after the release.

### Data choices Nico already made (worth knowing)
- **Release time is not taken from Kalshi's `close_time`.** 2021 Fed contracts close 2 days early, and some markets stay open after the release. He uses ALFRED release dates and the FOMC calendar instead (08:30 ET for macro data, 14:00 ET for the Fed).
- **Usable price** = mid of bid/ask, with bid > 0, ask < 1, spread ≤ 10¢, contract already traded, and a quote at most 3 days old.
- **Exclusions:** Oct 2025 CPI (never published), contracts that never traded, 1 crossed quote.
- **"Bad" = YES** for higher rates, higher CPI and higher unemployment. Payrolls and GDP are the **control group** (YES = good). For `KXFEDDECISION`: hike = bad, cut = good, hold = neutral. Nico notes that big cuts may deserve a different label.

---

## 2. Gaps vs. the plan (to discuss at the kickoff)

1. **Horizons:** only 30d / 7d / 1d, because the macro candles are daily. **60d, 14d and 1h are missing**, and "1d" is really ≈ 32h before an 08:30 release. The 1h horizon would need hourly candles.
2. **Panel schema:** the output is `macro_panel.parquet`, not the README's `panel.parquet`. It lacks `volume_5d`, `q_bin`, `bad_market`, `beta_bad_rolling`, `premium_net` and the state variables (VIX, MOVE, EPU, regime). It also has extra useful columns (flags, implied median).
3. **BTC extension has changed:** Nico uses **Kalshi BTC** instead of Polymarket BTC, and Deribit **trades** instead of full option chains. That is probably a better choice, but it should be logged as a decision.
4. **Overlap with other roles:** the FRED script (P3), the FOMC calendar (P2) and the bad-state beta (P2) are in Nico's branch. Roles in `TEAM_PLAN.md` are still `_tbd_`, so agree who owns what from here.
5. **Code location:** all logic is in the notebook. The README rule is that shared code lives in `pipeline.py` and the notebook only calls it.
6. **Weather placebo** is downloaded but not cleaned in the notebook yet.

---

## 3. Data still missing

| Data | Needed for | Status |
|---|---|---|
| **Polymarket** (Fed/CPI cross-check, BTC) | Stage 3 | ❌ No script |
| **MOVE index** (Yahoo `^MOVE`) | Risk state (H3) | ❌ Not downloaded |
| **Cleveland Fed CPI nowcast** | CPI surprise robustness | ❌ Not downloaded |
| **Bloomberg** (fed funds futures, consensus) | PS regressions, surprise | ❓ Ask the professor about access. FRED 2y/SOFR is the fallback (already downloaded). |
| Monetary-policy EPU (monthly) | Risk state | ⚠️ Only the daily EPU is in |
| Kalshi **trades** (taker side) | Maker/taker split (stretch) | ❌ Not downloaded |
| Kalshi **hourly** macro candles | 1h horizon | ❌ Only daily |
| **Live snapshots** for 9 Dec FOMC / 10 Dec CPI | Live test | ❌ No `live_snapshot.yml` workflow yet. Has to start running **before** the events. |
| Cleaned weather, BTC panel, Deribit probabilities, state-variable merge | Placebo, extension, H3 | ⚠️ Raw data exists, processing is TODO |

Repo items listed in the README that don't exist yet: `docs/` (`decisions.md`, `data_notes/`, `preregistration.md`), `.env.example`, `.github/workflows/`, `make_fake_panel()`.

---

## 4. Next steps

**Mon 23 Nov: kickoff + Gate 1**
- Put names on P1–P4.
- Everyone gets the raw data from Drive into `data/raw/` and runs Nico's notebook.
- Review `p1/data-ingestion` and open a PR to merge it into `main`.
- Decide: panel schema (`macro_panel` vs. `panel`), which horizons to keep, the label for big Fed cuts, Kalshi BTC vs. Polymarket BTC. Write them in `docs/decisions.md`.
- P4 pushes `make_fake_panel()`.

**By Thu 26 Nov: Gate 2**
- Finish section 5b (bad-state beta → `bad_market` column).
- Clean the weather placebo.
- Download MOVE, Cleveland nowcast, monthly EPU (and Polymarket, if we keep it).
- Write the data notes in `docs/data_notes/`.

**By Sun 29 Nov: data freeze**
- BTC panel + Deribit risk-neutral probabilities (sections 6–7).
- Merge the state variables (section 8).
- Move the cleaning code into `pipeline.py`.
- Set up the live-snapshot workflow so it runs well before 9 Dec.

**From 30 Nov:** analysis on the real panel (core test H1–H2, premium & risk H3–H4, ML H5), then the analysis freeze on Wed 2 Dec.
