# Source data

The two source workbooks are distributed by the official **NIH NLM NCBI PubMed Central Article Datasets on AWS** service. The repository's `source_lock.json` pins the exact downloaded release, byte lengths, and SHA-256 digests. A changed upstream object must be reviewed as a new release; it must not silently replace this baseline.

| Published table | Actual filename | Bytes |
| --- | --- | ---: |
| S2, full export | `JFO-71-2439-s001.xlsx` | 120,088,676 |
| S1, selected records | `JFO-71-2439-s002.xlsx` | 20,727 |

The filename suffixes do **not** correspond to the published table numbers. Preserve the mapping above.

Use the acquisition command in the root README. Raw workbooks are excluded from Git; the full export is about 120 MB. Parsing does not modify either source. Local analysis runs belong in a new directory under `runs/`.

## Source and reuse

Kaye TG, Rhodes KL. *Automated particle analysis of D.B. Cooper's tie*. Journal of Forensic Sciences, 2026;71:2439–2447. DOI [10.1111/1556-4029.70372](https://doi.org/10.1111/1556-4029.70372). The article and associated source distribution identify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived extracts in this repository retain that attribution; our computations and explanatory annotations are changes to the original presentation.

- [Official article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13534876/)
- [Official distribution documentation](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/)
- [Article metadata](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534876.1/PMC13534876.1.json)
- [NCBI PubMed Central dataset attribution](https://registry.opendata.aws/ncbi-pmc/)

