# Audit 004: geometry-selected candidate dossier

The fixed geometric neighborhood is reproduced from raw source coordinates. Chemical fields below were read after the candidate list was fixed; they do not select or reorder candidates.

| Geometric rank | S2 ID | Distance, source units | Positive S2 top-four entries (export values) | Matching S1 label |
|---:|---:|---:|---|---|
| 1 | 169932 | 0.00120230284 | Ag 75.947; S 9.89148; Cd 7.24937; Ni 2.6807 | Hg-Ag |
| 2 | 169931 | 0.00284638656 | Zn 65.5973; W 22.2543; F 3.23001; Na 2.03062 | No S1 row |
| 3 | 169938 | 0.0229487264 | Ti 62.2185; Ba 10.1233; W 7.038; Th 4.7491 | No S1 row |
| 4 | 169939 | 0.0250672737 | Ca 65.5908; Sb 11.5752; Sn 6.0229; Na 3.38394 | No S1 row |

Legacy target: `ma-16-550-summary02.xlsx` / `MA-16-550-675F` / ID 4160 / Excel row 3418. Its full decoded row exactly matches the manifest-verified Audit 003 extraction.

Legacy positive top-four entries: Ag 59.4598; Hg 29.1164; S 10.9257; Cl 0.498192.

These are exported element assignments with positive numeric values, not independently confirmed detections. Zero-tied top-four placeholders, if any, are omitted from this display and retained in JSON.

## Descriptive comparison after the geometric query

- Positive exported S2 Ag: 169932.
- Positive exported S2 S: 169932.
- Positive exported S2 Cl: 169932, 169931.

The shared exported Ag/S pattern is conditional corroboration for a candidate if those element assignments are valid. It does not authenticate a physical correspondence or retroactively change the geometric neighborhood.

- ID 169932, Sn: S2 source value 0.455830538; S1 source value 0.
- ID 169932, Cd: S2 source value 7.24936879; S1 source value 0.
- ID 169932, Ni: S2 source value 2.68069946; S1 source value 0.

These same-ID numerical disagreements do not establish a common acquisition, analytical basis or true elemental absence. In particular, a positive S2 Sn entry cannot silently be replaced by an S1 zero.

## Interpretation limits

The tables provide a conditional compositional comparison. Shared exported elements can support consistency with a candidate, while similar neighboring records can preserve ambiguity. They cannot authenticate a physical match without acquisition images, spectra and registration provenance. S2 does not report Hg, Pd or O; its missing Hg field cannot confirm or exclude the Hg–Ag label in an S1 row.

The S1 association is by within-release PART# only. The acquisition that supplied its composition remains unverified. No raw-spectrum fit, material-source attribution or identity claim is made.

Full source rows, column availability, source titles and all limitations are in `dossier.json`. `manifest.json` records source, geometry, parent-result and code hashes. No workbook was modified.

## Units and reproducibility

Distances retain source coordinate units. Legacy coordinates are labelled mm; S2 coordinates have no released units row. S1 reports nonoxygen-normalized %k-ratio with oxygen separate. Legacy elemental columns are labelled %(k). S2 numerical compositions are preserved without assuming an identical analytical basis. Values above are rounded for display; JSON retains reader precision.

Run from the repository root with a completed geometry directory and a fresh output directory:

```sh
python research/audit004_candidate_dossier.py --geometry-run results/audit-004/geometry-run --output runs/candidate-dossier-reproduction
```

Use the actual geometry directory recorded in the manifest if its location differs. Default source directories are shown by `--help`.
