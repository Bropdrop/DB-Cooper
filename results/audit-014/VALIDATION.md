# Audit 014 verification

The published run uses **12 binary inputs, 124,765,975 bytes**, and five normalized digital newspaper pages, **77,073 UTF-8 bytes**. Inputs include four complete FBI Vault volumes, the April 9, 1972 *Twin Falls Times-News*, and seven published photographs of the modern gear. The register names the source, retrieval observation, size and SHA-256. Separate discovery records document unsuccessful searches and unavailable pages. The report uses short excerpts and page references. Only the federal pages and their two printed inscription blocks are reproduced as images. [Source register](sources.json) · [Discovery record](searches.json) · [Manifest](record-run/manifest.json)

## Reproduction

From the repository root, with Python 3.12 and a new output path, run

```bash
python -m pip install -r requirements.txt
python -m pip install pypdf==6.21.4 PyMuPDF==1.26.6
PYTHONPATH=src python research/audit014_recoveries.py --cache runs/recoveries-014 --output runs/records-014
diff -r results/audit-014/record-run runs/records-014
PYTHONPATH=src python -m unittest discover -s tests -v
```

The first completed build used inputs collected during the review. A second downloaded from an empty cache. All **seven output files matched byte for byte**. The source-register SHA-256 is `44ad8bac0d67020ac2f0816ee44ee911c092349dd8acb42eba2fc15b7935edba`. All **50 project tests passed**. Additional failure checks rejected an equal-length JPEG with one altered byte, an existing output, an empty crop, an out-of-page crop, an out-of-range page, inconsistent fields between the two transcriptions and a repeated newspaper passage. [Builder](../../research/audit014_recoveries.py) · [Output hashes](record-run/manifest.json)

## Page verification

Each number below is a one-based page of the complete FBI PDF. The builder checks grayscale pixel equality between source and extract at 144 dpi using PyMuPDF. An independent check used Poppler at 96 dpi for all **16 pairs**. For each pair, the bytes produced by `pdftoppm -gray -r 96 -f PAGE -l PAGE FILE.pdf` matched. Different filing copies of the same interview count as one account. [Nevada pages](record-run/lemmon-valley.pdf) · [California pages](record-run/california-finds.pdf)

| Reading copy and extract page | Original location | Detail checked against the scan |
| --- | --- | --- |
| Lemmon Valley 1 | Part 24 p. 254 | Time of April 8 call, white canopy, redacted identifier and reference to printed p. 312 of the February report. |
| Lemmon Valley 2–3 | Part 25 pp. 110, 109 | Two interviews on April 10. Sheriff’s custody receipt, absence of a pack nearby, examiner’s interpretation of stitching and weathering. |
| Lemmon Valley 4–6 | Part 110 pp. 463, 464, 465 | April 24 transmittal, separate distribution of the Reno interviews, manufacturer’s numbers and different serial suffixes in the duplicate forms. |
| California 1–4 | Part 28 pp. 267, 268, 262, 263 | Hunter’s October 21 Dog Valley find, courier record, October 25 seat-pack comparison, fitting counts and elimination. |
| California 5–6 | Part 28 pp. 309, 406 | October 31 return inquiry and November 13 disposal authorization with handwritten completion date. |
| California 7–8 | Part 28 pp. 265, 266 | October 25 Bear Creek find without a pack at the site, followed by instructions to obtain and forward the articles. |
| California 9–10 | Part 28 pp. 365, 374 | Two accounts of the orange parachute, their different dates for the showing, their references to a pack, and the named Plumas County disposition. |

**Inscriptions.** Two people’s recorded encounters are represented by two FBI forms. The six entries on each were transcribed from a graphical view and then checked on the separately filed copies. The builder extracts the two blocks at 200 dpi from fixed page coordinates and compares the curated readings. Five fields agree after punctuation, case and spacing are ignored. The final letter of the serial still differs. A successful replay verifies extraction and comparison of those readings. Adjudicating the correct letter requires evidence beyond these forms. [Handover crop](record-run/sheriff-turnover.png) · [Examiner crop](record-run/air-guard-examination.png) · [Six-field comparison](record-run/canopy-markings.json)

**Newspapers.** A second parser using Python’s standard-library HTMLParser independently selected and normalized the OCR from the raw publisher HTML. It reproduced the hashes of all five complete texts and rechecked all nine excerpt offsets. The June 28 Tribune text also matches the prior audit. The scans available as public previews of the Provo pages were 240 × 300 pixels. They did not resolve words missing from the OCR. The Utah digital newspaper collection returned HTTP 418 from this environment. An unobstructed scan or microfilm of the June 28 article is still needed to read the full location. The Idaho front-page scan independently shows the UPI flare-parachute dispatch. [Normalized text locks](sources.json) · [Reproduced offsets](record-run/press-locators.json) · [April 9 Idaho scan](https://tfpl.sfo2.digitaloceanspaces.com/Newspapers/Times-News_TF289/PDF/1972_04_09.pdf#page=1)

**Modern images.** An initial empty-cache replay using the Audit 011 lock stopped at the 2026 photograph of the worn harness. The old delivery was 120,574 bytes. The publisher then served 117,605 bytes at the same URL, also obtained when JPEG format was explicitly requested. Both decode to 1600 × 899 RGB. The maximum absolute per-channel pixel differences between the old and fresh renditions were 7, 5 and 7 on a 0–255 scale. Audit 014 records both hashes and uses the explicit-format URL. The other six original locks reproduced. The frontal view in either rendition leaves the rear of the container outside the frame. [Old image register](../audit-011/sources.json) · [New lock, original delivery and per-photo reviews](sources.json)

The discovery register contains 53 bounded third-party file-index queries, 27 newspaper-page, issue or preview requests, selected archival catalog lookups, and three previously acquired *Deseret News* image references. The result counts can include duplicate file copies and say nothing about unindexed records. No signed Utah custody receipt, Utah exhibit number, or complete comparison photograph of the modern container was recovered. [Searches, retrieval dates, failures and scope](searches.json) · [Report and unsent record requests](../../docs/AUDIT-014.md)
