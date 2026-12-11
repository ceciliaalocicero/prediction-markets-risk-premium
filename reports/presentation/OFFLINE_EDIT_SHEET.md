# Offline edit sheet: final deck pass

Everything decided in the 6 Dec design session, in one place, for editing without internet.
Numbers are from the "Reading" cells of `notebooks/p1_data_cleaning.ipynb`. The full plan and scripts are in `PRESENTATION.md`; this sheet is the short version plus the new wording.

**Contents:** 0 Before you board · 1 Deck-wide fixes · 2 Slide by slide · 3 Numbers cheat sheet · 4 Say this, not that · 5 Timing · 6 Still open with the team

---

## 0. Before you board (needs internet)

- [ ] **Save the canvas designs.** The canvas ("Title slide: funky graphic directions", with the agenda trading ticket) only opens online. Screenshot or export each board you might use: token burst, sharks, ticker, 34-in-100, agenda ticket.
- [ ] **Copy the new graphs into the deck** (they are local files, so this also works offline):
  - `assets/graphs/06_exploration.png`: slide 7, both graphs in one figure, deck style
  - `assets/graphs/00_title_tails_on_navy.png` / `00_title_tails.png`: optional bell-curve motif (title / closing slide)
- [ ] **Ask whoever has the Drive data** to run `ds.calibration(table)` and `ds.bad_state_beta(days)` in the notebook (lines in `PRESENTATION.md` §1). `06_exploration.png` is traced from the notebook's own figures; it matches the printed numbers, but the exact redraw is better if someone can run it.
- [ ] **Live test:** confirm whether anyone is taking Kalshi snapshots for the 9 Dec FOMC and 10 Dec CPI. If nobody is, slide 14's "this week" chip becomes "next".
- [ ] **Fonts:** the deck uses Avenir Next (built into macOS). Nothing to download.

---

## 1. Deck-wide fixes (do these first, 10 minutes)

- [ ] **Page totals:** slides show "x / 12" but the deck has 14 slides (13 / 12, 14 / 12). Set them all to "x / 14".
- [ ] **Kicker numbers follow the agenda sections:** 01 The Question (slides 3–4) · 02 Data and Pipeline (5–6) · 03 Data Exploration (7) · 04 Macro Results (8) · 05 Bitcoin Results (9–12) · 06 Conclusions and Next Steps (13–14). Slide 3 currently says "01 | THE QUESTION": correct. Check the rest against this list.
- [ ] **Typos:** "BITCOINT RESULTS" (slide 11) → BITCOIN · "carry **and** insurance premium" (slide 4) → **an**.
- [ ] **One footer title everywhere** and the same as the title slide, or drop it. Right now the footer says "Do prediction markets price risk like financial markets?" while the title slide says "Prediction markets and risk premia".
- [ ] **One vocabulary:** "std. dev." (not "sd") · "dearer" for "more expensive" · "¢" straight after the number (+1.7¢).
- [ ] **Subheaders:** italic, 18–20 pt, slate, right under the title, one line (two at most), full sentence.
- [ ] **Colour meaning never changes:** amber = bad state / crash / threshold · blue = good state / rally / Kalshi · grey = benchmark / not significant.
- [ ] **One takeaway box per slide**, and it must not repeat the title (see slides 8, 10, 12).

---

## 2. Slide by slide

Each slide: title (★ = chosen) · subheader · right column · takeaway · edits to make.

### 1 · Title
- **Title:** What does a 34¢ prediction market price really mean? *(or keep "Prediction markets and risk premia")*
- **Subheader:** *A probability, or a probability plus a premium for bad times? Evidence from Kalshi macro and Bitcoin contracts, 2021–2026.*
- **Graphic:** pick one canvas board (sharks in the tails or token burst recommended), right ~35% of the slide, starting right of where the title ends.

### 2 · Agenda
- **Title:** Agenda · **Subheader:** *One question, two markets, four findings.*
- **Graphic:** trading ticket from the canvas (order book + 30-day price + "34% … or 34% + a premium for bad times?"). Illustrative prices; keep the "Illustrative contract, not a real quote" line.

