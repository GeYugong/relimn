"""Reuse and maintain the library of native draw.io vector components."""
import argparse
import base64
import json
import math
import re
import tempfile
import zlib
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

if __package__:
    from .check_drawio import inspect_graph, pages
else:
    from check_drawio import inspect_graph, pages

EXAMPLES = Path(__file__).resolve().parents[1] / "assets" / "paper-components.xml"
LIBRARY = EXAMPLES.parent / "local" / EXAMPLES.name


@lru_cache(maxsize=1)
def catalog():
    source = LIBRARY if LIBRARY.exists() else EXAMPLES
    entries = json.loads(ET.parse(source).getroot().text)
    result = {item["title"]: item for item in entries}
    if len(result) != len(entries):
        raise ValueError("Duplicate component names; check the component library")
    return result


def page(width, height, title="Figure", *, background="none"):
    doc = ET.Element("mxfile", host="app.diagrams.net")
    diagram = ET.SubElement(doc, "diagram", name=title, id="figure")
    graph = ET.SubElement(diagram, "mxGraphModel", darkMode="0", grid="0",
                          page="1", pageScale="1", pageWidth=str(width),
                          pageHeight=str(height), background=background, shadow="0")
    root = ET.SubElement(graph, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    return doc, root


def number(value):
    return str(round(value, 4))


def path_style(width, height, commands):
    """Encode local path commands as a native draw.io stencil style, leaving colors and line widths to the primitive."""
    if not all(math.isfinite(v) and v > 0 for v in (width, height)):
        raise ValueError("The outline viewport width and height must be positive")
    shape = ET.Element("shape", w=str(width), h=str(height), aspect="variable", strokewidth="inherit")
    fg = ET.SubElement(shape, "foreground")
    ET.SubElement(fg, "linejoin", join="round")
    fg.append(ET.fromstring(f"<path>{commands}</path>"))
    ET.SubElement(fg, "fillstroke")
    data = quote(ET.tostring(shape, encoding="unicode"), safe="").encode("ascii")
    encoder = zlib.compressobj(wbits=-15)
    payload = base64.b64encode(encoder.compress(data) + encoder.flush()).decode("ascii")
    return f"shape=stencil({payload});"


def extract_group(source, group_id=None, page_no=1):
    """Extract only the target group and its descendants, keeping nested coordinates and the original stacking order."""
    graph = next((g for i, g in enumerate(pages(source), 1) if i == page_no), None)
    if graph is None or graph.find("root") is None:
        raise ValueError(f"{source} has no readable page {page_no}")
    cells = list(graph.find("root"))
    roots = {c.get("id") for c in cells if "parent" not in c.attrib}
    layers = {c.get("id") for c in cells if c.get("parent") in roots}
    groups = [c for c in cells if "group" in c.get("style", "").split(";")]
    if group_id is None:
        matches = [c for c in groups if c.get("parent") in layers]
    else:
        matches = [c for c in groups if c.get("id") == group_id]
    if len(matches) != 1:
        raise ValueError(f"Cannot determine a unique component on page {page_no} of {source}; specify the native group ID with --group")
    group = matches[0]
    geom = group.find("mxGeometry")
    if geom is None or geom.get("relative") == "1":
        raise ValueError("The component's outer group needs its own coordinates and size; move it to a standalone page first")
    w, h = (float(geom.get(k, 0)) for k in ("width", "height"))
    if not all(math.isfinite(n) and n > 0 for n in (w, h)):
        raise ValueError("The component's outer group width and height must be positive")

    children = defaultdict(list)
    for obj in cells:
        cell = obj if obj.tag == "mxCell" else obj.find("mxCell")
        if cell is not None:
            children[cell.get("parent")].append(obj)
    pending, selected = [group], set()
    while pending:
        cell = pending.pop()
        key = cell.get("id")
        if cell.tag != "mxCell" or not key or key in selected:
            raise ValueError("Check that the primitives in the group are native mxCells with unique IDs and that parent–child relationships have no cycles")
        selected.add(key)
        pending.extend(children[key])
    if len(selected) == 1:
        raise ValueError("The selected group is empty; choose a component that contains primitives")

    model = ET.Element("mxGraphModel", darkMode="0")
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    group.set("parent", "1")
    geom.attrib.update(x="0", y="0")
    root.append(group)
    root.extend(c for c in cells if c is not group and c.get("id") in selected)
    for cell in root[2:]:
        if any(k in cell.attrib and cell.get(k) not in selected for k in ("source", "target")):
            raise ValueError(f"{cell.get('id')} references an endpoint outside the group; leave cross-group edges in the original figure")
        if "image=" in cell.get("style", ""):
            raise ValueError(f"{cell.get('id')} contains an image; add it to the library with editable native primitives")
    issues = inspect_graph(model, component=True)
    if issues:
        raise ValueError("Invalid component structure: " + "; ".join(issues))
    for node in model.iter():
        if node.text and not node.text.strip():
            node.text = None
        node.tail = None
    xml = ET.tostring(model, encoding="unicode")
    return {"xml": xml, "w": w, "h": h, "aspect": "fixed"}


def _signature(entry, width):
    """Replay a library component at the candidate group's width, removing position, scale, and ID differences introduced by copying."""
    root = ET.Element("root")
    root.extend(_instantiate(entry, "icon", 0, 0, width, "1"))
    return ET.canonicalize(ET.tostring(root, encoding="unicode"))


def add_component(title, source, group_id=None, page_no=1, replace=False):
    """Add a component by name or explicitly update it. Validates before writing and keeps the original library on failure."""
    title = title.strip()
    if not title:
        raise ValueError("Provide a component name")
    before = LIBRARY.read_bytes() if LIBRARY.exists() else None
    catalog.cache_clear()
    items = catalog().copy()
    name = next((n for n in items if n.casefold() == title.casefold()), None)
    if replace and name != title:
        raise ValueError("When updating, use the full existing name shown by list")
    entry = {"title": title, **extract_group(source, group_id, page_no)}
    signature = _signature(entry, entry["w"])
    for other, item in items.items():
        if _signature(item, entry["w"]) == signature:
            if other == name:
                return False
            raise ValueError(f"The same shape is already in the library as {other!r}; reuse the existing component")
    if name and not replace:
        raise ValueError(f"A component named {name!r} already exists; use --replace when you mean to update it")
    items[title] = entry
    rows = (escape(json.dumps(item, ensure_ascii=False, separators=(",", ":")))
            for item in items.values())
    data = "<mxlibrary>[\n" + ",\n".join(rows) + "\n]</mxlibrary>\n"
    LIBRARY.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=LIBRARY.parent) as tmp:
        staged = Path(tmp) / LIBRARY.name
        staged.write_bytes(data.encode("utf-8"))
        if json.loads(ET.parse(staged).getroot().text) != list(items.values()):
            raise ValueError("Library write verification failed; the original library is unchanged")
        if (LIBRARY.read_bytes() if LIBRARY.exists() else None) != before:
            raise ValueError("The library was modified by another operation; recheck before adding")
        staged.replace(LIBRARY)
    catalog.cache_clear()
    return True


