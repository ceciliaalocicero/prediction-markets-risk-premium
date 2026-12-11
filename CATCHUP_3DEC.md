# Catch-up on the project (Thu 3 Dec 2026)

Based on `main` after PR #3 (commit `00ac4f3`). Results are taken from the "Reading" cells of `notebooks/p1_data_cleaning.ipynb`. The notebook is saved **without outputs** and has not been re-run for this summary. Code snippets in section 10 are **starting points that have not been run**.

**Contents:** 1 Story · 2 Repository and data · 3 Macro code walkthrough · 4 Bitcoin code walkthrough · 5 Hypotheses · 6 Figures · 7 Weak points · 8 Rewriting the docs · 9 Presentation · 10 Further work · 11 Next steps · 12 Glossary

---

## 1. The story

### The question
A Kalshi contract pays $1 if an event happens. People read its price as a probability. In financial markets, assets that pay off in bad times work like insurance and trade **above** their true probability. Does Kalshi do the same?

> **premium = price − outcome**, averaged over many contracts. Zero means fair; positive means overpriced.

The difficulty: cheap contracts also tend to be overpriced simply because people like longshots. A bad outcome is often a longshot, so the two explanations must be separated.

### The results in five lines
1. **Macro (Fed, CPI, jobs, GDP):** Kalshi is close to fair. The "insurance" side is overpriced by **+1.7¢ per $1**, **not significant** (95% interval −2.0 to +5.5¢).
2. **Fed alone:** premium −0.4¢ with a tight interval, so essentially zero.
3. **Bitcoin:** both tails are **overpriced** (+2.5¢ crash, +3.0¢ rally), strongly significant.
4. **Not more on the crash side**, so no sign of a crash-insurance premium.
5. **Far in the tails, Kalshi is more expensive than the Deribit option market** (+1.3 to +1.6¢ at 2–3 standard deviations).

**Proposed one-sentence answer:** we find no clear evidence that Kalshi prices bad outcomes like an insurance market; what we find is overpriced rare events, on both sides.

---

## 2. Repository and data

### 2.1 Files

| Item | What it is |
|---|---|
| `notebooks/p1_data_cleaning.ipynb` | **All the cleaning and analysis**, sections 0–9, despite the file name |
| `scripts/fetch_*.py` | 7 download scripts |
| `pipeline.py` | Helpers are written (`cached_get`, `brier`, `log_score`, `reliability_table`, `mean_premium`, `calibration_regression`, `ladder_to_buckets`); **all `stage_*` functions are empty**. The notebook does not depend on them |
| `pipeline_outline.ipynb` | The original skeleton |
| `reports/figures/` | 8 figures |
| `pyproject.toml`, `uv.lock` | Python environment |
| `README.md`, `TEAM_PLAN.md` | Original design and plan, out of date |

### 2.2 Data sources

| Folder in `data/raw/` | Content | How to get it |
|---|---|---|
| `kalshi/macro/` | Contracts + daily prices: `KXFED`, `KXFEDDECISION`, `KXCPI`, `KXCPIYOY`, `KXCPICORE`, `KXCPICOREYOY`, `KXPAYROLLS`, `KXU3`, `KXGDP` | `fetch_kalshi_macro.py` |
| `kalshi/btc/` | "BTC above K" contracts + hourly prices | `fetch_kalshi_btc.py` |
| `kalshi/weather/` | Daily high temperature, 4 cities, hourly prices | `fetch_kalshi_weather.py` |
| `options/` | Deribit option trades, BTC perpetual, DVOL | `fetch_deribit.py` |
| `fred/` | FRED series and ALFRED first releases | `fetch_fred.py` (needs key) |
| `fed/` | FOMC calendar | `fetch_fomc_calendar.py` |
| `market/` | S&P 500 daily | `fetch_spx.py` |
| `bloomberg/` | Survey median and actuals | Manual export, **Drive only** |

### 2.3 ⚠️ Two data warnings

**A. The local copy is incomplete.** `kalshi_macro_markets.parquet` lists 4,123 contracts, but `kalshi_macro_candles.parquet` has prices for only 795. Replace both with the Drive version before running anything.

