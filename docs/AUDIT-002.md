# Audit 002: the nine mercury–silver records

Prepared **2 December 2026, America/Halifax**.

## Result

The next discriminating test is whether the reported sulfur and chlorine in eight Hg–Ag-labelled records are supported by the full spectra after accounting for mercury and silver line overlap. The spreadsheets cannot answer that question. This audit makes the test concrete by preserving the nine records, their source locations and their numerical context.

This is an independent analysis of released tables. A table label, a positive fitted value and a confirmed material phase are different claims. No material source, occupation or person has been established.

## Direct observations from the locked workbooks

The nine S1 rows labelled `Hg-Ag` have the following values. The nonoxygen numbers are **normalized percent k-ratios on the source scale**, rounded here to three decimals; they must not be treated as corrected mass percentages or atomic percentages. The machine-readable results preserve the underlying values. A displayed zero is a source export value, not a demonstrated detection limit.

| Particle ID | S1 row | Ag | Hg | S | Cl | Sn | Cu | S2 total counts |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2112 | 4 | 30.610 | 61.249 | 0 | 0 | 4.195 | 0 | 32,409 |
| 34085 | 17 | 22.189 | 48.022 | 11.940 | 8.689 | 0 | 0 | 11,911 |
| 58516 | 25 | 30.106 | 26.125 | 14.598 | 5.863 | 0 | 0 | 13,014 |
| 75324 | 32 | 30.684 | 44.366 | 11.919 | 5.921 | 0 | 0 | 13,747 |
| 92109 | 36 | 45.400 | 42.696 | 6.679 | 5.226 | 0 | 0 | 11,946 |
| 96761 | 38 | 47.653 | 20.117 | 12.861 | 4.412 | 0 | 0 | 12,488 |
| 110457 | 40 | 57.576 | 22.779 | 8.934 | 4.674 | 0 | 0 | 12,054 |
| 127600 | 46 | 64.328 | 14.118 | 10.476 | 6.477 | 0 | 0 | 12,528 |
| 169932 | 61 | 70.052 | 16.822 | 10.400 | 1.202 | 0 | 0 | 23,906 |

The last column comes from an **identifier-only join** to S2. It does not establish that S1 uses the same spectrum, counting interval or processing settings. Counts are whole-spectrum totals, not element-specific peak counts. S2 has no Hg column.

Three observations determine the next work:

1. **All nine have Cu = 0 in S1. Only 2112 has Sn > 0.** The paper's section 4.1.4 describes a tin-and-copper example among five particles. The released nine-row selection does not identify that measurement. Particle 2112 must not be silently equated with it. Later acquisition or processing could explain the difference; a particle-to-measurement crosswalk is needed.
2. **The other eight have positive S and Cl, with Sn = Cu = 0.** This describes exported numerical values. It does not yet distinguish real sulfur/chlorine chemistry, adjacent material, or an uncertain spectral fit.
3. **Particle 2112 differs in measurement context as well as composition.** Its matched S2 entry has 32,409 counts and `DAVE = 1.96956785044621`. The other eight have 11,911–23,906 counts and `DAVE = 0.531244881928974–0.987693689113779`. The diameter values retain their source units. This selected group of nine is too small and too confounded to establish a causal detection threshold.

These are new comparisons of the published data, available in [`results/audit-002/`](../results/audit-002/). The source files and exact hashes are identified by [`source_lock.json`](../source_lock.json). The paper is [Kaye and Rhodes, DOI 10.1111/1556-4029.70372](https://doi.org/10.1111/1556-4029.70372); the source data are credited to the authors under CC BY 4.0.

## Why line overlap is the immediate test

A separate experimental study of Ag/Hg-rich material reports uncertainty in S and Cl detection caused by overlapping signals. This is directly relevant to measurement design; it is not evidence of the origin of the Cooper particles. See [Tobisch et al., DOI 10.1002/xrs.70021](https://doi.org/10.1002/xrs.70021).

Reference line energies put chlorine Kα1 and silver Lℓ approximately **11 eV** apart, and sulfur Kα1 and mercury Mβ approximately **25 eV** apart. Peak proximity alone does not establish a failed identification: full line families, standards, detector response, acquisition conditions and statistical uncertainty matter. The sources, exact energies and proposed model comparison are in [`spectral-identifiability.md`](spectral-identifiability.md).

The required comparison has two possible informative outcomes. If S/Cl contributions persist with adequate uncertainty bounds across full-spectrum fits and suitable reference/blank controls, they become better supported constraints on possible materials. If their apparent contributions are explained by major-element lines or become unstable under reasonable fitting choices, those entries cannot support a source argument. Inconclusive spectra must remain inconclusive.

## Reproducibility milestone

The current pipeline verifies source byte lengths and SHA-256 hashes before parsing. It checks workbook structure, headers, finite numeric values, identifiers and top-element consistency. It joins the selected records during the same run, without trusting the old standalone cache. Output is written to a new run directory with a completion manifest; completed runs are not replaced.

The preserved Audit 001 report and scripts remain under [`archives/audit-001/`](../archives/audit-001/). Its archive manifest allows byte-level verification. Audit 002 results and execution provenance are committed separately; the original source workbooks are unchanged.

## Next evidence milestone

The public-source search has not recovered the needed spectra or the five-ID subset. NIST's open software identifies the original **HDZ header paired with the PXZ particle export** as a specific place to recover class names and unit declarations. That generic format evidence does not authenticate Cooper's missing files. See [`data-availability.md`](data-availability.md).

Obtain the original and relocated spectra, calibration/standards, images and class metadata with a stable particle crosswalk. Then run the comparison specified above. A source comparison, including any dental-material alternative, should follow that characterization. The present milestone does not identify D. B. Cooper.