def place(root, title, prefix, x, y, width, parent="1"):
    """Position by the top-left corner inside the parent group. Returns the connectable group ID and the scaled height."""
    if not all(math.isfinite(n) for n in (x, y, width)) or width <= 0:
        raise ValueError("Coordinates must be finite numbers and the width must be greater than zero")
    if not re.fullmatch(r"[\w.-]+", prefix):
        raise ValueError("Component IDs accept only letters, digits, underscores, dots, and hyphens")
    entry = catalog().get(title)
    if entry is None:
        raise ValueError(f"Component {title!r} not found; use list to see available names")
    existing = {c.get("id") for c in root}
    if parent not in existing:
        raise ValueError(f"Parent group {parent!r} not found")
    cells = _instantiate(entry, prefix, x, y, width, parent)
    collisions = {c.get("id") for c in cells} & existing
    if collisions:
        raise ValueError(f"IDs already in use; choose another prefix: {sorted(collisions)}")
    root.extend(cells)
    return prefix, float(cells[0][0].get("height"))


def _instantiate(entry, prefix, x, y, width, parent):
    cells = ET.fromstring(entry["xml"]).find("root")[2:]
    group = cells[0]
    scale = width / float(group[0].get("width"))
    ids = {c.get("id"): prefix if c is group else f"{prefix}-{i}"
           for i, c in enumerate(cells)}
    for c in cells:
        c.set("id", ids[c.get("id")])
        c.set("parent", parent if c is group else ids[c.get("parent")])
        for key in ("source", "target"):
            if key in c.attrib:
                c.set(key, ids[c.get(key)])
        for geom in c.iter():
            if geom.tag not in ("mxGeometry", "mxPoint"):
                continue
            for key in ("x", "y", "width", "height"):
                if geom.tag == "mxGeometry" and geom.get("relative") == "1" and key in ("x", "y"):
                    continue
                if key in geom.attrib:
                    geom.set(key, number(float(geom.get(key)) * scale))
        # Stencils use their own viewport; after scaling the container, adjust only the outer absolute sizes.
        style = c.get("style", "")
        sizes = {"strokeWidth", "fontSize"}
        if "absoluteArcSize=1;" in style:
            sizes.add("arcSize")
        parts = style.split(";")
        for i, part in enumerate(parts):
            key, _, value = part.partition("=")
            if key in sizes:
                parts[i] = f"{key}={number(float(value) * scale)}"
        c.set("style", ";".join(parts))
    group[0].attrib.update(x=number(x), y=number(y))
    group.attrib.pop("connectable", None)
    return cells


