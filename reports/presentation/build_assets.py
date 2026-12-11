"""
Build every graph of the final presentation and the design-template sheets (see PRESENTATION.md).

Run from the repo root:
    uv run python reports/presentation/build_assets.py

Writes:
    reports/presentation/assets/graphs/   every graph / diagram, TRANSPARENT background, numbered by slide
    reports/presentation/assets/design/   the design template: colours & type, boxes, layout grid, chart style

The palette and type live in deck_style.py (shared with the notebook redraws).

Where the numbers come from
---------------------------
Every number plotted is copied from a "Reading" cell of notebooks/p1_data_cleaning.ipynb; the section is
noted next to each entry in NUMBERS. If the notebook is re-run and a number moves, edit it in NUMBERS and
re-run this script. 95% intervals the notebook does not print are rebuilt from the estimate and its
t-statistic: se = estimate / t, interval = estimate +/- 1.96 se (same clustered se as the notebook).

Three graphs need the full Drive data and are drawn from inside the notebook instead (deck_style.py
explains the three lines to add): 05c_release_calendar, 06a_macro_calibration, 06b_bad_state_beta.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck_style as ds  # noqa: E402
from deck_style import (AMBER, AMBER_L, AXIS, BLUE, BLUE_2, BLUE_3, GRAY, GRID, ICE, ICE_2,  # noqa: E402
                        NAVY, NAVY_2, SLATE, WHITE, footnote, sgn)

HERE = Path(__file__).resolve().parent
GRAPHS = HERE / "assets" / "graphs"
DESIGN = HERE / "assets" / "design"
ds.apply()

# --------------------------------------------------------------------------------------------
# NUMBERS: copied from the Reading cells of notebooks/p1_data_cleaning.ipynb
# --------------------------------------------------------------------------------------------
NUMBERS = {
    # 6b main test: insurance premium (cents per $1), 1 day before, price-bucket FE,
    # se clustered by release day. (estimate, ci_low, ci_high)
    "macro_main": (1.7, -2.0, 5.5),
    "macro_cpi": (3.1, -1.8, 7.9),
    "macro_fomc": (-0.4, -1.1, 0.4),
    "macro_mde": 5.4,                                  # 6b: 2.8 x 1.93 (5% level, 80% power)
    # 6b (c), (e) and 6c: point estimates, none significant (t = 0.5 to 1.17)
    "macro_robust": [
        ("Horizon: 30 days before", 2.0),              # 6c
        ("Horizon: 7 days before", 1.1),               # 6c
        ("Label: continuous (bad_prob)", 3.1),         # 6b (c)
        ("Label: economic rule", 2.5),                 # 6b (e)
        ("Surprises from Kalshi, not Bloomberg", 2.2),  # 6c
    ],
    # 9b / 9c: premium over realised frequency, 6h, 1-3 sd, (estimate, t), clustered by day
    "k_crash": (2.51, 5.71), "k_rally": (3.01, 6.97),
    "d_crash": (2.00, 4.58), "d_rally": (1.92, 4.48),
    # 9c.2: extra premium of a crash contract vs a rally contract AT THE SAME PRICE, (estimate, t)
    "k_is_crash": (-0.58, -0.60), "d_is_crash": (-0.31, -0.32),
    # 9d: Kalshi - Deribit gap (cents), 6h, (crash, rally); all 95% CIs within +/-0.2 cent
    "gap": {"1–2 sd": (-0.05, 0.69), "2–3 sd": (1.31, 1.62)},
    "bound": 0.56,                                     # 8a.5: largest bias of the method
    # 9e.7: gap by year (6h, 1-3 sd), (crash, rally); median spread 4c -> 1c
    "gap_2024": (0.86, 1.40), "gap_2026": (0.40, 0.97),
    # 9e.2: Kalshi premium by BTC volatility regime (DVOL terciles calm, mid, volatile), 6h, 1-3 sd
    "regime_crash": (2.46, 2.83, 2.18), "regime_rally": (2.92, 3.21, 2.99),
    # 9e.6 (bid, ask) and 9b (mid): Kalshi premium vs realised frequency, 6h, 1-3 sd
    "exec_crash": (1.01, 2.51, 4.00), "exec_rally": (1.54, 3.01, 4.48),
    "gap_at_bid": (-0.98, 0.41),                       # 9e.6: Kalshi bid - Deribit probability, range
    # 8a.2: implied vol relative to at-the-money, by distance (sd), expiries < 24h
    "smile_below": [(0.75, 1.06), (1.5, 1.18), (2.5, 1.44), (3.5, 1.73)],
    "smile_above": [(0.75, 1.00), (1.5, 1.08), (2.5, 1.29), (3.5, 1.58)],
}


def ci(est_t):
    """95% interval from (estimate, t): se = est / t."""
    est, t = est_t
    se = abs(est / t)
    return est, est - 1.96 * se, est + 1.96 * se


def save(fig, name, folder=GRAPHS, transparent=True):
    return ds.save(fig, name, folder, transparent)


def canvas(w_in, h_in, xmax=100, ymax=None):
    """A blank axes in data units for diagrams (x 0..xmax, y 0..ymax, origin bottom-left)."""
    ymax = ymax if ymax is not None else xmax * h_in / w_in
    fig = plt.figure(figsize=(w_in, h_in))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.axis("off")
    return fig, ax


def card(ax, x, y, w, h, fc=ICE, ec=ICE_2, r=1.2, lw=1.0, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, zorder=z))


def arrow(ax, x0, y0, x1, y1, color=BLUE_3, lw=2.2, ms=14):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=ms,
                                 color=color, lw=lw, zorder=3, shrinkA=0, shrinkB=0))


# ============================================================================================
# 00 · Title motif: a fat-tailed bell curve with both tails in amber (the one-line answer:
#      rare events are overpriced on both sides). Illustrative shape, no data, no axis numbers.
#      Navy version for the title slide, light version to echo it on the closing slide.
# ============================================================================================
def fig_title_tails(on_navy=True):
    line, body, base = (BLUE_3, NAVY_2, "#2A4370") if on_navy else (BLUE, ICE, AXIS)
    nu, cut = 3.0, 2.0                                   # Student t, 3 df: visibly fat tails
    x = np.linspace(-4.6, 4.6, 600)
    y = (1 + x ** 2 / nu) ** (-(nu + 1) / 2)             # peak scaled to 1
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    ax.axis("off")
    ax.set_xlim(-4.8, 4.8)
    ax.set_ylim(-0.2, 1.08)
    mid = np.abs(x) <= cut
    ax.fill_between(x[mid], 0, y[mid], color=body, alpha=0.55 if on_navy else 1, lw=0, zorder=1)
    for side in (x < -cut + 1e-9, x > cut - 1e-9):
        ax.fill_between(x[side], 0, y[side], color=AMBER, lw=0, zorder=2)
    ax.plot(x, y, color=line, lw=2.4, solid_capstyle="round", zorder=3)
    ax.plot([-4.8, 4.8], [0, 0], color=base, lw=1.2, zorder=0)
    for k in np.arange(-4.5, 4.51, 0.5):                 # strike-like ticks along the baseline
        ax.plot([k, k], [0, -0.035 if k % 1 else -0.06], color=base, lw=1, zorder=0)
    for xc, label in ((-3.3, "crash"), (3.3, "rally")):
        ax.text(xc, -0.14, label, fontsize=13, weight=600, color=AMBER, ha="center", va="center")
    return save(fig, "00_title_tails_on_navy.png" if on_navy else "00_title_tails.png")


# ============================================================================================
# 01 · Hook: one contract, one price (a light version for white slides, one for the navy title slide)
# ============================================================================================
def fig_hook(on_navy=False):
    ink, accent2 = (WHITE, BLUE_3) if on_navy else (NAVY, SLATE)
    shadow = "#071528" if on_navy else GRID
    fig, ax = canvas(8.0, 4.4, xmax=100)
    H = ax.get_ylim()[1]
    card(ax, 3.2, 5.0, 44, H - 10.5, fc=shadow, ec=shadow, r=2.5, z=0)
    card(ax, 2.2, 6.0, 44, H - 10.5, fc=WHITE, ec=ICE_2, r=2.5, lw=1.4)
    ax.text(6, H - 9.5, "BINARY CONTRACT  ·  PAYS $1 IF YES", fontsize=8, color=SLATE, weight=600)
    ax.text(6, H - 15, "Will CPI (m/m) come in\nabove 0.3% this month?", fontsize=15, weight=600,
            color=NAVY, va="top", linespacing=1.25)
    card(ax, 6, 12, 17.5, 9, fc=BLUE, ec=BLUE, r=1.5)
    ax.text(14.75, 16.5, "YES  34¢", fontsize=13, weight=700, color=WHITE, ha="center", va="center")
    card(ax, 25.5, 12, 17.5, 9, fc=ICE, ec=ICE_2, r=1.5)
    ax.text(34.25, 16.5, "NO  66¢", fontsize=13, weight=600, color=NAVY, ha="center", va="center")
    ax.text(6, 8.2, "Illustrative contract", fontsize=7.5, color=SLATE, style="italic")
    arrow(ax, 50, H / 2 + 1, 57, H / 2 + 1, color=BLUE_2 if on_navy else BLUE_3, lw=2.5, ms=18)
    ax.text(60, H / 2 + 11, "34¢", fontsize=40, weight=700, color=ink, va="center")
    ax.plot([60, 97], [H / 2 + 3, H / 2 + 3], color="#2A4370" if on_navy else AXIS, lw=1)
    ax.text(60, H / 2 - 3.5, "= the probability of the event?", fontsize=13, color=ink, va="center")
    ax.text(60, H / 2 - 11, "= probability  + a premium", fontsize=13, color=AMBER, weight=600, va="center")
    ax.text(62.6, H / 2 - 17, "for insuring bad times?", fontsize=13, color=AMBER, weight=600, va="center")
    return save(fig, "01_hook_contract_on_navy.png" if on_navy else "01_hook_contract.png")


# ============================================================================================
# 02 · The idea: what each explanation predicts (illustration)
# ============================================================================================
def fig_theory():
    p = np.linspace(0.005, 0.995, 400)
    logit = np.log(p / (1 - p))
    longshot = 1 / (1 + np.exp(-0.72 * logit))
    bad = p + 0.22 * p * (1 - p)
    good = p - 0.22 * p * (1 - p)

    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.9), sharey=True)
    for ax, title in zip(axes, ["If it is a longshot bias", "If it is an insurance premium"]):
        ax.plot([0, 1], [0, 1], color=GRAY, lw=1.2, ls=(0, (4, 3)), zorder=1, label="fair: price = probability")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([0, 0.5, 1])
        ax.set_yticks([0, 0.5, 1])
        ax.set_xticklabels(["0", "50%", "100%"])
        ax.set_yticklabels(["0¢", "50¢", "$1"])
        ax.grid(True, axis="both")
        ax.set_axisbelow(True)
        ax.set_title(title)
        ax.set_xlabel("true probability of the event")
    axes[0].set_ylabel("price of the contract")

    a = axes[0]
    a.fill_between(p, p, longshot, where=p < 0.5, color=AMBER_L, zorder=0)
    a.plot(p, longshot, color=NAVY, lw=2.2, solid_capstyle="round",
           label="every contract, bad or good state")
    a.annotate("cheap contracts overpaid,\nwhatever they insure", xy=(0.13, 0.22), xytext=(0.30, 0.10),
               fontsize=8.5, color=NAVY, arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.8))
    a.legend(loc="upper left", handlelength=1.6)

    b = axes[1]
    b.plot(p, bad, color=AMBER, lw=2.2, solid_capstyle="round", label="pays in bad times (insurance)")
    b.plot(p, good, color=BLUE, lw=2.2, solid_capstyle="round", label="pays in good times")
    b.annotate("priced above\nits probability", xy=(0.28, bad[np.searchsorted(p, 0.28)]),
               xytext=(0.05, 0.47), fontsize=8.5, color=NAVY,
               arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.8))
    b.annotate("priced below", xy=(0.72, good[np.searchsorted(p, 0.72)]), xytext=(0.74, 0.30),
               fontsize=8.5, color=NAVY, arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.8))
    b.legend(loc="upper left", handlelength=1.6)
    fig.text(0.99, 1.0, "Illustration, not data", fontsize=8, color=SLATE, style="italic", ha="right")
    fig.tight_layout(w_pad=3)
    return save(fig, "02_theory_two_explanations.png")


# ============================================================================================
# 03 · Hypotheses: what each explanation predicts, test by test
# ============================================================================================
def fig_predictions():
    rows = [
        ("H1", "Cheap contract that pays in a bad state", "Overpriced", "Overpriced", False),
        ("H2", "Cheap contract that pays in a good state,\nsame price", "Overpriced", "Fair or underpriced",
         True),
        ("H2", "Bitcoin crash tail vs rally tail,\nsame price", "Same premium", "Crash premium larger", True),
        ("H3", "As risk rises (volatility, time\nto resolution)", "No change", "Premium rises", False),
    ]
    fig, ax = canvas(8.8, 3.9, xmax=100)
    H = ax.get_ylim()[1]
    cols = [(0, 8), (8, 44), (52, 24), (76, 24)]          # (x, width): H, test, longshot, insurance
    head_h, row_h = 7.0, 8.4
    top = H - 0.5
    card(ax, 0, top - head_h, 100, head_h, fc=NAVY, ec=NAVY, r=1.0)
    for (x, w), txt in zip(cols, ["", "Test", "Longshot bias predicts", "Insurance premium predicts"]):
        ax.text(x + 2, top - head_h / 2, txt, color=WHITE, fontsize=9.5, weight=600, va="center")
    for i, (h, test, ls, ins, key) in enumerate(rows):
        y0 = top - head_h - (i + 1) * row_h
        ax.add_patch(Rectangle((0, y0), 100, row_h, fc=ICE if i % 2 == 0 else WHITE, ec="none", zorder=0))
        if key:
            ax.add_patch(Rectangle((0, y0), 0.9, row_h, fc=AMBER, ec="none", zorder=2))
        ax.text(2.4, y0 + row_h / 2, h, fontsize=9.5, weight=700, color=BLUE, va="center")
        ax.text(10, y0 + row_h / 2, test, fontsize=9, color=NAVY, va="center", linespacing=1.2)
        same = ls == ins
        for (x, w), txt in zip(cols[2:], [ls, ins]):
            fc = ICE_2 if same else (AMBER_L if txt == ins else WHITE)
            ec = ICE_2 if same else (AMBER if txt == ins else AXIS)
            card(ax, x + 1.5, y0 + 1.8, w - 3, row_h - 3.6, fc=fc, ec=ec, r=1.2, lw=0.9, z=2)
            ax.text(x + w / 2, y0 + row_h / 2, txt, fontsize=8.8, color=NAVY, ha="center", va="center",
                    weight=600 if not same else 500, zorder=3)
    ybot = top - head_h - len(rows) * row_h
    ax.add_patch(Rectangle((0, ybot - 4.6), 0.9, 2.6, fc=AMBER, ec="none"))
    ax.text(2, ybot - 3.3, "Decisive tests: the two explanations predict different outcomes",
            fontsize=8.2, color=SLATE, va="center")
    return save(fig, "03_hypotheses_predictions.png")


# ============================================================================================
# 04 · Pipeline
# ============================================================================================
def fig_pipeline():
    stages = [
        ("Sources", ["Kalshi API:\nmacro + Bitcoin", "Deribit options,\nFRED / ALFRED", "Bloomberg survey,\nS&P 500, FOMC"]),
        ("Ingest", ["7 Python\ndownload scripts", "cached, resumable;\nraw never edited", "uv-locked\nenvironment"]),
        ("Clean", ["true release\ntimes rebuilt", "strikes parsed\nfrom tickers", "quotes: spread\n≤ 10¢, fresh"]),
        ("Build", ["Macro panel:\ncontract × horizon", "+ real-time\nbad-state labels", "BTC panel +\noption probability"]),
        ("Test", ["calibration by\nprice bucket", "insurance premium\n+ bucket FE", "BTC tails, Kalshi\n− Deribit gap"]),
        ("Stress test", ["horizon, liquidity,\nlabels, factor f", "bid/ask, year,\nvolatility regime", "clusters, Holm\ncorrection"]),
    ]
    fig, ax = canvas(8.8, 4.3, xmax=100)
    H = ax.get_ylim()[1]
    n = len(stages)
    gap = 2.6
    w = (100 - gap * (n - 1)) / n
    y0, h = 9.2, H - 10.2
    for i, (name, items) in enumerate(stages):
        x = i * (w + gap)
        emph = name in ("Build", "Test")
        card(ax, x, y0, w, h, fc=ICE if not emph else WHITE, ec=ICE_2 if not emph else BLUE, r=1.6,
             lw=1.0 if not emph else 1.5)
        ax.add_patch(Circle((x + 3.4, y0 + h - 4.4), 2.3, fc=NAVY if not emph else BLUE, ec="none", zorder=3))
        ax.text(x + 3.4, y0 + h - 4.4, str(i + 1), color=WHITE, fontsize=9, weight=700, ha="center",
                va="center", zorder=4)
        ax.text(x + 6.3, y0 + h - 4.4, name, color=NAVY, fontsize=9.8, weight=700, va="center")
        for j, item in enumerate(items):
            yy = y0 + h - 13.2 - j * 9.6
            first, second = item.split("\n")
            bold = name == "Build" and j != 1
            ax.text(x + 1.8, yy + 1.6, first, fontsize=7.9, color=NAVY if bold else NAVY_2,
                    weight=700 if bold else 500, va="center")
            ax.text(x + 1.8, yy - 1.6, second, fontsize=7.9, color=SLATE, va="center")
        if i < n - 1:
            arrow(ax, x + w + 0.3, y0 + h / 2, x + w + gap - 0.3, y0 + h / 2, color=BLUE_2, lw=1.5, ms=10)
    card(ax, 0, 0.6, 100, 6.2, fc=NAVY, ec=NAVY, r=1.2)
    ax.text(50, 3.7, "Rules fixed before testing:  no look-ahead (prices strictly before the release, "
            "asserted)  ·  errors clustered by release day / BTC day  ·  conclusions on pre-set bins",
            color=WHITE, fontsize=8.0, ha="center", va="center")
    return save(fig, "04_pipeline.png")


# ============================================================================================
# 05 · Data universe (coverage + scale) and data-quality tiles
# ============================================================================================
def fig_data_universe():
    import datetime as dt
    D = lambda y, m: dt.date(y, m, 1)  # noqa: E731
    rows = [
        ("Kalshi macro contracts", D(2021, 7), D(2026, 11), "4,123 contracts · 9 series · 171 release days", True),
        ("Kalshi Bitcoin contracts", D(2024, 3), D(2026, 11), "44,385 daily contracts · 894 days", True),
        ("Deribit BTC options", D(2024, 3), D(2026, 11), "7.9M option trades", False),
        ("Bloomberg consensus", D(2021, 7), D(2026, 11), "survey medians, 6 series", False),
        ("FRED / ALFRED", D(2020, 1), D(2026, 11), "~30 series + first releases", False),
        ("S&P 500 daily", D(2020, 1), D(2026, 11), "release-day stock reaction", False),
    ]
    fig, ax = plt.subplots(figsize=(8.8, 3.3))
    for i, (name, a, b, label, kalshi) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, (b - a).days, left=matplotlib.dates.date2num(a), height=0.56,
                color=BLUE if kalshi else GRAY, edgecolor="none", zorder=2)
        ax.text(matplotlib.dates.date2num(a) + 25, y, label, color=WHITE, fontsize=8.6, va="center",
                weight=600, zorder=3)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=9.5, color=NAVY)
    ax.xaxis_date()
    ax.set_xlim(matplotlib.dates.date2num(D(2020, 1)), matplotlib.dates.date2num(D(2027, 1)))
    ax.xaxis.set_major_locator(matplotlib.dates.YearLocator())
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    ax.grid(True, axis="x")
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label="Kalshi: the markets we test"),
                       Patch(color=GRAY, label="benchmarks and state variables")],
              loc="upper left", bbox_to_anchor=(0, 1.16), ncol=2)
    return save(fig, "05_data_universe.png")


def fig_quality_tiles():
    tiles = [
        ("1,626 / 1,626", "macro settlements reproduced\nfrom first-release data"),
        ("1,562,514 / 1,562,514", "Bitcoin settlements reproduced\nfrom Kalshi's own rule"),
        ("99.85%", "of Kalshi BTC outcomes match\nthe Deribit BTC price at the close"),
        ("6 events", "kept trading after the data came out:\ntrue release times rebuilt"),
    ]
    fig, ax = canvas(8.8, 1.55, xmax=100)
    H = ax.get_ylim()[1]
    gap = 2.0
    w = (100 - 3 * gap) / 4
    for i, (big, small) in enumerate(tiles):
        x = i * (w + gap)
        card(ax, x, 0.5, w, H - 1, fc=ICE, ec=ICE_2, r=1.4)
        ax.add_patch(Rectangle((x + 1.8, H - 4.6), 3.2, 0.7, fc=AMBER, ec="none"))
        ax.text(x + 1.8, H - 7.6, big, fontsize=13 if len(big) < 14 else 11, weight=700, color=NAVY,
                va="center")
        ax.text(x + 1.8, 5.4, small, fontsize=7.6, color=SLATE, va="center", linespacing=1.25)
    return save(fig, "05b_data_quality_tiles.png")


# ============================================================================================
# 06 · Exploration: calibration + real-time bad-state beta, one figure for the layout-B graph zone
# Values are TRACED from the notebook's own figures (reports/figures/calibration_macro.png and
# bad_state_beta.png) into assets/traced/*.csv, because the full Drive data is not on every machine.
# They match the notebook Readings (cheap bucket 4.4¢ / 2.8%, first beta about −160 bp). With the
# Drive data, ds.calibration() and ds.bad_state_beta() from the notebook give the exact versions.
# ============================================================================================
def _read_csv(name):
    import csv
    with open(HERE / "assets" / "traced" / name) as f:
        return list(csv.DictReader(f))


def fig_exploration():
    import datetime as dt
    import matplotlib.dates as mdates
    cal = _read_csv("06a_calibration_traced.csv")
    p, q, lo, hi = (np.array([float(r[k]) for r in cal]) for k in ("mean_price", "frequency", "ci_low", "ci_high"))
    day = dt.date.fromisoformat
    beta = [(day(r["date"]), float(r["beta_bp"])) for r in _read_csv("06b_beta_traced.csv")]
    cpi = [(day(r["date"]), float(r["last_cpi_yoy"])) for r in _read_csv("06b_cpi_traced.csv")]

    fig = plt.figure(figsize=(9.0, 4.9))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.45], height_ratios=[1.25, 1], wspace=0.32, hspace=0.2)
    a = fig.add_subplot(gs[:, 0])
    b = fig.add_subplot(gs[0, 1])
    c = fig.add_subplot(gs[1, 1], sharex=b)

    # left: calibration
    a.plot([0, 1], [0, 1], color=GRAY, lw=1.2, ls=(0, (4, 3)), label="fair: share paid = price")
    for x, l_, h_ in zip(p, lo, hi):
        a.plot([x, x], [l_, h_], color=BLUE, lw=2.2, solid_capstyle="round", zorder=2)
    a.scatter(p, q, s=60, color=BLUE, edgecolor=WHITE, lw=1.8, zorder=3, label="Kalshi, 1 day before (95% CI)")
    a.set_xlim(-0.02, 1.02)
    a.set_ylim(-0.02, 1.02)
    a.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0¢", "25¢", "50¢", "75¢", "$1"])
    a.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    a.grid(True, axis="y")
    a.set_axisbelow(True)
    a.set_xlabel("price of the YES")
    a.set_ylabel("share of YES contracts that paid")
    a.set_title("Prices sit on the diagonal")
    a.legend(loc="upper left", fontsize=8)
    a.text(0.99, 0.17, "overall: YES +1.7¢ too dear\n(t = 0.97, not significant)", fontsize=8.4, color=NAVY,
           weight=600, ha="right", va="center", linespacing=1.15)
    a.annotate("≤ 10¢: priced 4.4¢,\npaid 2.8% of the time", xy=(p[0] + 0.02, q[0]), xytext=(0.30, 0.035),
               fontsize=8, color=SLATE, va="center", linespacing=1.15,
               arrowprops=dict(arrowstyle="-", color=AXIS, lw=0.9, shrinkA=2, shrinkB=4))

    # right top: real-time bad-state beta
    bx, by = zip(*beta)
    b.axhspan(-180, 0, color=AMBER_L, lw=0, zorder=0)
    b.axhline(0, color=AXIS, lw=1.1, zorder=1)
    b.plot(bx, by, color=BLUE, lw=2, solid_joinstyle="round", zorder=3)
    b.set_ylim(-180, 55)
    b.set_yticks([-150, -100, -50, 0], ["−150", "−100", "−50", "0"])
    b.set_ylabel("S&P reaction (bp)\nto +1 sd hawkish news", fontsize=8.6)
    b.set_title("Which side is \"bad\"? The market's answer changes")
    b.text(dt.date(2022, 9, 20), -160, "2022–23: hawkish news hurt stocks,\nso a hot print was the bad state",
           fontsize=8, color=NAVY, va="bottom", linespacing=1.15)
    b.annotate("late 2023: the sign flips", xy=(dt.date(2023, 9, 12), 30), xytext=(dt.date(2024, 2, 1), 40),
               fontsize=8, color=NAVY, weight=600, va="center",
               arrowprops=dict(arrowstyle="-", color=AXIS, lw=0.9, shrinkA=2, shrinkB=3))
    b.tick_params(labelbottom=False)

    # right bottom: inflation, the state variable behind the flip
    cx, cy = zip(*cpi)
    c.axhspan(3.1, 3.6, color=AMBER_L, lw=0, zorder=0)
    c.plot(cx, cy, color=GRAY, lw=2, zorder=2)
    c.set_ylim(1.8, 9.8)
    c.set_yticks([2, 4, 6, 8], ["2%", "4%", "6%", "8%"])
    c.set_ylabel("last CPI y/y", fontsize=8.6)
    c.grid(True, axis="y")
    c.set_axisbelow(True)
    c.text(dt.date(2024, 1, 10), 5.3, "amber band: 3.1–3.6%, the inflation level\nwhere hawkish news stops hurting stocks",
           fontsize=7.6, color=SLATE, va="center", linespacing=1.15)
    c.set_xlim(dt.date(2021, 6, 1), dt.date(2026, 12, 31))
    c.xaxis.set_major_locator(mdates.YearLocator())
    c.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    footnote(fig, "Left: Kalshi macro contracts 1 day before the release; 95% CIs, errors clustered by release day.  "
                  "Right: pooled beta estimated only on earlier releases (first estimate July 2022).", y=0.0)
    return save(fig, "06_exploration.png")


# ============================================================================================
# 07 · Macro result: forest plot with the detectable-effect line
# ============================================================================================
def fig_macro_premium():
    main = [("All macro releases", *NUMBERS["macro_main"], "1,608 contracts · 140 release days"),
            ("CPI only", *NUMBERS["macro_cpi"], ""),
            ("FOMC only", *NUMBERS["macro_fomc"], "a precise zero")]
    rob = NUMBERS["macro_robust"]
    fig, ax = plt.subplots(figsize=(8.8, 3.9))
    y_main = [9.0, 8.0, 7.0]
    y_rob = [5.0 - i * 0.82 for i in range(len(rob))]
    mde = NUMBERS["macro_mde"]
    ax.axvspan(mde, 9.5, color=AMBER_L, zorder=0, lw=0)
    ax.axvline(0, color=AXIS, lw=1.2, zorder=1)
    ax.axvline(mde, color=AMBER, lw=1.4, ls=(0, (4, 3)), zorder=1)
    ax.text(mde + 0.22, 4.1, "smallest premium\nthis test could\ndetect: ≈ 5.4¢\n(80% power)",
            fontsize=8.3, color=NAVY, va="center", linespacing=1.15)
    for (name, est, lo, hi, note), y in zip(main, y_main):
        ax.plot([lo, hi], [y, y], color=BLUE, lw=2.2, solid_capstyle="round", zorder=2)
        ax.scatter([est], [y], s=70, color=BLUE, edgecolor=WHITE, linewidth=1.8, zorder=3)
        ax.text(10.0, y, f"{sgn(est)}¢   [{sgn(lo)}, {sgn(hi)}]", fontsize=9.2, color=NAVY, va="center",
                weight=600 if name.startswith("All") else 400)
        ax.text(-3.4, y, name, fontsize=9.5, color=NAVY, va="center", ha="right",
                weight=700 if name.startswith("All") else 500)
        if note:
            ax.text(-3.4, y - 0.36, note, fontsize=7.6, color=SLATE, va="center", ha="right")
    for (name, est), y in zip(rob, y_rob):
        ax.scatter([est], [y], s=46, color=GRAY, edgecolor=WHITE, linewidth=1.5, zorder=3)
        ax.text(10.0, y, f"{sgn(est)}¢", fontsize=9, color=SLATE, va="center")
        ax.text(-3.4, y, name, fontsize=8.8, color=SLATE, va="center", ha="right")
    ax.text(-3.4, 9.95, "MAIN TEST  ·  premium ± 95% CI", fontsize=7.8, color=BLUE, weight=700, ha="right",
            va="top")
    ax.text(-3.4, 5.85, "ROBUSTNESS  ·  point estimates, none significant", fontsize=7.8, color=SLATE,
            weight=700, ha="right", va="center")
    ax.set_xlim(-3, 9.5)
    ax.set_ylim(1.2, 10.2)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xticks(range(-2, 10, 2))
    ax.set_xticklabels([sgn(v, 0, "¢") if v else "0" for v in range(-2, 10, 2)])
    ax.set_xlabel("insurance premium: price of the side that pays in the bad state − its payoff (¢ per $1)")
    ax.grid(True, axis="x")
    ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.33, right=0.86, bottom=0.2)
    footnote(fig, "Kalshi Fed, CPI, jobs and GDP contracts, Jul 2021–Nov 2026, priced 1 day before the "
                  "release. Price-bucket fixed effects absorb the longshot bias; errors clustered by release "
                  "day.", y=0.035)
    return save(fig, "07_macro_insurance_premium.png")


# ============================================================================================
# 08 · Bitcoin method: same event, two markets
# ============================================================================================
def fig_btc_method():
    fig, ax = canvas(8.8, 4.9, xmax=100)
    H = ax.get_ylim()[1]
    # timeline: x = 8 + 4.9 * hours after 11:00 ET
    X = lambda hrs: 8 + 4.9 * hrs  # noqa: E731
    yk, yd = H - 9.0, H - 15.5
    ax.text(0.5, H - 2.6, "THE PROBLEM  ·  the two contracts end at different times", fontsize=8.2,
            color=SLATE, weight=700)
    ax.plot([X(0), X(17.2)], [H - 20.5, H - 20.5], color=AXIS, lw=1)
    for hrs, lab in [(0, "11:00 ET\nwe read both prices"), (6, "17:00 ET\nKalshi settles"),
                     (16.5, "08:00 UTC (+1 day)\nDeribit expires")]:
        ax.plot([X(hrs), X(hrs)], [H - 21.3, H - 19.7], color=SLATE, lw=1)
        ax.text(X(hrs), H - 22.4, lab, fontsize=7.8, color=NAVY, ha="center", va="top", linespacing=1.2)
    ax.add_patch(FancyBboxPatch((X(0), yk - 2), X(6) - X(0), 4, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=BLUE, ec="none"))
    ax.text(X(0) + 1.2, yk, "Kalshi: BTC above K?  6h", fontsize=8.2, color=WHITE, va="center", weight=600)
    ax.text(X(6) + 1.2, yk, "← the bet we want to price", fontsize=8, color=SLATE, va="center")
    ax.add_patch(FancyBboxPatch((X(0), yd - 2), X(16.5) - X(0), 4,
                                boxstyle="round,pad=0,rounding_size=1.2", fc=NAVY_2, ec="none"))
    ax.add_patch(Rectangle((X(6), yd - 2), X(16.5) - X(6) - 1.2, 4, fc="none", ec=BLUE_3, hatch="////",
                           lw=0, zorder=3))
    ax.text(X(0) + 1.2, yd, "Deribit option  16–17h", fontsize=8.2, color=WHITE, va="center", weight=600,
            zorder=4)
    ax.text(X(11.2), yd, "10–11 extra hours, night included", fontsize=8, color=WHITE, va="center",
            ha="center", zorder=4,
            bbox=dict(boxstyle="round,pad=0.25", fc=NAVY_2, ec="none"))
    # three steps
    ax.text(0.5, H - 31.5, "OUR FIX  ·  carry the option market's volatility over to Kalshi's horizon",
            fontsize=8.2, color=SLATE, weight=700)
    steps = [
        ("1", "Fit the smile", "implied vol by strike from the\nDeribit trades of the last 2 hours"),
        ("2", "Rescale to 6 hours", "σ√τ × f, with f ≈ 1.14: US hours\nare more volatile than the night"),
        ("3", "Read every Kalshi strike", "at the same distance in std. dev.\n→ risk-neutral P(BTC > K)"),
    ]
    w, gap = 30.5, 4.25
    for i, (num, head, body) in enumerate(steps):
        x = i * (w + gap)
        card(ax, x, 8.2, w, 13.5, fc=ICE, ec=ICE_2, r=1.4)
        ax.add_patch(Circle((x + 3.4, 17.7), 2.1, fc=BLUE, ec="none", zorder=3))
        ax.text(x + 3.4, 17.7, num, fontsize=8.5, color=WHITE, weight=700, ha="center", va="center", zorder=4)
        ax.text(x + 6.8, 17.7, head, fontsize=9.5, color=NAVY, weight=700, va="center")
        ax.text(x + 2.0, 12.4, body, fontsize=7.9, color=SLATE, va="center", linespacing=1.3)
        if i < 2:
            arrow(ax, x + w + 0.5, 15, x + w + gap - 0.5, 15, color=BLUE_2, lw=1.5, ms=10)
    card(ax, 0, 0.6, 100, 5.6, fc=NAVY, ec=NAVY, r=1.2)
    ax.text(50, 3.4, "Checks:  correlation with Kalshi 0.998   ·   0 of 35,624 probabilities break the ladder"
                     "   ·   method bias ≤ 0.56¢ (three methods)", fontsize=8.1, color=WHITE, ha="center",
            va="center")
    return save(fig, "08_btc_method.png")


def fig_smile():
    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    below = NUMBERS["smile_below"]
    above = NUMBERS["smile_above"]
    ax.axhline(1, color=GRAY, lw=1.2, ls=(0, (4, 3)))
    ax.text(3.9, 1.025, "Black-Scholes: one vol", fontsize=7.8, color=SLATE, ha="right")
    xb = [0] + [-d for d, _ in below]
    yb = [1] + [v for _, v in below]
    xa = [0] + [d for d, _ in above]
    ya = [1] + [v for _, v in above]
    ax.plot(xb, yb, color=AMBER, lw=2, label="strikes below the price (crash side)")
    ax.plot(xa, ya, color=BLUE, lw=2, label="strikes above (rally side)")
    for xs, ys, c in [(xb, yb, AMBER), (xa, ya, BLUE)]:
        solid = [i for i, x in enumerate(xs) if abs(x) < 3]
        hollow = [i for i, x in enumerate(xs) if abs(x) >= 3]
        ax.scatter([xs[i] for i in solid], [ys[i] for i in solid], s=40, color=c, edgecolor=WHITE,
                   lw=1.5, zorder=3)
        ax.scatter([xs[i] for i in hollow], [ys[i] for i in hollow], s=40, facecolor=WHITE, edgecolor=c,
                   lw=1.6, zorder=3)
    ax.text(-3.25, 1.745, "1.73×", fontsize=8.5, color=NAVY, ha="left", va="center", weight=600)
    ax.text(3.5, 1.58, "1.58×", fontsize=8.5, color=NAVY, ha="right", va="bottom", weight=600)
    ax.set_xlim(-4, 4)
    ax.set_ylim(0.9, 1.85)
    ax.set_xticks([-3, -2, -1, 0, 1, 2, 3])
    ax.set_xticklabels(["−3", "−2", "−1", "ATM", "+1", "+2", "+3"])
    ax.set_xlabel("strike distance from the BTC price (std. dev.)")
    ax.set_ylabel("implied vol ÷ at-the-money vol")
    ax.grid(True, axis="y")
    ax.set_axisbelow(True)
    ax.set_title("Options price fat tails, more on the crash side", fontsize=10.5)
    ax.legend(loc="upper center", fontsize=7.6, bbox_to_anchor=(0.5, 0.93))
    fig.subplots_adjust(bottom=0.24)
    footnote(fig, "2.47M Deribit trades, expiries < 24h. Hollow: beyond 3 sd, partly the minimum tick.", y=0.04)
    return save(fig, "08b_deribit_smile.png")


# ============================================================================================
# 09 · Bitcoin: both tails overpriced, no crash premium
# ============================================================================================
def fig_btc_tails():
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.8, 3.8), gridspec_kw=dict(width_ratios=[1.75, 1]))
    groups = [("Kalshi price", NUMBERS["k_crash"], NUMBERS["k_rally"]),
              ("Deribit option\nprobability", NUMBERS["d_crash"], NUMBERS["d_rally"])]
    for gi, (name, cr, ra) in enumerate(groups):
        for dx, val, col, lab in [(-0.14, cr, AMBER, "crash: BTC ends below K"),
                                  (0.14, ra, BLUE, "rally: BTC ends above K")]:
            est, lo, hi = ci(val)
            a.plot([gi + dx, gi + dx], [lo, hi], color=col, lw=2.2, solid_capstyle="round", zorder=2)
            a.scatter([gi + dx], [est], s=75, color=col, edgecolor=WHITE, lw=1.8, zorder=3,
                      label=lab if gi == 0 else None)
            a.text(gi + dx + 0.06, est, sgn(est, 2, "¢"), fontsize=8.6, color=NAVY, va="center", ha="left",
                   weight=600)
    a.axhline(0, color=AXIS, lw=1.2)
    a.set_xlim(-0.5, 1.6)
    a.set_ylim(-0.3, 4.6)
    a.set_xticks([0, 1])
    a.set_xticklabels([g[0] for g in groups], color=NAVY, fontsize=9.5)
    a.set_yticks([0, 1, 2, 3, 4])
    a.set_yticklabels(["0", "+1¢", "+2¢", "+3¢", "+4¢"])
    a.set_ylabel("price − realised frequency (¢ per $1)")
    a.grid(True, axis="y")
    a.set_axisbelow(True)
    a.set_title("Both tails cost more than they pay,\nin Kalshi and in options", fontsize=10.5)
    a.legend(loc="upper right", fontsize=8.2)

    for gi, (name, val) in enumerate([("Kalshi", NUMBERS["k_is_crash"]), ("Deribit", NUMBERS["d_is_crash"])]):
        est, lo, hi = ci(val)
        b.plot([gi, gi], [lo, hi], color=NAVY, lw=2.2, solid_capstyle="round")
        b.scatter([gi], [est], s=75, color=NAVY, edgecolor=WHITE, lw=1.8, zorder=3)
        b.text(gi + 0.09, est, sgn(est, 2, "¢"), fontsize=8.6, color=NAVY, va="center", weight=600)
    b.axhline(0, color=AXIS, lw=1.2)
    b.set_xlim(-0.5, 1.6)
    b.set_ylim(-3, 3)
    b.set_xticks([0, 1])
    b.set_xticklabels(["Kalshi", "Deribit"], color=NAVY, fontsize=9.5)
    b.set_yticks([-2, -1, 0, 1, 2])
    b.set_yticklabels(["−2¢", "−1¢", "0", "+1¢", "+2¢"])
    b.grid(True, axis="y")
    b.set_axisbelow(True)
    b.set_title("Extra premium on the crash side\nat the same price", fontsize=10.5)
    b.text(0.5, -2.75, "interval covers 0: no crash premium", fontsize=8, color=SLATE, ha="center")
    fig.tight_layout(w_pad=3)
    footnote(fig, "Kalshi daily BTC contracts, Mar 2024–Nov 2026, priced 6h before the 17:00 ET close; strikes "
                  "1–3 std. dev. from the BTC price (~810 days per side). 95% CIs, errors clustered by day.",
             y=0.0)
    return save(fig, "09_btc_tails.png")


# ============================================================================================
# 10 · Kalshi vs Deribit on the same event: far-tail gap, shrinking
# ============================================================================================
def fig_btc_gap():
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.8, 3.8), gridspec_kw=dict(width_ratios=[1.45, 1]))
    bound = NUMBERS["bound"]
    a.axhspan(0, bound, color=GRID, zorder=0, lw=0)
    a.text(0.5, bound / 2, "within the method's\nerror (≤ 0.56¢)", fontsize=7.6, color=SLATE, va="center",
           ha="center")
    a.axhline(0, color=AXIS, lw=1.2)
    for gi, (zone, (cr, ra)) in enumerate(NUMBERS["gap"].items()):
        for dx, val, col, lab in [(-0.13, cr, AMBER, "crash tail"), (0.13, ra, BLUE, "rally tail")]:
            a.plot([gi + dx, gi + dx], [0, val], color=col, lw=2.2, solid_capstyle="round", zorder=2)
            a.scatter([gi + dx], [val], s=75, color=col, edgecolor=WHITE, lw=1.8, zorder=3,
                      label=lab if gi == 0 else None)
            a.text(gi + dx, val + (0.09 if val >= 0 else -0.09), sgn(val, 2), fontsize=8.6, color=NAVY,
                   ha="center", va="bottom" if val >= 0 else "top", weight=600)
    a.set_xlim(-0.5, 1.65)
    a.set_ylim(-0.35, 2.05)
    a.set_xticks([0, 1])
    a.set_xticklabels(["1–2 std. dev.", "2–3 std. dev.\n(far tail)"], color=NAVY, fontsize=9.5)
    a.set_yticks([0, 0.5, 1, 1.5, 2])
    a.set_yticklabels(["0", "+0.5¢", "+1.0¢", "+1.5¢", "+2.0¢"])
    a.set_ylabel("Kalshi price − Deribit probability (¢)")
    a.grid(True, axis="y")
    a.set_axisbelow(True)
    a.set_title("Same event, same time: Kalshi charges more\nin the far tail", fontsize=10.5)
    a.legend(loc="upper left", fontsize=8.2)

    c24, r24 = NUMBERS["gap_2024"]
    c26, r26 = NUMBERS["gap_2026"]
    b.axhline(bound, color=GRAY, lw=1.2, ls=(0, (4, 3)))
    b.text(-0.3, bound + 0.04, "method error", fontsize=7.6, color=SLATE, va="bottom")
    for (v0, v1, col, lab) in [(c24, c26, AMBER, "crash"), (r24, r26, BLUE, "rally")]:
        b.plot([0, 1], [v0, v1], color=col, lw=2.2, solid_capstyle="round")
        b.scatter([0, 1], [v0, v1], s=65, color=col, edgecolor=WHITE, lw=1.8, zorder=3)
        b.text(-0.07, v0, f"{v0:.2f}", fontsize=8.6, color=NAVY, ha="right", va="center", weight=600)
        b.text(1.07, v1 + (0.06 if lab == "rally" else -0.06), f"{v1:.2f}  {lab}", fontsize=8.6, color=NAVY,
               ha="left", va="center", weight=600)
    b.set_xlim(-0.35, 1.6)
    b.set_ylim(0, 1.6)
    b.set_xticks([0, 1])
    b.set_xticklabels(["2024\nspread 4¢", "2026 (partial)\nspread 1¢"], color=NAVY, fontsize=9)
    b.set_yticks([0, 0.5, 1, 1.5])
    b.set_yticklabels(["0", "+0.5¢", "+1.0¢", "+1.5¢"])
    b.grid(True, axis="y")
    b.set_axisbelow(True)
    b.set_title("The gap shrinks as Kalshi\nbecomes liquid (1–3 sd)", fontsize=10.5)
    fig.tight_layout(w_pad=3)
    footnote(fig, "6h before the close. Gap = Kalshi mid − Deribit risk-neutral probability of the same tail "
                  "event. All 95% CIs within ±0.2¢ (errors clustered by day). Median Kalshi spread by year.",
             y=0.0)
    return save(fig, "10_btc_kalshi_vs_deribit_gap.png")


def fig_btc_gap_wide():
    """Slide 11 at 2/3 of the slide width, short enough for a text box above it. No footnote:
    the slide carries it as text."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.6, 3.35), gridspec_kw=dict(width_ratios=[1.3, 1]))
    bound = NUMBERS["bound"]

    # left: gap by distance, bars; the near-price zone faded because it sits inside the method's error
    a.axhspan(0, bound, color=GRID, zorder=0, lw=0)
    a.text(-0.47, bound / 2, "method's error\n(≤ 0.56¢)", fontsize=7.6, color=SLATE, va="center", ha="left",
           linespacing=1.15)
    a.axhline(0, color=AXIS, lw=1.2, zorder=3)
    w = 0.26
    for gi, (zone, (cr, ra)) in enumerate(NUMBERS["gap"].items()):
        far = gi == 1
        for dx, val, col, lab in [(-0.15, cr, AMBER, "crash tail"), (0.15, ra, BLUE, "rally tail")]:
            a.bar(gi + dx, val, width=w, color=col, alpha=1 if far else 0.4, zorder=2, lw=0,
                  label=lab if far else None)
            a.text(gi + dx, val + (0.06 if val >= 0 else -0.06), sgn(val, 2) + "¢",
                   fontsize=8.6 if far else 8, color=NAVY if far else SLATE, weight=700 if far else 500,
                   ha="center", va="bottom" if val >= 0 else "top")
    a.set_xlim(-0.5, 1.5)
    a.set_ylim(-0.3, 2.0)
    a.set_xticks([0, 1])
    a.set_xticklabels(["1–2 std. dev.\n(near the price)", "2–3 std. dev.\n(far tail)"], color=NAVY, fontsize=9)
    a.set_yticks([0, 0.5, 1, 1.5, 2])
    a.set_yticklabels(["0", "+0.5¢", "+1.0¢", "+1.5¢", "+2.0¢"])
    a.set_ylabel("Kalshi − options (¢ per $1)")
    a.grid(True, axis="y")
    a.set_axisbelow(True)
    a.set_title("Kalshi charges more only in the far tail", fontsize=10.5, loc="left")
    a.legend(loc="upper left", fontsize=8.2, handlelength=1.0, borderaxespad=0.2)

    # right: gap by year (1-3 std. dev.) next to the median spread
    c24, r24 = NUMBERS["gap_2024"]
    c26, r26 = NUMBERS["gap_2026"]
    b.axhspan(0, bound, color=GRID, zorder=0, lw=0)
    b.axhline(bound, color=GRAY, lw=1.1, ls=(0, (4, 3)), zorder=1)
    b.text(-0.4, bound / 2, "method's error\n(≤ 0.56¢)", fontsize=7.6, color=SLATE, ha="left", va="center",
           linespacing=1.15)
    for v0, v1, col, lab in [(c24, c26, AMBER, "crash"), (r24, r26, BLUE, "rally")]:
        b.plot([0, 1], [v0, v1], color=col, lw=2.2, solid_capstyle="round", zorder=2)
        b.scatter([0, 1], [v0, v1], s=65, color=col, edgecolor=WHITE, lw=1.8, zorder=3)
        b.text(-0.08, v0, f"{v0:.2f}¢", fontsize=8.6, color=NAVY, ha="right", va="center", weight=700)
        b.text(1.08, v1, f"{v1:.2f}¢ {lab}", fontsize=8.6, color=col, ha="left", va="center", weight=700)
    b.set_xlim(-0.45, 1.6)
    b.set_ylim(0, 1.6)
    b.set_xticks([0, 1])
    b.set_xticklabels(["2024\nspread 4¢", "2026*\nspread 1¢"], color=NAVY, fontsize=9)
    b.set_yticks([0, 0.5, 1, 1.5])
    b.set_yticklabels(["0", "+0.5¢", "+1.0¢", "+1.5¢"])
    b.grid(True, axis="y")
    b.set_axisbelow(True)
    b.set_title("…and less as the spread fell (1–3 std. dev.)", fontsize=10.5, loc="left")
    fig.tight_layout(w_pad=2.2)
    return save(fig, "10_btc_gap_wide.png")


