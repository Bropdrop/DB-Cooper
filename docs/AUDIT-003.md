# Audit 003: recovered legacy records and a test of the export differences

**Completed 2 December 2026, America/Halifax.** Machine timestamps use UTC. This is a reproducible study of released tables and primary literature; no new laboratory measurement or suspect identification is claimed.

## Findings that change the investigation

The earlier release is usable again through four public mirror downloads. Direct parsing of its two summary workbooks found **105,318 particle rows on 19 worksheets**, including **four records with both Hg and Ag among the first four exported elements**. One concrete retrieval target is **MA-16-550-675F / particle 4160 / worksheet row 3418**.

A separate exact-arithmetic test addresses the later tables. **All 50 testable S1/S2 identifier pairs fail a common-scalar transformation**, even with a permitted S2 change of ±0.005 source units and S1 change of ±10⁻¹⁰. Eleven pairs lack enough shared positive S1 elements for this test. The table differences therefore require more information than column selection and a row-wide normalization factor under these assumptions.

The source interpretation remains conditional. Historical experiments make it unreasonable to exclude every dental-material fragment solely because its Cu entry is zero. They also make it unreasonable to assume that a dental Ag–Hg phase must be tin-free. A validated Sn upper bound against appropriate references would be more informative than an exported zero.

## 1. What was recovered, and how much can be trusted

