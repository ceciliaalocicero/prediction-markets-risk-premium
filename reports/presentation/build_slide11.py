"""
Build slide11_kalshi_vs_options.pptx: slide 11 (Kalshi vs options) as ONE editable slide.

Layout: text box across the top, the two charts below it at 2/3 of the slide width, right third for the
evidence panel and the takeaway. Every element is a separate PowerPoint object; each chart is grouped with
its overlays (method-error band, labels), so it moves as one piece (double-click to edit inside the group).
Charts are native: right-click > Edit Data.

Run from the repo root:
    uv run --with python-pptx python reports/presentation/build_slide11.py
"""

import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from lxml import etree
from pptx.oxml.ns import qn
from pptx.util import Pt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_pptx import (NS_A, clr_xml, AMBER, AXIS, BLUE, FOOTER, GRAY, GRID, H, I, ICE, ICE_2, NAVY, SLATE, W,  # noqa: E402
                        PlotMap, box, chart_base, drop_thumbnail, hline, manual_layout, point_label, series_fill,
                        series_line, set_theme, setc, shape_text, style_axis, text)
from build_assets import NUMBERS  # noqa: E402

OUT = HERE / "slide11_kalshi_vs_options.pptx"
AMBER_FADED, BLUE_FADED = "#EDBB92", "#A9C6EE"   # near-price bars: inside the method's error
CENT_FMT = '+0.0"¢";"−"0.0"¢";0'

M = 0.55                 # outer margin
GRAPH_R = 9.15           # charts end at 2/3 of the slide width
COL_X = 9.5              # right third
COL_W = W - M - COL_X


def gradient_fill(s):
    """Amber -> ice, left to right: the deck's takeaway box."""
    spPr = s._element.spPr
    for tag in ("a:solidFill", "a:noFill", "a:gradFill"):
        for el in spPr.findall(qn(tag)):
            spPr.remove(el)
    grad = etree.fromstring(
        f'<a:gradFill xmlns:a="{NS_A}" rotWithShape="1"><a:gsLst>'
        f'<a:gs pos="0">{clr_xml(AMBER)}</a:gs><a:gs pos="100000">{clr_xml(ICE)}</a:gs>'
        f'</a:gsLst><a:lin ang="0" scaled="0"/></a:gradFill>')
    spPr.find(qn("a:prstGeom")).addnext(grad)


def no_invert(point):
    """Keep a negative bar's own colour (PowerPoint otherwise draws it white)."""
    dpt = point._ser.get_or_add_dPt_for_point(point._idx)
    if dpt.find(qn("c:invertIfNegative")) is None:
        dpt.find(qn("c:idx")).addnext(etree.Element(qn("c:invertIfNegative"), val="0"))


def legend_squares(shapes, x, y, items, size=12):
    cx = x
    for col, lab in items:
        box(shapes, cx, y + 0.06, 0.15, 0.15, fill=col, line=None, kind="rect")
        w = 0.105 * len(lab) * size / 12 + 0.1
        text(shapes, cx + 0.22, y, w, 0.28, lab, size=size, color=NAVY)
        cx += 0.22 + w + 0.25