# ============================================================================================
# 11 · Bitcoin: no fear premium, and nothing to capture at the bid
# ============================================================================================
def fig_fear_spread():
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.8, 3.8), sharey=True)
    panels = [(a, ["calm days", "middle", "volatile days"], NUMBERS["regime_crash"], NUMBERS["regime_rally"],
               "Same premium on calm and volatile days"),
              (b, ["at the bid\n(seller gets)", "at the mid", "at the ask\n(buyer pays)"], NUMBERS["exec_crash"],
               NUMBERS["exec_rally"], "What a trader actually gets")]
    for ax, cats, cr, ra, title in panels:
        ax.axhline(0, color=AXIS, lw=1.2)
        for gi in range(3):
            for dx, val, col, lab in [(-0.13, cr[gi], AMBER, "crash tail"), (0.13, ra[gi], BLUE, "rally tail")]:
                ax.plot([gi + dx, gi + dx], [0, val], color=col, lw=2.2, solid_capstyle="round", zorder=2)
                ax.scatter([gi + dx], [val], s=70, color=col, edgecolor=WHITE, lw=1.8, zorder=3,
                           label=lab if gi == 0 else None)
                ax.text(gi + dx, val + 0.12, sgn(val, 2), fontsize=8.2, color=NAVY, ha="center", weight=600)
        ax.set_xticks(range(3))
        ax.set_xticklabels(cats, color=NAVY, fontsize=9)
        ax.set_xlim(-0.5, 2.5)
        ax.set_ylim(0, 5.2)
        ax.set_yticks([0, 1, 2, 3, 4, 5])
        ax.set_yticklabels(["0", "+1¢", "+2¢", "+3¢", "+4¢", "+5¢"])
        ax.grid(True, axis="y")
        ax.set_axisbelow(True)
        ax.set_title(title, fontsize=10.5)
    a.set_ylabel("Kalshi price − realised frequency (¢ per $1)")
    a.legend(loc="upper left", fontsize=8.2)
    lo, hi = NUMBERS["gap_at_bid"]
    b.text(0.0, 4.75, f"at the bid, Kalshi − options = {sgn(lo, 2)} to {sgn(hi, 2)}¢:\nthe gap can't be captured",
           fontsize=8, color=SLATE, ha="left", va="top")
    fig.tight_layout(w_pad=3)
    footnote(fig, "Kalshi daily BTC contracts, 6h before the close, strikes 1–3 std. dev. Left: days split by BTC implied "
                  "volatility (DVOL terciles); calm → volatile change not significant. Right: premium at the bid, mid "
                  "and ask; Kalshi fees not modelled.", y=0.0)
    return save(fig, "11_btc_fear_and_spread.png")