**B. Possible download bug, to check on the Drive data.** Kalshi changed the format of its "live" endpoint (noted in the Bitcoin script, 30 Nov). The Bitcoin script was fixed; `fetch_kalshi_macro.py` and `fetch_kalshi_weather.py` still read only the old field names. In the local macro file, **all 16 "live" contracts with candles have empty bid, ask and volume**. If Nico's files have the same gap, the most recent contracts are silently missing from the results. Check with:

```python
m = pd.read_parquet("data/raw/kalshi/macro/kalshi_macro_markets.parquet")
c = pd.read_parquet("data/raw/kalshi/macro/kalshi_macro_candles.parquet")
x = c.merge(m[["ticker", "source"]], on="ticker")
print(x.groupby("source")[["yes_bid", "yes_ask", "volume"]].apply(lambda g: g.isna().mean()))
```
A share near 1.0 for `live` means the bug is there. Run the same check on the weather files.

### 2.4 Running the notebook
- Cells depend on each other, so run **top to bottom**.
- Macro only: stop before section 7 (select its header and "Run Above"). Needs `kalshi/macro`, `fed`, `fred`, `bloomberg`, `market`.
- Full run: also needs `kalshi/btc` and `options`.
- It writes `data/interim/releases.parquet`, `data/processed/macro_panel.parquet` and `macro_panel_labelled.parquet`, and overwrites figures.

---

## 3. Macro code walkthrough (sections 0–6)

```
raw contracts + candles
  → m   (clean contracts, true release times)
  → px  (price at 30d / 7d / 1d)
  → panel            → macro_panel.parquet
  → releases         (surprise, S&P reaction, state variables)
  → pool → days      (real-time beta per release day)
  → labelled         → macro_panel_labelled.parquet
  → t6               (test sample) → 6a, 6b, 6c
```

### Sections 0–1: setup and exploration
Imports, folder paths (`ROOT`, `RAW`, `INTERIM`, `PROCESSED`, `FIG`) and a date parser `ts()`. Then an inventory of the raw files.

### Section 2: contract cleaning → `m`
- Maps each series to a family and an economic meaning (`yes_is_bad`): higher rate, inflation or unemployment = bad; stronger payrolls or GDP = control group.
- **Takes strikes from the ticker**, because the API rounds or omits them.
- Excludes October 2025 CPI (never published), never-traded contracts and crossed quotes.
- **Rebuilds the true release time** from ALFRED (CPI, jobs, GDP) and the FOMC calendar (Fed). Kalshi's `close_time` is often wrong.

### Section 3: prices at fixed horizons → `px`
- A quote is usable if bid > 0, ask < 1, spread ≤ 10¢ and the contract has already traded.
- `pd.merge_asof` takes the **last usable quote before release − horizon**, at most 3 days older.
- An `assert` guarantees no price is taken after the release.

### Section 4: quality checks
- Coverage by series and year.
- Ladder check: "above K" must not get more expensive as K rises; violations get `flag`.
- Fed decision bins should sum to about 1.
- Produces the release-calendar figure.

### Section 5: the panel → `panel`
One row per contract × horizon. Key columns:

| Column | Meaning |
|---|---|
| `event_id`, `event_type` | Release (e.g. one CPI day) and its type: CPI, FOMC, JOBS, GDP |
| `market_ticker`, `series`, `strike` | The contract |
| `horizon` | 30d, 7d, 1d |
| `price_mid`, `bid`, `ask`, `spread`, `volume` | Price information |
| `outcome`, `premium` | 0/1 result; `price_mid − outcome` |
| `bad_exante`, `bad_relmedian` | Fixed economic labels |
| `flag` | Ladder violation (excluded from tests) |

### Section 5b: which outcomes are bad for stocks?

