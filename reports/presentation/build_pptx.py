"""
Build presentation_assets.pptx: the design template and every graph as NATIVE, editable PowerPoint objects.

Run from the repo root (python-pptx is pulled in for this run only; pyproject.toml is not touched):
    uv run --with python-pptx python reports/presentation/build_pptx.py

What the file contains
    * theme: the deck palette as theme colours, Avenir Next as heading + body font
    * four layouts in the master: A Title (navy), B Graph + side text, C Full width, Library page
    * design pages: colours, type, boxes and components (copy-paste ready), layouts, graph rules
    * one page per slide asset: native charts (right-click > Edit Data), native tables and shape groups,
      each placed exactly where it sits on its slide, so copy + paste lands it in the right spot

Numbers come from NUMBERS in build_assets.py (single source, copied from the notebook Reading cells).
"""

import copy
import sys
import uuid
import zipfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import (XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE,
                             XL_TICK_LABEL_POSITION, XL_TICK_MARK)
from pptx.enum.dml import MSO_LINE_DASH_STYLE, MSO_PATTERN, MSO_THEME_COLOR
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import deck_style as ds  # noqa: E402
from build_assets import NUMBERS, ci  # noqa: E402

OUT = HERE / "presentation_assets.pptx"
TEAM_FIG = ROOT / "reports" / "figures"
I = Inches  # noqa: E741
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"

NAVY, NAVY_2, BLUE, BLUE_2, BLUE_3 = ds.NAVY, ds.NAVY_2, ds.BLUE, ds.BLUE_2, ds.BLUE_3
ICE, ICE_2, AMBER, AMBER_L = ds.ICE, ds.ICE_2, ds.AMBER, ds.AMBER_L
SLATE, GRAY, GRID, AXIS, WHITE = ds.SLATE, ds.GRAY, ds.GRID, ds.AXIS, ds.WHITE

# theme slots: these colours follow the theme (Design > Variants > Colours); the rest are fixed hex
THEME_SLOT = {NAVY: ("dk1", MSO_THEME_COLOR.TEXT_1), WHITE: ("lt1", MSO_THEME_COLOR.BACKGROUND_1),
              NAVY_2: ("dk2", MSO_THEME_COLOR.TEXT_2), ICE: ("lt2", MSO_THEME_COLOR.BACKGROUND_2),
              BLUE: ("accent1", MSO_THEME_COLOR.ACCENT_1), AMBER: ("accent2", MSO_THEME_COLOR.ACCENT_2),
              SLATE: ("accent3", MSO_THEME_COLOR.ACCENT_3), BLUE_2: ("accent4", MSO_THEME_COLOR.ACCENT_4),
              GRAY: ("accent5", MSO_THEME_COLOR.ACCENT_5), BLUE_3: ("accent6", MSO_THEME_COLOR.ACCENT_6)}
SCHEME_VAL = {NAVY: "tx1", WHITE: "bg1", NAVY_2: "tx2", ICE: "bg2", BLUE: "accent1", AMBER: "accent2",
              SLATE: "accent3", BLUE_2: "accent4", GRAY: "accent5", BLUE_3: "accent6"}
FOOTER = "Do prediction markets price risk like financial markets?  ·  Finance with Big Data 20598"
W, H = 13.333, 7.5


# ============================================================================================
# low-level helpers
# ============================================================================================
def setc(color_format, hexv):
    if hexv in THEME_SLOT:
        color_format.theme_color = THEME_SLOT[hexv][1]
    else:
        color_format.rgb = RGBColor.from_string(hexv[1:])


def clr_xml(hexv):
    """DrawingML colour element as a string."""
    if hexv in SCHEME_VAL:
        return f'<a:schemeClr val="{SCHEME_VAL[hexv]}"/>'
    return f'<a:srgbClr val="{hexv[1:]}"/>'


def strip_style(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def text(shapes, x, y, w, h, paras, size=14, color=NAVY, bold=False, italic=False, align="l", anchor="t",
         caps=False, spacing=None, after=0, name=None):
    """Text box. `paras`: str ('\\n' = new paragraph) or list of paragraphs, each a str or a list of
    (text, {size, color, bold, italic, caps}) runs."""
    tb = shapes.add_textbox(I(x), I(y), I(w), I(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = paras.split("\n")
    for k, para in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        if spacing:
            p.line_spacing = spacing
        if after:
            p.space_after = Pt(after)
        runs = [(para, {})] if isinstance(para, str) else para
        for txt, o in runs:
            r = p.add_run()
            r.text = txt
            f = r.font
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", italic)
            setc(f.color, o.get("color", color))
            if o.get("caps", caps):
                r._r.get_or_add_rPr().set("cap", "all")
    return tb


def box(shapes, x, y, w, h, fill=ICE, line=ICE_2, lw=0.75, kind="round", radius=0.12, name=None, dash=None):
    st = {"round": MSO_SHAPE.ROUNDED_RECTANGLE, "rect": MSO_SHAPE.RECTANGLE, "oval": MSO_SHAPE.OVAL}[kind]
    s = shapes.add_shape(st, I(x), I(y), I(w), I(h))
    strip_style(s)
    if name:
        s.name = name
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        setc(s.fill.fore_color, fill)
    if line is None:
        s.line.fill.background()
    else:
        s.line.width = Pt(lw)
        setc(s.line.color, line)
        if dash:
            s.line.dash_style = dash
    if kind == "round":
        s.adjustments[0] = min(0.5, radius / min(w, h))
    return s


def shape_text(s, paras, size=14, color=NAVY, bold=False, align="l", anchor="m", inset=(0.18, 0.08, 0.18, 0.08),
               caps=False):
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (I(v) for v in inset)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = paras.split("\n")
    for k, para in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        runs = [(para, {})] if isinstance(para, str) else para
        for txt, o in runs:
            r = p.add_run()
            r.text = txt
            r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold)
            setc(r.font.color, o.get("color", color))
            if o.get("caps", caps):
                r._r.get_or_add_rPr().set("cap", "all")
    return s


def takeaway_fill(s, bar_frac):
    """Ice fill with an Amber bar on the left edge, as ONE shape (hard-stop gradient)."""
    spPr = s._element.spPr
    for tag in ("a:solidFill", "a:noFill", "a:gradFill"):
        for el in spPr.findall(qn(tag)):
            spPr.remove(el)
    pos = int(bar_frac * 100000)
    grad = etree.fromstring(
        f'<a:gradFill xmlns:a="{NS_A}" rotWithShape="1"><a:gsLst>'
        f'<a:gs pos="0">{clr_xml(AMBER)}</a:gs><a:gs pos="{pos}">{clr_xml(AMBER)}</a:gs>'
        f'<a:gs pos="{pos}">{clr_xml(ICE)}</a:gs><a:gs pos="100000">{clr_xml(ICE)}</a:gs>'
        f'</a:gsLst><a:lin ang="0" scaled="0"/></a:gradFill>')
    geom = spPr.find(qn("a:prstGeom"))
    geom.addnext(grad)


def takeaway(shapes, x, y, w, h, msg, size=16):
    g = shapes.add_group_shape()
    s = box(g.shapes, x, y, w, h, fill=ICE, line=ICE_2, radius=0.1)
    shape_text(s, msg, size=size, bold=True, inset=(0.3, 0.08, 0.18, 0.08))
    box(g.shapes, x + 0.06, y + 0.12, 0.07, h - 0.24, fill=AMBER, line=None, kind="rect")
    g.name = "Takeaway box"
    return g


def arrow(shapes, x0, y0, x1, y1, color=BLUE_2, lw=1.5):
    c = shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x0), I(y0), I(x1), I(y1))
    strip_style(c)
    c.line.width = Pt(lw)
    setc(c.line.color, color)
    ln = c.line._get_or_add_ln()
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    return c


def hline(shapes, x0, y, x1, color=AXIS, lw=0.75):
    c = shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x0), I(y), I(x1), I(y))
    strip_style(c)
    c.line.width = Pt(lw)
    setc(c.line.color, color)
    return c


def circle_num(shapes, cx, cy, d, label, fill=NAVY, size=12):
    s = box(shapes, cx - d / 2, cy - d / 2, d, d, fill=fill, line=None, kind="oval")
    shape_text(s, label, size=size, color=WHITE, bold=True, align="c", inset=(0, 0, 0, 0))
    return s


def verdict_icon(shapes, cx, cy, kind, d=0.34):
    fill, glyph = {"no": (GRAY, "✕"), "partly": (AMBER, "–"), "yes": (BLUE, "✓")}[kind]
    s = box(shapes, cx - d / 2, cy - d / 2, d, d, fill=fill, line=None, kind="oval")
    shape_text(s, glyph, size=13, color=WHITE, bold=True, align="c", inset=(0, 0, 0, 0))
    return s


def notes(slide, msg, color=SLATE):
    """'How to edit' caption at the bottom of a library page. (Not speaker notes: python-pptx notes pages
    make Apple's renderer, used by QuickLook and Keynote's import, hang.)"""
    text(slide.shapes, 0.55, 7.02, W - 1.1, 0.42, [[("How to edit · ", {"bold": True}), (msg, {})]], size=9.5,
         color=color, name="Edit note (library only)")


# ============================================================================================
# chart helpers (native charts, deck styling, error bars, manual plot layout)
# ============================================================================================
def chart_base(chart, size=12, legend=None):
    cs = chart._chartSpace
    chart.font.size = Pt(size)
    chart.font.name = "+mn-lt"
    setc(chart.font.color, SLATE)
    if cs.find(qn("c:roundedCorners")) is None:
        rc = etree.Element(qn("c:roundedCorners"), val="0")
        prev = [e for e in (cs.find(qn("c:date1904")), cs.find(qn("c:lang"))) if e is not None]
        if prev:
            prev[-1].addnext(rc)
        else:
            cs.insert(0, rc)
    # transparent chart area and plot area
    sp = etree.fromstring(f'<c:spPr xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" '
                          f'xmlns:a="{NS_A}"><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>')
    cs.find(qn("c:chart")).addnext(sp)
    pa = cs.find(".//" + qn("c:plotArea"))
    pa.append(copy.deepcopy(sp))
    chart.has_title = False
    cs.find(qn("c:chart")).find(qn("c:autoTitleDeleted")).set("val", "1")
    if legend is None:
        chart.has_legend = False
    else:
        chart.has_legend = True
        chart.legend.position = legend
        chart.legend.include_in_layout = True
        chart.legend.font.size = Pt(size - 1)
        setc(chart.legend.font.color, NAVY)


def style_axis(ax, line=True, grid=False, fmt=None, mn=None, mx=None, major=None, labels=True, size=12,
               color=SLATE, low=False):
    ax.major_tick_mark = XL_TICK_MARK.NONE
    ax.minor_tick_mark = XL_TICK_MARK.NONE
    if line:
        ax.format.line.width = Pt(0.75)
        setc(ax.format.line.color, AXIS)
    else:
        ax.format.line.fill.background()
    ax.has_major_gridlines = grid
    ax.has_minor_gridlines = False
    if grid:
        ax.major_gridlines.format.line.width = Pt(0.75)
        setc(ax.major_gridlines.format.line.color, GRID)
    if labels:
        ax.tick_labels.font.size = Pt(size)
        setc(ax.tick_labels.font.color, color)
        if low:
            ax.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    else:
        ax.tick_label_position = XL_TICK_LABEL_POSITION.NONE
    if fmt:
        ax.tick_labels.number_format = fmt
        ax.tick_labels.number_format_is_linked = False
    if mn is not None:
        ax.minimum_scale = mn
    if mx is not None:
        ax.maximum_scale = mx
    if major is not None:
        ax.major_unit = major


def manual_layout(chart, x, y, w, h):
    """Fix the inner plot area (fractions of the chart frame), so overlays can be placed exactly."""
    pa = chart._chartSpace.find(".//" + qn("c:plotArea"))
    lay = pa.find(qn("c:layout"))
    if lay is None:
        lay = etree.Element(qn("c:layout"))
        pa.insert(0, lay)
    for ch in list(lay):
        lay.remove(ch)
    ml = etree.SubElement(lay, qn("c:manualLayout"))
    for tag, val in [("c:layoutTarget", "inner"), ("c:xMode", "edge"), ("c:yMode", "edge"), ("c:x", x),
                     ("c:y", y), ("c:w", w), ("c:h", h)]:
        etree.SubElement(ml, qn(tag), val=str(val))


