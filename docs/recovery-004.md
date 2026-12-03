# Audit004: archived original-host workbooks recovered

Review date: **2026-12-02, America/Halifax**. Retrievals occurred on December 3 UTC. The specific legacy target was `ma-16-550-summary02.xlsx` → `MA-16-550-675F` → particle `4160`, worksheet row `3418`, with the recorded HDZ basename `675Fg.hdz`.

## Result

**All four Audit003 mirror workbooks match downloaded Internet Archive captures of the investigator-hosted files in both byte count and SHA-256.** This strengthens their public-file provenance. No original HDZ/PXZ, channel spectrum, or image specifically identified as legacy particle 4160 was recovered.

The new evidence supports the wording **“mirror bytes corroborated against archived original-host delivery.”** It does not authenticate the laboratory's collection history, specimen identity, calibration, or particle identifications. Earlier locks and results retain the provenance assessment recorded when they were created.

## Recovered files

The Internet Archive availability API returned recorded replay URLs for the four original workbook links from the [investigator's release page](https://www.citizensleuths.com/mccrone-labs-analysis-2017/). Those replay URLs served HTML viewers. The actual payload URLs below were read directly from each viewer's `iframe#playback` attribute; no data-object paths were guessed.

| Archived original-host payload | Capture timestamp, UTC | Downloaded bytes | SHA-256 prefix | Audit003 comparison |
| --- | --- | ---: | --- | --- |
| [Summary01](https://web.archive.org/web/20260127192919if_/https://citizensleuths.com/images/McCrone/MA-16-550-Summary01.xlsx) | 2026-01-27 19:29:19 | 6,339,193 | `5f5e925255e57214` | Match |
| [Summary02](https://web.archive.org/web/20260127192920if_/https://citizensleuths.com/images/McCrone/MA-16-550-Summary02.xlsx) | 2026-01-27 19:29:20 | 42,860,164 | `4b26fd9c839ddc56` | Match |
| [500 series](https://web.archive.org/web/20260127192922if_/https://citizensleuths.com/images/McCrone/McCrone500%20Series.xlsx) | 2026-01-27 19:29:22 | 6,812,430 | `e4707f8f86679c2d` | Match |
| [600 series](https://web.archive.org/web/20260127192925if_/https://citizensleuths.com/images/McCrone/McCrone%20600%20Series.xlsx) | 2026-01-27 19:29:25 | 46,081,960 | `b0ea58f8d64945fd` | Match |

All four responses were HTTP 200 and valid ZIP-based XLSX files. Full hashes, original URLs, replay URLs, advertised payload URLs, response metadata and exact requests are preserved in the [evidence log](../research/source-recovery-004.json). The initial HTML viewer response was identified as HTML and was not treated as a mismatching workbook.

The exact-URL CDX queries also returned successful capture records from **July 13, 2022**, one returned digest group per file. SHA-1 values computed from the mirror files, encoded in base32, equal those four indexed digest strings. This is additional historical support. The 2022 replay payloads were **not** separately downloaded; the direct SHA-256 comparisons above concern the January 2026 captures.

## Bounded search for the missing particle files

| Search scope | Actual outcome |
| --- | --- |
| Exact web queries for `675Fg.hdz`, `MA-16-550-675F` with `4160`, and original workbook filenames | No relevant raw-file result. A second engine's shorter `675Fg` query produced unrelated medical-device name matches, which were rejected. |
| GitHub indexed code searches for `675Fg.hdz` and `MA-16-550-675F` | Both returned zero results. This is not an exhaustive inventory of binary files or unindexed repositories. |
| CDX prefix search of the published `citizensleuths.com/images/McCrone/` directory | Returned exactly the four workbook URLs above. No additional raw-data URL appeared in this response. |
| CDX domain search of Citizen Sleuths, filtered for `675f`, `4160`, or HDZ/PXZ/MSA/SPC/TIF/TIFF filename extensions | The read timed out after 25 seconds. **No result was obtained; this is not a negative search result.** |
| Equivalent filtered CDX domain search of `tomkaye.com` | HTTP 200 with an empty result array. |

The evidence log records the exact archive query URLs, filters, limits and UTC times, plus the verbatim web and GitHub search queries. This pass did not repeat the earlier PMC, Crossref, DataCite, ORCID or WordPress-media checks.

## What remains unresolved

The target HDZ, its associated particle-record file, and the spectrum/image record for legacy particle 4160 remain unrecovered. The XLSX export's local filename reference is not itself a public download location. No contact, login, external write or private-path probing occurred.

The archive comparison does not establish a correspondence between legacy particle 4160 and any 2024 particle, resolve the F-suffix specimen mapping, or supply the article's five-particle Hg–Ag crosswalk. The numerical Audit003 results are unchanged: this milestone adds provenance evidence for the released workbooks, while the underlying spectral and specimen questions remain open.
