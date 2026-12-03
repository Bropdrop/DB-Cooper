# D. B. Cooper tie: reproducible evidence research

An independent investigation of the published particle data from D. B. Cooper's tie. The project preserves source evidence, reproduces table-level findings, and develops tests that can distinguish competing material explanations.

**Current milestone: Audit 003 — recovered legacy records and an export-transformation test.**

## What we have established

- Audited **179,977 full-export records** and **61 selected-particle records** from the official supplementary workbooks; traced the nine S1 rows labelled Hg–Ag to their S2 identifier matches.
- Recovered four public mirror workbooks from the earlier release and counted **105,318 observed particle rows across 19 sheets** in the two summary workbooks. The two derivative workbooks were inventoried separately.
- Located **four legacy records** with both Hg and Ag among their first four exported elements, including **675F / particle 4160 / worksheet row 3418**. These are table criteria, not independently confirmed detections or matches to the 2024 identifiers.
- Tested whether the later S1/S2 differences can be explained by selecting columns and multiplying each row by one common factor. **All 50 testable pairs fail** under the specified allowances; 11 pairs are untestable.
- Preserved Audit 001 and Audit 002 unchanged, added completed-run manifests and passed **31 focused tests**.

The older files add concrete retrieval targets, but their provenance has a limit: **they are public mirror copies whose identity with original-host bytes has not been authenticated**. Element coverage also varies. Only three legacy sheets have an Hg column and only three have a Pd column; missing columns cannot support negative findings across the tie. The article calls the rescanned stub `675`, while the legacy sheet is `675F`; that apparent correspondence still needs a sample crosswalk.

The export test excludes a specific simple numerical explanation. It does not establish a laboratory error or a change in the physical particles. Refitting, remeasurement, element-specific corrections and identifier mapping remain unresolved. Across all 61 S1 rows, Cu and Pb are numerically zero, so a mapping to the paper's final material descriptions is still needed.

See [Audit 003](docs/AUDIT-003.md), the [exact transformation test](docs/export-normalization-test.md) and the [historical dental-material test](docs/dental-source-test.md). The [spectral protocol](docs/spectral-identifiability.md) remains the next measurement test: obtain full spectra, calibrated response, references and acquisition mappings. No new spectrum fit or laboratory measurement has been performed here. **Cooper's identity remains unresolved.**

## Repository map

| Path | Purpose |
| --- | --- |
| [`archives/audit-001/`](archives/audit-001/) | Preserved first report, scripts, outputs and original metadata |
| [`source_lock.json`](source_lock.json) | Exact source URLs, byte lengths, hashes and workbook schema |
| [`src/cooper_tie/`](src/cooper_tie/) | Current acquisition, verification and analysis pipeline |
| [`tests/`](tests/) | Focused tests for provenance and validation failures |
| [`results/audit-002/run/`](results/audit-002/run/) | Completed run, nine-record extract and execution manifest |
| [`results/audit-002/VALIDATION.md`](results/audit-002/VALIDATION.md) | Full-data replay, 14 passing tests and verification limits |
| [`docs/AUDIT-002.md`](docs/AUDIT-002.md) | Findings and the reason for the next test |
| [`data/legacy/`](data/legacy/) | Mirror provenance, source hashes and per-sheet schema lock |
| [`research/`](research/) | Audit 003 legacy parser and exact arithmetic test |
| [`results/audit-003/`](results/audit-003/) | Completed legacy and normalization runs, plus validation record |
| [`docs/AUDIT-003.md`](docs/AUDIT-003.md) | New records, findings, recovery scope and limitations |
| [`docs/RESEARCH-LOG.md`](docs/RESEARCH-LOG.md) | Completed work and next evidence milestone |

## Reproduce the analysis

The reference runs use **Python 3.12 on Linux**. The Audit 002 pipeline supports atomic publication on Linux and Windows; the Audit 003 legacy script currently requires Linux. The commands below use a POSIX shell. Install the pinned dependencies from the repository root:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

Retrieve the locked source snapshot from the official public NLM distribution service, then run the checks and analysis:

```bash
PYTHONPATH=src python -m cooper_tie acquire --sources data
PYTHONPATH=src python -m cooper_tie verify --sources data
PYTHONPATH=src python -m cooper_tie run --sources data --output runs/my-audit
```

Acquisition retrieves approximately 120 MB. Existing source files are reused only when they match the lock. A changed upstream release fails verification and requires explicit review; the program does not silently update the lock. Raw workbooks stay local and are excluded from Git.

Choose a **new output directory** for each run. A completed run contains a final manifest with input, code and output hashes. An incomplete or failed run must not be treated as a completed result. The current pipeline parses S2 and joins S1 in the same process; it does not consume Audit 001's old numeric cache.

### Audit 003: recovered legacy data

Download the four linked files into a fresh local directory, for example `runs/legacy-sources`, preserving these filenames:

- [`ma-16-550-summary01.xlsx`](https://norjak.org/wp-content/uploads/2023/07/ma-16-550-summary01.xlsx)
- [`ma-16-550-summary02.xlsx`](https://norjak.org/wp-content/uploads/2023/07/ma-16-550-summary02.xlsx)
- [`mccrone500-series.xlsx`](https://norjak.org/wp-content/uploads/2023/07/mccrone500-series.xlsx)
- [`mccrone-600-series.xlsx`](https://norjak.org/wp-content/uploads/2023/07/mccrone-600-series.xlsx)

Together they contain approximately 102 MB. The script requires all four, verifies their hashes before opening the workbook archives, analyzes the two summary workbooks, and inventories the two derivatives:

```bash
python research/audit003_legacy.py \
  --sources runs/legacy-sources \
  --output runs/legacy-replay
```

Use a fresh output path. A changed mirror fails verification and needs a provenance review; do not update the lock solely to make the run pass. See [`data/legacy/README.md`](data/legacy/README.md) for the mirror-authentication limit.

### Audit 003: common-scalar test

This calculation uses the committed Audit 002 selected-record extract and checks its manifest before parsing. It does not require another large download:

```bash
PYTHONPATH=src python research/audit003_normalization.py \
  --input-run results/audit-002/run \
  --output runs/normalization-replay
```

The four sensitivity policies, exact rational witnesses and per-record outcomes are preserved in the completed output. The stated numerical allowances are test assumptions, not estimates of measurement uncertainty.

### Focused tests

Run the tests without downloading the large source datasets:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Interpretation rules

S1's nonoxygen values are normalized percent k-ratios; oxygen is separate. Do not reinterpret them as corrected mass percentages, atomic percentages or phase formulas. S2 retains its original numeric scale, and its missing unit header is an unresolved metadata question.

S1/S2 joins use particle identifiers. Matching an identifier does not authenticate identical acquisition conditions, specimen history or processing. S2 has no Hg or Pd column; a missing column is not evidence that the element was absent. A positive exported value is not automatically a statistically confirmed detection, and an exported zero is not a measured detection limit.

The published subset is selected for interest, so it is not a random sample suitable for estimating background frequencies. Chemical resemblance alone cannot establish an employer, occupation, location or individual.

## Sources and attribution

Primary data: Thomas G. Kaye and Kent L. Rhodes, *Automated particle analysis of D.B. Cooper's tie*, Journal of Forensic Sciences (2026), DOI [10.1111/1556-4029.70372](https://doi.org/10.1111/1556-4029.70372). [Official article and supplements](https://pmc.ncbi.nlm.nih.gov/articles/PMC13534876/).

The article/data distribution identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived extracts retain attribution to those authors; the new analysis, annotations and formatting are this project's changes. Distribution: [NIH NLM NCBI PubMed Central Article Datasets on AWS](https://registry.opendata.aws/ncbi-pmc/). The legacy mirror copies have separate provenance and no verified license statement in this recovery; the article's license is not applied to them. See [`data/README.md`](data/README.md), [`data/legacy/README.md`](data/legacy/README.md) and the document-specific source lists.

This project is independent of the original investigators and the FBI. Repository contents do not imply their endorsement. No findings have been submitted to them.