class PlotMap:
    """Map data coordinates to slide inches for a chart with a manual inner layout."""

    def __init__(self, fx, fy, fw, fh, lx, ly, lw, lh, xr, yr):
        self.f = (fx, fy, fw, fh)
        self.l = (lx, ly, lw, lh)
        self.xr, self.yr = xr, yr

    def x(self, v):
        fx, _, fw, _ = self.f
        lx, _, lw, _ = self.l
        return fx + fw * (lx + lw * (v - self.xr[0]) / (self.xr[1] - self.xr[0]))

    def y(self, v):
        _, fy, _, fh = self.f
        _, ly, _, lh = self.l
        return fy + fh * (ly + lh * (1 - (v - self.yr[0]) / (self.yr[1] - self.yr[0])))


def add_err_bars(series, plus, minus, color=NAVY, width=1.75, direction=None):
    """Custom (literal) error bars on a native series, no end caps."""
    ser = series._element
    eb = etree.Element(qn("c:errBars"))
    if direction:
        etree.SubElement(eb, qn("c:errDir"), val=direction)
    etree.SubElement(eb, qn("c:errBarType"), val="both")
    etree.SubElement(eb, qn("c:errValType"), val="cust")
    etree.SubElement(eb, qn("c:noEndCap"), val="1")
    for tag, vals in (("c:plus", plus), ("c:minus", minus)):
        t = etree.SubElement(eb, qn(tag))
        nl = etree.SubElement(t, qn("c:numLit"))
        etree.SubElement(nl, qn("c:formatCode")).text = "General"
        etree.SubElement(nl, qn("c:ptCount"), val=str(len(vals)))
        for i, v in enumerate(vals):
            pt = etree.SubElement(nl, qn("c:pt"), idx=str(i))
            etree.SubElement(pt, qn("c:v")).text = f"{v:.4f}"
    eb.append(etree.fromstring(
        f'<c:spPr xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="{NS_A}">'
        f'<a:ln w="{int(width * 12700)}" cap="rnd"><a:solidFill>{clr_xml(color)}</a:solidFill></a:ln></c:spPr>'))
    anchor = None
    for tag in ("c:cat", "c:xVal", "c:val", "c:yVal"):
        anchor = ser.find(qn(tag))
        if anchor is not None:
            break
    anchor.addprevious(eb)


def series_fill(series, hexv):
    series.format.fill.solid()
    setc(series.format.fill.fore_color, hexv)
    series.format.line.fill.background()
    series.invert_if_negative = False


def series_line(series, hexv, width=2.25, dash=None, marker=None, msize=9):
    series.format.line.width = Pt(width)
    setc(series.format.line.color, hexv)
    if dash:
        series.format.line.dash_style = dash
    if marker:
        series.marker.style = XL_MARKER_STYLE.CIRCLE
        series.marker.size = msize
        series.marker.format.fill.solid()
        setc(series.marker.format.fill.fore_color, hexv)
        series.marker.format.line.width = Pt(1.5)
        setc(series.marker.format.line.color, WHITE)
    else:
        series.marker.style = XL_MARKER_STYLE.NONE


def series_markers_only(series, hexv, msize=10):
    series.format.line.fill.background()
    series.marker.style = XL_MARKER_STYLE.CIRCLE
    series.marker.size = msize
    series.marker.format.fill.solid()
    setc(series.marker.format.fill.fore_color, hexv)
    series.marker.format.line.width = Pt(1.5)
    setc(series.marker.format.line.color, WHITE)


def value_labels(series_or_plot, fmt, size=12, color=NAVY, pos=None, bold=True):
    dl = series_or_plot.data_labels
    dl.show_value = True
    dl.number_format = fmt
    dl.number_format_is_linked = False
    dl.font.size = Pt(size)
    dl.font.bold = bold
    setc(dl.font.color, color)
    if pos is not None:
        dl.position = pos
    return dl


def point_label(point, txt, pos, size=12, color=NAVY):
    dl = point.data_label
    tf = dl.text_frame
    tf.text = txt
    for r in tf.paragraphs[0].runs:
        r.font.size = Pt(size)
        r.font.bold = True
        setc(r.font.color, color)
    dl.position = pos


def panel_title(shapes, x, y, w, msg, size=14):
    return text(shapes, x, y, w, 0.55, msg, size=size, bold=True, color=NAVY)


def source(shapes, x, y, w, msg, h=0.4):
    return text(shapes, x, y, w, h, msg, size=10, color=SLATE)


def legend_keys(shapes, x, y, items, size=12, gap=0.25):
    """Manual legend: [(colour, label), ...] on one row."""
    cx = x
    for col, lab in items:
        box(shapes, cx, y + 0.07, 0.14, 0.14, fill=col, line=None, kind="oval")
        width = 0.11 * len(lab) * size / 12 + 0.1
        text(shapes, cx + 0.22, y, width, 0.3, lab, size=size, color=NAVY)
        cx += 0.22 + width + gap


# ============================================================================================
# theme, layouts
# ============================================================================================
def set_theme(prs):
    part = prs.slide_master.part.part_related_by(RT.THEME)
    root = etree.fromstring(part.blob)
    a = f"{{{NS_A}}}"
    root.set("name", "Prediction markets")
    cs = root.find(f".//{a}clrScheme")
    cs.set("name", "Prediction markets")
    for tag, hexv in [("dk1", NAVY), ("lt1", WHITE), ("dk2", NAVY_2), ("lt2", ICE), ("accent1", BLUE),
                      ("accent2", AMBER), ("accent3", SLATE), ("accent4", BLUE_2), ("accent5", GRAY),
                      ("accent6", BLUE_3), ("hlink", BLUE), ("folHlink", NAVY_2)]:
        el = cs.find(f"{a}{tag}")
        for ch in list(el):
            el.remove(ch)
        etree.SubElement(el, f"{a}srgbClr", val=hexv[1:])
    fs = root.find(f".//{a}fontScheme")
    fs.set("name", "Avenir Next")
    for which in ("majorFont", "minorFont"):
        fs.find(f"{a}{which}/{a}latin").set("typeface", "Avenir Next")
    part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def lvl1_xml(size, color, bold=False, caps=False, bullet=False, italic=False, spc_after=0):
    b = ' b="1"' if bold else ' b="0"'
    i = ' i="1"' if italic else ""
    c = ' cap="all"' if caps else ""
    if bullet:
        bu = (f'<a:buClr>{clr_xml(AMBER)}</a:buClr><a:buSzPct val="70000"/><a:buFont typeface="Arial"/>'
              f'<a:buChar char="■"/>')
        mar = ' marL="228600" indent="-228600"'
    else:
        bu, mar = "<a:buNone/>", ' marL="0" indent="0"'
    sa = f'<a:spcAft><a:spcPts val="{spc_after * 100}"/></a:spcAft>' if spc_after else ""
    return (f'<a:lvl1pPr{mar} algn="l"><a:lnSpc><a:spcPct val="100000"/></a:lnSpc><a:spcBef><a:spcPts val="0"/></a:spcBef>'
            f'{sa}{bu}<a:defRPr sz="{int(size * 100)}"{b}{i}{c}><a:solidFill>{clr_xml(color)}</a:solidFill>'
            f'<a:latin typeface="+mn-lt"/></a:defRPr></a:lvl1pPr>')


def placeholder(layout, ph_type, idx, name, x, y, w, h, lvl1, prompt, anchor="t", fill_xml="", inset=(0, 0, 0, 0),
                geom="rect", autofit=True):
    tree = layout.shapes._spTree
    ids = [int(e.get("id")) for e in tree.iter(qn("p:cNvPr"))]
    sid = max(ids + [1]) + 1
    ph = f'<p:ph type="{ph_type}"' if ph_type else "<p:ph"
    if idx is not None:
        ph += f' idx="{idx}"'
    ph += "/>"
    ins = " ".join(f'{k}="{int(v * 914400)}"' for k, v in zip(("lIns", "tIns", "rIns", "bIns"), inset))
    xml = (f'<p:sp xmlns:p="{NS_P}" xmlns:a="{NS_A}"><p:nvSpPr><p:cNvPr id="{sid}" name="{name}"/>'
           f'<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr>{ph}</p:nvPr></p:nvSpPr>'
           f'<p:spPr><a:xfrm><a:off x="{int(x * 914400)}" y="{int(y * 914400)}"/>'
           f'<a:ext cx="{int(w * 914400)}" cy="{int(h * 914400)}"/></a:xfrm>'
           f'<a:prstGeom prst="{geom}"><a:avLst/></a:prstGeom>{fill_xml}</p:spPr>'
           f'<p:txBody><a:bodyPr wrap="square" {ins} anchor="{anchor}">'
           f'{"<a:normAutofit/>" if autofit else "<a:noAutofit/>"}</a:bodyPr>'
           f'<a:lstStyle>{lvl1}</a:lstStyle><a:p><a:r><a:rPr lang="en-US" dirty="0"/><a:t>{prompt}</a:t></a:r></a:p>'
           f'</p:txBody></p:sp>')
    tree.append(etree.fromstring(xml))


def clear_layout(layout, name):
    tree = layout.shapes._spTree
    for el in list(tree):
        if el.tag in (qn("p:sp"), qn("p:pic"), qn("p:graphicFrame"), qn("p:grpSp"), qn("p:cxnSp")):
            tree.remove(el)
    layout._element.cSld.set("name", name)


class LayoutDraw:
    """python-pptx cannot add shapes to a layout: draw them on a scratch slide, then move the XML."""

    def __init__(self, prs):
        self.prs = prs
        self.slide = prs.slides.add_slide(prs.slide_layouts[6])

    def __call__(self, layout, draw):
        tree = self.slide.shapes._spTree
        n = len(tree)
        draw(self.slide.shapes)
        new = list(tree)[n:]
        ltree = layout.shapes._spTree
        nid = max([int(e.get("id")) for e in ltree.iter(qn("p:cNvPr"))] + [1]) + 1
        for e in new:
            tree.remove(e)
            for c in e.iter(qn("p:cNvPr")):
                c.set("id", str(nid))
                nid += 1
            ltree.append(e)

    def close(self):
        lst = self.prs.slides._sldIdLst
        for sldId in list(lst):
            if self.prs.part.related_part(sldId.rId) is self.slide.part:
                self.prs.part.drop_rel(sldId.rId)
                lst.remove(sldId)


def footer_on(shapes):
    hline(shapes, 0.55, 7.1, W - 0.55, color=GRID, lw=1)
    text(shapes, 0.55, 7.17, 9, 0.24, FOOTER, size=11, color=SLATE)
    tb = text(shapes, W - 2.55, 7.17, 2.0, 0.24, "", size=11, color=SLATE, align="r")
    p = tb.text_frame.paragraphs[0]._p
    for r in p.findall(qn("a:r")):
        p.remove(r)
    fld = etree.fromstring(
        f'<a:fld xmlns:a="{NS_A}" id="{{{str(uuid.uuid4()).upper()}}}" type="slidenum">'
        f'<a:rPr lang="en-US" sz="1100"><a:solidFill>{clr_xml(SLATE)}</a:solidFill></a:rPr><a:t>‹#›</a:t></a:fld>')
    run = etree.fromstring(f'<a:r xmlns:a="{NS_A}"><a:rPr lang="en-US" sz="1100"><a:solidFill>{clr_xml(SLATE)}'
                           f'</a:solidFill></a:rPr><a:t> / 13</a:t></a:r>')
    p.append(fld)
    p.append(run)


def kicker_title(layout, title_size=32, kicker_y=0.32, title_y=0.62, title_h=0.62):
    placeholder(layout, "body", 13, "Kicker", 0.55, kicker_y, 9.0, 0.3, lvl1_xml(14, AMBER, bold=True, caps=True),
                "07 · SECTION · TOPIC", anchor="b", autofit=False)
    placeholder(layout, "title", None, "Title", 0.55, title_y, W - 1.1, title_h,
                lvl1_xml(title_size, NAVY, bold=True), "Action title: the finding in one sentence")