| Step | What the code does | Main finding |
|---|---|---|
| 5b.1a | `ladder_mean()` turns a set of strikes into an expected value | Needs at least 3 strikes (except Fed) |
| 5b.1b–c | Adds published first-release values and Fed decisions | Reproduces **1,626 / 1,626** settlements |
| 5b.1d | Surprise against Bloomberg median (`SURPRISE_SOURCE` switches to Kalshi) | The two correlate 0.86–0.97; 93% of Fed surprises are zero |
| 5b.1e | S&P return from the close before to the close of the release day | CPI, FOMC and jobs days are more volatile than usual |
| 5b.1f | State variables known the day before: 2y yield, policy rate, VIX, last CPI | Saved to `releases.parquet` |
| 5b.2a–b | `oos_r2()` compares models per release type, using past data only | Only CPI is predictable |
| 5b.2c | **Pooled model:** S&P = a + b·surprise + c·surprise × last inflation | +3.3% out-of-sample R², driven by CPI |
| 5b.2d | Same releases for both surprise sources | Bloomberg −1.7% vs. Kalshi +3.6%: **fragile** |
| 5b.3a | `pool_coefs()` re-estimates the beta before each release day | Hawkish news hurt stocks mid-2022 to mid-2023, then the sign flipped |
| 5b.3b | `pool_fit()` adds standard errors; labels every contract | `bad_market` (0/1) and `bad_prob` (0–1) |

**The labelling logic:** `yes_dir` is +1 if the YES pays on hawkish news and −1 if on dovish news. If `yes_dir × beta < 0`, the YES pays when stocks fall. 91% of rows get a label, but only 30% are clear-cut. Agreement with the economic rule falls from 77% (2022) to 44% (2025).

### Section 6a: calibration
Groups contracts into price buckets `[0, .10, .25, .50, .75, .90, 1]`. `mean_ci()` regresses premium on a constant with **standard errors clustered by release day**.

- Every bucket is consistent with fair pricing; overall +1.7¢ (t = 0.97).
- Cheap contracts (≤ 10¢): priced 4.4¢, pay 2.8% (t = 1.66).

### Section 6b: insurance premium (the main macro test)

```python
ins = 2 * bad_market - 1              # +1 if YES is the insurance, -1 if NO is
premium ~ 0 + C(bucket) + ins         # coefficient on ins = insurance premium
```
The price-bucket dummies absorb the longshot bias. Sample: 1 day before, 1,608 contracts, 140 release days.

| Specification | Premium (¢) | Note |
|---|---|---|
| **(b) Main:** market label, bucket controls | **+1.7** | 95%: −2.0 to +5.5 |
| (c) Continuous label | +3.1 | Not significant |
| (e) Economic label | +2.5 | Not significant |
| CPI only | +3.1 | 95%: −1.8 to +7.9 |
| FOMC only | −0.4 | 95%: −1.1 to +0.4 |

- (f) YES-insurance +1.1¢ and NO-insurance +5.7¢, not distinguishable (p = 0.71).
- (g) Kalshi's expected value does not lean toward the bad state compared with Bloomberg.
- **Power:** only premia above about 5.4¢ are reliably detectable.
- **Cheap bad-state contracts:** priced 4.3¢, paid 1.1%. **Suggestive only:** 2 payoffs, and found by looking at the figure.

### Section 6c: robustness
`sample()` and `robust_row()` re-run (b) over 8 variants: horizons 30d / 7d / 1d, tighter spread, last trade within 72h / 24h / 6h, Kalshi-surprise labels. **Premium stays between +1.1 and +2.2¢, never significant.** By horizon: 2.0¢ (30d), 1.1¢ (7d), 1.7¢ (1d).

---

## 4. Bitcoin code walkthrough (sections 7–9)

```
bm, bc (raw)  → k   (17:00 ET contracts)
              → bp  (price at 1h / 6h / 12h / 24h)
dr (Deribit trades) → ft (intraday factor f) → fits (smiles)
              → q   (Kalshi quotes + Deribit probability)
              → pn  (each contract as a tail event) → t9 → core (1–3 sd)
```

### Section 7: Kalshi Bitcoin panel
| Step | Content |
|---|---|
| 7a–b | 13,595 events; settlement rule reproduced on every contract with an expiry value |
| 7c | Keeps daily 17:00 ET events: **44,385 contracts, 894 days**; repairs 24 strikes from the ticker |
| 7d | Last usable quote (at most 3h old) at each horizon; adds BTC price. **6h is the main horizon**; 24h dropped |
| 7e | Kalshi data agrees with Deribit prices (99.85% of settlements) |
| 7f | Usable prices exist mainly within about ±5% of the BTC price |

