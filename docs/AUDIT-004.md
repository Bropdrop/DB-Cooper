# Audit 004: a supported candidate link between legacy 4160 and later 169932

**Completed 2 December 2026, America/Halifax.** Machine timestamps use UTC.

## Result

**A geometric model fitted without the target particles projects legacy `675F/4160` closest to later S2 record `169932`, whose S1 row is labelled Hg–Ag.** Among all four later records inside the fixed search neighborhood, 169932 is also the only one with positive exported silver and sulfur. These are complementary numerical observations supporting a candidate correspondence. The original images, spectra and acquisition mapping are still needed to authenticate the individual particle.

This is a stronger lead than the shared stub number alone. The two coordinate clouds show an overlap signal on legacy particles withheld from model fitting, and their matched particle areas agree much better than shuffled comparisons. The target's position was queried only after that model and its controls were fixed; chemical labels did not select the transform or remove competing neighbors.

Separately, **all four legacy mirror workbooks now match downloaded archived copies of the original investigator-hosted files byte for byte**. This corroborates the public-file provenance of Audit 003's inputs. Historical locks and reports remain unchanged so their original assessment is preserved.

![Geometric holdout comparison and the complete fixed target neighborhood](../results/audit-004/figures/registration-and-target.svg)

The left panel summarizes locally overlapping displacement comparisons; the right includes every target neighbor within 0.040 source coordinate units. Neither the whiskers nor the search circle represents a confidence interval. [Figure data and rendering manifest](../results/audit-004/figures/manifest.json).

## 1. Archived original-host delivery corroborates the mirror bytes

The public archive's advertised playback links supplied four XLSX payloads captured on **27 January 2026**. Their byte counts and SHA-256 digests equal the Audit 003 source pins: **102,093,747 bytes in total**. An independent hash calculation reproduced all four matches.

| File | Bytes | Archived payload versus Audit 003 |
| --- | ---: | --- |
| `ma-16-550-summary01.xlsx` | 6,339,193 | Exact match |
| `ma-16-550-summary02.xlsx` | 42,860,164 | Exact match |
| `mccrone500-series.xlsx` | 6,812,430 | Exact match |
| `mccrone-600-series.xlsx` | 46,081,960 | Exact match |

The archive index also supplies successful records dated **13 July 2022**, with digest strings matching base32-encoded SHA-1 values computed from the files. That earlier evidence is an index comparison: the 2022 payloads were not separately downloaded. The direct SHA-256 comparisons concern the 2026 captures.

See [recovery details and exact archive links](recovery-004.md) and the [machine-readable evidence log](../research/source-recovery-004.json). The appropriate conclusion is **corroboration against archived original-host delivery**. It does not establish laboratory custody, acquisition history, calibration or chemical identification.

## 2. The coordinate clouds can be compared, with stated assumptions

The legacy 675F sheet contains 24,581 unique coordinate pairs; S2 contains 179,977. Both clouds span roughly 11 numerical coordinate units, but their origins differ. Legacy absolute coordinates are explicitly labelled millimetres. S2 has no released units row, so the analysis treats a common numerical distance scale as a hypothesis and reports distances in **source coordinate units**.

Several field conventions differ. Legacy local pixel fields are `X_CG/Y_CG`; S2 uses `X_DAC/Y_DAC`. Field identifiers and numerical `MAG` conventions differ substantially. Particle numbers, field numbers and magnification entries are not cross-year join keys.

The source-code review provides context, not missing acquisition metadata. NIST's pinned [Zeppelin reader/writer](https://github.com/usnistgov/NeXLParticle.jl/blob/c80870cd9737f8dd91e692f867e944d5de297cb9/src/zeppelin.jl) documents absolute-coordinate conventions and associated spectrum/image paths; its [alignment implementation](https://github.com/usnistgov/NeXLParticle.jl/blob/c80870cd9737f8dd91e692f867e944d5de297cb9/src/align.jl) assumes substantial particle overlap and a common distance metric. Those conventions do not authenticate this export. Exact inspected source hashes are in [coordinate-source-004.json](../research/coordinate-source-004.json).

### Model selection did not use the target or its chemistry

The bounded search used 794 legacy fitting anchors and 1,177 S2 reference anchors, selected by the declared numerical criteria `DAVE >= 8` and `ASPECT <= 5`. A checkerboard split of legacy coordinates determined training versus withheld spatial cells. Legacy particle 4160 and **all 61 S1-selected S2 identifiers** were excluded from fitting, ordinary validation references and coverage calculations.

