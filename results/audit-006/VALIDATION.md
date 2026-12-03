# Audit 006 validation

**Checked 3 December 2026 UTC.** Two complete scans of the six locked workbooks produced identical files. All **50 tests passed**. The three-page FBI extract reproduced byte for byte from the three official volumes. [Workbook manifest](workbook-run/manifest.json) · [Document sources and render hashes](parachute/sources.json)

## Tie workbooks

- Each input passed both its size and SHA-256 check before and after reading. We used the official supplements and four legacy mirrors acquired and verified on December 3. The numerical comparison target and neighbor rows came from Audit 005. The new extraction reads the workbooks directly, with no dependence on a temporary numeric cache. [Acquisition URLs, UTC times and digests](../audit-005/recovery/sources.json) · [Published landmark selections](../audit-005/neighborhood-run/landmarks.json)
- The inspection enumerated the content types and names of every ZIP member, every relationship and each named worksheet. It searched for embedded media and attachments, worksheet drawing, picture, OLE and hyperlink elements, HYPERLINK and IMAGE formulas, and filename or URL text. The text search covered shared and inline strings, cached string cells, formulas, defined names, drawing text and cell comments. The listed filename extensions and URL schemes are in the code. Results describe conventional workbook features and readable pointers in these exact six files. Files held elsewhere and unnamed image-to-acquisition mappings remain outside that coverage. [Code](../../research/audit006_assets.py) · [Per-book inventory](workbook-run/packages.json)
- A separate ZIP CRC and XML check verified 118 members, 44 worksheet parts, zero external relationships, seven cell comments and seven corresponding VML note objects, one DrawingML text box and zero picture, image-data or blip nodes in the drawing parts. The worksheet scan counted 1,581 formula elements. No worksheet hyperlink or link formula was found. Positive controls exercised the search with an orphan image, an external image relationship, rich-text filenames, a cached URL, a worksheet hyperlink and a link formula. Another test requires a selected raw row to be present. [Regression tests](../../tests/test_assets006.py)
- A separate read compared every numeric locator on all six legacy and nine S2 rows with the Audit 004 extraction whose SHA-256 begins `d8f150eb72aa`. An openpyxl read independently matched S1 row 61's particle ID and both class labels. The exported local coordinate systems have no established conversion between CG, DAC and image pixels. [16 source rows](workbook-run/field-locators.json) · [Audit 004 manifest](../audit-004/geometry-run/manifest.json)

With the inputs acquired as in the [repository instructions](../../README.md#reproduce-the-analysis), reproduce into a new directory.

```bash
PYTHONPATH=src python research/audit006_assets.py \
  --sources data --legacy-sources runs/legacy-sources --output runs/workbook-assets-replay
diff -r results/audit-006/workbook-run runs/workbook-assets-replay
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Historical documents and photographs

The official PDF SHA-256 values, original page numbers, printed case-file identifiers, UTC retrieval times and extract order are in the source record. A third-party searchable index located the December inventory and the Seattle report. We read both official scan images and rechecked the original aircraft-search page. All three pages rendered identically to their corresponding extract pages at 144 dpi in grayscale. The image-pixel hashes are separate from the PDF file hashes. [Source record](parachute/sources.json) · [Three-page reading copy](parachute/reno-pages.pdf)

To rebuild the reading copy, use pypdf 6.21.4 and the full PDFs obtained from the three `full_volume.url` entries, verified against `full_volume.sha256`. Add the indicated pages to a new `PdfWriter` in their listed order, using `reader.pages[source_page_1_based - 1]`, then write the file. A second build reproduced all 221,904 bytes with SHA-256 `f509d574d68b1f99e094aa750c965219515caf781d80cefa9715a36d1866db0d`.

The original 2011 article links all three inspected 2592 × 1944 JPEGs. Their SHA-256 values and delivery URLs are retained for checking the field readings against the full-size photographs. The article supplies their 2011 context. The scans and photos do not authenticate the modern North Carolina equipment. [Historical comparison and outstanding records](../../docs/parachute-006.md)
