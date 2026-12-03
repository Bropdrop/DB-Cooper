# Audit 003 validation record

Validation completed **2 December 2026, America/Halifax**. Machine timestamps use UTC. Reference environment: Python 3.12.16 on Linux; NumPy 2.3.5, lxml 6.1.1, openpyxl 3.1.5 and et-xmlfile 2.0.0.

## Completed legacy run

```bash
python research/audit003_legacy.py \
  --sources runs/recovery-003 \
  --output results/audit-003/legacy-run
```

The source directory contains the four exact public mirror downloads listed in `data/legacy/source_lock.json`. The successful full pass took approximately 45.15 seconds. It parsed the two summary workbooks and inventoried the two derivatives, observing 105,318 particle rows on 19 sheets. It did not execute formula summaries, join across years or use a prior numerical cache.

Source bytes were checked before any workbook parsing and again after analysis. Headers, unit rows, declared type rows, sheet membership and HDZ basenames were checked against the lock. An initial pass stopped on legitimate blank unused element-symbol slots; the parser was corrected to preserve and report them, and a focused regression case was added. That failed pass did not publish a completed result directory.

The completed [manifest](legacy-run/manifest.json) has SHA-256:

```text
269d8811e9577d13d94b32e031b2dd09525125373fa11877e4be95afa90c7b91
```

All three output sizes/hashes, both analysis/test code hashes, all four raw source hashes and the source-lock hash were independently rechecked after publication. Only source basenames, not original workstation paths, are published.

### Independent raw-workbook verification

A second implementation used openpyxl directly, without importing or rerunning the legacy parser. It counted populated observation rows with particle IDs, starting at row 6, on all three sheets with Hg columns:

| Worksheet | Observed rows | Source row range | Hg/Ag both-positive rows |
| --- | ---: | --- | ---: |
| 670F | 4,403 | 6–4,408 | 1 |
| 674F | 17,042 | 6–17,047 | 2 |
| 675F | 24,581 | 6–24,586 | 1 |

These four matches were exactly the published top-four extract. Every source field, particle ID, worksheet row, positivity flag and paired numerical Hg/Ag value matched. The Sn/Cu/Pb columns exist and contain numerical zeros for all four rows; their unit rows say `%(k)`. There were no nonempty observation rows missing particle IDs. The independent recount covered these three sheets; it did not independently recount all 19.

## Completed normalization run

```bash
PYTHONPATH=src python research/audit003_normalization.py \
  --input-run results/audit-002/run \
  --output results/audit-003/normalization-run
```

Before parsing, the script verified the selected-record extract against the preserved Audit 002 manifest. It required all 61 unique IDs and used exact rational arithmetic from the verified JSON decimal tokens. Four policies combined S2 allowances of ±0.0005 or ±0.005 with strict-zero or nonnegative clipped-zero treatment; each also allowed S1 ±10⁻¹⁰. Every policy returned **50 incompatible, zero compatible, 11 untestable**.

A separate rational-arithmetic calculation independently reproduced these counts, the smallest exact-S1 perturbation witness (64003, Ba/S, ≈0.00547072579871) and the largest (62825, Ca/Mg, ≈7.78857167667). Direct inspection of the locked S1 workbook also confirmed that Cu and Pb are zero across all 61 rows.

The [normalization result](normalization-run/normalization.json) has SHA-256:

```text
9fc36e83aaa35ed69e74a2eb89331163f2480df015b2eef1a67700a27074f0b5
```

Its output size/hash, four recorded code hashes, selected61 input, Audit 002 manifest and parent source-lock identity were independently rechecked. The stated allowances test a numerical model; they are not estimated measurement uncertainties.

## Focused tests and preservation

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

**31 tests passed:** 14 preserved pipeline tests, 10 legacy-parser tests and seven normalization tests. New cases cover changed bytes before parsing, schema/unit/type changes, metadata rows, derivative exclusion, invalid and duplicate identifiers, unavailable columns, missing cells, blank symbol slots, proportional/incompatible vectors, endpoint equality and zero-policy differences.

An independent implementation review found no blocking defect for the pinned inputs. All three Audit 002 outputs, eight recorded code/requirements/lock entries and three raw source files still match its completion manifest. All ten Audit 001 archived files match their archive manifest and their original working-directory counterparts.

## Scope and limits

Both new runs publish into fresh directories and refuse replacement of completed results. The legacy script's atomic publication currently requires Linux; portability outside the exercised environment is not established by this run. Tests use constructed fixtures to check behavior, while the full run and independent workbook reads check the actual pinned snapshot.

This verification establishes reproducibility of the exported values and calculations. It does not authenticate original-host mirror identity, acquisition correspondence, chemical detections, material sources or a suspect. No raw-spectrum fit, reference-fragment experiment or laboratory measurement was performed.