The [investigators' 2017 release page](https://www.citizensleuths.com/mccrone-labs-analysis-2017/) describes the 2016 campaign and links four McCrone workbooks. Those original-host links returned HTTP 404 during this recovery. The [NORJAK tie-particle page](https://norjak.org/tieparticles/) publicly links copies with corresponding filenames. All four were downloaded, hashed and inventoried.

**Their identity with original-host laboratory bytes is unauthenticated.** The lock records exactly what this audit inspected; it does not turn a mirror into an authenticated original. URLs, byte lengths, SHA-256 digests, headers, units and type rows are preserved in the [legacy source lock](../data/legacy/source_lock.json). See the [provenance notes](../data/legacy/README.md).

| Workbook | Role | Observed particle rows |
| --- | --- | ---: |
| `ma-16-550-summary01.xlsx` | Analyze three particle worksheets | 13,949 |
| `ma-16-550-summary02.xlsx` | Analyze sixteen particle worksheets | 91,369 |
| `mccrone500-series.xlsx` | Inventory only; derivative layout | Not added to counts |
| `mccrone-600-series.xlsx` | Inventory only; derivative layout | Not added to counts |
| **Two analyzed workbooks** | **19 particle worksheets** | **105,318** |

Counts come from observations starting at row 6, after separate names, units and type rows. Formula summary sheets were not executed. The derivative workbooks were not concatenated with the summaries. Identifiers were unique within each particle sheet but contain gaps; the key is `(file, worksheet, PART#, source row)`.

The release page describes 20 stubs, while these two recovered summaries contain 19 particle worksheets. This audit does not reconstruct or establish complete coverage of all material described on that page. The original release also warns about nickel in sampling tabs, inaccurate summary totals and unavailable particle images. Those qualifications remain attached to these data; no numerical nickel correction is invented.

### Column availability limits the questions

| Element | Sheets with a column | Rows on those sheets |
| --- | ---: | ---: |
| Hg | 3 | 46,026 |
| Pd | 3 | 13,949 |
| Ag | 18 | 102,560 |
| O | 19 | 105,318 |

Hg is present only on sheets 670F, 674F and 675F. Pd is present only on 559F, 560F and 566F. Ag is absent on 644F. A missing column is unavailable information, not a zero or a demonstrated nondetection. These exports cannot supply a uniform all-stub Hg/Pd screen or calibrated rarity estimates.

Every nonoxygen elemental sum was within 10⁻⁸ of 100, consistent with normalization of the exported values. The elemental unit rows say `%(k)`. These numbers are not corrected mass percentages or an atomic formula; oxygen is separate.

## 2. Four explicit legacy Hg–Ag records

Two independently applied export criteria found the same four records: both Hg and Ag were positive where both columns existed, and both symbols occurred among the first four exported elements. All four have available Sn and Cu columns with numerical zeros.

| Worksheet suffix | Particle ID | Source row | Hg `%(k)` | Ag `%(k)` | Sn | Cu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 670F | 1428 | 967 | 26.23148 | 41.29119 | 0 | 0 |
| 674F | 5261 | 4220 | 43.57463 | 43.19767 | 0 | 0 |
| 674F | 11052 | 8825 | 11.72541 | 62.27505 | 0 | 0 |
| 675F | 4160 | 3418 | 29.11637 | 59.45978 | 0 | 0 |

All four export positive S, three export positive Cl, and all have `PSEM_CLASS = #Unclassified#`. They are **export matches**, not independently confirmed elemental detections, identified phases, or the article's five-particle subset. The complete source rows and numerical lexemes are preserved in [hg_ag_top4.json](../results/audit-003/legacy-run/hg_ag_top4.json).

### Why particle 4160 is a useful retrieval target

The later [article, §2.3](https://doi.org/10.1111/1556-4029.70372), calls its rescanned specimen **stub #675**. The legacy workbook calls its sheet **MA-16-550-675F** and references **675Fg.hdz**. The article does not contain the F-suffixed identifier. Their correspondence is an inference from the shared number, not an authenticated sample crosswalk.

The legacy 675F sheet has **24,581 observed records**. Its particle 4160 exports Ag/Hg/S/Cl as its first four elements, DAVE ≈ **0.810628 µm**, X_ABS ≈ **26.1059 mm**, Y_ABS ≈ **−28.9818 mm**, and LIVE_TIME ≈ **1.041 seconds**. Those are instrument-export fields. Coordinates are not a location on the tie without the stage/sample mapping, and they should not be joined directly to another acquisition. The actual HDZ file, its paired data and the image/spectrum corresponding to this row were not recovered.

This record gives a specific file, sheet, row, local particle ID and source basename to seek. It does not establish which, if any, 2024 particle represents the same object.

### Acquisition metadata still needs interpretation

The paper describes a 0.25-second collection time for the 2016 automated analysis and a 0.4-second acquisition for the 2024 rescan. The recovered legacy `LIVE_TIME` field is explicitly labeled seconds, spans **0.066–1.710**, and has per-sheet medians of **1.018–1.031**. The legacy 675F median is **1.029** seconds. The field definition and its relationship to the paper's collection-time parameter are unresolved; this is not a demonstrated methodological contradiction.

Every legacy `COUNTS` value is fractional. This audit preserves those source values and does not reinterpret them as raw integer photon counts. Blank unused element-symbol slots remain blank. The declared class type differs from the actual textual class labels, which are retained as observed.

## 3. A simple normalization explanation fails

Audit 002 preserved all 61 S1 rows and their S2 identifier matches. For each pair, this new test retains every positive nonoxygen S1 element whose S2 column is explicitly present and nonnull. Other columns impose no constraint, and each particle may have its own positive multiplier. Pairs with fewer than two retained elements are untestable.

| S2 allowance for each value | Compatible | Incompatible | Untestable |
| --- | ---: | ---: | ---: |
| ±0.0005 | 0 | 50 | 11 |
| ±0.005 | 0 | 50 | 11 |

Each policy also permits S1 ±10⁻¹⁰. Both strict-zero and nonnegative clipped-zero policies produce the same counts. These are explicit sensitivity assumptions, not inferred measurement uncertainties or a claim about how many decimals the laboratory rounded. Exact rational arithmetic avoids floating-point decisions at interval boundaries.

With exact S1 values, the smallest S2 perturbation needed by any testable pair is **0.00547072579871…**, particle 64003, witnessed by its Ba/S pair. The largest is **7.78857167667…**, particle 62825, witnessed by Ca/Mg. The [method document](export-normalization-test.md) derives the bound; the [complete output](../results/audit-003/normalization-run/normalization.json) preserves exact witnesses and all four policy outcomes for each row.

This rejects the specified common-scalar explanation. It does not determine whether refitting, new measurements, element-specific corrections or a different correspondence produced the tables. Matching identifiers does not authenticate the same acquisition.

The same full-table check found **Cu = Pb = 0 in all 61 S1 rows**. No row reproduces all four positive elements in either the article's Hg/Ag/Sn/Cu example or its U/Si/Al/Pb description. The sole jointly W/Co-positive row also differs from the paper's rounded final composition. These are gaps in the mapping from measurements to the released table, not chemical refutations of the paper's conclusions.

## 4. A stronger dental-material test

The [primary-literature review](dental-source-test.md) separates two issues. A 1969 microanalysis found a silver-rich matrix region with less tin and essentially no copper, alongside separate copper–tin regions. A small fragment can therefore sample a different composition from the parent material. Conversely, experiments published in **May 1971** already support tin incorporation within the silver–mercury γ₁ phase. Assuming idealized tin-free Ag₂Hg₃ does not resolve the missing-Sn question.

Those studies justify a conditional experiment: characterize appropriate period references and comparable fragments; demonstrate Sn sensitivity under matched geometry and acquisition; then compare a measured upper bound with that defined reference model. If controls often fail to report their Sn, a zero in the target is not discriminating. Structural evidence would add an independent test of a phase assignment.

Grain sizes measured in polished dental specimens are not an airborne-fragment distribution or evidence of transfer to this tie. Material compatibility, transfer, occupation and wearer identity remain distinct propositions.

## 5. Bounded recovery search and the remaining evidence gap

The current search inspected the [PMC package metadata](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534876.1/PMC13534876.1.json) and [MD5-verified article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534876.1/PMC13534876.1.xml?md5=d201b3297d59000ebc203e3ac7b1fcc2). They list seven figure images and two XLSX supplements, with no local-data channel-spectrum supplement.

Further checks were limited to:

- The [Crossref DOI record](https://api.crossref.org/works/10.1111/1556-4029.70372): empty `relation` field; article content links supplied no separate dataset relation.
- An [exact-DOI DataCite query](https://api.datacite.org/dois?query=%2210.1111%2F1556-4029.70372%22&page%5Bsize%5D=25): zero results at retrieval.
- The author's [public ORCID record](https://pub.orcid.org/v3.0/0000-0002-5273-4968/record): no additional Cooper dataset repository lead in the inspected fields.
- The investigator site's public media endpoint, queried for [McCrone](https://www.citizensleuths.com/wp-json/wp/v2/media?search=McCrone&per_page=100), [550](https://www.citizensleuths.com/wp-json/wp/v2/media?search=550&per_page=100), and [application attachments](https://www.citizensleuths.com/wp-json/wp/v2/media?media_type=application&per_page=100): each returned an empty array.

No raw channel spectra, paired HDZ/PXZ files, Cooper-specific classification rules or author-defined five-particle crosswalk were located in that bounded search. This is a retrieval outcome, not proof that those records do not exist. No external correspondence was sent.

The next evidence target is specific: authenticate the legacy mirror and the 675/675F relationship, recover the original measurement behind **675F / 4160 / row 3418**, and obtain the nine selected 2024 acquisitions and five-particle mapping. With spectra and references, the [existing spectral-identifiability protocol](spectral-identifiability.md) can test competing fits. Without them, these tables cannot establish a unique material source or Cooper's identity.

## Verification and deliverables

The full legacy pass checked all four source hashes before and after parsing, validated each locked schema, and published a fresh completed directory with code and output hashes. An independent openpyxl read recounted all three Hg-column sheets and compared every exported field of the four selected records. A separate rational-arithmetic calculation reproduced the 50/0/11 result and its two extreme witnesses. **All 31 tests passed.** Audit 001's ten archived files and all Audit 002 recorded outputs/code/source identities remain unchanged.

See [validation details](../results/audit-003/VALIDATION.md), [legacy results](../results/audit-003/legacy-run/), [normalization results](../results/audit-003/normalization-run/), and the [root reproduction instructions](../README.md#reproduce-the-analysis).
