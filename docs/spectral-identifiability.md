# Spectral identifiability of the nine Hg–Ag rows

**Status: a proposed measurement test, supported by a spreadsheet audit. No channel spectra have been fitted.** The immediate question is whether the reported elements are independently identifiable in the measurements. The published composition tables cannot answer that question on their own.

## What the public rows establish

Table S1 labels nine records `Hg-Ag`: 2112, 34085, 58516, 75324, 92109, 96761, 110457, 127600 and 169932. Record 2112 has nonzero Sn and zero S/Cl entries; the other eight have nonzero S/Cl and zero Sn entries. S1 reports normalized **%k-ratio**, with oxygen separate. These values must not be converted directly to mass fractions, atomic fractions or phase stoichiometry. [1]

An ID join to S2 gives the following metadata:

| S1-selected records | S2 `COUNTS` | S2 `DAVE`, source units | S2 `LIVE_TIME` |
|---|---:|---:|---:|
| 2112 | 32,409 | 1.969568 | 0.4 |
| Other eight | 11,911–23,906 | 0.531245–0.987694 | 0.4 |

The source-stage restriction is essential: **matching IDs do not establish that S1 compositions came from the S2 acquisition.** S1's `VERIFIED_CLASS` label does not establish its numerical acquisition duration. S2 lacks Hg and Pd columns; that does not establish that its original fitting model omitted them. [1]

Consequently, apparent size and total counts are potential confounders when comparing 2112 with the other eight. Total counts are not element-specific peak counts or detection limits. A table zero is not a validated absence. This is an inference about the comparison's limitations, not a diagnosis of any original spectrum.

Local audit records: [S1 review](../archives/audit-001/analysis/s1_independent_review.json) and [S1/S2 ID join](../archives/audit-001/analysis/s1_s2_id_join_audit.json).

## Verified emission-line comparisons

These reference energies flag regions requiring joint analysis. They are **not measured peak positions in the Cooper spectra**. Separations are arithmetic differences between tabulated values, not estimated instrumental resolving power. [2, 3]

| First emission line | Energy, keV | Second emission line | Energy, keV | Separation, eV |
|---|---:|---|---:|---:|
| Au Mβ | 2.20460 | Hg Mα₁ | 2.19530 | 9.30 |
| Hg Mβ | 2.28250 | S Kα₁ | 2.30784 | 25.34 |
| Ag Lℓ | 2.63370 | Cl Kα₁ | 2.62239 | 11.31 |
| Pd Lβ₁ | 2.99022 | Ag Lα₁ | 2.98431 | 5.91 |
| Pd Lα₁ | 2.83861 | Cl Kβ₁ | 2.81560 | 23.01 |
| Au Lα₁ | 9.71330 | Hg Lα₁ | 9.98880 | 275.50 |

The Au/Hg Mβ entries are verified in Bearden's NBS compilation, Table V, printed page 18; Hg Mα₁ continues on page 19. LBL Tables 1-2 and 1-3 provide the other listed energies. These compilations share underlying reference literature and are not independent experimental confirmations. [2, 3]

Close lines are not necessarily unidentifiable. Full line families, measured detector response, calibration, background, available counts and standards determine whether competing contributions can be distinguished. An isolated peak match or separation smaller than a nominal detector width cannot settle that question.

There is direct experimental reason to test these interferences: Tobisch and colleagues reported uncertainty identifying S and Cl in their SEM/EDS measurements of Ag–Hg–Au material, and specifically discussed Cl Kα/Ag Lℓ interference. Their result applies to their samples and measurement conditions; it does not establish the outcome for these nine particles. The study is cited for analytical behavior only. [4]

## Falsifiable protocol

### 1. Establish the measurement provenance

Required inputs are the nine original channel-count spectra, same-particle confirmatory spectra if acquired, instrument calibration and response, beam energy/current, live and real times, geometry, coating history, standards, fitting element lists, background settings and the original detection/reporting rules. Preserve unprocessed counts and acquisition identifiers. Obtain the record that maps S1 values, S2 IDs and any relocated particles to particular acquisitions; reconcile the paper's five-particle discussion with S1's nine labels before pooling them. [1]

The provenance test passes only when that mapping is documented. Without it, retain separate S1 and S2 records. Differences between their exported values cannot establish chemical change, erroneous identification or a change caused by longer counting.

### 2. Test whether competing spectral models distinguish the elements

Fit the full relevant families together, with measured reference spectra and a count-appropriate likelihood. Include plausible coating, substrate and neighboring-line contributions. Compare models allowing S/Cl with otherwise equivalent models excluding them. Separately test whether Hg and Ag remain necessary when Au/Pd and other plausible interferences are included. Record model assumptions, parameter uncertainty, residuals and sensitivity to calibration/background choices.