### 3 · Two reasons
- **Title:** Insurance or lottery ticket? Two ways a price beats the odds
- **Subheader:** *Both stories make cheap bad-state contracts look overpriced, so we need tests where they disagree.*
- **Right column:**
  - **premium = price − outcome**: *averaged over many contracts · above 0 = overpriced*
  - **Insurance (asset pricing)**, amber heading: `p = π + Cov(m, 1_bad) / E[m]`: *pays when times are bad, so trades above its probability*
  - **Longshot bias (betting)**, navy heading: *cheap contracts are overpaid, whatever they pay on (Bürgi, Deng & Whelan 2025)*
- **Takeaway:** **Bad outcomes are usually cheap, so both stories predict the same overpricing. Our tests must tell them apart.**
- **Edits:** delete the duplicate "Bad outcomes are cheap…" line from the right column · "Illustration, not data" as a small grey line under the charts.

### 4 · Research question
- **Title:** Fear or longshots? Three tests that tell them apart
- **Subheader:** *Are contracts that pay in bad states priced above how often they pay, beyond the longshot bias?*
- **Right column:** WHERE WE STAND (small caps)
  - **Diercks, Katz & Wright (2026, Fed):** Kalshi forecasts are accurate, with suggestive, distribution-level hints of risk premia
  - **Bürgi, Deng & Whelan (2025):** longshot bias across 300k+ Kalshi contracts, our main confound
  - **Piazzesi & Swanson (2008):** fed funds futures carry time-varying risk premia, the design we borrow
  - **What we add:** a contract-level test (bad vs good state at the same price) · an option benchmark (Deribit options turned into the same $1 payoff) · two markets (macro + Bitcoin, 2021–2026)
- **Takeaway:** **Our add: a contract-level test + an option-market benchmark**
- **Edits:** note under the table → *Amber rows: decisive tests, where the two explanations predict different outcomes.*

### 5 · Pipeline
- **Title:** Every rule set before we saw a result
- **Subheader:** *Six sources become two panels. Cleaning took most of the work, and no price is ever taken after the event.*
- **Cards (bold line + points):**
  1. **Two markets, six sources:** Kalshi API (macro + Bitcoin) · Deribit options · FRED/ALFRED, Bloomberg survey, S&P 500, FOMC calendar
  2. **Download once, never edit:** 7 scripts, cached and resumable · raw files read-only · uv-locked environment
  3. **Keep only prices we can trust:** true release times rebuilt (6 events traded after the data) · strikes parsed from tickers · fresh quotes, spread ≤ 10¢
  4. **Two panels:** Macro: contract × horizon, bad/good label · Bitcoin: each strike + option-implied probability
  5. **Measure the premium:** calibration by price bucket · insurance premium at the same price · BTC tails and Kalshi − Deribit gap
  6. **Try to break it:** horizon, liquidity, labels, year, volatility regime · Holm correction
- **Edits:** amber "most of the work" chip on Clean · grey output labels under the cards (raw files → parquet tables → tradable quotes → 2 panels → premium estimates → robustness table) · replace the "Python pandas…" sentence with the caption *Python · pandas · statsmodels · one notebook (sections 0–9) · 7 download scripts · uv-locked environment* · fill "XXX" with the subheader.

### 6 · Data
- **Title:** Millions of prices, every settlement verified
- **Subheader:** *Before any test, we reproduce all 1,626 macro and all 1.56 million Bitcoin settlements from independent sources.*
- **Edits:** the legend sits where the subheader goes. Move it into the chart's top-right, or replace it with brackets beside the rows: blue "Tested" (first two rows), grey "Benchmarks" (other four).

### 7 · Exploration
- **Title:** Fair on average, but "bad" depends on inflation
- **Subheader:** *Prices match outcomes overall (+1.7¢, not significant), but hawkish news stopped hurting stocks in late 2023, so we label "bad" in real time.*
- **Graph:** `assets/graphs/06_exploration.png`
- **Right column:**
  - **Fair on average:** every bucket's interval covers the diagonal; YES +1.7¢ (t = 0.97). Cheap (≤ 10¢) contracts: a mild longshot bias.
  - **But averages can hide a premium:** the insurance side is sometimes the YES and sometimes the NO, so the two can cancel.
  - **"Bad" moves with inflation:** in 2022–23 (inflation 8–9%) hawkish news hurt stocks; as CPI fell toward 3–4% in late 2023, the sign flipped.
