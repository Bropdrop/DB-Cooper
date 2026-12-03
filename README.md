# D. B. Cooper tie: reproducible evidence research

An independent investigation of the published particle data from D. B. Cooper's tie. The project preserves source evidence, reproduces table-level findings, and develops tests that can distinguish competing material explanations.

**Current milestone: Audit 002 — the nine mercury–silver records.**

## What we have established

- Audited **179,977 full-export records** and **61 selected-particle records** from the official supplementary workbooks.
- Preserved Audit 001, including its original report, scripts, results and source manifest, with a byte-hash manifest.
- Built a source-locked workflow that rejects changed inputs and invalid identifiers, checks the actual workbook schema, and creates a fresh result directory for each run.
- Traced all **nine S1 rows labelled Hg–Ag** to exact worksheet locations and their identifier matches in S2.

The new comparison shows that **none of those nine S1 records reports copper; only particle 2112 reports tin**. The other eight report sulfur and chlorine. The paper's description of a tin-and-copper example and five Hg–Ag particles still needs a measurement crosswalk to reconcile it with the table. This is a reproducibility question, not a finding that the laboratory results are wrong.

**The next scientific test is spectral identifiability.** Some sulfur/chlorine lines are close to mercury/silver lines. Full spectra, calibrated response, reference measurements and uncertainty are needed to determine whether these elements can be distinguished in these particular particles. No such spectral fit has yet been performed here.

See [Audit 002](docs/AUDIT-002.md) for the nine-row comparison and its limits, [the spectral test](docs/spectral-identifiability.md) for primary references and the proposed experiment, and [data availability](docs/data-availability.md) for the exact missing files. **Cooper's identity remains unresolved.**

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
| [`docs/RESEARCH-LOG.md`](docs/RESEARCH-LOG.md) | Completed work and next evidence milestone |

## Reproduce the analysis

The reference run uses **Python 3.12 on Linux**. Atomic result publication currently supports Linux and Windows; the commands below use a POSIX shell. Install the pinned dependencies from the repository root:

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

Run the focused tests without downloading the large source dataset:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Interpretation rules

S1's nonoxygen values are normalized percent k-ratios; oxygen is separate. Do not reinterpret them as corrected mass percentages, atomic percentages or phase formulas. S2 retains its original numeric scale, and its missing unit header is an unresolved metadata question.

S1/S2 joins use particle identifiers. Matching an identifier does not authenticate identical acquisition conditions, specimen history or processing. S2 has no Hg or Pd column; a missing column is not evidence that the element was absent. A positive exported value is not automatically a statistically confirmed detection, and an exported zero is not a measured detection limit.

The published subset is selected for interest, so it is not a random sample suitable for estimating background frequencies. Chemical resemblance alone cannot establish an employer, occupation, location or individual.

## Sources and attribution

Primary data: Thomas G. Kaye and Kent L. Rhodes, *Automated particle analysis of D.B. Cooper's tie*, Journal of Forensic Sciences (2026), DOI [10.1111/1556-4029.70372](https://doi.org/10.1111/1556-4029.70372). [Official article and supplements](https://pmc.ncbi.nlm.nih.gov/articles/PMC13534876/).

The article/data distribution identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived extracts retain attribution to those authors; the new analysis, annotations and formatting are this project's changes. Distribution: [NIH NLM NCBI PubMed Central Article Datasets on AWS](https://registry.opendata.aws/ncbi-pmc/). See [`data/README.md`](data/README.md) and the document-specific source lists.

This project is independent of the original investigators and the FBI. Repository contents do not imply their endorsement. No findings have been submitted to them.