def left_chart(slide):
    g = slide.shapes.add_group_shape()
    g.name = "Chart: gap by distance (group)"
    sh = g.shapes
    fx, fy, fw, fh = M, 3.2, 5.05, 3.3
    lay = (0.15, 0.1, 0.83, 0.72)
    yr = (-0.5, 2.1)
    m = PlotMap(fx, fy, fw, fh, *lay, (0, 1), yr)
    bound = NUMBERS["bound"]

    text(sh, fx, 2.85, fw, 0.32, "Kalshi charges more only in the far tail", size=14, bold=True,
         name="Panel title left")
    band = box(sh, m.x(0), m.y(bound), m.x(1) - m.x(0), m.y(0) - m.y(bound), fill=GRID, line=None, kind="rect",
               name="Method error band")
    band.shadow.inherit = False
    cd = CategoryChartData()
    cd.categories = ["1–2 std. dev.", "2–3 std. dev. (far tail)"]
    cd.add_series("crash tail", [v[0] for v in NUMBERS["gap"].values()])
    cd.add_series("rally tail", [v[1] for v in NUMBERS["gap"].values()])
    gf = sh.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, I(fx), I(fy), I(fw), I(fh), cd)
    gf.name = "Chart left (Edit Data)"
    ch = gf.chart
    chart_base(ch, size=12)
    for k, (ser, col, faded) in enumerate(zip(ch.series, (AMBER, BLUE), (AMBER_FADED, BLUE_FADED))):
        series_fill(ser, col)
        for i, v in enumerate(NUMBERS["gap"].values()):
            pt = ser.points[i]
            if i == 0:
                pt.format.fill.solid()
                setc(pt.format.fill.fore_color, faded)
                no_invert(pt)
            pos = XL_LABEL_POSITION.OUTSIDE_END if v[k] >= 0 else XL_LABEL_POSITION.INSIDE_BASE
            point_label(pt, f"{'+' if v[k] >= 0 else '−'}{abs(v[k]):.2f}¢", pos, size=12,
                        color=NAVY if i == 1 else SLATE)
    ch.plots[0].gap_width = 90
    ch.plots[0].overlap = -10
    style_axis(ch.value_axis, grid=True, labels=False, mn=yr[0], mx=yr[1], major=0.5)
    style_axis(ch.category_axis, size=12, color=NAVY, low=True)
    manual_layout(ch, *lay)
    legend_squares(sh, m.x(0), fy + 0.0, [(AMBER, "crash tail"), (BLUE, "rally tail"),
                                          ("#D5DCE6", "method's error (≤ 0.56¢)")], size=11)


