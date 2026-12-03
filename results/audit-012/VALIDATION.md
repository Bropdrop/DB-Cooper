# Audit 012 verification

On December 3, 2026 the first remote branch check returned `064bab282e598e1fc09f5edde56eaea863479d62`, the published Audit 011. Five official PDFs totaling **102,704,915 bytes** supply the new eight-page reading copy. The source register also records the two earlier FBI-volume locks, newspaper observations, the publisher’s article, official collection guides and the current case histories. [Source URLs, times, sizes and SHA-256](sources.json) · [Output manifest](record-run/manifest.json)

## Replay

Use Python 3.12 and choose a new output directory. The existing reader gained an Audit 012 manifest selection. It checks sizes and hashes, verifies each page against its source rendering and refuses to replace a completed output.

```bash
python -m pip install -r requirements.txt
python -m pip install pypdf==6.21.4 PyMuPDF==1.26.6
PYTHONPATH=src python research/audit007_records.py --audit 012 --cache runs/oakland-012 --output runs/records-012
diff -r results/audit-012/record-run runs/records-012
PYTHONPATH=src python -m unittest discover -s tests -v
```

The source-register SHA-256 is `5410a860d032aa13bbff14a58601f0eb4ae33763a03a1f6b678079a0dfb9aa6d`. Building with the research copies and starting separately from an empty download cache produced byte-identical PDFs and manifests. The published PDF is **574,128 bytes**, SHA-256 `ee7cbe88b76ba67ec00cab43515d887027a097efc482523f6ea0704fcff891be`. Both the 007 and 008 selections reproduced their historical directories byte for byte. All **50** project tests passed. [Reader](../../research/audit007_records.py) · [Reading copy](record-run/oakland-loft.pdf)

## Page verification

| Reading-copy page | Original PDF page | What to inspect |
| ---: | --- | --- |
| 1–2 | Oakland 1972, 82–83 | Resolution 20792, approved February 23. The Stevens entry on p. 83 specifies L-727 and a one-year term from January 1, 1972. |
| 3 | FAA AC 149-2D, 5 | The California column gives Security Parachute Co. in San Leandro, 4049, and Stevens Para-Loft in Oakland, 4721. Both are loft certificates. The page is numbered 4 within Attachment 1. |
| 4 | Oakland 1966, 78 | Resolution 10628 names Perry D. Stevens, the former L-801 space and the new L-727 space. |
| 5–6 | Oakland 1971, 42–43 | Resolution 20194 and the dated January 1, 1971 Stevens agreement. |
| 7–8 | Oakland 1973, 63–64 | Resolution 21321 and the dated January 1, 1973 Stevens agreement. |

The builder compares grayscale images of every page at 144 dpi with PyMuPDF. An independent Poppler check rendered the source and extract pages separately with `pdftoppm -gray -r 96 -f PAGE -l PAGE FILE.pdf`. All eight PGM streams matched byte for byte in the order above. The 1972 agreement and both FAA entries were also read on the page images. The board authorized agreements for airport premises. Individual packing, issue and return transactions would be recorded elsewhere. [Page hashes at 144 dpi](record-run/manifest.json) · [Official 1972 volume](https://www.portofoakland.com/wp-content/uploads/pdfs/1972_resolutions.pdf#page=82)

## Text, press and catalog checks

- The two publisher renderings of Farnsworth’s article have different HTML wrappers. The entire sequence of nonempty article paragraphs, normalized as specified in the source register, is **22,730 UTF-8 bytes** in each and has SHA-256 `2957798061d30ee4fda7d204200f0fd2e8a92ef532c5d103472592c8dd87e60b`. They are one account. Its references and Christensen’s include the same 1991 book. Neither publishes a supplier voucher.
- Part 24 p. 307 and Part 45 p. 238 were checked against the hash-locked original FBI PDF scans. A separate OCR reading located the named passage on each page. The first describes a specified manufacture and location, the second records delivery. Neither identifies Stevens. The third-party transcription index helped locate the pages. [Original Part 24](https://vault.fbi.gov/D-B-Cooper%20/D.B.%20Cooper%20Part%2024/at_download/file#page=307) · [Original Part 45](https://vault.fbi.gov/D-B-Cooper%20/D.B.%20Cooper%20Part%2045/at_download/file#page=238)
- Five cited newspaper pages were each fetched twice. A second parser using Python’s standard library independently reproduced all ten full normalized OCR texts against the source-register lengths and hashes. The April 8 *San Mateo Times* and the June 28–30 *Salt Lake Tribune* and June 29 *Ogden Standard-Examiner* are page-specific observations. Scrambled columns, inside-section page numbering, title redirects and incomplete public OCR limit conclusions about missing details. The broader register covers **440 NewspaperArchive responses and 60 Deseret News image responses**. They include redirects and repeated content. [Individual requests](press-retrievals.csv) · [Searches, repeats and limitations](searches.json)
- The National Archives series description, court guide and Library of Congress guide were checked separately. The exact docket search returned zero public catalog results and the ancestor query returned five individually described descendants, none for McCoy. These results cannot determine the contents of an unindexed box or establish whether the printed volume survives. [Collection and search records](searches.json)

## Checks on the plain-language guide

Recounted the 61 selected records in the published audit output. Nine have the Hg–Ag label, only 2112 among those nine has positive tin, and the remaining eight have positive sulfur and chlorine. Copper and lead are zero on all 61. Each joined row has a maximum shared-element difference above seven. All four recorded rounding/zero policies return 50 incompatible and 11 untestable pairs. [61 records](../audit-002/run/selected61.json) · [Normalization results](../audit-003/normalization-run/normalization.json)

Rechecked the four candidate IDs, the source rows for 169932, and its silver, sulfur, tin, cadmium and nickel fields against the published dossier. Recounted the five forward rankings and twenty reverse rankings. These checks use the completed analytical results. Audit 012 adds no registration model, particle identification or laboratory measurement. The statements about people, gear and case events in the guide link back to their own sources. [Candidate dossier](../audit-004/candidate-dossier/dossier.json) · [Registration sensitivity](../audit-005/neighborhood-run/sensitivity.json) · [Plain-language guide](../../docs/WHAT-THE-RECORDS-SHOW.md)
