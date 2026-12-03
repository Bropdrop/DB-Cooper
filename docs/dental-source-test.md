# Audit003: testing a dental-material source

**Status: a conditional source test, not a material identification.** The public Hg–Ag rows do not currently exclude a dental-material source. Copper and tin require different arguments: a fragment can omit copper-bearing phases, whereas period research already establishes that tin can occur within the Ag–Hg γ₁ phase itself. An idealized Ag₂Hg₃ formula is insufficient justification for calling a dental γ₁ fragment tin-free.

## What the primary experiments establish

| Experiment | Relevant observation | Limit |
|---|---|---|
| Allan, Asgar and Peyton, 1965 [1] | Ag–Hg grains were reported at approximately **1–10 µm**; original alloy particles around **50 µm**. Their microprobe curves were qualitative. | These are dimensions in polished amalgam specimens, **not an airborne-fragment size distribution** or evidence of transfer to clothing. The curves do not supply quantitative detection limits. |
| L. N. Johnson, Asgar and Peyton, 1969 [2] | A matrix spot in their amalgam was described as rich in Ag, with less Sn and essentially no Cu. Separate regions contained Cu/Sn; the studied copper–tin phase was identified as Cu₆Sn₅. | This demonstrates spatial heterogeneity. The matrix description is qualitative, not a universal zero-Cu specification for γ₁. |
| L. B. Johnson Jr., **May 1971** [3] | X-ray diffraction and metallographic experiments led the author to report approximately seven Sn atoms per unit cell at the studied solubility and approximately five in clinically prepared γ₁. | This is period evidence for Sn incorporation. Only the publisher-deposited abstract was accessible; it does not establish one composition for every historical product. |
| Mahler and Adey, 1988 [4] | Electron-probe measurements within unusually large **10 µm γ₁ grains** found **2.0–3.0 wt% Sn**. Large grains helped avoid neighboring phases in the analyzed volume. | Later experimental confirmation, not a universal 1971 composition or automatic exclusion threshold. |

## Implications for the tie tables

The following are conditional inferences from those experiments:

- **Cu not reported:** cannot exclude every fragment from a heterogeneous dental material. A small region need not reproduce the parent material's bulk composition.
- **Sn not reported:** deserves a sensitivity test against a specified conventional γ₁ reference. It cannot simply be dismissed by assuming that γ₁ contains only Ag and Hg.
- **A validated low Sn upper bound:** could contradict a defined reference model if the method demonstrably detects the Sn expected in comparable reference fragments. It would not automatically exclude every dental material or every alteration history.

In the [S1 audit](../archives/audit-001/analysis/s1_independent_review.json), record 2112 has a nonzero Sn entry; the other eight Hg–Ag-labelled records have Sn=0. These are normalized **%k-ratio** entries. Do not compare them numerically with weight percentages, convert them directly to atomic proportions, or treat zero as a measured concentration upper bound. Raw spectra, acquisition provenance and reporting thresholds are missing from this comparison.

The 1965 grain dimensions justify considering phase-scale sampling. They do not demonstrate that isolated γ₁ fragments were produced, survived or reached this tie. S2 `DAVE` should retain its source-unit qualification until its units and acquisition mapping are established.

## Falsifiable measurement plan

1. **Define the reference model.** Use documented formulations relevant to the period. Characterize their individual phases and generated fragments, including Sn/Cu distributions, size, thickness, aging and preparation. Include non-dental Ag–Hg references to test whether any proposed match is distinctive.
2. **Demonstrate sensitivity on comparable particles.** Obtain original channel spectra and same-particle confirmatory acquisitions. Use measured standards, coating/substrate blanks and comparable geometry to estimate element-specific reporting limits and upper bounds. Map phases where feasible; a narrow electron beam alone does not ensure that the X-ray-generating volume stays within one phase.
3. **Prespecify the decision.** A target Sn upper bound below the supported range of an appropriate reference model would count against that model only after matched controls establish detection capability. If comparable controls frequently return unreported Sn, target nondetection is non-discriminating. Structural characterization, where feasible, could independently test a γ₁ assignment; elemental co-occurrence alone is insufficient.

Compatibility with a dental material would still leave its origin unproven. **Material source, transfer mechanism, dental visit, occupation and wearer identity are separate propositions.** These experiments establish neither their connection nor probabilities for them.

## Sources and access scope

1. Allan et al. (1965), *Microstructure of Dental Amalgam*, DOI [10.1177/00220345650440050101](https://doi.org/10.1177/00220345650440050101). **Full text read through the indexed repository PDF**, including its grain-size and qualitative-analysis passages. [Stable university repository record](https://hdl.handle.net/2027.42/67698).
2. Johnson, Asgar and Peyton (1969), *Microanalysis of Copper-Tin Phases in Dental Amalgam*, DOI [10.1177/00220345690480054301](https://doi.org/10.1177/00220345690480054301). **Full text read through the indexed repository PDF**, particularly the Figure 3 matrix description. [Exact retrieved URL](https://deepblue.lib.umich.edu/bitstream/handle/2027.42/67485/10.1177_00220345690480054301.pdf?sequence=2#page=4).
3. Johnson Jr. (May 1971), *The amount of tin in the γ₁ phase of dental amalgam*, DOI [10.1002/jbm.820050310](https://doi.org/10.1002/jbm.820050310). **Abstract only**, retrieved from the [publisher-deposited Crossref record](https://api.crossref.org/works/10.1002/jbm.820050310); publication date checked against [PubMed](https://pubmed.ncbi.nlm.nih.gov/5560999/). Full text was unavailable.
4. Mahler and Adey (1988), *Sn in the Ag-Hg Phase of Dental Amalgam*, DOI [10.1177/00220345880670100601](https://journals.sagepub.com/doi/10.1177/00220345880670100601). **Publisher abstract read.**

Repository references above identify the texts inspected; reading their indexed contents does not imply that live PDF downloads succeeded.