def build_layouts(prs):
    draw = LayoutDraw(prs)
    L = list(prs.slide_layouts)
    keep = {0: "A · Title (navy)", 1: "B · Graph + side text", 5: "C · Full width", 6: "Library page"}
    for k, layout in enumerate(L):
        if k not in keep:
            prs.slide_layouts.remove(layout)
    A, B, C, LIB = (L[k] for k in (0, 1, 5, 6))
    for lay, k in ((A, 0), (B, 1), (C, 5), (LIB, 6)):
        clear_layout(lay, keep[k])
    # title-style placeholders of the master, moved to the 16:9 grid
    for ph in prs.slide_master.placeholders:
        t = ph.placeholder_format.type
        if "TITLE" in str(t):
            ph.left, ph.top, ph.width, ph.height = I(0.55), I(0.62), I(W - 1.1), I(0.62)
        elif "BODY" in str(t):
            ph.left, ph.top, ph.width, ph.height = I(0.55), I(1.3), I(W - 1.1), I(5.4)
        else:
            ph._element.getparent().remove(ph._element)

    # A · title slide on navy
    A.background.fill.solid()
    setc(A.background.fill.fore_color, NAVY)
    placeholder(A, "body", 13, "Kicker", 0.83, 1.55, 6.2, 0.32, lvl1_xml(14, BLUE_3, bold=True, caps=True),
                "FINANCE WITH BIG DATA · FINAL PROJECT", anchor="b", autofit=False)
    draw(A, lambda sh: box(sh, 0.83, 2.0, 0.62, 0.055, fill=AMBER, line=None, kind="rect", name="Accent"))
    placeholder(A, "ctrTitle", None, "Title", 0.83, 2.2, 5.9, 2.0, lvl1_xml(44, WHITE, bold=True),
                "Is a prediction-market price a probability?", autofit=False)
    placeholder(A, "subTitle", 1, "Subtitle", 0.83, 4.3, 5.9, 0.85, lvl1_xml(18, BLUE_3),
                "Testing for risk premia in Kalshi macro and Bitcoin contracts, 2021–2026")
    placeholder(A, "body", 14, "Names", 0.83, 6.05, 6.2, 0.75, lvl1_xml(14, WHITE),
                "Names · Bocconi University · 20598 · December 2026", anchor="b")
    placeholder(A, None, 15, "Hook graphic", 6.9, 2.0, 5.9, 3.6, lvl1_xml(14, BLUE_3),
                "Paste 01 · hook (navy version) here")

    # B · graph + side text
    draw(B, lambda sh: box(sh, 0, 0, W, 0.07, fill=NAVY, line=None, kind="rect", name="Top bar"))
    kicker_title(B)
    placeholder(B, None, 1, "Graph", 0.55, 1.3, 8.9, 5.45, lvl1_xml(16, SLATE),
                "Graph zone: paste the asset for this slide")
    placeholder(B, "body", 14, "Bullets", 9.85, 1.4, 2.93, 3.3, lvl1_xml(16, NAVY, bullet=True, spc_after=10),
                "Up to three short bullets")
    tk_fill = (f'<a:gradFill rotWithShape="1"><a:gsLst><a:gs pos="0">{clr_xml(AMBER)}</a:gs>'
               f'<a:gs pos="2200">{clr_xml(AMBER)}</a:gs><a:gs pos="2200">{clr_xml(ICE)}</a:gs>'
               f'<a:gs pos="100000">{clr_xml(ICE)}</a:gs></a:gsLst><a:lin ang="0" scaled="0"/></a:gradFill>'
               f'<a:ln w="9525"><a:solidFill>{clr_xml(ICE_2)}</a:solidFill></a:ln>')
    placeholder(B, "body", 15, "Takeaway", 9.85, 4.95, 2.93, 1.3, lvl1_xml(16, NAVY, bold=True),
                "Takeaway: one sentence", anchor="ctr", fill_xml=tk_fill, inset=(0.25, 0.08, 0.15, 0.08))
    draw(B, footer_on)

    # C · full width
    draw(C, lambda sh: box(sh, 0, 0, W, 0.07, fill=NAVY, line=None, kind="rect", name="Top bar"))
    kicker_title(C)
    placeholder(C, None, 1, "Graph", 0.55, 1.3, W - 1.1, 4.7, lvl1_xml(16, SLATE),
                "Full-width graph or diagram")
    tk_fill_c = tk_fill.replace('pos="2200"', 'pos="520"')
    placeholder(C, "body", 15, "Takeaway", 0.55, 6.2, W - 1.1, 0.65, lvl1_xml(16, NAVY, bold=True),
                "Takeaway bar (optional: leave empty and it disappears in the show)", anchor="ctr",
                fill_xml=tk_fill_c, inset=(0.3, 0.06, 0.15, 0.06))
    draw(C, footer_on)

    # library page
    placeholder(LIB, "body", 13, "Kicker", 0.55, 0.28, 9.0, 0.28, lvl1_xml(12, AMBER, bold=True, caps=True),
                "ASSET", anchor="b", autofit=False)
    placeholder(LIB, "title", None, "Title", 0.55, 0.56, W - 1.1, 0.55, lvl1_xml(24, NAVY, bold=True),
                "Library page title", autofit=False)
    draw.close()
    return A, B, C, LIB


def lib_page(prs, LIB, kicker, title, note):
    s = prs.slides.add_slide(LIB)
    for ph in s.placeholders:
        idx = ph.placeholder_format.idx
        if idx == 13:
            ph.text_frame.text = kicker
        elif idx == 0:
            ph.text_frame.text = title
    notes(s, note)
    return s


# ============================================================================================
# design pages
# ============================================================================================
def page_colours(prs, LIB):
    s = lib_page(prs, LIB, "Design template · 1 / 5", "Colours: installed as the theme colours of this file",
                 "The six theme colours (Navy, Navy 2, Ice, Blue, Amber, Slate, Blue 2, Gray, Blue 3) are in every "
                 "colour menu, top rows. Ice 2, Amber wash, Axis and Grid are fixed hex values: copy them from here "
                 "with the eyedropper. Colour meaning is fixed: Amber = bad state / crash / threshold, Blue = good "
                 "state / rally / Kalshi, Gray = benchmark / not significant.")
    sh = s.shapes
    roles = {name: (hexv, role) for _, name, hexv, role in ds.TOKENS}

    def swatch(x, y, w, h, name, big=False):
        hexv, role = roles[name]
        light = name in ("Ice", "Ice 2", "Amber wash", "Grid", "White", "Blue 3", "Axis")
        box(sh, x, y, w, h, fill=hexv, line=AXIS if light else None, radius=0.08, name=f"Swatch {name}")
        theme = f"theme: {THEME_SLOT[hexv][0]}" if hexv in THEME_SLOT else "fixed hex"
        if big:
            text(sh, x, y + h + 0.08, w, 0.3, [[(name, {"bold": True}), (f"   {hexv}", {"color": SLATE})]], size=14)
            text(sh, x, y + h + 0.4, w, 0.25, f"{role}  ·  {theme}", size=10, color=SLATE)
        else:
            text(sh, x, y + h + 0.05, w + 0.15, 0.25, name, size=11, bold=True)
            short = theme.replace("theme: ", "").replace("fixed hex", "fixed")
            text(sh, x, y + h + 0.28, w + 0.15, 0.2, f"{hexv} · {short}", size=9, color=NAVY)
            text(sh, x, y + h + 0.47, w + 0.15, 0.4, role, size=9, color=SLATE)

    text(sh, 0.55, 1.3, 3, 0.25, "CORE", size=11, bold=True, color=SLATE)
    for k, n in enumerate(["Navy", "Blue", "Amber"]):
        swatch(0.55 + k * 2.65, 1.6, 2.45, 0.9, n, big=True)
    for label, names, y in [("SUPPORTING", ["Navy 2", "Blue 2", "Blue 3", "Ice", "Ice 2", "Amber wash"], 3.9),
                            ("NEUTRAL", ["Slate", "Gray", "Axis", "Grid", "White"], 5.68)]:
        text(sh, 0.55, y - 0.32, 3, 0.25, label, size=11, bold=True, color=SLATE)
        for k, n in enumerate(names):
            swatch(0.55 + k * 1.31, y, 1.12, 0.45, n)
    # right column
    rx = 8.85
    text(sh, rx, 1.3, 4, 0.25, "WHAT COLOUR MEANS IN EVERY GRAPH", size=11, bold=True, color=SLATE)
    for k, (c, lab) in enumerate([(AMBER, "bad state · crash · threshold"), (BLUE, "good state · rally · Kalshi"),
                                  (GRAY, "benchmark · not significant")]):
        box(sh, rx, 1.72 + k * 0.45, 0.22, 0.22, fill=c, line=None, kind="oval")
        text(sh, rx + 0.35, 1.68 + k * 0.45, 3.5, 0.3, lab, size=14)
    text(sh, rx, 3.25, 4, 0.25, "MIX ON EVERY SLIDE", size=11, bold=True, color=SLATE)
    xs = rx
    for frac, c, lab, tc in [(0.6, ICE, "60%", NAVY), (0.3, NAVY, "30%", WHITE), (0.1, AMBER, "10%", WHITE)]:
        w = 3.9 * frac
        b = box(sh, xs, 3.6, w - 0.05, 0.42, fill=c, line=ICE_2 if c == ICE else None, radius=0.06)
        shape_text(b, lab, size=9 if frac < 0.2 else 12, color=tc, bold=True, inset=(0, 0, 0, 0), align="c")
        b.text_frame.word_wrap = False
        xs += w
    text(sh, rx, 4.08, 3.95, 0.25, "White + Ice  ·  Navy + Blue  ·  Amber", size=11, color=SLATE)
    text(sh, rx, 4.6, 3.95, 2.3,
         [[("Theme colours ", {"bold": True}), ("follow Design › Variants › Colours, so the whole file can be "
                                                "re-coloured in one place.", {})],
          [("Fixed hex ", {"bold": True}), ("(Ice 2, Amber wash, Axis, Grid): pick them with the eyedropper from "
                                            "these swatches.", {})],
          [("Amber is rare: ", {"bold": True}), ("one highlight per slide.", {})]],
         size=12, color=NAVY, after=8)


def page_type(prs, LIB):
    s = lib_page(prs, LIB, "Design template · 2 / 5", "Type: Avenir Next, one family, six sizes",
                 "Theme font = Avenir Next (heading and body). On Windows, switch everything at once in "
                 "Design › Variants › Fonts › Customize (Segoe UI), or Nunito Sans in Google Slides.")
    sh = s.shapes
    rows = [("07  ·  FINDING 1  ·  MACRO", 14, True, AMBER, True, "Kicker", "14 pt Bold, caps · Amber"),
            ("No detectable insurance premium", 32, True, NAVY, False, "Slide title", "32 pt Bold · Navy"),
            ("+1.7¢", 44, True, NAVY, False, "Big number", "44 pt Bold · Navy"),
            ("Body text and bullets sit in Navy", 18, False, NAVY, False, "Body / bullets", "18 pt (16 in the side "
                                                                                             "column) · Navy"),
            ("Captions and axis labels sit in Slate", 14, False, SLATE, False, "Caption", "14 pt · Slate"),
            ("Source: Kalshi, Jul 2021–Nov 2026; 95% CI clustered by day", 11, False, SLATE, False, "Footnote",
             "11 pt · Slate")]
    y = 1.35
    for sample, size, bold, col, caps, role, spec in rows:
        h = max(size / 72 * 1.35, 0.5)
        text(sh, 0.55, y, 8.4, h, sample, size=size, bold=bold, color=col, caps=caps, anchor="m")
        text(sh, 9.3, y, 3.5, h, [[(role, {"bold": True, "color": NAVY})], [(spec, {})]], size=12, color=SLATE,
             anchor="m")
        hline(sh, 0.55, y + h + 0.1, W - 0.55, color=GRID)
        y += h + 0.22
    text(sh, 0.55, y + 0.05, 12.2, 0.4,
         [[("Fonts: ", {"bold": True}), ("Avenir Next (Mac, Keynote / PowerPoint) · Segoe UI (PowerPoint on Windows) · "
                                         "Nunito Sans (Google Slides). Titles never end with a full stop.", {})]],
         size=12, color=NAVY)