def right_chart(slide):
    g = slide.shapes.add_group_shape()
    g.name = "Chart: gap by year (group)"
    sh = g.shapes
    fx, fy, fw, fh = 5.85, 3.2, GRAPH_R - 5.85, 3.3
    lay = (0.2, 0.1, 0.62, 0.72)
    yr = (0, 1.6)
    m = PlotMap(fx, fy, fw, fh, *lay, (0, 1), yr)
    bound = NUMBERS["bound"]
    c24, r24 = NUMBERS["gap_2024"]
    c26, r26 = NUMBERS["gap_2026"]

    text(sh, fx, 2.85, fw, 0.32, "…and less as spreads fell", size=14, bold=True, name="Panel title right")
    box(sh, m.x(0), m.y(bound), m.x(1) - m.x(0), m.y(0) - m.y(bound), fill=GRID, line=None, kind="rect",
        name="Method error band")
    cd = CategoryChartData()
    cd.categories = ["2024", "2026*"]
    cd.add_series("crash", [c24, c26])
    cd.add_series("rally", [r24, r26])
    cd.add_series("method error", [bound, bound])
    gf = sh.add_chart(XL_CHART_TYPE.LINE_MARKERS, I(fx), I(fy), I(fw), I(fh), cd)
    gf.name = "Chart right (Edit Data)"
    ch = gf.chart
    chart_base(ch, size=12)
    sc, sr, sb = ch.series
    for ser, col, lab, (v0, v1) in ((sc, AMBER, "crash", (c24, c26)), (sr, BLUE, "rally", (r24, r26))):
        series_line(ser, col, marker=True, msize=10)
        ser.smooth = False
        point_label(ser.points[0], f"{v0:.2f}¢", XL_LABEL_POSITION.LEFT, size=12)
        point_label(ser.points[1], f"{v1:.2f}¢ {lab}", XL_LABEL_POSITION.RIGHT, size=12, color=col)
    series_line(sb, GRAY, width=1.25, dash=MSO_LINE_DASH_STYLE.DASH)
    sb.smooth = False
    style_axis(ch.value_axis, grid=True, labels=False, mn=yr[0], mx=yr[1], major=0.5)
    style_axis(ch.category_axis, size=12, color=NAVY)
    manual_layout(ch, *lay)
    text(sh, m.x(0) + 0.06, m.y(0) - 0.32, 1.6, 0.28, "method's error (≤ 0.56¢)", size=10, color=SLATE,
         name="Band label")


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = I(W), I(H)
    set_theme(prs)
    prs.core_properties.title = "Slide 11: Kalshi vs options"
    s = prs.slides.add_slide(prs.slide_layouts[6])   # blank
    sh = s.shapes

    # header
    text(sh, M, 0.35, 8, 0.3, "05 | BITCOIN RESULTS", size=14, bold=True, color=AMBER, name="Kicker")
    text(sh, M, 0.62, W - 2 * M, 0.6, "Kalshi charges extra for rare moves, and less every year", size=32,
         bold=True, name="Title")
    text(sh, M, 1.27, W - 2 * M, 0.4, "Same Bitcoin event, same time: Kalshi's price vs the option market's "
         "probability", size=18, italic=True, color=SLATE, name="Subheader")

    # text box across the top, one point over each chart
    pts = [(M, 5.05, "Only the far tail is dearer. ",
            "At 2–3 std. dev., Kalshi is 1.3–1.6¢ above options, over twice the method's error. Near the "
            "price, no reliable gap."),
           (5.85, GRAPH_R - 5.85, "And the gap is fading. ",
            "Down about 0.45¢ since 2024, as the spread fell from 4¢ to 1¢.")]
    for x, w, lead, body in pts:
        box(sh, x, 1.88, 0.11, 0.11, fill=AMBER, line=None, kind="rect", name="Bullet")
        text(sh, x + 0.22, 1.8, w - 0.22, 1.0, [[(lead, {"bold": True}), (body, {})]], size=14,
             name="Point over chart")

    left_chart(s)
    right_chart(s)

    # right third: evidence panel + takeaway
    p = box(sh, COL_X, 1.85, COL_W, 2.75, fill=ICE, line=ICE_2, radius=0.12, name="Evidence panel")
    shape_text(p, [[("WHY WE TRUST THE GAP", {"size": 12, "bold": True, "color": SLATE})],
                   [("0.998", {"size": 24, "bold": True})],
                   [("correlation with options", {"size": 12, "color": SLATE})],
                   [("≤ 0.56¢", {"size": 24, "bold": True})],
                   [("largest error of our method", {"size": 12, "color": SLATE})],
                   [("Holds at 1h and 12h and in every volatility regime",
                     {"size": 12, "color": NAVY})]],
               anchor="t", inset=(0.22, 0.18, 0.2, 0.12))
    for k, para in enumerate(p.text_frame.paragraphs):
        if k in (1, 3, 5):
            para.space_before = Pt(8)
    t = box(sh, COL_X, 4.85, COL_W, 1.6, fill=ICE, line=None, kind="rect", name="Takeaway box")
    gradient_fill(t)
    shape_text(t, "Kalshi's extra is on rare events, on both sides, and fading with liquidity", size=16,
               bold=True, inset=(0.32, 0.1, 0.18, 0.1))

    # footnote + footer
    text(sh, M, 6.6, GRAPH_R - M, 0.32, "6h before the close. Gap = Kalshi mid − Deribit risk-neutral probability "
         "of the same tail event; all 95% CIs within ±0.2¢ (clustered by day). Right: 1–3 std. dev. *2026 is a "
         "partial year.", size=10, color=SLATE, name="Footnote")
    hline(sh, M, 6.98, W - M, color=GRID)
    text(sh, M, 7.06, 9, 0.25, FOOTER, size=10, color=SLATE, name="Footer")
    text(sh, W - M - 1.2, 7.06, 1.2, 0.25, "11 / 14", size=10, color=SLATE, align="r", name="Page number")

    prs.save(OUT)
    drop_thumbnail(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
