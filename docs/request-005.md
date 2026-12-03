# Draft request for the Cooper tie acquisitions

**Unsent · 3 December 2026 UTC · Prepared for Stackbleed**

**To the custodians of the 2016 McCrone and 2024 Cooper tie particle acquisitions**

**Subject — Original images and acquisition mapping for 675F/4160 and later field 1494**

I maintain an independent, public audit of the released Cooper tie workbooks. The coordinates put two later records very close to legacy 4160. One registration favors S2 169932, and a predeclared local correction favors 169931. We would like to test both against acquisition evidence. A small, indexed field export and its acquisition map would answer the first question even if releasing the full dataset is impractical. [Audit and numerical comparisons](https://github.com/Bropdrop/DB-Cooper/blob/main/docs/AUDIT-005.md)

| Release and worksheet | Particle ID / Excel row | Field locators as exported |
| --- | --- | --- |
| 2016, `ma-16-550-summary02.xlsx`, `MA-16-550-675F` | 4160 / 3418 | Source basename `675Fg.hdz`. FIELD# 19, MAGFIELD# 74, X_CG/Y_CG 1640/2278, X_ABS/Y_ABS 26.1059/−28.9818 |
| Later S2, `JFO-71-2439-s001.xlsx` | 169932 / 169935 | FIELD# 1494, MAGFIELD# 1, X_DAC/Y_DAC 28015/24700, X_ABS/Y_ABS 0.517982557/−10.038277401 |
| Same S2 field | 169931 / 169934 | X_DAC/Y_DAC 27978/24240, X_ABS/Y_ABS 0.518304994/−10.042286075 |
| Same S2 field | 169938 / 169941 and 169939 / 169942 | Other in-radius candidates, X_DAC/Y_DAC 27292/27091 and 28451/27408 respectively |
| S1, `JFO-71-2439-s002.xlsx`, `Sheet1` | 169932 / 61 | PSEM_CLASS and VERIFIED_CLASS both Hg–Ag. Please identify which acquisition supplied the numbers and each label. |

**Field images and specimen map.** Could you provide the native or lossless field frames, particle thumbnails, scale/orientation metadata, centroids and segmentation masks for these locators, including the neighboring fields? Please identify the SEM stub, mount face, acquisition name and date for each frame, any remount or coordinate recalibration, and the relationship between the legacy 675F label, the corrected article's 675 and the 465 wording retained in S1. A labelled point overlay with several independent landmarks would let us check handedness, scale, drift and whether the two later detections are physically distinct.

Three proposed landmark pairs are common to both leading placements. We give legacy ID (row) and later S2 ID (row) so that both sides can be located independently.

| Legacy 675F | Later S2 |
| --- | --- |
| 4124 (3384) | 169990 (169993) |
| 4158 (3416) | 169936 (169939) |
| 4168 (3426) | 169950 (169953) |

Two additional placements worth checking are 4126 (3386) with 166918 (166921), and 4137 (3395) with 166926 (166929). Their status is numerical. An existing operator relocation log, contradictory pairing, or indication that a particle was absent, merged, split or outside the rescan would be valuable. [Complete local offsets](https://github.com/Bropdrop/DB-Cooper/blob/main/results/audit-005/neighborhood-run/landmarks.json)

**Native records and spectra.** We seek the legacy HDZ header and associated PXZ, the corresponding later header and particle file, any sidecar image/spectrum index, field-to-stage calibration and units. For 4160, both leading later candidates and S1 row 61, please include the original channel counts and energy calibration for the survey, relocation and longer follow-up acquisitions, where available. A per-row mapping from acquisition/particle/image/spectrum IDs to each exported record would let us trace positive S2 Sn/Cd/Ni versus S1 zeros and the S1 class labels.

**Measurement interpretation.** For those spectra, please include beam energy/current, live/real time, detector and response calibration, coating/substrate, reference standards, backgrounds, fitted element lists, detection/reporting thresholds, normalization and classifier/software versions. Existing blanks and matched Ag/Hg-bearing controls would permit tests of the S/Cl assignments. Please identify the five Hg–Ag particles discussed in article §4.1.4, their acquisition IDs and selection rule relative to the nine S1 labels. If access is restricted, a redacted locator table, a citation to a deposit, or an explanation of which records survive would help. Please indicate what may be redistributed and how the data should be credited.

Stackbleed
