"""Verify adding, updating, and re-placing components with a temporary library."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import components as lib
from check_drawio import inspect_graph

BANK = SKILL / "assets" / "bank.drawio"


class LibraryMaintenance(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.library = self.folder / "library.xml"
        self.library.write_text("<mxlibrary>[]</mxlibrary>", encoding="utf-8")
        self.use_temp = patch.object(lib, "LIBRARY", self.library)
        self.addCleanup(lib.catalog.cache_clear)

    def test_first_local_change_preserves_public_examples(self):
        examples = self.folder / "examples.xml"
        examples.write_bytes(self.library.read_bytes())
        original = examples.read_bytes()
        local = self.folder / "local" / "paper-components.xml"
        with patch.object(lib, "EXAMPLES", examples), patch.object(lib, "LIBRARY", local):
            lib.catalog.cache_clear()
            self.assertEqual(lib.catalog(), {})
            self.assertFalse(local.exists())
            self.assertTrue(lib.add_component("Bank", BANK))
            self.assertIn("Bank", lib.catalog())
            self.assertTrue(local.is_file())
            self.assertEqual(examples.read_bytes(), original)

    def test_bank_matches_editable_source(self):
        entry = lib.catalog()["Bank"]
        self.assertEqual(entry, {"title": "Bank", **lib.extract_group(BANK)})
        doc, root = lib.page(600, 500)
        for name, width in (("large", 220), ("small", 75)):
            _, h = lib.place(root, "Bank", name, 0, 0, width)
            self.assertAlmostEqual(h, width * entry["h"] / entry["w"], places=3)
        self.assertFalse(inspect_graph(doc.find(".//mxGraphModel"), component=True))

    def test_nested_group_without_surrounding_figure(self):
        doc, _ = lib.page(800, 600)
        second, root = lib.page(800, 600, background="#aaaaaa")
        doc.append(second[0])
        lib.place(root, "Bank", "host", 20, 20, 450)
        lib.place(root, "Quill", "bot", 65, 27, 55, parent="host")
        lib.place(root, "File search", "outside", 510, 15, 120)
        source = self.folder / "multi-page café.drawio"
        lib.write_new(doc, source)
        snapshot = source.read_bytes()
        with self.use_temp:
            with self.assertRaises(ValueError):
                lib.add_component("Agent", source, page_no=2)
            self.assertTrue(lib.add_component("A & B", source, "bot", 2))
            entry = lib.catalog()["A & B"]
            model = ET.fromstring(entry["xml"])
            self.assertFalse(inspect_graph(model, component=True))
            self.assertNotIn('id="outside"', entry["xml"])
            self.assertNotIn('id="host"', entry["xml"])
            group = model.find("root")[2]
            self.assertEqual(group.get("parent"), "1")
            self.assertEqual((group[0].get("x"), group[0].get("y")), ("0", "0"))
            self.assertEqual(entry["w"], 55)
        self.assertEqual(source.read_bytes(), snapshot)

    def test_duplicate_and_explicit_update(self):
        with self.use_temp:
            self.assertTrue(lib.add_component("Bank", BANK))
            before = self.library.read_bytes()
            doc, root = lib.page(500, 500)
            lib.place(root, "Bank", "moved", 65, 44, 83)
            copy = self.folder / "copy.drawio"
            lib.write_new(doc, copy)
            self.assertFalse(lib.add_component("Bank", copy))
            with self.assertRaises(ValueError):
                lib.add_component("Duplicate", copy)
            changed = self.folder / "changed.drawio"
            root[3].set("value", "A < B")
            lib.write_new(doc, changed)
            with self.assertRaises(ValueError):
                lib.add_component("bank", changed)
            with self.assertRaises(ValueError):
                lib.add_component("Missing", changed, replace=True)
            self.assertEqual(before, self.library.read_bytes())
            self.assertTrue(lib.add_component("Bank", changed, replace=True))
            self.assertEqual(list(lib.catalog()), ["Bank"])
            self.assertFalse(lib.add_component("Bank", changed))

    def test_external_edge_rejected_without_writing(self):
        doc, root = lib.page(900, 500)
        lib.place(root, "Quill", "actor", 40, 20, 100)
        lib.place(root, "Bank", "console", 400, 20, 200)
        edge = ET.SubElement(root, "mxCell", id="cross", parent="actor", edge="1",
                             source="actor-1", target="console")
        ET.SubElement(edge, "mxGeometry", relative="1", **{"as": "geometry"})
        source = self.folder / "cross.drawio"
        lib.write_new(doc, source)
        before = self.library.read_bytes()
        with self.use_temp, self.assertRaises(ValueError):
            lib.add_component("Actor", source, "actor")
        self.assertEqual(self.library.read_bytes(), before)