def page_components(prs, LIB):
    s = lib_page(prs, LIB, "Design template · 3 / 5", "Boxes and components: copy and paste them",
                 "Every component on this page is a native shape or group. Copy it onto a slide and type over the "
                 "text (double-click into a group to edit one part).")
    sh = s.shapes
    cw, gx = 3.9, 0.26
    tops = [1.3, 3.25, 5.2]

    def cell(c, r, label, spec):
        x = 0.55 + c * (cw + gx)
        y = tops[r]
        text(sh, x, y, cw, 0.22, label.upper(), size=10.5, bold=True, color=SLATE)
        text(sh, x, y + 1.48, cw, 0.4, spec, size=9.5, color=SLATE)
        return x, y + 0.3

    # content card
    x, y = cell(0, 0, "Content card", "Ice fill · 1 pt Ice 2 border · radius 0.12 in · Amber square bullets")
    g = sh.add_group_shape()
    b = box(g.shapes, x, y, cw, 1.1)
    shape_text(b, [[("Card title", {"bold": True, "size": 14})], [("■  ", {"color": AMBER, "size": 10}),
                                                                   ("first point, one line", {})],
                   [("■  ", {"color": AMBER, "size": 10}), ("second point, one line", {})]],
               size=12, anchor="t", inset=(0.18, 0.12, 0.18, 0.08))
    g.name = "Content card"
    # emphasis card
    x, y = cell(1, 0, "Emphasis card", "White fill · 2 pt Blue border · at most 2 per slide")
    g = sh.add_group_shape()
    box(g.shapes, x, y, cw, 1.1, fill=WHITE, line=BLUE, lw=2)
    circle_num(g.shapes, x + 0.38, y + 0.36, 0.38, "4", fill=BLUE)
    text(g.shapes, x + 0.7, y + 0.22, 3, 0.3, "Build", size=14, bold=True)
    text(g.shapes, x + 0.2, y + 0.62, cw - 0.3, 0.45, [[("Macro panel: contract × horizon", {"bold": True})],
                                                       [("+ real-time bad-state labels", {"color": SLATE})]], size=11)
    g.name = "Emphasis card"
    # takeaway
    x, y = cell(2, 0, "Takeaway box", "Ice box + Amber bar (grouped) · 16 pt Bold · one per slide")
    takeaway(sh, x, y, cw, 1.1, "Read Kalshi macro prices as probabilities", size=16)
    # KPI tile
    x, y = cell(0, 1, "KPI tile", "Ice card · Amber bar · 32 pt Bold number · 12 pt caption")
    g = sh.add_group_shape()
    box(g.shapes, x, y, cw, 1.1)
    box(g.shapes, x + 0.2, y + 0.16, 0.34, 0.055, fill=AMBER, line=None, kind="rect")
    text(g.shapes, x + 0.2, y + 0.27, cw - 0.3, 0.45, "1,626 / 1,626", size=24, bold=True)
    text(g.shapes, x + 0.2, y + 0.72, cw - 0.3, 0.3, "macro settlements reproduced", size=12, color=SLATE)
    g.name = "KPI tile"
    # step card
    x, y = cell(1, 1, "Step card + connector", "Navy circle (Blue to emphasise) · 14 pt title · Blue 2 arrow")
    g = sh.add_group_shape()
    box(g.shapes, x, y, cw - 0.55, 1.1)
    circle_num(g.shapes, x + 0.38, y + 0.36, 0.38, "1", fill=NAVY)
    text(g.shapes, x + 0.7, y + 0.22, 2.5, 0.3, "Fit the smile", size=14, bold=True)
    text(g.shapes, x + 0.2, y + 0.62, cw - 0.8, 0.45, "implied vol by strike from the\nlast 2 hours of Deribit trades",
         size=11, color=SLATE)
    arrow(g.shapes, x + cw - 0.48, y + 0.55, x + cw - 0.02, y + 0.55)
    g.name = "Step card"
    # dark band
    x, y = cell(2, 1, "Dark band", "Navy fill · White 14 pt · for rules, checks, method notes")
    b = box(sh, x, y + 0.05, cw, 0.5, fill=NAVY, line=None, radius=0.1, name="Dark band")
    shape_text(b, "Checks: correlation 0.998 · bias ≤ 0.56¢", size=13, color=WHITE, align="c")
    b = box(sh, x, y + 0.65, cw, 0.42, fill=NAVY_2, line=None, radius=0.1, name="Dark band (Navy 2)")
    shape_text(b, "Navy 2 variant: diagram bars", size=12, color=WHITE)
    # chips
    x, y = cell(0, 2, "Chips / tags", "pill · 12 pt Bold · neutral, highlight (one per slide), dark")
    for k, (lab, fc, ec, tc) in enumerate([("next", ICE, ICE_2, NAVY), ("this week", AMBER_L, AMBER, NAVY),
                                           ("6h horizon", NAVY, None, WHITE)]):
        b = box(sh, x + k * 1.3, y + 0.3, 1.18, 0.42, fill=fc, line=ec, radius=0.21, name=f"Chip {lab}")
        shape_text(b, lab, size=12, color=tc, bold=True, align="c", inset=(0.04, 0, 0.04, 0))
    # verdict icons
    x, y = cell(1, 2, "Verdict icons", "always icon + label, never colour alone")
    for k, (kind, lab) in enumerate([("no", "Not detected"), ("partly", "Longshot, not risk"),
                                     ("yes", "Yes, except far tails")]):
        g = sh.add_group_shape()
        verdict_icon(g.shapes, x + 0.2, y + 0.18 + k * 0.38, kind, d=0.3)
        text(g.shapes, x + 0.48, y + 0.05 + k * 0.38, 3, 0.28, lab, size=13, bold=True)
        g.name = f"Verdict {kind}"
    # table
    x, y = cell(2, 2, "Table", "Navy header · zebra Ice / White · Amber wash = the decisive cell")
    tbl = sh.add_table(3, 2, I(x), I(y), I(cw), I(1.08)).table
    style_table(tbl, [["Test", "Prediction"], ["Cheap bad-state", "Overpriced"],
                      ["Same price, good state", "Fair or under"]], [2.1, 1.8], size=11,
                highlight={(2, 1)})


