"""Convert editable draw.io figures to PowerPoint, one page per slide."""

import argparse
import base64
import io
import math
import re
import xml.etree.ElementTree as ET
import zlib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_LINE_DASH_STYLE
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
    from pptx.oxml.xmlchemy import OxmlElement
    from pptx.util import Pt
except ModuleNotFoundError as error:
    raise SystemExit(
        'PowerPoint export requires python -m pip install "python-pptx>=1.0.2,<2"'
    ) from error

if __package__:
    from .check_drawio import _num, _style, inspect_graph, pages
else:
    from check_drawio import _num, _style, inspect_graph, pages

SHAPES = {
    "rectangle": "RECTANGLE",
    "ellipse": "OVAL",
    "rhombus": "DIAMOND",
    "triangle": "ISOSCELES_TRIANGLE",
    "hexagon": "HEXAGON",
    "cloud": "CLOUD",
    "cylinder": "CAN",
    "cylinder3": "CAN",
    "note": "FOLDED_CORNER",
    "trapezoid": "TRAPEZOID",
    "mxgraph.basic.star": "STAR_5_POINT",
    "arrow": "RIGHT_ARROW",
    "process": "FLOWCHART_PREDEFINED_PROCESS",
}
ARROWS = {
    "block": "triangle",
    "classic": "stealth",
    "open": "arrow",
    "diamond": "diamond",
    "oval": "oval",
    "none": "none",
}


def child(parent, name, **attrs):
    item = OxmlElement("a:" + name)
    for k, v in attrs.items():
        item.set(k, str(v))
    parent.append(item)
    return item


def rgb(value):
    code = value.lstrip("#")
    if len(code) == 3:
        code = "".join(c * 2 for c in code)
    return RGBColor.from_string(code.upper())


def paint(shape, st, is_line=False):
    if not is_line:
        color = st.get("fillColor", "#FFFFFF")
        if color == "none":
            shape.fill.background()
        else:
            shape.fill.solid()
            shape.fill.fore_color.rgb = rgb(color)
    color = st.get("strokeColor", "#000000")
    if color == "none" or _num(st, "strokeWidth", 1) == 0:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = rgb(color)
        if st.get("dashed") == "1":
            shape.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    for tag, spec in [("solidFill", "fillOpacity"), ("ln", "strokeOpacity")]:
        alpha = _num(st, "opacity", 100) * _num(st, spec, 100)
        if alpha < 10000:
            for elem in shape._element.spPr.xpath("./a:" + tag + "//a:srgbClr"):
                child(elem, "alpha", val=round(max(0, alpha) * 10))


def freeform(shape, w, h, commands):
    """Use native DrawingML paths so PowerPoint exposes Edit Points."""
    sp = shape._element.spPr
    old = sp.xpath("./a:prstGeom")[0]
    geom = OxmlElement("a:custGeom")
    sp.replace(old, geom)
    for k in ("avLst", "gdLst", "ahLst", "cxnLst"):
        child(geom, k)
    child(geom, "rect", l="l", t="t", r="r", b="b")
    path = child(child(geom, "pathLst"), "path", w=100000, h=100000)
    for tag, pts in commands:
        segment = child(path, tag)
        for x, y in pts:
            child(segment, "pt", x=round(x * 100000 / w), y=round(y * 100000 / h))


