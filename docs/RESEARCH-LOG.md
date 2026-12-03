# Research log

## 2026-12-02 — Audit 001

Retrieved both official supplementary workbooks, checked the supplied MD5 digests, captured SHA-256 digests, and audited all 179,977 S2 records and all 61 S1 records. The selected identifiers all occur in S2, but the schemas and compositions differ. S2 lacks Hg and Pd columns. The workbook alone therefore cannot recreate population counts involving either absent field.

Delivered the report and compact replay bundle. The report and original scripts are now preserved under `archives/audit-001/`, with a byte-hash manifest.

## 2026-12-02 — Audit 002

Scope: preserve Audit 001, verify its results directly from the locked source bytes, and examine the nine S1 rows labelled Hg–Ag. Establish which next questions can be answered from tables and which require spectra or laboratory records.

The nine-record dossier records each S1 row, the corresponding S2 row, original numerical values, and S2 count/size fields. Identifier correspondence remains a join assumption; it does not authenticate the same acquisition or processing history.

New analysis prioritizes spectral identifiability. Published experimental work on another Ag/Hg-rich material documents difficulty separating sulfur/chlorine signals from mercury/silver signals. That is a reason to test the Cooper fits, not evidence that they are wrong. See `spectral-identifiability.md` for primary references and a falsifiable test.

The data search did not locate the missing raw spectra, Cooper-specific classification rules, or the author-defined five-particle subset. NIST's open Zeppelin reader identifies the original `.hdz` header as a concrete retrieval target for the class-name key. See `data-availability.md` for scope and source links.

No suspect has been identified. No communication has been sent to the researchers, law enforcement, or other third parties.

## 2026-12-02 — Audit 003

Recovered four public NORJAK mirror workbooks after the original-host links returned 404. The mirror bytes are pinned but not authenticated against original-host copies. Parsed the two summary workbooks directly: 105,318 observed particle rows across 19 sheets. The two derivative workbooks contributed inventory only. Hg columns cover three sheets/46,026 rows; Pd columns cover three sheets/13,949 rows. Missing fields remain unavailable.

Located four legacy Hg–Ag top-four matches, all also positive in both available columns: 670F/1428, 674F/5261, 674F/11052 and 675F/4160. All four export Sn = Cu = Pb = 0, all export positive S, and three export positive Cl. They are export matches, not independently confirmed detections. The 675F record is worksheet row 3418, with source basename `675Fg.hdz`. The article calls its rescanned stub `675`; a shared numeric label does not authenticate the F-suffixed specimen or cross-year particle identity.

Tested a simple transformation between all 61 later S1/S2 identifier pairs using exact arithmetic. All 50 pairs with at least two retained positive shared elements fail a row-specific common multiplier under each stated sensitivity policy; 11 pairs are untestable. Simple column selection plus normalization does not explain these released numbers under the tested allowances. All 61 S1 rows also have Cu = Pb = 0, widening the acquisition-to-description mapping question beyond the nine Hg–Ag-labelled rows.

Reviewed primary dental-material experiments, including May 1971 evidence of Sn incorporation in the silver–mercury phase. Cu absence is not a universal fragment-level exclusion. Sn requires a validated sensitivity/upper-bound test against a defined period reference; table zeros do not provide that bound.

Completed both result directories and manifests; all 31 tests passed. Independent openpyxl reads verified all three Hg-column sheets and every source field of the four extracted rows. Independent rational arithmetic reproduced the normalization findings. Audit 001 and Audit 002 remain unchanged. See `AUDIT-003.md` and `../results/audit-003/VALIDATION.md`.

No raw channel spectra, paired HDZ/PXZ files, classification rules or five-particle crosswalk were located in the bounded additional recovery search. No external correspondence was sent.

## 2026-12-02 — Audit 004

Corroborated all four recovered legacy mirror workbooks against downloaded Internet Archive payloads of their original Citizen Sleuths URLs, captured January 27, 2026. All 102,093,747 bytes match the existing size/SHA-256 pins. Four July 13, 2022 index digests also match computed base32 SHA-1 values; the 2022 payloads were not separately downloaded. The historical lock retains its original assessment. No raw HDZ/PXZ, channel spectrum or target image was recovered in the bounded new search; one domain-wide archive query timed out and remains incomplete.