### Section 8: probability from options
**Idea:** options give a market-based probability of "BTC above K". The difficulty is that Kalshi settles at 17:00 ET, while Deribit options expire 10–11 hours later.

| Step | Content |
|---|---|
| 8a | 7.9M option trades; every Kalshi day has a matching expiry |
| 8a.1 | Volatility is higher in US hours, so a factor **f** (about 1.14 at 6h), estimated on past days only, scales it |
| 8a.2–3 | Clear "smile": strikes far from the price have higher implied volatility |
| 8a.4–5 | Does the smile keep its shape across maturities? Largest median bias **0.56¢** |
| 8b | Fits a quadratic smile on the previous 2 hours of trades; `deribit_prob()` returns the probability at each Kalshi strike. Correlation with Kalshi: 0.996–0.998 |

### Section 9: tests
Each contract becomes a tail event: **crash** (ends below K, the NO side) or **rally** (ends above K). Distance is in standard deviations (sd). Conclusions rest on 1–3 sd.

| Test (¢ per $1, 6h) | Crash | Rally | Crash − rally |
|---|---|---|---|
| 9b Kalshi − realised | **+2.51** (t 5.7) | **+3.01** (t 7.0) | −0.50 (n.s.) |
| 9c Deribit − realised | **+2.00** (t 4.6) | **+1.92** (t 4.5) | +0.08 (n.s.) |
| 9d Kalshi − Deribit | +0.51 (within method error) | **+1.09** | **−0.58** |

- 9c.2: at the same price level, the crash side carries no extra premium.
- 9d at **2–3 sd: +1.31¢ crash, +1.62¢ rally**. The most robust Bitcoin result.
- 9d.2: 6 of 9 main tests are significant; all 6 survive the Holm correction.

| Robustness | Outcome |
|---|---|
| 9e.1 factor f | 2–3 sd gap holds under all versions; 1–2 sd depends on f |
| 9e.2–4 volatility | The rise of the gap on volatile days is mostly a method effect |
| 9e.5 horizons | Same pattern at 1h; weaker at 12h |
| 9e.6 bid/ask | Premium vs. outcomes survives at the bid (before fees); gap with Deribit does not |
| 9e.7 by year | Gap shrinks 2024 → 2026 as Kalshi gets more liquid |
| 9e.8 smile range | Extrapolation does not drive results |
| 9e.9 week/month clusters | Weaker t-statistics, same conclusions |

The Bitcoin panels (`bp`, `pn`) exist only in memory; the notebook does not save them. Variable names are reused (`t6` in section 9a differs from `t6` in 6b).

---

## 5. Hypotheses: where we stand

| | Hypothesis | Status | What we can say |
|---|---|---|---|
| H1 | Bad-state premium > 0 | 🟡 | Macro: positive, not significant. Logit regression and event bootstrap not run |
| H2 | Longshot bias vs. risk | 🟡 | Bucket controls and Bitcoin crash vs. rally. **Weather placebo not done** |
| H3 | Premium grows with risk | 🟡 | Macro horizons and Bitcoin volatility. No macro regime or VIX test |
| H4 | Co-movement with rates | 🔴 | Not started |
| H5 | Machine learning | 🔴 | Not started |
| HX | Bitcoin vs. options | 🟢 | Done, with **Kalshi** Bitcoin instead of Polymarket |
| Live | 9 Dec FOMC, 10 Dec CPI | 🔴 | No snapshot script, pre-registration or workflow |

---

## 6. Figures (`reports/figures/`)

| File | What to say | Watch out |
|---|---|---|
| `kalshi_vs_official_calendar.png` | We rebuilt true release times | |
| `bad_state_beta.png` | "Bad" depends on the inflation regime | Labels from 2024 are fragile |
| `calibration_macro.png` | Prices sit on the diagonal | |
| `premium_by_insurance_side.png` | Only the cheap bad-state point stands out | Its tight interval rests on 2 payoffs |
| `calibration_btc_tails.png` | Both tails overpriced | |
| `calibration_btc_kalshi_vs_deribit.png` | Options overpriced near the price, much less far out | |
| `gap_kalshi_deribit.png` | Kalshi above options far from the price | **Title cut off: fix** |
| `smile_maturity_hour_C.png` | Method check | Backup slide |