- **Takeaway:** **So we label "bad" in real time from the market, and check it against a fixed economic rule**

### 8 · Macro results
- **Title:** Macro prices are fair: read them as probabilities *(or "No detectable insurance premium in macro contracts" if it must stay one line)*
- **Subheader (no overlap with takeaway):** *With 140 release days, any premium above ≈ 5.4¢ would have shown up; none did, and every robustness check stays between +1.1 and +3.1¢.*
- **Right column:**
  - **Positive in every specification, never significant:** +1.7¢ (95% interval −2.0 to +5.5)
  - **Fed: a precise zero:** −0.4¢; any premium above half a cent ruled out, in line with Diercks et al.
  - **Honest about power:** only premia above ≈ 5.4¢ are detectable; large ruled out, small not
- **Takeaway:** **No premium to strip: Fed and CPI prices can be read directly as probabilities**
- **Edits:** title currently wraps onto two lines and hits the "MAIN TEST" label · gap between the graph's interval labels and the bullet box.

### 9 · Bitcoin method
- **Title:** A second opinion on every Kalshi strike
- **Subheader:** *Deribit options price the same Bitcoin bet but expire 10–11 hours later, so we carry their volatility over to Kalshi's horizon.*
- **Takeaway:** **Why Bitcoin: 894 daily events (vs 140 macro days) and a second market pricing the same bet**
- **Edits:**
  - smile labels: +73% (3–4 std. dev. below) · +58% (above) · "crash side 0.10–0.15 higher at the same distance" · "median at-the-money vol 44%" · caption *A single volatility (dashed) would miss both tails, so every strike gets its own.*
  - worked example under the timeline: *With volatility at 50% a year, Bitcoin moves about 1.3% over 6 hours, so a strike 3% above the price is 2.3 std. dev. away.*
  - step 2: *f ≈ 1.14: US hours are 14% more volatile than the night*
  - checks bar in plain words: markets agree almost everywhere (0.998) · a higher strike never gets a higher probability (0 of 35,624) · 0.56¢ is the bar any gap must clear
  - smile y-axis starts at 90%: start at 100%

### 10 · Bitcoin tails
- **Title:** Crashes and rallies are overpriced alike
- **Subheader:** *A tail costs 5.6¢ on average but happens only 2.6–3.1% of the time, in Kalshi and in the option market alike.*
- **Right column:**
  - **Kalshi overprices both tails:** crash +2.5¢, rally +3.0¢ (t = 5.7 and 7.0)
  - **Options overprice them too,** by about 2¢: the variance premium
  - **Robust:** Holm correction for nine tests, clustering by week
- **Takeaway:** **A longshot pattern, not crash insurance**
- **Edits:** right panel: dots + interval lines instead of bars · amber zone above 0 labelled *"what crash insurance would predict"* · values next to the dots · left panel: t-stats in small grey under each value · navy, thinner interval lines.

### 11 · Kalshi vs options
- **Title:** Kalshi charges extra for rare moves, and less every year
- **Subheader:** *For moves 2–3 std. dev. away, Kalshi is 1.3–1.6¢ above options on the same event, and the gap shrank as the spread fell from 4¢ to 1¢.*
- **Right column:**
  - **Far tail (2–3 std. dev.):** +1.3¢ crash, +1.6¢ rally, far above the method's 0.56¢ error
  - **Near the price (1–2 std. dev.):** no reliable gap (crash ≈ 0; rally +0.69¢ within error on volatile days)
  - **Shrinking:** about −0.45¢ on both sides as the spread fell from 4¢ to 1¢