Compared the legacy 675F and later S2 coordinate clouds without joining particle numbers. A model with fixed scale, fit without legacy 4160 or any of the 61 selected S2 IDs, has 217 unique training neighbors within 0.020 source units. In a legacy/source-side spatial holdout, 1,861 of 3,881 points have eligible reference neighbors within 0.020. Paired rates using common coverage are 47.47–48.47%, versus 12.09–14.83% under 64 local displacements. The 1,513 reciprocal holdout pairs have AREA rank correlation 0.633985, above all 199 permutations within spatial blocks. These are exploratory numerical checks, not identity probabilities.

The frozen model projects legacy 675F / 4160 / row 3418 nearest to S2 ID 169932 / row 169935 at distance 0.001202302843 source units. The other three candidates within the fixed 0.040 radius are 169931, 169938 and 169939. A separate raw-workbook dossier retains all four and finds positive exported Ag and S only in 169932, whose S1 row 61 is labelled Hg–Ag. The runner-up is also close; no physical identity is authenticated. Positive S2 Sn/Cd/Ni values versus S1 zeros remain explicit.

Reviewed seven official figures and six historical images; no visible target-ID crosswalk was found. Figure 2's plotted population counts require their original input/filter mapping. Bounded ECD checks did not reproduce either count. ASPECT also has different numeric conventions: legacy approximately DMAX/DPERP, S2 DMAX/DMIN where defined. Numerical thresholds and model selection were preserved.

All 40 tests passed. A fresh extraction using the final code reproduced every numeric array and its hash; a full registration replay reproduced both analytical output files byte for byte. Raw-row extraction independently reproduced the complete target neighborhood. Added an SVG figure from the verified results and a validation record. Previous analytical code, source locks and completed results remain preserved; current navigation and provenance notes were updated. No external correspondence was sent.

See `AUDIT-004.md`, `../results/audit-004/VALIDATION.md` and the geometry/candidate manifests.

## Next evidence milestone after Audit 004

Authenticate the candidate pair **legacy 675F / 4160 / row 3418 → S2 / 169932 / row 169935**, including S1 row 61 and nearby S2 record 169931, using original images, spectra, local landmarks and documented acquisition mapping. The archived original-host bytes are now corroborated; physical specimen/particle identity is a separate question. Obtain paired HDZ/PXZ metadata and the authors' five-particle crosswalk. Then compare full-spectrum models that include and exclude sulfur/chlorine, using detector response, standards, backgrounds, fit uncertainty, and matched reference spectra. Report an inconclusive result if the measurements do not discriminate the models.

Source comparison, including dental amalgam, follows confirmed particle characterization. A chemical resemblance alone is not a calibrated inference about an occupation, location, or person.

## 2026-12-03 UTC — Audit 005

Checked remote `main` against `f7f0403` and published the protocol at `688c8a3` before any new model or landmark scores. Fresh official and legacy downloads matched their locks. Two fresh extractions reproduced the numeric input hash. The frozen Audit 004 registration replayed byte for byte. Both new analytical outputs also replayed byte for byte, and an independent distance-matrix calculation checked the target results. All 47 focused tests passed. [Protocol](protocol-005.md) · [Validation](../results/audit-005/VALIDATION.md)

All five registrations recover the same four-point neighborhood. The rigid, similarity, affine and 0.75 local fits place 169932 first. The 1.50 local fit places 169931 first. All four S2 positions have 4160 as their nearest legacy record in every reverse search. Among nine eligible neighbors, placements on the two leaders score 3 versus 1 reciprocal pairs at 0.005 and 3 versus 5 at 0.010. Three shared neighboring pairs are concrete relocation targets. The Ag/S and S1 label evidence for 169932, the positive S2 Sn/Cd/Ni versus S1 zeros, and the absent S2 Hg/Pd/O fields retain their earlier interpretation. No physical identity or material source has been established. [Audit 005](AUDIT-005.md)

The timed-out archive query completed on retry. A 1,267-URL original-host archive inventory, DOI-based repository checks and target-specific web searches yielded no indexed original image, spectrum or authenticated crosswalk. An unsent request names legacy 4160, all four later candidates in field 1494, S1 row 61 and three shared candidate landmarks. [Recovery record](recovery-005.md) · [Request packet](request-005.md)

### Independent parachute lead

