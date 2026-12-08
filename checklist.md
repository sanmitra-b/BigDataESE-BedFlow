# Group 8 Progress Checklist

## Current status

Planning files were created before implementation. The technical project and submission files are complete and verified: 47 pytest tests, 10 real-browser checks, eight independent KPI checks and four byte-repeatability comparisons pass. The 20-page report has been rendered and every page inspected; the genuine captioned automated browser demonstration is 6 minutes 40.52 seconds. Source/results/complete archives and local Git bundle validate successfully. Only the explicitly listed human/external actions remain; instructor approval is unverified.

## Stage 1 Proposal and requirements

- [x] Read the assignment and identify Project 8.
- [x] Record all five Group 8 members.
- [x] Create `plan.md` and this checklist before implementation.
- [x] Complete rubric-to-deliverable mapping.
- [x] Define named business user, decision, scope and non-goals.
- [x] Write at least 6 functional and 4 non-functional requirements.
- [x] Define user stories and measurable acceptance criteria.
- [x] Verify public synthetic dataset source, licence, fields and feasibility.
- [x] Define at least 8 KPIs and 5 analytical questions.
- [x] Specify leakage safeguards, evaluation and privacy measures.
- [x] Prepare architecture, UI sketch, role proposal and risks.
- [x] Prepare the proposal approval document.
- [ ] Instructor approval obtained — external action, not yet verified.

## Stage 2 Pipeline

- [x] Inspect the existing Spark/Hadoop environment.
- [x] Create a dedicated project environment and pin dependencies.
- [x] Retrieve raw data and record checksums/provenance.
- [x] Implement explicit schemas and validation/quarantine handling.
- [x] Implement substantive Spark transformations and SQL analytics.
- [x] Build raw, validated, transformed and curated layers.
- [x] Persist Parquet and serving tables with freshness/status metadata.
- [x] Verify repeatability and failure behaviour.

## Stage 3 Analytics and modelling

- [x] Calculate and independently verify at least 8 KPIs.
- [x] Answer at least 5 analytical questions.
- [x] Verify a valid prediction target and admission-time features.
- [x] Implement baseline and justified model or documented decision rules.
- [x] Evaluate chronology, patient overlap, metrics and leakage risks.
- [x] Report calibration, subgroup/error analysis and limitations.
- [x] Implement clearly labelled capacity/discharge-delay scenarios.

## Stage 4 Application

- [x] Build the operational dashboard.
- [x] Implement filters, trends, drill-downs and data status.
- [x] Add planning worklist, explanations and scenario controls.
- [x] Show synthetic/proxy/prediction labels and non-clinical safeguards.
- [x] Verify the UI against actual curated outputs.

## Stage 5 Tests and operations

- [x] Transformation unit tests pass.
- [x] Data-quality tests pass.
- [x] Pipeline-to-UI integration test passes.
- [x] User acceptance scenarios verified (developer-executed, not hospital sign-off).
- [x] Error/empty-input/missing-asset tests pass.
- [x] Runbook, architecture, privacy, retention and failure modes documented.
- [x] Compute/cost estimate and roadmap documented.
- [x] Local Git repository and meaningful milestone commits prepared (truthfully dated assistance milestones).

## Stage 6 Submission

- [x] Produce the 15–20 page report in the earlier format (20 pages).
- [x] Include all members and verify identity details without inventing register numbers.
- [x] Include source, requirements, README and dataset card.
- [x] Include real outputs, tests, logs and application evidence.
- [x] Prepare a 5–8 minute demo and viva guide.
- [x] Record a genuine demonstration video (automated captioned browser walkthrough, not student narration).
- [x] Render and inspect every report page (20 pages; retained template parts verified).
- [x] Verify archive contents and final rubric coverage (submission_verification.json; source/results ZIP CRC and traversal/secret-path checks pass; Git bundle verifies).
- [x] Remote source repository published: https://github.com/sanmitra-b/BigDataESE-BedFlow on `main`, after user-approved GitHub authentication. Generated submission artifacts remain separate.
- [ ] Team performs the live demonstration and individual viva — human action.
- [ ] Upload final submission to Google Classroom — human action.

## Decisions and evidence log

- 8 December 2026: Selected Project 8 exactly as assigned. Prediction focus will be chosen only after checking whether the available synthetic encounters support valid LOS or readmission evaluation. No real clinical validity, causal benefit or treatment recommendation will be claimed.
- 8 December 2026: Verified the official Synthea 1K CSV mirror. Initial profile: 53,346 encounters; 1,838 inpatient records; 283 synthetic patients with inpatient encounters. Found overlap risk and highly concentrated LOS values. Selected a clearly defined over-24-hour operational LOS band rather than unsupported clinical readmission prediction. Proposal, acceptance criteria, risk register and role proposal are in `docs/proposal.md`.
- 8 December 2026: First executed Spark run: 53,346 validated encounters, 1,696 merged stays (142 overlaps consolidated), 15,084 daily service-proxy rows. A successful immutable serving snapshot was published. Added deterministic row ordering and explicit long-interval flags before the final rebuild. Browser/application and independent numerical tests are next; no test completion is claimed yet.
- 8 December 2026: Quality review found three source-derived intervals over 90 days, including a decades-long interval. Before final publication, adopted an explicitly disclosed analytical review rule: preserve all merged stays in transformed data, exclude the three flagged intervals from curated operational/model inputs. This is not a clinical validity threshold. Final tests and report must use the rebuilt curated cohort.
- 8 December 2026: Final reviewed cohort verified: 1,696 preserved / 1,693 serving. Final chronological model macro-F1 0.68056, baseline 0.41518; model accuracy 0.69084 is lower than baseline 0.70992. Patient-disjoint sensitivity executed. No clinical validity is claimed.
- 8 December 2026: Initial repeatability audit detected last-bit differences from parallel forest probability accumulation; changed forest to n_jobs=1. Final runs 20261208T101917 and 20261208T101936 have byte-identical stays, daily, predictions and metric artifacts. All 47 tests pass; ten actual browser acceptance checks pass. Genuine browser walkthrough recorded at approximately six minutes twenty seconds; MP4 conversion/verification ongoing.
- 8 December 2026: Verified MP4 duration is 400.52 seconds (6 minutes 40.52 seconds including login/transition frames), within the 5–8 minute requirement. Inspected the genuine recording and all 20 final report pages; fixed spacing and kept template styles/opaque package parts unchanged. Final source checksum verification and 47-test rerun pass. Public-synthetic evidence export scanned 58 files with no private token present. Local Git milestones are prepared; final archive validation follows.
- 8 December 2026: Final archive verification passed. The complete package includes the DOCX/PDF, source ZIP, successful-snapshot evidence ZIP, MP4, Git bundle, start guide and plan/checklist. No private token, virtual environment, unrelated user files or unused raw names archive is packaged. Remote Git URL, faculty approval, actual team contribution review, student narration if required, live demo/viva and Classroom upload remain external pending items.
- 8 December 2026: User supplied and authorized the GitHub destination, completed browser authentication, and the source history was successfully pushed to `sanmitra-b/BigDataESE-BedFlow`, branch `main`. This resolves the earlier remote-publication pending item; approval, team review, narration if required, live viva and upload remain human actions. Previously generated report/archive status reflects its preparation time.
