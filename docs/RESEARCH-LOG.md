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

## Next evidence milestone

Recover the particle-to-measurement crosswalk, original and relocated spectra, and paired HDZ/PXZ metadata. Then compare full-spectrum models that include and exclude sulfur/chlorine, using detector response, standards, backgrounds, fit uncertainty, and matched reference spectra. Report an inconclusive result if the measurements do not discriminate the models.

Source comparison, including dental amalgam, follows confirmed particle characterization. A chemical resemblance alone is not a calibrated inference about an occupation, location, or person.
