# Demonstration and individual viva guide

The included MP4 is a genuine automated walkthrough of the running application, with explanatory captions and no narration. Its verified duration is 6 minutes 40.52 seconds. It does not claim to show students presenting. Use the following script for your own narrated or live team demonstration if required. Never display the private login token.

## Suggested six-minute live presentation

| Time | Action | Explain |
|---|---|---|
| 0:00–0:40 | Overview and team introduction | Hospital coordinator's decision, synthetic/non-clinical scope and eight KPI cards. |
| 0:40–1:20 | Select General inpatient, then reset All | Shared curated snapshot, date/service filters and assumed capacity. |
| 1:20–2:00 | Stay patterns | Completed LOS versus clipped bed-hours, mean/median/tail and normalized weekday rates. |
| 2:00–2:40 | Replay 2018-04-24 | Active cases at midnight, hidden future outcomes, elapsed state versus admission estimate. |
| 2:40–3:20 | Mark reviewed | Rule/model review reasons; session-only interaction, never automatic discharge. |
| 3:20–4:00 | Capacity lab, delay 0 then 24 hours | Zero identity, interval re-union, 5,232.5 additional bed-hours; scenario, not forecast. |
| 4:00–4:40 | Model evaluation | Chronological splits, validation selection, baseline and lower accuracy despite higher macro-F1. |
| 4:40–5:20 | Calibration and subgroups | 72 missed positives, 47 returning patients, disjoint sensitivity and zero young-adult recall. |
| 5:20–6:00 | Data/governance and files | 1,696 preserved versus 1,693 serving stays, three flags, tests, source/runbook and limitations. |

Assign sections using the proposed roles, but prepare every member to explain all components. If asked, run `bash scripts/run_pipeline.sh` and `.venv/bin/python -m pytest -q`. Explain that Spark local[4] is not a YARN submission. A sparse empty filter and zero-delay scenario make useful correctness demonstrations.

## Viva questions and answers

1. **Why Synthea?** Public synthetic data avoids real patient access restrictions; results do not establish clinical validity.
2. **What substantive Spark work occurs?** Patient windows identify interval islands; grouping merges them; date expansion and overlap aggregation create daily marts.
3. **Why not count raw inpatient records?** Overlapping encounters would double-count one person. Union reduces 1,838 source records to 1,696 stays.
4. **Why hold out three stays?** Extreme intervals distort pressure. They are preserved, flagged and excluded under a disclosed 90-day analytical rule—not a clinical standard. This introduces retrospective selection bias.
5. **Why occupancy proxy?** No observed staffed-bed denominator exists. Ten beds is an assumption, and the cohort spans organizations.
6. **What is the target?** Completed merged LOS strictly greater than 24 hours. Exactly 24 hours is negative. This is not readmission or clinical risk.
7. **How is leakage limited?** Use admission age/calendar and strictly earlier admissions only. Exclude final LOS, STOP, costs, diagnoses, retrospective codes and IDs. Respect label cutoffs.
8. **Why chronological splitting?** Future outcomes must not train an earlier prediction. One boundary-spanning record is excluded.
9. **Can patients recur across splits?** Yes: 47 in the primary test. A separate refit removes all test patients from development, leaving 970 rows and zero overlap.
10. **Why is baseline accuracy higher?** Positive prevalence is 71%; always-positive predictions get high accuracy but weak class discrimination. Macro-F1 exposes that weakness.
11. **How many model errors?** TN 67, FP 9, FN 72, TP 114 at threshold 0.5. Low scores cannot safely rule out longer stays.
12. **Are probabilities calibrated?** Not sufficiently. ECE is 0.167 and middle bins underpredict. No test-fitted correction or clinical-risk claim is made.
13. **Why suppress small groups?** Fewer than 20 cases is unstable. A single-class group cannot estimate two-class discrimination even with perfect accuracy.
14. **Is the scenario causal?** No. It mechanically extends STOP and re-unions intervals. It does not estimate an intervention effect or savings.
15. **What happens on failure?** Save failure metadata, preserve the old current pointer and serving data. Missing data returns 503.
16. **Why was determinism corrected?** Stable row order and single-thread forest accumulation prevent last-bit parallel differences; repeated output hashes now match.
17. **What testing is absent?** No clinical UAT, penetration/load testing or production certification. Some bad-row tests target the validator only; conflicting duplicates need review.
18. **What business value is established?** A traceable teaching and human planning workflow, not measured patient benefit or financial ROI.
19. **What does the token provide?** Restricted local demo access—not enterprise identity, roles, TLS or an audit system.
20. **What remains?** Faculty approval, actual team contribution review, student narration if required, live viva and Classroom upload. Source is published at https://github.com/sanmitra-b/BigDataESE-BedFlow.

## Practise these small changes

Change assumed beds from 10 to 5 and explain why only percentages change. Run zero delay and verify zero additional hours. Select a sparse service/date and explain null LOS. Locate the model allowlist. Explain [START, STOP) at midnight. Trace a case without revealing its eventual outcome. Never silently change the quality threshold or temporal cutoffs to improve displayed results.
