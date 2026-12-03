# Audit 013 verification

The first remote check on December 3, 2026 returned **50b5c3769f4638f13bad992ee40efb52ef0c228f**, the published Audit 012. This run checks **eight whole files** totaling **180,841,869 bytes**, the paragraph content of two Department of Justice annual reports and the public OCR of two newspaper pages. The five generated files are the two FBI reading copies, the matched federal court entry, newspaper passage offsets and a manifest. [Source register](sources.json) · [Output manifest](record-run/manifest.json) · [Search and retrieval records](searches.json)

## Replay from a new directory

Use Python 3.12 with the project requirements and the pinned PDF readers. The builder checks each input and refuses to replace an existing output.

```bash
python -m pip install -r requirements.txt
python -m pip install pypdf==6.21.4 PyMuPDF==1.26.6
PYTHONPATH=src python research/audit013_casefiles.py --cache runs/case-013 --output runs/records-013
diff -r results/audit-013/record-run runs/records-013
PYTHONPATH=src python -m unittest discover -s tests -v
```

One build used the reviewed source copies. A second began with an empty download cache. All five outputs compared byte for byte. The source-register SHA-256 is `932d72977b4a4933ea0562afc5f028432b534a51dcda4d4cfbb405db0a0e21da`. All **50 project tests passed**. Additional negative checks rejected a corrupted input with the correct byte length, a wrong DOJ page title, a repeated press anchor and an existing output directory. The Audit 011 reader’s text-download helper is shared with the new builder. Its historical output replayed byte for byte after the change. [Audit 013 builder](../../research/audit013_casefiles.py) · [Audit 011 verification](../audit-011/VALIDATION.md)

## Page and record checks

| Reading copy | Extract page | Original PDF page and check |
| --- | ---: | --- |
| Laboratory | 1 | FBI Part 25 p. 46. K3, K4, K5, 10/5/1 sheets, the K3 serial and attribution of Q2, Q3 and Q11. |
| Laboratory | 2 | Part 25 p. 47. April 12 request, April 19 telephone communication, comparison with NORJAK and copy to Seattle. |
| Laboratory | 3–4 | Part 110 pp. 474–475. Another copy of the same transmittal and examination, filed in the opposite order. |
| Case review | 1–2 | Part 48 pp. 22–23. January 26, 1986 routing, reference to June 27, 1973, and the retired case agent’s opinion. |
| Case review | 3–4 | Part 50 pp. 140–141. February 13, 1990 Seattle report, suspect 386, source of the recovered money and the reported negative print comparison. The preceding page also discusses a different suspect. |

The builder compared grayscale renderings of all eight extracted pages with their source pages at 144 dpi. A second check rendered each extract and original with Poppler at 96 dpi using `pdftoppm -gray -r 96 -f PAGE -l PAGE FILE.pdf`. All eight PGM streams matched byte for byte, pair by pair. The serial **6LEV-121748** was read on enlarged images of Part 25 p. 46 and Part 110 p. 475. The two FBI copies have different filing marks. The file history supports one examination. The newspaper’s garbled serial digits were never used to name the machine. [Laboratory pages](record-run/laboratory.pdf) · [Case-review pages](record-run/case-review.pdf)

- **Civil docket.** The builder reads the literal title and docket in both DOJ annual reports, converts the two letter Os in the sequence to numeric zeros for lookup and matches the Utah docket and caption in the FJC file. It scanned **2,820,279 data rows**. A separate check opened the zip member as raw lines, read line **2,797,482** with the header counted as line one, and verified each included field against the published row. The FJC supplies dates and the numeric case key. The DOJ supplies the full plaintiff name and the stated dismissal. [Reproduced row and DOJ entries](record-run/rhodes.json)
- **DOJ website variation.** An initial replay that locked the entire 1987 HTML page failed. Two responses had identical lengths and different hashes. Comparing them localized the change to an injected script outside the report paragraphs. The final reader checks the title and locks **all nonempty paragraphs**, including their order and text boundaries, for both years. It reproduced the same paragraph hashes from the observed raw responses and fresh downloads. Both original 1987 wrapper hashes and the exact normalization appear in the source register. [Annual report locks](sources.json)
- **Press.** A separate Python standard-library HTML parser reproduced the normalized full pages of **18,192** and **20,373** UTF-8 bytes and checked all four passage offsets. The April 11 text matched its Audit 011 lock. The June 28 text matched its Audit 012 lock. The Springville passage contains broken words. The report paraphrases its limited claim. The dated original BYU scans, the August 24 FBI cover and the paragraph on Part 27 p. 311 were also checked. June 27 fell on Tuesday in 1972. April 10 fell on Monday. [Press offsets](record-run/press-locators.json) · [BYU April 10 scan](https://archive.org/download/dailyuniverse23305asso/dailyuniverse23305asso.pdf#page=2)
- **Discovery and limits.** The discovery register records 39 index or catalog requests, 15 student-newspaper issue texts, the newspaper image attempts and the county archival descriptions. The exact headquarters file number returned five page hits grouped in four records in the third-party Cooper index. Requiring that number together with “parachute” returned zero. The National Archives result for the number was an image filename from a **1908–1922** series. The county’s described sheriff property-report series starts in 1978. None of those searches inventories unindexed records. No original 1972 parachute tag, signed Utah-to-modern transfer or original June 1973 communication was recovered. [Search record and catalog results](searches.json) · [Federal file and exhibit locators](../../docs/AUDIT-013.md)
