# Audit 011 verification

**December 3, 2026 UTC.** The GitHub branch and Git remote both reported `6a28a76cf7904805c54cad00a72e17a96e753862` before the investigation. The [source register](sources.json) locks 12 binary files totaling **73,962,761 bytes**, plus the complete normalized public OCR for two Utah newspaper pages. It gives separate hashes and retrieval times for the original HTML responses. The [manifest](record-run/manifest.json) records the source-register hash, output hashes and renderings of the FAA pages.

## Replay

Use Python 3.12 with the repository requirements and the PDF dependencies used for Audit 009. Choose a new output directory.

```bash
python -m pip install -r requirements.txt
python -m pip install pypdf==6.21.4 PyMuPDF==1.26.6
PYTHONPATH=src python research/audit011_harness.py --cache runs/harness-011 --output runs/records-011
diff -r results/audit-011/record-run runs/records-011
PYTHONPATH=src python -m unittest discover -s tests -v
```

The original research downloads and a separate run starting with an empty cache produced identical inventory extracts, FAA reading copies and manifests. A replay of the final code also matched byte for byte. The source-register SHA-256 is `ac62d23b9696f6f96e7294e25158a441f9e268ea9b72f34653f3c220f4bcc747`. All **50** project tests passed.

## Newspaper checks

Two independent requests for each NewspaperArchive page returned different raw HTML hashes and identical normalized OCR. The replay checks the publication, date and page in the title, requires a single OCR span and verifies the whole normalized text before extracting any passage. A separate Python standard-library HTML parser reproduced all four OCR observations. Each published interval points to one occurrence in the locked text. The script rejected a wrong page title, empty response, missing or duplicate OCR span, altered cached text of the same length, ambiguous extract, missing boundary and existing output directory. A replay that encounters revised or missing OCR requires comparison with the recorded version. [Script](../../research/audit011_harness.py) · [Extracts and character offsets](record-run/press-inventory.json)

| Newspaper page | Normalized UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| *Salt Lake Tribune*, April 11, 1972, p. 17 | 18,192 | `205b91d43b9b9e2e5833386b7a4cf9375f8e5a979a7647d8e3a60b904579d8bd` |
| *Ogden Standard-Examiner*, April 10, 1972, p. 1 | 15,230 | `e9aa7bb63789be0bef18953cf6146a818ec95e80cc3b7f8f85fe71c964af6799` |

The *Deseret News* scan shows printed page **2A** on the left. Its two-column inventory brief at the lower right of that page lists a blue-and-white parachute and a black parachute harness. In the 2,500 × 1,946 image, the heading and relevant lines can be located at pixel edges **[910, 990, 1245, 1340]**. The *Times-News* UPI scan on p. 5 and the *State News* AP scan on p. 11 were also read visually. The UPI item lists a harness separately. Neither wire story examined identifies its maker. All report the April 1972 FBI search. The newspaper images and OCR provide no substitute for a signed itemized return or an exhibit label. [Deseret News scan](https://news.google.com/newspapers?id=VsdYAAAAIBAJ&sjid=9H0DAAAAIBAJ&pg=544,1979782&img=1&zoom=3&w=3200) · [UPI scan](https://tfpl.sfo2.digitaloceanspaces.com/Newspapers/Times-News_TF289/PDF/1972_04_11.pdf#page=5) · [AP scan](https://archive.lib.msu.edu/DMC/state_news/1972/state_news_19720411.pdf#page=11)

## FAA and photograph checks

The FAA reading copy contains source PDF pages **1, 2 and 5**, respectively the circular’s cover, rating legend and Western Region entries. All three pages rendered identically to the original in PyMuPDF at 144 dpi and independently in Poppler at 96 dpi. The original shows certificate **4049** in the loft column for Security Parachute Co. [Reading copy](record-run/faa-loft.pdf) · [Official PDF](https://rosap.ntl.bts.gov/view/dot/70147/dot_70147_DS1.pdf#page=5)

The logbook photograph measures **1,600 × 900** and has SHA-256 `c5c2575e04b9ca46c94a85ff9c42731d602ca728bfb1735e5b999ae320c87c43`. Rows 8 and 9 can be compared in the full image. The remarks are at **[53, 690, 1483, 900]**, with “PC” written above the borrowing line. The reading of “Snyder” is a visual transcription. No handwriting authentication or serial comparison was possible. All seven gear images and the logbook photo were located in the recorded publisher pages. The file hashes, dimensions and image decoding were checked for those eight photographs and the *Deseret News* scan. The photographs and full newspaper pages can be downloaded by the replay into its local cache. [Published logbook image](https://cowboystatedaily.imgix.net/DB-Cooper-McCoy-Jump-log-11.23.24.JPG?ixlib=js-3.8.0&q=75&auto=format%2Ccompress) · [Photograph and scan register](sources.json)

## Search limits

The 2024 training claim was compared with the visible row dates, the previously locked April 19, 1972 FBI teletype and Gryder’s November 27, 2024 CNN interview. An FBI Vault search hit for parachutist log pages in Part 45 was checked against its identifying leaf on PDF p. 136. That leaf belongs to a different jumper in California and gives a 1967 period. Those sheets were excluded from the comparison. [Witness statement, p. 2](../audit-010/record-run/source-pages.pdf#page=2) · [FBI log identification page](https://vault.fbi.gov/D-B-Cooper%20/D.B.%20Cooper%20Part%2045/at_download/file#page=136) · [CNN transcript](https://transcripts.cnn.com/show/lcl/date/2024-11-27/segment/01)

The [search record](searches.json) gives page-by-page hashes for the **88** *Tribune* pages checked after the federal civil closing date. Two October 19 pages had keyword hits, involving an unrelated hijacking and a car advertisement. Earlier targeted June newspaper pages, title redirects, the Utah Digital Newspapers HTTP 418 response, Internet Archive title queries and the public FBI-file transcript searches are also recorded. The DOJ finding aids describe series organized by departmental case number. The search recovered no specific DOJ number for Patterson, court order, signed property receipt, contemporary photograph of the Utah label or legible serial shared with the modern equipment. No outside requests were sent.