# ============================================================================================
# 11 · Scorecard: hypotheses vs verdicts
# ============================================================================================
def icon(ax, x, y, kind, r=1.55):
    col = {"no": GRAY, "partly": AMBER, "yes": BLUE}[kind]
    ax.add_patch(Circle((x, y), r, fc=col, ec="none", zorder=4))
    if kind == "no":
        d = r * 0.42
        ax.plot([x - d, x + d], [y - d, y + d], color=WHITE, lw=1.6, zorder=5, solid_capstyle="round")
        ax.plot([x - d, x + d], [y + d, y - d], color=WHITE, lw=1.6, zorder=5, solid_capstyle="round")
    elif kind == "yes":
        ax.plot([x - r * 0.45, x - r * 0.08, x + r * 0.5], [y, y - r * 0.38, y + r * 0.38], color=WHITE,
                lw=1.6, zorder=5, solid_capstyle="round", solid_joinstyle="round")
    else:
        ax.plot([x - r * 0.45, x + r * 0.45], [y, y], color=WHITE, lw=1.8, zorder=5, solid_capstyle="round")


def fig_scorecard():
    rows = [
        ("H1", "Bad-state macro contracts carry\nan insurance premium", "no", "Not detected",
         "+1.7¢, 95% CI −2.0 to +5.5 · Fed −0.4¢ [−1.1, +0.4]\nlarge premia (> 5.5¢) ruled out"),
        ("H2", "Overpricing reflects risk,\nnot a longshot bias", "partly", "Longshot, not risk",
         "BTC tails overpriced +2.5¢ / +3.0¢ on BOTH sides\ncrash = rally at the same price"),
        ("H3", "The premium grows with risk", "no", "Not detected",
         "flat across 30 / 7 / 1 days; the rise on volatile\nBTC days disappears once the method is corrected"),
        ("HX", "Kalshi prices like the option\nmarket (risk-neutral)", "yes", "Yes, except far tails",
         "correlation 0.998 · +1.3 / +1.6¢ above options\nat 2–3 sd, shrinking as Kalshi grows"),
    ]
    fig, ax = canvas(8.8, 3.9, xmax=100)
    H = ax.get_ylim()[1]
    head_h, row_h = 5.5, 9.0
    top = H - 0.4
    for x, txt in [(1.5, "Hypothesis"), (40, "Verdict"), (62, "Key evidence")]:
        ax.text(x, top - head_h / 2, txt.upper(), fontsize=7.8, color=SLATE, weight=700, va="center")
    ax.plot([0, 100], [top - head_h, top - head_h], color=AXIS, lw=1)
    for i, (h, hyp, kind, verdict, ev) in enumerate(rows):
        y0 = top - head_h - (i + 1) * row_h
        ax.add_patch(Rectangle((0, y0), 100, row_h, fc=ICE if i % 2 == 0 else WHITE, ec="none", zorder=0))
        ax.text(1.5, y0 + row_h / 2, h, fontsize=10, weight=700, color=BLUE, va="center")
        ax.text(7.5, y0 + row_h / 2, hyp, fontsize=8.8, color=NAVY, va="center", linespacing=1.2)
        icon(ax, 41.6, y0 + row_h / 2, kind)
        ax.text(44.2, y0 + row_h / 2, verdict, fontsize=9.2, color=NAVY, weight=700, va="center")
        ax.text(62, y0 + row_h / 2, ev, fontsize=8.0, color=SLATE, va="center", linespacing=1.3)
    return save(fig, "11_hypothesis_scorecard.png")


