# Audit 015 verification

The starting remote main was `a8f492d8a5869ce32d0df0b48969c2d6f6d28b0b`. Seven complete FBI Vault PDFs total **228,862,362 bytes**. The source register records the URL, HTTP observation, byte count and SHA-256 of each. It reuses four NORJAK locks from Audits 007/008 and adds Cooper Part 29 and both official Richard McCoy volumes. A fresh acquisition reproduced all seven files. The register’s SHA-256 is `d4d566b8f92fcaebf9737c0f87ca6f339041949468678ecfcc833dd8e9807361`. [Source register](sources.json)

## Reading copies

Page numbers below are one-based physical pages of the full PDF. **C** denotes the D. B. Cooper collection and **M** the separate Richard McCoy collection. Two copies of a communication in separate parts are two file copies of one communication.

| Published file | Original pages in extract order |
| --- | --- |
| [Cooper decision](record-run/cooper-decision.pdf) | C110 p. 513, C26 pp. 268 and 271, C110 p. 405, C29 p. 8, C110 p. 397, C34 p. 347, C110 pp. 396, 395, 394 and 393 |
| [Interviews and immunity](record-run/interviews-and-immunity.pdf) | M1 pp. 181, 26, 27, 32, 91 and 95 |
| [Buffalo recollection and federal judgment](record-run/buffalo-recollection.pdf) | C45 pp. 210–213, M1 p. 628 |
| [Utah and Nevada chest reserves](record-run/utah-reserves.pdf) | M2 pp. 227–229, M1 pp. 247 and 116, M2 p. 444, M1 pp. 120 and 679 |
| [Warrant, home lot, receipt and lender](record-run/home-and-receipt.pdf) | M1 pp. 695, 117, 637, 642, 643 and 638, M2 pp. 254 and 609 |

The five PDFs and their manifest reproduced byte for byte from an empty input cache. The builder checked all **38** pages against the full PDFs using PyMuPDF at 144 dpi in grayscale. We also rendered the extracts and originals with **Poppler 26.05.0** at 96 dpi and compared every byte of each pair of PGM images. All matched. Dates, case headings, officer and witness roles, handwritten receipts, serials and the ambiguous “other one” remark were checked visually. For the cover stamp and final digit of the Springville serial we also checked the April 11 spelled-out number. The original-source policy preserves the redactions and the differences between the records. [Per-page image hashes and per-PDF SHA-256](record-run/manifest.json)

## OCR and coverage

The official McCoy release has **699 + 679 pages**. Its two front sheets bear FOIPA number **1402073-0** and identify deleted pages. A text-layer extraction produced page breaks without usable text. We rendered all released pages with PyMuPDF 1.26.6, grayscale at 120 dpi, and used Tesseract 5.5.0, English, page segmentation mode 3, one internal thread per process. The English model downloaded from the 4.1.0 fast release matched the installed copy. SHA-256 is `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2`. The output preserves every raw UTF-8 page text’s SHA-256, the regular expressions and the matching physical page numbers. [English model](https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/4.1.0/eng.traineddata) · [OCR screen](screen-run/page-screen.json)

| Volume | OCR with any non-whitespace text | Source terms | Cooperation terms | Possible-benefit terms |
| --- | ---: | ---: | ---: | ---: |
| McCoy 1, 699 pages | 668 | 4 | 6 | 9 |
| McCoy 2, 679 pages | 634 | 0 | 4 | 4 |

The screen flagged **27 distinct pages**. In Part 1, pp. 27 and 32 contain the immunity report, p. 95 an interview with another prisoner and p. 181 McCoy’s own interview. Pages 60–61 refer to a redacted contact and generic informants. Pages 611 and 622–623 concern legal arguments about the search warrant. Other hits include police and airline cooperation, waiver language, a printed form and a descriptive use of “benefit.” Part 2 hits include airline and agency assistance and McCoy’s military education benefits. Underlying scans and surrounding pages determine the meaning. The posthumous conditional interview in the *Cooper* collection and the handwritten Crossbow receipt illustrate why the word screen alone cannot establish a negative. [FBI originals](https://vault.fbi.gov/richard-mccoy) · [Reading of competing explanations](../../docs/AUDIT-015.md)

A separate page-by-page OCR run wrote raw UTF-8 outputs locally using Tesseract’s installed default English model. An independent comparison rebuilt raw text hashes, nonblank counts and term hits from those 1,378 outputs. They all matched. Re-running the published OCR command against the independent download also reproduced the complete JSON byte for byte. The published page screen has SHA-256 `db0bd17d491e3562ae85b6ee0e57bec1f10cedd0d3e496e6861a941379e5d0ea`. Matching output demonstrates that the same pages and settings reproduce the screen. Handwriting, image quality, withheld pages and documents filed elsewhere limit what it can find.

The live Cooper index returned zero for the exact name-plus-informant and name-plus-immunity queries, yet the separate McCoy collection contains a real grant. The index also returned unrelated names, witness reports and a newspaper use of “cooperate.” Of 49 requests, six initially returned HTTP 429 and each corresponding query later succeeded. The retry for “mc coy” plus “prison” surfaced the Buffalo teletype. Its 1980 sentence discrepancy was checked against the 1972 judgment and published appeal. Four further searches for the Buffalo file, date and name returned versions of the same communication. No direct Seattle reply was located. Examination of the original pages around the Part 110 copy found the June 10, 1992 agent’s memorandum at p. 374 and same-day request at p. 375. These additional pages are in the locked full volume. The search register includes timestamps, hashes, queries, public sources and failed searches for the underlying statement and earlier headquarters teletype. [Search record](searches.json) · [Published appeal](https://law.resource.org/pub/us/case/reporter/F2/478/478.F2d.176.72-1646.html)

## Reproduction

Use Python 3.12, pypdf 6.21.4, PyMuPDF 1.26.6 and the Tesseract installation above. From the repository root, use new output directories.

```bash
PYTHONPATH=src python research/audit007_records.py --audit 015 --cache runs/vault-015 --output runs/records-015
diff -r results/audit-015/record-run runs/records-015
PYTHONPATH=src python research/audit015_screen.py --cache runs/vault-015 --output runs/screen-015
diff -r results/audit-015/screen-run runs/screen-015
PYTHONPATH=src python -m unittest discover -s tests -v
```

Both builders refused existing output paths. A deliberately wrong PDF size and a same-size altered English model both failed verification before output publication. All **50 project tests passed**. [Reading-copy builder](../../research/audit007_records.py) · [OCR builder](../../research/audit015_screen.py)