Reviewed the original reporting, reported December 2025 return and subsequent November 29, 2026 claimant interview. Seven pages from four FBI Vault PDFs document the supplied and recovered equipment, the 1971 no-D-rings description, and the contrary 1972 attachment-point account. The historical card number 60-9707 is recorded for an unopened back chute left aboard. The reported September 2023 versus 2024 handover discrepancy and the histories of the modern components remain unresolved. The FBI continues to list McCoy as ruled out. [Review](parachute-005.md) · [Historical page extract](../results/audit-005/parachute/historical-pages.pdf)

## Next evidence milestone after Audit 005

Compare original legacy field 19 and later field 1494 with the common landmarks 4124/169990, 4158/169936 and 4168/169950. Resolve both close later detections in the same field and map any S1 spectra to a dated acquisition. For the parachute, the separate documentary targets are the signed, itemized intake and return records, original component labels, and pre-flight packing or repair records for the missing back rig. External requests remain unsent.

## 2026-12-03 — Audit 006

Examined every package member of all six locked workbooks and searched all 44 worksheets for images, acquisition filenames and links. The 675F source basename survives as text. No target imagery was recovered. The derivative drawings contain seven cell notes and one text box. A raw-row extraction places the two leaders and two shared landmarks in S2 field 1494 and legacy 19/74. The third shared landmark uses S2 1495 and legacy 19/73. The two additional neighbors for the 169931 placement are in S2 1466. All 16 selected raw rows checked independently and the outputs replayed byte for byte. All 50 tests passed. [Field appendix and request](AUDIT-006.md) · [Validation](../results/audit-006/VALIDATION.md)

The December 21, 1971 property inventory and the Seattle case report record **226 and 60-9707 together** for the back parachute recovered at Reno. The officer's description of 226 as a type and 9/57 as a serial differs from the photographed identification card presented by Hayden in 2011, which places 226 under serial and September 1957 under date of manufacture. The Reno aircraft-search account and the inventory disagree about the maker associated with 60-9707. The evidence supplies no verified serial for the missing rig or the modern find. [Historical pages and photographs](parachute-006.md)

## Next evidence milestone after Audit 006

The first tie comparison requires the original legacy 19/74 and S2 1494/1 frames, followed by the adjacent frames for the third common landmark. Match neighboring features with the target masked and use the scale and segmentation records to determine whether the leading detections resolve separately. The acquisition-indexed S1 spectrum remains necessary for the chemical question. For the parachute, the missing Steinthal card and historical release and accession records could test the Reno-to-Hayden chain. The modern claim separately requires the dated Richmond intake and return documents and component identifiers. The request packet remains unsent.

## 2026-12-03 — Audit 007

Checked remote `main` at `acbda16887dc4dcb7366b8b2ed17b53d727a1db2` before advancing the identity inquiry. The April 12, 1972 Seattle summary counted nine witnesses who had seen McCoy's photo and no positive identifications. All three flight attendants in the Minneapolis report distinguished him from Cooper. Two Seattle witnesses reported a strong likeness. An April 27 latent-print message reports a nonmatch to McCoy without identifying the donor of the compared impressions. Dated records of class attendance and Thanksgiving activities fall on either side of the flight, and the family interviews describe a similar tie and clasp. No individual is identified by this evidence. [McCoy evidence review](AUDIT-007.md) · [19-page reading copy](../results/audit-007/record-run/mccoy-records.pdf)

Traced the proposed McCoy hair comparison to an April 1972 Seattle memo. No corresponding accession or result naming McCoy was located. A 1974 report distinguishes the slide containing hairs from the Q2 towel from known K7 hairs. The 1984 lab report records the seat slide arriving from Las Vegas. July 2002 Los Angeles correspondence identified its volume 6, 1A56 as a possible match. An August 30 charge-out records a transfer of that exhibit to 1B evidence. Its cross-reference to serial 764 leads to a transmittal that lists both Q2 and K7. Two 2006 Seattle property cards for hair samples and a hairbrush carry no cross-reference to this transfer. [Slide chronology and unsent request](hair-slide-007.md) · [15-page reading copy](../results/audit-007/record-run/hair-records.pdf)

Two runs, including one with an empty download cache, produced byte-identical reading copies and manifests. All 34 pages matched the grayscale renderings of the official originals. All 50 existing tests passed. No outside correspondence was sent. [Sources, searches and verification](../results/audit-007/VALIDATION.md)

## Next evidence milestone after Audit 007

Locate the 1B property entry for **LA 164-497, volume 6, 1A56**, the August 30, 2002 transfer and the linked labels. Test each label against the 1971 **PC-H3225 MC / Q2** and 1974 **K7** descriptions. For the proposed McCoy comparison, look for a known-sample accession and signed examination result. The microscope-frame and parachute records specified after Audit 006 remain open on their respective investigations.