# ============================================================================================
# 12 · Limits and next steps
# ============================================================================================
def fig_next_steps():
    fig, ax = canvas(8.8, 3.9, xmax=100)
    H = ax.get_ylim()[1]
    # limits card
    card(ax, 0, 0.5, 36, H - 1, fc=ICE, ec=ICE_2, r=1.6)
    ax.text(2.5, H - 4.2, "LIMITS", fontsize=8.2, color=SLATE, weight=700, va="center")
    lim = [("Few macro events", "140 release days → can only see\npremia above ≈ 5.4¢"),
           ("Fragile bad-state labels", "stock reaction to news is noisy\nand flips sign over time"),
           ("Rare far-tail outcomes", "BTC 2–3 sd tails happen in <1%\nof quotes"),
           ("Fees not modelled", "a 1–2¢ premium is fee-sized")]
    for j, (head, body) in enumerate(lim):
        y = H - 10.0 - j * 9.2
        ax.add_patch(Rectangle((2.5, y - 0.6), 0.7, 3.0, fc=AMBER, ec="none"))
        ax.text(4.5, y + 1.0, head, fontsize=8.8, color=NAVY, weight=700, va="center")
        ax.text(4.5, y - 3.2, body, fontsize=7.6, color=SLATE, va="center", linespacing=1.2)
    # next steps
    ax.text(40, H - 4.2, "NEXT STEPS", fontsize=8.2, color=SLATE, weight=700, va="center")
    steps = [
        ("Live test", "9 Dec FOMC · 10 Dec CPI", "score Kalshi prices out of sample", "this week"),
        ("Weather placebo", "temperature contracts", "a longshot benchmark with no risk", "data in hand"),
        ("Rates (H4)", "Kalshi vs 2y yield & SOFR", "Piazzesi–Swanson regression", "next"),
        ("ML calibration (H5)", "LightGBM, monotone in price", "validated release by release", "next"),
        ("Who earns it?", "maker vs taker trades", "+ Polymarket cross-check", "later"),
    ]
    ax.plot([42.2, 42.2], [H - 10.5 - 4 * 7.6, H - 10.5], color=BLUE_3, lw=2, zorder=1)
    for j, (head, sub, sub2, tag) in enumerate(steps):
        y = H - 10.5 - j * 7.6
        ax.add_patch(Circle((42.2, y), 1.2, fc=BLUE if j == 0 else WHITE, ec=BLUE, lw=1.6, zorder=3))
        ax.text(45.5, y + 1.3, head, fontsize=9.0, color=NAVY, weight=700, va="center")
        ax.text(45.5, y - 1.9, f"{sub}  ·  {sub2}", fontsize=7.8, color=SLATE, va="center")
        card(ax, 89, y - 1.6, 11, 3.6, fc=AMBER_L if j == 0 else ICE, ec=AMBER if j == 0 else ICE_2, r=1.6,
             lw=0.9, z=2)
        ax.text(94.5, y + 0.2, tag, fontsize=7.4, color=NAVY, ha="center", va="center", weight=600, zorder=3)
    return save(fig, "12_limits_next_steps.png")


