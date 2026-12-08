# Architecture and operations runbook

## Data flow

```text
Official public Synthea CSV ZIP (checksum / immutable raw)
  -> Python header, foreign-key, timestamp/category validation + quarantine reasons
  -> PySpark typed validated Parquet (53,346 records)
  -> Patient window / interval islands / merged inpatient stays (1,696)
  -> Preserve transformed Parquet + separately flag >90-day review intervals (3)
  -> Curated operational cohort (1,693) + admission-time features
  -> Spark date expansion / half-open overlap / daily service aggregates
  -> Chronological baseline + logistic + random forest; held-out evaluation
  -> Ordered CSV, Parquet, model, SQLite, quality/provenance/metrics manifest
  -> Atomic current.json success pointer
  -> Token-gated loopback Flask API -> offline Plotly dashboard / CSV export
```

Spark performs partitioned patient window operations, interval-island aggregation, sequence/explode day expansion and groupBy aggregations. pandas/scikit-learn operate only on the small merged-stay table. SQLite serves the app without launching Spark for each UI action. It is an intentional laptop-scale architecture, not distributed YARN deployment. HDFS and YARN configuration are untouched. Production scaling would keep Spark transformations on partitioned distributed Parquet, use a proper serving database, and move training/feature materialization off the driver once the merged cohort is large.

## File contracts

`data/raw/`: original public ZIP plus source/terms/checksum metadata. `data/runs/<UTC-run-id>/`: validated Parquet, all transformed stays, curated daily Parquet, stable CSVs, flagged interval list, quarantine reasons, saved model/test predictions/model_metrics, immutable serving SQLite and physical plan. `data/curated/current.json`: only successful snapshot metadata and pointer. `logs/`: pipeline stdout, test/JUnit, repeatability, timing and app logs. `evidence/`: actual analysis, repeatability, browser UAT, screenshots and genuine automated demonstration. Generated content and token are excluded from Git. No hard-coded run ID is needed in the app.

## Start, rebuild and stop

Follow README from the project root under hadoop. Run `bash scripts/run_pipeline.sh` before the app's first use. `bash scripts/run_app.sh` binds only127.0.0.1:5088, debug off. The app reads the current snapshot on each API call and can use a newly published successful run without restart. Avoid concurrent data rebuilds: an advisory lock rejects a second pipeline writer. Press Ctrl+C on the app terminal to stop only the project; do not stop Hadoop daemons unnecessarily.

After each build, inspect pipeline status and quality counts, run pytest, run the audit and browser UAT, then record an acceptance snapshot. A source change is a new data version requiring review, not permission to overwrite the source checksum. Preserve the old successful snapshot until the new one passes. The repeatability check compares ordered stays/daily/predictions/metrics hashes; nondeterministic metadata such as runtime and Spark application ID are deliberately excluded.

## Failure handling

| Symptom | Safe diagnosis and recovery |
|---|---|
| Download/HTTP/checksum failure | Inspect saved provenance and official source URL. Retain the existing raw archive and serving pointer. Retry network errors; review genuine new data versions explicitly. |
| Missing source columns or duplicate patient keys | Fail build before publication. Check source schema; fix versioned mapping and tests, not source rows in place. |
| Invalid encounter rows | Inspect `quarantine.json` counts/reasons; no rejected names/addresses are logged. Resolve source quality and rebuild. |
| Overlap or giant interval | Inspect transformed/flagged outputs. Preserve original; document any policy change and cohort effect before new publication. |
| Spark Java gateway failure | Check compatible JAVA_HOME, Java version and Python executable; use launch script. Do not replace Hadoop Java globally. |
| Concurrent build rejected | Let the current writer finish; investigate only the project's lock/process. Do not delete unrelated PID files. |
| Failed transformation/training | `last_failure.json` records stage exception and failed status; old current pointer remains. Incomplete run directory is not served. Fix cause, rerun, retain failure log. |
| Missing manifest/database | API returns503/not_ready. Rebuild, or restore the entire prior successful run plus matching current pointer from backup. Never mix manifests and tables. |
| Port5088 busy | Check `ss -ltnp` and use existing BedFlow instance or stop its own terminal with Ctrl+C; do not kill unrelated processes. |
| Invalid filter/empty selection | API400 for invalid bounds; UI empty-state for valid empty cohort. No divide-by-zero or invented values. |

## Privacy and security

Source is entirely public synthetic data. Minimum field selection, hash-derived pseudonyms, no names/DOB/contact in serving, read-only parameterized SQLite and masked outcome-free active cases enforce the educational privacy boundary. The private local token has0600 mode, session cookie HttpOnly/SameSiteStrict, host allowlist, no-store dynamic responses and framing/nosniff headers. No external analytics/CDN requests are needed. Serving data and joblib must come from this trusted build; never load untrusted pickle/joblib artifacts. Local token authentication is not enterprise identity, role separation, encrypted storage, TLS, audit logging or a penetration test. Flask's development server is intentionally restricted to loopback and must not be exposed on0.0.0.0.

## Monitoring and retention

At every run inspect source checksum, rows/rejections/duplicates, class proportions, flagged intervals, missing ages, pipeline duration, snapshot freshness and model split counts. Trigger review for source hash drift, unexpected rejections, operational cohort changes, missing model class, stale snapshot or API errors. Changes in missingness, feature distributions, calibration or subgroup support need investigation before any model replacement; no production drift service is claimed. Raw archive/snapshots remain through marking; review/delete unneeded copies after90days. Keep code and provenance, protect token and never include it in a backup for sharing.

## Resources and cost assumptions

Executed Spark local[4],4 shuffle partitions, default1GiB driver heap; Python/scikit-learn local, random forest200trees/maxdepth5/minleaf10 with single-thread deterministic accumulation. SourceZIP8.6MiB;53kencounters fit this laptop. Full runs take roughly18seconds on this shared machine; use actual manifest for precise latest observation. API timing measures30 sequential warm requests, not concurrency or hospital latency. No paid API/cloud charge was incurred; compute already exists. If a planning tariff of ₹10/kWh and50W active power were assumed, a20second run would cost about₹0.0028 in electricity, excluding laptop purchase, networking, staff time and idle power. This is an illustrative assumption, not a metered bill or ROI estimate.

## Roadmap

1. Faculty/team review, longer-stay adjudication, explicit conflicting-duplicate handling and a data-quality policy register.
2. Larger/versioned synthetic cohort; patient-grouped temporal backtesting, uncertainty, subgroup support and validation-only calibration/threshold tuning.
3. Demand forecasting as a stretch goal with rolling-origin baseline/backtesting; no forecast is implemented or claimed in this release.
4. Only with institutional authorization: actual staffed-bed denominator, department mapping, role-based access, encrypted audit storage, clinical governance and external/prospective evaluation.
