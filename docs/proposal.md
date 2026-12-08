# Proposal — BedFlow Hospital Operations Analytics

Status: prepared for the handbook proposal gate; instructor approval has not been recorded. Implementation is an educational prototype proposed by Group 8, not an approved hospital system.

## Business case

Named business user: hospital operations coordinator / bed-management analyst. The daily decision is which historical cohort days and service proxies show demand pressure and which admitted cases warrant an operational planning review. The current illustrative workflow is to inspect separate encounter exports and manually calculate activity and stay durations. BedFlow provides one traceable view with demand, interval-based bed-use proxies, LOS patterns, uncertainty and a worklist.

Scope: local historical synthetic encounter analytics, admission-time prediction of a stay exceeding 24 hours, transparent review flags and assumed-capacity scenarios. Non-goals: diagnosis, treatment, real hospital capacity measurement, automatic discharge, live hospital integration, clinical readmission prediction and demonstrated financial savings.

## Dataset feasibility and access

Official Synthea download page: https://synthetichealth.github.io/downloads.html
Official CSV mirror: https://synthetichealth.github.io/synthea-sample-data/downloads/synthea_sample_data_csv_apr2020.zip
Data dictionary: https://github.com/synthetichealth/synthea/wiki/CSV-File-Data-Dictionary

The source is a public synthetic sample, not MIMIC or real patient records. The official download page permits unrestricted secondary use and requests citation. Synthea software is Apache 2.0; preserve source attribution and distinguish software licensing from the public sample's usage statement. The archive is approximately 8.6 MiB. Initial profiling found 53,346 encounters and 1,838 inpatient records. All other downloaded CSVs remain unused in the preserved archive; only encounter fields and minimum demographic fields enter processing.

## Questions and KPIs

Questions: (1) Which dates and service proxies have demand pressure? (2) How do retrospective LOS patterns differ by service and age band? (3) Which weekday/month patterns occur in this sample? (4) Does a one-day LOS-band model beat a prior baseline, and where does it fail? (5) How do assumed bed capacity and added discharge delay change modeled bed pressure? (6) What data-quality limitations affect interpretation?

Candidate KPIs: admissions, discharges, mean LOS, median LOS, p90 LOS, bed-hours within the selected period, mean occupied bed-equivalents, midnight census, assumed-capacity occupancy percentage, over-24-hour stay proportion, model macro-F1, model Brier/calibration score. Period denominators and half-open interval semantics will be explicit.

## Functional requirements and acceptance criteria

| ID | Requirement and user story | Acceptance criterion |
|---|---|---|
| F1 | As an analyst I can rebuild the data from an unchanged raw source. | One documented command produces a success manifest with source checksum and layer outputs. |
| F2 | I can see bad records and duplicates separately. | Validation records every rejection reason and duplicate count; an injected malformed record is quarantined in tests. |
| F3 | I can filter dates and service proxies. | API and UI totals match independent calculations for the selected range. |
| F4 | I can inspect at least eight KPIs and demand/LOS trends. | KPI definitions and denominators are visible; empty selections show a safe empty state. |
| F5 | I can inspect a historical planning worklist without future outcomes. | Active cases expose no eventual discharge time or final LOS; flags are non-clinical and explainable. |
| F6 | I can compare a baseline and admission-time model. | Chronological evaluation, feature allowlist, patient overlap, calibration and subgroup limitations are exported. |
| F7 | I can test bed-capacity and discharge-delay assumptions. | Zero-delay scenario matches baseline; increasing delay cannot decrease overlap bed-hours. |
| F8 | I can audit freshness and provenance. | App displays source, synthetic status, last successful run and quality status; failed runs do not replace serving outputs. |
| F9 | I can export the current operational summary. | Downloaded CSV corresponds to active filters and contains no synthetic names or source patient UUIDs. |

## Non-functional requirements

