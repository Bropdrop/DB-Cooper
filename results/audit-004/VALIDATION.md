# Audit 004 validation record

Completed **2 December 2026, America/Halifax**. UTC appears in execution manifests. Reference environment: Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, lxml 6.1.1 and openpyxl 3.1.5. The figure uses Matplotlib 3.10.8.

## Archived inputs

All four archived original-host XLSX payloads were independently hashed after retrieval. Their byte counts and SHA-256 values match the frozen Audit 003 source lock. Their base32 SHA-1 values also match the returned 2022 archive-index digests. The directly downloaded payload captures are from January 2026; the 2022 evidence is an index comparison only. Exact requests and outcomes are in `research/source-recovery-004.json`.

## Geometry execution and fresh reproduction

The completed run used the verified preliminary extraction at `runs/geometry-004`:

```bash
PYTHONPATH=src python research/audit004_geometry.py run \
  --cache runs/geometry-004 \
  --output results/audit-004/geometry-run
```

Before publication, raw-file pins, source locks, array hash, selected61 exclusions, analysis code and the archive-corroboration record were rechecked. A completion manifest was written last before atomic no-replace publication.

A separate full reproduction used the final extraction CLI directly against the pinned raw workbooks:

```bash
PYTHONPATH=src python research/audit004_geometry.py extract \
  --output runs/geometry-004-final-extract
PYTHONPATH=src python research/audit004_geometry.py run \
  --cache runs/geometry-004-final-extract \
  --output runs/geometry-004-final-replay
```

All six numeric-array members were exactly equal, including field names and worksheet row numbers. The fresh and initial NPZ bytes have the same SHA-256:

```text
d8f150eb72aaec87ef9ab1abaea4cedf422e899275c294a7e271f5ed0a0f1be1
```

The fresh replay produced byte-identical analytical outputs:

| File | SHA-256 |
| --- | --- |
| `geometry.json` | `069c5b781a720244b7e99b664d626f5893c897a2289cd47e28bb2daff35f6ad1` |
| `holdout_pairs.json` | `c99e09dd9b5fc84ea928e20b8187c51ce6fe4725fb4ccda4dd8b87f61eee27ee` |

Run manifests correctly differ because they describe different extraction manifests, output paths and execution times. The published geometry completion manifest is SHA-256 `a22e498c6790b5a97a509e356ebf1830d7ad5b8fb16913124113e84c46ba1cdc`.

The frozen model returned 217 unique training neighbors, 1,513 reciprocal source-side holdout pairs, and four target candidates inside 0.040. An independent calculation from the verified arrays reproduced the target projection, all four distances and their ranks before the dossier's full raw-source check.

## Candidate dossier

```bash
python research/audit004_candidate_dossier.py \
  --geometry-run results/audit-004/geometry-run \
  --output results/audit-004/candidate-dossier
```

The dossier verified the completed geometry and source locks before reading the original workbooks. It derived the four IDs from the geometry result, independently recomputed the full radius set from raw coordinates, and checked every geometric source field. Every decoded cell in legacy record 4160 matched the Audit 003 extract. Raw S1 IDs matched the geometry exclusions, and the source-column inventory distinguishes unavailable Hg/Pd/O in S2 from numerical zeros.

All four candidates remain in geometric order. The report displays positive top-four entries with values and preserves S2's positive Sn/Cd/Ni versus S1 zeros for 169932. The final completion manifest is SHA-256 `74609ba0965730e499656e2717ac80a9d2ffcd16bee8669c3dc257af6e8f4e5f`.

An initial newly created dossier was retained unchanged in ignored `runs/candidate-dossier-004-initial/`; the final run includes the explicit unavailable-column and tin-disagreement descriptions. Earlier audits were not replaced.

## Figure and source review

The official article XML and all seven figure images match the package MD5 digests. The visual review covered those seven figures and six selected historical images; exact scope and hashes are in `research/figure-inventory-004.json`. No figure was treated as raw channel data.

The new SVG figure is drawn from the manifest-verified geometry output. Its source hash, rendering-code hash, plotted statistics, dependency versions and output hash are in `figures/manifest.json`. A PNG preview was visually inspected for labels, clipping, numerical accuracy and explicit source-unit limitations. The SVG is the committed figure; the preview is an ignored intermediate.

## Focused tests and review

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

**40 tests passed:** the previous 31 plus nine geometry tests. New cases cover row-vector transforms, reflection and fixed scale, invariant triangle descriptors, one-to-one reciprocal pairing, target exclusions, disjoint source spatial cohorts, altered arrays before parsing, invalid extracted values, preservation of completed output directories, and excluded-target/zero-coverage behavior.

The independent read-only review corrected three issues before final execution: the coverage tree now excludes all selected targets; the source-side holdout and overlapping S2 reference pool are explicit; and zero-common-coverage controls are marked unavailable. All 64 controls in the actual run have common coverage. These corrections did not change the fitted transform or target ranks.

An independent post-run hash pass verified the current outputs and recorded code/source identities. Earlier archived files, source locks, analytical code and completed Audit 002–003 results were checked against their existing manifests. Current navigation and provenance notes were updated separately.

## Interpretation boundary

This work validates reproducibility of a numerical candidate correspondence and the stated controls. It does not calibrate localization uncertainty, authenticate physical identity, establish that S1 and S2 used the same acquisition, validate elemental detections, or identify Cooper. The fixed-scale model and local controls are exploratory; no formal identity probability is assigned.
