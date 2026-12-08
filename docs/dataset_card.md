# Dataset card

## Provenance and permitted use

Source: Synthea public 1K CSV sample, April 2020 release. Official page https://synthetichealth.github.io/downloads.html; download https://synthetichealth.github.io/synthea-sample-data/downloads/synthea_sample_data_csv_apr2020.zip; dictionary https://github.com/synthetichealth/synthea/wiki/CSV-File-Data-Dictionary.

Retrieved 8 December 2026 UTC. ZIP 8,982,431 bytes, SHA-256 `4194b18c11eaedcf0d5d5dd448d8ac9661f14381e2ef9f109215dc42266cd38a`. Official page permits unrestricted secondary use of the samples and requests citation. This data-usage statement is distinct from the Synthea software Apache-2.0 licence. Cite Walonoski et al., JAMIA (2018), DOI 10.1093/jamia/ocx079.

The sample is generated, not deidentified real patients. It requires no MIMIC credential/training access. The “1K” label is approximate: this archive contains 1,171 synthetic patient rows, 53,346 encounters and 1,838 inpatient records for 283 synthetic people. Source encounters cover 1912–2020-04-28, inpatient records 1940–2020. Operational marts deliberately cover 2010-01-01 through 2020-04-28, with older retained stays used only where needed for history/model training.

## Minimum field dictionary

| Raw field | Type / meaning | Downstream handling |
|---|---|---|
| encounters.Id | Source encounter UUID | Validate/deduplicate; SHA-256-derived token only downstream |
| encounters.PATIENT | Patient UUID foreign key | Validate reference; token for interval union; never a model predictor |
| START / STOP | UTC ISO-8601 timestamps | Require valid timezone and STOP > START; [START, STOP) |
| ENCOUNTERCLASS | Category | Known categories; only inpatient used for bed/LOS cohort |
| DESCRIPTION | Encounter description | Deterministic service proxy mapping; raw text not served or modelled |
| patients.Id | Parent patient key | Unique parent reference |
| BIRTHDATE | Date | Age at admission; DOB removed before transformed/serving output |
| GENDER | Source F/M category in this sample | Subgroup evaluation only, not predictor; no claim of inclusive gender coverage |
| case_id | Generated pseudonym | Masked worklist display; not reversible encryption or clinical identity |
| los_hours | (STOP−START)/3600 for merged stay | Retrospective outcome, never a predictor or active-worklist value |
| prior_admissions_365d | Earlier merged admissions in preceding 365 days | Strictly earlier start; excludes same-instant/future starts |
| service_line | Description-based proxy | Surgical / rehabilitation / womens / general inpatient; not a real department |

ZIP contains other CSVs; they are not loaded. Source costs, diagnoses, names, addresses, contacts, ZIP codes and insurance fields are not used. The curated SQLite table contains operational fields and pseudonyms, not names, DOB or source UUIDs. Pseudonyms are minimum-necessary educational identifiers, not a deidentification guarantee for real patient data.

## Quality and cohort flow

53,346 raw → 53,346 valid; zero rejected and zero duplicate encounter IDs in this source. Known class counts: wellness 19,106; ambulatory 18,936; outpatient 9,003; urgentcare 2,373; emergency 2,090; inpatient 1,838. Missing timestamp, invalid ordering, unknown category, missing key and orphan references are rejected with reason records; duplicate IDs are counted and deterministically retain the first valid sorted row. Conflicting duplicate IDs need additional reconciliation before production use.

Overlapping/touching inpatient records are united per patient. The 1,838 source encounters become 1,696 stays; 142 source intervals are consolidated. All 1,696 remain in transformed Parquet. Three merged intervals exceed 90 days, including one approximately 55 years long (485,164.67 hours). Flagged IDs/durations are recorded separately and excluded from operational/model serving, leaving 1,693 stays. This is a transparent analytical review rule, not clinical invalidity, winsorization or a claimed general standard. No source records are deleted. Required operational data yield 15,084 zero-filled daily service rows (3,771 dates × 4 proxies).

## Bias, leakage and interpretation

The source models a synthetic population with generator-specific repeated durations and an old snapshot. It is neither a hospital census nor representative clinical evidence. It spans multiple organizations but has no measured occupied/available beds. The app aggregates the synthetic cohort across organizations: denominator capacity is user-assumed. Subset occupancy is not a utilization estimate for any hospital. Mapping service from retrospective descriptions is acceptable for descriptive grouping only; service/diagnosis codes are excluded from model features.

The 90-day holdout rule uses completed duration and therefore retrospectively selects the analytical cohort. Even admission-time feature filtering cannot remove this selection bias. Evaluation applies only to completed synthetic stays within that rule; prospective validation and a clinically reviewed long-stay policy are required before any operational deployment. Birthdate accuracy, historical synthetic coding and incomplete follow-up further limit interpretation.

Temporal cutoffs prevent training on outcomes after the next evaluation period. One boundary-spanning stay is excluded from the split. Primary evaluation includes returning patients; a separately refitted patient-disjoint sensitivity is reported. Model calibration is imperfect and subgroup differences are not fairness certification. Do not use outputs for diagnosis, treatment, actual discharge, patient prioritization or admission denial.

## Retention

For this educational project, retain public raw archive and immutable curated snapshots through assessment, then review after 90 days; remove unneeded copies through the system trash after confirming no required snapshot is referenced. Retain code, checksum and source attribution for reproducibility. Keep token private, exclude secrets/environments/data from Git, and never replace this source with real patient data without a separate governance review.
