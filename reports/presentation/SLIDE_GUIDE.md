# Slide guide: what every slide means

**Prediction markets and risk premia: is a Kalshi price a probability?** · Finance with Big Data 20598 · Bocconi · Dec 2026

A guide to read on the plane, slide by slide. For each slide it covers why it's in the deck, the one message it must leave, how to explain it simply, the technical work behind it, the numbers, likely questions, and what not to say.

All numbers come from the "Reading" cells of `notebooks/p1_data_cleaning.ipynb`, collected in `CATCHUP_3DEC.md` and `QA_PREP.md`. Wording decisions are the latest ones from the 6 Dec design pass. Where they differ from `OFFLINE_EDIT_SHEET.md`, this file is newer.

**Slide numbers** follow the 14-slide plan. Your deck currently shows up to "16 / 15", so match slides by **title**, not number.

**Contents**
0. The whole project in two minutes
1. Concepts you need (plain words + technical)
2. Slide by slide (1–14)
3. How the slides connect: the logic chain
4. What the team actually did: tasks behind the deck
5. What we did *not* do
6. Numbers master table
7. Self-test: 20 questions
8. Open edits checklist

---

## 0. The whole project in two minutes

### The question
A Kalshi contract pays $1 if an event happens, for example "CPI above 0.3% this month". If it trades at 34¢, people read that as "a 34% chance". Fed economists, journalists and investors now read Kalshi prices this way.

Finance says otherwise: **a price is a probability plus a premium for risk.** An asset that pays out in bad times works like insurance, and insurance costs more than its expected payout. So a Kalshi contract that pays when the economy is hurting could trade above its true probability.

**Research question:** *Are contracts that pay in bad states priced above how often they pay, beyond the longshot bias?*

### The difficulty
A second, non-financial story also pushes prices above probabilities: the **longshot bias**. People overpay for cheap, lottery-like bets whatever they pay on. Bad outcomes are usually unlikely and therefore cheap, so **both stories predict the same thing** for a cheap bad-state contract. The project is built around tests where the two stories disagree.

### The answer in one sentence
> **A Kalshi price is a probability, plus a longshot markup on rare events, with no detectable insurance premium.**

### The four findings
1. **Macro (Fed, CPI, jobs, GDP):** no detectable insurance premium, +1.7¢ per $1 (95% interval −2.0 to +5.5). The Fed alone is a precise zero: −0.4¢ (−1.1 to +0.4).
2. **Bitcoin tails:** both tails are overpriced (crash +2.5¢, rally +3.0¢, strongly significant), and **the crash side is not dearer**. That's a longshot pattern, not crash insurance.
3. **Kalshi vs options:** near the price, Kalshi matches the option market almost perfectly (correlation 0.998). In the far tails (2–3 std. dev.) Kalshi is 1.3–1.6¢ dearer, and the gap has shrunk as Kalshi's spread fell from 4¢ to 1¢.
4. **Fear and the spread:** the premium is the same on calm and volatile days, so it doesn't grow with risk. And a seller at the bid only earns what options also pay, so there's no free money.

### Four phrases to repeat
*insurance vs longshot* · *same price, opposite state* · *a precise zero for the Fed* · *rare events, not bad times*

---

## 1. Concepts you need

