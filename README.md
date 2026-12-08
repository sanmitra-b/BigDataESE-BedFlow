# BedFlow — Group 8 Hospital Operations Analytics

An executed, local educational product for a hospital operations coordinator. It turns the public Synthea sample into demand/LOS/bed-use **proxies**, an admission-time one-day LOS-band model, a historical planning worklist and a discharge-delay scenario. It is not a live hospital, clinical predictor or discharge recommendation.

Team: SPOORTHI K S NADIG; BRUNDA N; SWATHI M; KATHIRAVAN A; SANMITRA BHATTACHARYA.

Published source repository: https://github.com/sanmitra-b/BigDataESE-BedFlow (branch `main`). Generated reports, evidence archives and video remain separate submission artifacts; they are not committed to this source repository.

## Dashboard screenshots

Genuine browser captures of the running local application, using the public synthetic cohort. These show historical observations, calculated proxies, educational predictions and explicit scenarios—not live hospital data or clinical recommendations.

### Operations overview

Eight KPI cards and linked demand/bed-use trends, with date, service-proxy and assumed-capacity filters.

![BedFlow operations overview showing 262 admissions, 262 discharges, 24.4-hour median LOS and a 4.1% occupancy proxy at ten assumed beds](docs/images/operations-overview.png)

<details>
<summary>Stay patterns — LOS distribution and weekday demand</summary>

Completed-stay LOS and admissions per calendar weekday, with service-proxy comparisons.

![Stay patterns dashboard showing the completed-stay LOS distribution, normalized weekday demand and service-proxy summary](docs/images/stay-patterns.png)

</details>

<details>
<summary>Planning worklist — historical replay and review reasons</summary>

Masked active cases at a selected replay date. Eventual discharge and final LOS are withheld; review flags never authorize clinical action.

![Historical planning worklist showing four masked synthetic cases, elapsed stay, admission-time estimates and human-review reasons](docs/images/planning-worklist.png)

</details>

<details>
<summary>Capacity lab — explicit discharge-delay scenario</summary>

A hypothetical 24-hour added discharge delay increases selected-cohort bed-hours from 8,436.9 to 13,669.4 after patient intervals are re-merged. This is not a forecast or causal savings estimate.

![Capacity scenario comparing baseline bed-hours of 8436.9 with 13669.4 under an assumed 24-hour discharge delay](docs/images/capacity-scenario.png)

</details>

<details>
<summary>Model evaluation — baseline, held-out metrics and calibration</summary>

The chronological test comparison reports improved macro-F1 but lower accuracy than the prior baseline, alongside calibration and model-association charts.

![Model evaluation showing chronological train-validation-test counts, prior baseline versus random forest metrics, and calibration and feature-association charts](docs/images/model-evaluation.png)

</details>

<details>
<summary>Data and governance — provenance, quality and responsible use</summary>

The source-to-serving cohort is visible: 1,696 merged stays are preserved, while three extreme intervals are flagged and held out under the disclosed analytical review rule, leaving 1,693 serving stays.

![Data governance page showing source and curated row counts, three flagged intervals, snapshot provenance and non-clinical privacy safeguards](docs/images/data-governance.png)

</details>

## What is included

- `plan.md`, `checklist.md`: initial plan and evidence-backed progress.
- `src/`: raw retrieval, validation, Spark interval union and marts, model and read-only serving.
- `app.py`, `templates/`, `static/`: token-gated Flask dashboard with offline charts.
- `tests/`: unit, data-quality, integration, failure and browser acceptance tests.
- `scripts/`: pipeline/app launchers, measured analysis audit and repeatability check.
- `docs/`: proposal, dataset card, KPI dictionary, acceptance matrix, architecture/runbook, analysis, demo/viva, AI/contribution disclosure and selected genuine UI screenshots in `docs/images/`.
- Separate submission files contain the report, actual results/evidence, local Git bundle and genuine demonstration video. Raw ZIP, virtual environment and private token are not in Git/source archive.

## Run now on this machine

The complete runtime is installed under the **hadoop** account at `/home/hadoop/group8-hospital-operations`. Spark runs `local[4]`, not on YARN; this satisfies the laptop-friendly brief and does not alter Hadoop/HDFS configuration.

```bash
sudo -iu hadoop
cd /home/hadoop/group8-hospital-operations
bash scripts/run_pipeline.sh
.venv/bin/python -m pytest -q --junitxml=logs/tests.xml
bash scripts/run_app.sh
```

Open `http://127.0.0.1:5088` in the browser on this computer. If the app is already running, use the existing browser page; do not start a second copy on the same port. To retrieve the local token, open a **separate private terminal** as hadoop:

```bash
cd /home/hadoop/group8-hospital-operations
cat .local_token
```

Paste it into the login page. Do not photograph, share, commit or include the token in your submission. It is local demo access, not production authentication. On the app terminal press Ctrl+C to stop only BedFlow. Hadoop services need not be stopped to stop this project.

## Fresh installation on another machine

Use Python 3.10–3.12 with venv support and Java 8/11/17 compatible with Spark 3.5.5. This tested system uses Python 3.12.14 and Java 8. Keep JAVA_HOME correct for your installation.

```bash
cd group8-hospital-operations
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
bash scripts/run_pipeline.sh
.venv/bin/python -m pytest -q
bash scripts/run_app.sh
```

The first pipeline run downloads the 8,982,431-byte public archive and records its SHA-256. Internet is required only for installation and first download. The offline Plotly asset is included. The download must match `4194b18c11eaedcf0d5d5dd448d8ac9661f14381e2ef9f109215dc42266cd38a`; subsequent source changes fail verification against saved provenance. Review changes deliberately; do not delete provenance to bypass a mismatch.

If `python3 -m venv` fails because your distribution lacks venv support, install the appropriate distribution package through your administrator, or use an existing compatible Python runtime. Do not replace system Python. No cloud service, GPU, Kafka, Docker or paid API is required.

## Other verified commands

Run these from the project root, with the app running for audit/browser commands:

```bash
.venv/bin/python -m scripts.audit
export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
export PYSPARK_PYTHON="$PWD/.venv/bin/python"
export SPARK_LOCAL_IP=127.0.0.1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
.venv/bin/python -m scripts.repeatability
```

Optional genuine browser tests/recording need Node and Playwright:

```bash
npm install
npx playwright install chromium
export BEDFLOW_ROOT="$PWD"
npm run test:browser
npm run record:demo
```

These read the local token internally without printing it. Browser recording lasts six minutes and captures the real app with explanatory captions; it is an automated walkthrough, not a recording of students presenting. `BEDFLOW_BROWSER` may point to a compatible installed Chromium. An MP4 version is included separately; the script creates WebM. Do not run a recording against real patient data.

## Results and important limitations

53,346 validated encounter records, 1,838 inpatient encounters, 1,696 merged patient stays. Three extreme intervals over a disclosed 90-day **analytical review** rule are preserved in transformed data and held out of operational/model serving, leaving 1,693 stays. This is not a clinical threshold. Data span many organizations and years; there is no observed bed-capacity denominator. Service labels are description-derived proxies, not hospital departments.

Held-out test: 262 stays from 2018 onward, 186 over 24h. Random forest macro-F1 0.681 versus prior baseline 0.415; accuracy 0.691 versus 0.710; ROC-AUC 0.837; Brier 0.187 versus 0.207. Calibration/subgroups reveal weaknesses. No real-world benefit, clinical validity, readmission performance or causal financial saving is claimed. Read `docs/analysis.md` and `docs/dataset_card.md` before interpretation.

## Submission and remaining human actions

Read `docs/submission.md`. The source repository is published. Instructor proposal approval, Classroom upload, team live demonstration and individual viva remain human/external actions. A prepared proposal is not proof of approval. Roles in the report are proposed, not fabricated contribution claims. AI assistance is disclosed in `docs/ai_and_contributions.md`.

## Source and attribution

Public sample: https://synthetichealth.github.io/downloads.html. Dictionary: https://github.com/synthetichealth/synthea/wiki/CSV-File-Data-Dictionary. The sample page permits unrestricted secondary use and asks for citation; Synthea software is separately Apache-2.0. Cite Walonoski et al. (2018), *Synthea: An approach, method, and software mechanism for generating synthetic patients and the synthetic electronic health care record*, DOI 10.1093/jamia/ocx079. Third-party packages retain their own licences. The vendored Plotly JavaScript retains its licence header.

## Optional report authoring

Application execution does not require report-authoring packages. `scripts/build_report.py` additionally needs python-docx and Pillow and the user’s retained Ex7 DOCX template (SHA-256 recorded in artifact.md). Set `BEDFLOW_REPORT_TEMPLATE` to that file and `BEDFLOW_REPORT_EVIDENCE` to an evidence folder containing manifest.json, analysis_audit.json, repeatability.json and evidence/ui screenshots. It rebuilds the report; render/inspect all pages before replacing the delivered DOCX. The reference template is not redistributed in the source archive. The delivered video’s verified duration is 6 minutes 40.52 seconds, within the required 5–8 minutes.