# ============================================================================================
# DESIGN TEMPLATE SHEETS (white background: they are reference pages, not slide graphs)
# ============================================================================================
import textwrap  # noqa: E402


def sheet(h_in=5.4):
    fig, ax = canvas(9.6, h_in, xmax=100)
    fig.patch.set_facecolor(WHITE)
    return fig, ax, ax.get_ylim()[1]


def sheet_header(ax, H, n, title, sub):
    ax.text(3, H - 3.2, f"DESIGN TEMPLATE  ·  {n} / 4", fontsize=8, color=AMBER, weight=700, va="center")
    ax.text(3, H - 6.6, title, fontsize=17, color=NAVY, weight=700, va="center")
    ax.text(3, H - 9.7, sub, fontsize=8.3, color=SLATE, va="center")


def small_caps(ax, x, y, text, color=SLATE):
    ax.text(x, y, text.upper(), fontsize=7.2, color=color, weight=700, va="center")


def sheet_colors():
    fig, ax, H = sheet(6.4)
    sheet_header(ax, H, 1, "Colours and type",
                 "One navy/blue family, one warm accent. Colour always carries the same meaning across the deck.")
    tok = {name: (hexv, role) for _, name, hexv, role in ds.TOKENS}

    def swatch(x, y, w, h, name, big=False):
        hexv, role = tok[name]
        light = name in ("Ice", "Ice 2", "Amber wash", "Grid", "White", "Blue 3", "Axis")
        card(ax, x, y, w, h, fc=hexv, ec=AXIS if light else hexv, r=0.9, lw=0.8)
        if big:
            ax.text(x, y - 1.6, name, fontsize=9.5, color=NAVY, weight=700, va="center")
            ax.text(x + w, y - 1.6, hexv, fontsize=8.5, color=NAVY, va="center", ha="right")
            ax.text(x, y - 2.9, textwrap.fill(role, 30), fontsize=7, color=SLATE, va="top", linespacing=1.25)
        else:
            ax.text(x, y - 1.4, name, fontsize=7.6, color=NAVY, weight=700, va="center")
            ax.text(x, y - 3.0, hexv, fontsize=7, color=NAVY, va="center")
            ax.text(x, y - 4.2, textwrap.fill(role, 17), fontsize=6.1, color=SLATE, va="top", linespacing=1.2)

    x0, wtot = 3, 54
    small_caps(ax, x0, H - 13.2, "Core")
    for i, n in enumerate(["Navy", "Blue", "Amber"]):
        w = (wtot - 2 * 1.8) / 3
        swatch(x0 + i * (w + 1.8), H - 23.3, w, 8.6, n, big=True)
    for label, names, ytop in [("Supporting", ["Navy 2", "Blue 2", "Blue 3", "Ice", "Ice 2", "Amber wash"], H - 33.6),
                               ("Neutral", ["Slate", "Gray", "Axis", "Grid", "White"], H - 49.2)]:
        small_caps(ax, x0, ytop + 1.4, label)
        w = (wtot - 5 * 1.4) / 6
        for i, n in enumerate(names):
            swatch(x0 + i * (w + 1.4), ytop - 5.2, w, 4.4, n)

    # type scale (samples at 55% of their slide size)
    tx = 61
    small_caps(ax, tx, H - 13.2, "Type scale  ·  sizes for a 16:9 slide (13.33 × 7.5 in)")
    samples = [
        ("07  ·  FINDING 1  ·  MACRO", 14, 700, AMBER, "Kicker  ·  14 pt Bold, caps  ·  Amber"),
        ("Rare events, not bad times", 32, 600, NAVY, "Slide title  ·  32 pt Demi Bold  ·  Navy"),
        ("+1.7¢", 44, 700, NAVY, "Big number  ·  44 pt Bold  ·  Navy"),
        ("Body text: 18 pt, Navy", 18, 400, NAVY, "Body  ·  18 pt Regular  ·  Navy"),
        ("Captions and axis labels", 14, 400, SLATE, "Caption  ·  14 pt Regular  ·  Slate"),
        ("Source: Kalshi 2021–26 · 95% CI by day", 11, 400, SLATE, "Footnote  ·  11 pt Regular  ·  Slate"),
    ]
    y = H - 17.2
    for text, pt, wt, col, spec in samples:
        s = pt * 0.55
        ax.text(tx, y, text, fontsize=s, weight=wt, color=col, va="center")
        ax.text(tx, y - s * 0.105 - 1.5, spec, fontsize=6.3, color=SLATE, va="center")
        y -= s * 0.21 + 3.6
    ax.text(tx, y + 0.6, "Font: Avenir Next (Keynote)  ·  Nunito Sans (Google Slides)  ·  Segoe UI (PowerPoint)",
            fontsize=6.4, color=NAVY, weight=600, va="center")

    # colour meaning + proportions
    by = 7.4
    small_caps(ax, tx, by + 2.8, "What colour means in every graph")
    for i, (c, lab) in enumerate([(AMBER, "bad · crash · threshold"), (BLUE, "good · rally · Kalshi"),
                                  (GRAY, "benchmark · n.s.")]):
        ax.add_patch(Circle((tx + 0.9 + i * 12.4, by), 0.85, fc=c, ec="none"))
        ax.text(tx + 2.4 + i * 12.4, by, lab, fontsize=6.4, color=NAVY, va="center")
    small_caps(ax, tx, 2.6, "Mix")
    xs = tx + 5
    for frac, c, lab, tc in [(0.6, ICE, "White + Ice 60%", NAVY), (0.3, NAVY, "Navy + Blue 30%", WHITE),
                             (0.1, AMBER, "10%", WHITE)]:
        w = 31 * frac
        card(ax, xs, 1.6, w - 0.4, 2.0, fc=c, ec=ICE_2 if c == ICE else c, r=0.6, lw=0.6)
        ax.text(xs + 0.8, 2.6, lab, fontsize=6.2, color=tc, va="center", weight=600)
        xs += w
    return save(fig, "1_colours_and_type.png", DESIGN, transparent=False)


