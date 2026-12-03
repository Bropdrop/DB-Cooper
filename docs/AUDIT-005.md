# Audit 005 — Can the neighbors distinguish legacy particle 4160?

**3 December 2026 UTC. The same four S2 records surround 4160 under every registration tested. The nearest record changes from 169932 to 169931 under one of the two local corrections.** Every candidate also points back to legacy 4160. The public coordinates support a neighborhood correspondence and leave the individual particle unresolved. The earlier chemical comparison still favors 169932 conditionally. [Frozen Audit 004 result](AUDIT-004.md) · [Original raw-row dossier](../results/audit-004/candidate-dossier/README.md)

![Nearest-candidate distance margin under five registrations and reciprocal landmark counts for all four candidate placements](../results/audit-005/figures/candidate-sensitivity.svg)

A positive distance difference in the left panel puts 169932 closer. In the right panel, each S2 candidate in turn is placed exactly over 4160 and only surrounding particles are scored. Both thresholds are in source coordinate units. [Figure manifest](../results/audit-005/figures/manifest.json)

## The test fixed before the new rankings

The remote head matched the supplied checkpoint. The existing result, runner-up and chemistries were known. We chose to test free scale, affine distortion and two sizes of local translation in response to that ambiguity. We committed and pushed the protocol **before** computing new target ranks, landmark scores or validation results. Every declared model and displacement is reported. All five predictions depend on the original fit. [Advance protocol, commit 688c8a3](https://github.com/Bropdrop/DB-Cooper/blob/688c8a31546e10e36e03cb780e5f1030663ceee0/docs/protocol-005.md)

The two global fits used the same 217 reciprocal large-particle pairs under the frozen transform, with DAVE ≥ 8 on both sides. The local fits used 1,473 reciprocal pairs with DAVE ≥ 4. Each query used the median coordinate residual in its surrounding annulus, with an inner radius of 0.040 and a minimum of eight anchors. All new fits used even checkerboard cells on the legacy side and the Audit 004 numerical ASPECT filter. We excluded 4160, all 61 selected S2 IDs and the other three target competitors from ordinary references, fitting, coverage and landmark scoring. Composition played no role. [Analysis code](../research/audit005_neighborhood.py) · [Run manifest](../results/audit-005/neighborhood-run/manifest.json)

## Full-cloud forward and reverse queries

Each row gives distances from the model's prediction for legacy **675F / 4160 / worksheet row 3418**. We searched all **179,977** S2 records. These four were the complete set within 0.040 each time. S2 worksheet rows in column order are 169935, 169934, 169941 and 169942.

| Registration | To 169932 | To 169931 | To 169938 | To 169939 | Nearest ID |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frozen rigid, Audit 004 | 0.001202 | 0.002846 | 0.022949 | 0.025067 | 169932 |
| Similarity | 0.000796 | 0.004814 | 0.021063 | 0.023107 | 169932 |
| Affine | 0.002051 | 0.004326 | 0.021308 | 0.024355 | 169932 |
| Local translation, radius 0.75 | 0.005250 | 0.008696 | 0.016912 | 0.020569 | 169932 |
| Local translation, radius 1.50 | 0.002631 | **0.001768** | 0.023823 | 0.026456 | **169931** |

The similarity scale was 1.00030234. The affine singular values were 1.00105980 and 0.99987099. Both retained the original positive orientation parity. At 4160 the 0.75-radius fit used 21 local anchors, producing a correction of (+0.003232, +0.005424). The 1.50-radius fit used 62, producing (+0.001185, −0.001209). That second correction crosses the boundary between the two nearest records. Their S2-to-S2 separation is **0.0040216204**. Audit 004's median reciprocal holdout residual was 0.00868342, measured on threshold-selected pairs. These distances and radii have no calibrated localization uncertainty. Legacy coordinates are labelled mm. S2 lacks a units row. [Full precision, anchors and transforms](../results/audit-005/neighborhood-run/sensitivity.json)

For each of the four S2 coordinates we inverted each transform and searched **all 24,581 legacy positions**. Legacy 4160 ranked first in all 20 reverse queries. Under each model only its forward winner was mutually first. A reverse lookup therefore supplies no unique choice among the four. For each local model the reverse calculation used the same translated patch centered on 4160. The affine reverse ranking used the legacy coordinate metric. [Reverse ranks, nearest two source rows and distances](../results/audit-005/neighborhood-run/sensitivity.json)

## Validation away from the target

The odd-cell validation cohort contained 3,881 legacy records. The S2 diameter/aspect filter and exclusions left 6,630 eligible references. The table compares each alternative with the frozen model on exactly the legacy queries it could evaluate. A query with fewer than eight local anchors was unavailable.

| Registration | Evaluable legacy queries | Hits ≤ 0.010 | Frozen on same queries | Hits ≤ 0.020 | Frozen on same queries |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frozen rigid | 3,881 | 974 | 974 | 1,861 | 1,861 |
| Similarity | 3,881 | 969 | 974 | 1,855 | 1,861 |
| Affine | 3,881 | 969 | 974 | 1,854 | 1,861 |
| Local 0.75 | 3,761 | 919 | 947 | 1,812 | 1,800 |
| Local 1.50 | 3,872 | 950 | 974 | 1,866 | 1,858 |

Both local corrections gain a few hits at 0.020 and lose hits at 0.010. Each of the five models exceeds all eight of its paired 0.10 displacement controls at 0.020. Across the 40 comparisons, observed rates span **47.28–48.58%** and displaced rates **12.07–14.41%**. Every comparison uses the same covered queries for its observed and displaced counts. This is a legacy-side holdout. The S2 validation references overlap the fitting pool, and the checkerboard was already used in Audit 004. The controls assess field alignment. They supply no probability for either leading particle. [All control counts and denominators](../results/audit-005/neighborhood-run/sensitivity.json)

## A local image-relocation test

Nine ordinary legacy landmarks met the morphology filter within the annulus (0.040, 0.25] around 4160. We placed 4160 exactly on each proposed candidate in turn, kept the Audit 004 orientation, and checked reciprocal matches for the other particles against the full eligible clouds. The center and all four candidates were excluded from the scores. A descriptive check after the run found eight of the nine landmarks in odd cells. None of the nine appeared in the anchor list for either local correction at 4160. These placements explicitly depend on each candidate and serve only this diagnostic.

| S2 center | Reciprocal landmarks ≤ 0.005 | Reciprocal landmarks ≤ 0.010 |
| --- | ---: | ---: |
| 169932 | **3** | 3 |
| 169931 | 1 | **5** |
| 169938 | 0 | 0 |
| 169939 | 0 | 0 |

The threshold changes which leader has more neighbors. At 0.010 the two leading placements share **4124 → 169990**, **4158 → 169936** and **4168 → 169950**. The 169931 placement adds **4126 → 166918** and **4137 → 166926**. Under the 169932 placement the residual for 4158 → 169936 is 0.000381, compared with 0.004165 under the 169931 placement. These numerical pairs give an operator specific fields to compare in original images. Neither outer candidate yielded a landmark pair at either threshold. Both stay in the radius set. [Rows, offsets, residuals and all nine eligible landmarks](../results/audit-005/neighborhood-run/landmarks.json)

At 0.010 the 169932 placement had more paired hits than its displaced control in seven directions and tied in one. The 169931 placement exceeded all eight. Its controls also had zero displaced hits. For the outer two candidates every covered observed count was zero and one displacement of 169938 had one hit. Common coverage ranged from two to eight landmarks across all comparisons. The selected landmarks are larger than 4160 (DAVE 0.811 in the legacy export), and their repeated use makes the placements dependent. This small set supports an image search for both leaders.

## What would settle the correspondence

Only 169932 has positive exported Ag and S in the four-way comparison. Its S1 row 61 carries Hg–Ag in both class fields. S2 has no Hg, Pd or O column. For this ID S2 has positive Sn, Cd and Ni where S1 records zero. The acquisition behind S1 remains undocumented. The disagreements leave true abundance, processing, laboratory error and chemical change unresolved. The tables provide no independent spectral detection or material-source attribution. [Audit 004 dossier](../results/audit-004/candidate-dossier/README.md) · [Spectral identification test](spectral-identifiability.md)

The previously timed-out archive query now completed. A separate 1,267-URL Citizen Sleuths inventory and targeted repository searches yielded no original target image, channel spectrum, HDZ/PXZ pair or acquisition crosswalk. A dated mapping and images resolving both close S2 centers against multiple neighboring particles could confirm 169932, select 169931, show segmentation of a different feature, or reject both. The packet specifies exact workbook rows, field coordinates and the original measurements sought. It is an unsent draft from Stackbleed. [Recovery record](recovery-005.md) · [Data request](request-005.md) · [Verification and reproduction](../results/audit-005/VALIDATION.md)

The [McCoy/Gryder parachute review](parachute-005.md) concerns a separate object and evidence history. The research identifies no employer, occupation or hijacker.
