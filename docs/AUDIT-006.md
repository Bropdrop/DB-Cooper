# Audit 006 — Which microscope frames would resolve the tie-particle comparison?

**3 December 2026 UTC.** Both leading later detections are in S2 field 1494. Two of the three neighboring particles common to both proposed placements are also in that field. The third crosses the boundary into field 1495 and into legacy MAGFIELD# 73. That makes a small set of original frames worth recovering. None of the six released workbooks contains a microscope image or a link to one in the package or worksheet features inspected. [Field and row locators](../results/audit-006/workbook-run/field-locators.json) · [Workbook inventory](../results/audit-006/workbook-run/packages.json)

## Field appendix for the unsent request

The legacy source is `ma-16-550-summary02.xlsx`, sheet `MA-16-550-675F`. Its source basename is `675Fg.hdz`. The later source is `JFO-71-2439-s001.xlsx`, sheet `data`. The table gives the native **worksheet locator names** for a custodian. The physical frames, scale, detector orientation and acquisition mapping still require verification. CG and DAC values are in their respective exported coordinate systems. [Source and acquisition request](request-005.md)

| Role in the comparison | Legacy PART# · Excel row | Legacy FIELD# / MAGFIELD# · X_CG, Y_CG | Later PART# · Excel row | S2 FIELD# / MAGFIELD# · X_DAC, Y_DAC |
| --- | --- | --- | --- | --- |
| First under the frozen rigid model | 4160 · 3418 | 19 / 74 · 1640, 2278 | 169932 · 169935 | 1494 / 1 · 28015, 24700 |
| First under the wider local correction | same target | same center | 169931 · 169934 | 1494 / 1 · 27978, 24240 |
| Third candidate in the frozen search | same target | same center | 169938 · 169941 | 1494 / 1 · 27292, 27091 |
| Fourth candidate in the frozen search | same target | same center | 169939 · 169942 | 1494 / 1 · 28451, 27408 |
| Landmark common to both leading placements | 4158 · 3416 | 19 / 74 · 1287, 2256 | 169936 · 169939 | 1494 / 1 · 20614, 26233 |
| Landmark common to both leading placements | 4168 · 3426 | 19 / 74 · 2085, 2770 | 169950 · 169953 | 1494 / 1 · 40210, 32426 |
| Landmark across the field boundary | 4124 · 3384 | 19 / 73 · 2780, 3003 | 169990 · 169993 | 1495 / 1 · 42386, 44871 |
| Additional landmark in the 169931 placement | 4126 · 3386 | 19 / 74 · 1564, 1029 | 166918 · 166921 | 1466 / 1 · 19231, 27695 |
| Additional landmark in the 169931 placement | 4137 · 3395 | 19 / 74 · 1702, 1238 | 166926 · 166929 | 1466 / 1 · 23352, 31046 |

**First acquisition request.** The central comparison needs the lossless legacy 19/74 frame and S2 1494/1 frame, with their acquisition identifiers, scale, coordinate mapping and segmentation masks. Add 19/73 and 1495/1 for the third shared landmark. Add 1466/1 to inspect the two additional proposed neighbors. The two leading S2 centers differ by 37 X_DAC and 460 Y_DAC counts. Converting that separation to pixels or a physical distance requires the original calibration. S1 row 61 in `JFO-71-2439-s002.xlsx` carries both Hg–Ag labels for 169932. Its spectrum-to-image index is a separate requested record. [All 16 source rows](../results/audit-006/workbook-run/field-locators.json) · [Unsent request for images, spectra and metadata](request-005.md)

**Decision from the images.** First verify which mount, face, acquisition and orientation each frame represents. With the target masked, register multiple neighboring features and use additional held-out features to measure local error at the image scale. Then inspect both leading S2 centroids and all four candidates against the legacy contour, internal contrast and neighbors. A distinct, resolved match could favor either leader or another feature. A split or merged detection, a missing feature or uncertainty spanning both centers would leave a unique assignment unresolved. An acquisition-indexed channel spectrum would address chemistry separately.

## What the workbooks contain

The scan verified all six inputs against the original size and SHA-256 locks before and after reading. It inventoried 118 ZIP members, resolved 44 worksheet names, read all relationship tables and searched the worksheet, shared-string, defined-name, drawing and comment features described in validation. `675Fg.hdz` appears as text in Summary02. The two official supplements each contain ten package members and one worksheet. Neither has a drawing, formula, external relationship or recorded image filename. [Complete package contents and counts](../results/audit-006/workbook-run/packages.json) · [Validation and search limits](../results/audit-006/VALIDATION.md)

The derivative 500- and 600-series files contain seven Excel cell notes. Their five VML drawing parts describe those notes. The 600-series also contains one DrawingML text box. The two summaries and both derivatives contain no embedded micrograph, attachment or external relationship. The inventory found no worksheet hyperlink or image-link formula across the six files. The filename provides a specific acquisition to request. Its HDZ/PXZ payload, original channel spectra and target-indexed imagery remain unrecovered. [Earlier archive and repository searches](recovery-005.md)

This audit fitted no new transform. Audit 005 placed 169932 first in four registrations and 169931 first in the fifth. All four candidates remain in scope. Only 169932 has positive exported Ag and S in this neighborhood. Its S2 Sn, Cd and Ni values are positive where S1 reports zero, and S2 has no Hg, Pd or O fields. The published numbers leave physical identity, material source, occupation, employer and hijacker identity unresolved. [Audit 005](AUDIT-005.md) · [Raw candidate dossier](../results/audit-004/candidate-dossier/README.md)

The [Reno inventory and Hayden card comparison](parachute-006.md) concerns an independent line of evidence.