def write_new(doc, dest):
    ET.indent(doc)
    with Path(dest).open("xb") as out:
        ET.ElementTree(doc).write(out, encoding="utf-8", xml_declaration=True)


def sheet():
    items = catalog()
    cols = min(6, max(1, len(items)))
    doc, root = page(cols * 220, math.ceil(len(items) / cols) * 194, "Components")
    for i, (title, item) in enumerate(items.items()):
        top, left = i // cols * 194, i % cols * 220
        width = min(180, 112 * item["w"] / item["h"])
        height = width * item["h"] / item["w"]
        place(root, title, f"icon{i}", left + 110 - width / 2,
              top + 77 - height / 2, width)
        label = ET.SubElement(root, "mxCell", id=f"caption{i}", parent="1",
                              vertex="1", value=title, style="text;html=0;align=center;"
                              "fontFamily=Arial;fontSize=18;fontColor=#183C62;")
        ET.SubElement(label, "mxGeometry", x=str(left), y=str(top + 140),
                      width="220", height="33", **{"as": "geometry"})
    return doc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="List reusable component names")
    commands.add_parser("sheet", help="Generate a copyable component overview").add_argument("output")
    icon = commands.add_parser("icon", help="Export a single editable component")
    icon.add_argument("title")
    icon.add_argument("output")
    add = commands.add_parser("add", help="Add a native group from a figure source to the component library")
    add.add_argument("title", help="Component name")
    add.add_argument("source", type=Path, help="Existing .drawio figure source")
    add.add_argument("--group", help="Target group ID; defaults to the only top-level group")
    add.add_argument("--page", type=int, default=1, help="Page number in the figure source, starting at 1")
    add.add_argument("--replace", action="store_true", help="Update the component of the same name with the new shape")
    args = parser.parse_args()
    try:
        if args.action == "list":
            print("\n".join(catalog()))
            return
        if args.action == "add":
            if add_component(args.title, args.source, args.group, args.page, args.replace):
                print(f"Saved {args.title}. Use sheet to update assets/local/paper-components.png.")
            else:
                print(f"{args.title} is already in the library; the library is unchanged.")
            return
        if args.action == "sheet":
            doc = sheet()
        else:
            doc, root = page(256, 256, args.title)
            _, height = place(root, args.title, "icon", 16, 16, 224)
            doc.find("./diagram/mxGraphModel").set("pageHeight", str(math.ceil(height + 32)))
        write_new(doc, args.output)
    except (OSError, ValueError, ET.ParseError, zlib.error) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