def sheet_boxes():
    fig, ax, H = sheet(6.5)
    sheet_header(ax, H, 2, "Boxes and components",
                 "Draft of every box used on the slides. Build them natively in the slide tool with these values.")
    cw, gap = 30.4, 2.4
    rows_top = [H - 12.8, H - 31.0, H - 49.2]
    ch = 15.0

    def cell(c, r, title, spec):
        x, top = 3 + c * (cw + gap), rows_top[r]
        small_caps(ax, x, top, title)
        ax.text(x, top - ch + 0.6, spec, fontsize=6.2, color=SLATE, va="center", linespacing=1.3)
        return x, top - 2.0

    # 1 content card (with bullets)
    x, t = cell(0, 0, "Content card", "Ice fill #EEF3FA · 1 pt Ice 2 border #DCE7F5\nradius 12 px · padding 24 px · "
                "Amber square bullets")
    card(ax, x, t - 8.6, cw, 8.6, r=1.0)
    ax.text(x + 1.8, t - 1.9, "Card title", fontsize=8.5, color=NAVY, weight=700, va="center")
    for j, line in enumerate(["first point, one line", "second point, one line"]):
        ax.add_patch(Rectangle((x + 1.9, t - 4.6 - j * 2.3 - 0.45), 0.9, 0.9, fc=AMBER, ec="none"))
        ax.text(x + 3.6, t - 4.6 - j * 2.3, line, fontsize=7.2, color=NAVY, va="center")
    # 2 emphasis card
    x, t = cell(1, 0, "Emphasis card", "White fill · 2 pt Blue border #1F5FBF\nat most 2 per slide (e.g. Build, Test)")
    card(ax, x, t - 8.6, cw, 8.6, fc=WHITE, ec=BLUE, r=1.0, lw=1.6)
    ax.add_patch(Circle((x + 3.0, t - 2.4), 1.5, fc=BLUE, ec="none", zorder=3))
    ax.text(x + 3.0, t - 2.4, "4", fontsize=7.5, color=WHITE, weight=700, ha="center", va="center", zorder=4)
    ax.text(x + 5.4, t - 2.4, "Build", fontsize=8.5, color=NAVY, weight=700, va="center")
    ax.text(x + 1.8, t - 5.4, "Macro panel: contract × horizon", fontsize=7, color=NAVY, weight=600, va="center")
    ax.text(x + 1.8, t - 7.1, "+ real-time bad-state labels", fontsize=7, color=SLATE, va="center")
    # 3 takeaway
    x, t = cell(2, 0, "Takeaway box", "Ice fill + 6 px Amber bar on the left\n18 pt Demi Bold Navy · one per slide, "
                "bottom or right")
    card(ax, x, t - 8.6, cw, 8.6, r=1.0)
    ax.add_patch(Rectangle((x, t - 7.6), 0.6, 6.6, fc=AMBER, ec="none", zorder=3))
    ax.text(x + 2.4, t - 4.3, "Read Kalshi macro prices\nas probabilities", fontsize=9, color=NAVY, weight=600,
            va="center", linespacing=1.3)
    # 4 KPI tile
    x, t = cell(0, 1, "KPI tile", "number 32 pt Bold Navy · caption 13 pt Slate\n6 × 32 px Amber bar above the number")
    card(ax, x, t - 8.6, cw, 8.6, r=1.0)
    ax.add_patch(Rectangle((x + 1.8, t - 1.8), 2.6, 0.55, fc=AMBER, ec="none"))
    ax.text(x + 1.8, t - 3.9, "1,626 / 1,626", fontsize=12, color=NAVY, weight=700, va="center")
    ax.text(x + 1.8, t - 6.5, "macro settlements reproduced\nfrom first-release data", fontsize=6.6, color=SLATE,
            va="center", linespacing=1.25)
    # 5 step card + arrow
    x, t = cell(1, 1, "Step card + connector", "numbered circle Navy (Blue to emphasise) · title 16 pt Bold\nbody 13 pt "
                "Slate · Blue 2 arrows between steps")
    w2 = cw - 5.5
    card(ax, x, t - 8.6, w2, 8.6, r=1.0)
    ax.add_patch(Circle((x + 3.0, t - 2.4), 1.5, fc=NAVY, ec="none", zorder=3))
    ax.text(x + 3.0, t - 2.4, "1", fontsize=7.5, color=WHITE, weight=700, ha="center", va="center", zorder=4)
    ax.text(x + 5.4, t - 2.4, "Fit the smile", fontsize=8.5, color=NAVY, weight=700, va="center")
    ax.text(x + 1.8, t - 6.0, "implied vol by strike from the\nDeribit trades of the last 2 hours", fontsize=6.6,
            color=SLATE, va="center", linespacing=1.25)
    arrow(ax, x + w2 + 0.6, t - 4.3, x + cw - 0.4, t - 4.3, color=BLUE_2, lw=1.5, ms=10)
    # 6 dark band
    x, t = cell(2, 1, "Dark band", "Navy fill · White 14 pt text · radius 12 px\nfor rules, checks and method notes")
    card(ax, x, t - 5.6, cw, 4.2, fc=NAVY, ec=NAVY, r=0.9)
    ax.text(x + cw / 2, t - 3.5, "Checks: correlation 0.998  ·  bias ≤ 0.56¢", fontsize=7.2, color=WHITE,
            ha="center", va="center")
    card(ax, x, t - 9.6, cw, 3.0, fc=NAVY_2, ec=NAVY_2, r=0.9)
    ax.text(x + 1.6, t - 8.1, "Navy 2 variant: diagram bars", fontsize=6.8, color=WHITE, va="center")
    # 7 chips
    x, t = cell(0, 2, "Chips / tags", "pill shape · 12 pt Demi Bold\nneutral · highlight (one per slide) · dark")
    for k, (lab, fc, ec, tc) in enumerate([("next", ICE, ICE_2, NAVY), ("this week", AMBER_L, AMBER, NAVY),
                                           ("6h horizon", NAVY, NAVY, WHITE)]):
        cx = x + k * 10.2
        card(ax, cx, t - 5.4, 9.2, 3.2, fc=fc, ec=ec, r=1.6, lw=0.9)
        ax.text(cx + 4.6, t - 3.8, lab, fontsize=7.2, color=tc, ha="center", va="center", weight=600)
    # 8 verdict icons
    x, t = cell(1, 2, "Verdict icons", "always icon + label, never colour alone\nGray ✕ · Amber – · Blue ✓")
    for k, (kind, lab) in enumerate([("no", "Not detected"), ("partly", "Longshot, not risk"),
                                     ("yes", "Yes, except far tails")]):
        icon(ax, x + 1.6, t - 2.2 - k * 3.0, kind, r=1.15)
        ax.text(x + 3.6, t - 2.2 - k * 3.0, lab, fontsize=7.6, color=NAVY, weight=700, va="center")
    # 9 table rows
    x, t = cell(2, 2, "Table", "Navy header, White 12 pt · zebra rows Ice / White\nAmber marker = decisive row")
    ax.add_patch(FancyBboxPatch((x, t - 2.9), cw, 2.9, boxstyle="round,pad=0,rounding_size=0.6", fc=NAVY, ec="none"))
    ax.text(x + 1.5, t - 1.45, "Test", fontsize=6.8, color=WHITE, weight=600, va="center")
    ax.text(x + 17, t - 1.45, "Prediction", fontsize=6.8, color=WHITE, weight=600, va="center")
    for k in range(2):
        yy = t - 2.9 - (k + 1) * 3.0
        ax.add_patch(Rectangle((x, yy), cw, 3.0, fc=ICE if k == 0 else WHITE, ec="none"))
        if k == 1:
            ax.add_patch(Rectangle((x, yy), 0.5, 3.0, fc=AMBER, ec="none"))
        ax.text(x + 1.5, yy + 1.5, ["Cheap bad-state", "Same price, good state"][k], fontsize=6.6, color=NAVY,
                va="center")
        card(ax, x + 16.5, yy + 0.5, 12.5, 2.0, fc=ICE_2 if k == 0 else AMBER_L, ec=ICE_2 if k == 0 else AMBER,
             r=0.8, lw=0.7, z=2)
        ax.text(x + 22.75, yy + 1.5, ["Overpriced", "Fair or under"][k], fontsize=6.4, color=NAVY, ha="center",
                va="center", weight=600, zorder=3)
    return save(fig, "2_boxes_and_components.png", DESIGN, transparent=False)


