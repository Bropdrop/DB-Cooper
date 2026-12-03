# Audit 010 verification

**December 3, 2026 UTC.** Remote `main` was `52eed616982d6dd0241b3b50339f158cb53a6eab` before this investigation. Eight locked inputs total **150,648,899 bytes**. They include four original federal court data files preserved by NARA, the FJC civil release, two codebooks and one FBI Vault volume. The [source register](sources.json) records the URLs, retrieval times, sizes and SHA-256 hashes. The [run manifest](record-run/manifest.json) records the output hashes and the image hash for each PDF page.

## Replay

Use Python 3.12 with the repository requirements and the same PDF dependencies as Audit 009.

```bash
python -m pip install pypdf==6.21.4 PyMuPDF==1.26.6
PYTHONPATH=src python research/audit010_claim.py --cache runs/claim-010 --output runs/records-010
diff -r results/audit-010/record-run runs/records-010
PYTHONPATH=src python -m unittest discover -s tests -v
```

A run from the research downloads, a second run from a genuinely empty cache and a replay of the final code produced byte-identical extracts, reading copies and manifests. The source-register SHA-256 is `af006853981c5d41f5394f1401fd3ab556bb15d1ccd50413bbadd40bb76cf8c2`. All **50** existing project tests passed. Separate checks rejected a malformed fixed-width row, an empty file, an absent key, a duplicate key and an existing output directory. PyMuPDF checked all 12 pages against their original 144-dpi grayscale renderings. An independent Poppler comparison matched all 12 at 96 dpi. [Court extract](record-run/court-records.json) · [Source pages](record-run/source-pages.pdf)

## Court record checks

The newspaper supplies the plaintiff’s name, defendant, state, period and subject. The FJC search examined **2,820,279** data rows and retained both spellings, *Paterson* and *Patterson*, in the captions of cases filed in Utah in 1973. Of **450** Utah rows, one reads **PATTERSON V USA**, at TSV line **1,954,893**. The other spelling returned a company in a different case. All three dockets filed on the later account’s May 21 date were different. The surname, United States defendant and property-damage classification support the proposed locator. The retained caption gives no first name or description of the property.

| Dataset | Full data rows | Location and fields independently checked |
| --- | ---: | --- |
| FJC civil, 1970–87 | 2,820,279 | Line 1,954,893. Office 2, docket 7300151, May 7 filing, subject 380, October 17 closure, disposition −9, procedural progress 4. |
| NARA civil filings, FY 1973 | 98,560 | Line 98,331. Key 108821730151, date 050773, caption PATTERSON V USA. |
| NARA civil pending, FY 1973 | 101,333 | Line 101,168. Same key, filing date and caption. |
| NARA civil terminations, FY 1974 | 97,633 | Line 97,304. Same key and caption. Date 101773, progress 4, blank disposition, judgment type and party favored. |
| NARA criminal filings, FY 1972 | 65,368 | Line 65,178. District 1088, office 2, year 72, sequence 00033, defendant 01, **MCCOY RICHARD F JR**, filing month 7204. |

The FJC civil and NARA criminal files have headers counted as line 1. The three NARA civil files have no header. Each civil record is 105 ASCII bytes plus CRLF. The historical date and key fields have different widths from the FJC release. The archived civil rows preserve the suit value `38 ` with a trailing space. The FJC data give `380`. The archived closing row has spaces in positions 85–87 and the FJC outcome fields are −9. The NARA technical specifications give the same byte and record counts for each of the four data files. The FJC cumulative ZIP passed a complete CRC check. [Layouts and code 380, reading copy pp. 3–5](record-run/source-pages.pdf#page=3) · [NARA technical specifications](https://catalog.archives.gov/medialz/electronic-records/rg-116/DSF/DSF_TSS404.pdf)

Independent checks use standard text tools.

```bash
unzip -p runs/claim-010/civil.zip | awk -F '\t' '$2=="88" && $5~/1973$/ && $16=="PATTERSON V USA" {print NR,$3,$4,$5,$7,$17,$19,$21}'
rg --no-heading -n '^108821730151' runs/claim-010/RG116.CIV*.txt
awk -F '|' '$2=="1088" && $3=="2" && $4=="72" && $5=="00033" && $6=="01" {print NR,$8,$10,$39}' runs/claim-010/RG116.CRMFILE.C72.txt
```

The original administrative files and the FJC data reflect the same judicial reporting system. They check transcription and field interpretation. The dated newspaper report supplies the separate link to a parachute. The old federal appellate dataset from Audit 009 returned zero rows with the full originating district key for civil 73-151. That search cannot exclude proceedings with missing fields or determine how the civil case ended. [Search record](searches.json)

## Newspaper and archive limits

The May 22, 1973 *Salt Lake Tribune* page was retrieved twice. The HTML hashes differed. The normalized public OCR text matched on both retrievals, **13,569 characters**, SHA-256 `5a5eada5b86e547ff09b5eb5d78b4ec2526dae183e4207d676c287182ac38f43`. The OCR interleaves unrelated columns, drops the amount and renders some letters incorrectly. The 240 × 300 public preview does not permit independent reading of the figures. The report therefore attributes **$535** to the later author. The 1973 item describes allegations and refers to an administrative claim. The signed complaint, that claim and the final order were unavailable in the sources examined. [Newspaper page](https://newspaperarchive.com/salt-lake-tribune-may-22-1973-p-14/) · [Searches, failures and bounds](searches.json)

To locate the physical papers, the search checked the Denver docket and case-file series, the catalog’s two listed individual case files and NARA’s accession lists. None supplies Patterson’s box. The Utah Digital Newspapers interface returned HTTP 418, the attempted October 18 and 19 *Tribune* page URLs returned 404, and the RECAP query returned 403. The absence of a newspaper follow-up cannot establish dismissal, settlement or any other disposition. No outside contact or paid order was made. [Catalog and source details](sources.json) · [Report and unsent request](../../docs/AUDIT-010.md)