---

## 7. Weak points and likely questions

| Question | Honest answer |
|---|---|
| Is the null just a lack of data? | Largely for macro. The Fed result is the precise one |
| How reliable are the labels? | Weak: small R², sensitive to the surprise source |
| How many models did you try? | Six. The pooled one was added after seeing the others; all are reported |
| Why a longshot bias on Kalshi but a variance premium on Deribit? | **Needs a team answer.** Near the price they are similar, so a shared variance premium cannot be ruled out there. The Kalshi-specific part is the far tail |
| Is the gap just your method? | Checked in 8a and 9e: solid at 2–3 sd, not at 1–2 sd |
| Can you trade it? | Selling at the bid beat outcomes in sample before fees, but gives about the Deribit price |
| Was it pre-registered? | Hypotheses were written in the README beforehand; there is no frozen pre-registration |

---

## 8. Rewriting the docs

### `README.md`

| Section | Change |
|---|---|
| Top and Setup | Add headline results. `.env.example` and `.python-version` do not exist |
| 1 Context | Scope now includes jobs, GDP and Bitcoin; data from 2021 (macro) and 2024 (Bitcoin) |
| Hypotheses | Keep the original wording; add a results column |
| 3.3 Bad outcomes | Market-based label is now main; economic rule is robustness |
| 4 Pipeline, 10 Structure | Describe the notebook; `docs/`, `tests/`, `.github/` do not exist |
| 5 Data | Add Bloomberg and S&P; Polymarket not used |
| 6 Methodology | Replace plans with what was run; list the rest as not done |
| 7 Live tests, 11 Workflows | CI and snapshot workflows were never created |
| 8 Decisions | Record: horizons, pooled model, Bloomberg, Kalshi Bitcoin |
| 12–14 | Update timeline, risks, checklist |

**Suggested shorter structure:** question · answer · data · method · results · limits · how to reproduce · team.

### Other files
- `TEAM_PLAN.md`: update roles and status, or fold into the README.
- `NICO_PROGRESS.md`, `PROGRESS_30NOV.md`: out of date and untracked.
- `docs/decisions.md`: create. `docs/preregistration.md`: create before 9 Dec if the live test goes ahead.

---

## 9. Presentation (7–8 Dec, 20 minutes)

**Arc:** a price looks like a probability → theory says it may not be → macro: close to fair → Bitcoin: rare events overpriced, but not as insurance → what that means.

| # | Slide | Min | Talking points | Visual |
|---|---|---|---|---|
| 1 | Hook | 1 | "Central banks read Kalshi as probabilities. Should they?" | One contract and its price |
| 2 | Question and hypotheses | 1.5 | Insurance premium vs. longshot bias; premium = price − outcome | 2×2 prediction table (README 3.4) |
| 3 | Literature | 1.5 | Diercks–Katz–Wright: suggestive evidence; Bürgi et al.: longshot bias; we test at contract level | Text |
| 4 | Data and cleaning | 2 | Sources, sample sizes, true release times, quote filters | Calendar figure |
| 5 | What is a bad state? | 2 | Insurance pays when stocks fall; this flipped in 2023 | Beta figure |
| 6 | Macro calibration | 1.5 | Prices close to fair | Macro calibration figure |
| 7 | Macro insurance premium | 2.5 | +1.7¢ n.s.; Fed zero; 8 variants; power limit; tail hint | 6b table, insurance-side figure |
| 8 | Bitcoin: method | 2 | Same event priced by two markets; horizon adjustment | Simple diagram |
| 9 | Bitcoin: tails vs. outcomes | 2 | Both overpriced, no crash premium | Tail figure |
| 10 | Bitcoin: Kalshi vs. options | 1.5 | Far-tail gap; shrinking; not capturable at the bid | Gap figure |
| 11 | Extra tests, limits, live test | 1.5 | Weather / rates / ML if done; few events; fragile labels | One table |
| 12 | Conclusion | 1 | Answer, implication, two questions for the audience | Text |

**Possible split for four speakers:** slides 1–3 · 4–5 · 6–7 and 11 · 8–10 and 12.