def sheet_layout():
    fig, ax, H = sheet(6.55)
    sheet_header(ax, H, 3, "Layout grid",
                 "Three slide layouts cover the whole deck. Proportions are for 1920 × 1080 px (16:9).")
    W0 = 44.0
    sc = W0 / 1920

    def frame(x0, ytop, dark, title):
        h = 1080 * sc
        small_caps(ax, x0, ytop + 1.3, title)
        ax.add_patch(Rectangle((x0, ytop - h), W0, h, fc=NAVY if dark else WHITE, ec=AXIS, lw=0.8))
        if not dark:
            ax.add_patch(Rectangle((x0, ytop - 10 * sc), W0, 10 * sc, fc=NAVY, ec="none"))
        return h

    def zone(x0, ytop, px, py, pw, ph, label, dark=False, fc=None, tc=None):
        fc = fc or ("#163A6B" if dark else ICE)
        tc = tc or (BLUE_3 if dark else NAVY_2)
        X, Y = x0 + px * sc, ytop - (py + ph) * sc
        ax.add_patch(FancyBboxPatch((X, Y), pw * sc, ph * sc, boxstyle="round,pad=0,rounding_size=0.4",
                                    fc=fc, ec=ICE_2 if not dark else "#24497F", lw=0.6))
        ax.text(X + 0.6, Y + ph * sc / 2, label, fontsize=5.6, color=tc, va="center", weight=600, linespacing=1.2)

    def chrome(x0, ytop):
        zone(x0, ytop, 80, 40, 520, 40, "KICKER  ·  amber caps", fc=AMBER_L, tc=NAVY)
        zone(x0, ytop, 80, 92, 1400, 58, "ACTION TITLE  ·  the finding in one sentence")
        ax.plot([x0 + 80 * sc, x0 + 1840 * sc], [ytop - 1022 * sc] * 2, color=AXIS, lw=0.6)
        ax.text(x0 + 80 * sc, ytop - 1050 * sc, "footer: project · course", fontsize=4.8, color=SLATE, va="center")
        ax.text(x0 + 1840 * sc, ytop - 1050 * sc, "n / 12", fontsize=4.8, color=SLATE, va="center", ha="right")

    # A: title slide
    xa, ya = 3, H - 13.5
    frame(xa, ya, True, "A · Title slide (navy)")
    zone(xa, ya, 120, 230, 520, 36, "KICKER  ·  course", dark=True)
    zone(xa, ya, 120, 300, 820, 190, "TITLE  ·  the question\n50 pt Bold White", dark=True)
    zone(xa, ya, 120, 520, 820, 50, "subtitle  ·  Blue 3", dark=True)
    zone(xa, ya, 1000, 330, 840, 470, "HOOK GRAPHIC\n01_hook_contract_on_navy.png", dark=True)
    zone(xa, ya, 120, 905, 820, 80, "names  ·  university  ·  date", dark=True)
    # B: visual + side text
    xb, yb = 53, H - 13.5
    frame(xb, yb, False, "B · Graph + side text (most slides)")
    chrome(xb, yb)
    zone(xb, yb, 80, 180, 1280, 780, "GRAPH  ·  transparent PNG\nfrom assets/graphs\n(~2/3 of the width)")
    zone(xb, yb, 1420, 180, 420, 470, "3 BULLETS MAX\n18 pt Navy\nAmber square markers")
    zone(xb, yb, 1420, 720, 420, 160, "TAKEAWAY BOX", fc=WHITE)
    ax.add_patch(Rectangle((xb + 1420 * sc, yb - 880 * sc), 8 * sc, 160 * sc, fc=AMBER, ec="none"))
    # C: full-width visual
    xc, yc = 3, H - 41.5
    frame(xc, yc, False, "C · Full-width graph or diagram")
    chrome(xc, yc)
    zone(xc, yc, 80, 180, 1760, 640, "FULL-WIDTH GRAPH / DIAGRAM  ·  pipeline, data, scorecard, next steps")
    zone(xc, yc, 80, 860, 1760, 100, "TAKEAWAY BAR  (optional)", fc=WHITE)
    ax.add_patch(Rectangle((xc + 80 * sc, yc - 960 * sc), 8 * sc, 100 * sc, fc=AMBER, ec="none"))
    # rules
    rx, ry = 53, H - 40.2
    small_caps(ax, rx, ry, "Rules")
    rules = ["Margins 80 px left and right; content starts 180 px from the top",
             "Content slides: White background, 10 px Navy bar on top, footer rule at 1022 px",
             "Title = the finding, not the topic (\"No detectable premium\", not \"Results\")",
             "One graph + at most 3 bullets + one takeaway box per slide",
             "Graphs are transparent with navy text: place them on White or Ice, never on Navy",
             "Slide number bottom right (n / 12); sources go in the graph's footnote",
             "Amber is rare: one highlight per slide (takeaway bar, key chip or threshold)"]
    for k, r in enumerate(rules):
        yy = ry - 3.0 - k * 2.75
        ax.add_patch(Rectangle((rx, yy - 0.42), 0.84, 0.84, fc=AMBER, ec="none"))
        ax.text(rx + 2.0, yy, r, fontsize=6.6, color=NAVY, va="center")
    return save(fig, "3_layout_grid.png", DESIGN, transparent=False)