- **Takeaway:** **Kalshi's extra is on rare events, on both sides, and fading with liquidity**
- **Edits:** typo "BITCOINT" · grey-band label is cut off · "¢" on the value labels · fade the 1–2 std. dev. bars · right panel needs y-axis ticks and a "method error 0.56¢" label on the dashed line · "spread 4¢ / 1¢" under the years.

### 12 · Fear and spread
- **Title:** Not fear, not free money
- **Subheader (no overlap with takeaway):** *Two last checks: does the premium grow when markets are nervous, and can a trader actually capture it?*
- **Right column:**
  - **Same premium on calm and volatile days:** about 2.5¢ (crash) / 3¢ (rally); crash never dearer (H3)
  - **A seller at the bid still earns** +1.0¢ / +1.5¢ before fees; a buyer at the ask overpays by about 4¢
  - **At the bid, Kalshi ≈ the option price:** the gap can't be captured
- **Takeaway:** **What remains is a markup people pay for lottery-like bets**
- **Edits:** the bullet and takeaway boxes cover the right chart (the +4.48 "at the ask" value is hidden). Shrink the graph to two-thirds width · days per regime under the labels (166–300) · dashed "if it were fear" arrow · fees note under "at the bid".

### 13 · Conclusions
- **Title:** Kalshi overprices rare events, not bad times (keep)
- **Subheader:** *Three hypotheses, two markets: insurance isn't detected anywhere, and the only overpricing we find is symmetric.*
- **Right column:** WHAT IT MEANS
  - **Policymakers:** no risk premium to strip from Fed and CPI prices
  - **Readers of tail prices:** shade them down by 2–3¢; a 5¢ tail happens about 3% of the time
  - **Markets:** the gap with options closes as liquidity arrives (spread 4¢ → 1¢)
- **Takeaway (full width, under the table):** **A Kalshi price is a probability, plus a longshot markup on rare events, with no detectable insurance premium**
- **Edits:** "HX" → "Ext. (Kalshi vs options)" · verdict colours: grey ✕, amber chip, blue ✓ · one-line evidence per row · "sd" → "std. dev."

### 14 · Limits and next steps
- **Title:** Where our evidence runs out, and what we test next
- **Subheader:** *Few macro events and rare far tails limit what we can see; each next step targets one of these gaps.*
- **Limit wording:**
  - Few macro events: 140 release days, only premia above ≈ 5.4¢ detectable
  - Fragile labels: only 30% clear-cut; the stock reaction is noisy and flips sign
  - Rare far tails: 2–3 std. dev. tails in 0.5–0.8% of quotes; beyond 3 std. dev. no crash ever happened
  - Fees: taker fee ≈ 0.07 × p(1−p): 1.7¢ at 50¢, 0.3¢ at 5¢. We describe pricing, not profits.
- **Edits:** grey tag after each next step linking it to a limit · spell out H4 / H5 or drop them · add **Thank you. Questions?**

---

## 3. Numbers cheat sheet

| Topic | Number |
|---|---|
| Macro universe | 4,123 contracts, 9 series, 171 release days since Jul 2021 |
| Macro main test | 1,608 contracts, 140 release days, 1 day before |
| Insurance premium (main test) | +1.7¢, 95% CI −2.0 to +5.5 |
| Calibration, all buckets | YES +1.7¢ too dear, t = 0.97 (a different estimate that also comes out at 1.7¢) |
| CPI only / Fed only | +3.1¢ [−1.8, +7.9] / −0.4¢ [−1.1, +0.4] |
| Smallest detectable premium | ≈ 5.4¢ (5% level, 80% power) |
| Robustness range | +1.1 to +3.1¢, none significant |
| Cheap contracts (≤ 10¢) | priced 4.4¢, pay 2.8% |
| Bad-state beta | about −160 bp first estimate (Jul 2022), −97 bp avg 2022; flips late 2023; band 3.1–3.6% CPI |
| Labels | 30% clear-cut; OOS R² +3.3% |
| Verification | 1,626 / 1,626 macro and 1,562,514 / 1,562,514 BTC settlements reproduced; 99.85% match Deribit |
| Release-time trap | 6 events kept trading after the data came out |
| Bitcoin | 44,385 contracts, 894 days (Mar 2024–Nov 2026); 7.9M Deribit option trades |
| BTC tails (1–3 std. dev.) | cost 5.6¢, happen 2.6–3.1%; crash +2.51¢ (t 5.71), rally +3.01¢ (t 6.97) |
| Deribit tails | crash +2.00¢, rally +1.92¢ |
| Crash minus rally | Kalshi −0.58¢, Deribit −0.31¢ (not significant) |
| Kalshi − Deribit gap | 2–3 std. dev.: +1.31¢ crash, +1.62¢ rally · method error ≤ 0.56¢ |
| Gap by year (1–3 std. dev.) | 2024: 0.86 / 1.40¢ → 2026: 0.40 / 0.97¢ · spread 4¢ → 1¢ |
| Bid / ask | seller at bid +1.01 / +1.54¢ · buyer at ask +4.00 / +4.48¢ |
| Method checks | corr 0.998 · 0 of 35,624 probabilities break the ladder |
| Smile | below price 1.06 / 1.18 / 1.44 / 1.73× · above 1.00 / 1.08 / 1.29 / 1.58× · ATM vol 44.4% |