def stencil(shape, value):
    raw = base64.b64decode(value[8:-1], validate=True)
    buf = zlib.decompressobj(-15)
    xml = buf.decompress(raw, 4 * 1024 * 1024)
    if not buf.eof:
        raise ValueError("Invalid or oversized stencil")
    tree = ET.fromstring(unquote(xml.decode()))
    ops = {
        "move": ("moveTo", [""]),
        "line": ("lnTo", [""]),
        "quad": ("quadBezTo", ["1", "2"]),
        "curve": ("cubicBezTo", ["1", "2", "3"]),
        "close": ("close", []),
    }
    paths = tree.findall(".//path")
    if len(paths) != 1:
        raise ValueError("Split compound stencils into individual paths")
    commands = []
    for op in paths[0]:
        if op.tag not in ops:
            raise ValueError(f"Unsupported stencil command {op.tag}")
        tag, suffixes = ops[op.tag]
        commands.append(
            (
                tag,
                [
                    (float(op.attrib["x" + s]), float(op.attrib["y" + s]))
                    for s in suffixes
                ],
            )
        )
    freeform(shape, float(tree.attrib["w"]), float(tree.attrib["h"]), commands)


class Runs(HTMLParser):
    """Parse common draw.io inline formatting without loading external resources."""

    def __init__(self, raw, st):
        super().__init__()
        self.lines = [[]]
        self.stack = [("", st)]
        if st.get("html") == "1":
            self.feed(raw)
            self.close()
        else:
            self.handle_data(raw)
        while self.lines and not self.lines[-1]:
            self.lines.pop()

    def handle_starttag(self, tag, attrs):
        if tag == "br":
            self.lines.append([])
            return
        if tag in ("p", "div") and self.lines[-1]:
            self.lines.append([])
        st = self.stack[-1][1].copy()
        attrs = dict(attrs)
        css = dict(
            v.split(":", 1) for v in attrs.get("style", "").split(";") if ":" in v
        )
        css = {k.strip().lower(): v.strip() for k, v in css.items()}
        flags = int(_num(st, "fontStyle"))
        if tag in ("b", "strong") or css.get("font-weight") in ("bold", "700"):
            flags |= 1
        if tag in ("i", "em") or css.get("font-style") == "italic":
            flags |= 2
        if tag == "u":
            flags |= 4
        if tag in ("s", "strike", "del"):
            st["strike"] = True
        st["fontStyle"] = flags
        if tag in ("sub", "sup"):
            st["script"] = tag
        color = attrs.get("color") or css.get("color", "")
        if re.fullmatch(r"#[a-fA-F0-9]{6}", color):
            st["fontColor"] = color
        face = attrs.get("face") or css.get("font-family")
        if face:
            st["fontFamily"] = face.split(",")[0].strip(" '\\\"")
        size = re.fullmatch(r"([0-9.]+)px", css.get("font-size", ""))
        if size:
            st["fontSize"] = size[1]
        self.stack.append((tag, st))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break
        if tag in ("p", "div") and self.lines[-1]:
            self.lines.append([])

    def handle_data(self, data):
        for i, t in enumerate(data.split("\\n")):
            if i:
                self.lines.append([])
            if t:
                self.lines[-1].append((t, self.stack[-1][1]))


def arrows(shape, st):
    ln = shape._element.spPr.get_or_add_ln()
    for side, tag, default in [
        ("start", "headEnd", "none"),
        ("end", "tailEnd", "classic"),
    ]:
        typ = st.get(side + "Arrow", default).replace("Thin", "")
        if typ != "none":
            child(ln, tag, type=ARROWS.get(typ, "triangle"), w="med", len="med")


