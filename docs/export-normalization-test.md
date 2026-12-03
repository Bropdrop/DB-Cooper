# Audit 003: testing a simple export transformation

## Result

**All 50 testable S1/S2 record pairs fail a common-scalar explanation**, even when every relevant S2 value may move by ±0.005 source units and every S1 value by ±10⁻¹⁰. Eleven records have fewer than two positive S1 elements represented in S2 and are **untestable by this ratio test**.

The permitted change of ±0.005 is ten times a ±0.0005 rounding allowance. These are explicit sensitivity assumptions; they do not establish the export's actual rounding procedure or measurement uncertainty. This test concerns the released numbers, not the accuracy of the physical measurements.

## Question and scope

Could S1 be obtained from the matching S2 row by dropping or adding element columns and multiplying all retained values by a single normalization factor? Such a transformation preserves ratios between retained elements. The factor is allowed to differ for every particle.

The test uses only elements with a positive S1 entry that have corresponding S2 columns. Other elements are discarded for this comparison. Thus it gives the proposed transformation substantial freedom: missing Hg/Pd columns and differing normalization totals cannot themselves cause rejection. S2 zero entries are allowed the same nonnegative uncertainty interval as any other value.

Inputs come from the preserved Audit 002 [selected-record extract](../results/audit-002/run/selected61.json), whose bytes are checked against its [completion manifest](../results/audit-002/run/manifest.json). Matching particle identifiers remains an assumption about correspondence; it is not independent proof of the same specimen or acquisition.

## Interval test

For a retained element, let `x` be its S2 value and `y` its S1 value. Allow an S2 perturbation `ε` and S1 perturbation `η = 10⁻¹⁰`. A positive common multiplier `c` can work only if every element permits the same multiplier:

\[
\frac{\max(0,y-\eta)}{x+\varepsilon}
\le c \le
\frac{y+\eta}{\max(0,x-\varepsilon)}.
\]

A zero lower denominator gives no finite upper bound. Intersect these intervals over the retained elements. An empty intersection rejects the proposed transformation at that allowance. The implementation uses exact rational arithmetic for the JSON decimal values, so endpoint decisions do not depend on floating-point rounding.

| S2 allowance per value | Incompatible | Compatible | Untestable |
| --- | ---: | ---: | ---: |
| ±0.0005 | 50 | 0 | 11 |
| ±0.005 | 50 | 0 | 11 |

An additional policy keeps exported S2 zeros strictly zero; it produces the same 50/0/11 result at both allowances. The complete output records all four policy combinations.

For an additional exact-S1 diagnostic, write the inverse multiplier as `t = 1/c`. The smallest uniform perturbation of S2 that can make the retained vectors proportional is

\[
\delta_* = \max_{i<j}
\frac{|x_i y_j-x_j y_i|}{y_i+y_j}.
\]

This follows by requiring the intervals `[(xᵢ−δ)/yᵢ, (xᵢ+δ)/yᵢ]` to intersect. Every pair must overlap; for intervals on a line, pairwise overlap is sufficient for a common intersection. All selected `yᵢ` are positive, and every one of these 50 pairs has at least one positive S2 value.

The smallest `δ*` among the 50 testable pairs is approximately **0.00547072579871**, for particle **64003**, witnessed by sulfur and barium. The largest is approximately **7.78857167667**, for particle **62825**, witnessed by magnesium and calcium. These bounds use the exact S1 values; the separate interval tests above include the stated S1 allowance.

Root independently reproduced the 50/0/11 counts and both extreme witnesses using a second rational-arithmetic calculation.

## Additional checks across all 61 S1 rows

The entire selected table, including labels other than Hg–Ag, contains **zero positive Cu entries and zero positive Pb entries**. Therefore neither the paper's described Hg–Ag/Sn/Cu example nor its U/Si/Al/Pb composition appears as an all-positive elemental combination in this released table. This is a statement about the export, not an assertion that Cu or Pb was physically absent.

The two U-positive entries are IDs 36642 and 87508; both have Al = Pb = 0. The only jointly W/Co-positive entry is ID 147490, whose reported values include W ≈ 91.4204 and Co ≈ 5.3611. These do not directly reproduce the paper's rounded final descriptions. Different acquisitions, fitting, corrections or reporting stages could explain the difference; their mapping is not supplied by this test. See the [source paper, sections 4.1.4–4.1.6](https://doi.org/10.1111/1556-4029.70372).

## What this changes

Simple column selection and a common normalization factor are insufficient explanations under the tested allowances. Reproducing the selected table requires additional information about element-specific processing, measurements or table lineage.

This result does not identify which processing step occurred, prove a laboratory error, establish a change in physical composition, or authenticate a cross-year particle match. It makes the provenance request more precise: obtain the original spectra, standards, fit settings and acquisition-to-table mapping.
