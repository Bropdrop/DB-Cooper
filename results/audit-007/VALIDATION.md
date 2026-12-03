# Audit 007 validation — witness reports and the hair-slide trail

**Verified December 3, 2026 UTC.** Twelve FBI Vault volumes totaling **333,702,709 bytes** supplied the source material. A second build downloaded all twelve from an empty cache. Both builds produced identical PDFs and manifests. All **34** extracted pages matched their original scan images. [Volume URLs, retrieval times, hashes and page order](sources.json) · [Completed manifest](record-run/manifest.json)

| Reading copy | Pages | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| [McCoy witness reports and corroborating records](record-run/mccoy-records.pdf) | 19 | 983,572 | `cb4814a0d6bf0532290fe67fb983a1a798b6462ec182268bd1c3286a4e831466` |
| [Aircraft-seat hair slide and 1A56](record-run/hair-records.pdf) | 15 | 1,382,052 | `dd58bba5dc4920d6a8cf94476c6a7cf89c5c1b214fb756edeb946132d244dbd9` |

### Reproduction

From the repository root, use the project's Python environment with the base requirements installed. The completed runs used Python 3.12.14, pypdf 6.21.4 and PyMuPDF 1.26.6 on Linux.

```bash
python -m pip install pypdf==6.21.4 PyMuPDF==1.26.6
PYTHONPATH=src python research/audit007_records.py --cache runs/vault-007 --output runs/records-007
diff -r results/audit-007/record-run runs/records-007
```

The reader verifies every volume's byte count and SHA-256 before use. It copies the one-based pages listed in the source register with pypdf. PyMuPDF renders the original and extract separately at 144 dpi in grayscale. Each pair matched in dimensions and pixel hash. The program verifies the volume bytes again before publishing a new output directory. The manifest identifies the corresponding source page for every pixel hash. As a further check, Poppler 26.05.0 rendered all 34 original/extract pairs independently at 96 dpi in grayscale. Each pair of PGM files was byte-identical. [Replay program](../../research/audit007_records.py)

Failure checks exercised a truncated first volume, a same-length incorrect volume and an existing output directory containing a sentinel file. The first two failed verification before publication. The third preserved the existing file. The repository's full existing suite also passed all **50 tests** with `PYTHONPATH=src python -m unittest discover -s tests -v`.

### Source reading and search limits

- We used the third-party searchable index and OCR to locate records, then read the official scans. The source register gives the printed case-file number alongside each PDF page and the official delivery SHA-256. A duplicate filed report corroborates wording across copies but counts as one reported event. The two FBI case-history pages and the independent FOIA tracker's page have separate retrieval records. Two direct requests for a later newspaper account returned HTTP 503. The findings about the tie and clasp use the 1972 reports. [Sources and 52 discovery queries](sources.json)
- The August 2002 charge-out and exhibit register agree on 1A56, the April 23, 1974 entry and serial 764. On the Los Angeles file copies, the handwritten numbers 763 and 764 and references to 1A56 were checked against the scans. The intended destinations were checked against the parallel lab transmittal in Part 34 p. 187, the April 30 forwarding letter and the later 1984 lab receipt. The records do not supply a signed receipt for the 1984 return, a specimen label from 1A56 or its receiving 1B number. [1974 lab copy, Part 34 pp. 186–187](https://vault.fbi.gov/D-B-Cooper%20/D.B.%20Cooper%20Part%2034/at_download/file#page=186) · [Slide chronology](../../docs/hair-slide-007.md)
- Twenty-two further index queries tested the purported successor, including property-form vocabulary and date- and office-filtered searches. We checked the Seattle 2006 hair and hairbrush entries and the September 2002 unrelated evidence-control memo in the original volume. None supplies the missing cross-reference. Index coverage, OCR, redactions, and unreleased records make absence of a search hit inconclusive. The dated FOIA acknowledgment reported by an outside requester supplies no subsequent lab finding. [Successor search results and reviewed pages](successor-search.json)

The documents support conclusions about what witnesses and offices recorded. They establish neither who deposited the seat hairs nor that the material is available for examination today. The project obtained no physical specimen or new laboratory result. The records request remains unsent. [Audit 007](../../docs/AUDIT-007.md) · [Unsent exhibit request](../../docs/hair-slide-007.md#records-request-prepared-for-review--unsent)
