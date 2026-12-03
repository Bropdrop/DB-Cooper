# Recovered legacy workbook copies

**Audit 004 update:** all four mirror payloads now match downloaded archived copies of the original investigator-hosted files in byte count and SHA-256. See [archive recovery](../../docs/recovery-004.md) and its exact evidence log. The following paragraphs and the source lock record the earlier Audit 003 recovery status; they are not silently rewritten as laboratory authentication.

Audit 003 recovered four publicly linked XLSX files from the [NORJAK tie-particle page](https://norjak.org/tieparticles/). The [original investigators' release page](https://www.citizensleuths.com/mccrone-labs-analysis-2017/) describes the corresponding McCrone workbooks; its four original-host download links returned HTTP 404 during this recovery.

**Provenance status: recovered public mirror copies.** Their hashes identify the exact downloaded bytes. No original-host copy or original-host digest was available for a byte comparison, so these hashes do not authenticate the mirrors as unchanged laboratory originals.

| Mirror filename | Bytes | Role in Audit 003 |
| --- | ---: | --- |
| `ma-16-550-summary01.xlsx` | 6,339,193 | Particle worksheets analyzed individually |
| `ma-16-550-summary02.xlsx` | 42,860,164 | Particle worksheets analyzed individually |
| `mccrone500-series.xlsx` | 6,812,430 | Retrieved and inventoried; excluded from particle counts |
| `mccrone-600-series.xlsx` | 46,081,960 | Retrieved and inventoried; excluded from particle counts |

The latter two workbooks have modified layouts and are not independent additions to the sample population. The 600-series version includes a `STUB` column and a different row order. Audit 003 does not concatenate all four workbooks or match them by row position.

The summary workbooks' particle sheets use row 3 for names, row 4 for units, row 5 for declared types and row 6 onward for observations. The two `SUMMARY` sheets contain formulas. The analysis counts observations directly; it does not execute or rely on those formula summaries.

The original investigators caution that sampling tabs introduced nickel, some summary totals need reconstruction, and particle images were not included in that release. These cautions remain attached to the recovered data. No numerical nickel correction or source attribution is performed here.

## Reproduction and interpretation

[`source_lock.json`](source_lock.json) records the exact mirror URLs, byte lengths and hashes. Raw workbooks remain outside Git. See the Audit 003 reproduction commands in the repository README.

Identifiers are local to a workbook and worksheet. Preserve `(filename, sheet, PART#, source row)` together. Neither matching particle numbers nor matching stub labels authenticate correspondence between the 2016-era exports and the 2024 scan.

Element columns vary by worksheet. An absent Hg/Pd column is recorded as absent, not filled with zero. Positive exported values and top-four labels are numerical search criteria, not independently confirmed elemental detections. Unit declarations and class labels are observations about these mirror exports; they do not retroactively establish the missing metadata of the 2024 files.

The 2026 article's license is recorded with its own sources. These legacy copies have separate provenance; the public release and mirror descriptions do not supply a verified license statement for them. This repository distributes the audit code, attribution and derived findings, with links to the publicly available files.
