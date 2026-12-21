"""Check draw.io page structure, layout, component transparent backgrounds, and exported PDFs. Never modifies the input."""
import argparse
import base64
import math
import re
import sys
import zlib
from pathlib import Path
from urllib.parse import unquote
import xml.etree.ElementTree as ET


def pages(path):
    doc = ET.parse(path).getroot()
    if doc.tag == "mxGraphModel":
        yield doc
        return
    if doc.tag != "mxfile" or not doc.findall("diagram"):
        raise ValueError("No draw.io page found; provide a .drawio file")
    for page in doc.findall("diagram"):
        model = page.find("mxGraphModel")
        if model is None:
            raw = (page.text or "").strip()
            if not raw.startswith("<"):
                data = base64.b64decode("".join(raw.split()), validate=True)
                buf = zlib.decompressobj(-15)
                raw = buf.decompress(data, 32 * 1024 * 1024)
                if not buf.eof:
                    raise ValueError("Compressed page is incomplete or exceeds 32 MiB when decompressed; save it as uncompressed XML")
                raw = unquote(raw.decode("utf-8"), errors="strict")
            model = ET.fromstring(raw)
        yield model


def inspect_graph(model, component=False):
    root = model.find("root")
    if model.tag != "mxGraphModel" or root is None:
        return ["Page is missing mxGraphModel or root"]
    problems, cells = [], {}
    if model.get("darkMode") != "0":
        problems.append('Missing darkMode="0"; colors may change on a dark background')
    if component:
        if model.get("background", "").strip().lower() not in ("", "none", "transparent"):
            problems.append('Component page has a background color; remove the page background or set background="none"')
        if model.get("backgroundImage", "").strip() not in ("", "null", "none"):
            problems.append("Component page has a background image; move it to the whole figure that hosts the component")
    for obj in root:
        cell = obj if obj.tag == "mxCell" else obj.find("mxCell")
        key = obj.get("id") or (cell.get("id") if cell is not None else None)
        if cell is None or not key:
            problems.append(f"{obj.tag} is missing an mxCell or ID")
            continue
        if key in cells:
            problems.append(f"Duplicate ID {key}")
        cells[key] = cell
    if sum("parent" not in c.attrib for c in cells.values()) != 1:
        problems.append("Page should have exactly one root node")
    if not any(c.get("vertex") == "1" or c.get("edge") == "1" for c in cells.values()):
        problems.append("Page has no shapes or edges")
    visited = set()
    for key, cell in cells.items():
        for attr in ("parent", "source", "target"):
            if attr in cell.attrib and cell.get(attr) not in cells:
                problems.append(f"{attr} of {key} points to nonexistent {cell.get(attr)}")
        trail, cursor = set(), key
        while cursor in cells and cursor not in visited:
            if cursor in trail:
                problems.append(f"Parent–child relationship of {cursor} forms a cycle")
                break
            trail.add(cursor)
            cursor = cells[cursor].get("parent")
        visited.update(trail)
        if cell.get("vertex") == cell.get("edge") == "1":
            problems.append(f"{key} is marked as both a shape and an edge")
        g = cell.find("mxGeometry")
        if g is None:
            if "1" in (cell.get("vertex"), cell.get("edge")):
                problems.append(f"{key} is missing mxGeometry")
            continue
        for el in g.iter():
            for attr in ("x", "y", "width", "height"):
                if attr not in el.attrib:
                    continue
                try:
                    val = float(el.get(attr))
                except ValueError:
                    val = math.nan
                if not math.isfinite(val) or (val < 0 and attr in ("width", "height")):
                    problems.append(f"{attr} of {key} is invalid")
        if cell.get("edge") == "1":
            for side in ("source", "target"):
                point = g.find(f"mxPoint[@as='{side}Point']")
                if not cell.get(side) and point is None:
                    problems.append(f"{key} is missing its {side} endpoint")
    return problems