| ID | Requirement | Measurable acceptance criterion |
|---|---|---|
| N1 | Minimum-necessary privacy | Serving tables and API omit names, addresses, contact details, DOB and source UUIDs; automatic tests enforce exclusions. |
| N2 | Local access boundary | Server binds to 127.0.0.1; a local demo access token gates protected routes; no secret is committed. |
| N3 | Repeatability and integrity | Fixed seed and stable source checksum; reruns leave equivalent aggregate values; manifests record versions and split dates. |
| N4 | Reliability | Serving publication is atomic after validation; failure leaves the previous serving snapshot available. |
| N5 | Usability and response time | Browser UAT verifies filters/navigation; API p95 measured locally against a documented 2-second small-data target. |
| N6 | Responsible interpretation | Every page distinguishes synthetic observed values, proxy calculations, predictions and scenario assumptions. |

## Processing and evaluation design

Raw ZIP → schema-validated minimum-field records → Spark overlap merging and admission-time features → daily service-proxy marts / Parquet → chronological model evaluation → local serving tables → Flask dashboard. Spark performs substantial SQL/window work, interval expansion and aggregation rather than serving as an import wrapper.

Merge overlapping or touching inpatient intervals per patient using running maximum end times, so one synthetic patient is not counted as multiple simultaneous occupied beds. Service labels are documented encounter-description mappings, not observed hospital departments. Capacity is an explicit adjustable assumption. Dates are UTC and stays use [admission, discharge) semantics.

Target: LOS greater than 24 hours, an operational one-day band rather than a clinical definition of prolonged stay. Features must be available at admission: age/calendar fields and strictly earlier admission counts. Exclude eventual discharge, LOS, costs, diagnoses/retrospective codes, patient IDs and future admissions. Train on completed pre-2017 outcomes; tune on 2017; test on 2018 onward. Record patient overlap and add patient-disjoint sensitivity evaluation if sample sizes permit. Compare a prior/majority baseline with logistic and/or tree-based models; select using validation only. Report macro-F1, ROC-AUC where defined, positive recall/precision, Brier score, calibration bins and support-aware subgroups. The fixed synthetic generator limits any external interpretation.

## Frontend sketch

Left navigation: Operations overview, Stay patterns, Planning worklist, Model evaluation, Data quality and About. Header: historical synthetic cohort, data status and replay date. Controls: date range, service proxy and assumed beds. Main area: KPI cards, admissions/discharges trend, bed-use proxy chart, service breakdown and scenario comparison. Worklist: masked case ID, elapsed stay, admission-time probability and a rule-based review explanation. No treatment or discharge recommendation.

## Proposed roles and accountability

These are proposed learning responsibilities, not claims of completed contributions. All five members should be able to explain every component.

| Role | Proposed member(s) | Review partner |
|---|---|---|
| Business requirements and governance | SPOORTHI K S NADIG | SWATHI M |
| Data engineering and Spark | BRUNDA N | SANMITRA BHATTACHARYA |
| Analytics and evaluation | SWATHI M | KATHIRAVAN A |
| Frontend and product testing | KATHIRAVAN A | BRUNDA N |
| Integration, reproducibility and demo coordination | SANMITRA BHATTACHARYA | SPOORTHI K S NADIG |

## Risks and mitigations

- Synthetic cohort is not a whole hospital: label occupancy as a cohort proxy; do not claim official occupancy or ROI.
- Overlapping records inflate counts: merge patient intervals and test the interval-union logic.
- Temporal or patient leakage: enforce feature allowlist and label availability; audit overlap; report held-out-patient sensitivity.
- Small subgroup support: suppress interpretation below a disclosed support threshold; publish uncertainty and sample size.
- No clinical validation: provide only educational operational flags with human review.
- Raw public synthetic names are unnecessary: retain only minimum fields downstream; restrict raw storage and omit it from Git.
- Missing instructor approval / live viva: retain these as external pending actions rather than inventing completion.

## Rubric mapping

5 business marks: this proposal, requirements and acceptance criteria. 5 data marks: verified public source, dataset card and profile. 10 engineering marks: raw-to-curated Spark pipeline and recovery tests. 10 analytics marks: KPIs, baseline/model, time-aware evaluation and error analysis. 7 frontend marks: tested coordinator workflow. 5 quality marks: unit/integration/UAT tests, privacy and runbook. 8 demonstration marks: report, genuine demo recording or supported script, local Git history and individual viva preparation.
