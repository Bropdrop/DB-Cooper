# Audit 008 verification

**December 3, 2026 UTC.** Remote `main` was checked against the published Audit 007 commit `a14fc3501c164b300fe9bbc3f031b24fbdab33e4`. The four Audit 008 reading copies contain **46 page placements from 44 distinct source pages**. The source register identifies the FBI Vault URL, retrieval time, byte count and SHA-256 for each of **15 full PDFs totaling 362,178,546 bytes**. Each selected page has a one-based PDF page number, printed identifier and description. Two pages occur in two reading copies because their records bear on more than one question. [Source register](sources.json) · [Output sizes, hashes and page manifest](record-run/manifest.json)

| Reading copy | Pages | Contents |
| --- | ---: | --- |
| [Flight 305 fingerprints](record-run/paper-fingerprints.pdf) | 18 | 1971 paper recovery, June 1998 table, January 1999 completion, ticket and ashtray results |
| [United Flight 855](record-run/mccoy-flight-855.pdf) | 3 | Dated FBI synopsis, positive magazine print and Utah home-search parachute |
| [Slide and exhibit index](record-run/exhibit-index.pdf) | 13 | Seat transmittal, 1984 Q2 label, 2002 charge-out, file guide and similarly numbered property cards |
| [Tie records](record-run/tie-records.pdf) | 12 | Visible knot dust, June instruction, original item numbers, DNA mixture and trace examinations |

### Reproduction and independent checks

The reference environment used Python 3.12.14 on Linux, pypdf 6.21.4, PyMuPDF 1.26.6 and Poppler 26.05.0. From the repository root, use the environment in the [README](../../README.md) and a new output path. Poppler's `pdftoppm` must be on the path for the independent check.

```bash
python -m pip install pypdf==6.21.4 PyMuPDF==1.26.6
PYTHONPATH=src python research/audit007_records.py --audit 008 --cache runs/vault-008 --output runs/records-008
diff -r results/audit-008/record-run runs/records-008
PYTHONPATH=src python research/audit008_check.py --cache runs/vault-008 --run runs/records-008
PYTHONPATH=src python -m unittest discover -s tests -v
```

- The first build used previously downloaded files verified against their hashes. A second build started with an empty cache and downloaded all 15 full PDFs from the registered FBI URLs. The four reading copies and the manifest were byte-identical across builds. The manifest's source-register SHA-256 is `aaf4f0410fba44177abe0ff534f8ff14d3855aff3e98ba2fafed3c5d83ef8913`.
- The extractor used pypdf to copy the pages and PyMuPDF to compare their 144-dpi grayscale renderings against the originals. The independent check rendered each specified source page and corresponding reading-copy page using Poppler at 96 dpi. All 46 pairs matched. As a negative control, the first two pages of a scratch copy of the exhibit index were swapped and its output hash and length recomputed in its scratch manifest. The direct source-page comparison still detected the first swapped page.
- The default Audit 007 command reproduced its two historical PDFs and manifest byte for byte. All 50 existing project tests passed. They cover the existing analytical pipeline. The PDF replay, page comparisons and ledger transcription checks provide the verification specific to Audit 008. [Extractor](../../research/audit007_records.py) · [Independent checker](../../research/audit008_check.py)

### Fingerprint table

The [CSV](fingerprint-ledger.csv) transcribes every populated row of **DB Cooper-48294**, Vault Part 106 p. 92, in printed order. The two blank rows at the end are omitted. A vertical bar joins the two office/date entries printed on separate lines in row 6. Row 15 retains the source's question marks for the letter and its unknown lab report date. The printed count and field-office/date cells were checked in reverse order against the image. Each quoted count in the report can be checked directly on a single page. [Original table, reading copy p. 8](record-run/paper-fingerprints.pdf#page=8)

The first row has 24 fingerprints. The other 15 have 60. Summing all rows gives 84. The December 1971 report's five palm prints are separately described in its text. Seattle's 1998 memo gives 70 and supplies no list that reconciles the two scopes. The June table includes a photocopy of a bill and other later submissions. Neither the number of donors nor the number of Cooper's own prints can be calculated from it.

### Search coverage

The public full-text index helped locate source pages. Its OCR, document grouping, date filters, machine-written descriptions and response limits can all miss or conflate records. The [discovery log](searches.json) records **167 requests for 155 distinct URLs**. Twelve attempts were rate-limited (HTTP 429). All twelve URLs returned HTTP 200 on retry. Counts are index results as retrieved. Some searches returned fewer grouped documents than page hits and some stopped at the server's result limit. Search snippets alone were insufficient to assign an item, flight or donor.

- The exact 1B24–1B26 variant queries returned zero, while 1B23 and 1B27 returned seven and five page hits respectively. The broader property-acquisition phrase returned 38 page hits in 34 groups. The 1999 subfile was located. Its receiving inventory and a record linking its contents to 1A56 were not located. [Exhibit analysis and controls](../../docs/exhibit-008.md)
- The 1972-filtered searches for “dust” and “soil” returned nine and twelve page hits respectively, including duplicates and unrelated examinations. The unfiltered phrase “soil and dust particles” returned three hits grouped under the June instruction. The reviewed sources did not yield an examination report on a location or composition of that tie dust. [Tie findings](../../docs/AUDIT-008.md)
- Searching “Mainliner Magazine” led to a 1973 FBI report whose dated opening page identifies United Flight 855. Court-opinion searches found *United States v. McCoy*, No. 72-1646. Two public editions of the same judicial opinion were checked against the 2024 CNN interview. They represent one decision. The web retrieval log includes dates and hashes for both editions, the interview, the FBI histories, the private FOIA tracker and the two federal archival guides. An itemized trial exhibit card, subsequent return record, and component identifiers for the Utah parachute remain missing. [Parachute evidence](../../docs/parachute-008.md)

The checks establish faithful copies of publicly released pages and reproducible arithmetic. Physical custody, ownership of the impressions or hairs, assignment of a particular DNA contributor, and Cooper's identity require independent evidence. No outside requests were sent.
