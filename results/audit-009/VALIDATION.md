# Audit 009 verification

**December 3, 2026 UTC.** The starting remote commit was `0a462ad5ae9c2b7323e6ded47d20b25bffa39434`. The [source register](sources.json) locks eight binary inputs totaling **167,966,345 bytes**. The [output manifest](record-run/manifest.json) records the hashes of the court extract, nine-page reading copy and original microfilm image. The register also gives retrieval times, sizes and hashes for the FJC documentation, judicial opinion, NARA descriptions and press accounts consulted.

### Replay

Use Python 3.12, the repository requirements, and the same PDF versions as Audits 007 and 008. Choose a new output directory. Full input archives remain in the local cache.

```bash
python -m pip install pypdf==6.21.4 PyMuPDF==1.26.6
PYTHONPATH=src python research/audit009_dockets.py --cache runs/court-009 --output runs/records-009
diff -r results/audit-009/record-run runs/records-009
PYTHONPATH=src python -m unittest discover -s tests -v
```

- A build from verified local inputs and a second build from an empty cache produced byte-identical outputs. A replay of the final code matched the published results. The source-register SHA-256 is `12474c705f933acb078bc1a054867bcbb83a407f9611dd6abe226f24984fd5ab`. All 50 existing pipeline tests passed.
- The first full criminal-archive response stopped at **8,388,608** bytes and lacked the ZIP central directory. A retry had the same issue. The successful download assembled four contiguous HTTP 206 responses, checked each requested range, total length and SHA-256, and passed a ZIP CRC check. The complete archive has **15,673,434** bytes and SHA-256 `ec7a25822dbaca8a608f5a3ea532b88182ca1c917d0a9ce2fc0834b0fbfe12c7`. The script uses the same range mechanism for this source.
- Two simulated download failures, an incorrect range header and a short response body, were rejected before the archive entered the cache. A separate rerun against an existing output directory stopped before replacing it.
- pypdf produced the reading copy. PyMuPDF compared its nine 144-dpi grayscale pages with their locked originals. A separate Poppler 96-dpi grayscale comparison matched all nine. The archived **3,944 × 4,792** JPEG is the complete, unaltered NARA image, SHA-256 `99496715d8cf7d6a5e41cbb934f537ac3a9bd0383d7951d7a059dc48df403a5f`. The card’s names, court, docket and four dates were checked on the scan. [Nine source pages](record-run/court-pages.pdf) · [Original NARA frame](record-run/supreme-court-docket.jpg)

### Test of the court-number match

The script starts with the appellate number from the **named judicial opinion**. It selects the Tenth Circuit and follows that record’s originating circuit, district, office and docket to the criminal-defendant file. It retains collisions for inspection. The name fields on the selected statistical records are blank. Agreement on hearing and judgment dates gives a check independent of surname matching. [Extract](record-run/court-records.json) · [Published decision](https://law.resource.org/pub/us/case/reporter/F2/478/478.F2d.176.72-1646.html)

| Independent check | Result |
| --- | --- |
| Full files, read with `unzip` and `awk` | 1,414,913 appeal rows and 1,420,711 criminal-defendant rows, excluding headers |
| Raw appeal row, header counted as line 1 | Line **39,008**, circuit 10, docket 7201646. The originating fields are **10 / 88 / 2 / 7200033**. Hearing Feb. 21 and judgment May 7, 1973. |
| Raw district rows | Line **234,152**, office **2**, defendant **1**. Line **234,088**, office **1**, also matches 7200033 when the office is omitted. Their offense, filing month, disposition month and sentence fields differ. |
| Scope of an unqualified number | **10** appellate rows across different circuits carry 7201646. The full district key identifies a single row in this release. |
| Reporter order | 414 U.S. **828**, source PDF p. 28, explicitly gives Supreme Court docket **72-1636** and the lower court’s reporter citation. |

The independent field selection can be repeated without the Python parser.

```bash
unzip -p runs/court-009/ap71to07.zip ap71to07.txt | awk -F '\t' '$1=="10" && $2=="7201646" {print NR,$18,$19,$20,$21,$22,$37,$38}'
unzip -p runs/court-009/cr70to95.zip cr70to95.txt | awk -F '\t' '$1=="10" && $2=="88" && $4=="7200033" {print NR,$3,$4,$5,$6,$10,$17,$24,$25}'
```

### Archive and reporting limits

The National Archives public RG 267 export search scanned **52,914 descriptions** in **400 objects** (697,457,359 bytes). The [search record](searches.json) includes each object’s hash, the listing and query outcomes. Roll **57** is catalog ID **82659990**, with **1,015** digital objects. Frame **745**, object **82660735**, names the petitioner and records the filings. The older S3 image URL in the bulk description returned HTTP 403. The live Catalog record supplied the working public media URL, from which the original image was downloaded. The [selected catalog fields](catalog-records.json) preserve the roll, frame and Utah docket-series identifiers. [Live roll](https://catalog.archives.gov/id/82659990) · [Utah docket series](https://catalog.archives.gov/id/659965653)

The public catalog searches for the trial case and searches of the web for the numbered court filings did not yield the trial exhibit list, signed warrant return, component photograph or release order. One catalog query returned an HTTP error and one returned an HTML application shell. Neither is counted as a zero-result search. A separate RG 21 series search found the Utah docket-series description. It describes a paper series with no individual digital object listed. The physical Utah docket sheet, case jacket, physical parachute and specific box have not been inspected. The Supreme Court card establishes that the petition and opposition were filed. Neither filing’s text was recovered.

The February 2024 interviews come from one participant. Their reporting date establishes when the claim was public. His recollection of a discussion months earlier is an approximate timing claim. No FBI itemized custody or examiner record was supplied. No outside requests were sent and no paid files were ordered.