class Page:
    def __init__(self, model):
        model.attrib.setdefault("darkMode", "0")
        errors = inspect_graph(model)
        if errors:
            raise ValueError(" / ".join(errors[:4]))
        self.nodes, self.children, self.labels = {}, {}, {}
        for obj in model.find("root"):
            cell = obj if obj.tag == "mxCell" else obj.find("mxCell")
            if cell is None:
                continue
            k = obj.get("id") or cell.get("id")
            self.nodes[k] = cell
            self.children.setdefault(cell.get("parent"), []).append(k)
            self.labels[k] = Runs(
                obj.get("label", cell.get("value", "")), _style(cell)
            ).lines
        self.model = model
        self.bounds = {}
        self.edges = {}
        self.objects = {}
        self.connections = []
        for k in self.nodes:
            self.rect(k)
        self.visible = set()

        def visit(k):
            if self.nodes[k].get("visible") == "0":
                return
            self.visible.add(k)
            if (
                _style(self.nodes[k]).get("collapsed") != "1"
                and self.nodes[k].get("collapsed") != "1"
            ):
                for sub in self.children.get(k, []):
                    visit(sub)

        for k in self.children.get(None, []):
            visit(k)
        points = []
        for k in self.visible:
            cell = self.nodes[k]
            if cell.get("edge") == "1":
                points.extend(self.route(k))
            elif cell.get("vertex") == "1":
                x, y, w, h = self.rect(k)
                points.extend([(x, y), (x + w, y + h)])
        if not points:
            raise ValueError("Page has no visible shapes or edges")
        xs, ys = zip(*points)
        self.x, self.y = min(xs) - 12, min(ys) - 12
        self.width, self.height = max(xs) + 12 - self.x, max(ys) + 12 - self.y

    def rect(self, k):
        if k not in self.nodes:
            return (0, 0, 0, 0)
        if k in self.bounds:
            return self.bounds[k]
        c = self.nodes[k]
        parent = c.get("parent")
        x, y, pw, ph = self.rect(parent)
        g = c.find("mxGeometry")
        w = h = 0
        if c.get("vertex") == "1" and g is not None:
            w, h = _num(g, "width"), _num(g, "height")
            if g.get("relative") == "1" and self.nodes[parent].get("edge") == "1":
                x, y = self.anchor(parent, _num(g, "x"), _num(g, "y"))
                x -= w / 2
                y -= h / 2
            else:
                rel = g.get("relative") == "1"
                x += _num(g, "x") * (pw if rel else 1)
                y += _num(g, "y") * (ph if rel else 1)
            off = g.find("mxPoint[@as='offset']")
            if off is not None:
                x += _num(off, "x")
                y += _num(off, "y")
        self.bounds[k] = x, y, w, h
        return self.bounds[k]

    def route(self, k):
        if k in self.edges:
            return self.edges[k]
        c = self.nodes[k]
        st = _style(c)
        ox, oy, _, _ = self.rect(c.get("parent"))
        g = c.find("mxGeometry")

        def xy(el):
            return ox + _num(el, "x"), oy + _num(el, "y")

        bends = [xy(p) for p in g.findall("Array[@as='points']/mxPoint")]

        def end(side):
            key = c.get(side)
            if key in self.nodes:
                x, y, w, h = self.rect(key)
                return x + w / 2, y + h / 2
            pt = g.find("mxPoint[@as='" + side + "Point']")
            if pt is None:
                raise ValueError(f"{k} has no {side} point")
            return xy(pt)

        a, b = end("source"), end("target")

        def port(side, p, other, prefix):
            if c.get(side) not in self.nodes:
                return p
            x, y, w, h = self.rect(c.get(side))
            if prefix + "X" in st:
                return (
                    x + w * _num(st, prefix + "X", 0.5) + _num(st, prefix + "Dx"),
                    y + h * _num(st, prefix + "Y", 0.5) + _num(st, prefix + "Dy"),
                )
            dx, dy = other[0] - p[0], other[1] - p[1]
            ratio = max(abs(dx) / max(w / 2, 0.001), abs(dy) / max(h / 2, 0.001), 1)
            return p[0] + dx / ratio, p[1] + dy / ratio

        start = port("source", a, bends[0] if bends else b, "exit")
        finish = port("target", b, bends[-1] if bends else a, "entry")
        if (
            not bends
            and st.get("edgeStyle") == "orthogonalEdgeStyle"
            and start[0] != finish[0]
            and start[1] != finish[1]
        ):
            mid = (start[0] + finish[0]) / 2
            bends = [(mid, start[1]), (mid, finish[1])]
        self.edges[k] = [start, *bends, finish]
        return self.edges[k]

    def anchor(self, k, rel=0, offset=0):
        pts = self.route(k)
        dist = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        remain = sum(dist) * (1 + rel) / 2
        for (x, y), (X, Y), length in zip(pts, pts[1:], dist):
            if length and remain <= length:
                return (
                    x + ((X - x) * remain + (Y - y) * offset) / length,
                    y + ((Y - y) * remain - (X - x) * offset) / length,
                )
            remain -= length
        return pts[-1]

    def text(self, shape, s, st):
        tf = shape.text_frame
        tf.clear()
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.word_wrap = st.get("whiteSpace") == "wrap"
        for side in ("left", "right", "top", "bottom"):
            setattr(
                tf,
                "margin_" + side,
                Pt(self.scale * _num(st, "spacing" + side.title(), 0)),
            )
        tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "bottom": MSO_ANCHOR.BOTTOM}.get(
            st.get("verticalAlign"), MSO_ANCHOR.MIDDLE
        )
        for i, t in enumerate(s):
            p = tf.add_paragraph() if i else tf.paragraphs[0]
            p.alignment = {"left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT}.get(
                st.get("align"), PP_ALIGN.CENTER
            )
            p.space_before = p.space_after = Pt(0)
            size = max(1, min(4000, self.scale * _num(st, "fontSize", 12)))
            p.line_spacing = Pt(size * 1.21)
            for chunk, style in t:
                run = p.add_run()
                run.text = chunk
                run.font.name = style.get("fontFamily", "Arial")
                run.font.size = Pt(
                    max(1, min(4000, self.scale * _num(style, "fontSize", 12)))
                )
                flags = int(_num(style, "fontStyle"))
                run.font.bold = bool(flags & 1)
                run.font.italic = bool(flags & 2)
                run.font.underline = bool(flags & 4)
                run.font.color.rgb = rgb(style.get("fontColor", "#000000"))
                pr = run._r.get_or_add_rPr()
                if style.get("strike"):
                    pr.set("strike", "sngStrike")
                if "script" in style:
                    pr.set(
                        "baseline", "30000" if style["script"] == "sup" else "-25000"
                    )
                child(pr, "ea", typeface=run.font.name)

    def pos(self, x, y):
        return Pt(self.left + (x - self.x) * self.scale), Pt(
            self.top + (y - self.y) * self.scale
        )

    def draw(self, k, shapes):
        if k not in self.visible:
            return
        c = self.nodes[k]
        st = _style(c)
        s = self.labels[k]
        subs = self.children.get(k, [])
        x, y, w, h = self.rect(k)
        typ = st.get(
            "shape",
            next(
                (
                    a
                    for a in ("group", "text", "edgeLabel", "line", "point", *SHAPES)
                    if a in st
                ),
                "rectangle",
            ),
        )
        if typ == "group" or (subs and c.get("vertex") == "1"):
            if not any(i in self.visible for i in subs) and typ == "group":
                return
            container = shapes.add_group_shape()
            container.name = k
            shapes = container.shapes
        if c.get("edge") == "1" or typ == "line":
            pts = (
                self.route(k)
                if c.get("edge") == "1"
                else [(x, y + h / 2), (x + w, y + h / 2)]
            )
            if typ == "line":
                st.setdefault("endArrow", "none")
            if len(pts) == 2:
                obj = shapes.add_connector(
                    MSO_CONNECTOR.STRAIGHT, *self.pos(*pts[0]), *self.pos(*pts[-1])
                )
            else:
                xs, ys = zip(*pts)
                x, y = min(xs), min(ys)
                w, h = max(0.001, max(xs) - x), max(0.001, max(ys) - y)
                obj = shapes.add_shape(
                    MSO_SHAPE.RECTANGLE,
                    *self.pos(x, y),
                    Pt(w * self.scale),
                    Pt(h * self.scale),
                )
                obj.fill.background()
                ops = [("moveTo", [(pts[0][0] - x, pts[0][1] - y)])]
                for j, (a, b) in enumerate(pts[1:], 1):
                    if st.get("curved") == "1" and j < len(pts) - 1:
                        u, v = pts[j + 1]
                        ops.append(
                            (
                                "quadBezTo",
                                [(a - x, b - y), ((a + u) / 2 - x, (b + v) / 2 - y)],
                            )
                        )
                    else:
                        ops.append(("lnTo", [(a - x, b - y)]))
                freeform(obj, w, h, ops)
            obj.name = k
            obj.shadow.inherit = False
            if len(pts) == 2 and c.get("edge") == "1":
                self.connections.append((obj, c, pts))
            paint(obj, st, True)
            obj.line.width = Pt(self.scale * _num(st, "strokeWidth", 1))
            arrows(obj, st)
            if s and c.get("edge") == "1":
                g = c.find("mxGeometry")
                tx, ty = self.anchor(k, _num(g, "x"), _num(g, "y"))
                off = g.find("mxPoint[@as='offset']")
                if off is not None:
                    tx += _num(off, "x")
                    ty += _num(off, "y")
                text = shapes.add_textbox(
                    *self.pos(tx - 1, ty - 1), Pt(2 * self.scale), Pt(2 * self.scale)
                )
                text.name = k + " label"
                self.text(text, s, {**st, "whiteSpace": "nowrap"})
        elif c.get("vertex") == "1" and "image" in st:
            # The semicolon in a data URI is also a draw.io style separator.
            match = re.search(
                r"(?:^|;)image=data:image/(?:png|jpe?g|gif);(?:base64,)?([a-zA-Z0-9+/=]+)",
                c.get("style", ""),
            )
            if not match:
                raise ValueError(
                    f"{k}: use an embedded PNG or JPEG for a separate image asset"
                )
            data = base64.b64decode(match[1], validate=True)
            pos = (*self.pos(x, y), Pt(w * self.scale), Pt(h * self.scale))
            pic = shapes.add_picture(io.BytesIO(data), *pos)
            pic.name = k
            pic.rotation = _num(st, "rotation")
            if s:
                self.text(shapes.add_textbox(*pos), s, st)
        elif c.get("vertex") == "1" and typ not in ("group", "point"):
            dims = (
                *self.pos(x, y),
                Pt(max(0.01, w) * self.scale),
                Pt(max(0.01, h) * self.scale),
            )
            if typ in ("text", "edgeLabel"):
                obj = shapes.add_textbox(*dims)
                st.setdefault("fillColor", "none")
                st.setdefault("strokeColor", "none")
            elif typ in SHAPES or typ.startswith("stencil("):
                kind = getattr(MSO_SHAPE, SHAPES.get(typ, "RECTANGLE"))
                if typ == "rectangle" and st.get("rounded") == "1":
                    kind = MSO_SHAPE.ROUNDED_RECTANGLE
                obj = shapes.add_shape(kind, *dims)
                if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
                    arc = _num(st, "arcSize", 15)
                    obj.adjustments[0] = min(
                        0.5,
                        arc / (2 * max(0.01, min(w, h)))
                        if st.get("absoluteArcSize") == "1"
                        else arc / 100,
                    )
                if typ.startswith("stencil("):
                    stencil(obj, typ)
            elif typ == "mxgraph.basic.tick":
                obj = shapes.add_shape(MSO_SHAPE.RECTANGLE, *dims)
                pts = [(0, 52), (14, 38), (38, 65), (87, 0), (100, 13), (40, 100)]
                freeform(
                    obj,
                    100,
                    100,
                    [("moveTo" if i == 0 else "lnTo", [p]) for i, p in enumerate(pts)]
                    + [("close", [])],
                )
            else:
                raise ValueError(
                    f"{k}: unsupported shape {typ[:60]}. Use a native path or rebuild it in PowerPoint."
                )
            obj.name = k
            self.objects[k] = obj
            obj.shadow.inherit = False
            paint(obj, st)
            if st.get("strokeColor") != "none":
                obj.line.width = Pt(self.scale * _num(st, "strokeWidth", 1))
            if s:
                self.text(obj, s, st)
            if typ == "triangle":
                turn = {"east": 90, "west": 270, "north": 0, "south": 180}.get(
                    st.get("direction", "east"), 90
                )
                if turn in (90, 270):
                    obj.left, obj.top = self.pos(x + (w - h) / 2, y + (h - w) / 2)
                    obj.width, obj.height = Pt(h * self.scale), Pt(w * self.scale)
            else:
                turn = 0
            obj.rotation = turn + _num(st, "rotation")
            for flip in ["flipH", "flipV"]:
                if st.get(flip) == "1":
                    obj._element.spPr.xfrm.set(flip, "1")
        for sub in subs:
            self.draw(sub, shapes)

    def render(self, prs):
        width, height = prs.slide_width.pt, prs.slide_height.pt
        self.scale = min(width / self.width, height / self.height)
        self.left = (width - self.width * self.scale) / 2
        self.top = (height - self.height * self.scale) / 2
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        color = self.model.get("background")
        if color and color != "none":
            slide.background.fill.solid()
            slide.background.fill.fore_color.rgb = rgb(color)
        for k in self.children.get(None, []):
            self.draw(k, slide.shapes)
        # PowerPoint's four standard anchors run counterclockwise from the top.
        for connector, cell, points in self.connections:
            for side, point, attach in [
                ("source", points[0], connector.begin_connect),
                ("target", points[-1], connector.end_connect),
            ]:
                key = cell.get(side)
                if key not in self.objects:
                    continue
                x, y, w, h = self.rect(key)
                for i, anchor in enumerate(
                    [
                        (x + w / 2, y),
                        (x, y + h / 2),
                        (x + w / 2, y + h),
                        (x + w, y + h / 2),
                    ]
                ):
                    if math.dist(point, anchor) < 1e-5:
                        attach(self.objects[key], i)
                        break


