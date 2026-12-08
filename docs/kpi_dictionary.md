# KPI dictionary and semantics

Default window: inclusive date controls 2018-01-01 through 2020-04-28, internally [2018-01-01 00:00Z, 2020-04-29 00:00Z), 849 calendar days. Service filter defaults All. Beds default 10, explicitly assumed. Only the curated ≤90-day synthetic stay cohort is included.

| KPI | Definition / denominator | Interpretation |
|---|---|---|
| Admissions | Count merged stays START within window | Distinct starts, not raw encounter count |
| Discharges | Count merged stays STOP within window | Distinct completed stops |
| Mean LOS hours | Mean (STOP−START) for stays discharged in window | Full stay duration, not clipped period hours |
| Median LOS hours | Median of same completed-stay cohort | Robust central duration |
| p90 LOS hours | NumPy linear 90th percentile, same cohort | Tail descriptive statistic, not a clinical limit |
| Bed-hours | Sum patient interval-union overlap with selected window | Clip both boundaries; zero activity days retained |
| Mean bed-equivalents | Bed-hours / (24 × calendar days) | Average cohort concurrent-use proxy |
| Occupancy proxy % | 100 × bed-hours / (24 × calendar days × assumed beds) | Not official hospital occupancy; may exceed 100% with small assumed capacity |
| Peak midnight census | Max daily count START ≤ 00:00Z < STOP | Point-in-time, not daily peak concurrency |
| >24h percentage | 100 × completed stays LOS >24 / completed stays | Exactly24h is negative; not “readmission risk” |
| Macro-F1 | Mean class-wise F1 on chronological held-out test | Balances both classes; threshold fixed0.5 |
| Brier | Mean (probability−actual)^2 on held-out test | Lower better; imperfect probabilities remain |

Completed LOS and period bed-use use deliberately different cohorts. A stay starting before the selected period can contribute bed-hours and a discharge but not an admission. In this default slice start/stop counts happen to match; do not assume that identity generally. Zero completed stays yield null LOS, not zero-duration evidence.

Weekday chart divides admissions by all calendar instances of each weekday, not only active days. Histogram bins are [0,24), [24,25), [25,26), [26,48), [48,72), [72,168), [168,∞); first label is “<24h”, while the binary target is strictly >24h. Daily rows sum by service after interval merging; earliest representative service wins for a merged stay. No source department capacity is available.

Scenario: add chosen0–48h to every selected STOP, re-union per patient, clip to selected window. Zero delay must equal baseline; added delay cannot reduce bed-hours. A scenario is not an inferred intervention effect, demand forecast or forecast staffing plan.
