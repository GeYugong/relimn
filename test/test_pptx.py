import base64
import tempfile
import unittest
import zlib
from pathlib import Path
from urllib.parse import quote
from zipfile import ZipFile

from pptx import Presentation

from scripts.export_pptx import export


class PowerPointTests(unittest.TestCase):
    def test_pages_and_labels(self):
        model = (
            '<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            '<mxCell id="label" parent="1" vertex="1" style="html=1;" '
            'value="图 H&lt;sub&gt;2&lt;/sub&gt;O">'
            '<mxGeometry x="10" y="10" width="100" height="40" as="geometry"/>'
            '</mxCell></root></mxGraphModel>'
        )
        compressed = base64.b64encode(zlib.compress(quote(model).encode())[2:-4]).decode()
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "demo.drawio"
            dest = src.with_suffix(".pptx")
            src.write_text(
                f"<mxfile><diagram>{model}</diagram><diagram>{compressed}</diagram></mxfile>",
                encoding="utf8",
            )
            self.assertEqual(export(src, dest), 2)
            for slide in Presentation(dest).slides:
                self.assertEqual(slide.shapes[0].text, "图 H2O")
                self.assertIn('baseline="-25000"', slide.shapes[0]._element.xml)
            with self.assertRaises(FileExistsError):
                export(src, dest)

    def test_workflow(self):
        src = Path(__file__).resolve().parents[1] / "docs" / "pipeline.drawio"
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "workflow.pptx"
            self.assertEqual(export(src, dest), 1)
            shapes = {s.name: s for s in Presentation(dest).slides[0].shapes}
            self.assertIn(".pptx", shapes["out"].text)
            self.assertGreater(len(shapes["plan-book"].shapes), 1)
            self.assertIn("cxnSp", shapes["flow1"]._element.tag)
            with ZipFile(dest) as archive:
                self.assertNotIn(b"<p:pic>", archive.read("ppt/slides/slide1.xml"))
