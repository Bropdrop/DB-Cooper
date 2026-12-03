# Audit 001 — preserved snapshot

These files preserve the first completed audit, prepared **2 December 2026 (America/Halifax)**. `archive_manifest.json` records each preserved file's byte count and SHA-256 digest. `REPORT.txt` is byte-for-byte identical to the report originally delivered.

The original scripts remain here for historical reproducibility. The current, source-locked pipeline at the repository root supersedes them for new runs. In particular, the original scripts do not enforce the captured SHA-256 digests before every analysis and trust an intermediate cache without binding it to its inputs. These workflow limitations do not change the observed Audit 001 results; Audit 002 independently rechecks the original workbooks.

The two independent review JSON files are included in addition to the seven files in the original compact ZIP. The source metadata snapshot is preserved as well. Raw workbooks and the large numeric cache are retrieved or rebuilt locally and are not committed.

The source paper and its supplementary data are by Thomas G. Kaye and Kent L. Rhodes, DOI [10.1111/1556-4029.70372](https://doi.org/10.1111/1556-4029.70372), distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the report and source manifest for attribution and retrieval details. This repository does not imply the authors' endorsement.