def style_table(tbl, rows, widths, size=12, highlight=frozenset(), first_bold=False, row_h=None, head_size=None):
    gf = tbl._graphic_frame if hasattr(tbl, "_graphic_frame") else None  # noqa: F841
    tblPr = tbl._tbl.tblPr
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is None:
        sid = etree.SubElement(tblPr, qn("a:tableStyleId"))
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # No Style, No Grid
    tblPr.set("firstRow", "1")
    tblPr.set("bandRow", "0")
    for c, wd in enumerate(widths):
        tbl.columns[c].width = I(wd)
    for r, row in enumerate(rows):
        if row_h:
            tbl.rows[r].height = I(row_h if r else 0.42)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = cell.margin_right = I(0.1)
            cell.margin_top = cell.margin_bottom = I(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            fill = NAVY if r == 0 else (ICE if r % 2 == 1 else WHITE)
            if (r, c) in highlight:
                fill = AMBER_L
            cell.fill.solid()
            setc(cell.fill.fore_color, fill)
            tf = cell.text_frame
            tf.word_wrap = True
            runs = val if isinstance(val, list) else [(val, {})]
            p = tf.paragraphs[0]
            for txt, o in runs:
                rr = p.add_run()
                rr.text = txt
                rr.font.size = Pt(o.get("size", (head_size or size) if r == 0 else size))
                rr.font.bold = o.get("bold", r == 0 or (first_bold and c == 0) or (r, c) in highlight)
                setc(rr.font.color, o.get("color", WHITE if r == 0 else NAVY))


def page_layouts(prs, LIB):
    s = lib_page(prs, LIB, "Design template · 4 / 5", "Layouts: Home › New Slide › pick A, B or C",
                 "The three layouts live in the slide master (View › Slide Master). Their placeholders already "
                 "carry the right font, size and colour: type into them, and paste graphs into the graph zone.")
    sh = s.shapes
    sc = 3.75 / W

    def frame(x0, y0, dark, label):
        text(sh, x0, y0 - 0.32, 3.9, 0.25, label.upper(), size=10.5, bold=True, color=SLATE)
        box(sh, x0, y0, W * sc, H * sc, fill=NAVY if dark else WHITE, line=AXIS, kind="rect")
        if not dark:
            box(sh, x0, y0, W * sc, 0.07 * sc * 3, fill=NAVY, line=None, kind="rect")

    def zone(x0, y0, x, y, w, h, label, dark=False, fill=None):
        b = box(sh, x0 + x * sc, y0 + y * sc, w * sc, h * sc, fill=fill or ("#163A6B" if dark else ICE),
                line="#24497F" if dark else ICE_2, radius=0.03)
        shape_text(b, label, size=7.5, color=BLUE_3 if dark else NAVY_2, bold=True, inset=(0.04, 0.02, 0.02, 0.02))

    for k, (lab, dark) in enumerate([("A · Title (navy)", True), ("B · Graph + side text", False),
                                     ("C · Full width", False)]):
        x0, y0 = 0.55 + k * 4.2, 1.7
        frame(x0, y0, dark, lab)
        if dark:
            zone(x0, y0, 0.83, 1.55, 6.2, 0.32, "KICKER", True)
            zone(x0, y0, 0.83, 2.2, 5.9, 2.0, "TITLE · 44 pt", True)
            zone(x0, y0, 0.83, 4.3, 5.9, 0.85, "subtitle", True)
            zone(x0, y0, 0.83, 6.05, 6.2, 0.75, "names", True)
            zone(x0, y0, 6.9, 2.0, 5.9, 3.6, "HOOK GRAPHIC", True)
        else:
            zone(x0, y0, 0.55, 0.3, 9.0, 0.26, "", fill=AMBER_L)
            zone(x0, y0, 0.55, 0.62, 12.2, 0.62, "ACTION TITLE")
            if k == 1:
                zone(x0, y0, 0.55, 1.3, 8.9, 5.45, "GRAPH ZONE")
                zone(x0, y0, 9.85, 1.4, 2.93, 3.3, "3 BULLETS")
                zone(x0, y0, 9.85, 4.95, 2.93, 1.3, "TAKEAWAY", fill=WHITE)
            else:
                zone(x0, y0, 0.55, 1.3, 12.2, 4.7, "FULL-WIDTH GRAPH / DIAGRAM")
                zone(x0, y0, 0.55, 6.2, 12.2, 0.65, "TAKEAWAY BAR (optional)", fill=WHITE)
    rules = ["Margins 0.55 in left and right; content starts 1.3 in from the top; footer rule at 7.1 in",
             "Title = the finding, not the topic (\"No detectable premium\", not \"Results\")",
             "One graph + at most 3 bullets + one takeaway per slide",
             "Graphs sit on White or Ice, never on Navy (exception: the navy hook on the title slide)",
             "An empty placeholder disappears in the slide show: unused takeaway bars cost nothing"]
    text(sh, 0.55, 4.25, 12.2, 2.6, [[("■  ", {"color": AMBER, "size": 11}), (r, {})] for r in rules], size=14,
         after=7)


def page_graph_rules(prs, LIB):
    s = lib_page(prs, LIB, "Design template · 5 / 5", "Graph rules: every chart in this file follows them",
                 "Charts are native PowerPoint charts. Right-click › Edit Data to change numbers; formats, colours "
                 "and error bars stay. Error bars are typed values: change them under Format Error Bars › Custom.")
    rules = [("Background", "transparent: graphs sit on White or Ice"),
             ("Marks", "2.25 pt lines; 9 pt dots with a white ring; thin columns"),
             ("Intervals", "95% CI as error bars without caps; values in each page's caption"),
             ("Colour", "Amber = bad / crash, Blue = good / rally, Gray = benchmark"),
             ("Thresholds", "dashed Amber line + Amber wash for the zone beyond it"),
             ("Noise", "Grid-coloured band = within the error of the method"),
             ("Axes", "one value axis, hairline Grid lines, Slate 12 pt labels"),
             ("Labels", "units on the axis (¢ per $1), true minus sign (−)"),
             ("Values", "label the estimate on its mark, not every point"),
             ("Legend", "only with 2+ series; otherwise the panel title names it"),
             ("Footnote", "source · sample · method, 10 pt Slate, under the graph"),
             ("Titles", "short panel title on the graph; the slide title carries the finding")]
    sh = s.shapes
    for k, (head, body) in enumerate(rules):
        col, row = divmod(k, 6)
        x = 0.55 + col * 6.2
        y = 1.45 + row * 0.82
        box(sh, x, y + 0.1, 0.13, 0.13, fill=AMBER, line=None, kind="rect")
        text(sh, x + 0.3, y, 1.5, 0.35, head, size=14, bold=True)
        text(sh, x + 1.75, y, 4.3, 0.7, body, size=14)


# ============================================================================================
# asset pages
# ============================================================================================
def hook(shapes, x0, y0, on_navy=False):
    """Contract card + the question; 5.9 x 3.3 in."""
    g = shapes.add_group_shape()
    ink, accent2 = (WHITE, BLUE_3) if on_navy else (NAVY, SLATE)
    sh = g.shapes
    box(sh, x0 + 0.06, y0 + 0.08, 2.9, 3.1, fill="#071528" if on_navy else GRID, line=None, radius=0.18)
    box(sh, x0, y0, 2.9, 3.1, fill=WHITE, line=ICE_2, radius=0.18)
    text(sh, x0 + 0.22, y0 + 0.25, 2.55, 0.25, "BINARY CONTRACT · PAYS $1 IF YES", size=9, bold=True, color=SLATE)
    text(sh, x0 + 0.22, y0 + 0.6, 2.55, 0.9, "Will CPI (m/m) come in above 0.3% this month?", size=15, bold=True)
    b = box(sh, x0 + 0.22, y0 + 1.85, 1.15, 0.55, fill=BLUE, line=None, radius=0.1)
    shape_text(b, "YES 34¢", size=14, color=WHITE, bold=True, align="c", inset=(0, 0, 0, 0))
    b = box(sh, x0 + 1.52, y0 + 1.85, 1.15, 0.55, fill=ICE, line=ICE_2, radius=0.1)
    shape_text(b, "NO 66¢", size=14, color=NAVY, bold=True, align="c", inset=(0, 0, 0, 0))
    text(sh, x0 + 0.22, y0 + 2.6, 2.55, 0.25, "Illustrative contract", size=9, italic=True, color=SLATE)
    arrow(sh, x0 + 3.05, y0 + 1.55, x0 + 3.45, y0 + 1.55, color=BLUE_2 if on_navy else BLUE_3, lw=2.5)
    text(sh, x0 + 3.6, y0 + 0.5, 2.3, 0.8, "34¢", size=44, bold=True, color=ink)
    hline(sh, x0 + 3.6, y0 + 1.35, x0 + 5.9, color="#2A4370" if on_navy else AXIS)
    text(sh, x0 + 3.6, y0 + 1.5, 2.3, 0.6, "= the probability of the event?", size=14, color=ink)
    text(sh, x0 + 3.6, y0 + 2.15, 2.3, 0.8, "= probability + a premium for insuring bad times?", size=14,
         bold=True, color=AMBER)
    g.name = "Hook: contract and question"
    return g


def asset_hook(prs, LIB):
    s = lib_page(prs, LIB, "Asset 01 · slide 1 · shapes", "Hook: the contract and the question (white version)",
                 "Group of native shapes. Use this version on a white slide; the navy version is on the next page.")
    hook(s.shapes, 6.9, 2.15)
    s = lib_page(prs, LIB, "Asset 01 · slide 1 · shapes", "Hook: navy version, for the title slide",
                 "Copy the group onto the title slide (layout A); it lands in the hook zone.")
    s.background.fill.solid()
    setc(s.background.fill.fore_color, NAVY)
    for ph in s.placeholders:
        for p in ph.text_frame.paragraphs:
            for r in p.runs:
                setc(r.font.color, WHITE if ph.placeholder_format.idx == 0 else BLUE_3)
    for shp in s.shapes:
        if shp.name == "Edit note (library only)":
            for p in shp.text_frame.paragraphs:
                for r in p.runs:
                    setc(r.font.color, BLUE_3)
    hook(s.shapes, 6.9, 2.15, on_navy=True)


def asset_theory(prs, LIB):
    s = lib_page(prs, LIB, "Asset 02 · slide 2 · native charts", "What each explanation predicts (illustration)",
                 "Two native XY charts with illustrative curves (not data): longshot = logistic(0.72·logit p); "
                 "insurance = p ± 0.22·p(1−p). Edit Data to reshape them.")
    sh = s.shapes
    p = [i / 100 for i in range(1, 100)]
    import math
    longshot = [100 / (1 + math.exp(-0.72 * math.log(v / (1 - v)))) for v in p]
    bad = [100 * (v + 0.22 * v * (1 - v)) for v in p]
    good = [100 * (v - 0.22 * v * (1 - v)) for v in p]
    panels = [("If it is a longshot bias", [("every contract, bad or good state", longshot, NAVY)]),
              ("If it is an insurance premium", [("pays in bad times (insurance)", bad, AMBER),
                                                 ("pays in good times", good, BLUE)])]
    text(sh, 6.4, 1.32, 3.05, 0.3, "Illustration, not data", size=10, italic=True, color=SLATE, align="r")
    for k, (title, curves) in enumerate(panels):
        fx, fy, fw, fh = 0.55 + k * 4.5, 1.75, 4.4, 4.6
        panel_title(sh, fx, 1.3, 4.2, title)
        cd = XyChartData()
        fair = cd.add_series("fair: price = probability")
        fair.add_data_point(0, 0)
        fair.add_data_point(100, 100)
        for name, ys, _ in curves:
            ser = cd.add_series(name)
            for x, y in zip(p, ys):
                ser.add_data_point(round(100 * x, 1), round(y, 2))
        gf = sh.add_chart(XL_CHART_TYPE.XY_SCATTER_SMOOTH_NO_MARKERS, I(fx), I(fy), I(fw), I(fh), cd)
        ch = gf.chart
        chart_base(ch, legend=XL_LEGEND_POSITION.TOP)
        series_line(ch.series[0], GRAY, width=1.25, dash=MSO_LINE_DASH_STYLE.DASH)
        for ser, (_, _, col) in zip(list(ch.series)[1:], curves):
            series_line(ser, col)
        style_axis(ch.category_axis, grid=True, fmt='0"%"', mn=0, mx=100, major=50)
        style_axis(ch.value_axis, grid=True, fmt='0"¢"', mn=0, mx=100, major=50)
        manual_layout(ch, 0.14, 0.2, 0.82, 0.63)
        m = PlotMap(fx, fy, fw, fh, 0.14, 0.2, 0.82, 0.63, (0, 100), (0, 100))
        if k == 0:
            text(sh, m.x(30), m.y(19), 2.0, 0.5, "cheap contracts overpaid, whatever they insure", size=11)
        else:
            text(sh, m.x(4), m.y(62), 1.6, 0.5, "priced above its probability", size=11)
            text(sh, m.x(62), m.y(36), 1.4, 0.3, "priced below", size=11)
        text(sh, fx + 0.6, fy + fh - 0.25, fw - 0.6, 0.3, "true probability of the event", size=12, color=SLATE,
             align="c")


def asset_predictions(prs, LIB):
    s = lib_page(prs, LIB, "Asset 03 · slide 3 · native table", "Hypotheses: what each explanation predicts",
                 "Native table. Amber-wash cells = where the two explanations disagree (the decisive tests).")
    rows = [["", "Test", "Longshot bias predicts", "Insurance premium predicts"],
            [[("H1", {"color": BLUE, "bold": True})], "Cheap contract that pays in a bad state", "Overpriced",
             "Overpriced"],
            [[("H2", {"color": AMBER, "bold": True})], "Cheap contract that pays in a good state, same price",
             "Overpriced", "Fair or underpriced"],
            [[("H2", {"color": AMBER, "bold": True})], "Bitcoin crash tail vs rally tail, same price",
             "Same premium", "Crash premium larger"],
            [[("H3", {"color": BLUE, "bold": True})], "As risk rises (volatility, time to resolution)", "No change",
             "Premium rises"]]
    tbl = s.shapes.add_table(5, 4, I(0.55), I(1.4), I(8.9), I(4.2)).table
    style_table(tbl, rows, [0.65, 3.65, 2.2, 2.4], size=14, highlight={(2, 3), (3, 3), (4, 3)}, row_h=0.9,
                head_size=13)
    text(s.shapes, 0.55, 5.85, 8.9, 0.3, [[("■  ", {"color": AMBER, "size": 11}),
                                           ("Amber cells: the decisive tests, where the two explanations disagree", {})]],
         size=12, color=SLATE)


def asset_pipeline(prs, LIB):
    s = lib_page(prs, LIB, "Asset 04 · slide 4 · shapes", "Pipeline: six stages, rules fixed in advance",
                 "Group of native shapes, full-width zone of layout C. Build and Test are emphasis cards.")
    stages = [("Sources", ["Kalshi API:|macro + Bitcoin", "Deribit options,|FRED / ALFRED", "Bloomberg survey,|S&P 500, FOMC"]),
              ("Ingest", ["7 Python|download scripts", "cached, resumable;|raw never edited", "uv-locked|environment"]),
              ("Clean", ["true release|times rebuilt", "strikes parsed|from tickers", "quotes: spread|≤ 10¢, fresh"]),
              ("Build", ["Macro panel:|contract × horizon", "+ real-time|bad-state labels", "BTC panel +|option probability"]),
              ("Test", ["calibration by|price bucket", "insurance premium|+ bucket FE", "BTC tails, Kalshi|− Deribit gap"]),
              ("Stress test", ["horizon, liquidity,|labels, factor f", "bid/ask, year,|volatility regime",
                               "clusters, Holm|correction"])]
    g = s.shapes.add_group_shape()
    sh = g.shapes
    gap = 0.24
    cw = (W - 1.1 - 5 * gap) / 6
    y0, ch = 1.3, 4.35
    for i, (name, items) in enumerate(stages):
        x = 0.55 + i * (cw + gap)
        emph = name in ("Build", "Test")
        box(sh, x, y0, cw, ch, fill=WHITE if emph else ICE, line=BLUE if emph else ICE_2, lw=2 if emph else 0.75,
            radius=0.14)
        circle_num(sh, x + 0.34, y0 + 0.38, 0.4, str(i + 1), fill=BLUE if emph else NAVY)
        text(sh, x + 0.62, y0 + 0.24, cw - 0.65, 0.3, name, size=14, bold=True)
        for j, item in enumerate(items):
            a, b = item.split("|")
            bold = name == "Build" and j != 1
            text(sh, x + 0.16, y0 + 1.0 + j * 1.08, cw - 0.22, 0.8,
                 [[(a, {"bold": bold, "color": NAVY})], [(b, {"color": SLATE})]], size=11.5)
        if i < 5:
            arrow(sh, x + cw + 0.03, y0 + ch / 2, x + cw + gap - 0.03, y0 + ch / 2, color=BLUE_2, lw=1.5)
    b = box(sh, 0.55, 5.85, W - 1.1, 0.5, fill=NAVY, line=None, radius=0.1)
    shape_text(b, "Rules fixed before testing:  no look-ahead (prices strictly before the release)  ·  "
                  "errors clustered by release day / BTC day  ·  conclusions on pre-set bins", size=11.5, color=WHITE,
               align="c", inset=(0.1, 0, 0.1, 0))
    g.name = "Pipeline"


def asset_data(prs, LIB):
    s = lib_page(prs, LIB, "Asset 05 · slide 5 · native chart + shapes", "Data: coverage, scale and checks",
                 "Top: native stacked bar chart used as a timeline (first series invisible = start year). "
                 "Edit Data: column B = start (decimal year), column C = years covered; the labels are typed in "
                 "the data labels. Bottom: four KPI tiles (shapes).")
    sh = s.shapes
    rows = [("Kalshi macro contracts", 2021.5, 2026.85, "4,123 contracts · 9 series", BLUE),
            ("Kalshi Bitcoin contracts", 2024.17, 2026.85, "44,385 contracts · 894 days", BLUE),
            ("Deribit BTC options", 2024.17, 2026.85, "7.9M option trades", GRAY),
            ("Bloomberg consensus", 2021.5, 2026.85, "survey medians, 6 series", GRAY),
            ("FRED / ALFRED", 2020.0, 2026.85, "~30 series + first releases", GRAY),
            ("S&P 500 daily", 2020.0, 2026.85, "release-day stock reaction", GRAY)][::-1]
    cd = CategoryChartData()
    cd.categories = [r[0] for r in rows]
    cd.add_series("start", [r[1] for r in rows])
    cd.add_series("years covered", [round(r[2] - r[1], 2) for r in rows])
    fx, fy, fw, fh = 0.55, 1.65, W - 1.1, 3.75
    gf = sh.add_chart(XL_CHART_TYPE.BAR_STACKED, I(fx), I(fy), I(fw), I(fh), cd)
    ch = gf.chart
    chart_base(ch)
    st, sp = ch.series
    st.format.fill.background()
    st.format.line.fill.background()
    for i, r in enumerate(rows):
        pt = sp.points[i]
        pt.format.fill.solid()
        setc(pt.format.fill.fore_color, r[4])
        point_label(pt, r[3], XL_LABEL_POSITION.INSIDE_BASE, size=11, color=WHITE)
    sp.format.line.fill.background()
    ch.plots[0].gap_width = 55
    ch.plots[0].overlap = 100
    style_axis(ch.value_axis, grid=True, fmt="0", mn=2020, mx=2027, major=1)
    style_axis(ch.category_axis, line=False, size=13, color=NAVY)
    legend_keys(sh, 2.6, 1.3, [(BLUE, "Kalshi: the markets we test"), (GRAY, "benchmarks and state variables")])
    tiles = [("1,626 / 1,626", "macro settlements reproduced from first-release data"),
             ("1,562,514 / 1,562,514", "Bitcoin settlements reproduced from Kalshi's own rule"),
             ("99.85%", "of Kalshi BTC outcomes match the Deribit BTC price at the close"),
             ("6 events", "kept trading after the data came out: true release times rebuilt")]
    tw = (W - 1.1 - 3 * 0.24) / 4
    for k, (big, small) in enumerate(tiles):
        x = 0.55 + k * (tw + 0.24)
        g = sh.add_group_shape()
        box(g.shapes, x, 5.55, tw, 1.3)
        box(g.shapes, x + 0.2, 5.72, 0.34, 0.055, fill=AMBER, line=None, kind="rect")
        text(g.shapes, x + 0.2, 5.82, tw - 0.3, 0.45, big, size=20 if len(big) < 14 else 16, bold=True, anchor="m")
        text(g.shapes, x + 0.2, 6.28, tw - 0.3, 0.5, small, size=11, color=SLATE)
        g.name = f"KPI tile {k + 1}"


def asset_team_images(prs, LIB):
    s = lib_page(prs, LIB, "Asset 06 · slide 6 · images (placeholders)", "Exploratory analysis: calibration and the "
                 "bad-state beta", "These two need the full Drive data, so they are the team's existing PNGs. "
                 "To get them in the deck style: run the deck_style lines in the notebook (PRESENTATION.md, section 1) "
                 "and replace these pictures with 06a_macro_calibration.png and 06b_bad_state_beta.png "
                 "(right-click › Change Picture keeps the position).")
    s.shapes.add_picture(str(TEAM_FIG / "calibration_macro.png"), I(0.55), I(1.35), height=I(4.6))
    s.shapes.add_picture(str(TEAM_FIG / "bad_state_beta.png"), I(5.4), I(1.35), width=I(7.38))
    text(s.shapes, 0.55, 6.1, 12.2, 0.5, "Placeholder pictures: replace with the deck-style redraws from the notebook "
         "(right-click › Change Picture).", size=12, italic=True, color=SLATE)
    s = lib_page(prs, LIB, "Backup B1 · image (placeholder)", "Release times rebuilt from the official calendar",
                 "Team PNG. Replace with 05c_release_calendar.png from the notebook redraw.")
    s.shapes.add_picture(str(TEAM_FIG / "kalshi_vs_official_calendar.png"), I(0.55), I(1.4), width=I(12.2))


def asset_macro(prs, LIB):
    s = lib_page(prs, LIB, "Asset 07 · slide 7 · native chart", "Macro: no detectable insurance premium",
                 "Native XY chart. Series 'main estimate': x = premium (¢), y = row position; its x error bars are "
                 "the 95% CIs (custom values: main +3.8/−3.7, CPI +4.8/−4.9, FOMC +0.8/−0.7). 'robustness' = point "
                 "estimates. Row labels and values are text boxes aligned to the rows. Source: notebook 6b, 6c.")
    sh = s.shapes
    xr, yr = (-4, 10), (1.0, 10.4)
    fx, fy, fw, fh = 3.55, 1.3, 4.65, 4.85
    lay = (0.02, 0.02, 0.96, 0.86)
    m = PlotMap(fx, fy, fw, fh, *lay, xr, yr)
    mde = NUMBERS["macro_mde"]
    box(sh, m.x(mde), m.y(yr[1]), m.x(xr[1]) - m.x(mde), m.y(yr[0]) - m.y(yr[1]), fill=AMBER_L, line=None, kind="rect",
        name="Detectable zone")
    main = [("All macro releases", *NUMBERS["macro_main"], "1,608 contracts · 140 release days"),
            ("CPI only", *NUMBERS["macro_cpi"], ""), ("FOMC only", *NUMBERS["macro_fomc"], "a precise zero")]
    y_main = [9.3, 8.05, 6.8]
    rob = NUMBERS["macro_robust"]
    y_rob = [4.85 - i * 0.85 for i in range(len(rob))]
    cd = XyChartData()
    s_main = cd.add_series("main estimate")
    for (_, e, lo, hi, _), y in zip(main, y_main):
        s_main.add_data_point(e, y)
    s_rob = cd.add_series("robustness")
    for (_, e), y in zip(rob, y_rob):
        s_rob.add_data_point(e, y)
    s_zero = cd.add_series("zero")
    s_zero.add_data_point(0, yr[0])
    s_zero.add_data_point(0, yr[1])
    s_mde = cd.add_series("smallest detectable premium")
    s_mde.add_data_point(mde, yr[0])
    s_mde.add_data_point(mde, yr[1])
    gf = sh.add_chart(XL_CHART_TYPE.XY_SCATTER, I(fx), I(fy), I(fw), I(fh), cd)
    ch = gf.chart
    chart_base(ch)
    sm, sr, sz, sd = ch.series
    series_markers_only(sm, BLUE, msize=11)
    add_err_bars(sm, [hi - e for _, e, lo, hi, _ in main], [e - lo for _, e, lo, hi, _ in main], color=BLUE,
                 width=2.5, direction="x")
    series_markers_only(sr, GRAY, msize=8)
    series_line(sz, AXIS, width=1.25)
    series_line(sd, AMBER, width=1.75, dash=MSO_LINE_DASH_STYLE.DASH)
    style_axis(ch.category_axis, grid=True, fmt='+0"¢";"−"0"¢";0', mn=xr[0], mx=xr[1], major=2)
    style_axis(ch.value_axis, line=False, labels=False, mn=yr[0], mx=yr[1])
    manual_layout(ch, *lay)
    text(sh, 0.55, m.y(10.15) - 0.12, 2.9, 0.25, "MAIN TEST · premium ± 95% CI", size=10.5, bold=True, color=BLUE,
         align="r")
    for (name, e, lo, hi, note), y in zip(main, y_main):
        text(sh, 0.55, m.y(y) - 0.16, 2.9, 0.3, name, size=14, bold=name.startswith("All"), align="r")
        if note:
            text(sh, 0.55, m.y(y) + 0.13, 2.9, 0.22, note, size=10, color=SLATE, align="r")
        text(sh, 8.3, m.y(y) - 0.15, 1.6, 0.3, f"{ds.sgn(e)}¢  [{ds.sgn(lo)}, {ds.sgn(hi)}]", size=12,
             bold=name.startswith("All"))
    text(sh, 0.55, m.y(5.75) - 0.12, 2.9, 0.25, "ROBUSTNESS · none significant", size=10.5, bold=True, color=SLATE,
         align="r")
    for (name, e), y in zip(rob, y_rob):
        text(sh, 0.55, m.y(y) - 0.14, 2.9, 0.28, name, size=12, color=SLATE, align="r")
        text(sh, 8.3, m.y(y) - 0.14, 1.2, 0.28, f"{ds.sgn(e)}¢", size=12, color=SLATE)
    text(sh, m.x(mde) + 0.07, m.y(4.9), m.x(xr[1]) - m.x(mde) - 0.1, 1.2,
         "smallest premium this test could detect: ≈ 5.4¢ (80% power)", size=11)
    text(sh, 2.0, fy + fh + 0.04, 7.8, 0.25, "insurance premium = price of the side that pays in the bad state − "
         "its payoff (¢ per $1)", size=11, color=SLATE, align="c")
    source(sh, 0.55, 6.55, 8.9, "Kalshi Fed, CPI, jobs and GDP contracts, Jul 2021–Nov 2026, 1 day before the release. "
           "Price-bucket fixed effects absorb the longshot bias; errors clustered by release day.")


def asset_method(prs, LIB):
    s = lib_page(prs, LIB, "Asset 08 · slide 8 · shapes + native chart", "Bitcoin method: same event, two markets",
                 "Left: group of shapes (graph zone of layout B). Top right: native XY chart of the Deribit smile "
                 "(notebook 8a.2: implied vol ÷ at-the-money vol by distance; hollow = beyond 3 sd, partly the "
                 "minimum tick).")
    g = s.shapes.add_group_shape()
    sh = g.shapes
    X = lambda hrs: 1.05 + 0.44 * hrs  # noqa: E731
    text(sh, 0.55, 1.3, 8.9, 0.25, "THE PROBLEM · the two contracts end at different times", size=10.5, bold=True,
         color=SLATE)
    b = box(sh, X(0), 1.72, X(6) - X(0), 0.42, fill=BLUE, line=None, radius=0.1)
    shape_text(b, "Kalshi: BTC above K?  6h", size=12, color=WHITE, bold=True, inset=(0.12, 0, 0.05, 0))
    text(sh, X(6) + 0.12, 1.8, 2.6, 0.3, "← the bet we want to price", size=11, color=SLATE)
    b = box(sh, X(0), 2.32, X(16.5) - X(0), 0.42, fill=NAVY_2, line=None, radius=0.1)
    shape_text(b, "Deribit option  16–17h", size=12, color=WHITE, bold=True, inset=(0.12, 0, 0.05, 0))
    hatch = box(sh, X(6), 2.32, X(16.5) - X(6) - 0.1, 0.42, fill=None, line=None, kind="rect")
    hatch.fill.patterned()
    hatch.fill.pattern = MSO_PATTERN.WIDE_UPWARD_DIAGONAL
    setc(hatch.fill.fore_color, BLUE_3)
    setc(hatch.fill.back_color, NAVY_2)
    b = box(sh, X(8.6), 2.4, 2.6, 0.26, fill=NAVY_2, line=None, radius=0.05)
    shape_text(b, "10–11 extra hours, night included", size=10.5, color=WHITE, align="c", inset=(0, 0, 0, 0))
    hline(sh, X(0), 3.02, X(17.3))
    for hrs, top, bot in [(0, "11:00 ET", "we read both prices"), (6, "17:00 ET", "Kalshi settles"),
                          (16.5, "08:00 UTC (+1 day)", "Deribit expires")]:
        c = sh.add_connector(MSO_CONNECTOR.STRAIGHT, I(X(hrs)), I(2.94), I(X(hrs)), I(3.1))
        strip_style(c)
        setc(c.line.color, SLATE)
        text(sh, X(hrs) - 0.9, 3.15, 1.8, 0.5, [[(top, {"bold": True})], [(bot, {"color": SLATE})]], size=11,
             align="c")
    text(sh, 0.55, 3.85, 8.9, 0.25, "OUR FIX · carry the option market's volatility over to Kalshi's horizon",
         size=10.5, bold=True, color=SLATE)
    steps = [("1", "Fit the smile", "implied vol by strike from the last 2 hours of Deribit trades"),
             ("2", "Rescale to 6 hours", "σ√τ × f, f ≈ 1.14: US hours are more volatile than the night"),
             ("3", "Read every strike", "at the same distance in std. dev. → risk-neutral P(BTC > K)")]
    cw, gp = 2.75, 0.325
    for i, (num, head, body) in enumerate(steps):
        x = 0.55 + i * (cw + gp)
        box(sh, x, 4.2, cw, 1.45, radius=0.12)
        circle_num(sh, x + 0.32, 4.52, 0.36, num, fill=BLUE)
        text(sh, x + 0.6, 4.38, cw - 0.65, 0.3, head, size=13, bold=True)
        text(sh, x + 0.16, 4.85, cw - 0.3, 0.75, body, size=11, color=SLATE)
        if i < 2:
            arrow(sh, x + cw + 0.03, 4.92, x + cw + gp - 0.03, 4.92)
    b = box(sh, 0.55, 5.85, 8.9, 0.5, fill=NAVY, line=None, radius=0.1)
    shape_text(b, "Checks: correlation with Kalshi 0.998 · 0 of 35,624 probabilities break the ladder · "
                  "method bias ≤ 0.56¢", size=11.5, color=WHITE, align="c")
    g.name = "Bitcoin method"
    smile_chart(s.shapes, 9.85, 1.3, 2.95, 2.9)


def smile_chart(sh, fx, fy, fw, fh):
    panel_title(sh, fx, fy, fw, "Options price fat tails, more on the crash side", size=11)
    text(sh, fx, fy + 0.42, fw, 0.2, "implied vol as % of at-the-money vol", size=9, color=SLATE)
    cd = XyChartData()
    below = [(0, 1.0)] + [(-d, v) for d, v in NUMBERS["smile_below"]]
    above = [(0, 1.0)] + [(d, v) for d, v in NUMBERS["smile_above"]]
    for name, pts in (("strikes below the price (crash side)", below), ("strikes above (rally side)", above)):
        ser = cd.add_series(name)
        for x, y in pts:
            ser.add_data_point(x, y)
    bs = cd.add_series("Black-Scholes: one vol")
    bs.add_data_point(-4, 1)
    bs.add_data_point(4, 1)
    gf = sh.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, I(fx), I(fy + 0.6), I(fw), I(fh - 0.6), cd)
    ch = gf.chart
    chart_base(ch, size=9)
    sc, sr, sb = ch.series
    for ser, col, pts in ((sc, AMBER, below), (sr, BLUE, above)):
        series_line(ser, col, width=2, marker=True, msize=6)
        for i, (x, _) in enumerate(pts):
            if abs(x) >= 3:
                mk = ser.points[i].marker
                mk.style = XL_MARKER_STYLE.CIRCLE
                mk.size = 7
                mk.format.fill.solid()
                setc(mk.format.fill.fore_color, WHITE)
                mk.format.line.width = Pt(1.5)
                setc(mk.format.line.color, col)
    series_line(sb, GRAY, width=1, dash=MSO_LINE_DASH_STYLE.DASH)
    style_axis(ch.category_axis, fmt='+0;"−"0;"ATM"', mn=-4, mx=4, major=1, size=9)
    style_axis(ch.value_axis, grid=True, fmt='0%', mn=0.9, mx=1.9, major=0.2, size=9)
    text(sh, fx, fy + fh + 0.02, fw, 0.62,
         [[("● ", {"color": AMBER}), ("below the price (crash side)", {})],
          [("● ", {"color": BLUE}), ("above (rally side)  ", {}), ("- - ", {"color": GRAY}), ("one vol", {})]],
         size=9.5, color=NAVY)


