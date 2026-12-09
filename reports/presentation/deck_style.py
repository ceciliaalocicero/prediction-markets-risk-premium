"""
Design tokens for the final presentation + redraws of the three notebook figures in the deck style.

Used two ways:
1. by build_assets.py (all slide graphs and the design-template sheets);
2. from notebooks/p1_data_cleaning.ipynb, to redraw the three figures that need the full Drive data,
   with a transparent background, in the deck palette. Add ONE line right after each cell below
   (the notebook reuses `days`, `ev` and `START` later, so the line must sit right after its cell):

       import sys; sys.path.insert(0, str(ROOT / "reports" / "presentation")); import deck_style as ds

       # after the release-calendar cell (section 4):
       ds.calendar(ev, off, START, END, SHUTDOWN, ROWS, LABELS)
       # after 5b.3a (pooled beta over time):
       ds.bad_state_beta(days)
       # after 6a (calibration table):
       ds.calibration(table)

   Each writes a transparent PNG to reports/presentation/assets/graphs/.

Palette (validated with the dataviz six checks: blue vs amber CVD dE 27.7, normal-vision dE 34.8,
both >= 3:1 contrast on white). Colour meaning is fixed across the deck:
   AMBER = bad state / crash / threshold     BLUE = good state / rally / Kalshi     GRAY = benchmark / n.s.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
GRAPHS = HERE / "assets" / "graphs"

# ---- colour tokens ---------------------------------------------------------------------------
NAVY = "#0B1F3A"      # titles, body text, title-slide background
NAVY_2 = "#163A6B"    # secondary dark: diagram bars, dark headers
BLUE = "#1F5FBF"      # primary data colour; good state, rally, Kalshi
BLUE_2 = "#4A86D9"    # arrows, secondary marks
BLUE_3 = "#A9C6EE"    # light accents on navy, connector lines
ICE = "#EEF3FA"       # card / panel fill
ICE_2 = "#DCE7F5"     # card border
AMBER = "#D9772B"     # accent: bad state, crash, thresholds, "look here"
AMBER_L = "#FBEBDD"   # amber wash: highlighted chips, threshold zones
SLATE = "#5B6B82"     # secondary text, captions, axis labels
GRAY = "#8A97AB"      # de-emphasised data, benchmarks
GRID = "#E6EBF2"      # gridlines, footer rule
AXIS = "#B8C2D0"      # axes, baselines, dividers
WHITE = "#FFFFFF"     # content-slide background

TOKENS = [  # (group, name, hex, role) - drawn on the design sheet and listed in PRESENTATION.md
    ("Core", "Navy", NAVY, "titles, body text, title-slide background"),
    ("Core", "Blue", BLUE, "main data colour · good state · rally · Kalshi"),
    ("Core", "Amber", AMBER, "the accent · bad state · crash · thresholds"),
    ("Supporting", "Navy 2", NAVY_2, "dark headers, diagram bars"),
    ("Supporting", "Blue 2", BLUE_2, "arrows, secondary marks"),
    ("Supporting", "Blue 3", BLUE_3, "light text and lines on navy"),
    ("Supporting", "Ice", ICE, "card and panel fill"),
    ("Supporting", "Ice 2", ICE_2, "card border"),
    ("Supporting", "Amber wash", AMBER_L, "highlighted chip, threshold zone"),
    ("Neutral", "Slate", SLATE, "secondary text, captions, axis labels"),
    ("Neutral", "Gray", GRAY, "benchmarks, non-significant data"),
    ("Neutral", "Axis", AXIS, "axes, baselines, dividers"),
    ("Neutral", "Grid", GRID, "gridlines, footer rule"),
    ("Neutral", "White", WHITE, "content-slide background"),
]

FONT = ["Avenir Next", "Helvetica Neue", "Arial", "DejaVu Sans"]


def apply():
    """Matplotlib defaults for every deck graph."""
    plt.rcParams.update({
        "font.family": FONT,
        "font.size": 10,
        "text.color": NAVY,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": SLATE,
        "axes.linewidth": 0.8,
        "axes.titlesize": 10.5,
        "axes.titleweight": 600,
        "axes.titlecolor": NAVY,
        "axes.titlelocation": "left",
        "axes.titlepad": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.facecolor": "none",
        "figure.facecolor": "none",
        "xtick.color": SLATE,
        "ytick.color": SLATE,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "xtick.major.pad": 6,
        "ytick.major.pad": 6,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "legend.frameon": False,
        "legend.fontsize": 8.5,
        "savefig.dpi": 200,
    })


def save(fig, name, folder=GRAPHS, transparent=True):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    fig.savefig(path, transparent=transparent, bbox_inches="tight", pad_inches=0.1,
                facecolor="none" if transparent else WHITE)
    plt.close(fig)
    print("wrote", path)
    return path


def sgn(x, nd=1, unit=""):
    """Signed number with a true minus sign: +1.7 / −0.4."""
    return f"{x:+.{nd}f}".replace("-", "−") + unit


def footnote(fig, text, y=0.0):
    fig.text(0.01, y, text, fontsize=7.6, color=SLATE, ha="left", va="top")


# ---- the three notebook figures, redrawn (need the full data: run from the notebook) ---------------
def calibration(table, folder=GRAPHS):
    """6a: `table` = the calibration table of cell 6a (buckets + an 'ALL' row)."""
    apply()
    t = table.drop("ALL")
    a = table.loc["ALL"]
    fig, ax = plt.subplots(figsize=(4.6, 4.3))
    ax.plot([0, 1], [0, 1], color=GRAY, lw=1.2, ls=(0, (4, 3)), label="fair: frequency = price")
    for x, y, se in zip(t.mean_price, t.frequency, t.se_c / 100):
        ax.plot([x, x], [y - 1.96 * se, y + 1.96 * se], color=BLUE, lw=2, solid_capstyle="round", zorder=2)
    ax.scatter(t.mean_price, t.frequency, s=55, color=BLUE, edgecolor=WHITE, lw=1.6, zorder=3,
               label="Kalshi, 1 day before (95% CI)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0¢", "25¢", "50¢", "75¢", "$1"])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.grid(True)
    ax.set_axisbelow(True)
    ax.set_xlabel("average price of the YES")
    ax.set_ylabel("share of YES contracts that paid")
    ax.set_title("Prices sit on the diagonal")
    ax.legend(loc="upper left")
    ax.text(0.98, 0.04, f"all buckets: {sgn(a.premium_c)}¢  (t = {a.t:.2f})", fontsize=8.5, color=NAVY,
            ha="right", weight=600, transform=ax.transAxes)
    fig.subplots_adjust(bottom=0.2)
    footnote(fig, f"{int(a.contracts):,} contracts, {int(a.release_days)} release days; "
                  "errors clustered by release day.", y=0.035)
    return save(fig, "06a_macro_calibration.png", folder)


def bad_state_beta(days, folder=GRAPHS):
    """5b.3a: `days` = one row per release day with beta_pool and z_last_cpi_yoy."""
    apply()
    d = days.dropna(subset=["z_last_cpi_yoy"])
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.6, 4.3), sharex=True, gridspec_kw=dict(height_ratios=[1.3, 1]))
    beta = d.beta_pool * 1e4
    lo = min(beta.min() * 1.1, -20)
    a.axhspan(lo, 0, color=AMBER_L, lw=0, zorder=0)
    a.text(0.995, 0.06, "below 0: hawkish news hurts stocks → it is the bad state", fontsize=7.8, color=NAVY,
           ha="right", transform=a.transAxes)
    a.axhline(0, color=AXIS, lw=1.1)
    a.plot(d.release_day, beta, color=BLUE, lw=2, solid_joinstyle="round")
    a.set_ylim(lo, max(beta.max() * 1.3, 30))
    a.set_ylabel("S&P reaction (bp)\nto +1 sd hawkish news")
    a.grid(True, axis="y")
    a.set_axisbelow(True)
    a.set_title("Real-time bad-state beta: known before each release")
    b.axhspan(3.1, 3.6, color=AMBER_L, lw=0, zorder=0)
    b.text(d.release_day.max(), 3.35, "3.1–3.6%: where hawkish news stops hurting stocks ", fontsize=7.2,
           color=SLATE, ha="right", va="center")
    b.plot(d.release_day, d.z_last_cpi_yoy, color=GRAY, lw=2)
    b.set_ylabel("last CPI y/y (%)")
    b.grid(True, axis="y")
    b.set_axisbelow(True)
    fig.tight_layout(h_pad=1.2)
    return save(fig, "06b_bad_state_beta.png", folder)


def calendar(ev, off, start, end, shutdown, rows, labels, folder=GRAPHS):
    """Section 4: Kalshi events vs the official release calendar (objects of that cell)."""
    from matplotlib.lines import Line2D
    import matplotlib.dates as mdates
    apply()
    fig, ax = plt.subplots(figsize=(9.6, 4.0))
    ax.axvspan(*shutdown, color=GRID, zorder=0, lw=0)
    ax.text(shutdown[0] + (shutdown[1] - shutdown[0]) / 2, len(rows) - 0.3, "2025 shutdown", ha="center",
            va="bottom", fontsize=7.5, color=SLATE)
    for i, s in enumerate(rows):
        y = len(rows) - 1 - i
        dd = off[s][(off[s] >= start) & (off[s] <= end)]
        ax.vlines(dd, y - 0.3, y + 0.3, color=AXIS, lw=0.9, zorder=1)
        e = ev[ev.series.eq(s)]
        normal = e[~e.delayed & ~e.after & ~e.not_pub]
        ax.scatter(normal.release, [y] * len(normal), s=16, color=BLUE, zorder=3, lw=0)
        dl = e[e.delayed & ~e.not_pub]
        ax.hlines([y] * len(dl), dl.close, dl.release, color=AMBER, lw=2, zorder=2)
        ax.scatter(dl.release, [y] * len(dl), s=30, marker="v", color=AMBER, zorder=4, lw=0)
        af = e[e.after]
        ax.scatter(af.release, [y] * len(af), s=34, marker="D", facecolor=WHITE, edgecolor=NAVY, lw=1.3, zorder=4)
        npb = e[e.not_pub]
        ax.scatter(npb.close, [y] * len(npb), s=46, marker="X", color=AMBER, edgecolor=NAVY, lw=0.6, zorder=5)
    ax.set_yticks(range(len(rows)), [labels[s] for s in rows[::-1]], fontsize=8.5, color=NAVY)
    ax.set_xlim(start, end)
    ax.set_ylim(-0.7, len(rows) - 0.05)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("Kalshi's close time is not the release time: we rebuilt every one")
    handles = [Line2D([0], [0], color=AXIS, lw=1, label="official release (BLS / BEA / FOMC)"),
               Line2D([0], [0], marker="o", ls="", color=BLUE, label="Kalshi event"),
               Line2D([0], [0], marker="v", color=AMBER, lw=2, label="closed > 2 days early"),
               Line2D([0], [0], marker="D", ls="", mfc=WHITE, mec=NAVY, label="traded after the release"),
               Line2D([0], [0], marker="X", ls="", color=AMBER, mec=NAVY, label="never published (Oct 2025 CPI)")]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=5, fontsize=7.6,
              handletextpad=0.4, columnspacing=1.2)
    fig.tight_layout()
    return save(fig, "05c_release_calendar.png", folder)
