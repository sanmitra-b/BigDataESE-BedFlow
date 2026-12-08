# Analytical findings

All answers use actual `evidence/analysis_audit.json` and the saved `model_metrics.json`, not invented hospital statistics. Default scope is2018-01-01 through2020-04-28, All service proxies,849calendar days,10assumed beds. The ≤90-day review-selected synthetic cohort is not an entire hospital.

## 1. Which days and services face pressure?

262merged admissions/discharges contribute8,436.93bed-hours,0.414mean bed-equivalents and4.141%occupancy proxy at10assumed beds. Peak midnight census is4;2018-04-24 is the latest date tied for that peak. The latest busiest admission day is2019-04-20 with3starts; ties are resolved by latest date, so neither is claimed unique. General inpatient proxy contributes213admissions and7,232.37bed-hours,85.72%ofperiod bed-use. This supports drilling into that proxy in the demonstration, not staffing an actual department.

## 2. Which patterns associate with longer stays?

Mean completed LOS32.20h, median24.40h, p9027.00h. A right tail lifts the mean above the median. General inpatient proxy has mean33.95h, median24.45h, n213; rehabilitation24.00h,n25; surgical25.94h,n12; womens24.44h,n12. Both small12-staygroups need caution and cannot support general conclusions. Age40–64 has mean38.36h,n135 compared with65+27.27h,n58,18–39 24.37h,n42 and0–17 24.16h,n27. These are synthetic associations, not causal effects of age or service. Model associations rank prior365-day admissions, age and admission hour highest; importances do not explain an individual patient's clinical condition.

## 3. Which weekday has higher normalized demand?

Saturday47starts/121calendar Saturdays =0.388admissions per day, versus Wednesday32/121=0.264. Rates include zero-activity days; raw weekday totals alone have unequal denominators. The old sparse synthetic snapshot cannot establish a seasonal hospital schedule or a future demand forecast.

## 4. Does the model improve and where does it fail?

Valid target is completed LOS>24h, not readmission. Train1352, validation78, test262; one boundary-spanning stay is excluded so labels are available before the next period. Prior baseline, logistic and random forest are compared on validation. Random forest validation macro-F10.572 beats logistic0.548; selected without test tuning, then refitted on development. Fixed0.5 threshold.

On262test stays (186positive), random forest macro-F10.681 vsbaseline0.415; ROC-AUC0.837vs0.500; PR-AUC0.927vs0.710; Brier0.187vs0.207(lowerbetter). Accuracy0.691 is belowbaseline0.710. ConfusionTN67,FP9,FN72,TP114; precision0.927,recall0.613. Missing72longer stays means a low probability cannot safely rule out planning needs. The baseline flags everyone, yielding100%recall but no useful class discrimination.

47patients appear in both development and chronological test; returning patients are permitted but IDs are not predictors. Refit after excluding all testpatients leaves970trainingrows and0overlap: testmacro-F10.667,ROC-AUC0.782,Brier0.201. This is a sensitivity check, not another tuning target. Primary patient-cluster bootstrap200repetitions gives macro-F195%interval0.569–0.747andROC0.743–0.903. Dependence and smallsample uncertainty are material.

Calibration ECE0.167: the0.4–0.6bin hasmean predicted0.458vsobserved0.768,n69. The0.6–0.8bin is0.714vs0.913,n103. Predictions understate this cohort's frequency; no calibration correction fitted to testlabels is allowed. Fsubsetn144hasrecall0.519vsMsubsetn118recall0.744. Age18–39has0recallamong16positives; age0–17recall0.111among9positives. These are review warnings, not proof of inherent group differences or fairness. Service subgroupsn<20are suppressed. Rehabilitationn25has0positiveoutcomes, soROC/PR are undefined; macro-F11there does not establish positive detection ability.

## 5. What does discharge delay change?

Adding24hours to each discharge and re-unioning patient intervals changes bed-hours from8,436.93to13,669.43: +5,232.50h, about62.02%. At10assumed beds the proxy rises4.141%→6.709%. At5beds baseline percentage doubles without changing observed data. Zero-delay reproduces the baseline. Addedhours are below262×24because overlaps/boundaries are consolidated. This is an assumption-based stress scenario; reversing it is not a measured savings estimate or an evidence-based discharge policy.

## 6. Which cases need an operational review in replay?

2018-04-24 00:00UTC has4active synthetic stays. Two receive review flags: one has elapsed268.8h even though its admission-time probability is37.8%; another has elapsed23.3h and probability82.2%. The two remaining cases are routine review. These distinct reasons show why observed elapsed state and an admission estimate must not be conflated. Eventual discharge/LOS are hidden. Session-only “Reviewed” is a demo interaction, not a retained audit record.

## 7. Which quality choice changes interpretation?

Three extreme source intervals are preserved in transformed data but excluded from curated operational/model serving under the disclosed90-day analytical review policy. Source maximum485,164.67h would otherwise dominate occupancy. This makes the dashboard more interpretable but retrospectively narrows its scope; it does not establish prospective model validity. Report both1696preserved and1693serving counts and do not suppress this decision.

## Business recommendation

Use this product for a reproducible teaching walkthrough: inspect general inpatient proxy pressure, compare medians/tails, review flagged historical cases, and stress explicit delay/capacity assumptions. Do not optimize real beds, discharge patients, claim clinical readmission performance or financial ROI. Any real deployment needs actual bed denominators, authorized linkage, approved long-stay policy, meaningful labels, contemporary external data and prospective human-centered evaluation.