def asset_tails(prs, LIB):
    s = lib_page(prs, LIB, "Asset 09 · slide 9 · native charts", "Bitcoin: both tails overpriced, crash not dearer",
                 "Two native column charts. Error bars = 95% CIs rebuilt from the notebook t-statistics "
                 "(se = estimate / t): Kalshi crash ±0.86, rally ±0.85; Deribit ±0.86, ±0.84; crash extra "
                 "±1.90. Source: notebook 9b, 9c, 9c.2 (6h, strikes 1–3 sd).")
    sh = s.shapes
    panel_title(sh, 0.55, 1.3, 5.5, "Both tails cost more than they pay, in Kalshi and in options")
    cd = CategoryChartData()
    cd.categories = ["Kalshi price", "Deribit option probability"]
    vals = {"crash: BTC ends below K": [NUMBERS["k_crash"], NUMBERS["d_crash"]],
            "rally: BTC ends above K": [NUMBERS["k_rally"], NUMBERS["d_rally"]]}
    for name, v in vals.items():
        cd.add_series(name, [e for e, _ in v])
    gf = sh.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, I(0.55), I(1.9), I(5.5), I(4.4), cd)
    ch = gf.chart
    chart_base(ch, legend=XL_LEGEND_POSITION.TOP)
    for ser, col, v in zip(ch.series, (AMBER, BLUE), vals.values()):
        series_fill(ser, col)
        for i, (e, _) in enumerate(v):
            point_label(ser.points[i], ds.sgn(e, 2, "¢"), XL_LABEL_POSITION.INSIDE_BASE, size=12, color=WHITE)
        half = [ci(x)[2] - ci(x)[0] for x in v]
        add_err_bars(ser, half, half, color=NAVY, width=1.75)
    ch.plots[0].gap_width = 90
    ch.plots[0].overlap = -12
    style_axis(ch.value_axis, grid=True, fmt='+0"¢";"−"0"¢";0', mn=0, mx=4.5, major=1)
    style_axis(ch.category_axis, size=13, color=NAVY)
    text(sh, 0.55, 6.32, 5.5, 0.25, "price − realised frequency (¢ per $1)", size=11, color=SLATE, align="c")

    panel_title(sh, 6.35, 1.3, 3.1, "Extra premium on the crash side at the same price")
    cd = CategoryChartData()
    ke, de = NUMBERS["k_is_crash"][0], NUMBERS["d_is_crash"][0]
    cd.categories = [f"Kalshi  {ds.sgn(ke, 2)}¢", f"Deribit  {ds.sgn(de, 2)}¢"]
    cd.add_series("crash minus rally, same price", [ke, de])
    gf = sh.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, I(6.35), I(1.9), I(3.1), I(4.4), cd)
    ch = gf.chart
    chart_base(ch)
    ser = ch.series[0]
    series_fill(ser, NAVY)
    half = [ci(NUMBERS["k_is_crash"])[2] - ke, ci(NUMBERS["d_is_crash"])[2] - de]
    add_err_bars(ser, half, half, color=NAVY, width=1.75)
    ch.plots[0].gap_width = 160
    style_axis(ch.value_axis, grid=True, fmt='+0"¢";"−"0"¢";0', mn=-3, mx=3, major=1)
    style_axis(ch.category_axis, size=12, color=NAVY, low=True)
    text(sh, 6.35, 6.32, 3.1, 0.25, "interval covers 0: no crash premium", size=11, color=SLATE, align="c")
    source(sh, 0.55, 6.62, 8.9, "Kalshi daily BTC contracts, Mar 2024–Nov 2026, 6h before the 17:00 ET close; strikes "
           "1–3 std. dev. from the BTC price (~810 days per side). 95% CIs, errors clustered by day.")


