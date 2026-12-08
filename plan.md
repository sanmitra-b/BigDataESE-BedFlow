# Group 8 Hospital Operations Analytics Project Plan

## Project and team

Project 8: Hospital Operations Analytics — Demand, Bed Occupancy and Length of Stay.

Members: SPOORTHI K S NADIG, BRUNDA N, SWATHI M, KATHIRAVAN A, SANMITRA BHATTACHARYA.

Source brief: `/home/sanmitra/Downloads/ESE 1 - Big Data Analytics Industry Projects 50 Marks.docx`.

Goal: deliver a working, laptop-friendly operational decision-support application, reproducible Spark pipeline, justified model or decision rules, tests, evidence and a 15–20 page report matching the earlier submission style. This is an educational prototype, not a clinical tool.

## Working principles

- Use publicly accessible synthetic hospital data with verified source and licence; do not use credentialed MIMIC data or real patient identifiers.
- Preserve raw source files locally; curate only necessary operational fields and pseudonymous IDs.
- Label synthetic records, occupancy proxies, assumed capacity and scenario results wherever shown.
- Restrict prediction features to information available at the stated prediction time; use chronological and patient-aware evaluation where feasible.
- Compare a meaningful baseline with a model and report poor results and subgroup limitations honestly.
- Use actual execution logs and tested UI evidence; never invent measurements, approvals, contributions or outcomes.
- Keep the checklist updated after every completed stage. Record blocked or externally pending deliverables separately.

## Stage 1 Proposal and acceptance criteria

1. Confirm the Group 8 brief and map every deliverable to the 50-mark rubric.
2. Prepare the business case, stakeholders, at least 6 functional and 4 non-functional requirements, user stories and measurable acceptance criteria.
3. Select a feasible public synthetic source; verify licence, size, schema and coverage.
4. Define at least 8 KPIs and 5 analytical questions, model target, evaluation protocol, privacy safeguards and UI sketch.
5. Provide a proposed four-role allocation with a fifth member sharing integration/documentation. Treat this as a proposal, not a claim about work already performed.
6. Create a proposal for the handbook approval gate. Instructor approval is external and must not be marked obtained without evidence.

## Stage 2 Reproducible data engineering

1. Inspect the existing Hadoop/Spark environment and create an isolated project workspace.
2. Download and checksum the selected data; record provenance, licence and source retrieval details.
3. Implement raw → validated → transformed → curated layers with explicit schemas, quality checks, quarantine rules, metrics and failure handling.
4. Use substantive PySpark/Spark SQL for encounter processing, daily admissions/discharges, length of stay, occupancy proxies and analytical marts.
5. Persist curated Parquet plus lightweight application-serving tables and status metadata. Verify repeated runs.

## Stage 3 Analytics and decision support

1. Implement and validate the KPI definitions and analytical questions.
2. Train an admission-time operational LOS-band model if the source supports valid labels and sample size; otherwise document the limitation and implement defensible decision rules.
3. Compare a baseline, report calibration and subgroup performance where meaningful, and explain errors and leakage safeguards.
4. Add a transparent assumed-capacity/discharge-delay scenario, labelled as an operational scenario rather than observed occupancy or causal savings.

## Stage 4 Frontend product

1. Build a usable dashboard for a hospital operations coordinator.
2. Include date/service filters, demand and occupancy-proxy trends, LOS analytics, a prioritised discharge-planning worklist, explanations and explicit limitations.
3. Expose data freshness, quality status, model evaluation and scenario assumptions.
4. Verify that the frontend consumes the actual curated outputs; protect the local app and avoid external exposure.

## Stage 5 Testing and operational readiness

1. Add transformation unit tests, data-quality tests, pipeline-to-UI integration tests and user acceptance scenarios.
2. Test empty inputs, malformed timestamps, duplicates, failed runs and missing curated assets.
3. Provide architecture, runbook, privacy/security rules, retention, failure modes, compute/cost estimate and roadmap.
4. Create a local Git repository with meaningful implementation milestones, without credentials or data accidentally committed. Remote publication requires a destination and permission.

## Stage 6 Submission and demonstration

1. Produce a 15–20 page report in the previous report style, with Group 8 details and all ten required report sections.
2. Include source code, pinned dependencies, dataset card, generator/source retrieval instructions, outputs, tests, logs and UI/terminal evidence.
3. Provide a 5–8 minute demonstration script and individual viva preparation for all members; record an actual demonstration video if available recording tools support it.
4. Render and inspect every report page, verify the final package and audit all rubric items.
5. Identify remaining human/external actions accurately: instructor approval, individual understanding, live demonstration, classroom upload and remote Git hosting if not configured.

## Progress policy

Stage status and actual evidence will be tracked in `checklist.md`. Decisions and material deviations from this plan will be recorded there before moving on.

## Source-quality decision before final operational publication

Initial profiling of merged stays found three intervals over 90 days, including one lasting decades. Preserve all 1,696 merged stays in the transformed layer. Hold those three flagged intervals out of the curated operational/model cohort under an explicit 90-day analytical review rule; disclose the rule, excluded counts and loss of generalizability in the UI, dataset card and report. Do not describe the rule as a clinical limit or silently cap values. The final curated cohort is expected to contain 1,693 stays; verify this after execution. Admission-time feature rules and temporal splits remain unchanged.
