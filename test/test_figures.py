"""Run with python -B -m unittest discover -s test."""
import base64
from pathlib import Path
import re
import sys
import tempfile
import unittest
from urllib.parse import quote, unquote
import xml.etree.ElementTree as ET
import zlib

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
from check_drawio import inspect_component_export, inspect_graph, inspect_layout, inspect_pdf, pages
from components import catalog, page, path_style, place, sheet, write_new


class PaperFigures(unittest.TestCase):
    def test_main_figure_references(self):
        guide = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\((references/main-figures/[^)]+\.png)\)", guide)
        paths = {SKILL / name for name in links}
        self.assertEqual(len(paths), 4)
        self.assertEqual(paths, set((SKILL / "references/main-figures").glob("*.png")))
        self.assertEqual(len({p.read_bytes() for p in paths}), len(paths))
        try:
            import fitz
        except ImportError:
            self.skipTest("PyMuPDF is not installed; skipping reference image decoding")
        for path in paths:
            with self.subTest(path=path):
                self.assertFalse(fitz.Pixmap(str(path)).is_unicolor)

    def test_native_path_round_trip(self):
        commands = '<move x="0" y="0"/><quad x1="8" y1="0" x2="8" y2="4"/><close/>'
        style = path_style(8, 4, commands)
        encoded = style.split("stencil(", 1)[1].split(")", 1)[0]
        xml = unquote(zlib.decompress(base64.b64decode(encoded), -15).decode())
        shape = ET.fromstring(xml)
        self.assertEqual((shape.get("w"), shape.get("h")), ("8", "4"))
        self.assertEqual(shape.find("foreground/path/quad").get("y2"), "4")
        self.assertIsNotNone(shape.find("foreground/fillstroke"))
        with self.assertRaises(ValueError):
            path_style(0, 4, commands)

    def test_examples(self):
        self.assertFalse(inspect_graph(sheet().find(".//mxGraphModel")))
        for path in (SKILL / "assets").glob("*.drawio"):
            for model in pages(path):
                self.assertEqual(inspect_graph(model), [], path)

    def test_component_page_and_host_figure(self):
        doc, root = page(300, 300)
        place(root, "Quill", "bot", 15, 15, 200)
        graph = doc.find(".//mxGraphModel")
        self.assertFalse(inspect_graph(graph, component=True))
        graph.set("background", "#FFFFFF")
        self.assertFalse(inspect_graph(graph))
        self.assertTrue(inspect_graph(graph, component=True))
        graph.attrib.pop("background")
        self.assertFalse(inspect_graph(graph, component=True))
        graph.set("backgroundImage", '{"src":"paper.png"}')
        self.assertTrue(inspect_graph(graph, component=True))
        for model in pages(SKILL / "assets" / "bank.drawio"):
            self.assertFalse(inspect_graph(model, component=True))

    def test_component_png(self):
        try:
            import fitz
        except ImportError:
            self.skipTest("PyMuPDF is not installed")
        for path in [SKILL / "assets" / "paper-components.png", *(SKILL / "references/style").glob("*.png")]:
            self.assertFalse(list(inspect_component_export(path)), path)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "composant café.png"
            clear, white = bytes(4), b"\xff" * 4
            cases = [
                (0, b"\xff" * 27, False),
                (1, white * 9, False),
                (1, clear * 9, False),
                (1, white * 4 + clear + white * 4, False),
                (1, clear * 4 + white + clear * 4, True),
            ]
            for alpha, samples, valid in cases:
                with self.subTest(alpha=alpha, samples=samples):
                    fitz.Pixmap(fitz.csRGB, 3, 3, samples, alpha).save(path)
                    self.assertEqual(not list(inspect_component_export(path)), valid)
            path.write_bytes(b"invalid")
            with self.assertRaises(ValueError):
                list(inspect_component_export(path))

    def test_component_svg(self):
        try:
            import fitz
        except ImportError:
            self.skipTest("PyMuPDF is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "composant café.svg"
            for style, width, valid in [("background: transparent", 5, True),
                                        ("background-color: #fff", 5, False),
                                        ("", 10, False)]:
                with self.subTest(style=style, width=width):
                    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="10" '
                                    f'height="10" style="{style}"><rect width="{width}" '
                                    'height="10" fill="white"/></svg>', encoding="utf-8")
                    self.assertEqual(not list(inspect_component_export(path)), valid)

    def test_component_pdf(self):
        try:
            import fitz
        except ImportError:
            self.skipTest("PyMuPDF is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "composant café.pdf"
            with fitz.open() as doc:
                for background in (False, True):
                    p = doc.new_page(width=60, height=60)
                    if background:
                        p.draw_rect(p.rect, color=None, fill=(1, 1, 1))
                    p.draw_circle((30, 30), 8, fill=(1, 1, 1))
                doc.save(path)
            self.assertFalse(list(inspect_pdf(path, 2, True, None, None)))
            problems = list(inspect_pdf(path, 2, True, None, None, component=True))
            self.assertEqual(len(problems), 1)
            self.assertIn("page 2", problems[0])

    def test_reuse_under_a_parent(self):
        doc, root = page(800, 600)
        place(root, "Bank", "main", 10, 5, 200)
        place(root, "Quill", "bot", 12, 26, 30, parent="main")
        _, height = place(root, "Quill", "copy", 340, 15, 60)
        self.assertFalse(inspect_graph(doc.find(".//mxGraphModel")))
        group = root.find("mxCell[@id='bot']")
        self.assertEqual(group.get("parent"), "main")
        self.assertAlmostEqual(height, float(group[0].get("height")) * 2, places=3)
        self.assertEqual(float(group[0].get("x")), 12)
        for name in ("bot", "main-1"):
            before = ET.tostring(root)
            with self.assertRaises(ValueError):
                place(root, "Quill", name, 0, 0, 65)
            self.assertEqual(before, ET.tostring(root))

    def test_repeated_icons(self):
        doc, root = page(900, len(catalog()) * 220)
        for i, name in enumerate(catalog()):
            for j in (0, 1):
                place(root, name, f"item{i}-{j}", 210 * j, 220 * i, 100)
        self.assertFalse(inspect_graph(doc.find(".//mxGraphModel")))

    def test_disk_and_compressed_pages(self):
        doc, root = page(400, 300)
        place(root, "File search", "p", 8, 10, 160)
        data = ET.tostring(doc.find(".//mxGraphModel"), encoding="unicode")
        compressed = zlib.compress(quote(data).encode())[2:-4]
        ET.SubElement(doc, "diagram", id="two").text = base64.b64encode(compressed).decode()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "paired café example.drawio"
            write_new(doc, out)
            with self.assertRaises(FileExistsError):
                write_new(doc, out)
            graphs = list(pages(out))
            self.assertEqual(len(graphs), 2)
            for model in graphs:
                self.assertFalse(inspect_graph(model))

    def test_bad_references_and_loops(self):
        doc, root = page(300, 200)
        place(root, "Quill", "r", 0, 0, 95)
        graph = doc.find(".//mxGraphModel")
        edge = ET.SubElement(root, "mxCell", id="link", edge="1", parent="1",
                             source="r-1", target="r-2")
        ET.SubElement(edge, "mxGeometry", relative="1", **{"as": "geometry"})
        self.assertFalse(inspect_graph(graph))
        edge.set("target", "missing")
        self.assertTrue(inspect_graph(graph))
        edge.attrib.pop("target")
        group = root.find("mxCell[@id='r']")
        group.set("parent", "r-1")
        self.assertTrue(inspect_graph(graph))
        group.set("parent", "1")
        root.append(group)
        self.assertTrue(inspect_graph(graph))

    def test_layout_hints(self):
        def model(cells):
            xml = '<mxGraphModel darkMode="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            xml += cells + "</root></mxGraphModel>"
            return ET.fromstring(xml)

        def box(key, x, y, w, h, text="t", style="fontSize=14;"):
            return (f'<mxCell id="{key}" value="{text}" style="{style}" vertex="1" parent="1">'
                    f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

        def edge(key, pts, color="#333333", arrow=""):
            mids = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts[1:-1])
            return (f'<mxCell id="{key}" style="strokeColor={color};{arrow}" edge="1" parent="1">'
                    f'<mxGeometry relative="1" as="geometry"><Array as="points">{mids}</Array>'
                    f'<mxPoint x="{pts[0][0]}" y="{pts[0][1]}" as="sourcePoint"/>'
                    f'<mxPoint x="{pts[-1][0]}" y="{pts[-1][1]}" as="targetPoint"/></mxGeometry></mxCell>')

        grid = "".join(box(f"n{i}{j}", i * 100, j * 100, 80, 40) for i in range(4) for j in range(4))
        self.assertEqual(inspect_layout(model(grid)), [])
        notes = inspect_layout(model(grid + box("o", 20, 10, 80, 40)))
        self.assertTrue(any("overlaps" in n for n in notes))
        cross = edge("h", [(0, 60), (380, 60)]) + edge("v", [(190, 0), (190, 380)])
        self.assertTrue(any("cross" in n for n in inspect_layout(model(grid + cross))))
        other = edge("h", [(0, 60), (380, 60)]) + edge("v", [(190, 0), (190, 380)], "#CC0000")
        self.assertFalse(any("cross" in n for n in inspect_layout(model(grid + other))))
        slant = edge("d", [(0, 0), (300, 200)])
        self.assertTrue(any("diagonal segment" in n for n in inspect_layout(model(grid + slant))))
        icon = edge("d", [(0, 0), (300, 200)], arrow="endArrow=none;")
        self.assertFalse(any("diagonal segment" in n for n in inspect_layout(model(grid + icon))))
        corner = "".join(box(f"n{i}{j}", i * 100, j * 100, 80, 40)
                         for i in range(4) for j in range(4) if not (i < 2 and j < 2))
        self.assertTrue(any("top-left corner" in n for n in inspect_layout(model(corner))))
        self.assertTrue(any("smaller than 5 pt" in n for n in inspect_layout(model(grid), width_pt=100)))
        self.assertFalse(any("pt" in n for n in inspect_layout(model(grid), width_pt=504)))

    def test_pdf_scale_and_bitmap(self):
        try:
            import fitz
        except ImportError:
            self.skipTest("PyMuPDF is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "example.pdf"
            with fitz.open() as pdf:
                p = pdf.new_page(width=400, height=200)
                p.insert_text((15, 40), "A", fontsize=12)
                p.insert_image((50, 50, 60, 60), pixmap=fitz.Pixmap(fitz.csRGB, 1, 1, b"\xff\xff\xff", 0))
                pdf.save(path)
            self.assertFalse(list(inspect_pdf(path, 1, False, 200, 5)))
            self.assertTrue(list(inspect_pdf(path, 1, True, 200, 5)))
            self.assertTrue(list(inspect_pdf(path, 1, False, 200, 7)))
            self.assertTrue(list(inspect_pdf(path, 2, False, None, None)))


if __name__ == "__main__":
    unittest.main()
