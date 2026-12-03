"""Exercise the workbook paths that could otherwise produce false negative asset findings."""
from collections import Counter
from io import BytesIO
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
import audit006_assets as audit


class AssetInspectionTests(unittest.TestCase):
    def test_inline_rich_text_cached_links_and_formulas(self):
        xml = b'''<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
        <sheetData><row r="1"><c r="A1" t="inlineStr"><is><r><t>675F</t></r><r><t>g.hdz</t></r></is></c>
        <c r="B1" t="str"><f>HYPERLINK("https://example.org/frame","view")</f>
        <v>file://archive/frame.tif</v></c></row></sheetData>
        <hyperlinks><hyperlink ref="A1" location="Sheet2!A1"/></hyperlinks></worksheet>'''
        counts, files = Counter(), Counter()
        audit.inspect_sheet(BytesIO(xml), "unselected", [], None, {}, counts, files)
        self.assertEqual(files, {"675Fg.hdz": 1, "frame.tif": 1})
        self.assertEqual((counts["link_formulas"], counts["hyperlink"], counts["text_url_occurrences"]), (1, 1, 2))

    def test_orphan_image_content_type_and_external_relationship(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "synthetic.xlsx"
            with ZipFile(path, "w") as z:
                z.writestr("[Content_Types].xml", '<Types><Override PartName="/orphan.bin" ContentType="image/png"/></Types>')
                z.writestr("orphan.bin", b"fixture")
                z.writestr("xl/sharedStrings.xml", "<sst/>")
                z.writestr("xl/workbook.xml", "<workbook/>")
                z.writestr("xl/_rels/workbook.xml.rels", '<Relationships><Relationship Id="x" Type="sample/image" '
                           'Target="https://example.org/external" TargetMode="External"/></Relationships>')
            spec = dict(name=path.name, bytes=path.stat().st_size, sha256="", url="")
            book, _ = audit.inspect_book(path, spec, {})
            self.assertEqual(book["media_or_embedding_parts"], ["orphan.bin"])
            self.assertEqual(book["external_relationships"][0]["target"], "https://example.org/external")

    def test_requested_rows_must_exist(self):
        xml = b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData/></worksheet>'
        with self.assertRaises(audit.AuditError):
            audit.inspect_sheet(BytesIO(xml), "Sheet1", [], {"headers": [], "header_row": 1},
                                {61: 169932}, Counter(), Counter())