**Don't claim:** that Diercks et al. never tested it; that the null proves no premium; that we ran the Piazzesi–Swanson regression or ML unless we do; that the cheap-tail result is established.

**Grading:** 40% presentation, 40% project quality, 20% answers and your own questions to other groups.

---

## 10. Further work

Planned for 3–4 Dec, about 2 full days in minimum form (estimate). The planned analysis freeze was 2 Dec, so say these were added afterwards.

### 10.1 Setup
- [ ] Copy `kalshi/macro`, `kalshi/weather`, `fred`, `market`, `bloomberg` from the Drive
- [ ] Run the data check in 2.3
- [ ] `brew install libomp` (LightGBM does not load without it on this Mac)
- [ ] Run the macro sections of the notebook
- [ ] `git switch -c analysis/extensions`; new notebooks in `notebooks/`, leave Nico's untouched

Common start for each new notebook:
```python
import sys
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
RAW, PROCESSED = ROOT / "data" / "raw", ROOT / "data" / "processed"
sys.path.insert(0, str(ROOT))                       # to import pipeline.py
BUCKETS = [0, 0.10, 0.25, 0.50, 0.75, 0.90, 1.00]   # same as 6a

def mean_ci(g, cluster):
    f = smf.ols("premium ~ 1", data=g).fit(cov_type="cluster",
            cov_kwds={"groups": pd.factorize(g[cluster])[0]})
    return pd.Series({"contracts": len(g), "clusters": g[cluster].nunique(),
                      "price": g.price_mid.mean(), "frequency": g.outcome.mean(),
                      "premium_c": 100 * f.params.iloc[0], "t": f.tvalues.iloc[0]})
```

### 10.2 Weather placebo (H2), 4–6 hours
Temperature has no link to stocks, so overpriced cheap weather contracts would be pure longshot bias.

```python
W = RAW / "kalshi" / "weather"
mk = pd.read_parquet(W / "kalshi_weather_markets.parquet")
cd = pd.read_parquet(W / "kalshi_weather_candles.parquet")   # also concat *_rev.parquet if present

cd["obs_ts"] = pd.to_datetime(cd.ts, unit="s", utc=True).astype("datetime64[ns, UTC]")
cd = cd.sort_values(["ticker", "obs_ts"])
cd["cum_volume"] = cd.groupby("ticker").volume.cumsum()
cd["spread"] = cd.yes_ask - cd.yes_bid
q = cd[(cd.yes_bid > 0) & (cd.yes_ask < 1) & cd.spread.between(0, 0.10) & (cd.cum_volume > 0)].copy()
q["price_mid"] = (q.yes_bid + q.yes_ask) / 2

mk["close_ts"] = pd.to_datetime(mk.close_time, utc=True, format="ISO8601").astype("datetime64[ns, UTC]")
mk["target_ts"] = mk.close_ts - pd.Timedelta(hours=24)
px = pd.merge_asof(mk.sort_values("target_ts"),
                   q[["ticker", "obs_ts", "price_mid", "spread"]].sort_values("obs_ts"),
                   left_on="target_ts", right_on="obs_ts", by="ticker",
                   tolerance=pd.Timedelta(hours=3)).dropna(subset=["price_mid"])
px["outcome"] = px.result.eq("yes").astype(int)
px["premium"] = px.price_mid - px.outcome
px["date"] = px.event_ticker.str.split("-").str[-1]          # cities on one day cluster together
px["bucket"] = pd.cut(px.price_mid, BUCKETS, include_lowest=True)
print(px.groupby("bucket", observed=True).apply(mean_ci, cluster="date", include_groups=False))
```
- [ ] Check how many contracts have a quote at 24h; try 18h too
- [ ] Put macro and weather in one table and chart; focus on contracts ≤ 10¢
- [ ] Difference test: `premium ~ 0 + C(bucket) + is_macro`

### 10.3 Rates co-movement (H4), 3–4 hours
- [ ] Reuse section 2's strike and release-time code on **daily** candles for `KXFED`
- [ ] For each day, take the next meeting and apply `ladder_mean(g, 0.25)` from 5b.1a (rename `mid` to `price_mid`)