The algorithm compared local triangle geometry, scored 1,500 rigid hypotheses, and refined the best training candidates. It allowed rotation, translation and either orientation parity, with scale fixed at one. No affine, scale-fitting or nonlinear model was searched. The winning model had **217 unique training neighbors within 0.020 units**, with median residual 0.00906318. Its matrix and translation are preserved in [geometry.json](../results/audit-004/geometry-run/geometry.json).

All subsequent controls and the target query use that frozen transform. The tolerances are numerical sensitivity settings, not measured localization uncertainties.

### The overlap signal survives withheld-particle checks

Validation used **3,881 legacy records in the other checkerboard cells**, selected with `DAVE >= 4` and `ASPECT <= 5`, against 6,630 eligible S2 references. This is a **legacy/source-side spatial holdout**: the known S2 reference pool overlaps the S2 fitting pool.

| Check | Result |
| --- | ---: |
| Withheld legacy records with a reference within 0.020 | 1,861 / 3,881 |
| Observed rate on the same covered records used by each control | 47.47%–48.47% |
| Rate after 64 fixed local displacement controls | 12.09%–14.83% |
| Displacement controls reaching the observed rate | 0 / 64 |
| Reciprocal nearest-neighbor pairs within 0.020 | 1,513 |
| Median residual of those reciprocal pairs | 0.00868342 |
| AREA rank correlation for the pairs | 0.633985 |
| Largest AREA correlation among 199 spatial-block permutations | 0.081558 |

The displacement controls move the projected cloud by 0.10 or 0.25 units at 32 angles each. Each comparison retains the same legacy records covered at both original and displaced positions, so the advantage does not arise from moving most controls outside observed coverage. AREA did not fit the transform; its permutation controls shuffle reference morphology within local spatial blocks.

These checks support numerical overlap under the stated model. The controls are exploratory sensitivity comparisons, not a calibrated probability that a particular particle is identical. The 1,513 pairs are [reported numerical correspondences](../results/audit-004/geometry-run/holdout_pairs.json), not authenticated physical identities.

## 3. The target query predicts 169932

Applying the frozen row-vector mapping `x @ Q + t` to the legacy coordinates `(26.1059, -28.9818)` gives the predicted S2 location:

```text
(0.5178648350258825, -10.039473926980985)
```

The query searched **all 179,977 S2 records**, without selecting by chemistry. It retained every point inside the prechosen 0.040 radius, plus the ten nearest ranks. Four points lie within that radius:

| Rank | S2 ID | S2 worksheet row | Distance in source units | S1 association by ID |
| --- | ---: | ---: | ---: | --- |
| 1 | **169932** | **169935** | **0.001202302843** | **Hg–Ag, row 61** |
| 2 | 169931 | 169934 | 0.002846386557 | No S1 row |
| 3 | 169938 | 169941 | 0.022948726377 | No S1 row |
| 4 | 169939 | 169942 | 0.025067273737 | No S1 row |

The query radius was fixed at twice the validation threshold before inspecting the target. It is not a confidence interval. The small nearest distance is encouraging, but another particle is also close, and the global residuals are larger than their separation. The median of threshold-selected residuals cannot be used as a full prediction-error distribution.

An independent calculation reproduced the projection and nearest ranks. The candidate dossier then read the raw workbooks and reproduced the **complete four-point radius set**, checking source row numbers and coordinates. It did not modify the transform or candidate ordering.

### Chemical fields corroborate the nearest candidate conditionally

The legacy target's exported first four elements are Ag/Hg/S/Cl. In the later fixed neighborhood:

| S2 ID | Positive exported top-four values | Ag positive? | S positive? |
| --- | --- | --- | --- |
| **169932** | Ag 75.947; S 9.89148; Cd 7.24937; Ni 2.68070 | **Yes** | **Yes** |
| 169931 | Zn 65.5973; W 22.2543; F 3.23001; Na 2.03062 | No; available column is zero | No; available column is zero |
| 169938 | Ti 62.2185; Ba 10.1233; W 7.03800; Th 4.74910 | No; available column is zero | No; available column is zero |
| 169939 | Ca 65.5908; Sb 11.5752; Sn 6.02290; Na 3.38394 | No; available column is zero | No; available column is zero |