---

## 4. Say this, not that

| Don't say | Say |
|---|---|
| "There is no premium in macro." | "No *detectable* premium; we can see premia above about 5.4¢." |
| "Diercks et al. never tested this." | "They give suggestive, distribution-level evidence; we run a formal, contract-level test." |
| "The premium is flat across regimes." | "No rise detected; with 166–300 days per regime a large change can't be excluded." |
| "You can make money selling tails." | "Selling at the bid beat the outcomes in sample, before fees we don't model." |
| "The cheap bad-state YES is overpriced." | Leave it out. It rests on 2 payoffs; if asked, call it suggestive. |
| "The 1–2 std. dev. rally gap shows…" | Use 2–3 std. dev. only; 1–2 is within the method's error on volatile days. |
| "34¢ is a real quote." | "It's an illustrative contract." |
| "Our labels are accurate." | "Only 30% are clear-cut, so we report three labelling methods and they agree." |

Full Q&A answers: `PRESENTATION.md` §7. Questions to ask other groups: §8 (20% of the grade includes ours).

---

## 5. Timing

The plan targets 14:40 with a hard stop at 15:00, written for 13 slides. The agenda slide adds about 20 seconds, so trim elsewhere: keep the agenda to one sentence ("question, data, two sets of results, what it means").

| Block | Slides | Time |
|---|---|---|
| Speaker A | 1–4 (title, agenda, two reasons, question) | ≈ 3:30 |
| Speaker B | 5–7 (pipeline, data, exploration) | ≈ 3:10 |
| Speaker C | 8 (macro) + 13–14 (conclusions, next steps) | ≈ 3:40 |
| Speaker D | 9–12 (Bitcoin) | ≈ 4:40, the longest: rehearse twice |

If a block runs long, cut from the script, never from the takeaway sentence.

---

## 6. Still open with the team

- [ ] Exact redraws of slide 7 graphs (needs the Drive data) and `05c_release_calendar.png` for backup slide B1
- [ ] Live-test snapshots on 8–10 Dec, yes or no
- [ ] Which title-slide graphic: sharks, tokens, ticker or dots
- [ ] Backup slides B1–B5 behind an "Appendix" divider (`PRESENTATION.md` §6)
- [ ] Two timed run-throughs
- [ ] One question prepared for each other group

---

## 7. My script: slides 13 and 14 (bullet points)

Speaker before me (Bitcoin) ends: *"So it isn't fear, and it isn't free money."* Target: slide 13 ≈ 1:15, slide 14 ≈ 1:00. **Bold** = say it word for word; the rest in my own words.

### Slide 13 · Kalshi overprices rare events, not bad times (≈ 1:15)

- **Open:** "Let's put it all together against our three hypotheses." *(gesture at the table)*
- **H1, macro insurance:** not detected.
  - Fed and CPI contracts: +1.7¢ on the insurance side, not significant.
  - Large premia are ruled out, and for the Fed, even half a cent.