```python
fred = pd.read_parquet(RAW / "fred" / "fred_daily_monthly.parquet").dropna(subset=["value"])
y = fred[fred.series_id.isin(["DGS3MO", "DGS2"])].pivot(index="date", columns="series_id", values="value")
# kalshi: DataFrame indexed by date with columns "meeting", "exp_rate"
kalshi["d_kalshi"] = kalshi.groupby("meeting").exp_rate.diff()   # never difference across meetings
d = kalshi.join(y.diff()).dropna()
d["lag3m"] = y.DGS3MO.diff().shift(1).reindex(d.index)
d = d.dropna()
f = smf.ols("d_kalshi ~ DGS3MO + lag3m", data=d).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
print(f.summary().tables[1], d[["d_kalshi", "DGS3MO", "DGS2"]].corr())
```
- [ ] Time-series chart of both
- [ ] Optional: CPI-day reaction; Piazzesi–Swanson regression (only about 30 meetings)

### 10.4 Machine learning (H5), 5–7 hours
```python
from lightgbm import LGBMClassifier
from pipeline import brier, log_score

p = pd.read_parquet(PROCESSED / "macro_panel_labelled.parquet")
d = p[p.horizon.eq("1d") & p.flag.isna() & p.bad_prob.notna()].copy()
d["type"] = d.event_type.astype("category").cat.codes
# TODO: merge VIX, DGS2, NFCI as of the day BEFORE obs_ts_utc
X = ["price_mid", "spread", "volume", "open_interest", "bad_prob", "type"]
mono = [1, 0, 0, 0, 0, 0]                                   # prediction rises with price
days = d.release_ts_utc.drop_duplicates().sort_values().tolist()
out = []
for start in range(60, len(days), 10):                      # train on past, test next 10 releases
    tr = d[d.release_ts_utc < days[start]]
    te = d[d.release_ts_utc.isin(days[start:start + 10])].copy()
    mdl = LGBMClassifier(n_estimators=150, learning_rate=0.02, num_leaves=7,
                         min_child_samples=50, monotone_constraints=mono, verbose=-1)
    te["p_ml"] = mdl.fit(tr[X], tr.outcome).predict_proba(te[X])[:, 1]
    out.append(te)
o = pd.concat(out)
for name in ["price_mid", "p_ml"]:
    print(name, brier(o[name], o.outcome), log_score(o[name], o.outcome))
```
- [ ] Add a logistic regression on the logit of price as a second baseline
- [ ] Test whether the improvement is real (resample whole release days)
- [ ] SHAP only if it beats the price
- **Look-ahead warning:** `bad_prob` and the notebook's `z_` variables are dated the day before the **release**. That is fine at 1d, but at 7d or 30d they are newer than the price.

### 10.5 Quick extra for H1, about 1 hour
The README's headline logit regression was not run, but the function exists:
```python
from pipeline import calibration_regression
print(calibration_regression(d.price_mid, d.outcome,
                             groups=pd.factorize(d.event_id)[0], bad=d.bad_market).summary())
```
Overpriced bad states would show as a negative `bad` effect.

---

## 11. Next steps

1. **Get the Drive data and check the two data warnings** (2.3). Tell Nico about the possible download bug.
2. Run the notebook once and confirm the headline numbers.
3. Weather placebo → logit regression → rates → ML.
4. Assign slides and draft them; ask teammates to cover the finished results.
5. Give the live test an owner: snapshot and pre-registration before the presentation.
6. Fix the figure title, rewrite the README.
7. Weekend: two timed run-throughs.

---

## 12. Glossary

- **Premium:** price − what happened, averaged. Positive = overpriced.
- **Longshot bias:** cheap contracts win less often than their price suggests.
- **Hawkish / dovish:** news pushing the Fed to tighten / ease.
- **Surprise:** published value − expected value.
- **Out-of-sample R²:** how much better a model predicts new data than the past average.
- **t statistic:** roughly, above 2 in absolute value is unlikely to be chance.
- **Clustering:** treating contracts that share one outcome as not independent.
- **sd:** distance of a strike from the current price relative to typical movement.
- **Implied volatility smile:** options far from the current price imply higher volatility.
- **Bid / ask:** what a seller receives / what a buyer pays.
