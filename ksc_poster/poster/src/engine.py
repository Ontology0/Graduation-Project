"""Poster engine: one element list (mm coordinates) -> HTML and editable PPTX.

Element kinds
  rect(x, y, w, h, fill, line, lw, r)      rectangle / rounded rectangle (r = corner radius, mm)
  ellipse(x, y, w, h, fill, line, lw)
  poly(points, fill, line, lw, closed)     polygon / polyline, points in mm
  line(x1, y1, x2, y2, color, lw, arrow)  straight line, optional arrow at end
  text(x, y, w, h, body, size, ...)       text box; body uses inline markup (see parse_runs)
  group(name, children)                   becomes a PowerPoint group (shown in the selection pane)

Inline markup inside text bodies
  {style:text}   style = colour name and/or flags joined with '.', e.g. {lime.b:0.6123}, {b:굵게}, {muted.s15:작게}
                  flags: b (bold), i (italic), sNN (font size in pt), u (underline), sub / sup (아래·위 첨자)
  \n             new line (each line becomes a paragraph in PowerPoint)
"""
from __future__ import annotations

from dataclasses import dataclass, field
import html
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt
from lxml import etree

FONT = "Apple SD Gothic Neo"
MM = 36000  # EMU per mm

PALETTE = {
    "black": "#080b10",
    "panel": "#10171e",
    "card": "#0c1218",
    "white": "#f2f5f5",
    "muted": "#d4dde4",
    "dim": "#aab7c1",
    "line": "#4b5c68",
    "cardline": "#42525e",
    "lime": "#cdff5f",
    "cyan": "#5de5ff",
    "pink": "#ff7aa9",
    "gray": "#9aaaba",
    "amber": "#ffd166",
    "violet": "#b9a2ff",
    "dark": "#1a242d",
    "grid": "#35434d",
    "limebg": "#131b12",
    "ink": "#25321a",
}


def col(value: str | None) -> str | None:
    if value is None:
        return None
    return PALETTE.get(value, value)


# ---------------------------------------------------------------- elements
@dataclass
class El:
    kind: str
    name: str = ""
    props: dict = field(default_factory=dict)
    children: list = field(default_factory=list)


def rect(x, y, w, h, fill=None, line=None, lw=0.6, r=0.0, name=""):
    return El("rect", name, dict(x=x, y=y, w=w, h=h, fill=fill, line=line, lw=lw, r=r))


def ellipse(x, y, w, h, fill=None, line=None, lw=0.6, name=""):
    return El("ellipse", name, dict(x=x, y=y, w=w, h=h, fill=fill, line=line, lw=lw))


def poly(points, fill=None, line=None, lw=0.6, closed=True, name=""):
    return El("poly", name, dict(points=points, fill=fill, line=line, lw=lw, closed=closed))


def line(x1, y1, x2, y2, color="muted", lw=0.6, arrow=False, dash=False, name=""):
    return El("line", name, dict(x1=x1, y1=y1, x2=x2, y2=y2, color=color, lw=lw, arrow=arrow, dash=dash))


def text(x, y, w, h, body, size=20, color="white", bold=False, align="l", valign="t",
         lh=1.25, fill=None, name="", pad=0.0, tracking=0.0):
    return El("text", name, dict(x=x, y=y, w=w, h=h, body=body, size=size, color=color, bold=bold,
                                 align=align, valign=valign, lh=lh, fill=fill, pad=pad, tracking=tracking))


def group(name, children):
    flat = []
    for child in children:
        if isinstance(child, list):
            flat.extend(child)
        elif child is not None:
            flat.append(child)
    return El("group", name, {}, flat)


# ---------------------------------------------------------------- markup
RUN = re.compile(r"\{([a-z0-9.#]+):([^{}]*)\}")


