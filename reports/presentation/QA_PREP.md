# Q&A preparation: questions the professor may ask

**Do prediction markets price risk like financial markets do?** · Finance with Big Data (20598) · 7–8 Dec 2026

All numbers come from the "Reading" cells of `notebooks/p1_data_cleaning.ipynb` (section in brackets) and match the slides in `PRESENTATION.md`. Slide numbers refer to the 13-slide deck.

**Who answers:** whoever presented the slide the question is about. Speaker A: slides 1–3 (question, theory, hypotheses) · B: 4–6 (pipeline, data, exploratory analysis) · C: 7, 12–13 (macro result, conclusions, limits) · D: 8–11 (Bitcoin). Anyone can add one sentence after; nobody contradicts a teammate in front of the professor.

---

## Contents

0. [How to answer](#0-how-to-answer)
1. [The ten most likely questions](#1-the-ten-most-likely-questions)
2. [Research question and motivation](#2-research-question-and-motivation)
3. [Theory and identification](#3-theory-and-identification)
4. [Data and cleaning](#4-data-and-cleaning)
5. [The bad-state label](#5-the-bad-state-label)
6. [Macro results and power](#6-macro-results-and-power)
7. [Bitcoin: method](#7-bitcoin-method)
8. [Bitcoin: results](#8-bitcoin-results)
9. [Robustness, multiple testing, specification search](#9-robustness-multiple-testing-specification-search)
10. [Interpretation and implications](#10-interpretation-and-implications)
11. [What we did not do](#11-what-we-did-not-do)
12. [Big data, code and reproducibility](#12-big-data-code-and-reproducibility)
13. [Curveballs](#13-curveballs)
14. [Never say](#14-never-say)

---

## 0. How to answer

1. **Answer first, in one sentence; then one number; then stop.** "Partly. We can detect premia above about 5.4¢, but the Fed estimate is precise: −0.4¢, interval −1.1 to +0.4." Offer more only if they ask.
2. **Concede what is true.** "That's a fair limit, and here's how far it goes" scores better than defending everything.
3. **Point to a backup slide when one exists** (B1–B5 in `PRESENTATION.md`, section 6).
4. **If you don't know:** "We didn't test that; our guess is X, and here is how we would check it." Never invent a number.
5. **Keep the distinction straight:** *not detected* ≠ *absent*; *overpriced vs outcomes* ≠ *overpriced vs options*; *risk premium* ≠ *longshot bias*.

---

## 1. The ten most likely questions

These ten deserve a rehearsed answer from every team member.

| # | Question | One-line answer | Section |
|---|---|---|---|
| 1 | Isn't your macro null just low power? | Partly: we detect only premia ≥ 5.4¢, but the Fed estimate is a precise zero (−0.4¢, CI −1.1 to +0.4). | 6.1 |
| 2 | How do you separate a risk premium from the longshot bias? | Compare contracts at the same price that pay in opposite states; insurance predicts a gap, the longshot bias doesn't. We find no gap. | 3.2 |
| 3 | How reliable is your "bad state" label? | It's the weakest link (out-of-sample R² +3.3%), so we report three labels; all give +1.7 to +3.1¢, none significant. | 5.1 |
| 4 | Is the Kalshi–Deribit gap just your method? | We bound the method's bias three ways (≤ 0.56¢); the 2–3 sd gap is 1.3–1.6¢ and survives every check. The 1–2 sd gap doesn't, so we don't use it. | 7.3 |
| 5 | Can you make money on it? | Selling tails at the bid beat outcomes by 1.0–1.5¢ before fees, but at the bid Kalshi equals the option price, so the cross-market gap can't be captured. | 8.5 |
| 6 | Why does Deribit overprice too, if options are "efficient"? | That's the variance risk premium: implied vol (50.1%) above realised (47.1%). Near the price both markets overprice alike; Kalshi's own extra is in the far tail. | 8.3 |
| 7 | How many specifications did you try? | Six label models, all reported, chosen on the S&P fit only, never on Kalshi premia; the main test and the Bitcoin decision rules were fixed before testing. | 9.1 |
| 8 | Why should we believe 140 release days are enough? | They aren't enough for small premia, and we say so; that's why we added Bitcoin, with 894 daily events and an option benchmark. | 6.1 |
| 9 | What's the contribution beyond Diercks, Katz and Wright? | They show accuracy and give suggestive, distribution-level hints of risk premia; we run a formal contract-level test that separates risk from the longshot bias, plus an option benchmark. | 2.2 |
| 10 | What would change your conclusion? | A significant gap between bad-state and good-state contracts at the same price, or a crash premium that grows with volatility. The live test and the weather placebo are the next checks. | 10.4 |

---

## 2. Research question and motivation

**2.1 Why does it matter whether a Kalshi price is a probability?**
Fed economists and the media now read these prices as probabilities. If prices contain a risk premium, the probability of a bad outcome is overstated and has to be risk-adjusted, as with fed funds futures (Piazzesi & Swanson 2008). Our answer: for Fed and CPI contracts, no adjustment is needed at the precision we have.

**2.2 What's new relative to Diercks, Katz and Wright (2026)?**
They show Kalshi forecasts are accurate and give *suggestive, distribution-level* evidence of risk premia (a PIT check, weight on stagflation outcomes). We run a *formal, contract-level* test: each contract is flipped to its insurance side, the longshot bias is absorbed with price-bucket fixed effects, and Bitcoin adds an option-implied benchmark for the same event. Don't say they "never tested it".

**2.3 And relative to Bürgi, Deng and Whelan?**
They document the longshot bias across 300k+ Kalshi contracts. We take it as the main confound and ask whether anything is left once it is controlled for. In macro nothing significant is left; in Bitcoin, what's left is symmetric, which is the longshot pattern.

**2.4 Why Kalshi and not Polymarket?**
Kalshi is US-regulated, has a long macro history (from July 2021), daily Bitcoin contracts with hourly quotes, and the same settlement rules across our samples. Polymarket's resolved-market history was thin; a cross-check is a next step.

**2.5 Why Bitcoin? It has nothing to do with macro risk.**
Two reasons: power (894 independent days against 140 macro release days) and a benchmark (Deribit options price the same event under the risk-neutral measure). A crash in Bitcoin is a bad state for its holders, so the crash-vs-rally test is an insurance test, just not a macro one.

---

## 3. Theory and identification

**3.1 Write down why insurance should be overpriced.**
p = π + Cov(m, 1_A) / E[m]. If the event A happens when marginal utility m is high (a bad state), the covariance is positive and the price sits above the true probability π. With m ≈ a − b·R_m, the premium scales with how negatively the event co-moves with stocks.

**3.2 How do you separate a risk premium from the longshot bias?**
The longshot bias depends on the *price*; a risk premium depends on the *state*. So we compare contracts at the same price that pay in opposite states:
- macro: price-bucket fixed effects plus an insurance-side indicator; the coefficient is the premium at a given price (6b);
- Bitcoin: crash vs rally at the same price (9c.2): −0.58¢ on Kalshi (t −0.60), −0.31¢ on Deribit (t −0.32).
Both are zero: no state-dependent premium on top of the price effect.

**3.3 Why "flip to the insurance side"? Why not just test YES contracts?**
The insurance side is sometimes the YES (hot CPI when inflation hurts stocks), sometimes the NO. Averaging raw YES contracts mixes the two, so premia would cancel out. Flipping every contract to the side that pays in the bad state puts them all on the same footing.

**3.4 Is the price really a risk-neutral probability? Kalshi pays interest on balances.**
Kalshi pays a small interest on balances, so the discounting term is negligible at horizons of one day to a month; we ignore it, as Diercks et al. do. The bigger frictions are fees and spreads, which we discuss (6.6, 8.5).

**3.5 Couldn't the premium be a risk premium that's symmetric in Bitcoin, e.g. a variance premium?**
Yes, and that's our reading of Deribit: overpricing both tails alike is what a variance risk premium looks like. Near the price, Kalshi and Deribit overprice by about the same, so a shared variance premium can't be ruled out there. What is Kalshi-specific is the far tail (2–3 sd), where options fall to about 1¢ of premium and Kalshi stays at about 2.5¢. That residual has no crash tilt, which points to a longshot preference rather than insurance.

**3.6 Peso problem: maybe bad states just didn't happen often enough in your sample?**
A real concern with short samples. For macro, the sample covers a hiking cycle with large shocks (2022) and the premium is still not significant. For Bitcoin, the crash tail beyond 3 sd never happened, which is exactly why our conclusions rest on 1–3 sd. The year-by-year results show the Bitcoin premium vs outcomes moves with what happened that year (crash premium 0.19¢ in 2024, 3.21¢ in 2026), so single-year numbers shouldn't be over-read.

---

## 4. Data and cleaning

**4.1 How do you know prices are from before the release?**
We never use Kalshi's `close_time`, which is often wrong: 2021 Fed contracts close two days early, and six events kept trading after the data came out. We rebuilt every release time from ALFRED and the FOMC calendar, take the last usable quote strictly before release − horizon, and the code asserts that no price is after the release. → Backup B1.

**4.2 How do you know the outcomes are right?**
From first-release data we reproduce all 1,626 / 1,626 macro "above K" settlements. For Bitcoin, Kalshi's rule holds on 1,562,514 / 1,562,514 contracts, and 99.85% of outcomes match the Deribit BTC price at the close; the 67 disagreements are all within 0.2% of the strike.

**4.3 What's a "usable" quote? Aren't tail prices stale?**
Bid > 0, ask < 1, spread ≤ 10¢, the contract has already traded, and the quote is at most 3 days old (macro) or 3 hours old (Bitcoin). Mid price. Robustness: spread ≤ 5¢ and last trade within 72h / 24h / 6h change nothing (premium 1.1–2.2¢, 6c).

**4.4 Why the mid and not the last trade?**
The mid is available even without a recent trade and is less noisy. We also report the bid and the ask for Bitcoin (9e.6), which bracket what a seller and a buyer actually get.

**4.5 Why is "1 day before" really about 32 hours?**
Macro candles are daily and close at midnight ET; an 08:30 release is about 32 hours after the previous close. We say "1 day" for short. There's no 1-hour macro horizon because hourly macro candles weren't pulled.

**4.6 What did you exclude?**
October 2025 CPI (never published because of the shutdown, though Kalshi settled the contracts), contracts that never traded, one crossed quote, and ladder violations (flagged and excluded from tests).

**4.7 How big is the data really? Is this "big data"?**
4,123 macro contracts with daily prices, 1.6 million listed Bitcoin contracts with hourly candles (44,385 daily-close contracts used), and 7.9 million Deribit option trades, plus FRED/ALFRED vintages, Bloomberg and the S&P 500. The challenge was less volume than alignment: matching timestamps across markets, vintages and time zones without look-ahead.

**4.8 Why Bloomberg surprises and not Kalshi's own expectation?**
A surprise measured from Kalshi prices would contain the premium we're testing (circular). The two correlate 0.86–0.97 and give the same premium (2.2¢ with Kalshi surprises).

---

## 5. The bad-state label

**5.1 How reliable is the label?**
It's the weakest link, and we say so. It comes from how the S&P reacts to hawkish news, estimated on past releases only. The pooled model beats the past mean out of sample by +3.3% (CPI +11.7%), but on a common sample Bloomberg gives −1.7% and Kalshi +3.6%. Only 30% of labels are clear-cut. That's why we report three labels; all give a positive, non-significant premium (1.7, 3.1, 2.5¢).

**5.2 Why not just say "hike = bad, hot CPI = bad"?**
Because it stopped being true. Hawkish news hurt stocks strongly in 2022–mid 2023 (about −97 bp per sd in 2022), the sign flipped in late 2023, and it turned slightly negative again in 2026. The fixed rule and the market label agree 77% of the time in 2022 but only 44% in 2025. We still report the fixed economic rule: +2.5¢, not significant.

**5.3 Isn't estimating the label from stock reactions circular?**
No look-ahead: the beta for each release day uses only earlier releases. And the model was chosen on its S&P out-of-sample fit only, never on Kalshi premia.

**5.4 Why pool all release types?**
Each type has only 20–60 releases; per-type models only worked for CPI. Economically the Fed reacts to CPI, jobs and GDP together, so all carry the same hawkish/dovish news. The pooled model was added after seeing the per-type results; all six models are reported.

**5.5 Why λ = 0.97?**
The RiskMetrics monthly decay, fixed in advance so that recent releases count more. The λ grid (0.80–1.00) is reported as sensitivity only and doesn't change the ranking.

**5.6 Why does GDP look odd?**
Stronger GDP comes with *falling* stocks (correlation −0.61): "good news is bad news", because growth means more Fed tightening. So GDP isn't a clean control group, and it only has 20 releases.

**5.7 What happens with Fed "hold" decisions?**
A hold has no direction, so those 76 contracts get no market label. Overall 91% of contracts are labelled.

---

## 6. Macro results and power

**6.1 Isn't the null just low power?**
Partly. With 140 release days, the smallest premium we can detect (5% level, 80% power) is about 2.8 × 1.93 ≈ 5.4¢. Premia of 1–3¢ would be plausible and are beyond our reach. But the Fed is precise: −0.4¢, CI −1.1 to +0.4, so a Fed premium above half a cent is ruled out.

**6.2 Every estimate is positive. Isn't that evidence of a premium?**
The estimates aren't independent (same contracts, different labels or horizons), so eight positive numbers aren't eight pieces of evidence. The pre-specified test is +1.7¢ with t below 1. We call it "positive but not significant", nothing stronger.

**6.3 Why cluster by release day?**
All contracts on one release depend on the same published number, so they are one observation, not many. Clustering by contract would overstate significance massively.

**6.4 Few clusters by type (FOMC 26, GDP 16): are the standard errors reliable?**
Probably too small with so few clusters, so the by-type results are less reliable than their t-statistics suggest. We'd use a wild-cluster bootstrap as a next step; the conclusion (nothing significant) would only get stronger.

**6.5 What about the cheap bad-state contracts: priced 4.3¢, paying 1.1%?**
That's the one cell that looks like a tail-insurance premium (+3.2¢), and it survives at the bid. But it rests on 2 payoffs on 2 days, and we found it by looking at the figure. We call it suggestive, not a result. The proper test (YES-insures minus NO-insures in the same bucket) is +3.4¢, t = 1.7, not significant.

**6.6 Could fees hide or create the premium?**
Kalshi takers pay about 0.07 × p(1−p): around 1.7¢ at 50¢ and 0.3¢ at 4¢. A 1–2¢ premium mid-distribution is fee-sized, so it could persist without being an arbitrage. That's why we talk about pricing, not profits.

**6.7 Does the premium shrink as the release approaches, as theory says?**
30 days: 2.0¢, 7 days: 1.1¢, 1 day: 1.7¢. No clear pattern, but our standard errors couldn't detect one anyway.

**6.8 Is Kalshi's expected value tilted toward the bad state?**
No. Against the Bloomberg consensus the tilt is +0.012 sd (CI −0.06 to +0.09), a precise zero. A mean test can miss a premium in the tails, which is why the contract-level test is the main one.

**6.9 Overall calibration: are prices right?**
Yes, on average. Every price bucket's interval contains the diagonal; overall the YES is 1.7¢ too expensive (t = 0.97). Cheap contracts (≤ 10¢) are priced at 4.4¢ and pay 2.8% of the time: a mild longshot bias (t = 1.66).

---

## 7. Bitcoin: method

**7.1 How do you get a probability from options?**
From Deribit option trades we fit the implied-volatility smile on the last 2 hours of trades, rescale volatility to Kalshi's horizon (σ√τ, times an intraday factor f), and read each Kalshi strike at the same distance in standard deviations. The digital probability is N(d₂) plus the smile-slope term, which matters in the tails.

**7.2 The options expire 10–11 hours after Kalshi. Doesn't that break the comparison?**
That's the main difficulty, and it's why we don't compare prices directly. We carry the option market's volatility over to Kalshi's horizon. Two assumptions: (1) volatility doesn't accrue evenly over the day (US hours are busier), handled by f ≈ 1.14, estimated on past days only; (2) the smile keeps its shape across maturities, checked three ways.

**7.3 Is the Kalshi–Deribit gap an artefact of the method?**
We bounded the method's bias three ways: at most 0.56¢ (method A), 0.11–0.40¢ (method B), 0.39¢ (method C). The 2–3 sd gap is 1.31¢ (crash) and 1.62¢ (rally), far above the bound, and holds under every value of f, including f = 1 and the largest value (1.03 / 1.39¢), inside the traded strikes only, at 1h and 12h, and in every volatility regime. The 1–2 sd gap depends on f, so we don't use it. → Backup B2.

**7.4 How do you know the method isn't just wrong?**
The Deribit probabilities correlate 0.998 with Kalshi prices at 6h, and none of 35,624 probabilities breaks the ladder (probability never increases with the strike). A wrong treatment of horizon, smile or f would show up there.

**7.5 Where does f come from, and isn't it a free parameter?**
From the hourly profile of realised BTC returns: the Kalshi window (11:00–17:00 ET) is more volatile per hour than the option's window, which includes the night. It's estimated on past days only (at least 60), stable quarter to quarter (1.125–1.154). It's the one input prices can't check, which is why 9e.1 brackets it from f = 1 to f_max.

**7.6 Why 6 hours before the close?**
Best trade-off: enough Kalshi quotes (14,487 at 6h), the horizon gap with options is smallest (ratio √(17/6) ≈ 1.7), and coverage doesn't depend on volatility. 24h is dropped because daily contracts are listed only about 25h before the close; 1h and 12h are robustness horizons with the same pattern.

**7.7 What does "1–3 standard deviations" mean, and why that zone?**
Distance of the strike from the BTC price, scaled by expected volatility over the horizon. 1–3 sd is the genuine tail with enough days and few quotes at the 1¢ price floor; it was fixed before running the tests. Beyond 3 sd more than half the quotes sit at the floor and the crash tail never happened, so we show it but don't use it.

**7.8 Isn't the far-tail premium just the price floor (minimum 1–2¢)?**
Partly beyond 3 sd, which is why we exclude it. At 2–3 sd, dropping floor quotes leaves the premium at +2.68 / +2.22¢ and makes the Kalshi–Deribit gap larger (1.48 / 1.81¢).

---

## 8. Bitcoin: results

**8.1 What exactly is overpriced?**
Between 1 and 3 sd a tail costs 5.6¢ on average and happens 2.6–3.1% of the time: premium +2.51¢ on the crash side (t 5.71) and +3.01¢ on the rally side (t 6.97), about 810 days each.

**8.2 Why isn't that a crash-insurance premium?**
Because the crash side isn't dearer: crash minus rally is −0.50¢ (t −0.80) at the same distance, and −0.58¢ (t −0.60) at the same price. Insurance would make crash protection more expensive than rally bets.

**8.3 Why does Deribit overprice the tails too?**
The variance risk premium: implied volatility (median 50.1%) sits above realised (47.1%), so options overprice both tails (+2.00 / +1.92¢). The smile itself is steeper on the crash side (1.73× vs 1.58× ATM vol at 3–4 sd), but at the same price the crash side isn't overpriced more (9c.2).

**8.4 Does the premium rise with volatility (H3)?**
No rise detected. The Kalshi premium is 2.46 / 2.83 / 2.18¢ (crash) and 2.92 / 3.21 / 2.99¢ (rally) on calm, middle and volatile days. Caveat: intervals are wide (−2.7 to +2.2¢ for the change), so a change as large as the premium itself can't be excluded. The gap with options seems to rise on volatile days, but net of the method's bias the rise is +0.15¢, not significant (9e.4).

**8.5 Can you make money on it?**
Selling the tail at the bid still beats outcomes: +1.01¢ (crash, t 2.30) and +1.54¢ (rally, t 3.55), before fees, which aren't modelled. A buyer at the ask overpays by 4.0–4.5¢. But at the bid Kalshi sits at about the Deribit price (−0.98 to +0.41¢), so the cross-market gap can't be captured by crossing the spread. In-sample, not a strategy.

**8.6 Why does the gap shrink over time?**
As Kalshi became liquid (median spread 4¢ in 2024–25, 1¢ in 2026), the gap fell from 0.86 to 0.40¢ (crash) and 1.40 to 0.97¢ (rally), about −0.45¢ (t −2.9 and −2.2). Part of the gap looks like a young-market effect. The premium vs outcomes didn't shrink.

**8.7 Isn't one sd over 6 hours tiny? Are these really "tails"?**
Yes, one sd over a few hours is small, so strikes a few percent from the price are already in the tails (median 1.6 sd). In probability terms the 1–3 sd events happen 2.6–3.1% of the time, which is what matters.

---

## 9. Robustness, multiple testing, specification search

**9.1 How many specifications did you try? Is this p-hacking?**
For the label, six models (0, A, B, C, D, pooled), all reported; the pooled one was added after seeing the others, and the choice used the S&P fit only, never Kalshi premia. The main macro test (spec b) was set before results. For Bitcoin, the nine main tests, the 1–3 sd zone and the 6h horizon were fixed before running them. The one cell found by looking at a figure (cheap bad-state contracts) is labelled suggestive.

**9.2 Do your Bitcoin results survive multiple testing?**
Yes. Six of the nine main tests are significant on their own and all six survive Holm and Benjamini–Hochberg; the three that aren't stay not significant (9d.2).

**9.3 Day clusters treat consecutive days as independent; volatility persists.**
Clustering by week (134 clusters) and month (32) barely moves the premium t-statistics (5.71 → 6.14, 6.97 → 6.90). The gap's t-statistics fall (2–3 sd: 16.9 → 11.5) but stay far above the bound; the same six Holm tests survive (9e.9).

**9.4 Did you pre-register?**
The hypotheses were written in the README before the analysis, and the decision rules were fixed before testing, but there's no frozen pre-registration document. We say so.

**9.5 What robustness checks did you run on the macro test?**
Eight variants (30d / 7d / 1d, spread ≤ 5¢, last trade within 72h / 24h / 6h, Kalshi-surprise labels): +1.1 to +2.2¢, t 0.55–1.17. Plus the continuous and economic labels. → Backup B3.

**9.6 What's the full list for Bitcoin?**
Intraday factor f, volatility regimes (three ways), horizons 1h / 12h, bid / ask, by year, smile read only inside traded strikes, week / month clusters. → Backup B4.

---

## 10. Interpretation and implications

**10.1 So what's the one-sentence answer?**
A Kalshi price is a probability, plus a longshot markup on rare events, with no detectable insurance premium.

**10.2 What should a central bank do with Kalshi prices?**
Read Fed and CPI prices as probabilities: there's no risk premium to strip out at the precision we have (and for the Fed, none above half a cent). For far-tail contracts, shade prices down by 2–3¢.

**10.3 Why would people overpay for longshots on a regulated exchange?**
Lottery preferences or probability weighting (Snowberg & Wolfers 2010), plus the price floor at 1–2¢ that mechanically lifts the cheapest contracts. Bürgi et al. find the bias is stronger for takers than makers, so who is on which side matters; that's our maker/taker next step.

**10.4 What result would change your conclusion?**
A significant gap between bad-state and good-state contracts at the same price, a crash premium that rises with volatility, or a weather placebo showing no longshot bias (which would make the macro tail pattern look like risk).

**10.5 Do prediction markets price risk like financial markets, then?**
Near the price, yes: Kalshi tracks the option market almost perfectly (correlation 0.998). In the far tails, no: Kalshi is dearer than options, though less so as it matures. And neither shows a crash-specific premium in our Bitcoin sample.

**10.6 Does your result generalise beyond Kalshi?**
Unknown. Our macro sample is US data from 2021–26 and one platform. Polymarket has a different, crypto-native clientele, which is why a cross-platform check is a next step.

---

## 11. What we did not do

**11.1 H4 (co-movement with rates) and H5 (machine learning) were in your plan. Where are they?**
Not run yet. We prioritised the identification tests, and the Bitcoin–options comparison turned out to be the most informative. Both are next steps (slide 13); the data for H4 (2-year yield, SOFR) is already downloaded.

**11.2 Why no weather placebo?**
The data is downloaded but not yet cleaned. It's our cleanest next test: temperature has no link to stocks, so any overpricing there is pure longshot bias.

**11.3 Why no Piazzesi–Swanson regression?**
With about 30 meetings and 93% of Bloomberg Fed surprises equal to zero, there's little variation to predict. It's planned with the rates data.

**11.4 Why didn't you model fees?**
Fees depend on maker/taker status, which needs trade-level data we didn't pull. We report the premium at the bid and the ask as bounds and frame the results as pricing, not trading profits.

**11.5 Why no live out-of-sample test?**
⚠️ Answer depending on what the team decides before Monday. If the snapshots for the 9 Dec FOMC and 10 Dec CPI are running: "It's happening this week; one event proves nothing statistically, so it's an illustration." If not: "We planned it but didn't set up the snapshots in time; it's the first next step."

---

## 12. Big data, code and reproducibility

**12.1 Walk us through the pipeline.**
Seven download scripts (Kalshi macro, Kalshi BTC, Kalshi weather, Deribit, FRED/ALFRED, FOMC calendar, S&P 500) → raw files never edited → one notebook (sections 0–9): cleaning, panels, labels, option probabilities, tests, robustness → figures. Environment pinned with `uv`.

**12.2 Can we reproduce it?**
Yes, from the raw files: run the notebook top to bottom. The raw data is shared on Drive (not on GitHub). Two honest caveats: the shared functions in `pipeline.py` are still stubs (the logic lives in the notebook), and Bloomberg data is a manual export.

**12.3 How did you handle time zones and daylight saving?**
Everything in UTC; event times defined in ET and converted. Kalshi's 17:00 ET close is 21:00 UTC in summer and 22:00 in winter, which is why the gap to the 08:00 UTC option expiry is 11h or 10h.

**12.4 How did you avoid look-ahead bias?**
Prices strictly before the release (asserted in code); first-release values, not revised data; betas and the intraday factor f estimated on past data only; state variables dated the day before the release.

**12.5 How did you handle API limits and data errors?**
Cached, resumable downloads that skip what's already there. Kalshi rounds or omits some strikes, so strikes are parsed from tickers (341 Bitcoin contracts repaired and checked against Kalshi's rule text). The candle volumes sum to the contract volume for 99.8% of traded contracts, so no candles are missing.

**12.6 How long does it take to run?**
⚠️ Ask Nico before Monday and fill this in; don't guess.

---

## 13. Curveballs

**13.1 If you could add one dataset, what would it be?**
Kalshi trade-level data with taker side: it would tell us who earns the premium and let us compute it net of fees.

**13.2 Your title asks whether prediction markets price risk like financial markets. Isn't the answer "yes, they're just noisier"?**
Close to the price, yes. The difference is in the far tails, where Kalshi charges about 1.3–1.6¢ more than options for the same event, and that difference is shrinking. "Like financial markets, with a longshot markup that fades with liquidity."

**13.3 Is a 2¢ premium economically meaningful?**
On a 5¢ tail contract it's about 40% of the price, so yes for anyone reading tail prices as probabilities. On a 50¢ contract, 2¢ is fee-sized and not exploitable.

**13.4 Could Kalshi traders be hedging something we don't see, e.g. crypto portfolios?**
Then the crash side should carry the premium, as hedgers buy crash protection. It doesn't: rally and crash are overpriced alike.

**13.5 What was the hardest part of the project?**
Aligning two markets that settle at different times: Kalshi at 17:00 ET, Deribit at 08:00 UTC the next day. The whole Bitcoin method exists to compare them fairly.

**13.6 What would you do differently?**
Set up the live snapshots and the pre-registration earlier, and pull trade-level data from the start.

**13.7 Who did what?**
Have a one-line answer per person ready, consistent with who presents which slides.

---

## 14. Never say

- "We proved there's no risk premium." Say: *not detected; large premia ruled out; for the Fed, a precise zero.*
- "Diercks et al. never tested it." Say: *they gave suggestive, distribution-level evidence.*
- "The cheap bad-state result shows a tail premium." Say: *suggestive only, 2 payoffs.*
- "You can make money on Kalshi." Say: *the premium survives at the bid before fees, in sample; the gap with options can't be captured.*
- "The gap rises with volatility." Say: *mostly a method effect; not significant once corrected.*
- "We ran the Piazzesi–Swanson regression / the ML model / the weather placebo." Not yet.
- Any number that isn't in this file or the notebook.