Each concept has a **plain** version (how you'd say it to a friend) and a **technical** version (what an examiner expects).

### Prediction-market contract
- **Plain:** a bet that pays $1 if something happens and $0 if not. Its price, between 0 and $1, is read as a probability.
- **Technical:** a binary (digital) claim on an event. On Kalshi it's a CFTC-regulated exchange contract with a YES and a NO side; YES + NO ≈ $1.

### Premium
- **Plain:** how much you overpay compared with how often the bet wins. If a 10¢ bet wins 6% of the time, you overpaid by 4¢.
- **Technical:** `premium = price − outcome` (outcome is 0 or 1), averaged over many contracts. Zero means fair (calibrated); positive means overpriced. Reported in ¢ per $1.

### Insurance (risk) premium
- **Plain:** people pay more for home insurance than the expected damage, because the payout arrives exactly when they're worse off. A contract that pays when the stock market is crashing is valued the same way.
- **Technical:** `p = π + Cov(m, 1_bad) / E[m]`. Here π is the true probability, m is the stochastic discount factor ("how much a dollar is worth in that state", high in bad times), and 1_bad = 1 if the bad state happens. If the contract pays when m is high, the covariance is positive and the price sits above π. With m ≈ a − b·R_market, the premium scales with how negatively the event co-moves with stocks.

### Longshot bias
- **Plain:** people overpay for long shots, like the lottery or a 100-to-1 horse. Cheap contracts win less often than their price says, whatever they pay on.
- **Technical:** a price-dependent mispricing documented in betting markets and on Kalshi (Bürgi, Deng & Whelan 2025, 300k+ contracts). Explanations include probability weighting and lottery preferences (Snowberg & Wolfers 2010), plus the 1–2¢ price floor that mechanically lifts the cheapest contracts.

### The key identification idea: same price, opposite state
- **Plain:** compare two equally cheap bets, one that pays when times are bad and one that pays when times are good. A longshot bias overprices both equally. Insurance overprices only the bad one.
- **Technical:** the longshot bias is a function of **price**; a risk premium is a function of **state**. Holding price fixed (price-bucket fixed effects for macro; same price or distance for Bitcoin) and varying the state isolates the risk premium.

### Bad state
- **Plain:** an outcome that comes with falling stocks, a moment when people feel poorer.
- **Technical:** we define it from the market, not a fixed rule. For each release day we estimate, on past releases only, how the S&P 500 reacts to a hawkish surprise (the "beta"). If beta < 0, the side that pays on hawkish news is the bad-state side. The fixed economic rule ("a hike or hot inflation is bad") is a robustness check.

### Hawkish / dovish, surprise
- **Plain:** hawkish news pushes the Fed toward raising rates (hot inflation, strong jobs); dovish news pushes toward cutting. A surprise is how far the published number lands from what economists expected.
- **Technical:** surprise = first-release value − Bloomberg survey median (Kalshi's own expectation as a robustness check). We don't use Kalshi's expectation for the main test, because it would contain the premium we're testing.

### Calibration
- **Plain:** a weather forecaster who says "30% rain" is calibrated if it rains on about 30% of those days. Same here: do 30¢ contracts pay about 30% of the time?
- **Technical:** contracts are grouped into price buckets [0, .10, .25, .50, .75, .90, 1], and each bucket's average price is compared with its payout frequency, with 95% intervals clustered by release day.

### Clustering
- **Plain:** ten contracts on the same CPI number are like ten bets on one coin flip: one piece of evidence, not ten.
- **Technical:** standard errors are clustered by release day (macro) or by day (Bitcoin; week and month as robustness). Clustering by contract would massively overstate significance.

### t-statistic, confidence interval, significance
- **Plain:** a t above about 2 means the result is unlikely to be chance. A 95% interval is the range of values consistent with the data. If it includes 0, we can't say the effect is real.
- **Technical:** two-sided 5% tests; intervals from cluster-robust standard errors.

### Power and the smallest detectable premium
- **Plain:** a kitchen scale can't weigh a feather. With only 140 macro release days, our test can only "see" premia above about 5.4¢. Smaller ones might exist and we'd miss them.
- **Technical:** minimum detectable effect at 5% significance and 80% power ≈ 2.8 × SE = 2.8 × 1.93 ≈ 5.4¢. "Not detected" ≠ "zero".

### Options, implied volatility, the smile
- **Plain:** Bitcoin options are contracts traded by professional investors on Deribit. Their prices reveal how likely the market thinks each Bitcoin price is, so they give a second opinion on the same bet Kalshi prices.
- **Technical:** from option prices we back out implied volatility. It's higher for strikes far from the current price (the **smile**), and higher on the crash side, which means the market prices fat tails. From the smile we compute a **risk-neutral probability** of "BTC above K" (the digital price, N(d₂) plus a smile-slope term).

### Variance risk premium
- **Plain:** option sellers charge extra for carrying the risk of big moves, so options overprice big moves on both sides.
- **Technical:** implied volatility (median 50.1%) sits above realised volatility (47.1%), so options overprice both tails (+2.00 / +1.92¢). This is a risk premium, and it's symmetric. It's why our Bitcoin "longshot" claim rests on the **Kalshi-only extra** in the far tail, not on the total overpricing.

### Standard-deviation distance
- **Plain:** how far a strike is from today's Bitcoin price, measured in "typical moves" over the remaining hours. Two std. dev. is a big move for one afternoon.
- **Technical:** distance = log(K/S) / (σ√τ), with σ from the option smile and τ = 6 hours, scaled by an intraday factor f. A strike only a few % away is already 1–3 std. dev. over 6 hours.

### Bid, ask, mid, spread
- **Plain:** like a currency-exchange booth. The bid is what a seller gets, the ask is what a buyer pays, and the mid is halfway. The spread is the booth's cut.
- **Technical:** our main premium uses the mid. At the bid and the ask we bracket what a real seller or buyer would earn or pay.

### Multiple testing (Holm, Benjamini–Hochberg)
- **Plain:** run enough tests and something looks significant by luck. These corrections raise the bar.
- **Technical:** applied to the nine main Bitcoin tests. Six are significant and all six survive both corrections.

### Out-of-sample R², look-ahead bias
- **Plain:** "out of sample" means testing a model on data it hasn't seen. Look-ahead bias means accidentally using information from the future.
- **Technical:** the label model's out-of-sample R² is +3.3% (CPI +11.7%). Every beta, the intraday factor f and all state variables are estimated on past data only. Prices are taken strictly before the event, and the code asserts it.

---

## 2. Slide by slide

Each slide follows the same order:
- 🎯 **Purpose:** why it exists
- 💬 **Core message:** one line
- 👀 **What's on it:** how to read it
- 🗣 **Plain explanation**
- 🔧 **Technical layer**
- 🔢 **Numbers**
- ❓ **Likely questions**
- ⚠️ **Don't say**
- ✏️ **Open edits**

---

### Slide 1 · Title
🎯 **Purpose:** set the question and the tone in five seconds.

💬 **Core message:** *A prediction-market price looks like a probability; we test whether it secretly contains a premium for bad times.*

👀 **What's on it:** title, subtitle (Kalshi macro and Bitcoin, 2021–2026), team names, and a graphic. The canvas options were sharks in the tails, token burst, ticker tape, and 34 dots in 100. The sharks or token burst work best.

🗣 **Plain:** "Everyone reads a 34¢ contract as a 34% chance. We ask whether that's right."

🔧 **Technical:** none on the slide. The framing is the asset-pricing identity: price = probability + risk adjustment.

⚠️ **Don't say:** that 34¢ is a real quote. The contract is illustrative.

✏️ **Open edits:**
- Footer title must match the title slide (currently "Do prediction markets price risk like financial markets?" vs "Prediction markets and risk premia"). Pick one.

---

### Slide 2 · Agenda
🎯 **Purpose:** show the route: one question, two markets, four findings.

💬 **Core message:** *One question, tested in two markets.*

👀 **What's on it:** six sections:
1. The Question
2. Data and Pipeline
3. Data Exploration
4. Macro Results
5. Bitcoin Results
6. Conclusions and Next Steps

On the right, a Kalshi-style trading ticket: a CPI contract at Yes 34¢ / No 66¢, a 30-day price chart, an order book with a 1¢ spread, and "34% … or 34% + a premium for bad times?"

🗣 **Plain:** "This is what a Kalshi contract looks like to a trader. The question is what that 34¢ really means."

🔧 **Technical:** the ticket shows bid/ask, the order book and the spread. These ideas come back on the "fear and spread" slide.

⚠️ **Don't say:** that the ticket is real. It says "Illustrative contract, not a real quote".

✏️ **Open edits:**
- The section numbers in each slide's kicker (01–06) must follow this agenda.

---

### Slide 3 · Insurance or lottery ticket? (theory)
🎯 **Purpose:** introduce the two competing explanations and why they're hard to separate.

💬 **Core message:** *Two stories put a price above the odds. They make the same prediction for cheap bad-state contracts, so we need tests where they disagree.*

👀 **What's on it:** two illustrative charts with price on the y-axis and true probability on the x-axis.
- **Longshot bias:** one curve above the diagonal for cheap contracts and below for expensive ones, whatever the state.
- **Insurance premium:** two lines. The bad-times contract (amber) sits above the diagonal and the good-times one (blue) below.

The right column gives the premium definition, the insurance formula and the longshot description. The box at the bottom names the test.

🗣 **Plain:** "Why would anyone pay more than the odds? Either because the bet is insurance (it pays when you're hurting) or because it's a lottery ticket (people love long shots). Bad outcomes are usually long shots, so both stories predict overpricing. Our job is to tell them apart."

🔧 **Technical:**
- Insurance: `p = π + Cov(m, 1_bad)/E[m]`. The price exceeds the probability when the payoff covaries positively with marginal utility.
- Longshot: mispricing depends on price, not on state.
- Identification: hold price fixed and vary the state.

🔢 **Numbers:** none. The charts are illustrations, not data, and the slide says so.

❓ **Likely questions:**
- *"Isn't the longshot bias also a kind of risk preference?"* It's a preference over probabilities (probability weighting), not over states of the world. That's exactly the distinction we test: does mispricing depend on the price or on the state?

⚠️ **Don't say:** that the charts show our data.

✏️ **Open edits:**
- Box (chosen): **"Our test: crash vs rally at the same price. Insurance → crash dearer. Longshot → priced the same."**
- Swap the charts so insurance is on the left, matching the title order.
- Make the "Longshot bias" header navy, not blue (blue means good state).
- Formula in regular weight, plus a small grey line: *π = true probability · m = how much a dollar is worth in that state (high in bad times)*.
- "many contract" → "many contracts"; put the citation in small grey text.

---

### Slide 4 · Research question and hypotheses
🎯 **Purpose:** turn the theory into testable predictions and place the project in the literature.

💬 **Core message:** *Do Kalshi prices carry an insurance premium? Here are the tests where the two stories disagree, and what we add.*

👀 **What's on it:** a table with Test / Longshot predicts / Insurance predicts. The amber cells are the decisive tests. The right column lists what we build on (three papers). The box states our contribution.

🗣 **Plain:** "We check three things. First, at the same price, is the bad-times contract dearer than the good-times one? Second, in Bitcoin, is crash protection dearer than a rally bet at the same price? Third, does the premium grow when risk grows? Insurance says yes to all three. A betting bias says no."

🔧 **Technical:** the hypotheses as they map onto the results.

| | Test | Longshot predicts | Insurance predicts | Where tested | Result |
|---|---|---|---|---|---|
| H1 | Bad-state vs good-state side at the same price | Equal | Bad side dearer | Fed & CPI (macro) | +1.7¢, n.s. |
| H2 | Crash tail vs rally tail at the same price | Equal | Crash dearer | Bitcoin | crash − rally −0.58¢, n.s. |
| H3 | Premium as risk rises (volatility, horizon) | No change | Rises | both | flat |
| Ext. | Kalshi vs options, same event | — | — | Bitcoin | 0.998; far-tail gap 1.3–1.6¢ |

Literature:
- **Diercks, Katz & Wright (2026, Fed):** Kalshi forecasts are accurate, with suggestive distribution-level hints of risk premia.
- **Bürgi, Deng & Whelan (2025):** longshot bias on 300k+ Kalshi contracts. This is our main confound.
- **Piazzesi & Swanson (2008):** fed funds futures carry time-varying risk premia. This is the design we borrow.

❓ **Likely questions:**
- *"What's new versus Diercks et al.?"* They show accuracy and give suggestive, distribution-level hints. We run a formal, contract-level test that separates risk from the longshot bias, plus an options benchmark for the same event.
- *"Where are H4 and H5 from your plan?"* Rates co-movement and machine learning weren't run; they're next steps.

⚠️ **Don't say:** "Diercks et al. never tested it."

✏️ **Open edits:**
- **Recommended:** relabel to H1 / H2 / H3 as in the table above, merging the current "H1" row (both stories predict overpriced, so it isn't decisive) with H2a, so slide 4 and the conclusions use identical labels. If you keep H1 / H2a / H2b / H3, the conclusions slide must use the same labels.
- Make all H labels navy; give the subheader the same dark italic as other slides.
- Add left padding to the insurance column; grey out non-decisive cells.
- Box: **"Our contribution: contract-level tests, benchmarked against Bitcoin options"**, and say out loud: "options are priced by investors, not bettors".
- Capitalise "Fed".

---

### Slide 5 · Pipeline
🎯 **Purpose:** show that the work is a reproducible big-data pipeline and that the rules were fixed before the results.

💬 **Core message:** *Six raw sources become two clean panels; most of the work was cleaning, and no price is ever taken after the event.*

👀 **What's on it:** six steps: Sources → Ingest → Clean → Build → Test → Stress test. Build and Test are emphasised. A caption lists the tools.

🗣 **Plain:** "We downloaded data from six places, cleaned it carefully, built two tables (one for macro, one for Bitcoin), ran the tests, then tried hard to break our own results."

🔧 **Technical:**
- **Sources:** Kalshi API (macro + Bitcoin), Deribit options, FRED/ALFRED first releases, Bloomberg survey medians, S&P 500, FOMC calendar.
- **Ingest:** 7 download scripts, cached and resumable. Raw files are read-only; the environment is uv-locked.
- **Clean:**
  - true release times rebuilt from ALFRED and the FOMC calendar, because Kalshi's `close_time` is often wrong
  - strikes parsed from tickers, because the API rounds or omits them
  - usable quote = bid > 0, ask < 1, spread ≤ 10¢, already traded, at most 3 days old (macro) or 3 hours old (Bitcoin)
  - `merge_asof` takes the last usable quote strictly before release − horizon
  - an `assert` guarantees no price is taken after the event
- **Build:**
  - macro panel: one row per contract × horizon (30d / 7d / 1d), with bad-state labels
  - Bitcoin panel: each Kalshi strike with an option-implied probability
- **Test:** calibration, the insurance premium at the same price, Bitcoin tails, the Kalshi − Deribit gap.
- **Stress test:** horizons, liquidity filters, labels, year, volatility regime, clustering level, Holm.
- **Two rules everywhere:** no look-ahead, and standard errors clustered by release day.

❓ **Likely questions:**
- *"Can we reproduce it?"* Yes, from the raw files: run the notebook top to bottom. Two caveats: `pipeline.py` helpers are mostly stubs (the logic lives in the notebook), and Bloomberg data is a manual export.
- *"Why is '1 day before' really about 32 hours?"* Macro candles are daily and close at midnight ET; an 08:30 release is about 32 hours after the previous close.

⚠️ **Don't say:** that the pipeline is fully modular. The analysis lives in one notebook (sections 0–9).

---

### Slide 6 · Data
🎯 **Purpose:** show scale and, above all, trustworthiness.

💬 **Core message:** *Millions of prices, and every settlement verified against independent sources before any test.*

👀 **What's on it:** coverage bars by source and year, plus four tiles:
- 1,626 / 1,626 macro settlements reproduced
- 1,562,514 / 1,562,514 Bitcoin settlements reproduced
- 99.85% of Bitcoin outcomes match Deribit
- 6 events kept trading after the data came out

🗣 **Plain:** "Before testing anything, we checked that we could reproduce every single payout ourselves. And we caught a trap: some contracts kept trading after the number was published, so their prices already knew the answer."

🔧 **Technical:**
- **Macro:** 4,123 contracts, 9 series (`KXFED`, `KXFEDDECISION`, `KXCPI`, `KXCPIYOY`, `KXCPICORE`, `KXCPICOREYOY`, `KXPAYROLLS`, `KXU3`, `KXGDP`), 171 release days since July 2021.
- **Bitcoin:** 44,385 daily 17:00 ET contracts over 894 days (Mar 2024–Nov 2026), plus 7.9 million Deribit option trades.
- **Settlement checks:** first-release values reproduce 1,626/1,626 macro outcomes. Kalshi's Bitcoin rule holds on all 1,562,514 listed contracts. Outcomes match the Deribit BTC price at the close 99.85% of the time; the 67 disagreements are all within 0.2% of the strike.
- **Exclusions:** October 2025 CPI (never published because of the shutdown), never-traded contracts, crossed quotes, ladder violations (flagged).

❓ **Likely questions:**
- *"Is this really big data?"* 7.9M option trades, 1.6M listed Bitcoin contracts with hourly candles, and vintage macro data. The challenge was less volume than alignment: matching timestamps across markets, vintages and time zones without look-ahead.

✏️ **Open edits:**
- The legend sits where the subheader goes. Move it into the chart, or use brackets ("Tested" / "Benchmarks").

---

### Slide 7 · Data exploration
🎯 **Purpose:** two facts found before the main test that shape how the test is built.

💬 **Core message:** *Prices are fair on average, but which side is "bad" changed with inflation, so we label "bad" in real time.*

👀 **What's on it:**
- **Left: calibration.** Six price buckets sit on the diagonal with 95% intervals.
- **Right top: the bad-state beta.** The S&P reaction to hawkish news was strongly negative in 2022–23 and flipped to about zero or positive in late 2023.
- **Right bottom: CPI y/y.** It fell from about 9% to about 3–4%; an amber band at 3.1–3.6% marks where hawkish news stopped hurting stocks.

🗣 **Plain:**
- "Left: if you bucket contracts by price, they pay about as often as their price says, so Kalshi is well calibrated overall. The only lean is in the cheapest contracts, which matches the longshot story, but it's within the noise."
- "Right: what counts as 'bad news' isn't fixed. When inflation was 8–9%, a hawkish surprise crashed stocks, so a hot CPI print was the bad state. Once inflation came down to about 3.5%, hawkish news stopped hurting. So we can't hard-code 'hot CPI = bad'; we let the market tell us, release by release."

🔧 **Technical:**
- Calibration: price buckets, premium regressed on a constant, standard errors clustered by release day. Overall YES +1.7¢ (t = 0.97). Cheapest bucket (≤ 10¢): priced 4.4¢, pays 2.8% (t = 1.66).
- **Why the average isn't enough:** the insurance side is sometimes the YES (hot CPI when inflation hurts stocks) and sometimes the NO, so premia on the two sides can cancel. That's why the main test flips every contract to its insurance side.
- **Label model** (notebook 5b): a pooled regression S&P return = a + b·surprise + c·surprise × last inflation. It's re-estimated before each release day on past releases only, with exponential weighting λ = 0.97 (the RiskMetrics decay, fixed in advance). Out-of-sample R² +3.3% (CPI +11.7%).
- **Labelling:** `yes_dir` = +1 if YES pays on hawkish news, −1 if on dovish news. If `yes_dir × beta < 0`, YES pays when stocks fall, so it's the insurance side. 91% of contracts get a label, but only 30% are clear-cut. Fed "hold" contracts (76) get no label.
- **Fixed rule vs market label:** the rule is "a hike, hot inflation or higher unemployment is bad" (`bad_exante`). It agrees with the market label 77% of the time in 2022 but only 44% in 2025.

🔢 **Numbers:**
- first beta ≈ −160 bp (July 2022); average about −97 bp per std. dev. in 2022
- flip in late 2023
- CPI band 3.1–3.6%

❓ **Likely questions:**
- *"Is the cheapest-bucket lean significant?"* No: t = 1.66. It points toward a longshot bias but isn't proof. That's why the bullet says "leans".
- *"Isn't estimating the label from stock reactions circular?"* No look-ahead: each beta uses earlier releases only, and the model was chosen on its S&P fit, never on Kalshi premia.
- *"Why does GDP look odd?"* Stronger GDP comes with falling stocks (corr −0.61): good news is bad news, because growth means tightening.

⚠️ **Don't say:** "our labels are accurate." Say: *"Only 30% are clear-cut, so we report three labelling methods, and they agree."*

✏️ **Open edits:**
- **Subheader:** *Hawkish news stopped hurting stocks in late 2023, so we label "bad" in real time*
- **Bullets:**
  - **Fair on average.** Every bucket's interval covers the diagonal; only the cheapest bucket leans dear (4.4¢ vs 2.8%), the longshot pattern.
  - **But an average can hide a premium.** The insurance side is sometimes YES and sometimes NO, so overpricing on each side can cancel out.
  - **And "bad" flips with inflation.** When CPI was 8–9%, hawkish news hurt stocks. Once it fell to about 3.5% in late 2023, it stopped.
- **Box:** **The fixed rule "a hike or hot CPI is bad" matches the market 77% of the time in 2022, only 44% by 2025**
- Align the graph's left edge with the title.

---

### Slide 8 · Macro results
🎯 **Purpose:** the first main result: the formal insurance test on Fed and CPI contracts.

💬 **Core message:** *No detectable insurance premium: read macro prices as probabilities. The Fed is a precise zero; for CPI only large premia are ruled out.*

👀 **What's on it:** a forest plot (estimate ± 95% interval).
- **Main test:** all macro, CPI only, FOMC only.
- **Robustness (grey dots):** 30 days before, 7 days before, continuous label, economic-rule label, Kalshi surprises.
- **Detection threshold:** an amber dashed line at ≈5.4¢ marks the smallest detectable premium.

🗣 **Plain:** "We flipped every contract to the side that pays when stocks fall and compared it with contracts at the same price. The insurance side is 1.7 cents dearer, but that's well within noise. For Fed contracts it's essentially zero, very precisely. Honest caveat: with 140 release days, we could only have seen a premium of about 5 cents or more."

🔧 **Technical:**
- Regression: `premium ~ 0 + C(price bucket) + ins`, where `ins = +1` if YES is the insurance side and −1 if NO is. The **coefficient on `ins` is the insurance premium at a given price**: the bucket dummies absorb the longshot bias.
- Main sample: 1 day before, 1,608 contracts, 140 release days, clustered by release day.
- Extra checks:
  - YES-insurance +1.1¢ vs NO-insurance +5.7¢, not distinguishable (p = 0.71)
  - Kalshi's expected value doesn't tilt toward the bad state vs Bloomberg (+0.012 std. dev., CI −0.06 to +0.09)
- Power: MDE ≈ 2.8 × 1.93 ≈ 5.4¢.

🔢 **Numbers:**

| Specification | Premium |
|---|---|
| All macro | **+1.7¢ [−2.0, +5.5]** |
| CPI only | +3.1¢ [−1.8, +7.9] |
| FOMC only | **−0.4¢ [−1.1, +0.4]** |
| 30d / 7d before | +2.0¢ / +1.1¢ |
| Continuous label / economic rule | +3.1¢ / +2.5¢ |
| Kalshi surprises | +2.2¢ |
| All variants | +1.1 to +3.1¢, none significant |

❓ **Likely questions:**
- *"Isn't this just low power?"* Partly, and we say so: we can only see premia above about 5.4¢. But the Fed is precise: a premium above half a cent is ruled out.
- *"Every estimate is positive; isn't that evidence?"* The estimates reuse the same contracts, so eight positive numbers aren't eight pieces of evidence. The pre-specified test has t below 1.
- *"Few clusters for FOMC (26)?"* The standard errors are probably too small, so a wild-cluster bootstrap would make "not significant" even stronger.
- *"Cheap bad-state contracts priced 4.3¢ paid 1.1%?"* Suggestive only: 2 payoffs, found by looking at a figure. The proper test is +3.4¢, t = 1.7, n.s.

⚠️ **Don't say:** "we proved there's no premium." Say: *not detected; large premia ruled out; a precise zero for the Fed.*

✏️ **Open edits:**
- **Subheader:** *No detectable premium, though only premia above about 5.4¢ could have been seen*
- **Bullets:**
  - **Positive everywhere, never significant.** All five checks land between +1.1¢ and +3.1¢; none rules out zero.
  - **The Fed is a precise zero.** −0.4¢, with an interval that rules out even a half-cent premium.
  - **"Not detected" isn't "zero".** With 140 release days, only premia above ≈5.4¢ were visible. CPI could still hide a small one.
- **Box:** **"No premium to strip out: Fed prices are probabilities, and any CPI premium is under about 5¢"**
- "bad_prob" → "probability-weighted"; shorten the band label; start the band on the dashed line.
- **Say out loud:** "price-bucket fixed effects compare contracts at the same price, so this is the premium net of the longshot bias".

---

### Slide 9 · Bitcoin method
🎯 **Purpose:** explain why Bitcoin and how we get an independent probability from options.

💬 **Core message:** *Bitcoin gives 894 independent days and a second market (options) pricing the same bet. We translate option prices to Kalshi's horizon, and the translation checks out.*

👀 **What's on it:**
- **Timeline:** Kalshi settles at 17:00 ET; Deribit options expire 10–11 hours later (08:00 UTC).
- **Three steps:** fit the smile → rescale to 6 hours → read each strike.
- **The smile:** implied volatility rises away from the price, more on the crash side.
- **Checks:** correlation 0.998, method bias ≤ 0.56¢.

🗣 **Plain:** "Macro gave us only 140 events. Bitcoin gives us a new event every day, and professional options traders price the very same bet. But the options expire later in the night, so we convert their view to Kalshi's 5 p.m. deadline. The converted probabilities match Kalshi's prices almost perfectly near the current price, so the conversion works."

🔧 **Technical:**
- **Kalshi contract:** "BTC above K at 17:00 ET", priced 6 hours before the close (main horizon; 1h and 12h for robustness; 24h dropped because contracts are listed only about 25h before).
- **Step 1:** fit a quadratic implied-volatility smile on the last 2 hours of Deribit trades.
- **Step 2:** rescale volatility to Kalshi's horizon, σ√τ times an **intraday factor f ≈ 1.14**. US hours are about 14% more volatile than the night. f is estimated on past days only (at least 60) and is stable quarter to quarter (1.125–1.154).
- **Step 3:** read each Kalshi strike at the same std. dev. distance. Digital probability = N(d₂) + smile-slope term.
- **Assumptions:** (1) volatility accrues unevenly through the day (handled by f); (2) the smile keeps its shape across maturities, checked three ways, with method bias ≤ 0.56¢ (A), 0.11–0.40¢ (B), 0.39¢ (C).
- **Validation:** correlation 0.996–0.998 with Kalshi; 0 of 35,624 probabilities break the ladder (a higher strike never gets a higher probability).
- Each contract becomes a tail event: **crash** (ends below K) or **rally** (ends above K). The conclusions use 1–3 std. dev.

🔢 **Numbers:**
- smile at 3–4 std. dev.: 1.73× ATM volatility below the price, 1.58× above
- median ATM volatility 44.4%
- 14,487 Kalshi quotes at 6h

❓ **Likely questions:**
- *"Why Bitcoin? It has nothing to do with macro risk."* Power (894 days vs 140) and a benchmark for the same event. A crash is a bad state for holders, so crash vs rally is an insurance test, just not a macro one.
- *"Isn't f a free parameter?"* It's the one input prices can't check, so we bracket it from f = 1 to its maximum. The far-tail gap holds throughout.

✏️ **Open edits:**
- Smile y-axis should start at 100%.
- Add a worked example: *at 50% annual vol, BTC moves about 1.3% over 6 hours, so a strike 3% above is 2.3 std. dev. away.*

---

### Slide 10 · Bitcoin tails
🎯 **Purpose:** the H2 test: are crash tails dearer than rally tails?

💬 **Core message:** *Both tails are overpriced by about the same amount, so it's not crash insurance.*

👀 **What's on it:** premium by side (crash amber, rally blue) for Kalshi and for options (Deribit), with intervals, and crash − rally at about zero.

🗣 **Plain:** "Bets on a big Bitcoin move cost about 5.6 cents but happen only about 3% of the time, so people overpay by 2.5–3 cents. If this were insurance, bets on a crash would be dearer than bets on a rally. They aren't: both sides are overpriced alike."

🔧 **Technical:**
- 1–3 std. dev., 6h horizon, clustered by day (about 810 days per side).
- Kalshi − realised: crash **+2.51¢ (t 5.71)**, rally **+3.01¢ (t 6.97)**; crash − rally −0.50¢ (t −0.80) at the same distance, **−0.58¢ (t −0.60) at the same price**.
- Deribit − realised: crash +2.00¢ (t 4.6), rally +1.92¢ (t 4.5); crash − rally −0.31¢ at the same price.
- Holm and Benjamini–Hochberg on the nine main tests: the six significant ones all survive. Week and month clusters: same conclusions.
- Floor check: at 2–3 std. dev., dropping quotes at the 1–2¢ price floor leaves the premium at +2.68 / +2.22¢.

❓ **Likely questions:**
- *"Why does Deribit overprice too?"* The variance risk premium: implied vol 50.1% vs realised 47.1%. Near the price both markets overprice alike; what's Kalshi-specific is the far tail (next slide).
- *"Could traders be hedging crypto portfolios?"* Then the crash side would carry the premium. It doesn't.
- *"Peso problem?"* Beyond 3 std. dev. no crash ever happened, which is why conclusions use 1–3 std. dev.

⚠️ **Don't say:** "it's all longshot bias." Say: *"it's symmetric, so it isn't crash insurance; part of it is shared with options, a variance premium."*

✏️ **Open edits:**
- Title: **"Crashes and rallies are overpriced alike"**
- Box: **"A longshot pattern, not crash insurance"**
- Dots + interval lines, an amber zone labelled "what crash insurance would predict", and t-stats in small grey text.

---

### Slide 11 · Kalshi vs options
🎯 **Purpose:** the extension: does Kalshi price risk like the option market?

💬 **Core message:** *Near the price, Kalshi matches the options market. In the far tails it charges 1.3–1.6¢ extra, on both sides, and less every year.*

👀 **What's on it:** the Kalshi − options gap by std. dev. distance (1–2 vs 2–3) and side, with the method error (0.56¢) as a dashed line, plus the gap by year next to the spread.

🗣 **Plain:** "Compared with professional options traders, Kalshi agrees almost perfectly for ordinary moves. Only for the rare, far-out moves does Kalshi charge more, about 1.5 cents, on crashes and rallies alike. That extra has been shrinking as Kalshi got busier and its spread fell from 4 cents to 1."

🔧 **Technical:**
- Gap 2–3 std. dev.: **+1.31¢ crash, +1.62¢ rally**, far above the 0.56¢ method bound. It holds for every f (f = 1 and f_max: 1.03 / 1.39¢), inside traded strikes only, at 1h and 12h, and in every volatility regime. It's the most robust Bitcoin result.
- Gap 1–2 std. dev.: depends on f, so it's not used. Overall 1–3: +0.51¢ (crash, within error) and +1.09¢ (rally).
- By year (1–3 std. dev.): 2024 0.86 / 1.40¢ → 2026 0.40 / 0.97¢, about −0.45¢ (t −2.9, −2.2). Median spread 4¢ (2024–25) → 1¢ (2026).
- Without floor quotes, the 2–3 std. dev. gap gets *larger* (1.48 / 1.81¢).

❓ **Likely questions:**
- *"Is the gap just your method?"* We bounded the method's bias three ways (≤ 0.56¢); the far-tail gap is 2–3× that and survives every check. The near-price gap doesn't, so we don't claim it.
- *"Why is it shrinking?"* It looks like a young-market effect: as liquidity arrives, the extra fades. That's correlation over three years, not proof of cause.

⚠️ **Don't say:** "liquidity caused it to close." Say *"it has shrunk as the spread fell."*

✏️ **Open edits:**
- Title: **"Kalshi charges extra for rare moves, and less every year"**
- Typo "BITCOINT"; y-axis ticks; a "method error 0.56¢" label; "spread 4¢ / 1¢" under the years.
- **New graph:** `assets/graphs/10_btc_gap_wide.png` (both panels, 2/3 of the slide width, short). It goes under a full-width text box, the same layout as slide 12. It already includes the y-axis ticks, method-error labels and spread labels.

---

### Slide 12 · Fear and the spread
🎯 **Purpose:** two final checks: H3 (does the premium grow with fear?) and "can anyone profit?"

💬 **Core message:** *Fear doesn't move the premium, and the spread eats most of it: what remains is a markup lottery buyers pay, not free money.*

👀 **What's on it:**
- **Left:** crash and rally premium on calm, normal and volatile days (DVOL terciles).
- **Right:** premium at the bid, the mid and the ask.
- **Right panel:** who pays the markup?

🗣 **Plain:**
- "If this were insurance, people would pay more for it when markets are scared. They don't: the premium is the same on calm and stormy days."
- "Can you make money selling these overpriced bets? A buyer overpays by about 4 cents, but a seller only collects 1 to 1.5, which is what options sellers earn too. There's no Kalshi-only edge left."

🔧 **Technical:**
- By volatility regime (calm / middle / volatile): crash 2.46 / 2.83 / 2.18¢, rally 2.92 / 3.21 / 2.99¢. The change isn't significant; the interval for the change is wide (−2.7 to +2.2¢), so a large change can't be excluded.
- The apparent rise of the Kalshi − options **gap** on volatile days is a method effect: net of the method bias it's +0.15¢, n.s. (9e.3–9e.4).
- Bid / mid / ask: seller at the bid **+1.01¢ (t 2.30) / +1.54¢ (t 3.55)**; mid +2.51 / +3.01¢; buyer at the ask **+4.00 / +4.48¢**.
- At the bid, Kalshi − options = −0.98 to +0.41¢, so the cross-market gap can't be captured.
- Fees aren't modelled: taker fee ≈ 0.07 × p(1−p), about 0.4¢ on a 5.6¢ contract.

❓ **Likely questions:**
- *"So can you make money?"* In sample, selling tails at the bid beat outcomes by 1–1.5¢ before fees. But that's compensation for carrying tail risk, about what options pay; the Kalshi-specific gap disappears at the bid. Not a strategy.

⚠️ **Don't say:** "the gap rises with volatility" or "you can make money on Kalshi."

✏️ **Open edits:**
- **Subheader** (it currently contains the macro slide's takeaway by mistake): *Two last checks: does the premium grow when markets are nervous, and can a trader actually capture it?*
- **Top box, split over the two charts:**
  - **Fear doesn't raise it.** Crash premium 2.2–2.8¢, rally 2.9–3.2¢, on calm and volatile days alike. The crash side is never dearer, so H3 is not detected.
  - **The spread eats most of it.** A buyer at the ask overpays by 4.0–4.5¢. A seller at the bid gets only 1.0–1.5¢, before a fee of about 0.4¢.
- **Right panel "WHO PAYS?":**
  - buyers at the ask: about 4¢ over the odds
  - sellers at the bid: 1.0–1.5¢, the same as options
  - **"What remains is a markup lottery buyers pay, not free money"**
- "middle" → "normal days"; days per group under the labels.

---

### Slide 13 · Conclusions *(you present this)*
🎯 **Purpose:** bring the evidence together against the hypotheses and say what it means for real users.

💬 **Core message:** *A Kalshi price is a probability, plus a longshot markup on rare events, with no detectable insurance premium.*

👀 **What's on it:**
- **Title:** "Kalshi overprices rare events, not bad times".
- **Subheader:** the one-sentence answer.
- **Three cards:** for policymakers, for anyone reading tail prices, for markets.
- **Verdict table:** H1–H3 + extension.

🗣 **Plain:** "Put together: for macro, the prices are honest probabilities, with no hidden insurance premium we can detect. In Bitcoin, rare moves are overpriced, but crashes and rallies alike, which is the lottery-ticket story, not insurance. And Kalshi tracks options closely, charging a little extra only for the rarest moves, and less every year."

🔧 **Technical:** the verdicts.

| | Verdict | Evidence |
|---|---|---|
| H1 | ✕ Not detected | +1.7¢, interval −2.0 to +5.5 (large premia ruled out); Fed −0.4¢ [−1.1, +0.4] |
| H2 | – Symmetric: not crash insurance | Tails +2.5 / +3.0¢ on both sides; crash = rally; options overprice both tails too (~2¢) |
| H3 | ✕ Not detected | Same premium 30, 7 and 1 day before (macro), and on calm vs volatile days (Bitcoin) |
| Ext. | ✓ Yes, except far tails | Correlation 0.998; +1.3 / +1.6¢ above options at 2–3 std. dev., shrinking |

What it means:
- **Policymakers:** no risk premium to strip out of Fed and CPI prices at our precision (for the Fed, none above half a cent).
- **Readers of tail prices:** shade them down 2–3¢. A 5¢ Bitcoin tail happens about 3% of the time.
- **Markets:** the extra over options has shrunk as the spread fell from 4¢ to 1¢, and at the bid it's already gone.

**Why H2 says "symmetric", not "longshot, not risk":** options overprice both tails by about 2¢, which is a variance risk premium (a risk premium, just symmetric). So the total 2.5–3¢ isn't all longshot. What we can say is that it isn't *crash insurance* (symmetric), and that the Kalshi-only far-tail extra (1.3–1.6¢) is the longshot part.

❓ **Likely questions:**
- *"What should a central bank do?"* Read Fed and CPI prices as probabilities; shade far-tail prices down 2–3¢.
- *"Do prediction markets price risk like financial markets, then?"* Near the price, yes (0.998 with options). In the far tails, Kalshi is dearer than options, though less so as it matures. Neither shows a crash-specific premium.
- *"Is 2¢ economically meaningful?"* On a 5¢ tail it's about 40% of the price, so yes for anyone reading tail prices as odds. On a 50¢ contract it's fee-sized.

⚠️ **Don't say:** "Kalshi has no risk premium at all."

✏️ **Open edits:**
- typos "pirce" → price, "taim" → tail, "3% of times" → "of the time", "BOTH" → both, "s.d." → std. dev.
- "closing as liquidity arrives" → "has shrunk as the spread fell from 4¢ to 1¢"
- "premia > 5.5¢ ruled out" → "interval tops out at +5.5¢: large premia ruled out"
- H labels must match slide 4
- in your script, "read the bar" → "read the subheader"

---

### Slide 14 · Limits, next steps, why it matters *(you present this)*
🎯 **Purpose:** show you know exactly where the evidence stops, how you'd extend it, and why the question matters.

💬 **Core message:** *Our tests rule out large premia, not small ones; each next step closes one gap, and the stakes grow as more people read these prices as forecasts.*

👀 **What's on it (new layout):** numbered limits on the left (wider), next steps on the right (one line each, tagged with the limit they fix), and a full-width "Why it matters" box.

**Title:** "Where our evidence runs out, and why it still matters"

**Subheader:** *Our tests rule out large premia, not small ones; each next step closes one of these gaps*

| # | Limit | What it means for us |
|---|---|---|
| 1 | **Few macro events:** 140 release days | Premia below ≈5.4¢ are invisible, so "no premium" means "no large premium" |
| 2 | **Fragile bad-state labels:** 30% clear-cut; the stock reaction is noisy and flips sign | Three labelling methods, all +1.7 to +3.1¢, none significant |
| 3 | **Rare far tails:** 2–3 std. dev. moves in 0.5–0.8% of quotes; no crash beyond 3 | The far-tail gap rests on few outcomes |
| 4 | **Fees not modelled:** up to 1.7¢ at 50¢, 0.3¢ at 5¢ | We describe pricing, not profits |

Next steps:
- **Live test:** 9 Dec FOMC, 10 Dec CPI, prices scored out of sample *(→ limit 1)*. Say "this week" only if snapshots are being taken.
- **Weather placebo:** temperature has no link to stocks, so any tail markup there is pure longshot. The data is downloaded. *(→ separates longshot from risk; the most important next step)*
- **Rates vs the 2-year yield and SOFR:** a second benchmark for macro, like options for Bitcoin (Piazzesi–Swanson) *(→ limits 1–2)*
- **Machine-learning calibration:** a correction that stays monotone in price, tested release by release *(→ limit 2)*
- **Who earns it:** maker vs taker trades, plus a Polymarket cross-check *(→ limit 4)*

Why it matters (box): **"As more people read prediction markets as forecasts, knowing which prices to take at face value matters"**. Say aloud:
1. **Policy:** Fed researchers already treat Kalshi prices as forecasts (Diercks, Katz & Wright 2026), and we show when that's safe.
2. **Public reading:** media and investors quote tail prices as odds, but a 5¢ tail happens about 3% of the time.
3. **Method:** a contract-level test with a matched options benchmark works for any event market.

❓ **Likely questions:**
- *"What would change your conclusion?"* A significant gap between bad and good contracts at the same price, a crash premium that grows with volatility, or a weather placebo with no longshot bias (which would make the tail pattern look like risk).
- *"Why no live test / H4 / H5 yet?"* We prioritised identification; the options comparison proved most informative. The data for the rates test is downloaded.
- *"Did you pre-register?"* Hypotheses were in the README beforehand and the decision rules were fixed before testing, but there's no frozen pre-registration document.

✏️ **Open edits:**
- the subheader currently repeats slide 13, typo included; replace it
- fix the fee line ("a 1–2¢ premium is fee-sized" is wrong for tails)
- drop "(H4)" and "(H5)"
- page number "16 / 15"

---

## 3. How the slides connect: the logic chain

```
1 Title ─ "Is a price a probability?"
2 Agenda ─ one question, two markets
3 Theory ─ two stories (insurance vs longshot) look the same for cheap bad-state bets
4 Question ─ tests where they disagree: same price, opposite state (H1, H2) + risk (H3)
        │
5 Pipeline + 6 Data ─ can we trust the prices and outcomes? Yes, every settlement verified
7 Exploration ─ fair on average, but "bad" moves → label it in real time
        │
8 Macro (H1) ─ no detectable premium; Fed a precise zero; power limit 5.4¢
        │  "few events" → need a market with many events and a benchmark
9 BTC method ─ 894 days + options as a second opinion; method validated
10 BTC tails (H2) ─ both tails overpriced, crash = rally → not insurance
11 Kalshi vs options (Ext.) ─ match near price, far-tail extra, shrinking
12 Fear & spread (H3 + trading) ─ no rise with fear; no free money
        │
13 Conclusions ─ probability + longshot markup, no insurance premium
14 Limits & next ─ where it stops, weather placebo, why it matters
```

**The hand-overs, one sentence each:**
- 4 → 5: "Now, how we built the data to run these tests."
- 7 → 8: "With that label in hand, the main test."
- 8 → 9: "Macro gives us few events. Bitcoin gives us many more, and a second market."
- 12 → 13: "Let's put it all together against our hypotheses."
- 13 → 14: "Of course, our evidence has limits."

---

## 4. What the team actually did: tasks behind the deck

| Stage | Task | Where | Output |
|---|---|---|---|
| Ingest | 7 download scripts (Kalshi macro, Kalshi BTC, Kalshi weather, Deribit, FRED/ALFRED, FOMC calendar, S&P 500); cached, resumable | `scripts/fetch_*.py` | `data/raw/` (read-only) |
| Clean macro | Map series to families and `yes_is_bad`; strikes from tickers; drop Oct-2025 CPI, untraded, crossed; rebuild true release times | notebook §2 | contracts table `m` |
| Prices | Last usable quote before release − horizon (30d / 7d / 1d); assert no post-release price | §3 | `px` |
| Quality | Coverage, ladder check, Fed bins sum to 1, calendar figure | §4 | flags, figure |
| Panel | Contract × horizon with price, outcome, premium, labels | §5 | `macro_panel.parquet` |
| Labels | Surprises vs Bloomberg; S&P reaction; 6 label models compared out of sample; pooled model; real-time beta per release day | §5b | `macro_panel_labelled.parquet` |
| Macro tests | Calibration (6a); insurance premium with bucket FE (6b); 8 robustness variants (6c) | §6 | forest plot |
| BTC panel | 17:00 ET daily contracts; quotes at 1h / 6h / 12h; settlement checks | §7 | `bp` (in memory) |
| Options | 7.9M Deribit trades → intraday factor f → smile fits → probability at each Kalshi strike; maturity checks | §8 | `q` |
| BTC tests | Tails vs outcomes (9b), Deribit vs outcomes (9c), Kalshi − Deribit (9d), Holm / BH (9d.2) | §9 | tail and gap figures |
| BTC robustness | f, volatility regimes, horizons, bid/ask, by year, smile range, week/month clusters | §9e | robustness tables |
| Presentation | Deck style (`deck_style.py`), graphs (`build_assets.py`), plan and scripts (`PRESENTATION.md`), Q&A (`QA_PREP.md`) | `reports/presentation/` | this deck |

**Design decisions to be able to defend:**
- **Market label as the main label, economic rule as robustness.** The rule stopped matching the market after 2023.
- **Bloomberg surprises, not Kalshi's.** Kalshi's would contain the premium being tested.
- **1 day as the main macro horizon; 6h for Bitcoin.** For Bitcoin, 6h gives the most quotes and the smallest horizon gap with options.
- **1–3 std. dev. for Bitcoin tests,** fixed in advance. Beyond 3, more than half the quotes sit at the price floor and no crash happened.
- **Clustering by release day / day.** Contracts on one outcome aren't independent.

---

## 5. What we did *not* do (say it before they ask)

| Not done | Why | Honest line |
|---|---|---|
| H4: co-movement with rates (Piazzesi–Swanson) | About 30 meetings, 93% of Fed surprises zero | "Planned with the rates data, already downloaded" |
| H5: machine-learning calibration | Prioritised identification | "Next step: LightGBM, monotone in price, validated release by release" |
| Weather placebo | Data downloaded, not cleaned | "Our cleanest next test: pure longshot, no risk" |
| Live test 9–10 Dec | Snapshots / pre-registration not set up (check with the team) | Depends on the team: "happening this week" or "first next step" |
| Fees | Need trade-level maker/taker data | "We report bid and ask as bounds: pricing, not profits" |
| Polymarket | Thin resolved history | "A cross-platform check is a next step" |
| Logit calibration regression from the README | Not run | Don't claim it |
| Wild-cluster bootstrap for few clusters | Not run | "Would only strengthen 'not significant'" |

---

## 6. Numbers master table

| Topic | Number |
|---|---|
| Macro universe | 4,123 contracts · 9 series · 171 release days since Jul 2021 |
| Macro main test | 1,608 contracts · 140 release days · 1 day before |
| Insurance premium | **+1.7¢ [−2.0, +5.5]** |
| CPI / Fed | +3.1¢ [−1.8, +7.9] / **−0.4¢ [−1.1, +0.4]** |
| Smallest detectable premium | ≈ 5.4¢ (5%, 80% power) |
| Macro robustness | +1.1 to +3.1¢, none significant |
| Calibration | YES +1.7¢ too dear, t = 0.97 · ≤ 10¢: priced 4.4¢, pays 2.8% (t 1.66) |
| Labels | 91% labelled · 30% clear-cut · OOS R² +3.3% (CPI +11.7%) · rule agreement 77% (2022) → 44% (2025) |
| Beta | ≈ −160 bp first (Jul 2022) · −97 bp avg 2022 · flip late 2023 · CPI band 3.1–3.6% |
| Verification | 1,626 / 1,626 macro · 1,562,514 / 1,562,514 BTC · 99.85% match Deribit · 6 events traded after release |
| Bitcoin | 44,385 contracts · 894 days (Mar 2024–Nov 2026) · 7.9M option trades |
| Method | f ≈ 1.14 · bias ≤ 0.56¢ · corr 0.998 · 0 of 35,624 ladder breaks · ATM vol 44.4% |
| BTC tails (1–3 std. dev.) | cost 5.6¢, happen 2.6–3.1% · crash **+2.51¢ (t 5.71)** · rally **+3.01¢ (t 6.97)** |
| Deribit tails | +2.00 / +1.92¢ · implied vol 50.1% vs realised 47.1% |
| Crash − rally (same price) | Kalshi −0.58¢ · Deribit −0.31¢ (n.s.) |
| Kalshi − Deribit, 2–3 std. dev. | **+1.31¢ crash · +1.62¢ rally** |
| Gap by year | 0.86 / 1.40¢ (2024) → 0.40 / 0.97¢ (2026) · spread 4¢ → 1¢ |
| Volatility regimes | crash 2.46 / 2.83 / 2.18¢ · rally 2.92 / 3.21 / 2.99¢ |
| Bid / ask | seller at bid +1.01 / +1.54¢ · buyer at ask +4.00 / +4.48¢ · at bid vs options −0.98 to +0.41¢ |
| Fees | 0.07 × p(1−p): 1.7¢ at 50¢ · 0.3¢ at 5¢ |
| Multiple testing | 6 of 9 significant; all 6 survive Holm and BH |

---

## 7. Self-test: 20 questions

Cover the answers and try them out loud.

1. **What is the premium?** Price minus outcome, averaged over many contracts. Positive = overpriced.
2. **Why can't we just check whether cheap bad-state contracts are overpriced?** Both stories predict that. We need same price, opposite state.
3. **How does the macro test absorb the longshot bias?** Price-bucket fixed effects: we compare insurance and non-insurance sides within the same price bucket.
4. **Why flip contracts to the insurance side?** The insurance side is sometimes YES and sometimes NO; unflipped, the premia cancel.
5. **How is "bad" defined?** From the market: the real-time S&P reaction to hawkish news, estimated on past releases only. If YES pays on news that hurts stocks, YES is the insurance side.
6. **Main macro result?** +1.7¢, interval −2.0 to +5.5, not significant.
7. **Why is the Fed result important?** It's precise: −0.4¢ [−1.1, +0.4], so a premium above half a cent is ruled out.
8. **What's the power limit?** About 5.4¢ with 140 release days.
9. **Why add Bitcoin?** 894 days (power) and options as a second market pricing the same bet.
10. **What's the main difficulty in comparing Kalshi and Deribit?** Different expiry times (10–11 hours apart). We rescale volatility with f and the smile.
11. **How do we know the method works?** Correlation 0.998, no ladder violations, method bias ≤ 0.56¢.
12. **Bitcoin tail premium?** Crash +2.51¢, rally +3.01¢, both strongly significant.
13. **Why isn't that insurance?** The crash side isn't dearer (−0.58¢ at the same price, n.s.).
14. **Why do options overprice tails too?** The variance risk premium (implied 50.1% vs realised 47.1%).
15. **What's Kalshi-specific?** The far-tail gap over options: +1.31 / +1.62¢ at 2–3 std. dev.
16. **Is the gap stable?** It's shrinking, about −0.45¢, as the spread fell from 4¢ to 1¢.
17. **Does the premium rise with volatility?** No. It's similar on calm, normal and volatile days.
18. **Can you make money?** A seller at the bid beat outcomes by 1.0–1.5¢ before fees, in sample, but that's about what options pay. The Kalshi-specific gap can't be captured.
19. **Weakest link?** The bad-state label: 30% clear-cut, OOS R² +3.3%. That's why there are three label methods.
20. **One-sentence answer?** A Kalshi price is a probability, plus a longshot markup on rare events, with no detectable insurance premium.

---

## 8. Open edits checklist (latest decisions)

Deck-wide:
- [ ] Page totals consistent ("x / N"); kicker numbers follow the agenda (01–06)
- [ ] One footer title, matching the title slide
- [ ] Vocabulary: "std. dev." not "sd"/"s.d."; "¢" right after numbers; en dash in ranges (2–3¢); curly double quotes
- [ ] Colours: amber = bad / crash, blue = good / rally / Kalshi, navy for neutral headers and H labels, grey = benchmark / n.s.
- [ ] Subheaders all in the same dark italic (not amber)
- [ ] One takeaway box per slide, on one or two lines, not repeating the title or subheader

Slide by slide:
- [ ] **3:** swap charts; navy longshot header; unbold formula + definition line; "contracts"; citation in grey
- [ ] **4:** relabel H1 / H2 / H3 (or match the conclusions exactly); navy labels; column padding; shorter box
- [ ] **7:** subheader quote mark and shorter version; bullet fixes ("an average", "8–9%" on one line, "bucket"); box naming the fixed rule; align graph
- [ ] **8:** subheader; three bullets; new box; "probability-weighted"; band label
- [ ] **12:** replace the wrong subheader; split top box; "Who pays?" panel; "normal days"
- [ ] **13:** H2 → "Symmetric: not crash insurance" + options evidence; H3 evidence fixed; typos; "has shrunk as the spread fell"
- [ ] **14:** new title, subheader, numbered limits with "what it means", tagged next steps, "Why it matters" box; fix fee line; drop H4 / H5

With the team:
- [ ] Live-test snapshots for 9–10 Dec: running or not? (decides "this week" vs "next")
- [ ] Who presents which slides; one-line "who did what" per person
- [ ] Run time of the notebook (don't guess if asked)
