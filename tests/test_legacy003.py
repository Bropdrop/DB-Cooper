"""Focused legacy-layout and absent-column regression checks; no network."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from lxml import etree

SCRIPT = Path(__file__).resolve().parents[1] / "research/audit003_legacy.py"
module_spec = importlib.util.spec_from_file_location("audit003_legacy", SCRIPT)
legacy = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(legacy)


class LegacyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def fixture(self, *, with_hg=True, mutate=None):
        headers = legacy.META + ["O", "Ag"] + (["Hg"] if with_hg else [])
        units = ["1"] * len(headers)
        units[headers.index("LIVE_TIME")] = " seconds"
        units[len(legacy.META):] = ["%(k)"] * (len(headers) - len(legacy.META))
        types = ["FLOAT"] * len(headers)
        types[0] = "LONG"
        types[headers.index("PSEM_CLASS")] = "INT16"
        schema = {"name": "MA-16-550-675F", "header_row": 3, "units_row": 4,
                  "types_row": 5, "first_data_row": 6, "headers": headers,
                  "units": units, "types": types, "hdz_basename": "675Fg.hdz"}
        rows = {1: ["Exported", r"C:\laboratory\private-folder\675Fg.hdz"],
                3: headers.copy(), 4: units.copy(), 5: types.copy()}
        for number in [6, 7]:
            values = ["0"] * len(headers)
            v = {"PART#": str(number - 5), "PSEM_CLASS": "Silver-rich",
                 "LIVE_TIME": "1.025", "COUNTS": "1000.25" if number == 6 else "1001",
                 "FIRST_ELEM": "Ag", "SECOND_ELEM": "Hg" if with_hg else "Al",
                 "THIRD_ELEM": "F", "FOURTH_ELEM": "Na", "O": "10",
                 "Ag": "60" if with_hg else "100"}
            if with_hg:
                v["Hg"] = "40"
            for key, value in v.items():
                values[headers.index(key)] = value
            rows[number] = values
        if mutate:
            mutate(rows, headers)

        def sheet_xml(data):
            sheet = etree.Element(legacy.NS + "worksheet", nsmap={None: legacy.NS[1:-1]})
            etree.SubElement(sheet, legacy.NS + "dimension", ref="A1:AK7")
            container = etree.SubElement(sheet, legacy.NS + "sheetData")
            for r, values in sorted(data.items()):
                row = etree.SubElement(container, legacy.NS + "row", r=str(r))
                for i, value in enumerate(values):
                    if value is None:
                        continue
                    n, letters = i + 1, ""
                    while n:
                        n, rest = divmod(n - 1, 26)
                        letters = chr(65 + rest) + letters
                    cell = etree.SubElement(row, legacy.NS + "c", r=f"{letters}{r}", t="inlineStr")
                    inline = etree.SubElement(cell, legacy.NS + "is")
                    etree.SubElement(inline, legacy.NS + "t").text = value
            return etree.tostring(sheet)

        workbook = etree.Element(legacy.NS + "workbook", nsmap={None: legacy.NS[1:-1], "r": legacy.REL[1:-1]})
        sheets = etree.SubElement(workbook, legacy.NS + "sheets")
        for i, name in enumerate(["SUMMARY", schema["name"]], 1):
            etree.SubElement(sheets, legacy.NS + "sheet", name=name, sheetId=str(i), attrib={legacy.REL + "id": f"rId{i}"})
        relns = "{http://schemas.openxmlformats.org/package/2006/relationships}"
        relations = etree.Element(relns + "Relationships", nsmap={None: relns[1:-1]})
        for i in [1, 2]:
            etree.SubElement(relations, relns + "Relationship", Id=f"rId{i}", Target=f"worksheets/sheet{i}.xml")
        path = self.directory / "fixture.xlsx"
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("xl/workbook.xml", etree.tostring(workbook))
            archive.writestr("xl/_rels/workbook.xml.rels", etree.tostring(relations))
            archive.writestr("xl/sharedStrings.xml", f'<sst xmlns="{legacy.NS[1:-1]}"/>')
            archive.writestr("xl/worksheets/sheet1.xml", sheet_xml({}))
            archive.writestr("xl/worksheets/sheet2.xml", sheet_xml(rows))
        spec = {"name": path.name, "url": "https://example.invalid/fixture.xlsx", "bytes": path.stat().st_size,
                "sha256": legacy.digest(path), "role": "summary_particle_data", "analyze": True,
                "max_uncompressed_bytes": 100000, "worksheet_names": ["SUMMARY", schema["name"]],
                "particle_sheets": [schema]}
        return path, spec

    def test_units_and_type_rows_are_not_particles(self):
        path, spec = self.fixture()
        _, sheets, rows = legacy.inspect_workbook(path, spec)
        s = sheets[0]
        self.assertEqual(s["observed_particle_rows"], 2)
        self.assertEqual(s["source_row_range"], [6, 7])
        self.assertEqual(s["ids"]["unique_count"], 2)
        self.assertEqual(s["COUNTS_source_values"]["fractional_rows"], 1)
        self.assertEqual(s["Hg_Ag_export_criteria"]["both_in_top_four_rows"], 2)
        self.assertEqual([r["source_row"] for r in rows], [6, 7])
        self.assertNotIn("private-folder", str(sheets) + str(rows))

    def test_foreign_header_unit_or_type_is_rejected(self):
        changes = [(3, "Ag", "Cd"), (4, "LIVE_TIME", "hours"), (5, "PART#", "FLOAT")]
        for row, header, value in changes:
            with self.subTest(row=row):
                def change(rows, headers):
                    rows[row][headers.index(header)] = value
                path, spec = self.fixture(mutate=change)
                with self.assertRaisesRegex(legacy.AuditError, "Foreign or incomplete"):
                    legacy.inspect_workbook(path, spec)

    def test_missing_hg_column_is_unavailable_not_zero(self):
        path, spec = self.fixture(with_hg=False)
        _, sheets, rows = legacy.inspect_workbook(path, spec)
        pair = sheets[0]["Hg_Ag_export_criteria"]
        self.assertFalse(pair["both_positive_available"])
        self.assertEqual(pair["both_positive_missing_columns"], ["Hg"])
        self.assertIsNone(pair["both_positive_rows"])
        self.assertTrue(pair["top_four_available"])
        self.assertEqual(pair["both_in_top_four_rows"], 0)
        self.assertEqual(rows, [])

    def test_top_four_symbol_can_exist_without_its_element_column(self):
        def change(rows, headers):
            rows[6][headers.index("SECOND_ELEM")] = "Hg"
        path, spec = self.fixture(with_hg=False, mutate=change)
        _, sheets, rows = legacy.inspect_workbook(path, spec)
        self.assertEqual(sheets[0]["Hg_Ag_export_criteria"]["both_in_top_four_rows"], 1)
        self.assertIsNone(rows[0]["pair_source_values"]["Hg"])
        self.assertIsNone(rows[0]["both_exported_values_positive"])
        self.assertEqual(sheets[0]["top_four_column_consistency"]["missing_element_column_occurrences"]["Hg"], 1)

    def test_missing_cell_is_not_imputed_as_zero(self):
        def change(rows, headers):
            rows[6][headers.index("Ag")] = None
        path, spec = self.fixture(mutate=change)
        with self.assertRaisesRegex(legacy.AuditError, "Missing or nonnumeric value"):
            legacy.inspect_workbook(path, spec)

    def test_blank_top_four_slots_remain_blank(self):
        def change(rows, headers):
            rows[6][headers.index("THIRD_ELEM")] = None
            rows[6][headers.index("FOURTH_ELEM")] = None
        path, spec = self.fixture(mutate=change)
        _, sheets, rows = legacy.inspect_workbook(path, spec)
        self.assertEqual(sheets[0]["top_four_column_consistency"]["blank_symbol_slots"], 2)
        self.assertIsNone(rows[0]["source_values"]["FOURTH_ELEM"])
        self.assertEqual(sheets[0]["Hg_Ag_export_criteria"]["both_in_top_four_rows"], 2)

    def test_fractional_id_is_rejected(self):
        def change(rows, headers):
            rows[6][headers.index("PART#")] = "1.5"
        path, spec = self.fixture(mutate=change)
        with self.assertRaisesRegex(legacy.AuditError, "Particle ID is fractional"):
            legacy.inspect_workbook(path, spec)

    def test_duplicate_ids_are_reported_without_silent_deduplication(self):
        def change(rows, headers):
            rows[7][headers.index("PART#")] = "1"
        path, spec = self.fixture(mutate=change)
        _, sheets, rows = legacy.inspect_workbook(path, spec)
        self.assertEqual(sheets[0]["observed_particle_rows"], 2)
        self.assertFalse(sheets[0]["ids"]["all_unique"])
        self.assertEqual(sheets[0]["ids"]["duplicates"], [{"particle_id": 1, "rows": 2}])
        self.assertEqual(len(rows), 2)

    def test_changed_bytes_fail_before_zip_parser(self):
        path, spec = self.fixture()
        with path.open("ab") as stream:
            stream.write(b"changed")
        with patch.object(legacy.zipfile, "ZipFile") as parser:
            with self.assertRaisesRegex(legacy.AuditError, "Pinned byte identity"):
                legacy.inspect_workbook(path, spec)
            parser.assert_not_called()

    def test_derivative_inventory_never_contributes_rows(self):
        path, spec = self.fixture()
        spec = copy.deepcopy(spec)
        spec.update(analyze=False, role="derivative_inventory_only")
        inventory, sheets, rows = legacy.inspect_workbook(path, spec)
        self.assertEqual(len(inventory["worksheets"]), 2)
        self.assertEqual(sheets, [])
        self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