Only 169932 is also represented in S1, where `PSEM_CLASS` and `VERIFIED_CLASS` both say Hg–Ag. Its S1 composition includes Ag 70.05224, Hg 16.82176, S 10.39987 and Cl 1.20194 on the stated nonoxygen-normalized `%k-ratio` basis. S2 has **no Hg column**; the dossier records that field as unavailable, not zero.

This is useful corroboration because chemistry was inspected after geometry fixed the candidate set. It remains conditional on the exported assignments and the within-release ID association. It is not a spectral confirmation or a probability of identity. Full rows and column availability are in the [candidate dossier](../results/audit-004/candidate-dossier/README.md).

### Measurement disagreements remain part of the evidence

For 169932, S2 reports Sn = **0.455830538**, Cd = **7.24936879** and Ni = **2.68069946**; S1 reports zero for all three. The legacy and later Hg/Ag values also differ. The candidate correspondence does not establish which acquisition produced S1 or make these values interchangeable.

Do not silently replace the positive S2 tin entry with the S1 zero. Neither entry supplies a measured concentration upper bound. No chemical loss, material transformation or laboratory error is inferred from these differences.

## 4. Additional metadata and figure checks

The `ASPECT` name hides a convention difference: legacy values closely follow `DMAX/DPERP`, while S2 values follow `DMAX/DMIN` where DMIN is positive. All 178,097 positive-DMIN S2 rows agree with that latter ratio within 10⁻⁶; 1,880 S2 rows have DMIN = 0. Legacy agrees with its alternative ratio within 10⁻⁴ for 24,577 of 24,581 rows. The numeric cohort filters were not changed after this descriptive check, and ASPECT correlation is secondary rather than independent confirmation of an identical shape definition.

All seven official article figures and six selected historical images were inspected. None supplies a visible Hg–Ag target identifier or an authenticated 675/675F crosswalk. The public images therefore do not settle the candidate identity. The [figure inventory](figure-crosswalk-004.md) records exact file mappings, hashes and inspection scope.

The article's Figure 2 displays **2016 n = 36,268** and **2024 n = 178,791**, with equivalent circular diameter medians 2.24 and 1.06 µm. Using the geometric formula `ECD = 2*sqrt(AREA/pi)` gives the following descriptive checks of the released tables:

| Input selection | Legacy 675F count | Legacy ECD median | S2 count | S2 ECD median |
| --- | ---: | ---: | ---: | ---: |
| All positive AREA rows | 24,581 | 2.9078946330 | 179,977 | 1.0536062507 |
| ECD in (0,15] | 24,317 | 2.8780681557 | 179,447 | 1.0513324016 |

ECD inherits the area units; S2's unit metadata remains unverified. Neither of these two selections reproduces the published sample counts. The plotted inputs, filtering or export version remain unresolved; this is not proof of an incorrect figure. No arbitrary threshold was searched to force a count match.

## 5. What the new candidate enables

The next request or recovered artifact can now name a **pair**: legacy **MA-16-550-675F / 4160 / row 3418**, and later **S2 / 169932 / row 169935**, with its **S1 / row 61** composition. The adjacent later record **169931** should accompany them because it is also geometrically close.

The decisive checks are original images and spectra, documented stub/acquisition mapping, local particle-neighborhood landmarks, and the record connecting S1 compositions to specific acquisitions. These can confirm or reject the candidate correspondence and determine which differences arise from acquisition or processing. Refining the coordinate model alone would not authenticate a physical particle.

The additional public search recovered no HDZ/PXZ pair, channel spectrum or image specifically identified as 4160. The broader Citizen Sleuths archive query timed out and is explicitly recorded as incomplete, rather than a negative finding. No correspondence or other contact was sent.

Even confirmation of this particle pair would establish a link between measurements. It would not by itself identify a dental material, employer, occupation or Cooper.

## Verification and reproduction

**40 tests passed.** A fresh extraction through the final code reproduced every numeric array and its archive hash. Re-running registration from that fresh extraction reproduced `geometry.json` and `holdout_pairs.json` **byte for byte**. A separate raw-source dossier reproduced the target neighborhood and its compositions. The figure was rendered from the verified result and visually inspected.

See the [validation record](../results/audit-004/VALIDATION.md), [geometry manifest](../results/audit-004/geometry-run/manifest.json), [dossier manifest](../results/audit-004/candidate-dossier/manifest.json), and [reproduction commands](../README.md#reproduce-the-analysis). Earlier source locks, analytical code and completed results remain preserved.
