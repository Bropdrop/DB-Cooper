# Audit 002 validation record

Validation performed **2 December 2026, America/Halifax**. Machine timestamps in the run manifest are UTC.

## Completed full-data replay

```bash
PYTHONPATH=src python -m cooper_tie run --sources ../cooper_tie_audit/sources --output results/audit-002/run
```

The command completed successfully under Python 3.12.16 on Linux, using NumPy 2.3.5, lxml 6.1.1, openpyxl 3.1.5 and et-xmlfile 2.0.0. The source directory above is the original Audit 001 download directory. A fresh checkout can acquire the same locked files with the commands in the root README.

| Result | Verified value |
| --- | ---: |
| Full S2 records parsed | 179,977 |
| Selected S1 records parsed | 61 |
| Selected identifiers joined to S2 | 61 |
| S1 records labelled Hg–Ag | 9 |
| S2 top-four values and element identities | All records passed |
| Old standalone numeric cache consumed | No |

The completed manifest is [`run/manifest.json`](run/manifest.json), SHA-256:

```text
b669e92a6633d9c5dfbdbb2d61026759cbf2ad2375086b59b2fd0c6dd9ad9bdf
```

After completion, all three result-file hashes and all eight recorded code/lock hashes matched their manifest entries. Fourteen directly comparable summary fields in S2 and fourteen in S1 matched Audit 001 exactly. This includes the source-row ranges, identifier checks, class counts, selected counts and shared-value discrepancy count. Audit 001's ten preserved files also matched their archive manifest.

The new nine-record extract was checked against the stated findings: every selected Hg–Ag row has Cu = 0; only 2112 has Sn > 0; the other eight have S > 0 and Cl > 0. Absent Hg/Pd fields in S2 are `null`, not numerical zero.

## Focused validation tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

**14 tests passed.** The failure cases cover altered source bytes before parsing, refusing to replace altered source files, changed headers, duplicate/fractional identifiers, nonfinite values, inconsistent top-four entries, prohibited URLs/redirects, nonfinite JSON and existing output directories. Publication tests also exercise successful completion and refusal to replace either empty or populated destinations.

A live acquisition check downloaded the small locked NLM metadata object and verified both already acquired workbooks. It exercised the new downloader and verified-reuse paths. The 120 MB workbook was not redundantly downloaded during this check; its original retrieval and verified byte identity are preserved in Audit 001.

An additional read-only implementation review found no blocking defect for this pinned snapshot. Windows publication support is implemented but was not exercised in this Linux validation.

## Scope

These checks establish reproducibility and internal numerical consistency for the released table snapshot. They do not validate chemical identifications, authenticate acquisition provenance, supply detection limits, or reproduce the original classification rules. The spectral protocol is proposed work; no raw-spectrum fit or new laboratory measurement has been performed.