def asset_gap(prs, LIB):
    s = lib_page(prs, LIB, "Asset 10 · slide 10 · native charts", "Kalshi vs options: far-tail gap, shrinking",
                 "Left: native column chart; the gray band behind it = within the method's error (≤ 0.56¢, notebook "
                 "8a.5). Right: native line chart, gap by year at 1–3 sd (notebook 9e.7); the dashed series is the "
                 "0.56¢ bound. All 95% CIs within ±0.2¢.")
    sh = s.shapes
    panel_title(sh, 0.55, 1.3, 5.3, "Same event, same time: Kalshi charges more in the far tail")
    fx, fy, fw, fh = 0.55, 1.9, 5.3, 4.4
    lay = (0.13, 0.13, 0.84, 0.72)
    yr = (-0.5, 2.0)
    m = PlotMap(fx, fy, fw, fh, *lay, (0, 1), yr)
    bound = NUMBERS["bound"]
    box(sh, m.x(0), m.y(bound), m.x(1) - m.x(0), m.y(0) - m.y(bound), fill=GRID, line=None, kind="rect",
        name="Method error band")
    text(sh, m.x(0.5) - 0.42, m.y(bound) + 0.02, 0.84, 0.55, "within the method's error (≤ 0.56¢)", size=9,
         color=SLATE, align="c")
    cd = CategoryChartData()
    cd.categories = list(NUMBERS["gap"].keys())
    cd.categories = ["1–2 std. dev.", "2–3 std. dev. (far tail)"]
    cd.add_series("crash tail", [v[0] for v in NUMBERS["gap"].values()])
    cd.add_series("rally tail", [v[1] for v in NUMBERS["gap"].values()])
    gf = sh.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, I(fx), I(fy), I(fw), I(fh), cd)
    ch = gf.chart
    chart_base(ch, legend=XL_LEGEND_POSITION.TOP)
    for k, (ser, col) in enumerate(zip(ch.series, (AMBER, BLUE))):
        series_fill(ser, col)
        for i, v in enumerate(NUMBERS["gap"].values()):
            point_label(ser.points[i], ds.sgn(v[k], 2), XL_LABEL_POSITION.OUTSIDE_END, size=12)
    ch.plots[0].gap_width = 110
    ch.plots[0].overlap = -12
    style_axis(ch.value_axis, grid=True, labels=False, mn=yr[0], mx=yr[1], major=0.5)
    style_axis(ch.category_axis, size=12, color=NAVY, low=True)
    manual_layout(ch, *lay)
    text(sh, fx, fy + fh + 0.02, fw, 0.25, "Kalshi price − Deribit probability (¢ per $1); gridlines every 0.5¢",
         size=11, color=SLATE, align="c")

    panel_title(sh, 6.15, 1.3, 3.3, "The gap shrinks as Kalshi becomes liquid (1–3 sd)")
    cd = CategoryChartData()
    cd.categories = ["2024", "2026*"]
    c24, r24 = NUMBERS["gap_2024"]
    c26, r26 = NUMBERS["gap_2026"]
    cd.add_series("crash", [c24, c26])
    cd.add_series("rally", [r24, r26])
    cd.add_series("method error", [bound, bound])
    gf = sh.add_chart(XL_CHART_TYPE.LINE_MARKERS, I(6.15), I(1.9), I(3.3), I(4.05), cd)
    ch = gf.chart
    chart_base(ch)
    sc_, sr_, sb_ = ch.series
    for ser, col, (v0, v1) in ((sc_, AMBER, (c24, c26)), (sr_, BLUE, (r24, r26))):
        series_line(ser, col, marker=True, msize=10)
        ser.smooth = False
        point_label(ser.points[0], f"{v0:.2f}", XL_LABEL_POSITION.LEFT)
        point_label(ser.points[1], f"{v1:.2f}", XL_LABEL_POSITION.RIGHT)
    series_line(sb_, GRAY, width=1.25, dash=MSO_LINE_DASH_STYLE.DASH)
    sb_.smooth = False
    style_axis(ch.value_axis, grid=True, labels=False, mn=0, mx=1.6, major=0.5)
    style_axis(ch.category_axis, size=12, color=NAVY)
    legend_keys(sh, 6.3, 5.98, [(AMBER, "crash"), (BLUE, "rally"), (GRAY, "method error")], size=10.5, gap=0.12)
    text(sh, 6.15, 6.3, 3.3, 0.25, "median Kalshi spread: 4¢ (2024) → 1¢ (2026*)", size=11, color=SLATE,
         align="c")
    source(sh, 0.55, 6.62, 8.9, "6h before the close. Gap = Kalshi mid − Deribit risk-neutral probability of the "
           "same tail event; all 95% CIs within ±0.2¢ (clustered by day). *2026 is a partial year.")