def sheet_charts():
    fig = plt.figure(figsize=(9.6, 5.6))
    fig.patch.set_facecolor(WHITE)
    ax0 = fig.add_axes([0, 0, 1, 1])
    ax0.set_xlim(0, 100)
    ax0.set_ylim(0, 100 * 5.6 / 9.6)
    ax0.axis("off")
    H = ax0.get_ylim()[1]
    sheet_header(ax0, H, 4, "Graph style",
                 "Every graph is exported with a transparent background and follows these rules.")
    # three mini examples
    a1 = fig.add_axes([0.06, 0.40, 0.25, 0.32])
    a2 = fig.add_axes([0.385, 0.40, 0.25, 0.32])
    a3 = fig.add_axes([0.71, 0.40, 0.25, 0.32])
    for a, t in [(a1, "Estimate + 95% CI, threshold"), (a2, "Two series: Amber vs Blue"),
                 (a3, "Noise band, values on the marks")]:
        a.set_title(t, fontsize=8.5)
    # 1
    a1.axvspan(5.4, 9, color=AMBER_L, lw=0)
    a1.axvline(0, color=AXIS, lw=1)
    a1.axvline(5.4, color=AMBER, lw=1.2, ls=(0, (4, 3)))
    for y, (e, lo, hi) in zip([1, 0], [NUMBERS["macro_main"], NUMBERS["macro_fomc"]]):
        a1.plot([lo, hi], [y, y], color=BLUE, lw=2, solid_capstyle="round")
        a1.scatter([e], [y], s=45, color=BLUE, edgecolor=WHITE, lw=1.6, zorder=3)
    a1.set_yticks([1, 0], ["All macro", "FOMC"], color=NAVY, fontsize=7.5)
    a1.set_xlim(-3, 9)
    a1.set_ylim(-0.6, 1.6)
    a1.set_xticks([0, 4, 8], ["0", "+4¢", "+8¢"])
    a1.tick_params(labelsize=7)
    a1.grid(True, axis="x")
    a1.set_axisbelow(True)
    # 2
    for gi, (cr, ra) in enumerate([(NUMBERS["k_crash"], NUMBERS["k_rally"]), (NUMBERS["d_crash"], NUMBERS["d_rally"])]):
        for dx, val, col, lab in [(-0.15, cr, AMBER, "crash"), (0.15, ra, BLUE, "rally")]:
            e, lo, hi = ci(val)
            a2.plot([gi + dx] * 2, [lo, hi], color=col, lw=2, solid_capstyle="round")
            a2.scatter([gi + dx], [e], s=45, color=col, edgecolor=WHITE, lw=1.6, zorder=3,
                       label=lab if gi == 0 else None)
    a2.axhline(0, color=AXIS, lw=1)
    a2.set_xticks([0, 1], ["Kalshi", "Deribit"], color=NAVY, fontsize=7.5)
    a2.set_yticks([0, 2, 4], ["0", "+2¢", "+4¢"])
    a2.set_ylim(-0.3, 4.8)
    a2.set_xlim(-0.5, 1.5)
    a2.tick_params(labelsize=7)
    a2.grid(True, axis="y")
    a2.set_axisbelow(True)
    a2.legend(loc="upper right", fontsize=7, handletextpad=0.2)
    # 3
    a3.axhspan(0, NUMBERS["bound"], color=GRID, lw=0)
    a3.text(0.5, 0.28, "method error", fontsize=6.5, color=SLATE, ha="center", va="center")
    a3.axhline(0, color=AXIS, lw=1)
    for gi, (cr, ra) in enumerate(NUMBERS["gap"].values()):
        for dx, val, col in [(-0.13, cr, AMBER), (0.13, ra, BLUE)]:
            a3.plot([gi + dx] * 2, [0, val], color=col, lw=2, solid_capstyle="round")
            a3.scatter([gi + dx], [val], s=45, color=col, edgecolor=WHITE, lw=1.6, zorder=3)
            a3.text(gi + dx, val + 0.1, sgn(val, 2), fontsize=6.6, color=NAVY, ha="center", weight=600)
    a3.set_xticks([0, 1], ["1–2 sd", "2–3 sd"], color=NAVY, fontsize=7.5)
    a3.set_yticks([0, 1, 2], ["0", "+1¢", "+2¢"])
    a3.set_ylim(-0.3, 2.1)
    a3.set_xlim(-0.5, 1.5)
    a3.tick_params(labelsize=7)
    a3.grid(True, axis="y")
    a3.set_axisbelow(True)
    # rules
    rules = [
        ("Background", "transparent PNG, 200 dpi; place on White or Ice"),
        ("Marks", "lines 2 pt with round ends; dots 8 px with a 2 px white ring"),
        ("Intervals", "95% CI as a plain 2 pt line, no caps; method in the footnote"),
        ("Colour", "Amber = bad / crash, Blue = good / rally, Gray = benchmark"),
        ("Thresholds", "dashed Amber line + Amber wash for the zone beyond it"),
        ("Noise", "light gray band = 'within the error of the method'"),
        ("Axes", "one y-axis; no top or right spine; hairline gridlines on one axis"),
        ("Labels", "units in the axis label (¢ per $1); true minus sign (−)"),
        ("Values", "label the estimate next to its mark, not every point"),
        ("Legend", "only with 2+ series, top-left or top-right inside the plot"),
        ("Footnote", "source · sample · method, 8 pt Slate, under the graph"),
        ("Titles", "short panel title in the graph; the slide title carries the finding"),
    ]
    for k, (head, body) in enumerate(rules):
        col, row = divmod(k, 6)
        x = 3 + col * 49
        y = 19.0 - row * 3.0
        ax0.add_patch(Rectangle((x, y - 0.42), 0.84, 0.84, fc=AMBER, ec="none"))
        ax0.text(x + 2.0, y, head, fontsize=7, color=NAVY, weight=700, va="center")
        ax0.text(x + 10.5, y, body, fontsize=6.9, color=NAVY, va="center")
    return save(fig, "4_graph_style.png", DESIGN, transparent=False)


if __name__ == "__main__":
    fig_title_tails()
    fig_title_tails(on_navy=False)
    fig_hook()
    fig_hook(on_navy=True)
    fig_theory()
    fig_predictions()
    fig_pipeline()
    fig_data_universe()
    fig_quality_tiles()
    fig_exploration()
    fig_macro_premium()
    fig_btc_method()
    fig_smile()
    fig_btc_tails()
    fig_btc_gap()
    fig_btc_gap_wide()
    fig_fear_spread()
    fig_scorecard()
    fig_next_steps()
    sheet_colors()
    sheet_boxes()
    sheet_layout()
    sheet_charts()