def parse_lines(body: str, base: dict) -> list[list[tuple[str, dict]]]:
    """Parse the whole body, then split runs at line breaks (spans may cross lines)."""
    lines: list[list[tuple[str, dict]]] = [[]]
    for chunk, style in parse_runs(body, base):
        pieces = chunk.split("\n")
        for k, piece in enumerate(pieces):
            if k:
                lines.append([])
            if piece:
                lines[-1].append((piece, style))
    return lines


def parse_runs(line_text: str, base: dict) -> list[tuple[str, dict]]:
    runs, pos = [], 0
    for match in RUN.finditer(line_text):
        if match.start() > pos:
            runs.append((line_text[pos:match.start()], dict(base)))
        style = dict(base)
        for token in match.group(1).split("."):
            if token == "b":
                style["bold"] = True
            elif token == "n":
                style["bold"] = False
            elif token == "i":
                style["italic"] = True
            elif token == "u":
                style["underline"] = True
            elif token in ("sub", "sup"):
                style["script"] = token
            elif token.startswith("s") and token[1:].replace("p", ".").replace(".", "", 1).isdigit():
                style["size"] = float(token[1:].replace("p", "."))
            else:
                style["color"] = token
        runs.append((match.group(2), style))
        pos = match.end()
    if pos < len(line_text):
        runs.append((line_text[pos:], dict(base)))
    return runs


# ---------------------------------------------------------------- HTML
def _svg_wrap(inner: str) -> str:
    return ('<svg class="shape" viewBox="0 0 594 841" preserveAspectRatio="none">' + inner + "</svg>")


def _stroke(line_color, lw):
    if not line_color:
        return 'stroke="none"'
    return f'stroke="{col(line_color)}" stroke-width="{lw}"'


def html_element(el: El, out: list[str]):
    p = el.props
    if el.kind == "group":
        out.append(f'<div class="group" data-name="{html.escape(el.name)}">')
        for child in el.children:
            html_element(child, out)
        out.append("</div>")
    elif el.kind == "rect":
        fill = col(p["fill"]) or "none"
        out.append(_svg_wrap(
            f'<rect x="{p["x"]}" y="{p["y"]}" width="{p["w"]}" height="{p["h"]}" rx="{p["r"]}" '
            f'fill="{fill}" {_stroke(p["line"], p["lw"])}/>'))
    elif el.kind == "ellipse":
        fill = col(p["fill"]) or "none"
        out.append(_svg_wrap(
            f'<ellipse cx="{p["x"] + p["w"] / 2}" cy="{p["y"] + p["h"] / 2}" rx="{p["w"] / 2}" ry="{p["h"] / 2}" '
            f'fill="{fill}" {_stroke(p["line"], p["lw"])}/>'))
    elif el.kind == "poly":
        pts = " ".join(f"{x},{y}" for x, y in p["points"])
        tag = "polygon" if p["closed"] else "polyline"
        fill = col(p["fill"]) or "none"
        out.append(_svg_wrap(
            f'<{tag} points="{pts}" fill="{fill}" {_stroke(p["line"], p["lw"])} stroke-linejoin="round" stroke-linecap="round"/>'))
    elif el.kind == "line":
        color = col(p["color"])
        marker = ""
        if p["arrow"]:
            # arrowhead drawn as a polygon so HTML and PPTX look the same
            import math
            dx, dy = p["x2"] - p["x1"], p["y2"] - p["y1"]
            length = math.hypot(dx, dy) or 1
            ux, uy = dx / length, dy / length
            size = max(2.2, p["lw"] * 3.2)
            bx, by = p["x2"] - ux * size, p["y2"] - uy * size
            px, py = -uy * size * 0.55, ux * size * 0.55
            marker = (f'<polygon points="{p["x2"]},{p["y2"]} {bx + px},{by + py} {bx - px},{by - py}" fill="{color}"/>')
            x2, y2 = bx + ux * 0.2, by + uy * 0.2
        else:
            x2, y2 = p["x2"], p["y2"]
        dash = ' stroke-dasharray="1.6 1.2"' if p["dash"] else ""
        out.append(_svg_wrap(
            f'<line x1="{p["x1"]}" y1="{p["y1"]}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{p["lw"]}"{dash}/>' + marker))
    elif el.kind == "text":
        base = dict(color=p["color"], bold=p["bold"], size=p["size"], italic=False, underline=False)
        lines_html = []
        for runs in parse_lines(p["body"], base):
            spans = []
            for chunk, st in runs:
                css = [f"color:{col(st['color'])}", f"font-size:{st['size']}pt",
                       f"font-weight:{750 if st['bold'] else 400}"]
                if st.get("italic"):
                    css.append("font-style:italic")
                if st.get("underline"):
                    css.append("text-decoration:underline")
                if st.get("script"):
                    css[1] = f"font-size:{st['size'] * 0.68:.1f}pt"
                    css.append("vertical-align:" + ("-0.25em" if st["script"] == "sub" else "0.55em"))
                spans.append(f'<span style="{";".join(css)}">{html.escape(chunk)}</span>')
            lines_html.append(f'<p>{"".join(spans) or "&nbsp;"}</p>')
        justify = {"t": "flex-start", "m": "center", "b": "flex-end"}[p["valign"]]
        align = {"l": "left", "c": "center", "r": "right"}[p["align"]]
        bg = f"background:{col(p['fill'])};" if p["fill"] else ""
        out.append(
            f'<div class="tb" data-fit="{html.escape(el.name or re.sub(r"[{}]", "", p["body"])[:28])}" style="left:{p["x"]}mm;top:{p["y"]}mm;'
            f'width:{p["w"]}mm;height:{p["h"]}mm;justify-content:{justify};text-align:{align};'
            f'line-height:{p["lh"]};padding:{p["pad"]}mm;letter-spacing:{p["tracking"]}pt;{bg}">'
            + "".join(lines_html) + "</div>")


