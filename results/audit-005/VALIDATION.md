# Audit 005 verification

**3 December 2026 UTC.** The fresh replay reproduced both analytical JSON files byte for byte. A separate implementation reproduced the training pairs, all five target projections, forward and reverse candidate ranks and the landmark comparisons. All **47 focused tests** passed.

## Checkpoint and model choices

The starting remote `main` and clean checkout both resolved to `f7f0403f807ea00ea5d6765749cd849a613723a7`. The [advance protocol](https://github.com/Bropdrop/DB-Cooper/blob/688c8a31546e10e36e03cb780e5f1030663ceee0/docs/protocol-005.md) was committed and pushed before any new real-data rank or score. Its SHA-256 is `32ee7379bd6484cee983abcee64ce345143ed9bb27ff9c3bb2028650ef6ce9de`. Audit 004's candidate and composition were already public. The new similarity, affine, local translations and conditional landmark placements are exploratory adaptations to the known problem. All declared models, both landmark tolerances and every displacement were retained. There was no post-result change to the protocol, fit, exclusions, cutoffs or score.

## Acquisition and execution

Reference environment for this run was Linux, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, lxml 6.1.1 and openpyxl 3.1.5. The optional figure used Matplotlib 3.10.8. We used the repository's `acquire` and `verify` commands for the official sources, downloaded the four legacy mirrors from the locked URLs and checked their sizes and SHA-256. Each fresh extraction read the raw legacy Summary02 and official S2 workbooks. Both extracted 24,581 legacy and 179,977 S2 rows. The first extraction manifest is preserved. [Source retrievals](recovery/sources.json) · [Extraction manifest](recovery/extraction-manifest.json) · [Acquisition instructions](../../README.md#reproduce-the-analysis)

From the repository root with its pinned dependencies active, these were the analytical steps. Use fresh paths for a new run.

```sh
PYTHONPATH=src python research/audit004_geometry.py extract \
  --legacy-sources runs/legacy-sources --s2-sources data \
  --output runs/geometry-005-inputs
PYTHONPATH=src python research/audit005_neighborhood.py \
  --cache runs/geometry-005-inputs --output results/audit-005/neighborhood-run
python research/check_audit005.py --cache runs/geometry-005-inputs
```

The completed Audit 005 run checks the frozen parent manifest, geometry, source locks, raw files, published NPZ digest and selected61 input. It records code and input hashes, writes its own completion manifest last and publishes to a fresh directory. Replaying the extraction into `runs/geometry-005-fresh` and the new computation into `runs/neighborhood-005-replay` yielded identical analytical files. Manifests include run-specific timestamps and execution paths. We also replayed the full Audit 004 registration from the new inputs. Its two analytical files matched the published Audit 004 bytes.

| Artifact | SHA-256 |
| --- | --- |
| Numeric NPZ from each fresh extraction | `d8f150eb72aaec87ef9ab1abaea4cedf422e899275c294a7e271f5ed0a0f1be1` |
| Fresh replay of Audit 004 geometry | `069c5b781a720244b7e99b664d626f5893c897a2289cd47e28bb2daff35f6ad1` |
| Fresh replay of Audit 004 holdout pairs | `c99e09dd9b5fc84ea928e20b8187c51ce6fe4725fb4ccda4dd8b87f61eee27ee` |
| [Audit 005 sensitivity and ranks](neighborhood-run/sensitivity.json) | `0f22367d12d013ad5252c414903bbd655eb3c7ad6bfcacec62ddcdae1468a932` |
| [Audit 005 local landmarks](neighborhood-run/landmarks.json) | `e1529798c7bd551fbe2ae8e2f6525ca217f3107d776dcafad526296ec8a76d29` |
| [Audit 005 completed run manifest](neighborhood-run/manifest.json) | `2b5c7f56e544306a8d125614d5171ab9e211cb511078c90515493b830ac94a5a` |
| [Figure from the verified run](figures/candidate-sensitivity.svg) | `835deb90924493a172e33d9448b86ccf7057ee3353519e03075618e6f3e736c0` |

The checker uses exhaustive pairwise Euclidean distances for anchor selection and the local challenge, complex regression for the similarity fit, a homogeneous least-squares affine fit and linear solves for the inverses. It imports no project registration code. Its tolerances allow floating-point rounding in the alternative formulas. It checked all 217 global pair rows, the local training-pair count, the 21 and 62 local anchor row pairs used at 4160, each forward radius set and all four original ranks per model, both nearest reverse rows per candidate, and both landmark pair counts and the retained rows. The ordinary holdout and displacement controls were verified through full byte replay and focused regression tests. [Independent checker](../../research/check_audit005.py)

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
python research/plot_audit005.py --input-run results/audit-005/neighborhood-run \
  --output runs/check-figure-005
```

Seven new regression cases cover free scale, parity and shear, exclusion of the central disk and minimum local support, excluded competitors, affine inverse ranking on the legacy metric, deterministic exact-distance ties, paired/empty coverage and preservation of completed run paths. The SVG reproduced from the second run, and its rendered labels, rankings and plotted counts were visually checked. [Test cases](../../tests/test_neighborhood005.py) · [Figure manifest](figures/manifest.json)

## Public records and historical comparison

The exact URL-only CDX response is included. Decode each URL and apply the case-insensitive tests recorded in the source inventory. The 1,267 entries give zero target-name/raw-extension matches, zero archive-extension matches and six McCrone-related URLs. Both filtered CDX requests returned three-byte empty JSON arrays. A known-workbook control returned a 200 capture record. The earlier large-inventory HTTP 503 remains logged separately. [Response bytes](recovery/citizensleuths-cdx.json) · [Request log](recovery/sources.json)

The parachute review records UTC retrieval times, response lengths, SHA-256 hashes, original PDF page numbers, press-photo limits, search terms and unsuccessful retrievals. Referenced news and interview text was checked on the publishers' pages. Seven historical pages were visually checked against FBI-hosted scans, including the inconsistent 1971/1972 harness statements. [Source record](parachute/sources.json) · [Historical PDF, 563,666 bytes](parachute/historical-pages.pdf)

The excerpt SHA-256 is `a0123cdd06c4d7e7a67a52d83b84f6792fdaea4c336241cff4757be095d954de`. It was assembled with pypdf 6.21.4 using `PdfWriter.add_page` in the source map's order, with PDF title `D. B. Cooper parachute records, selected FBI Vault pages`. For each page, its source and excerpt have identical rectangles and SHA-256 of RGB pixels rendered by PyMuPDF 1.26.6 at 72 dpi without alpha. This check concerns the reproduced scans. The signed modern handover and return records and any laboratory report remain unavailable in the reviewed material.

The numerical validation concerns registration under specified assumptions. Physical confirmation of the tie pair still requires indexed original images and acquisition records. The separate parachute evidence does not identify the hijacker.