Before inspecting the target fits, establish decision thresholds using matched positive and negative controls. A genuine additional S or Cl contribution predicts reproducible spectral information beyond the fitted metal families, at a sensitivity demonstrated by controls. An apparent-assignment explanation predicts that S/Cl-free controls can reproduce the reported assignment and that an adequate model without S/Cl explains the target spectrum. Either result can fail; both explanations can also remain indistinguishable.

Use higher-energy Hg lines as an additional constraint where excitation and counts permit. Hg Lα₁ is at 9.9888 keV, but other nearby elemental lines must still be considered. The Hg L₃ excitation threshold is 12.2839 keV; L₂ and L₁ thresholds are 14.2087 and 14.8393 keV. Thus a short 15 kV spectrum's weak or absent Hg L signal is not, by itself, an exclusion. These are excitation thresholds, distinct from emission energies. [2, 3, 5]

### 3. Separate count sensitivity from the 2112-versus-eight pattern

If adequately counted spectra become available, resample them to the relevant count levels **within matched acquisition conditions**. Apply the original and revised fitting/reporting procedures blind to particle identity. Test whether S/Cl assignments appear in negative controls as counts decrease, whether the Sn reporting contrast survives, and whether classification stability differs across particles. Retain uncertainty rather than selecting a favorable resample.

This tests count sensitivity. It does not reproduce changes in particle geometry, coating thickness, substrate contribution or excitation energy. A long 20 kV spectrum cannot simply be downsampled and called a 15 kV acquisition. Matched particle-size/reference measurements are needed to address those additional differences.

Simulation may help design the test, but measured controls are necessary. Newbury and Ritchie's DTSA-II validation found that simulated M-shell intensities in the 1–3 keV range exceeded measured values by factors of 1.4–2.2 in their study. A simulation-only M-line intensity argument therefore needs validation before it can decide this case. [6]

## Current outcome

The public rows support a reproducible target list, a provenance check and an interference-aware experimental protocol. They do not establish misfitting, independently confirm each reported element, identify a material source or implicate an occupation or person. **The next scientific result requires the channel spectra and matched controls.**

## Primary and authoritative sources

1. Kaye and Rhodes, *Journal of Forensic Sciences* (2026), DOI [10.1111/1556-4029.70372](https://doi.org/10.1111/1556-4029.70372), and its original supplementary Tables S1/S2. [PMC article and supplements](https://pmc.ncbi.nlm.nih.gov/articles/PMC13534876/). Source files audited: `JFO-71-2439-s002.xlsx` (S1), `JFO-71-2439-s001.xlsx` (S2).
2. J. A. Bearden, *X-Ray Wavelengths and X-Ray Atomic Energy Levels*, NSRDS-NBS 14 (1967). [Official NIST PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/NSRDS/nbsnsrds14.pdf). Evaluated reference compilation; Tables V and VI distinguish emission lines from absorption edges.
3. Lawrence Berkeley National Laboratory, *X-Ray Data Booklet*, [Section 1.2](https://xdb.lbl.gov/Section1/Sec_1-2.html), [Table 1-2](https://xdb.lbl.gov/Section1/Table_1-2.pdf) and [Table 1-3](https://xdb.lbl.gov/Section1/Table_1-3.pdf). Authoritative line-energy tables based in part on Bearden.
4. V. Ljubić Tobisch et al., “Elemental Mapping of Historical Daguerreotypes Using Monochromatic Micro-XRF: Imaging, Degradation, and Conservation Potential,” DOI [10.1002/xrs.70021](https://analyticalsciencejournals.onlinelibrary.wiley.com/doi/full/10.1002/xrs.70021), first published August 1, 2025; 2026 issue. Primary experimental SEM/EDS and micro-XRF study, Section 3.
5. NIST, [X-Ray Mass Attenuation Coefficients: Mercury](https://physics.nist.gov/PhysRefData/XrayMassCoef/ElemTab/z80.html). Reference table used here solely for the tabulated L-shell absorption-edge energies.
6. D. E. Newbury and N. W. M. Ritchie, “Simulating Electron-excited Energy Dispersive X-ray Spectra with the NIST DTSA-II Open-source Software Platform.” [NIST publication record and abstract](https://www.nist.gov/publications/simulating-electron-excited-energy-dispersive-x-ray-spectra-nist-dtsa-ii-open-source). Primary experimental validation of simulated versus measured spectra.