def _style(cell):
    out = {}
    for item in (cell.get("style") or "").split(";"):
        key, sep, value = item.partition("=")
        if sep:
            out[key.strip()] = value.strip()
        elif key.strip():
            out[key.strip()] = ""
    return out


def _text(obj, cell):
    raw = obj.get("label") if obj is not cell else cell.get("value")
    raw = re.sub(r"<[^>]+>", " ", raw or "")
    return re.sub(r"&nbsp;|\s+", " ", raw).strip()


def _float(raw, default=0.0):
    try:
        val = float(raw)
    except (TypeError, ValueError):
        return default
    return val if math.isfinite(val) else default


def _num(el, attr, default=0.0):
    return _float(el.get(attr), default)


def _cross(a, b, c, d):
    """Whether segments ab and cd intersect in their interiors (touching endpoints do not count)."""
    def orient(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    return o1 * o2 < 0 and o3 * o4 < 0


def inspect_layout(model, width_pt=None, min_pt=5.0, overlap_px=6, corner_frac=0.5):
    """Approximate layout check from the figure source; returns a list of hints. Edges without waypoints are estimated as straight lines between endpoint centers."""
    root = model.find("root")
    if root is None:
        return []
    cells, texts = {}, {}
    for obj in root:
        cell = obj if obj.tag == "mxCell" else obj.find("mxCell")
        key = obj.get("id") or (cell.get("id") if cell is not None else None)
        if cell is not None and key:
            cells[key] = cell
            texts[key] = _text(obj, cell)

    def offset(key):
        x = y = 0.0
        seen = set()
        cursor = cells[key].get("parent")
        while cursor in cells and cursor not in seen:
            seen.add(cursor)
            c = cells[cursor]
            g = c.find("mxGeometry")
            if c.get("vertex") == "1" and g is not None and g.get("relative") != "1":
                x += _num(g, "x")
                y += _num(g, "y")
            cursor = c.get("parent")
        return x, y

    boxes = {}
    for key, cell in cells.items():
        g = cell.find("mxGeometry")
        parent = cells.get(cell.get("parent"))
        if (cell.get("vertex") != "1" or g is None or g.get("relative") == "1"
                or (parent is not None and parent.get("edge") == "1")):
            continue
        ox, oy = offset(key)
        x, y = ox + _num(g, "x"), oy + _num(g, "y")
        boxes[key] = (x, y, x + _num(g, "width"), y + _num(g, "height"))
    if not boxes:
        return []

    notes = []
    # 1. Partially overlapping text boxes (full containment is a container relationship and does not count).
    labelled = [k for k in boxes if texts.get(k)]
    for i, a in enumerate(labelled):
        ax0, ay0, ax1, ay1 = boxes[a]
        for b in labelled[i + 1:]:
            bx0, by0, bx1, by1 = boxes[b]
            w = min(ax1, bx1) - max(ax0, bx0)
            h = min(ay1, by1) - max(ay0, by0)
            small = min((ax1 - ax0) * (ay1 - ay0), (bx1 - bx0) * (by1 - by0))
            if w <= overlap_px or h <= overlap_px or w * h < 0.2 * small:
                continue
            inside = ((ax0 <= bx0 and ay0 <= by0 and ax1 >= bx1 and ay1 >= by1)
                      or (bx0 <= ax0 and by0 <= ay0 and bx1 >= ax1 and by1 >= ay1))
            if not inside:
                notes.append(f"Text box {a} '{texts[a][:16]}' overlaps {b} '{texts[b][:16]}' by {w:.0f}×{h:.0f}")

    # 2. Edges: diagonal segments and same-color crossings.
    def anchor(key, fx=None, fy=None):
        x0, y0, x1, y1 = boxes[key]
        if fx is None:
            return ((x0 + x1) / 2, (y0 + y1) / 2)
        return (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))

    paths = []
    for key, cell in cells.items():
        g = cell.find("mxGeometry")
        if cell.get("edge") != "1" or g is None:
            continue
        st = _style(cell)
        if st.get("strokeColor", "") == "none":
            continue
        # Decorative segments inside components (no arrowhead, no bound endpoints) are not edges.
        if (st.get("endArrow", "classic") == "none" and st.get("startArrow", "none") == "none"
                and not cell.get("source") and not cell.get("target")):
            continue
        ox, oy = offset(key)
        pts = []
        for side, fx, fy in (("source", "exitX", "exitY"), ("target", "entryX", "entryY")):
            ref = cell.get(side)
            point = g.find(f"mxPoint[@as='{side}Point']")
            if ref in boxes:
                if fx in st and fy in st:
                    p = anchor(ref, _float(st[fx]), _float(st[fy]))
                else:
                    p = anchor(ref)
            elif point is not None:
                p = (ox + _num(point, "x"), oy + _num(point, "y"))
            else:
                p = None
            pts.append(p)
        if None in pts:
            continue
        mids = [(ox + _num(p, "x"), oy + _num(p, "y")) for p in g.findall("Array[@as='points']/mxPoint")]
        poly = [pts[0], *mids, pts[1]]
        curved = st.get("curved") == "1" or st.get("edgeStyle", "") in ("entityRelationEdgeStyle",)
        auto = not mids and st.get("edgeStyle", "") in ("orthogonalEdgeStyle", "elbowEdgeStyle")
        arrow = st.get("endArrow", "classic") != "none" or st.get("startArrow", "none") != "none"
        if arrow and not curved and not auto:
            for p, q in zip(poly, poly[1:]):
                if abs(p[0] - q[0]) > 2 and abs(p[1] - q[1]) > 2:
                    notes.append(f"Edge {key} has a diagonal segment; unless the plan gives it a specific meaning, change it to a right-angle polyline")
                    break
        color = st.get("strokeColor", "#000000").lower()
        paths.append((key, color, poly, cell.get("source"), cell.get("target"),
                      bool(st.get("jumpStyle")), curved or auto))
    for i, (ka, ca, pa, sa, ta, ja, ua) in enumerate(paths):
        for kb, cb, pb, sb, tb, jb, ub in paths[i + 1:]:
            if ca != cb or ja or jb or ua or ub:
                continue
            if {sa, ta} & ({sb, tb} - {None}):
                continue
            if any(_cross(a, b, c, d) for a, b in zip(pa, pa[1:]) for c, d in zip(pb, pb[1:])):
                notes.append(f"Same-color edges {ka} and {kb} cross; route one through an outer channel or use different colors")

    # 3. Large empty corners: containers (boxes enclosing two or more shapes) do not count as content.
    def contains(a, b):
        return a[0] <= b[0] and a[1] <= b[1] and a[2] >= b[2] and a[3] >= b[3]
    content = [b for k, b in boxes.items()
               if sum(contains(b, o) for kk, o in boxes.items() if kk != k) < 2]
    for _, _, poly, *_ in paths:
        content.extend((x, y, x, y) for x, y in poly)
    x0 = min(b[0] for b in content); y0 = min(b[1] for b in content)
    x1 = max(b[2] for b in content); y1 = max(b[3] for b in content)
    W, H = x1 - x0, y1 - y0
    if W > 0 and H > 0:
        short = 8
        cols, rows = (short, max(short, round(short * H / W))) if W <= H else (max(short, round(short * W / H)), short)
        cols += cols % 2; rows += rows % 2
        cw, ch = W / cols, H / rows
        grid = [[False] * cols for _ in range(rows)]
        for bx0, by0, bx1, by1 in content:
            for r in range(max(0, int((by0 - y0) // ch)), min(rows, int((by1 - y0) // ch) + 1)):
                for c in range(max(0, int((bx0 - x0) // cw)), min(cols, int((bx1 - x0) // cw) + 1)):
                    grid[r][c] = True
        filled = sum(map(sum, grid)) / (rows * cols)
        qr, qc = rows // 2, cols // 2
        names = {(0, 0): "top-left", (0, 1): "top-right", (1, 0): "bottom-left", (1, 1): "bottom-right"}
        for (vr, vc), name in names.items():
            best, limit = 0, qr
            for w in range(1, qc + 1):
                c = w - 1 if vc == 0 else cols - w
                h = 0
                while h < limit:
                    r = h if vr == 0 else rows - 1 - h
                    if grid[r][c]:
                        break
                    h += 1
                limit = h
                best = max(best, w * h)
            if filled >= 0.3 and best >= corner_frac * qr * qc:
                notes.append(f"Large empty area in the {name} corner (about {best / (qr * qc):.0%} of that quadrant); resize regions or confirm the whitespace is deliberate")

    # 4. Font sizes: convert by final width, and count the distinct sizes.
    sizes = {}
    for key in labelled:
        st = _style(cells[key])
        sizes[key] = _float(st.get("fontSize"), 11.0)
    if sizes:
        distinct = sorted(set(sizes.values()))
        if len(distinct) > 4:
            notes.append(f"The figure uses {len(distinct)} font sizes ({', '.join(f'{s:g}' for s in distinct)}); reduce them to three")
        if width_pt:
            scale = width_pt / W if W > 0 else 1
            key = min(sizes, key=sizes.get)
            if sizes[key] * scale < min_pt:
                count = sum(s * scale < min_pt for s in sizes.values())
                notes.append(f"At a typeset width of {width_pt:g} pt, {count} text items are smaller than {min_pt:g} pt; "
                             f"the smallest is {key} '{texts[key][:16]}' at about {sizes[key] * scale:.1f} pt")
    return notes


def inspect_alpha(pixmap, label):
    """Check that the outer edge is transparent, and rule out exports that are entirely invisible."""
    if not pixmap.alpha:
        yield f"{label} has no alpha channel; re-export with a transparent background"
        return
    alpha = pixmap.samples[pixmap.n - 1::pixmap.n]
    if not any(alpha):
        yield f"{label} is fully transparent; check layer visibility and the crop area"
        return
    w = pixmap.width
    if 0 not in (alpha[:w] + alpha[-w:] + alpha[::w] + alpha[w - 1::w]):
        yield f"{label} has no fully transparent pixels on its outer edge; check the background color, backing shapes, and crop area"


def inspect_component_export(path):
    try:
        import fitz
    except ImportError:
        raise ValueError("Checking exported component files requires PyMuPDF") from None
    ext = path.suffix.lower()
    if ext == ".png":
        try:
            pixmap = fitz.Pixmap(str(path))
        except Exception as exc:
            raise ValueError(f"Cannot read {path}; check the PNG file path and format ({exc})") from exc
        yield from inspect_alpha(pixmap, path)
    elif ext == ".svg":
        # SVG renderers may ignore a CSS background on the root element.
        root = ET.parse(path).getroot()
        for item in root.get("style", "").split(";"):
            key, _, value = item.partition(":")
            if key.strip().lower() in ("background", "background-color", "background-image"):
                color = "".join(value.lower().split()).removesuffix("!important")
                if color not in ("", "transparent", "none") and not re.fullmatch(
                        r"(?:rgba|hsla)\([^()]*,0(?:\.0+)?\)|#(?:[\da-f]{3}0|[\da-f]{6}00)", color):
                    yield f"The SVG root element of {path} has background style {item.strip()}; confirm the background is transparent"
        with fitz.open(path) as doc:
            yield from inspect_alpha(doc[0].get_pixmap(alpha=True), path)
    else:
        raise ValueError(f"{path}: provide a PNG or SVG; use --pdf to check a PDF")


def inspect_pdf(path, count, require_vector, width, min_pt, component=False):
    try:
        import fitz
    except ImportError:
        raise ValueError("Checking a PDF requires PyMuPDF; omit --pdf to check only the XML") from None
    with fitz.open(path) as doc:
        if not doc.is_pdf or doc.needs_pass:
            raise ValueError("An unencrypted PDF file is required")
        if len(doc) != count:
            yield f"The source has {count} pages and the PDF has {len(doc)}. Check page boundaries, objects spanning pages, and the export page range"
        for page in doc:
            if component:
                yield from inspect_alpha(page.get_pixmap(alpha=True), f"{path} page {page.number + 1}")
            scale = (width / page.rect.width) if width else 1
            spans = [s for b in page.get_text("dict", flags=0)["blocks"]
                     for line in b.get("lines", []) for s in line["spans"] if s["text"].strip()]
            images = len(page.get_image_info())
            size = min((s["size"] * scale for s in spans), default=None)
            label = f"{size:.2f} pt" if size is not None else "not measurable"
            print(f"PDF page {page.number + 1}: {images} bitmaps, smallest extractable font size {label}")
            if require_vector and images:
                yield f"Page {page.number + 1} contains bitmaps; check gradients, screenshots, or embedded resources"
            if min_pt and (size is None or size < min_pt):
                yield f"Page {page.number + 1}: cannot confirm that all extractable text reaches {min_pt:g} pt"
            if any("\ufffd" in s["text"] for s in spans):
                yield f"Page {page.number + 1}: replacement characters extracted; check fonts and encoding"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--component", type=Path, nargs="*", metavar="FILE",
                        help="Check the background of a standalone component page, optionally with the exported PNG and SVG files. With --pdf, also checks PDF transparency")
    parser.add_argument("--layout", action="store_true",
                        help="Hint at overlapping text boxes, diagonal segments, same-color edge crossings, large empty corners, and font size issues from the source. Hints only; never fails")
    parser.add_argument("--pdf", type=Path, help="PDF whose pages correspond one to one with the source")
    parser.add_argument("--vector", action="store_true", help="Report a failure when bitmaps are found")
    parser.add_argument("--width-pt", type=float, help="Actual width of the figure in the paper, in PDF points")
    parser.add_argument("--min-pt", type=float, help="Minimum font size after scaling; defaults to 5 with --layout")
    args = parser.parse_args()
    for val in (args.width_pt, args.min_pt):
        if val is not None and (not math.isfinite(val) or val <= 0):
            parser.error("Width and font size must be positive numbers")
    if args.vector and not args.pdf:
        parser.error("Checking bitmaps requires --pdf")
    if (args.width_pt or args.min_pt) and not (args.pdf or args.layout):
        parser.error("Checking font sizes requires --pdf or --layout")
    try:
        graphs = list(pages(args.source))
        component = args.component is not None
        errors = [f"page {i}: {msg}" for i, g in enumerate(graphs, 1)
                  for msg in inspect_graph(g, component)]
        for path in args.component or []:
            errors.extend(inspect_component_export(path))
        if args.pdf:
            errors.extend(inspect_pdf(args.pdf, len(graphs), args.vector, args.width_pt, args.min_pt, component))
        notes = [f"page {i}: {msg}" for i, g in enumerate(graphs, 1)
                 for msg in inspect_layout(g, args.width_pt, args.min_pt or 5.0)] if args.layout else []
    except (OSError, ValueError, RuntimeError, ET.ParseError, zlib.error) as e:
        parser.error(str(e))
    for error in errors:
        print(f"{args.source}, {error}", file=sys.stderr)
    for note in notes:
        print(f"Layout hint: {note}")
    if args.layout and not notes:
        print("Layout check found no issues.")
    if errors:
        return 1
    if component and not args.component and not args.pdf:
        print("Component source checked. After exporting, pass the actual files to check transparency.")
    elif component:
        print("Selected checks passed. Look at the component outline, cutouts, and local backing plates on both light and dark backgrounds.")
    else:
        print(f"Selected checks passed for {len(graphs)} page(s). Review the finished layout separately.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