## 2026-12-03 — Audit 008

Checked remote main at `a14fc3501c164b300fe9bbc3f031b24fbdab33e4`. The FBI's 1971 property records locate three paper items aboard Flight 305, behind an unrecorded seat investigators believed differed from Cooper's. They yielded 24 fingerprints and five palm prints. In June 1998 the lab reported two of those fingerprints suitable for automated searches. Its January 8, 1999 completion report records no identification. The lab's 16-row case list totals 84 fingerprints across submissions extending to 1979. It does not reproduce Seattle's statement that 70 were recovered from the aircraft. The positive magazine fingerprint identifying McCoy belongs to the separate April 1972 United Flight 855 case. [Audit report](AUDIT-008.md) · [Transcribed fingerprint table](../results/audit-008/fingerprint-ledger.csv)

The October 2003 exam of the original ticket, tie and clip found no latent prints of value. The 2002 DNA report describes a mixture on the combined tie and clip. A 2010 report counts at least three contributors. A May 1972 examination recorded visible dust in the inner tie knot and a June directive requested a soil and dust examination. No resulting geographic finding, specific dust sampling site or mapping to modern particle 4160 was recovered. [Tie records](../results/audit-008/record-run/tie-records.pdf)

Located the 1999 Seattle index for **SE 164A-81-1B** and the 1984 Las Vegas sender's letter explicitly identifying **Q-2 / PC-H 3225**. Neither establishes the successor item for LA 1A56 or the donor of the seat-towel hair. For the separate parachute lead, the 1973 FBI report describes the parachute in the Utah home search. The appellate court records recovery of a parachute and harness, denial of suppression and affirmation of the judgment. Their labels and post-trial disposition remain unknown. Records requests for both leads remain unsent. [Slide index](exhibit-008.md) · [Parachute examination](parachute-008.md)

All 50 existing tests passed. Fresh Vault downloads reproduced the four reading copies and manifest byte for byte. All 46 page placements correspond to 44 distinct FBI source pages. The default Audit 007 command also reproduced its published outputs byte for byte. [Verification](../results/audit-008/VALIDATION.md)

## Next evidence milestone after Audit 008

Seek the Utah trial exhibit and disposition records for the home-search parachute and harness by party, court, sentencing date and appellate number **72-1646**. Compare any documented component identifier separately with the modern find and the missing 1971 equipment. For the seat hair, the itemized receiving card across Los Angeles and Seattle, together with its original labels, could distinguish Q2 from K7. For fingerprints, the lift log, print cards keyed to surfaces, elimination records and any witness examination of the notebook writing could clarify which Flight 305 impressions are actually attributable. For the tie, locate the laboratory return associated with the June 27, 1972 instruction and the original acquisition frames specified in Audit 006. Each question has a distinct source of evidence.

## 2026-12-03 — Audit 009

Verified remote main at `0a462ad5ae9c2b7323e6ded47d20b25bffa39434` before investigating the Utah home-search parachute. The Tenth Circuit opinion names McCoy and appeal **72-1646**. Its federal index entry points to **Utah, office 2, district docket 7200033 (72-33)**. A second Utah case used the same number in office 1. NARA’s **Criminal Dockets, 1907–1992**, series **659965653**, gives two accessions for the docket series. Its public description does not assign a box or an exhibit number to McCoy. The original Supreme Court docket card for **72-1636** records a June 6 petition, July 31 opposition, and October 9, 1973 denial. The printed order identifies 478 F.2d 176 as the underlying opinion. [Audit 009](AUDIT-009.md) · [Original docket card](../results/audit-009/record-run/supreme-court-docket.jpg)

A February 17, 2024 interview records Rick McCoy already saying that he had given the FBI possession of the modern parachute and had discussed it roughly three months previously. This gives the claimed handover an earlier public record and weighs in favor of contact in 2023. It supplies no day of intake, receipt or authentication. A separate 1992 report of a Utah state-court hearing attributes a parachute purchase to Karen McCoy in connection with the 1972 United case, without a component identifier. [Sources and handover chronology](AUDIT-009.md)

Fresh downloads reproduced the court extracts, the unaltered frame and manifest byte for byte. Independent TSV field checks recovered both Utah rows. All nine extracted pages matched their source renderings and all 50 project tests passed. The records request was updated and remains unsent. [Verification](../results/audit-009/VALIDATION.md)

