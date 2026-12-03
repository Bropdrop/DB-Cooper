# Public data availability and remaining inputs

Review date: **2026-12-02, America/Halifax**. This records a bounded search of the publisher, PMC, investigator and laboratory pages, conference material, and relevant NIST documentation. “Not located” describes this search; it does not establish that a file does not exist. No data requests or other messages were sent.

## Retrieval record

| Source inspected | Result and limit |
| --- | --- |
| [Corrected journal article](https://onlinelibrary.wiley.com/doi/full/10.1111/1556-4029.70372) and [PMC copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC13534876/) | S1 and S2 acquired separately through PMC's public dataset service and verified against its metadata. No additional raw-spectrum archive or case-specific classifier located in the published supplement listing. |
| [Citizen Sleuths' 2016 analysis release](https://www.citizensleuths.com/mccrone-labs-analysis-2017/) | Four older workbook links are listed. The page describes a proprietary particle-image format and says those images were not released there. These are historical materials, not a replacement for the 2024 acquisition files. |
| [McCrone laboratory overview](https://www.mccrone.com/case-studies/new-particle-analysis-d-b-cooper-evidence/) | Links the article; no separate spectra, rules or class-code download found on the retrieved page. It still identifies the reanalyzed stub as 465. |
| [Foundation project page](https://scientificadvancement.org/airgun-designs/) | Links Citizen Sleuths and the article; no separate reproducibility archive located. |
| [2026 conference schedule](https://www.dbcooperconference.com/schedule) | Lists a tie-results presentation and questions session; no linked slides or data found there. |
| [November 25 author interview](https://crburnsesq.podbean.com/e/tom-kaye-joins-to-discuss-coopers-tie-ryan-rants-about-canadian-cooper/) | Episode metadata located. Audio and a verified transcript were not reviewed; the description supplies no reproducibility files. |

## What the supplied tables leave unresolved

The official [S1 workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534876.1/JFO-71-2439-s002.xlsx?md5=86ea4afb617f22301b90ce851f9f2336) contains **nine rows labeled `Hg-Ag` in `VERIFIED_CLASS`**: particle IDs 2112, 34085, 58516, 75324, 92109, 96761, 110457, 127600 and 169932. They occupy `Sheet1` rows 4, 17, 25, 32, 36, 38, 40, 46 and 61. The article's section 4.1.4 describes five Hg–Ag particles. No newly retrieved source identifies the intended five-ID subset or explains the difference. Neither count is silently substituted for the other.

The [S2 workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534876.1/JFO-71-2439-s001.xlsx?md5=1b8fecbc846d4c228a444ae9ed625284) lacks dedicated Pd and Hg columns. Its numerical class codes therefore cannot, without an authenticated codebook, independently reconstruct population-wide Au–Pd or Hg–Ag counts. S1's selected-particle table does include those elements; that difference alone is not an analytical contradiction. Cross-table matches by particle ID alone do not authenticate identical acquisition or processing stages.

## Provenance and chronology

The article describes initial sampling in 2008, another collection in 2011, automated analysis in 2016 and a rescan in 2024. Publication followed on May 28, 2026. Its September 1 correction changes the main stub identifier **465 to 675** and updates Figure 3. However, S1's title and the laboratory overview still retain 465. This is a version-label discrepancy, not proof of different specimens.

Older investigator accounts also differ: [Physical Evidence](https://www.citizensleuths.com/physical-evidence/) describes initial examination and sampling in March 2009, while [Imaging and Identification](https://www.citizensleuths.com/imaging-and-identification-of-tie-particles/) refers to earlier samples from 2010. Dated collection records are needed to reconcile these accounts. Preserve original wording and the correction map separately.

## A concrete route to the missing codebook

NIST's [Zeppelin reader/writer, pinned commit](https://github.com/usnistgov/NeXLParticle.jl/blob/c80870cd9737f8dd91e692f867e944d5de297cb9/src/zeppelin.jl) maps `PSEM_CLASS` to its internal class field and reads class names from `.hdz` header keys `CLASS0`, `CLASS1`, and so forth. The paired `.pxz` holds particle records. This makes the **original HDZ header associated with S2** a specific retrieval target.

The same writer declares millimetres for absolute coordinates, micrometres for Feret dimensions and diameters, square micrometres for area, degrees for orientation, seconds for live time, and `%(k)` for elemental fields. These are documented **format conventions**, not independently authenticated units for S2's particular export. Its missing header remains material.

[NIST's reference dataset documentation](https://catalog.data.gov/dataset/automated-particle-analysis-sem-eds-data-from-samples-known-to-have-been-exposed-to-gunsho-b54be) describes HDZ/PXZ pairs, configuration files and TIFFs with embedded spectra, readable with public NeXL tools; Graf is described as available on request. That dataset concerns other forensic samples. Neither it nor generic software supplies Cooper's missing measurements or rules.

## Exact inputs still needed

1. The original S2-associated HDZ/PXZ pair, including class names, units, acquisition metadata and a documented stub-identifier mapping.
2. The actual classification rules, their order and thresholds, clustering settings, software versions, and elemental standards/reference spectra used for this analysis.
3. Original APA spectra and particle images, longer-acquisition follow-up spectra and elemental maps, with stable particle IDs and relocation records.
4. The five Hg–Ag IDs intended by the prose, their selection criterion, and an explanation reconciling them with S1's nine labels.
5. Collection, handling, coating and blank/control records sufficient to assess contamination and background abundance.

Until these inputs are available, numerical replay of the released tables and assessment of their internal consistency remain distinct from reproducing the laboratory identifications or attributing particles to a particular workplace.