def export(source, output):
    source, output = Path(source), Path(output)
    if output.exists():
        raise FileExistsError(f"{output} exists. Choose a new file name.")
    items = [Page(m) for m in pages(source)]
    ratio = max(i.height / i.width for i in items)
    prs = Presentation()
    width = max(72, min(960, 3500 / ratio))
    prs.slide_width, prs.slide_height = Pt(width), Pt(max(72, min(3900, width * ratio)))
    for item in items:
        item.render(prs)

    def native(shapes):
        return any(
            native(obj.shapes)
            if hasattr(obj, "shapes")
            else obj._element.tag.endswith(("}sp", "}cxnSp"))
            for obj in shapes
        )

    if any(not native(slide.shapes) for slide in prs.slides):
        raise ValueError(
            "An image-only slide is not an editable figure. Rebuild its labels and geometry."
        )
    data = io.BytesIO()
    prs.save(data)
    reopened = Presentation(io.BytesIO(data.getvalue()))
    if len(reopened.slides) != len(items) or any(
        not len(s.shapes) for s in reopened.slides
    ):
        raise ValueError("Missing or empty slide in PowerPoint output")
    with output.open("xb") as stream:
        stream.write(data.getvalue())
    return len(items)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        help="Defaults to the source name with a .pptx extension",
    )
    args = parser.parse_args()
    dest = args.output or args.source.with_suffix(".pptx")
    try:
        if dest.suffix.lower() != ".pptx":
            parser.error("Choose a .pptx output file")
        count = export(args.source, dest)
        print(
            f"Wrote {count} editable slide(s) to {dest}. Check fonts, rich text and connector routes in PowerPoint."
        )
    except (ValueError, OSError, KeyError, ET.ParseError, zlib.error) as err:
        parser.error(str(err))