## Next evidence milestone after Audit 009

Obtain the **office-2 docket sheet**, then follow any listed warrant return, exhibit register and disposition to the Utah parachute and harness. A matching tag and label would permit a comparison with the equipment submitted in Richmond. For the modern handover, find its itemized intake and return vouchers. Connecting a component to Cooper would separately require a match to the missing 1971 rig. The seat-hair receiving record and original microscope frames remain independent lines of inquiry.

## 2026-12-03 — Audit 010

Remote `main` was `52eed616982d6dd0241b3b50339f158cb53a6eab` at the start. A May 22, 1973 *Salt Lake Tribune* report names Larry Patterson as plaintiff in a suit over a parachute he said he had lent McCoy. He alleged damage during FBI custody and referred to a September 27, 1972 administrative claim. The FJC and NARA records point to **District of Utah, office 2, civil 73-151, Patterson v. USA**, filed **May 7** and closed **October 17, 1973**. The records leave the outcome unknown. The original court data also directly name McCoy in criminal **72-33**. The separate FBI teletype identifies Robert Larry Patterson as a friend of McCoy. The civil pleading could confirm the plaintiff’s full name and identify the equipment. [Audit 010 and unsent request](AUDIT-010.md) · [Federal court extracts](../results/audit-010/record-run/court-records.json) · [Contemporary newspaper](https://newspaperarchive.com/salt-lake-tribune-may-22-1973-p-14/)

The public OCR omits the sum claimed. A 2023 retrospective gives $535, dates the filing to May 21 and assumes dismissal. The historical FJC export leaves the outcome fields unavailable and the original closing row has three blank outcome fields. The available court data and press accounts give no component identifier shared with the home-search parachute, the outdoor recovery or the modern equipment. The eight locked inputs reproduced the published results from a new download cache. All 12 source-page renderings matched and all 50 project tests passed. [Source register](../results/audit-010/sources.json) · [Verification](../results/audit-010/VALIDATION.md)

## Next evidence milestone after Audit 010

Locate the docket sheet, complaint with attachments and October 17 closing order in **civil 73-151** and the reported **September 27, 1972 administrative claim**. Compare any item number, component label, condition photograph or signed receipt to the warrant inventory and trial exhibit register in **criminal 72-33**. Those records could distinguish a loaned item, equipment bought by the family, and the parachute found outdoors. The Richmond paperwork and missing Flight 305 rig each require their own documented comparison. The tie microscope frames and the seat-hair receiving record remain separate open requests.

## 2026-12-03 — Audit 011

Remote `main` was `6a28a76cf7904805c54cad00a72e17a96e753862` at the start. An April 11, 1972 *Salt Lake Tribune* reproduction of the FBI’s announcement identifies a **black harness manufactured by Security Parachute Co. of San Leandro** in the April 9 home search. A blue-and-white parachute with some red trim and a green canvas bag appear as separate items. An April 10 *Deseret News* scan also lists the black harness and blue-and-white parachute separately. The 1968 FAA loft directory confirms the business name and city. Its number **4049** belongs to the loft. [Audit 011](AUDIT-011.md) · [Newspaper passages](../results/audit-011/record-run/press-inventory.json) · [FAA reading copy](../results/audit-011/record-run/faa-loft.pdf)

Checked a published photograph attributed to McCoy’s logbook. The main-parachute column reads “PC” in entries 8 and 9. A separate borrowing note appears to name **Snyder**. Row 1 dates to November 1969 in Germany. August 1971 Alta entries warrant comparison with Van Ieperen’s statement that McCoy began practice with the Alta club after an October 1971 first free-fall. Neither the note nor the reporting on Patterson’s civil claim identifies a particular harness or connects it to either flight. Seven modern gear images yielded no legible Security maker’s label or complete harness serial. Cossey’s 1971 interview describes the missing Flight 305 harness as sage green. The Utah warrant return, civil case disposition, exhibit tags and final recipient remain unknown. The updated records request is unsent. [Logbook photograph](https://cowboystatedaily.imgix.net/DB-Cooper-McCoy-Jump-log-11.23.24.JPG) · [FBI interview summary, p. 2](../results/audit-010/record-run/source-pages.pdf#page=2) · [Original and contrary descriptions](parachute-005.md) · [Search log](../results/audit-011/searches.json)

Fresh downloads reproduced all published outputs byte for byte. A second text parser reproduced both complete newspaper OCR fields from four responses. Three independent Poppler page comparisons matched and all 50 project tests passed. [Verification](../results/audit-011/VALIDATION.md)

## Next evidence milestone after Audit 011

Match a Utah exhibit number or harness label across the **April 9 warrant return**, **criminal 72-33** exhibit register and **civil 73-151** attachments. Trace any release by recipient and signed date. Compare authenticated harness, container and canopy identifiers separately against the itemized Richmond intake and December 2025 return. The complete logbook spread and instructor’s counterpart could identify the equipment described as borrowed. On the tie, the original 675F acquisition frames and S2 field 1494 remain the direct test of the two leading particle correspondences. [Field and record locators](AUDIT-006.md)

## 2026-12-03 — Audit 012

Remote main was `064bab282e598e1fc09f5edde56eaea863479d62`, containing Audits 005–011 beyond the original Audit 004 checkpoint. A 2011 *Parachutist* account names Perry Stevens as supplier for United Flight 855 and separately describes a borrowed rig. The Port of Oakland’s February 23, 1972 Resolution 20792 authorizes a one-year airport agreement with **Perry D. Stevens / Stevens Para-Loft School of Sport Parachuting** in L-727. The 1968 FAA directory lists the same shop and building under **4721**, separately from Security Parachute Co. under **4049**. FBI records document requests for specified equipment and delivery. No dated issue record or individually identified component was recovered. [Audit 012](AUDIT-012.md) · [Period records](../results/audit-012/record-run/oakland-loft.pdf)

Two archival routes emerged for Tenth Circuit appeal **72-1646**. The National Archives at Kansas City holds series **631614**, and the Law Library of Congress lists a scattered printed set under **KF112 10th.9 .R43**. Neither catalog establishes the presence of the original warrant return or exhibit tags. The June 29 *Tribune* section B front and a separate Ogden story confirm the sister-in-law’s trial testimony, without identifying a particular rig. Detailed search and retrieval records accompany the unsent request. [Sources](../results/audit-012/sources.json) · [Searches](../results/audit-012/searches.json)

Published a [plain-language guide to the findings across all twelve audits](WHAT-THE-RECORDS-SHOW.md), including contrary evidence about the tie measurements, the two flights, the missing and retained parachutes, fingerprint counts, mixed DNA and the seat slide. The FBI’s current case history still reports McCoy was ruled out. An empty-cache replay reproduced the new reading copy and manifest, both older reading-copy audits replayed unchanged, eight independent page-render comparisons matched, and all 50 tests passed. [Validation](../results/audit-012/VALIDATION.md)

## Next evidence milestone after Audit 012

Find a dated issue or return voucher for the **United 855 equipment**, then compare component serials with the outdoor recovery near Provo. For the separate **home-search harness**, obtain a signed return or exhibit tag from Utah criminal **72-33**, or a copy designated in appeal **72-1646**, and compare against the civil-claim attachments in **73-151**. Any 1972 association still needs separate records to reach the 2022 find or the missing 1971 rig. For the tie, the direct test remains the original legacy field **19/74** and later field **1494/1**, with both leading candidates and their landmarks. [Unsent equipment request](AUDIT-012.md) · [Unsent microscope request](request-005.md)

## 2026-12-03 — Audit 013

Remote main was `50b5c3769f4638f13bad992ee40efb52ef0c228f`. The FBI Laboratory’s April 21, 1972 report attributed the typing on three questioned United-case documents to **Smith-Corona Electra 120, 6LEV-121748**. Its transmittal says the comparison with NORJAK documents “disclosed nothing of significance.” A separately filed copy confirms the reading. The April 11 newspaper reported a likely duplicated serial on the home-search list. Both laboratory copies distinguish the machines. The FBI file keys are **HQ 164-2343 / Salt Lake City 164-36**. A 1986 communication references a Salt Lake City communication dated **June 27, 1973** and records the retired case agent’s disagreement with the McCoy identification. A 1990 Seattle review assigns the recovered $499,970 to United 855. [Audit 013](AUDIT-013.md) · [Laboratory report and cover](../results/audit-013/record-run/laboratory.pdf) · [FBI case-review records](../results/audit-013/record-run/case-review.pdf)

The June 28, 1972 *Salt Lake Tribune* places a parachute found near Springville in court on **June 27, 1972**. The FBI separately describes an outdoor find delivered to a sheriff. No serial or tag joins the two accounts. The BYU *Daily Universe* attributes to the U.S. attorney an early claim that McCoy brought his own parachute and discarded four supplied ones during the flight. An August FBI report gives a range of one to three discarded in Nevada. Those geographic scopes differ. DOJ and the FJC identify Rhodes’s later public-records suit as Utah civil **86-56**, closed March 16, 1987 by stipulated dismissal. The public entries do not inventory documents produced. The plain-language guide now covers the typewriter, cash, competing opinions, the trial exhibit lead and the lawsuit. [Court extract](../results/audit-013/record-run/rhodes.json) · [Searches](../results/audit-013/searches.json) · [Plain-language findings](WHAT-THE-RECORDS-SHOW.md)

Two independent source-cache builds produced identical outputs. All eight page images also matched their originals in Poppler, the federal court row was checked by physical line number, the two newspaper texts reproduced with a different parser, and all 50 tests passed. The 1987 DOJ page required locking the report paragraphs after a changing website script broke an initial full-HTML lock. [Validation and replay](../results/audit-013/VALIDATION.md)

## Next evidence milestone after Audit 013

Match the April 1972 outdoor recovery receipt with the exhibit list or testimony for the **June 27** session of Utah criminal **72-33**. Compare its component serial with the United equipment voucher. For the separate home-search gear, use the magistrate inventory presented around **April 10**. The FBI lab submission, the June 1973 Salt Lake City communication and the Rhodes stipulation offer additional ways to locate dated records. A modern or 1971 attribution would still require its own component and custody documentation. The tie investigation still needs legacy field **19/74** and later field **1494/1** with both leading candidates. Records requests were prepared and remain unsent. [Updated archival request](AUDIT-013.md) · [Microscopy request](AUDIT-006.md)

## 2026-12-03 — Audit 014

Remote main was `a7e7cb26d888091588bb48181af2c590415b5a1d`. The June 28 *Provo Daily Herald* supplies **Fourth South** and reports testimony describing the culvert find as one of the items supplied. Its public text has gaps. The *Salt Lake Tribune* supplies the Springville freeway and the June 27 trial session. The June 29 *Herald* also reports Burns’s account that McCoy meant to use his own chute but could not. That locates the failed-use account in coverage of the trial itself. The pilot had expressed a different opinion. The flare parachutes reported from the earlier airport search have their own contemporary correction. [Audit 014](AUDIT-014.md) · [Press passage locators](../results/audit-014/record-run/press-locators.json)

FBI reports from Washoe County give the Lemmon Valley canopy two typed serial endings, **NG** and **NF**, and the same manufacturer’s number, **115590**. A separately filed set repeats both readings. The examiner described signs of prolonged exposure and shelter use. In a different October inquiry, Cossey distinguished the Dog Valley seat pack from the supplied back pack by color, pack type and **two versus four grommets and cones**. Still another return concerns an orange canopy in Plumas County. The two Seattle memoranda disagree on its examination date. Seven pictures of the modern find do not show a complete closure for comparison. The FBI’s public position on McCoy was checked on December 3. [Nevada documents](../results/audit-014/record-run/lemmon-valley.pdf) · [California documents](../results/audit-014/record-run/california-finds.pdf) · [Updated plain-language guide](WHAT-THE-RECORDS-SHOW.md)

Two independent builds matched for all seven outputs. Sixteen pages matched their originals using a second PDF renderer, a different HTML parser reproduced all five press texts, and 50 project tests passed. An initial fresh download exposed a changed publisher JPEG. The new register records both deliveries and locks the current rendition without changing the Audit 011 lock. [Validation](../results/audit-014/VALIDATION.md) · [Search coverage](../results/audit-014/searches.json)

## Next evidence milestone after Audit 014

Locate the authenticating witness or exhibit number for the **Fourth South culvert recovery** in the June 27 minutes or transcript of federal Utah **72-33**, office 2. Use it to match the April sheriff’s entry and the United supply record by component. A legible scan of the June 28 Provo story could recover the missing location wording in the meantime. For the North Carolina claim, seek the complete container closure and its own label, followed by a comparable packing or alteration record for the missing Flight 305 component. For the tie, the outstanding test is still the original fields covering legacy **4160** and both **169932** and **169931**. No one was contacted. [Draft requests and archival locations](AUDIT-014.md) · [Microscopy request](request-005.md)
