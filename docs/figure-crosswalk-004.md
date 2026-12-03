# Audit 004: figure and particle-identifier crosswalk

## Finding

**No defensible visual crosswalk was recovered between the four legacy Hg–Ag export records and the nine later S1 records.** The seven published figures and six selected historical images were inspected at their available resolution. None provides a visible target identifier tied to a particle image. This is a bounded absence of linking information, not evidence that the particles differ chemically or that a published interpretation is false.

The checked legacy keys are in [Audit 003's extracted records](../results/audit-003/legacy-run/hg_ag_top4.json):

| Workbook | Worksheet suffix | Particle ID | Excel row |
|---|---|---:|---:|
| `ma-16-550-summary02.xlsx` | `670F` | 1428 | 967 |
| same | `674F` | 5261 | 4220 |
| same | `674F` | 11052 | 8825 |
| same | `675F` | 4160 | 3418 |

The later S1 target IDs are 2112, 34085, 58516, 75324, 92109, 96761, 110457, 127600 and 169932. Their numerical IDs are not cross-year join keys. S1 composition fields and S2 metadata also require acquisition provenance before they can be treated as measurements from one confirmed spectrum.

## Published figure inspection

Source: Kaye and Rhodes, [DOI 10.1111/1556-4029.70372](https://doi.org/10.1111/1556-4029.70372), official [PMC package metadata](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534876.1/PMC13534876.1.json) and [article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534876.1/PMC13534876.1.xml?md5=d201b3297d59000ebc203e3ac7b1fcc2). XML and image MD5 values match the package metadata. SHA-256 values, dimensions, URLs and observations are recorded in the [inventory](../research/figure-inventory-004.json).

**Media filenames are not published figure numbers.** The XML supplies this mapping:

| Figure | Filename ending | Observed content | Crosswalk limitation |
|---:|---|---|---|
| 1 | `g006.webp` | Tie photographs, sampling circles, stub map | Caption names 675; no visible 675F or particle key |
| 2 | `g005.webp` | Size-distribution plot | Population counts, no record identifiers |
| 3 | `g007.webp` | Short/long-acquisition spectrum comparison | No particle/file identifier |
| 4 | `g004.webp` | Two titanium microscopy panels | No target identifier |
| 5 | `g003.webp` | Titanium/antimony map | No target identifier |
| 6 | `g001.webp` | Gold/palladium scatterplot | No target identifier |
| 7 | `g002.webp` | Aluminum/silicon heat map | No target identifier |

No figure caption contains a target ID or `675F`; the Hg–Ag paragraph has no figure cross-reference. Figure 1 therefore does not establish that the legacy worksheet `MA-16-550-675F` represents the identical physical stub, area or particle population as the article's 675.

Figure 3 is an illustrated, transformed spectrum, not supplied channel counts. It cannot substitute for raw spectra or establish which acquisition populated an S1 row. No plotted spectrum was digitized.

## A concrete population-mapping question

Figure 2's visible legends read **2016 / 25 kV, n = 36,268** and **2024 / 15 kV, n = 178,791**. These are observations from the image, not inferred sample sizes.

The recovered `675F` sheet has **24,581 unique rows**, with `PART#` ranging from **1 to 29,997** and **5,416 missing integers within that range**. Thus neither its row count nor its maximum particle ID equals the plotted 2016 count. The complete recovered legacy summaries have 105,318 rows; later S2 has 179,977 rows. See the [legacy summary](../results/audit-003/legacy-run/summary.json) and [later summary](../results/audit-002/run/summary.json).

These differences identify an unresolved input/filter mapping. They do **not** establish an incorrect plot: a graph can use another export, area or filtered population. To resolve this, obtain the exact source files, worksheets, row-selection rule and diameter calculation used for each curve. Reproduce both sample sizes and distributions from those inputs. A maximum ID is not a row count, and the legacy `DAVE` field cannot simply be assumed to equal the plotted equivalent circular diameter.

## Historical material checked

The [2017 release page](https://www.citizensleuths.com/mccrone-labs-analysis-2017/) says individual particle photographs existed in a proprietary format and were not released. Its page provides no particle-image crosswalk. The site's rights notice reserves copyright to Tom Kaye; it does not inherit the journal article's license.

From the [historical imaging page](https://www.citizensleuths.com/imaging-and-identification-of-tie-particles/), the full tie composite and knot photograph were inspected. From the [titanium page](https://www.citizensleuths.com/titanium-particles-from-coopers-tie/), the sampling-site image, spectrum-clustering tree and two microscopy images were inspected. Sampling circles are unnumbered. The tree contains named manual spectra and reference materials, but supplies no documented mapping to the target APA records. The microscopy images show a titanium-associated context; their composition labels cannot identify an Hg–Ag record. The [miscellaneous-particles page](https://www.citizensleuths.com/miscellaneous-enigmatic-particles/) was checked as text only; its individual images were not included in the visual inspection.

The historical image paths currently contain `/2026/02/`. That hosting path does not establish when the photographs or measurements were acquired. Visible 2011 photographic date stamps likewise do not identify a later SEM acquisition.

## Evidence that would permit a crosswalk

A useful release would connect **physical stub identity → acquisition/run → full record key → original image/spectrum filename**, with stage coordinates, orientation and field landmarks. For `675F/4160`, the recovered record supplies a starting key and coordinates, but the missing original acquisition assets prevent image registration. A verified conversion from legacy `675Fg.hdz` assets would be more useful than a composition-only match.

Accept a candidate crosswalk only if independent image landmarks and documented coordinate/orientation transforms agree. A transformed location should predict the same particle neighborhood; failure would reject that proposed match. Similar elemental labels, particle dimensions or integer IDs alone cannot establish it. No physical match, spectral fit or chemical contradiction is claimed here.

## Rights and scope

The article XML identifies **CC BY 4.0**, © 2026 the authors; no separate figure attribution or permissions element was present in its seven figure records. This audit records observations and links. It does not republish, crop or alter the historical images. Raw downloads remain in ignored `runs/audit004-figures/`; the inventory preserves their hashes for verification.
