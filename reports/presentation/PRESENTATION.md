# Final presentation: template, layouts and script

**Do prediction markets price risk like financial markets do?**
Finance with Big Data (20598), Bocconi · Cecilia Lo Cicero, Sara Pulidori, Alissa Sharuda, Nico Visentin · 7–8 Dec 2026

**Format:** 13 slides (one over the original 12-slide plan, by choice: a fourth Bitcoin slide), 15 minutes maximum. The script runs **14:40**, which leaves only 20 seconds: keep hand-overs to one sentence, and cut from the script before cutting a takeaway.
**Audience:** the professor. Technically fluent, so we can say "clustered standard errors" or "risk-neutral probability" without explaining them, but they will probe identification, power and what we did *not* do.
**Grading:** 40% presentation, 40% project quality, 20% answers + our questions to other groups. The Q&A bank and the questions for other groups are at the end.

---

## Contents

1. [What is in this folder](#1-what-is-in-this-folder)
2. [Design template](#2-design-template)
3. [Storyline in one minute](#3-storyline-in-one-minute)
4. [Run of show](#4-run-of-show)
5. [Slides 1–13: layout, content, script](#5-slides-113-layout-content-script)
6. [Backup slides (only if asked)](#6-backup-slides-only-if-asked)
7. [Q&A bank](#7-qa-bank)
8. [Questions to ask other groups](#8-questions-to-ask-other-groups)
9. [Checklist before Monday](#9-checklist-before-monday)

---

## 1. What is in this folder

| Path | What it is |
|---|---|
| `PRESENTATION.md` | This file: design rules, the layout of each slide, what to say |
| `presentation_assets.pptx` | **Everything below as native, editable PowerPoint:** theme colours + fonts, layouts A / B / C in the master, the boxes as copy-paste components, and every graph as a native chart (right-click › Edit Data), table or shape group, placed where it sits on its slide. Rebuild: `uv run --with python-pptx python reports/presentation/build_pptx.py` |
| `assets/design/` | The design template as four reference sheets: `1_colours_and_type.png`, `2_boxes_and_components.png`, `3_layout_grid.png`, `4_graph_style.png` |
| `assets/graphs/` | Every graph and diagram for the slides, **transparent background**, numbered by slide (the scorecard and next-steps files keep their old numbers 11 and 12; they now go on slides 12 and 13) |
| `build_assets.py` | Rebuilds everything in `assets/` (`uv run python reports/presentation/build_assets.py`) |
| `deck_style.py` | The colour tokens + redraws of the three notebook figures (see below) |

**Every number in the graphs** is copied from the "Reading" cells of `notebooks/p1_data_cleaning.ipynb` and listed in `NUMBERS` at the top of `build_assets.py`, each next to its notebook section. If the notebook is re-run and a number moves, change it there and re-run the script.

**Three graphs need the full Drive data**, so they are drawn from inside the notebook, not by the script. Add these lines right after the matching cells. They have to sit right after their cell because the notebook reuses `days`, `ev` and `START` later on:

```python
import sys; sys.path.insert(0, str(ROOT / "reports" / "presentation")); import deck_style as ds
ds.calendar(ev, off, START, END, SHUTDOWN, ROWS, LABELS)   # after the release-calendar cell (section 4) → 05c_release_calendar.png
ds.bad_state_beta(days)                                    # after 5b.3a → 06b_bad_state_beta.png
ds.calibration(table)                                      # after 6a    → 06a_macro_calibration.png
```

Until someone runs them, use the existing team figures in `reports/figures/` (`calibration_macro.png`, `bad_state_beta.png`, `kalshi_vs_official_calendar.png`). They show the same numbers in the old style.

---

## 2. Design template

The full visual reference is in `assets/design/`. Open the four sheets side by side while building the deck. This section gives the values to type into the slide tool.

### 2.1 Colours

One navy/blue family plus one warm accent. **Colour carries the same meaning everywhere:** Amber = bad state / crash / threshold, Blue = good state / rally / Kalshi, Gray = benchmark / not significant. The blue–amber pair passes the colour-blindness checks (protan/deutan ΔE 27.7) and both clear 3:1 contrast on white.

| Group | Name | Hex | Use it for |
|---|---|---|---|
| Core | **Navy** | `#0B1F3A` | titles, body text, title-slide background |
| Core | **Blue** | `#1F5FBF` | main data colour · good state · rally · Kalshi |
| Core | **Amber** | `#D9772B` | the accent · bad state · crash · thresholds (rare: one highlight per slide) |
| Supporting | Navy 2 | `#163A6B` | dark headers, diagram bars |
| Supporting | Blue 2 | `#4A86D9` | arrows and connectors |
| Supporting | Blue 3 | `#A9C6EE` | light text and lines on Navy |
| Supporting | Ice | `#EEF3FA` | card and panel fill |
| Supporting | Ice 2 | `#DCE7F5` | card border |
| Supporting | Amber wash | `#FBEBDD` | highlighted chip, threshold zone |
| Neutral | Slate | `#5B6B82` | secondary text, captions, axis labels |
| Neutral | Gray | `#8A97AB` | benchmarks, non-significant data |
| Neutral | Axis | `#B8C2D0` | axes, baselines, dividers |
| Neutral | Grid | `#E6EBF2` | gridlines, footer rule |
| Neutral | White | `#FFFFFF` | content-slide background |

**Mix on every slide:** about 60% White + Ice, 30% Navy + Blue, 10% Amber.

### 2.2 Type

Font: **Avenir Next** (Keynote, Mac). Closest alternatives: **Nunito Sans** (Google Slides), **Segoe UI** (PowerPoint, Windows). Sizes below are for a 13.33 × 7.5 in (16:9) slide.

| Role | Size and weight | Colour | Example |
|---|---|---|---|
| Kicker | 14 pt Bold, caps | Amber | `07 · FINDING 1 · MACRO` |
| Slide title | 32 pt Demi Bold | Navy | *No detectable insurance premium in Fed and CPI contracts* |
| Title-slide title | 50 pt Bold | White | *Is a prediction-market price a probability?* |
| Big number | 44 pt Bold | Navy | `+1.7¢` |
| Body / bullets | 18 pt Regular | Navy | |
| Caption | 14 pt Regular | Slate | |
| Footer, sources | 11 pt Regular | Slate | |

### 2.3 Boxes (see `2_boxes_and_components.png`)

| Component | Spec | Where it is used |
|---|---|---|
| **Content card** | Ice fill, 1 pt Ice 2 border, 12 px corner radius, 24 px padding | any grouped text |
| **Emphasis card** | White fill, 2 pt Blue border; at most 2 per slide | the key items in a row of cards |
| **Takeaway box** | Ice fill + 6 px Amber bar on the left; 18 pt Demi Bold Navy; **one per slide** | the sentence the audience must remember (slides 2, 3, 6, 7, 9, 10, 11) |
| **KPI tile** | Ice card; 6 × 32 px Amber bar above a 32 pt Bold number; 13 pt Slate caption | data-quality numbers (slide 5) |
| **Step card** | Ice card; numbered circle (Navy, or Blue to emphasise); 16 pt Bold title; 13 pt Slate body; Blue 2 arrows between cards | pipeline, Bitcoin method |
| **Dark band** | Navy fill, White 14 pt text, 12 px radius | rules, checks and method notes |
| **Chip / tag** | pill shape, 12 pt Demi Bold. Neutral: Ice + Ice 2. Highlight: Amber wash + Amber border. Dark: Navy + White | timing tags, labels |
| **Verdict icon** | Gray ✕ "Not detected", Amber – "Partly / longshot", Blue ✓ "Supported"; **always icon + label** | conclusions |
| **Table** | Navy header with White 12 pt text, zebra rows Ice / White, Amber left marker on decisive rows | hypotheses, backup tables |
| **Bullets** | 8 px Amber square marker, 18 pt Navy, **max 3 per slide** | side text |

### 2.4 Layouts (see `3_layout_grid.png`)

Three layouts cover the deck; each slide below names its layout.

- **A · Title slide:** Navy background, title and names on the left, hook graphic on the right.
- **B · Graph + side text** (most slides): graph on the left (about 2/3 of the width), up to 3 bullets on the right, takeaway box bottom right.
- **C · Full-width:** one wide graph or diagram, an optional takeaway bar underneath.

Grid for 1920 × 1080 px: 80 px side margins · kicker at 60 px · title at 120 px · content from 180 px · footer rule at 1022 px · footer text (left: *Do prediction markets price risk like financial markets? · Finance with Big Data 20598*; right: *n / 13*) at 1050 px · a 10 px Navy bar at the very top of every content slide.

### 2.5 Graph rules (see `4_graph_style.png`)

All graphs in `assets/graphs/` already follow these rules. Apply them to any graph you add:

- Transparent PNG, 200 dpi. Place graphs on **White or Ice, never on Navy** (their text is navy). The exceptions are `01_hook_contract_on_navy.png` and `00_title_tails_on_navy.png` (the bell curve with amber tails), both made for the title slide. `00_title_tails.png` is the light version, for echoing the motif on the closing slide.
- 2 pt lines with round ends; 8 px dots with a 2 px white ring; 95% intervals as plain lines, no caps.
- One y-axis, no top or right spine, hairline gridlines on one axis only.
- Dashed Amber line + Amber wash = threshold (e.g. "smallest detectable premium"); gray band = "within the error of the method".
- Units in the axis label (¢ per $1), true minus signs (−), estimate labelled next to its mark, legend only with 2+ series.
- Each graph carries a short panel title; the **slide title states the finding**.

---

## 3. Storyline in one minute

**The answer in one sentence:** *a Kalshi price is a probability, plus a longshot markup on rare events, with no detectable insurance premium.*

The arc:

1. **Hook:** a 34¢ contract is read as "34% chance". Finance says a price is a probability plus a risk premium.
2. **Theory:** two stories put a price above the probability: *insurance* (only bad-state contracts) and *longshot bias* (all cheap contracts). Bad outcomes are cheap, so we need tests where the two disagree.
3. **Data:** two Kalshi markets, two benchmarks (realised outcomes and the option market), everything checked against independent sources.
4. **Macro:** no detectable insurance premium (+1.7¢, not significant; Fed −0.4¢, a precise zero). Honest about power.
5. **Bitcoin:** both tails overpriced, crash = rally → a longshot pattern, not insurance. Kalshi dearer than options only in the far tail, and less so every year. No rise on volatile days, and nothing to arbitrage at the bid.
6. **Meaning:** policymakers can read macro prices as probabilities; tail prices need a 2–3¢ haircut.

**Four phrases to repeat** so the audience leaves with them: *insurance vs longshot* · *same price, opposite state* · *precise zero for the Fed* · *rare events, not bad times*.

---

## 4. Run of show

Suggested split: four blocks of about 3–3.5 minutes. Whoever built a piece should present it; that makes the Q&A much easier. The names are yours to fill in.

| # | Slide | Layout | Speaker | Time | Clock |
|---|---|---|---|---|---|
| 1 | Is a prediction-market price a probability? | A | **A** | 0:40 | 0:40 |
| 2 | Two reasons a price can sit above the probability | B | **A** | 1:10 | 1:50 |
| 3 | Do Kalshi prices carry an insurance premium? | B | **A** | 1:20 | 3:10 |
| 4 | From six raw sources to tests fixed in advance | C | **B** | 1:00 | 4:10 |
| 5 | Two markets, five years, millions of prices | C | **B** | 1:05 | 5:15 |
| 6 | Prices look fair on average, and "bad" is not fixed | B | **B** | 1:05 | 6:20 |
| 7 | No detectable insurance premium in Fed and CPI contracts | B | **C** | 1:25 | 7:45 |
| 8 | Same event, two markets: Kalshi vs the option market | B | **D** | 1:05 | 8:50 |
| 9 | Both Bitcoin tails are overpriced; the crash side is not dearer | B | **D** | 1:15 | 10:05 |
| 10 | Kalshi is dearer than options in the far tail, less so each year | B | **D** | 1:10 | 11:15 |
| 11 | Fear doesn't move the premium, and the spread eats the gap | B | **D** | 1:10 | 12:25 |
| 12 | Kalshi overprices rare events, not bad times | B | **C** | 1:15 | 13:40 |
| 13 | What would change our minds, and what we test next | C | **C** | 1:00 | 14:40 |

Speaker A: 3:10 · B: 3:10 · C: 3:40 · D: 4:40 (the longest block: D should rehearse it twice). Scripts are written at about 140 words per minute. **Rehearse with a timer:** if a block runs long, cut from its script, never from the takeaway sentence.

---

## 5. Slides 1–13: layout, content, script

How to read each slide:
- **Layout:** the wireframe; file names in the boxes are in `assets/graphs/`.
- **On the slide:** the exact text to type.
- **Script:** what to say; ~ word count in brackets.
- **Hand-over:** the last line before the next speaker.
- ⚠️ **Careful:** claims to avoid.

---

### Slide 1 · Title and hook
`Layout A` · Speaker A · 0:40 · clock 0:40

```
┌────────────────────────────────────────────────────────────────┐
│  NAVY BACKGROUND                                               │
│                                                                │
│  FINANCE WITH BIG DATA · FINAL PROJECT                         │
│  ▬▬                          ┌──────────────────────────────┐  │
│  Is a prediction-market      │                              │  │
│  price a probability?        │ 01_hook_contract_on_navy.png │  │
│                              │                              │  │
│  Testing for risk premia in  │  [ contract card ]  →  34¢   │  │
│  Kalshi macro and Bitcoin    │  = probability?              │  │
│  contracts, 2021–2026        │  = probability + premium?    │  │
│                              └──────────────────────────────┘  │
│  Cecilia Lo Cicero · Sara Pulidori · Alissa Sharuda ·          │
│  Nico Visentin                                                 │
│  Bocconi University · 20598 · December 2026                    │
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Kicker (Blue 3, 14 pt caps): `FINANCE WITH BIG DATA · FINAL PROJECT`, then a 90 × 8 px Amber bar
- Title (50 pt Bold White): **Is a prediction-market price a probability?**
- Subtitle (20 pt, Blue 3): Testing for risk premia in Kalshi macro and Bitcoin contracts, 2021–2026
- Names (16 pt White) · `Bocconi University · 20598 · December 2026` (13 pt, Blue 3)
- Graph: `01_hook_contract_on_navy.png`, right half

**Script** (~90 words)
> Good morning. This is a contract on Kalshi, a regulated US prediction market. It pays one dollar if CPI comes in above 0.3%, and it trades at 34 cents. The usual reading is: "the market gives it a 34% chance". Fed economists now study these prices as forecasts. But finance teaches us that a price is a probability *plus* a premium for risk. So our question is simple: when you read a Kalshi price, are you reading a probability, or a probability plus an insurance premium?

⚠️ **Careful:** the contract is illustrative. If asked, say so; don't present 34¢ as a real quote.

---

### Slide 2 · The idea
`Layout B` · Speaker A · 1:10 · clock 1:50

```
┌────────────────────────────────────────────────────────────────┐
│ 02 · THE IDEA                                                  │
│ Two reasons a price can sit above the probability              │
│ ┌──────────────────────────────────┐  premium = price − outcome│
│ │                                  │  averaged; >0 = overpriced│
│ │ 02_theory_two_explanations.png   │                           │
│ │                                  │  Insurance (asset pricing)│
│ │  [longshot bias] [insurance]     │  p = π + Cov(m,1bad)/E[m] │
│ │                                  │                           │
│ │                                  │  Longshot bias (betting)  │
│ └──────────────────────────────────┘  ┃ Bad outcomes are cheap:│
│                                       ┃ we must tell them apart│
│ footer                                                   2 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `02_theory_two_explanations.png` (left, about 2/3 of the width)
- Right column, top (22 pt Bold Navy): **premium = price − outcome**, with a caption: *averaged over many contracts · > 0 means overpriced*
- Small heading (Amber, 16 pt Bold): **Insurance (asset pricing)**; formula `p = π + Cov(m, 1_bad) / E[m]`; caption: *a contract that pays when marginal utility is high trades above its probability π*
- Small heading (Navy, 16 pt Bold): **Longshot bias (betting markets)**; caption: *cheap contracts are overpaid, whatever they pay on (Bürgi, Deng & Whelan 2025)*
- Takeaway box: **Bad outcomes are usually cheap: we must tell the two apart**

**Script** (~150 words)
> There are two reasons a price can sit above the true probability. The first comes from asset pricing. A contract that pays when marginal utility is high, when stocks are falling, is insurance. Insurance trades above its probability: the price is the probability plus the covariance of the payoff with the discount factor. That's the right panel. Contracts that pay in bad times sit above the diagonal; contracts that pay in good times sit below it.
> The second reason comes from betting markets: the longshot bias. People overpay for cheap, lottery-like contracts, whatever they pay on. That's the left panel.
> We measure both with one number, the premium: price minus outcome, averaged over many contracts. Zero means fair.
> The difficulty is that bad outcomes are usually unlikely, so they're cheap. A positive premium on bad outcomes is predicted by *both* stories. We need tests where they disagree.

---

### Slide 3 · Research question and hypotheses
`Layout B` · Speaker A · 1:20 · clock 3:10

```
┌────────────────────────────────────────────────────────────────┐
│ 03 · RESEARCH QUESTION                                         │
│ Do Kalshi prices carry an insurance premium?                   │
│ "Are contracts that pay in bad states priced above how often   │
│  they pay, beyond the longshot bias?"                          │
│ ┌──────────────────────────────────┐  WHERE WE STAND           │
│ │ 03_hypotheses_predictions.png    │  Diercks, Katz & Wright   │
│ │  H1  cheap bad-state ... | ...   │  Bürgi, Deng & Whelan     │
│ │▌H2  same price, good state       │  Piazzesi & Swanson       │
│ │▌H2  crash vs rally tail          │                           │
│ │  H3  as risk rises ...           │  ┃ Our add: contract-level│
│ └──────────────────────────────────┘  ┃ test + option benchmark│
│ footer                                                   3 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Question line (20 pt italic Navy): *Are contracts that pay in bad states priced above how often they pay, beyond the longshot bias?*
- Graph: `03_hypotheses_predictions.png` (left)
- Right column, small caps heading `WHERE WE STAND`, then three short entries (14 pt Bold title + 13 pt Slate line):
  - **Diercks, Katz & Wright (2026, Fed):** Kalshi forecasts are accurate; suggestive, distribution-level hints of risk premia
  - **Bürgi, Deng & Whelan (2025):** longshot bias across 300k+ Kalshi contracts, our main confound
  - **Piazzesi & Swanson (2008):** fed funds futures embed time-varying risk premia, the design we borrow
- Takeaway box: **Our add: a contract-level test + options as a risk-neutral benchmark**

**Script** (~190 words)
> Our research question: are contracts that pay in bad states priced above how often they pay, beyond the longshot bias?
> The table shows how we separate the two stories. H1: a cheap contract on a bad outcome is overpriced under *both* stories, so on its own it proves nothing. The decisive tests are marked in amber. H2: compare it with a contract at the same price that pays in a *good* state. The longshot bias says both are overpriced; insurance says only the bad one is. In Bitcoin we can run the same test with crash tails against rally tails. H3: an insurance premium should rise with risk; a betting bias has no reason to.
> On the right, where the literature stands. Diercks, Katz and Wright, at the Fed, show Kalshi forecasts are accurate, with suggestive hints of risk premia. Bürgi, Deng and Whelan document the longshot bias on Kalshi; it's our main confound. And Piazzesi and Swanson showed that fed funds futures carry risk premia: we borrow that design.
> Our addition is a formal, contract-level test, plus a second market, options, as a risk-neutral benchmark.

**Hand-over:** "[Speaker B] will show how we built the data to run these tests."

⚠️ **Careful:** don't say Diercks et al. "never tested it". Say they give *suggestive, distribution-level* evidence and we run a *formal, contract-level* test.

---

### Slide 4 · Project pipeline
`Layout C` · Speaker B · 1:00 · clock 4:10

```
┌────────────────────────────────────────────────────────────────┐
│ 04 · PROJECT PIPELINE                                          │
│ From six raw sources to tests we fixed in advance              │
│ ┌────────────────────────────────────────────────────────────┐ │
│ │ (1)Sources → (2)Ingest → (3)Clean → [4 Build] → [5 Test] → │ │
│ │ (6)Stress test                       04_pipeline.png       │ │
│ │                                                            │ │
│ │ ███ Rules fixed before testing: no look-ahead · clustering │ │
│ └────────────────────────────────────────────────────────────┘ │
│ Python · pandas · statsmodels · one notebook · 7 scripts · uv  │
│ footer                                                   4 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `04_pipeline.png`, full width (Build and Test are the two emphasis cards)
- Caption line under it (14 pt Slate): *Python · pandas · statsmodels · one reproducible notebook (sections 0–9) · 7 download scripts · uv-locked environment*

**Script** (~150 words)
> Here's the pipeline. We pull from six sources: Kalshi's API for macro and Bitcoin contracts, Deribit for Bitcoin options, FRED and ALFRED for first-release data, Bloomberg survey medians, the S&P 500 and the FOMC calendar. Seven Python scripts download everything; they're cached and resumable, and raw files are never edited.
> Cleaning is where most of the work went: we rebuild the true release times, parse strikes from tickers, and keep only tradable, fresh quotes. Then we build two panels: a macro panel, one row per contract and horizon, with a bad-state label; and a Bitcoin panel with an option-implied probability for every Kalshi strike. Then the tests, and the stress tests.
> Two rules hold everywhere, fixed before testing: no price is ever taken after the event, and the code asserts it; and standard errors are clustered by release day, because contracts on the same release aren't independent.

---

### Slide 5 · Data gathering
`Layout C` · Speaker B · 1:05 · clock 5:15

```
┌────────────────────────────────────────────────────────────────┐
│ 05 · DATA GATHERING                                            │
│ Two markets, five years, millions of prices                    │
│ ┌────────────────────────────────────────────────────────────┐ │
│ │ 05_data_universe.png   (coverage bars 2020–2026 + scale)   │ │
│ │ Kalshi macro ████████████  Kalshi BTC ██████  Deribit ███  │ │
│ └────────────────────────────────────────────────────────────┘ │
│ ┌──────────────┐┌──────────────┐┌──────────────┐┌────────────┐ │
│ │ 1,626/1,626  ││ 1,562,514/…  ││ 99.85%       ││ 6 events   │ │
│ └──────────────┘└──────────────┘└──────────────┘└────────────┘ │
│   05b_data_quality_tiles.png  (or build the 4 KPI tiles)       │
│ footer                                                   5 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `05_data_universe.png` (top, full width)
- Four KPI tiles (`05b_data_quality_tiles.png`, or build them natively with the KPI-tile spec):
  - **1,626 / 1,626**: macro settlements reproduced from first-release data
  - **1,562,514 / 1,562,514**: Bitcoin settlements reproduced from Kalshi's own rule
  - **99.85%**: of Kalshi BTC outcomes match the Deribit BTC price at the close
  - **6 events**: kept trading after the data came out; true release times rebuilt

**Script** (~140 words)
> In numbers: over four thousand Kalshi macro contracts across 171 release days since July 2021, covering Fed decisions, CPI, jobs and GDP. For Bitcoin, 44 thousand daily contracts over 894 days since March 2024, matched against 7.9 million Deribit option trades. Our benchmarks are the Bloomberg consensus, about thirty FRED series and the S&P 500.
> Before testing anything, we checked the data against independent sources. From first-release data we reproduce every one of the 1,626 macro settlements. Bitcoin settlements follow Kalshi's rule in all 1.5 million cases, and 99.85% match the Deribit price at the close.
> And one trap: Kalshi's closing time is often *not* the release time; six events kept trading after the data was out. So we rebuilt every release time from ALFRED and the Fed calendar. Otherwise we'd be scoring prices that already knew the answer.

---

### Slide 6 · Exploratory analysis
`Layout B, two graphs` · Speaker B · 1:05 · clock 6:20

```
┌────────────────────────────────────────────────────────────────┐
│ 06 · EXPLORATORY ANALYSIS                                      │
│ Prices look fair on average, and "bad" is not fixed            │
│ ┌──────────────────┐  ┌────────────────────────────────────┐   │
│ │ 06a_macro_       │  │ 06b_bad_state_beta.png             │   │
│ │ calibration.png  │  │ beta < 0 in 2022–23, flips in 2023 │   │
│ │ (dots on the     │  │ last CPI y/y underneath            │   │
│ │  diagonal)       │  │                                    │   │
│ └──────────────────┘  └────────────────────────────────────┘   │
│ +1.7¢ overall, t = 0.97     Hawkish news hurt stocks 2022–23,  │
│                             then the sign flipped              │
│ ┃ So we label "bad" in real time from the market, and check it │
│ footer                                                   6 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Left graph: `06a_macro_calibration.png` (fallback `reports/figures/calibration_macro.png`)
- Right graph: `06b_bad_state_beta.png` (fallback `reports/figures/bad_state_beta.png`)
- Caption under the left graph: *+1.7¢ overall (t = 0.97); ≤ 10¢ contracts priced 4.4¢, pay 2.8%: a mild longshot bias*
- Caption under the right graph: *Hawkish news hurt stocks in 2022–mid 2023, then the sign flipped. Labels use past releases only.*
- Takeaway bar: **So we label "bad" in real time from the market, and check it against a fixed economic rule**

**Script** (~150 words)
> Two facts from exploring the data before any test. Left: calibration. We group contracts by price and compare with how often they paid. The points sit on the diagonal. Overall, the YES side is 1.7 cents too expensive, with a t-stat below one. Cheap contracts under 10 cents are priced at 4.4 and pay 2.8% of the time: a mild longshot bias.
> But an average this close to fair doesn't rule out an insurance premium. The insurance side is sometimes the YES and sometimes the NO, so the two can cancel out.
> Which side is insurance? Right panel. Using only past releases, we estimate how the S&P reacts to hawkish news. In 2022 and early 2023, hawkish news hurt stocks: a hot CPI was the bad state. In late 2023 the sign flipped. So "bad" isn't fixed: we label each contract in real time from the market, and check against a fixed economic rule.

**Hand-over:** "With that label in hand, [Speaker C] runs the main test."

⚠️ **Careful:** only 30% of the labels are clear-cut, and the model's out-of-sample R² is small (+3.3%) and depends on the surprise source. Don't oversell the label; see the Q&A bank.

---

### Slide 7 · Finding 1: macro
`Layout B` · Speaker C · 1:25 · clock 7:45

```
┌────────────────────────────────────────────────────────────────┐
│ 07 · FINDING 1 · MACRO                                         │
│ No detectable insurance premium in Fed and CPI contracts       │
│ ┌──────────────────────────────────────┐  ■ Positive in every  │
│ │ 07_macro_insurance_premium.png       │    specification,     │
│ │ All macro  ──●──────┊ +1.7 [−2,+5.5] │    never significant  │
│ │ CPI        ───●─────┊──              │  ■ Fed: a precise     │
│ │ FOMC        ●       ┊  ░ detectable  │    zero               │
│ │ robustness  • • • • ┊  ░ ≥ 5.4¢      │  ■ Large premia ruled │
│ │                                      │    out, small not     │
│ └──────────────────────────────────────┘  ┃ Read Kalshi macro  │
│                                           ┃ prices as probab.  │
│ footer                                                   7 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `07_macro_insurance_premium.png` (left)
- Bullets:
  - Positive in every specification, never significant
  - Fed: a precise zero, in line with Diercks et al.
  - We can rule out large premia, not small ones
- Takeaway box: **Read Kalshi macro prices as probabilities**

**Script** (~190 words)
> Our first main result. We flip each contract to its insurance side, the side that pays when stocks fall, and compare premia only within the same price bucket, so the longshot bias is absorbed.
> One day before the release, on 1,608 contracts and 140 release days, the insurance side is overpriced by 1.7 cents. The 95% interval runs from minus 2 to plus 5.5: positive, but not significant. CPI alone: 3.1 cents, also not significant. The Fed is the most precise number we have: minus 0.4 cents, with an interval from minus 1.1 to plus 0.4. A Fed premium above half a cent is ruled out, in line with Diercks and co-authors.
> Below are the robustness checks: 30 and 7 days before, two other ways to label bad states, and surprises measured from Kalshi instead of Bloomberg. Every estimate lies between 1 and 3 cents; none is significant.
> And we should be honest about power. With 140 release days, the smallest premium this test can detect is about 5.4 cents: the amber line. So we can rule out large premia, not small ones. For macro, read Kalshi prices as probabilities.

**Hand-over:** "Macro gives us few events. [Speaker D] takes us to a market with many more."

⚠️ **Careful:**
- Don't say the null *proves* there's no premium.
- The cheap bad-state YES cell (priced 4.3¢, pays 1.1%) rests on **2 payoffs** and was found by looking at the figure. If you mention it at all, call it *suggestive*.

---

### Slide 8 · Bitcoin: method
`Layout B` · Speaker D · 1:05 · clock 8:50

```
┌────────────────────────────────────────────────────────────────┐
│ 08 · BITCOIN EXTENSION · METHOD                                │
│ Same event, two markets: Kalshi vs the option market           │
│ ┌──────────────────────────────────────┐  ┌──────────────────┐ │
│ │ 08_btc_method.png                    │  │ 08b_deribit_     │ │
│ │ Kalshi 6h ████                       │  │ smile.png        │ │
│ │ Deribit 16–17h ████████▒▒▒▒▒▒        │  └──────────────────┘ │
│ │ (1) fit smile → (2) rescale → (3)    │  Why Bitcoin?         │
│ │ read strike                          │  ■ 894 days vs 140    │
│ │ ███ checks: corr 0.998 · bias ≤0.56¢ │  ■ same bet, 2 mkts   │
│ └──────────────────────────────────────┘  ■ strike → tail      │
│ footer                                                   8 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `08_btc_method.png` (left), `08b_deribit_smile.png` (top right)
- Heading (16 pt Bold): **Why Bitcoin?**, then bullets:
  - 894 daily events vs 140 macro release days
  - options give a risk-neutral benchmark for the same bet
  - each strike becomes a crash or rally tail, measured in std. dev.

**Script** (~160 words)
> Macro gives us 140 independent days. Bitcoin gives us 894, plus a second market pricing the same event.
> Kalshi lists daily contracts: "Bitcoin above K at 5 p.m. Eastern". Deribit options give the risk-neutral probability of the same event, but they expire at 8 a.m. UTC the next day, ten to eleven hours later.
> So we carry the option market's volatility over to Kalshi's horizon in three steps. One: fit the implied-volatility smile on the last two hours of Deribit trades. Two: rescale it to six hours, adjusting for US trading hours being more volatile than the night. Three: read each Kalshi strike at the same distance in standard deviations.
> On the right is the smile: options price fat tails, more on the crash side, so every strike gets its own volatility. The result correlates 0.998 with Kalshi prices, and the method's worst bias is 0.56 cents: that's the bar any gap has to clear.

---

### Slide 9 · Finding 2: Bitcoin tails
`Layout B` · Speaker D · 1:15 · clock 10:05

```
┌────────────────────────────────────────────────────────────────┐
│ 09 · FINDING 2 · BITCOIN TAILS                                 │
│ Both tails are overpriced, and the crash side is not dearer    │
│ ┌──────────────────────────────────────┐  ■ A tail costs 5.6¢  │
│ │ 09_btc_tails.png                     │    and happens 2.6–   │
│ │ [premium over realised] [crash extra │    3.1% of the time   │
│ │  Kalshi ● ●  Deribit ● ●   ≈ 0  ]    │  ■ Options overprice  │
│ │  amber = crash, blue = rally         │    too                │
│ │                                      │  ■ Survives Holm and  │
│ └──────────────────────────────────────┘    week clusters      │
│                                           ┃ A longshot pattern,│
│                                           ┃ not crash insurance│
│ footer                                                   9 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `09_btc_tails.png` (left)
- Bullets:
  - A tail costs 5.6¢ and happens 2.6–3.1% of the time
  - Options overprice too: a variance premium
  - Survives Holm and week clusters
- Takeaway box: **A longshot pattern, not crash insurance**

**Script** (~160 words)
> Each contract now becomes a tail event: a crash, Bitcoin ending below the strike, or a rally, ending above it. We focus on strikes one to three standard deviations away, a zone we fixed before running the tests.
> Left: both tails are overpriced. A tail costs 5.6 cents on average and happens about 3% of the time. The crash side is overpriced by 2.5 cents, the rally side by 3, with t-statistics of 5.7 and 7. Options overprice the same tails by about 2 cents: the familiar variance premium, with implied volatility above realised.
> The key test is on the right: at the same price, is the crash side dearer? No. The extra crash premium is minus 0.6 cents on Kalshi and minus 0.3 on Deribit, both centred on zero. Insurance would make crash protection expensive. Here both tails are overpaid alike: the signature of a longshot bias, not of crash insurance.
> This survives a Holm correction for nine tests and clustering by week.

⚠️ **Careful:** beyond 3 sd the crash tail never happened in sample, and part of the far-tail premium sits at the 1–2¢ price floor. That's why conclusions rest on 1–3 sd.

---

### Slide 10 · Finding 3: Kalshi vs options
`Layout B` · Speaker D · 1:10 · clock 11:15

```
┌────────────────────────────────────────────────────────────────┐
│ 10 · FINDING 3 · KALSHI VS OPTIONS                             │
│ Kalshi is dearer than options in the far tail, less so each yr │
│ ┌──────────────────────────────────────┐  ■ Near the price,    │
│ │ 10_btc_kalshi_vs_deribit_gap.png     │    Kalshi is slightly │
│ │ [gap by distance, ░ method error]    │    cheaper            │
│ │ [2024 → 2026: gap shrinks]           │  ■ Robust to f, hori- │
│ │                                      │    zon, smile, clust. │
│ │                                      │  ■ Shrinks: 4¢→1¢ sprd│
│ └──────────────────────────────────────┘  ┃ Kalshi's extra is  │
│                                           ┃ on rare events     │
│ footer                                                  10 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `10_btc_kalshi_vs_deribit_gap.png` (left)
- Bullets:
  - Near the price, Kalshi is slightly cheaper
  - Robust to the intraday factor, horizon, smile range, clusters
  - Shrinking as the spread fell from 4¢ to 1¢
- Takeaway box: **Kalshi's extra is on rare events, on both sides**

**Script** (~140 words)
> Last, Kalshi against options on the same event at the same time. No outcome is needed, so this is our most precise comparison.
> Near the price, Kalshi is slightly cheaper than options. But in the far tail, two to three standard deviations away, Kalshi charges more on both sides: about 3 cents where options imply 1.2 to 1.7. That's a gap of 1.3 cents on crashes and 1.6 on rallies, far above the method's error band in gray. It survives every version of the intraday adjustment, other horizons and clustering by week.
> On the right: the gap shrinks as Kalshi matures. As the median spread fell from 4 cents to 1, the gap fell by about 0.45 cents on both sides.
> So Kalshi's extra is on rare events, on both sides, and it's fading with liquidity.

**Hand-over:** none, Speaker D continues: "So is any of this a risk premium, and can anyone make money on it?"

⚠️ **Careful:** the 1–2 sd rally gap (+0.69¢) is above the bound on average but within the bias on volatile days; don't use it as evidence. The robust gap is 2–3 sd.

---

### Slide 11 · Finding 4: fear and the spread
`Layout B` · Speaker D · 1:10 · clock 12:25

```
┌────────────────────────────────────────────────────────────────┐
│ 11 · FINDING 4 · IS IT REAL, CAN YOU TRADE IT?                 │
│ Fear doesn't move the premium, and the spread eats the gap     │
│ ┌──────────────────────────────────────┐  ■ Same premium on    │
│ │ 11_btc_fear_and_spread.png           │    calm and volatile  │
│ │ [premium by regime: calm·mid·vol]    │    days (H3)          │
│ │ [what a trader gets: bid·mid·ask]    │  ■ Seller at the bid: │
│ │  amber = crash, blue = rally         │    +1.0 / +1.5¢       │
│ │                                      │  ■ At the bid Kalshi ≈│
│ └──────────────────────────────────────┘    options            │
│                                           ┃ Not fear, not free │
│                                           ┃ money: a markup    │
│ footer                                                  11 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `11_btc_fear_and_spread.png` (left). Left panel: Kalshi premium on calm, middle and volatile days (DVOL terciles). Right panel: the premium measured at the bid, the mid and the ask.
- Bullets:
  - Same premium on calm and volatile days: no fear premium (H3)
  - A seller at the bid still earns +1.0¢ (crash) / +1.5¢ (rally), before fees
  - At the bid, Kalshi is at the option price: the gap can't be captured
- Takeaway box: **Not fear, not free money: a longshot markup**

**Script** (~150 words)
> Two last questions on Bitcoin. Is this a premium for fear, and can anyone make money on it?
> Left: we split the days by Bitcoin's implied volatility. An insurance premium should grow when the market is nervous. It doesn't. The premium is about 2.5 cents on the crash side and 3 on the rally side, on calm days and on volatile days alike, and the crash side is never dearer. That's H3 again: no rise with risk.
> Right: what a trader actually gets. Selling a tail at the bid still beats the outcomes, by 1.0 cent on crashes and 1.5 on rallies, before Kalshi's fees. A buyer at the ask overpays by about 4 cents. But at the bid, Kalshi sits at the option price, so the gap with options can't be captured.
> So it isn't fear, and it isn't free money. It's a markup people pay for lottery-like bets.

**Hand-over:** "[Speaker C] brings it all together."

⚠️ **Careful:**
- Per regime there are only 166–300 days, so the intervals are wide: a change as large as the premium itself can't be excluded. Say "no rise detected", not "proven flat".
- Fees aren't modelled. Kalshi's taker fee is about 0.07 × p(1−p), around 0.3¢ at a 5¢ price. Don't claim a trading profit.
- The apparent rise of the gap with options on volatile days disappears once the method's error is netted out (+0.15¢, not significant). Mention it only if asked.

---

### Slide 12 · Core conclusions
`Layout B + takeaway bar` · Speaker C · 1:15 · clock 13:40

```
┌────────────────────────────────────────────────────────────────┐
│ 12 · CORE CONCLUSIONS                                          │
│ Kalshi overprices rare events, not bad times                   │
│ ┌──────────────────────────────────────┐  WHAT IT MEANS        │
│ │ 11_hypothesis_scorecard.png          │  ■ Policymakers: no   │
│ │ H1 ✕ Not detected                    │    premium to strip   │
│ │ H2 – Longshot, not risk              │  ■ Tail readers: shade│
│ │ H3 ✕ Not detected                    │    down by 2–3¢       │
│ │ HX ✓ Yes, except far tails           │  ■ Liquidity closes   │
│ └──────────────────────────────────────┘    the gap            │
│ ┃ A Kalshi price is a probability, plus a longshot markup on   │
│ ┃ rare events, with no detectable insurance premium            │
│ footer                                                  12 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `11_hypothesis_scorecard.png` (left)
- Small caps heading `WHAT IT MEANS`, then bullets:
  - Policymakers: no risk premium to strip from Fed and CPI prices
  - Readers of tail prices: shade them down by 2–3¢
  - Markets: the gap closes as liquidity arrives
- Takeaway bar (full width): **A Kalshi price is a probability, plus a longshot markup on rare events, with no detectable insurance premium**

**Script** (~170 words)
> Putting it together against our hypotheses.
> H1: in Fed and CPI contracts we find no detectable insurance premium. Large premia are ruled out, and for the Fed even half a cent.
> H2: where we do find overpricing, in Bitcoin tails, it's symmetric. Crashes and rallies at the same price carry the same premium: a longshot pattern, not insurance.
> H3: we see no rise with risk. The premium is flat across horizons, and the apparent rise on volatile days disappears once we correct the method.
> And the extension: Kalshi tracks options almost perfectly near the price, but it's dearer in the far tails, and less so every year.
> What does this mean? For policymakers, there's no risk premium to strip out of Fed and CPI prices. For anyone reading tail prices: shade them down by two to three cents. And for markets: liquidity closes the gap.
> In one sentence: a Kalshi price is a probability, plus a longshot markup on rare events, with no detectable insurance premium.

---

### Slide 13 · Limits and next steps
`Layout C` · Speaker C · 1:00 · clock 14:40

```
┌────────────────────────────────────────────────────────────────┐
│ 13 · LIMITS & NEXT STEPS                                       │
│ What would change our minds, and what we test next             │
│ ┌────────────────────────────────────────────────────────────┐ │
│ │ 12_limits_next_steps.png                                   │ │
│ │ LIMITS (card)           NEXT STEPS (timeline + chips)      │ │
│ │ ▌Few macro events       ● Live test        [this week]     │ │
│ │ ▌Fragile labels         ○ Weather placebo  [data in hand]  │ │
│ │ ▌Rare far tails         ○ Rates (H4)       [next]          │ │
│ │ ▌Fees not modelled      ○ ML (H5) · ○ maker/taker          │ │
│ └────────────────────────────────────────────────────────────┘ │
│                 Thank you. Questions?                          │
│ footer                                                  13 / 13│
└────────────────────────────────────────────────────────────────┘
```

**On the slide**
- Graph: `12_limits_next_steps.png`, full width
- Closing line (24 pt Bold Navy, centred): **Thank you. Questions?**

**Script** (~140 words)
> Four limits matter. Macro gives us few independent events, so premia below about 5 cents are out of reach. Our bad-state labels rest on a noisy stock reaction that flips sign. Far-tail Bitcoin outcomes are rare. And we don't model fees, which are about the size of the premia we discuss.
> Next steps. This week, a live test: we'll score Kalshi's prices for the December 9 FOMC and the December 10 CPI against what actually happens. Then the weather placebo: temperature contracts have no link to stocks, so they give a pure longshot benchmark, and the data is already downloaded. Then rates, comparing Kalshi with the two-year yield in a Piazzesi–Swanson regression; a machine-learning calibration validated release by release; and maker-versus-taker trades, to see who earns the premium.
> Thank you. We're happy to take questions.

⚠️ **Careful:** only promise the live test if someone is actually taking the snapshots on 8–10 Dec (see the checklist). If not, move it below the weather placebo and say "next".

---

## 6. Backup slides (only if asked)

Put these after slide 13, behind a plain `Appendix` divider. They don't count toward the 13 slides and are never presented unprompted. Each answers a likely question in one view.

| # | Title | Visual / content | Use when asked |
|---|---|---|---|
| B1 | Release times rebuilt from the official calendar | `05c_release_calendar.png` (fallback `reports/figures/kalshi_vs_official_calendar.png`) | "How do you know the price is from before the release?" |
| B2 | The method's bias is below 0.56¢, by three methods | `reports/figures/smile_maturity_hour_C.png` + one line per method: A 0.56¢, B 0.11–0.40¢, C 0.39¢ (8a.5) | "Is the Kalshi–Deribit gap just your method?" |
| B3 | Every macro specification, one table | table below | "What if you label bad states differently?" |
| B4 | Every Bitcoin robustness check, one table | table below | "Does it survive X?" |
| B5 | How the bad-state label is built | 6 models tried (0, A, B, C, D, pooled), chosen on S&P out-of-sample R² only; pooled +3.3% (CPI +11.7%); fragile: −1.7% on the common sample | "How many models did you try?" |

**B3 · Macro insurance premium, 1 day before (6b, 6c)**

| Specification | Premium (¢) | 95% CI / note |
|---|---|---|
| (b) Main: market label, price-bucket FE | **+1.7** | −2.0 to +5.5 |
| (c) Continuous label (`bad_prob`) | +3.1 | n.s. |
| (e) Economic label (hike / hot = bad) | +2.5 | n.s. |
| CPI only | +3.1 | −1.8 to +7.9 |
| FOMC only | −0.4 | −1.1 to +0.4 |
| (f) YES-insurance vs NO-insurance | +1.1 vs +5.7 | not distinguishable (p = 0.71) |
| Horizon 30d / 7d / 1d | +2.0 / +1.1 / +1.7 | all n.s. |
| 8 robustness variants (horizon, spread ≤ 5¢, last trade 72h/24h/6h, Kalshi surprises) | +1.1 to +2.2 | t = 0.55–1.17 |
| Smallest detectable premium (80% power) | ≈ 5.4 | 140 release days |

**B4 · Bitcoin robustness (9d.2, 9e)**

| Check | What happens |
|---|---|
| 9d.2 Holm and Benjamini–Hochberg on the 9 main tests | the 6 significant tests all survive |
| 9e.1 intraday factor f from 1 to f_max | 2–3 sd gap holds under every f (+1.03 / +1.39¢ at f_max); 1–2 sd depends on f |
| 9e.2–9e.4 volatility regimes | gap above the bound at 2–3 sd in every regime; its rise with volatility is mostly a method effect |
| 9e.5 horizons 1h / 12h | same pattern at 1h, weaker at 12h (fewer days) |
| 9e.6 bid / ask | premium vs outcomes survives at the bid (+1.0 / +1.5¢); gap with Deribit does not |
| 9e.7 by year | gap shrinks 2024 → 2026 (−0.45¢), premium vs outcomes does not |
| 9e.8 only strikes inside the traded smile | unchanged (1.30 / 1.61¢ at 2–3 sd) |
| 9e.9 week / month clusters | t-statistics fall, same conclusions |

---

## 7. Q&A bank

Short answers first; add detail only if they follow up. Whoever owns the result answers.

| Likely question | Answer |
|---|---|
| **Is your macro null just a lack of power?** | Partly, and we say so: we can detect about 5.4¢ or more. But the Fed estimate is precise (−0.4¢, CI −1.1 to +0.4), so for the Fed it is a real zero, not just noise. |
| **How reliable are your bad-state labels?** | They're the weakest link. The stock reaction to news is noisy (out-of-sample R² +3.3%) and flips sign over time. That's why we report three labels (market, continuous, economic rule): all give +1.7 to +3.1¢, none significant. |
| **How many models did you try for the label?** | Six. The pooled one was added after seeing the per-type results; we report all of them, and we chose on the S&P fit only, never on Kalshi premia. |
| **Why use Bloomberg surprises rather than Kalshi's own expectation?** | A surprise measured from Kalshi prices would contain the premium we're testing. The two correlate 0.86–0.97, and the result is the same with either (2.2¢ with Kalshi surprises). |
| **Why a longshot bias on Kalshi but a "variance premium" on Deribit?** | Near the price the two markets overprice tails by the same amount, so a shared variance premium can't be ruled out there. What is Kalshi-specific is the far tail (2–3 sd), where options drop to about 1¢ and Kalshi stays at about 2.5¢. |
| **Is the Kalshi–Deribit gap an artefact of your method?** | We bounded the method's bias three ways (≤ 0.56¢). The 2–3 sd gap is 1.3–1.6¢, holds under every intraday factor, inside the traded strikes, at other horizons and by volatility regime. The 1–2 sd gap is not robust, so we don't use it. |
| **Can you trade it?** | Selling the tail at the bid beat the outcomes in sample, before fees we don't model. But a seller at the bid receives about the Deribit price, so the cross-market gap can't be captured. |
| **Isn't the far-tail premium just the 1¢ tick?** | Partly beyond 3 sd, which is why we exclude it. At 2–3 sd the premium stays (+2.7 / +2.2¢) when we drop floor quotes. |
| **Why Kalshi Bitcoin and not Polymarket?** | Kalshi has 894 daily events with hourly quotes and the same settlement rules as our macro sample. Polymarket's resolved-market history was thin. A Polymarket cross-check is in our next steps. |
| **Did you pre-register?** | The hypotheses were written in the README before the analysis, and the decision rules (1–3 sd zone, nine main tests, the horizons) were fixed before running the tests. There's no frozen pre-registration document, and we say so. |
| **What about H4 (rates) and H5 (machine learning)?** | Not run yet; they're next steps (slide 13). We prioritised the identification tests, and the Bitcoin–options comparison turned out to be the most informative. |
| **Why 1 day before as the main macro horizon?** | It's the most liquid point and the cleanest price. 30 and 7 days give the same answer (2.0 and 1.1¢). |
| **Fees?** | Kalshi takers pay about 0.07 × p(1−p), around 1.7¢ at 50¢. A 1–2¢ premium mid-distribution could persist without being an arbitrage, which is why we frame this as pricing, not profits. |

---

## 8. Questions to ask other groups

20% of the grade includes *our* questions to other groups. Pick one that fits their project, ask it in one sentence, and name the slide it's about:

1. "How many *independent* events does your main result rest on, and how did you cluster the standard errors?"
2. "Which specification choices did you make after seeing the results, and does your main number survive without them?"
3. "Is there any way information from after the prediction date could leak into your features?" (look-ahead)
4. "What is the smallest effect your test could detect? Is your null informative?"
5. "You compare against a benchmark: is the benchmark itself biased in the same direction?"

---

## 9. Checklist before Monday

- [ ] **Run the three notebook lines** (section 1) to produce `05c`, `06a`, `06b` in the new style; otherwise use the team figures in `reports/figures/`.
- [ ] **Re-check every number** if the notebook was re-run since 3 Dec: change `NUMBERS` in `build_assets.py`, re-run, and update the script text.
- [ ] **Live test:** decide by Saturday whether someone takes Kalshi snapshots for the 9 Dec FOMC and 10 Dec CPI. If not, reword slide 13 (the live-test line, and the "this week" chip in `build_assets.py`).
- [ ] **If the weather placebo, rates or ML get done before Monday:** add one line to slide 12 ("the weather placebo shows …") and move the item from "next" to "done" on slide 13. Don't add a slide: you're already at 13.
- [ ] Build the deck from layouts A / B / C with the colours and boxes in section 2; one takeaway box per slide.
- [ ] Put the backup slides B1–B5 behind an `Appendix` divider.
- [ ] **Two timed run-throughs** (Sat, Sun). Target 14:40; hard stop 15:00.
- [ ] Each speaker can answer the Q&A rows for their own slides, and everyone can explain slides 7 and 9.
- [ ] Prepare one question for each other group (section 8).