- **H2, risk or longshot:** longshot.
  - Where we do find overpricing, in Bitcoin tails, it's symmetric.
  - Crashes and rallies at the same price cost the same. Insurance would make crashes dearer; they aren't.
- **H3, does it grow with risk:** not detected.
  - Flat across horizons (30, 7 and 1 day before) and across calm and volatile days.
  - The apparent rise on volatile days disappears once we correct the method.
- **Extension, Kalshi vs options:** yes, except the far tails.
  - Near the price, Kalshi tracks options almost perfectly (correlation 0.998).
  - In the far tail it's 1.3–1.6¢ dearer, and less so every year as the spread fell from 4¢ to 1¢.
- **What it means** *(move to the right column)*:
  - Policymakers: no risk premium to strip out of Fed and CPI prices.
  - Anyone reading tail prices: shade them down by 2–3¢. A 5¢ tail happens about 3% of the time.
  - Markets: liquidity is closing the gap.
- **One-sentence answer** *(pause, read the bar slowly)*: **"A Kalshi price is a probability, plus a longshot markup on rare events, with no detectable insurance premium."**
- **Bridge:** "Of course, our evidence has limits."

### Slide 14 · Where our evidence runs out, and what we test next (≈ 1:00)

- **Four limits** *(left column, one breath each)*:
  - **Few macro events:** 140 release days, so we can only see premia above about 5 cents.
  - **Fragile labels:** what counts as "bad" comes from a noisy stock reaction that flips sign; only about a third of labels are clear-cut.
  - **Rare far tails:** a 2–3 std. dev. move happens in under 1% of quotes.
  - **Fees not modelled:** so we talk about pricing, not trading profits.
- **Next steps** *(right column, each answers a limit)*:
  - **Live test:** score Kalshi's prices for the 9 December FOMC and the 10 December CPI against what happens. *Only say "this week" if someone is taking the snapshots; otherwise say "next".*
  - **Weather placebo:** temperature contracts have no link to stocks, so they're a pure longshot benchmark. The data is already downloaded.
  - **Rates:** Kalshi against the 2-year yield, in a Piazzesi–Swanson regression: more macro events.
  - **Machine-learning calibration,** validated release by release, to use every contract.
  - **Who earns the premium:** maker vs taker trades, plus a Polymarket cross-check.
- **Close:** **"Thank you. We're happy to take questions."**

### Delivery notes
- About 330 words in total, which is about right at 140 words a minute. If I'm running late, cut the H3 detail and the last two next steps, never the one-sentence answer.
- Slow down on the takeaway sentence; it's the line people should remember.
- Don't promise the live test unless the snapshots are actually being taken.

### Likely questions on my slides (short answers)

| Question | Answer |
|---|---|
| Is the macro null just low power? | Partly, and we say so: we detect about 5.4¢ or more. But the Fed estimate is precise (−0.4¢, interval −1.1 to +0.4), so for the Fed it's a real zero. |
| Why "shade down by 2–3¢"? | Bitcoin tails 1–3 std. dev. out cost 5.6¢ but happen 2.6–3.1% of the time; the premium is +2.5¢ (crash) and +3.0¢ (rally). |
| Can you trade it? | Selling at the bid beat the outcomes in sample, before fees we don't model. A seller at the bid gets about the option price, so the gap with options can't be captured. |
| Why didn't you run H4 / H5? | We prioritised the tests that separate insurance from longshots, and the Bitcoin–options comparison turned out to be the most informative. Rates and ML are next. |
| How reliable are the labels? | The weakest link: only 30% are clear-cut and the out-of-sample R² is +3.3%. That's why we use three labels; all give +1.7 to +3.1¢, none significant. |
| Did you pre-register? | Hypotheses were written before the analysis, and the decision rules (1–3 std. dev., nine main tests, horizons) were fixed before running the tests. No frozen pre-registration document, and we say so. |
| Fees? | Kalshi takers pay about 0.07 × p(1−p): about 1.7¢ at 50¢, 0.3¢ at 5¢. That's why we frame this as pricing, not profits. |
