# Research log

## 2026-12-02 — Audit 001

Retrieved both official supplementary workbooks, checked the supplied MD5 digests, captured SHA-256 digests, and audited all 179,977 S2 records and all 61 S1 records. The selected identifiers all occur in S2, but the schemas and compositions differ. S2 lacks Hg and Pd columns. The workbook alone therefore cannot recreate population counts involving either absent field.

Delivered the report and compact replay bundle. The report and original scripts are now preserved under `archives/audit-001/`, with a byte-hash manifest.

## 2026-12-02 — Audit 002

Scope: preserve Audit 001, verify its results directly from the locked source bytes, and examine the nine S1 rows labelled Hg–Ag. Establish which next questions can be answered from tables and which require spectra or laboratory records.

The nine-record dossier records each S1 row, the corresponding S2 row, original numerical values, and S2 count/size fields. Identifier correspondence remains a join assumption; it does not authenticate the same acquisition or processing history.

New analysis prioritizes spectral identifiability. Published experimental work on another Ag/Hg-rich material documents difficulty separating sulfur/chlorine signals from mercury/silver signals. That is a reason to test the Cooper fits, not evidence that they are wrong. See `spectral-identifiability.md` for primary references and a falsifiable test.

The data search did not locate the missing raw spectra, Cooper-specific classification rules, or the author-defined five-particle subset. NIST's open Zeppelin reader identifies the original `.hdz` header as a concrete retrieval target for the class-name key. See `data-availability.md` for scope and source links.

No suspect has been identified. No communication has been sent to the researchers, law enforcement, or other third parties.

## 2026-12-02 — Audit 003

Recovered four public NORJAK mirror workbooks after the original-host links returned 404. The mirror bytes are pinned but not authenticated against original-host copies. Parsed the two summary workbooks directly: 105,318 observed particle rows across 19 sheets. The two derivative workbooks contributed inventory only. Hg columns cover three sheets/46,026 rows; Pd columns cover three sheets/13,949 rows. Missing fields remain unavailable.

Located four legacy Hg–Ag top-four matches, all also positive in both available columns: 670F/1428, 674F/5261, 674F/11052 and 675F/4160. All four export Sn = Cu = Pb = 0, all export positive S, and three export positive Cl. They are export matches, not independently confirmed detections. The 675F record is worksheet row 3418, with source basename `675Fg.hdz`. The article calls its rescanned stub `675`; a shared numeric label does not authenticate the F-suffixed specimen or cross-year particle identity.

Tested a simple transformation between all 61 later S1/S2 identifier pairs using exact arithmetic. All 50 pairs with at least two retained positive shared elements fail a row-specific common multiplier under each stated sensitivity policy; 11 pairs are untestable. Simple column selection plus normalization does not explain these released numbers under the tested allowances. All 61 S1 rows also have Cu = Pb = 0, widening the acquisition-to-description mapping question beyond the nine Hg–Ag-labelled rows.

Reviewed primary dental-material experiments, including May 1971 evidence of Sn incorporation in the silver–mercury phase. Cu absence is not a universal fragment-level exclusion. Sn requires a validated sensitivity/upper-bound test against a defined period reference; table zeros do not provide that bound.

Completed both result directories and manifests; all 31 tests passed. Independent openpyxl reads verified all three Hg-column sheets and every source field of the four extracted rows. Independent rational arithmetic reproduced the normalization findings. Audit 001 and Audit 002 remain unchanged. See `AUDIT-003.md` and `../results/audit-003/VALIDATION.md`.

No raw channel spectra, paired HDZ/PXZ files, classification rules or five-particle crosswalk were located in the bounded additional recovery search. No external correspondence was sent.

## Next evidence milestone

Authenticate the recovered mirrors and the apparent 675/675F correspondence; recover the measurement behind legacy 675F/4160/row 3418 and the later particle-to-acquisition crosswalk, original and relocated spectra, and paired HDZ/PXZ metadata. Then compare full-spectrum models that include and exclude sulfur/chlorine, using detector response, standards, backgrounds, fit uncertainty, and matched reference spectra. Report an inconclusive result if the measurements do not discriminate the models.

Source comparison, including dental amalgam, follows confirmed particle characterization. A chemical resemblance alone is not a calibrated inference about an occupation, location, or person.