def asset_fear(prs, LIB):
    s = lib_page(prs, LIB, "Asset 11 · slide 11 · native charts", "Bitcoin: no fear premium, nothing to capture",
                 "Two native column charts (values typed in the labels). Left: Kalshi premium by BTC volatility regime, "
                 "DVOL terciles (notebook 9e.2). Right: premium at the bid / mid / ask (notebook 9e.6, 9b). 6h, strikes "
                 "1–3 sd; fees not modelled.")
    sh = s.shapes
    panels = [(0.55, "Same premium on calm and volatile days", ["calm days", "middle", "volatile days"],
               NUMBERS["regime_crash"], NUMBERS["regime_rally"]),
              (5.05, "What a trader actually gets", ["at the bid (seller)", "at the mid", "at the ask (buyer)"],
               NUMBERS["exec_crash"], NUMBERS["exec_rally"])]
    for x, title, cats, cr, ra in panels:
        panel_title(sh, x, 1.3, 4.3, title)
        cd = CategoryChartData()
        cd.categories = cats
        cd.add_series("crash tail", cr)
        cd.add_series("rally tail", ra)
        gf = sh.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, I(x), I(1.75), I(4.4), I(4.5), cd)
        ch = gf.chart
        chart_base(ch, legend=XL_LEGEND_POSITION.TOP)
        for ser, col, vals in ((ch.series[0], AMBER, cr), (ch.series[1], BLUE, ra)):
            series_fill(ser, col)
            for i, v in enumerate(vals):
                point_label(ser.points[i], ds.sgn(v, 2), XL_LABEL_POSITION.OUTSIDE_END, size=11)
        ch.plots[0].gap_width = 80
        ch.plots[0].overlap = -10
        style_axis(ch.value_axis, grid=True, fmt='+0"¢";"−"0"¢";0', mn=0, mx=5, major=1)
        style_axis(ch.category_axis, size=11, color=NAVY)
    lo, hi = NUMBERS["gap_at_bid"]
    text(sh, 5.05, 6.28, 4.4, 0.3, f"at the bid, Kalshi ≈ options ({ds.sgn(lo, 2)} to {ds.sgn(hi, 2)}¢)", size=10.5, color=SLATE)
    source(sh, 0.55, 6.62, 8.9, "Kalshi daily BTC contracts, 6h before the close, strikes 1–3 std. dev. Left: DVOL "
           "terciles; calm → volatile change not significant. Right: Kalshi price − realised frequency; fees not modelled.")


def asset_scorecard(prs, LIB):
    s = lib_page(prs, LIB, "Asset 12 · slide 12 · native table", "Scorecard: hypotheses against the evidence",
                 "Native table; the verdict glyphs are coloured text (✕ Gray, – Amber, ✓ Blue), so they edit like "
                 "words.")

    def verdict(kind, lab):
        col, glyph = {"no": (GRAY, "✕"), "partly": (AMBER, "–"), "yes": (BLUE, "✓")}[kind]
        return [(glyph + "  ", {"color": col, "bold": True, "size": 16}), (lab, {"bold": True})]

    rows = [["", "Hypothesis", "Verdict", "Key evidence"],
            [[("H1", {"color": BLUE, "bold": True})], "Bad-state macro contracts carry an insurance premium",
             verdict("no", "Not detected"), "+1.7¢, CI −2.0 to +5.5; Fed −0.4¢ [−1.1, +0.4]; premia > 5.5¢ ruled out"],
            [[("H2", {"color": BLUE, "bold": True})], "Overpricing reflects risk, not a longshot bias",
             verdict("partly", "Longshot, not risk"), "BTC tails +2.5¢ / +3.0¢ on BOTH sides; crash = rally at the "
                                                      "same price"],
            [[("H3", {"color": BLUE, "bold": True})], "The premium grows with risk", verdict("no", "Not detected"),
             "flat across 30 / 7 / 1 days; the rise on volatile BTC days goes once the method is corrected"],
            [[("HX", {"color": BLUE, "bold": True})], "Kalshi prices like the option market",
             verdict("yes", "Yes, except far tails"), "correlation 0.998; +1.3 / +1.6¢ above options at 2–3 sd, "
                                                       "shrinking"]]
    tbl = s.shapes.add_table(5, 4, I(0.55), I(1.4), I(8.9), I(4.6)).table
    style_table(tbl, rows, [0.6, 2.75, 2.25, 3.3], size=13, row_h=1.02, head_size=12)
    for r in range(1, 5):
        for p in tbl.cell(r, 3).text_frame.paragraphs:
            for run in p.runs:
                run.font.size = Pt(12)
                setc(run.font.color, SLATE)


def asset_next(prs, LIB):
    s = lib_page(prs, LIB, "Asset 13 · slide 13 · shapes", "Limits and next steps",
                 "Group of native shapes, full-width zone of layout C. Change the 'this week' chip if the live test "
                 "does not happen.")
    g = s.shapes.add_group_shape()
    sh = g.shapes
    box(sh, 0.55, 1.3, 4.6, 4.75, radius=0.14)
    text(sh, 0.8, 1.48, 3, 0.25, "LIMITS", size=10.5, bold=True, color=SLATE)
    lim = [("Few macro events", "140 release days: can only see premia above ≈ 5.4¢"),
           ("Fragile bad-state labels", "stock reaction to news is noisy and flips sign"),
           ("Rare far-tail outcomes", "BTC 2–3 sd tails happen in < 1% of quotes"),
           ("Fees not modelled", "a 1–2¢ premium is fee-sized")]
    for j, (head, body) in enumerate(lim):
        y = 1.95 + j * 1.0
        box(sh, 0.8, y + 0.05, 0.07, 0.62, fill=AMBER, line=None, kind="rect")
        text(sh, 1.02, y, 3.95, 0.3, head, size=14, bold=True)
        text(sh, 1.02, y + 0.33, 3.95, 0.5, body, size=11.5, color=SLATE)
    text(sh, 5.6, 1.48, 3, 0.25, "NEXT STEPS", size=10.5, bold=True, color=SLATE)
    steps = [("Live test", "9 Dec FOMC · 10 Dec CPI · score Kalshi prices out of sample", "this week"),
             ("Weather placebo", "temperature contracts · a longshot benchmark with no risk", "data in hand"),
             ("Rates (H4)", "Kalshi vs 2y yield & SOFR · Piazzesi–Swanson regression", "next"),
             ("ML calibration (H5)", "LightGBM, monotone in price · validated release by release", "next"),
             ("Who earns it?", "maker vs taker trades · Polymarket cross-check", "later")]
    c = sh.add_connector(MSO_CONNECTOR.STRAIGHT, I(5.78), I(2.05), I(5.78), I(5.65))
    strip_style(c)
    c.line.width = Pt(2)
    setc(c.line.color, BLUE_3)
    for j, (head, sub, tag) in enumerate(steps):
        y = 2.0 + j * 0.9
        box(sh, 5.65, y - 0.05, 0.26, 0.26, fill=BLUE if j == 0 else WHITE, line=BLUE, lw=1.75, kind="oval")
        text(sh, 6.1, y - 0.12, 5.0, 0.3, head, size=14, bold=True)
        text(sh, 6.1, y + 0.2, 5.3, 0.3, sub, size=11.5, color=SLATE)
        b = box(sh, 11.45, y - 0.08, 1.33, 0.36, fill=AMBER_L if j == 0 else ICE, line=AMBER if j == 0 else ICE_2,
                radius=0.18)
        shape_text(b, tag, size=11, bold=True, align="c", inset=(0.03, 0, 0.03, 0))
    g.name = "Limits and next steps"


# ============================================================================================
# cover, sections, packaging
# ============================================================================================
def cover(prs, A):
    s = prs.slides.add_slide(A)
    for ph in list(s.placeholders):
        idx = ph.placeholder_format.idx
        if idx == 13:
            ph.text_frame.text = "PRESENTATION TEMPLATE · ASSET LIBRARY"
        elif idx == 0:
            ph.text_frame.text = "Prediction markets and risk premia"
        elif idx == 1:
            ph.text_frame.text = "Design template, layouts and every graph, all native and editable"
        elif idx == 14:
            ph.text_frame.text = ("Cecilia Lo Cicero · Sara Pulidori · Alissa Sharuda · Nico Visentin\n"
                                  "Finance with Big Data 20598 · Bocconi · December 2026")
        else:
            ph._element.getparent().remove(ph._element)
    b = box(s.shapes, 6.9, 1.55, 5.9, 5.0, fill=WHITE, line=None, radius=0.16, name="How to use")
    shape_text(b, [[("How to use this file", {"bold": True, "size": 18})],
                   [("1  ", {"bold": True, "color": AMBER}), ("New slide: Home › New Slide › layout A, B or C.", {})],
                   [("2  ", {"bold": True, "color": AMBER}), ("Assets: copy a chart, table or group from its page "
                                                              "and paste it on your slide: it lands in the right "
                                                              "zone.", {})],
                   [("3  ", {"bold": True, "color": AMBER}), ("Charts are native: right-click › Edit Data. Sources "
                                                              "and error-bar values: caption under each page.", {})],
                   [("4  ", {"bold": True, "color": AMBER}), ("Colours and fonts are theme-wide: Design › "
                                                              "Variants › Colours / Fonts.", {})],
                   [("5  ", {"bold": True, "color": AMBER}), ("Script and slide plan: PRESENTATION.md.", {})]],
               size=14, anchor="t", inset=(0.35, 0.3, 0.35, 0.2))
    for p in b.text_frame.paragraphs:
        p.space_after = Pt(10)



def add_sections(prs, groups):
    """groups: [(name, [slide, ...]), ...] -> PowerPoint sections (p14:sectionLst)."""
    p14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
    pres = prs.part._element
    ext_lst = pres.find(qn("p:extLst"))
    if ext_lst is None:
        ext_lst = etree.SubElement(pres, qn("p:extLst"))
    ext = etree.SubElement(ext_lst, qn("p:ext"), uri="{521415D9-36F7-43E2-AB2F-B90AF26B5E84}")
    sl = etree.SubElement(ext, f"{{{p14}}}sectionLst", nsmap={"p14": p14})
    for name, slides in groups:
        sec = etree.SubElement(sl, f"{{{p14}}}section", name=name, id="{" + str(uuid.uuid4()).upper() + "}")
        ids = etree.SubElement(sec, f"{{{p14}}}sldIdLst")
        for slide in slides:
            etree.SubElement(ids, f"{{{p14}}}sldId", id=str(slide.slide_id))


def drop_thumbnail(path):
    """Remove the stale template thumbnail shipped with python-pptx's default file."""
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename == "docProps/thumbnail.jpeg":
                continue
            data = zin.read(item.filename)
            if item.filename == "_rels/.rels":
                root = etree.fromstring(data)
                for rel in list(root):
                    if rel.get("Target", "").endswith("thumbnail.jpeg"):
                        root.remove(rel)
                data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
            info = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            info.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(info, data)
    tmp.replace(path)


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = I(W), I(H)
    set_theme(prs)
    A, B, C, LIB = build_layouts(prs)
    prs.core_properties.title = "Prediction markets and risk premia: presentation assets"
    prs.core_properties.author = "Finance with Big Data group"

    cover(prs, A)
    n0 = len(prs.slides)
    page_colours(prs, LIB)
    page_type(prs, LIB)
    page_components(prs, LIB)
    page_layouts(prs, LIB)
    page_graph_rules(prs, LIB)
    n1 = len(prs.slides)
    asset_hook(prs, LIB)
    asset_theory(prs, LIB)
    asset_predictions(prs, LIB)
    asset_pipeline(prs, LIB)
    asset_data(prs, LIB)
    asset_team_images(prs, LIB)
    n_backup = len(prs.slides) - 1
    asset_macro(prs, LIB)
    asset_method(prs, LIB)
    asset_tails(prs, LIB)
    asset_gap(prs, LIB)
    asset_fear(prs, LIB)
    asset_scorecard(prs, LIB)
    asset_next(prs, LIB)
    sl = list(prs.slides)
    backup = sl[n_backup]
    # move the backup page to the end
    lst = prs.slides._sldIdLst
    el = lst[n_backup]
    lst.remove(el)
    lst.append(el)
    sl = list(prs.slides)
    add_sections(prs, [("Read me", sl[:n0]), ("Design template", sl[n0:n1]),
                       ("Graphs by slide", sl[n1:-1]), ("Backup", [backup])])
    prs.save(OUT)
    drop_thumbnail(OUT)
    print("wrote", OUT, "·", len(prs.slides), "pages")


if __name__ == "__main__":
    main()
