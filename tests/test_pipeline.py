"""Failure-oriented tests; no network, source rewrites, or case-data mocks."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import AuditError, NoRedirect, ROOT, acquire, load_lock, validate_url, verify_file
from cooper_tie.workbooks import read_s2, validate_headers, validate_s2


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.lock = load_lock(ROOT / "source_lock.json")
        self.s2_spec = next(s for s in self.lock["sources"] if s.get("table") == "S2")
        self.headers = self.s2_spec["schema"]["headers"]

    def numeric_fixture(self):
        a = np.zeros((2, len(self.headers)))
        ix = {name: i for i, name in enumerate(self.headers)}
        a[:, ix["PART#"]] = [1, 2]
        a[:, ix["X_ABS"]] = [0, 1]
        a[:, ix["PSEM_CLASS"]] = 17
        a[:, 20:24] = [9, 11, 12, 13]
        a[:, 24:28] = [40, 30, 20, 10]
        a[:, 31:35] = [40, 30, 20, 10]
        a[:, ix["LIVE_TIME"]] = .4
        a[:, ix["COUNTS"]] = 10000
        return a

    def test_valid_numeric_fixture(self):
        validate_s2(self.numeric_fixture(), self.headers, 2)

    def test_changed_bytes_fail_before_archive_parser(self):
        p = self.root / "changed.xlsx"
        p.write_bytes(b"changed")
        spec = dict(self.s2_spec, bytes=7, sha256=hashlib.sha256(b"correct").hexdigest())
        with patch("cooper_tie.workbooks.zipfile.ZipFile") as parser:
            with self.assertRaisesRegex(AuditError, "SHA-256"):
                read_s2(p, spec)
            parser.assert_not_called()

    def test_changed_header_rejected(self):
        changed = self.headers.copy()
        changed[31], changed[32] = changed[32], changed[31]
        with self.assertRaises(AuditError):
            validate_headers(changed, self.headers)

    def test_duplicate_particle_id_rejected(self):
        a = self.numeric_fixture()
        a[1, 0] = 1
        with self.assertRaises(AuditError):
            validate_s2(a, self.headers, 2)

    def test_fractional_particle_id_rejected(self):
        a = self.numeric_fixture()
        a[1, 0] = 1.5
        with self.assertRaisesRegex(AuditError, "Nonintegral"):
            validate_s2(a, self.headers, 2)

    def test_nonfinite_value_rejected(self):
        for value in [float("nan"), float("inf")]:
            a = self.numeric_fixture()
            a[0, 0] = value
            with self.assertRaises(AuditError):
                validate_s2(a, self.headers, 2)

    def test_incorrect_top_four_rejected(self):
        a = self.numeric_fixture()
        a[0, 24:26] = [30, 40]
        with self.assertRaisesRegex(AuditError, "top-four"):
            validate_s2(a, self.headers, 2)

    def test_existing_output_cannot_be_replaced(self):
        stage, target = self.root / "stage", self.root / "existing"
        stage.mkdir(); target.mkdir()
        (target / "preserve.txt").write_text("unchanged")
        with self.assertRaises(AuditError):
            publish_noreplace(stage, target)
        self.assertEqual((target / "preserve.txt").read_text(), "unchanged")
        self.assertTrue(stage.exists())

    def test_empty_existing_output_cannot_be_replaced(self):
        stage, target = self.root / "stage", self.root / "existing"
        stage.mkdir(); target.mkdir()
        with self.assertRaises(AuditError):
            publish_noreplace(stage, target)

    def test_complete_publication(self):
        stage, target = self.root / "stage", self.root / "published"
        stage.mkdir()
        write_json(stage / "manifest.json", {"status": "complete"})
        publish_noreplace(stage, target)
        self.assertFalse(stage.exists())
        self.assertEqual(json.loads((target / "manifest.json").read_text())["status"], "complete")

    def test_nonfinite_json_is_not_written(self):
        p = self.root / "bad.json"
        with self.assertRaises(ValueError):
            write_json(p, {"value": float("nan")})
        self.assertFalse(p.exists())

    def test_redirect_is_rejected(self):
        with self.assertRaises(AuditError):
            NoRedirect().redirect_request(None, None, 302, "redirect", {}, "https://example.org/")

    def test_http_or_other_object_url_rejected(self):
        for url in [self.s2_spec["url"].replace("https:", "http:"), self.s2_spec["url"].replace("PMC13534876.1/", "OTHER/")]:
            with self.assertRaises(AuditError):
                validate_url(dict(self.s2_spec, url=url))

    def test_changed_existing_source_is_not_replaced(self):
        spec = self.lock["sources"][0]
        p = self.root / spec["name"]
        p.write_bytes(b"preserve changed input")
        with patch("cooper_tie.sources.urllib.request.build_opener") as opener:
            with self.assertRaises(AuditError):
                acquire(self.root, self.lock)
            opener.return_value.open.assert_not_called()
        self.assertEqual(p.read_bytes(), b"preserve changed input")


if __name__ == "__main__":
    unittest.main()