HTML_HEAD = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
  @page {{ size: {w}mm {h}mm; margin: 0; }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; background: {bg}; }}
  body {{ -webkit-print-color-adjust: exact; print-color-adjust: exact;
         font-family: "{font}", "Noto Sans KR", "Malgun Gothic", sans-serif; }}
  .poster {{ position: relative; width: {w}mm; height: {h}mm; overflow: hidden; background: {bg}; }}
  .shape {{ position: absolute; left: 0; top: 0; width: {w}mm; height: {h}mm; overflow: visible; }}
  .tb {{ position: absolute; display: flex; flex-direction: column; overflow: hidden; white-space: pre-wrap;
         word-break: keep-all; }}
  .tb p {{ margin: 0; }}
</style>
</head>
<body>
<main class="poster">
"""

HTML_TAIL = """</main>
<script>
document.fonts.ready.then(() => {
  const errors = [...document.querySelectorAll('.tb')].filter(el =>
    el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1
  ).map(el => ({ name: el.dataset.fit, h: el.clientHeight, need: el.scrollHeight, w: el.clientWidth, needW: el.scrollWidth }));
  document.body.dataset.layoutErrors = JSON.stringify(errors);
});
</script>
</body>
</html>
"""


def to_html(elements: list[El], title: str, w: float, h: float, bg: str = "black") -> str:
    out = [HTML_HEAD.format(title=html.escape(title), w=w, h=h, bg=col(bg), font=FONT)]
    for el in elements:
        html_element(el, out)
    out.append(HTML_TAIL)
    return "\n".join(out)


# ---------------------------------------------------------------- PPTX
def _rgb(value: str) -> RGBColor:
    return RGBColor.from_string(col(value).lstrip("#"))


def _emu(mm: float) -> Emu:
    return Emu(int(round(mm * MM)))


def _apply_fill_line(shape, fill, line_color, lw):
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = _rgb(fill)
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = _rgb(line_color)
        shape.line.width = _emu(lw)
    else:
        shape.line.fill.background()
    shape.shadow.inherit = False


def _set_font(run, style):
    font = run.font
    font.size = Pt(style["size"])
    font.bold = bool(style["bold"])
    font.italic = bool(style.get("italic"))
    font.underline = bool(style.get("underline"))
    font.color.rgb = _rgb(style["color"])
    font.name = FONT
    rpr = run._r.get_or_add_rPr()
    if style.get("script"):
        rpr.set("baseline", "-25000" if style["script"] == "sub" else "30000")
    for tag in ("a:ea", "a:cs"):
        existing = rpr.find(qn(tag))
        if existing is None:
            existing = etree.SubElement(rpr, qn(tag))
        existing.set("typeface", FONT)


def _add_arrow(connector):
    ln = connector.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")


def pptx_element(el: El, shapes):
    p = el.props
    if el.kind == "group":
        grp = shapes.add_group_shape()
        grp.name = el.name or "group"
        for child in el.children:
            pptx_element(child, grp.shapes)
        return
    if el.kind in ("rect", "ellipse"):
        if el.kind == "ellipse":
            kind = MSO_SHAPE.OVAL
        else:
            kind = MSO_SHAPE.ROUNDED_RECTANGLE if p["r"] > 0 else MSO_SHAPE.RECTANGLE
        shp = shapes.add_shape(kind, _emu(p["x"]), _emu(p["y"]), _emu(p["w"]), _emu(p["h"]))
        if el.kind == "rect" and p["r"] > 0:
            shp.adjustments[0] = min(0.5, p["r"] / min(p["w"], p["h"]))
        _apply_fill_line(shp, p["fill"], p["line"], p["lw"])
        if el.name:
            shp.name = el.name
        return
    if el.kind == "poly":
        pts = p["points"]
        builder = shapes.build_freeform(_emu(pts[0][0]), _emu(pts[0][1]), scale=1.0)
        builder.add_line_segments([(_emu(x), _emu(y)) for x, y in pts[1:]], close=p["closed"])
        shp = builder.convert_to_shape()
        _apply_fill_line(shp, p["fill"], p["line"], p["lw"])
        if el.name:
            shp.name = el.name
        return
    if el.kind == "line":
        con = shapes.add_connector(MSO_CONNECTOR.STRAIGHT, _emu(p["x1"]), _emu(p["y1"]), _emu(p["x2"]), _emu(p["y2"]))
        con.line.color.rgb = _rgb(p["color"])
        con.line.width = _emu(p["lw"])
        if p["dash"]:
            from pptx.enum.dml import MSO_LINE_DASH_STYLE
            con.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        if p["arrow"]:
            _add_arrow(con)
        if el.name:
            con.name = el.name
        return
    if el.kind == "text":
        box = shapes.add_textbox(_emu(p["x"]), _emu(p["y"]), _emu(p["w"]), _emu(p["h"]))
        if el.name:
            box.name = el.name
        if p["fill"]:
            box.fill.solid()
            box.fill.fore_color.rgb = _rgb(p["fill"])
        tf = box.text_frame
        tf.word_wrap = True
        tf.auto_size = None
        pad = _emu(p["pad"])
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = pad
        tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[p["valign"]]
        base = dict(color=p["color"], bold=p["bold"], size=p["size"], italic=False, underline=False)
        for i, runs in enumerate(parse_lines(p["body"], base)):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[p["align"]]
            para.line_spacing = p["lh"] * 0.84  # PowerPoint's multiple is ~1.2x the font size
            runs = runs or [("", base)]
            for chunk, st in runs:
                run = para.add_run()
                run.text = chunk
                _set_font(run, st)
                if p["tracking"]:
                    run._r.get_or_add_rPr().set("spc", str(int(p["tracking"] * 100)))
        return
    raise ValueError(el.kind)


def to_pptx(elements: list[El], path, w: float, h: float, bg: str = "black", notes: str = ""):
    prs = Presentation()
    prs.slide_width = _emu(w)
    prs.slide_height = _emu(h)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = _rgb(bg)
    for el in elements:
        pptx_element(el, slide.shapes)
    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    prs.save(path)
