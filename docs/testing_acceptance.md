# Tests and acceptance record

Executed on this project's real Hadoop-user runtime. Final pytest count47; browser checks10. Saved artifacts: `logs/tests.xml`, `logs/tests.log`, `evidence/browser_uat.json`, `evidence/analysis_audit.json`, `evidence/repeatability.json`. Re-run after modifications; these are current observations, not promises of universal robustness.

| Requirement | Evidence / result |
|---|---|
| F1 repeatable source build | Source checksum, success manifest, real second build and comparison of ordered numerical artifacts |
| F2 reject invalid input | Parameterized transformation tests for missing ID/parent, malformed/naive timestamp, nonpositive interval and unknown category; rejection reason contract; real source has0rejections. Duplicate source count0; conflicting-duplicate reconciliation is future work. |
| F3 correct filters | Independent SQL/direct record totals versus serving API; browser service-filter agreement |
| F4 eightKPIs and safeempty | Eight independent audit assertions plus actual raw interval-union reconciliation; browser checks8cards and emptyselection |
| F5 historical worklist | API and browser verify no final discharge, LOS or target in active cases; masked search/session review |
| F6 model vsbaseline | Saved predictions recompute accuracy/Brier; allowlist, labelcutoffs, patient-disjoint0overlap assertions; model page rendered |
| F7 scenarios | Allservice zero-delay identity/monotonicity tests and browser interactive24hcomparison |
| F8 status/reliability | Failure injection confirms old serving pointer survives; missing manifest503; actual provenance UI |
| F9 export | Authenticated CSV response, allowedfields, browser200; no sourceIDs/namefields |
| N1 privacy | Serving schema denylist, worklist outcome guard, raw-only sensitive-like synthetic fields |
| N2 access | Token required for API, invalid tokenrejected, hostallowlist, logout invalidates session |
| N3 integrity | Versioned checksum, stable sort, fixed seed, single-thread RF accumulation, repeatabilityJSON |
| N4 atomic publication | Pipeline failure test and nonblocking writer lock; incomplete runs notserved |
| N5 local latency/usability | Thirty warm HTTP requests p95measured below2s;10browserchecks; no uncaughtJSerrors |
| N6 responsibility | Synthetic/nonclinical banner and proxy/scenario wording, model error/subgroup disclosure |

## Test scope and limits

`test_domain.py`: deterministic pure parsing, validation, intervalunion includingnested/chained/touchingcases, clipping,zero/extradelay, pseudonyms and mapping. `test_actual_pipeline.py`: original ZIP independently parsed/re-unioned, curated hours match, flags counted, zerooverlaps, calendarcomplete, featureprivacy, modelpredictions consistency, scenariocalculations and failed publication. `test_app.py`: realcurated→Flask responses, authentication, filterbounds, exports, error/emptyasset paths, worklist privacy and warm response target. `browser_uat.cjs`: realChromium driving the runningapp.

No claim of production load, security penetration testing, real-user UAT sign-off, cross-platform certification or hospital interoperability. Browser UAT is developer-executed acceptance, not faculty/hospital approval. Some invalid-data cases test the validator rather than rerunning Spark with a mutated fullarchive; this limitation is deliberate and recorded. Failure injection is a controlled unit/integration failure, not killing YARN daemons.

The first repeatability audit correctly detected last-bit floating-point differences in parallel randomforest probability accumulation although classifications/KPIs matched. Final forest usesn_jobs1; rerun/hash evidence must pass before submission. This correction is part of actual debugging, not a hidden failed experiment.
