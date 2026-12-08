"""Build the submission report from the retained Ex7 reference and actual evidence."""
from pathlib import Path
from copy import deepcopy
import json,hashlib,zipfile,re,math,os
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
E=Path(os.environ.get('BEDFLOW_REPORT_EVIDENCE','/tmp/group8-final-evidence'))
REF=Path(os.environ.get('BEDFLOW_REPORT_TEMPLATE','/home/sanmitra/Downloads/Ex 7_ Fault_Tolerance_and_Failure_Management.docx'))
DEST=ROOT/'deliverables';DEST.mkdir(exist_ok=True)
OUT=DEST/'Group8_BedFlow_Comprehensive_Report.docx'
manifest=json.loads((E/'manifest.json').read_text())
audit_file=E/'analysis_audit.json';repeat_file=E/'repeatability.json'
if not audit_file.exists():audit_file=E/'evidence/analysis_audit.json'
if not repeat_file.exists():repeat_file=E/'evidence/repeatability.json'
audit=json.loads(audit_file.read_text());repeat=json.loads(repeat_file.read_text())
assert repeat['status']=='PASS'
m=manifest['model_metrics'];q=manifest['quality'];k=audit['kpis'];timing=audit['api_timing']
TEAM=['SPOORTHI K S NADIG','BRUNDA N','SWATHI M','KATHIRAVAN A','SANMITRA BHATTACHARYA']
assert hashlib.sha256(REF.read_bytes()).hexdigest()=='857aeb43c6d3566e40d9a0f2ab1e653eb1830a14bce0cae235f0c36e5a2ef045'
doc=Document(REF);doc.core_properties.title='BedFlow Hospital Operations Analytics — Group 8';doc.core_properties.author='Group 8';doc.core_properties.subject='ESE1 Big Data Analytics industry project'
title,identity,platform=[deepcopy(p._p) for p in doc.paragraphs[:3]]
table_pattern=deepcopy(doc.tables[0]._tbl);sect=deepcopy(doc.sections[0]._sectPr);body=doc._element.body
for child in list(body):body.remove(child)
body.append(sect)
def insert(node):body.insert(len(body)-1,node)
def replace(node,text):
    ts=node.findall('.//'+qn('w:t'));ts[0].text=text
    for item in ts[1:]:item.text=''
def p(text):return doc.add_paragraph(text)
def h(text):doc.add_heading(text,2)
def page(text):
    paragraph=doc.add_heading(text,1);paragraph.paragraph_format.page_break_before=True
def code(text):
    paragraph=p(text.strip());paragraph.paragraph_format.line_spacing=Pt(11)
    for run in paragraph.runs:run.font.name='Liberation Mono';run.font.size=Pt(9)
def qa(question,answer):
    paragraph=p('');paragraph.add_run(question+' ').bold=True;paragraph.add_run(answer)
def pic(path,caption,width=7):
    global figure
    figure+=1;paragraph=p('');paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER;paragraph.paragraph_format.keep_with_next=True
    shape=paragraph.add_run().add_picture(str(path),width=Inches(width));shape._inline.docPr.set('descr',caption)
    paragraph=p(f'Figure {figure}. {caption}')
    for run in paragraph.runs:run.bold=True;run.font.size=Pt(9)
def table(headers,rows,widths):
    t=doc.add_table(rows=1,cols=len(headers));t.autofit=False
    for column,width in zip(t.columns,widths):column.width=Inches(width)
    for cell,value in zip(t.rows[0].cells,headers):cell.text=str(value)
    for values in rows:
        for cell,value in zip(t.add_row().cells,values):cell.text=str(value)
    for i,row in enumerate(t.rows):
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        if i==0:row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        for j,cell in enumerate(row.cells):
            cell.width=Inches(widths[j]);pr=cell._tc.get_or_add_tcPr()
            source=table_pattern.findall('.//'+qn('w:tr'))[0 if i==0 else 1].findall(qn('w:tc'))[min(j,2)].find(qn('w:tcPr'))
            for item in list(source):
                if item.tag!=qn('w:tcW'):pr.append(deepcopy(item))
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after=Pt(0)
                for run in paragraph.runs:run.font.size=Pt(9.5);run.bold=i==0
    p('')
figure=0
def para(text):return p(text)
def link(label,url):
    p1=p('');rel=doc.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
    hyp=OxmlElement('w:hyperlink');hyp.set(qn('r:id'),rel);r=OxmlElement('w:r');pr=OxmlElement('w:rPr');color=OxmlElement('w:color');color.set(qn('w:val'),'0563C1');pr.append(color);r.append(pr);t=OxmlElement('w:t');t.text=label;r.append(t);hyp.append(r);p1._p.append(hyp)
def shot(n,caption):pic(E/'evidence/ui'/n,caption,width=7)

replace(title,'BedFlow Hospital Operations Analytics')
replace(identity,'GROUP 8\n'+'\n'.join(TEAM))
# Preserve the source metadata run style while using real Word line breaks.
identity_text=identity.find('.//'+qn('w:t'))
identity_run=identity_text.getparent();identity_text.text='GROUP 8'
for member in TEAM:
    identity_run.append(OxmlElement('w:br'))
    text_node=OxmlElement('w:t');text_node.text=member;identity_run.append(text_node)
replace(platform,'Platform: Ubuntu Linux, PySpark 3.5.5, Python and Flask')
insert(title);insert(identity);insert(platform)
p('ESE 1 — Big Data Analytics Industry Project\nProject 8: Demand, Bed Occupancy and Length-of-Stay Analytics\nSubmission prepared: 8 December 2026')
h('1 Executive summary')
p('BedFlow is a working local product for a hospital operations coordinator. It combines a repeatable Spark pipeline, transparent demand and bed-use proxies, an admission-time length-of-stay band model, and a historical planning dashboard. The source is public synthetic data, not real patient records. The product supports educational human review; it never recommends treatment or authorizes discharge.')
p('The executed pipeline validated 53,346 encounters and united 1,838 inpatient records into 1,696 stays. Three extreme source intervals are preserved but held out under a disclosed 90-day analytical review rule, leaving 1,693 serving stays. In the default 2018–2020 slice, 262 admissions contribute 8,436.93 bed-hours. Occupancy is a cohort proxy with assumed capacity, not official hospital utilization.')
p(f'On 262 chronological test stays, random forest macro-F1 is {m["test_model"]["macro_f1"]:.3f} versus {m["test_baseline"]["macro_f1"]:.3f} for the prior baseline. Accuracy is lower than the baseline; calibration and subgroup weaknesses prevent clinical use. Verification passed 47 Python tests, 10 browser checks and four byte-repeatability comparisons.')
p('The deliverables include source, proposal, dataset card, reproducible outputs, genuine application captures, runbook and a six-minute automated demonstration. Faculty approval, remote Git publication and the students’ live demonstration/viva remain external actions; none is claimed complete.')

page('2 Business requirements and scope')
h('2.1 User, pain point and decision')
p('The named user is a hospital operations coordinator or bed-management analyst. In the illustrative current workflow, encounter extracts are inspected separately and daily activity and stay duration are calculated manually. The decision supported here is which historical dates/service proxies deserve closer demand review and which active synthetic cases warrant an operational planning discussion.')
p('The product brings data quality, interval-based activity, model limitations and a review list into one traceable local workspace. Its value is a repeatable analytical workflow, not a demonstrated reduction in waiting time, staff workload, cost or patient harm. No hospital trial or benefit measurement was performed.')
table(['Stakeholder','Need and boundary'],[['Operations coordinator','Filter demand and planning flags; remain responsible for human review.'],['Data analyst / engineer','Rebuild trusted snapshots, trace quality decisions and diagnose failures.'],['Faculty / reviewers','Inspect source, baseline, genuine outputs, tests and individual understanding.'],['Patients / clinicians','No real patient data or clinical action is in scope.']],[2.0,5.0])
h('2.2 Scope and non-goals')
p('In scope: historical synthetic encounters, UTC data validation, merged inpatient intervals, daily service-proxy marts, completed LOS, one-day LOS-band evaluation, replay worklist, CSV export and explicit discharge-delay/capacity assumptions. The brief permits LOS-band prediction instead of readmission; this project chooses that valid alternative.')
p('Out of scope: live hospital integration, observed staffed-bed capacity, real department mapping, clinical readmission prediction, diagnosis/treatment, automatic discharge, production authentication, proven fairness and causal savings. A demand forecast is a stretch roadmap item, not an implemented claim.')
h('2.3 Proposal gate and execution boundary')
p('The proposal is included in docs/proposal.md with dataset feasibility, questions, KPIs, architecture, roles and risks. Instructor approval has not been recorded. Implementation proceeded as an educational prototype at the user’s request; this does not retroactively satisfy the handbook’s before-coding approval gate. Obtain faculty review before presenting it as an approved project.')

page('2 Business requirements — functional criteria')
p('The following requirements link user actions to testable outcomes. The detailed acceptance record is in docs/testing_acceptance.md. All counts and evidence refer to the executed local version, not production certification.')
table(['ID and user story','Measurable acceptance / evidence'],[
['F1 Rebuild source data','One documented pipeline command retrieves/verifies source and publishes a successful snapshot. Four ordered output artifacts match on repeated builds.'],
['F2 Inspect invalid input','Validator returns rejection reasons for missing IDs, invalid timestamps/order and unknown categories; source quarantine and duplicate counts are recorded.'],
['F3 Filter date and service','API results agree with independent SQL/records and browser service-filter checks. Invalid ranges return400.'],
['F4 View demand and LOS KPIs','Eight visible KPI cards, native definitions and trend/drill-down charts; valid empty selections show a safe empty state.'],
['F5 Review historical cases','Active replay cases omit eventual discharge, final LOS and target. Masked case search and explanatory review reasons work.'],
['F6 Compare an admission model','Baseline, candidate selection, chronological test, calibration, subgroup support and patient-overlap sensitivity are exported and visible.'],
['F7 Test capacity/delay assumptions','Zero delay matches baseline; additional delay cannot reduce union bed-hours; interactive24hcomparison works.'],
['F8 Audit status and lineage','Source checksum, run ID, successful snapshot and quality counts are displayed. Injected build failure leaves current pointer unchanged.'],
['F9 Export operational summary','Authenticated CSV reflects selected period/service and includes daily aggregates, not names or source UUIDs.']],[2.05,4.95])
h('Known acceptance limits')
p('The source has zero invalid/duplicate encounter records. Malformed-row tests exercise validation rules, not a mutated full ZIP through every Spark stage. Conflicting duplicate IDs currently retain the first valid sorted row with a count; production reconciliation would require an explicit policy. Browser acceptance is developer-executed, not hospital or faculty sign-off.')

page('2 Business requirements — quality and user journey')
table(['Quality requirement','Acceptance criterion'],[['N1 Minimum-necessary privacy','No names, addresses, contact details, DOB or source UUIDs in serving schema/API. Active replay hides future outcomes.'],['N2 Local access boundary','127.0.0.1 binding; private local token; protected API denies unauthenticated sessions.'],['N3 Integrity and repeatability','Recorded source SHA-256, fixed seed, stable ordering, version manifest and byte-identical numerical artifacts.'],['N4 Reliability','Immutable run directories, atomic successful pointer, controlled failure record and503for missing serving assets.'],['N5 Usability and latency','Ten browser acceptance checks;30warm sequential HTTP requests with local p95below2seconds.'],['N6 Responsible interpretation','Synthetic/proxy/scenario labels, model limitations, human review and no clinical/ROI claims.']],[2.1,4.9])
h('User journey and handoffs')
p('The coordinator opens the private local dashboard, confirms the snapshot and synthetic-data warning, and chooses dates and a service proxy. Overview cards establish activity and bed-use context; Stay patterns shows the completed-stay distribution and normalized weekday rate. Planning worklist uses a separate historical replay date, so the trend range cannot silently redefine the active cohort.')
p('The analyst can inspect why a case is flagged: elapsed stay has crossed one day, or the admission-time estimate exceeds0.5. A session-only “Reviewed” control demonstrates workflow without pretending to create an audited clinical record. Capacity lab then compares an explicit delay assumption. Model and governance pages show error rates, calibration, provenance and the long-interval holdout rule.')
h('Acceptance scenarios')
p('A reviewer can independently reproduce three quick checks: select a sparse service/date and receive a safe empty state; set additional delay to0and receive exactly0added bed-hours; halve assumed capacity and observe doubled occupancy percentage without changed source admissions. These checks distinguish data facts from denominator choices and assumptions.')
p('All five members must understand this full journey. Proposed ownership distributes learning and presentation responsibilities; actual individual contributions have not been independently verified or invented.')

page('3 Data understanding and source terms')
p('The dataset is the official Synthea public1KCSV sample, April2020 release. Its label is approximate: the archive contains1,171synthetic patient rows and53,346encounters. It is generated data, not deidentified real patients. It avoids the access/training requirements of credentialed MIMIC, but synthetic plausibility is not clinical validity.')
link('Official Synthea sample downloads and usage statement','https://synthetichealth.github.io/downloads.html')
p('The official page permits unrestricted secondary use of the sample and requests citation. Synthea software is separately Apache2.0; the project records the data-use statement and software licence separately. Source: Walonoski etal.(2018), Synthea: An approach, method, and software mechanism for generating synthetic patients and the synthetic electronic health care record, JAMIA, DOI10.1093/jamia/ocx079.')
link('Synthea CSV data dictionary','https://github.com/synthetichealth/synthea/wiki/CSV-File-Data-Dictionary')
table(['Field group','Meaning and handling'],[['Id and PATIENT','Validate encounter/parent keys; deterministic hash-derived pseudonyms downstream.'],['START and STOP','Timezone-aware UTC, STOP>START; half-open interval[START,STOP).'],['ENCOUNTERCLASS','Validate known category; inpatient defines operational cohort.'],['DESCRIPTION','Deterministic descriptive service proxy; not a model predictor.'],['BIRTHDATE / GENDER','Age at admission then remove DOB; source sex category for subgroup review, not prediction.'],['Excluded source fields','Names, addresses, contact, insurance, costs, diagnosis and unused CSV tables.']],[2.1,4.9])
p('The preserved ZIP is8,982,431bytes. Retrieval metadata records8December2026UTC and the official download URL. SHA-256:')
code(manifest['provenance']['sha256'])
p('Encounter coverage is1912–2020-04-28; inpatient source records start in1940. Operational daily marts intentionally cover2010-01-01to2020-04-28. Older stays remain available for historical features/training. The frozen, sparse sample does not represent a hospital, present-day demand or all demographic groups.')

page('3 Data profiling and cohort decisions')
table(['Profile / transformation','Actual result'],[['Raw synthetic patients / encounters','1,171 / 53,346'],['Validated / rejected / duplicate encounters','53,346 /0 /0'],['Inpatient source rows / distinct synthetic people','1,838 /283'],['Merged stays preserved in transformed Parquet','1,696'],['Overlapping/touching source intervals consolidated','142'],['Flagged intervals over90days','3'],['Curated operational/model-serving stays','1,693'],['Zero-filled daily rows / service proxies','15,084 /4'],['Operational calendar','3,771days,2010-01-01through2020-04-28']],[4.8,2.2])
h('Why interval merging is necessary')
p('A single synthetic patient can have overlapping or touching inpatient encounter records. Summing raw durations would count the same person in multiple beds at once. A patient-partitioned running maximum STOP identifies connected interval islands, including nested overlaps; group aggregation then retains the earliest START and latest STOP. Earliest representative description determines the service proxy of the merged stay.')
h('Extreme interval review rule')
p('Profiling found three merged source intervals over90days, including one lasting485,164.67hours, approximately55years. These would dominate bed-use summaries. All remain unchanged in transformed Parquet, with a separate flagged-ID/duration list; the three are held out of curated operational/model serving. No interval is silently capped or deleted. The90-day boundary is a disclosed analytical review rule, not a clinical standard of invalid stay length.')
p('This policy uses completed duration and therefore selects the cohort retrospectively. Admission-time features do not eliminate that selection bias. Model evaluation applies only to this reviewed synthetic cohort. A clinically governed long-stay policy, prospective evaluation and contemporary external data are prerequisites for any real use.')
p('Service labels are general inpatient, rehabilitation, surgical admission and womens service proxies derived from descriptions. They are not observed departments. The source spans organizations with no known staffed-bed denominator, so aggregate bed-use cannot be called any hospital’s occupancy rate.')

page('4 System architecture and data flow')
im=Image.new('RGB',(1500,860),'white');d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25);bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',27)
nodes=[(40,35,680,130,'1 Raw and validation','Official ZIP, checksum, minimum schema, reasons'),(780,35,1460,130,'2 Substantive Spark processing','Typed Parquet, interval islands, daily overlap'),(40,250,680,345,'3 Preserved and curated layers','1,696 all stays;1693 serving;3 held out'),(780,250,1460,345,'4 Analytical evaluation','Prior baseline, logistic, random forest, time split'),(40,465,680,560,'5 Successful immutable snapshot','Parquet, CSV, SQLite, model, manifest, atomic pointer'),(780,465,1460,560,'6 Local Flask product','Token-gated API, offline Plotly, masked replay'),(40,680,1460,790,'Verification and governance across all layers','47 Python tests,10 browser checks, hashes, privacy and non-clinical limits')]
for x1,y1,x2,y2,a,b in nodes:
 d.rounded_rectangle((x1,y1,x2,y2),10,fill='#E7EFF5',outline='#597487',width=3);d.text((x1+15,y1+14),a,font=bold,fill='#18374b');d.text((x1+15,y1+53),b,font=font,fill='black')
def arrow(x1,y1,x2,y2):
 d.line((x1,y1,x2,y2),fill='#087f82',width=5)
 angle=math.atan2(y2-y1,x2-x1)
 d.polygon([(x2,y2),(x2-20*math.cos(angle)+10*math.sin(angle),y2-20*math.sin(angle)-10*math.cos(angle)),(x2-20*math.cos(angle)-10*math.sin(angle),y2-20*math.sin(angle)+10*math.cos(angle))],fill='#087f82')
arrow(680,82,775,82);arrow(1120,130,350,245)
arrow(680,297,775,297);arrow(1120,345,350,460)
arrow(680,512,775,512);arrow(350,560,350,675);arrow(1120,560,1120,675)
architecture=DEST/'architecture.png';im.save(architecture);pic(architecture,'Conceptual architecture of the implemented local pipeline and serving product')
p('Spark runslocal[4]under the existing hadoop account on SanmitraLinuxPC, with4shuffle partitions and UTC session time. HDFS/YARN configuration is left unchanged. This is a substantive local Spark workload, not a YARN-submitted cluster application or a scalability benchmark.')
p('Spark windows, aggregation and date expansion handle encounter processing; pandas/scikit-learn train on the small merged-stay table. SQLite supports read-only interactive serving without starting Spark per request. Offline Plotly assets remove CDN dependence. Separate immutable run directories isolate incomplete work; only a successful manifest is atomically published.')
table(['Runtime component','Recorded version'],[[a,b]for a,b in manifest['versions'].items()],[3.5,3.5])

page('5 Data engineering and Spark transformations')
h('5.1 Raw and validated layers')
p('The ingestion module downloads the public archive, saves provenance and checks the source hash. Required CSV headers and unique patient parent keys are checked before typed processing. Validation rejects missing IDs, invalid/naive timestamps, STOP≤START, unknown categories and orphan references. Rejection logs contain reason codes and pseudonymous encounter keys rather than unnecessary source identifiers. Valid duplicate encounter IDs are counted with deterministic first-row retention.')
p('A minimal Spark schema holds tokenized IDs, timestamps, encounter class and descriptive service proxy. Explicit UTC parsing avoids local timezone drift. The validated layer is persisted in Parquet; raw data is preserved rather than edited in place.')
h('5.2 Patient intervals and features')
code('w = Window.partitionBy("patient_key").orderBy(\n    "admission", "discharge", "encounter_key")\nprevious_max_stop = max("discharge").over(\n    w.rowsBetween(Window.unboundedPreceding, -1))\n# new island when admission > previous_max_stop\n# cumulative sum -> group; min START and max STOP -> merged stay')
p('Using the previous running maximum rather than only the previous row’s STOP handles nested and chained overlaps correctly. Touching intervals are one stay. All merged stays are written to transformed Parquet before the disclosed90-day serving holdout. Age is computed at admission; DOB is then removed. Prior365-day admissions count only strictly earlier starts, excluding same-instant and future admissions.')
h('5.3 Daily operational marts')
p('Spark expands each half-open stay into dates, excluding a STOP exactly at midnight from the following occupied day. It sums clipped bed-hours and counts START≤midnight<STOP. Admission and discharge date counts are computed separately, then joined to a complete date×service calendar and zero-filled. This prevents missing dates from inflating weekday rates or average bed-use. A saved physical plan supports inspection of window, exchange and aggregate operations.')

page('5 Storage, repeatability and recovery')
table(['Artifact','Purpose'],[['data/raw/ZIP and provenance','Unmodified public source, checksum, terms and retrieval metadata.'],['validated_parquet','Typed, minimum-field validated encounter records.'],['transformed_stays_parquet','All1696merged stays, including held-out extremes.'],['flagged_intervals.json / quarantine.json','Explicit review flags and rejected-record reason contract.'],['daily_parquet, stays.csv, daily.csv','Curated operational cohort and daily service marts.'],['model_metrics.json / test_predictions.csv','Chronological evaluation, exact outcomes/probabilities and limitations.'],['los_band_model.joblib','Trusted local saved pipeline; never load an untrusted serialized model.'],['bedflow.sqlite / current.json','Immutable read-only serving data and successful publication pointer.']],[2.5,4.5])
h('Repeatability proof')
p(f'Two unchanged builds, {repeat["first_run"]} and {repeat["second_run"]}, produced byte-identical stays.csv, daily.csv, test_predictions.csv and model_metrics.json. Full hashes are in evidence/repeatability.json. Run timestamps, paths, elapsed durations and Spark application IDs deliberately differ and are not compared as identical content.')
p('The first repeatability audit detected last-bit differences from parallel forest probability accumulation while classes/KPIs matched. The final model uses one accumulation thread and stable admission/patient/case ordering before training. Seeds alone were not treated as sufficient proof. The final four-artifact comparison passes.')
h('Failure behaviour')
p('A nonblocking file lock prevents simultaneous pipeline writers. Each build creates a new run directory; an exception saves last_failure.json and does not replace the current pointer. A controlled failure test verifies that the previous successful snapshot remains available. Missing manifest/database returns503rather than displaying made-up values. Invalid filters return400and valid empty cohorts retain null LOS values.')
p(f'The final pipeline took {q["pipeline_seconds"]:.2f}seconds on this shared machine. This is a small local-data observation, not a cluster speed claim. For larger data, keep transformations distributed, partition Parquet sensibly and avoid collecting a large cohort into the driver.')

page('6 Analytics — KPI definitions and results')
p('Default analytical scope:2018-01-01through2020-04-28inclusive,849calendar days,Allservice proxies,10assumed beds. Only reviewed curated stays are included. Eight KPI cards are visible; the full dictionary includes the following ten operational metrics. Independent assertions reconcile the key numerators and derived values.')
table(['KPI','Definition / denominator','Actual result'],[
['Admissions','Merged START inside selected period',k['admissions']],['Discharges','Merged STOP inside selected period',k['discharges']],['Mean completed LOS','Full duration of stays discharged in period',f'{k["mean_los_hours"]:.2f}h'],['Median completed LOS','Median of same completed cohort',f'{k["median_los_hours"]:.2f}h'],['p90 completed LOS','Linear90thpercentile, same cohort',f'{k["p90_los_hours"]:.2f}h'],['Bed-hours','Sum patient interval overlap with period',f'{k["bed_hours"]:,.2f}h'],['Mean bed-equivalents','Bed-hours /(24×calendar days)',f'{k["mean_bed_equivalents"]:.3f}'],['Occupancy proxy','100×hours /(24×days×assumed beds)',f'{k["occupancy_proxy_percent"]:.3f}%'],['Peak midnight census','Max daily count at00:00UTC',k['peak_midnight_census']],['Completed stays>24h','Positive completed count / completed stays',f'{k["over_24h_percent"]:.2f}%']],[1.7,3.8,1.5])
h('Cohort and denominator checks')
p('Completed LOS uses discharge-date selection and the full stay duration. Bed-hours use period-clipped overlap, including stays admitted before the period. A boundary-crossing stay may therefore contribute discharges and bed-hours but no admission. The equal262counts in this slice are an observation, not a general identity.')
p('Occupancy may exceed100%if a small assumed capacity is chosen; this is modeled cohort pressure, not proof that actual beds were over capacity. Midnight census is a point-in-time daily observation, not the maximum within each day. Exactly24h is negative for the>24htarget, even though the histogram has a24–25hbin.')
p('All calendar days, including zero-activity days, appear in daily marts. Weekday rates divide by the number of that weekday in the selected range. See docs/kpi_dictionary.md for precise boundaries, null handling, histogram bins and scenario arithmetic.')

page('6 Analytics — demand and LOS questions')
shot('02_stay_patterns.png','Actual Stay patterns page showing completed LOS and normalized weekday demand')
qa('Which service accounts for pressure?','General inpatient proxy has213of262admissions and7,232.37of8,436.93bed-hours(85.72%). This identifies a descriptive drill-down, not an actual department staffing target.')
qa('Which days are busiest?','Latest tied peak midnight census is4on2018-04-24. Latest tied busiest admission day is2019-04-20with3starts. Saturday has the highest normalized weekday rate:47/121=0.388starts/day; Wednesday is32/121=0.264.')
qa('Which patterns associate with longer stays?','General inpatient mean33.95hvsmedian24.45h,n213; the tail lifts the mean. Age40–64hasmean38.36h,n135. These synthetic associations are not causal. Surgical/womens groups eachn12are too small for generalization. Detailed question answers and age/service tables are in docs/analysis.md.')

page('6 ML — target, split and model selection')
shot('05_model_evaluation.png','Actual model comparison page: baseline, chronological split and calibration')
p('The justified target is whether a completed synthetic merged stay exceeds24hours. Predictors are age at admission, admission hour, weekday, month and strictly prior365-day admissions. No patient/case ID, final LOS, discharge time, cost, diagnosis or retrospective service code enters the model. The90-day retrospective cohort review nevertheless limits prospective applicability.')
p('Training uses 1,352 admissions with outcomes before 2017. Validation uses 78 admissions from 2017 with outcomes before 2018. Test uses 262 admissions from 2018 onward; one boundary-spanning row is excluded. Imputation, scaling and calendar encoding are fitted only on development/training as appropriate. Validation macro-F1 selects random forest 0.572 over logistic 0.548; test data never select the model or threshold.')
p('The selected200-tree forest(maxdepth5,minleaf10,balanced subsample,seed21) is refitted on train+validation. The fixed threshold is0.5. A prior baseline provides both majority decisions and a constant probability. Model source and saved predictions allow independent recomputation.')

page('6 ML — performance, calibration and errors')
table(['Held-out metric','Prior baseline','Random forest'],[[label,f'{m["test_baseline"][key]:.3f}',f'{m["test_model"][key]:.3f}']for label,key in [('Accuracy','accuracy'),('Macro-F1','macro_f1'),('ROC-AUC','roc_auc'),('PR-AUC','pr_auc'),('Positive precision','positive_precision'),('Positive recall','positive_recall'),('Brier, lower better','brier')]],[3.0,2.0,2.0])
p('The test has186positive outcomes out of262(71.0%). Random forest confusion counts areTN67,FP9,FN72,TP114. It improves macro-F1and discrimination, but accuracy is lower than the baseline and72longer stays are missed. A low probability cannot rule out planning needs. The baseline predicts all positive: high recall but no two-class discrimination.')
h('Calibration and dependence')
p(f'Five uniform calibration bins give ECE={m["calibration"]["expected_calibration_error"]:.3f}. In the0.4–0.6bin, mean probability0.458versus observed0.768(n69); the0.6–0.8bin is0.714versus0.913(n103). These probabilities understate this cohort’s frequency. No post-hoc test-fitted correction or calibrated clinical-risk claim is made.')
p('The primary chronological test includes47returning patients shared with development. Removing all test patients from development leaves970training rows and0patient overlap: test macro-F10.667,ROC-AUC0.782,Brier0.201. This is a separate sensitivity refit, not test tuning. Patient-cluster bootstrap(200replicates) gives primary macro-F195%interval0.569–0.747and ROC0.743–0.903.')
h('Subgroup and explanation limits')
table(['Test subgroup','Support / warning'],[['Source F versus M','n144/118; positive recall0.519versus0.744. Not a fairness certificate.'],['Age18–39 /0–17','n42/27; positive recall0.000/0.111. Serious failure modes.'],['Small service groups','Surgical and womens,n12each: metrics suppressed below20.'],['Rehabilitation proxy','n25with0positives; ROC/PR undefined. Accuracy1does not prove positive detection.']],[2.3,4.7])
p('Global associations rank prior admissions, age and admission hour highest; they are not causal reasons or individualized medical explanations. Small synthetic sample, cohort selection and generator artifacts prevent external clinical validity.')

page('7 Application — operations dashboard')
shot('01_operations_overview.png','Genuine browser capture of BedFlow running locally with actual curated KPI values')
h('A decision-focused local product')
p('The overview presents eight cards, demand/bed-use trends and service drill-downs under one date/service/capacity filter set. Synthetic and non-clinical labels stay visible. The user can inspect period definitions and export the same selected daily summary. No source names or patient UUIDs are displayed.')
p('A token-gated session opens the dashboard at127.0.0.1:5088. The offline charts consume Flask endpoints backed by the actual successful SQLite snapshot. Filters are validated server-side, and valid sparse selections show an empty state rather than a misleading zero-duration stay. Browser checks verify navigation and data agreement, not just screenshot appearance.')
p('The six pages are Operations overview, Stay patterns, Planning worklist, Capacity lab, Model evaluation and Data&governance. They separate retrospective observation, admission-time estimate and assumption-based scenario instead of presenting all outputs as facts. Full-resolution original captures are included separately.')

page('7 Application — historical planning worklist')
shot('03_planning_worklist.png','Actual historical replay at2018-04-24midnight; future outcomes remain hidden')
h('As-of semantics and review reasons')
p('The replay date is independent of the trend range. Active means START≤as-of<STOP at00:00UTC. The shown snapshot has four active synthetic stays. Two trigger review: one has268.8elapsed hours despite a37.8%admission estimate; another has23.3elapsed hours with an82.2%estimate. The remaining two have routine review status.')
p('Elapsed duration is observed at replay time; the probability estimates the completed one-day band from admission information. They are different signals. The worklist returns neither eventual discharge nor final LOS/target. Predictions are unavailable for admissions before2018rather than using a model trained on their future. Masked-case search and session-only “Reviewed” controls support a demonstration, not an audited clinical workflow.')
p('Rule: review when elapsed>24h OR admission probability≥0.5. A flag means discuss the operational plan with a human; it never authorizes discharge, treatment, denial of care or priority based on a clinical score. Persisted review/audit history and real identity linkage are intentionally not implemented.')

page('9 Business evaluation — capacity scenario')
shot('04_capacity_scenario.png','Actual24-hour discharge-delay scenario using the selected synthetic cohort')
p('Adding24hours to every selected discharge and re-unioning each patient’s extended intervals changes period bed-hours from8,436.93to13,669.43: +5,232.50hours(62.02%). At10assumed beds the proxy rises4.141%→6.709%. Zero delay exactly reproduces baseline; halving assumed capacity doubles percentage without changing observed admissions.')
p('Added hours are below262×24because period boundaries and patient overlaps are consolidated. This deterministic stress scenario illustrates pressure sensitivity. It is not a forecast, causal intervention estimate, proven savings or a recommendation to discharge earlier. Capacity is hypothetical and the sample spans organizations; no real staffing decision follows from these percentages.')
p('The defensible recommendation is to use the product for traceable learning and historical operational discussion: inspect tails and quality flags before interpreting means, compare denominator assumptions, and review model errors rather than relying on accuracy alone. Real benefit requires agreed operational outcomes and a prospective evaluation, neither measured here.')

page('8 Testing, reliability and acceptance evidence')
p('Verification combines pure transformation tests, independent original-source reconciliation, pipeline-to-serving/API integration and real browser interaction. All47pytest tests pass in the final runtime. The10browser checks pass with no uncaught JavaScript errors. The tests and raw logs are included; this is developer acceptance, not a hospital certification.')
table(['Test layer','Executed coverage and result'],[['Transformation unit tests','UTC validation, missing/invalid IDs/categories, nested/chained/touching unions, clipping, delay re-union and pseudonyms.'],['Actual source reconciliation','Original ZIP parsed independently; merged counts/flagged intervals/curated bed-hours match. Calendar complete; no patient overlaps.'],['Model integrity','Allowlist/cutoffs/disjoint sensitivity checked; exported predictions recompute accuracy and Brier.'],['Pipeline-to-UI integration','Real curated SQLite through Flask; filter numerators, empty/error paths, CSV and active-worklist outcome masking.'],['Failure and access','Injected build exception retains old pointer; missing assets503; unauthenticated/invalid token/host/logout checks.'],['Browser acceptance','Login/cards, service agreement, patterns, replay/search/review, zero/24hscenario, model, governance, empty state and export.'],['Repeatability','Four ordered numerical/model artifact SHA-256 values match across unchanged builds.']],[2.0,5.0])
h('Measured local response target')
p(f'The actual authenticated overview endpoint was sampled30times sequentially over loopback. Warm p50={timing["p50_ms"]:.1f}ms, p95={timing["p95_ms"]:.1f}ms, maximum={timing["maximum_ms"]:.1f}ms, below the2,000mslocal target. This is not a load/concurrency benchmark, network latency study or hospital service-level guarantee.')
h('Residual gaps')
p('No real-user hospital UAT, penetration testing, distributed load/failure exercise or cross-platform certification was performed. Some malformed-record cases test the validator instead of rebuilding a mutated fullarchive. Source duplicates are zero; conflicting duplicates require stronger reconciliation. These limits are recorded rather than converting every acceptance item into an unsupported production-ready claim.')

page('8 Governance and operational readiness')
shot('06_data_governance.png','Actual data lineage, held-out interval counts and responsible-use controls')
p('Privacy controls keep only necessary operational fields downstream and remove names, addresses, contact, DOB and source UUIDs. Token file permissions are0600; dynamic responses are no-store, cookies HttpOnly/SameSiteStrict, hosts are loopback-allowlisted and SQLite is read-only/parameterized. This is local demo access, not production RBAC, TLS, encryption or a clinical audit system. Never expose Flask on0.0.0.0or load untrusted joblib files.')
p('Runbook recovery retains the last successful snapshot on a failed build; schema/hash drift needs review, not bypassing checks. Monitor source checksum, rejection/flag counts, missingness, snapshot freshness, split support and calibration. Retain public raw data/snapshots through assessment, review after90days, and remove unneeded copies while preserving provenance and code. The private token must never enter Git, screenshots or uploads.')
p('Measured local pipeline time is about18seconds. No paid cloud/API resource is used. At illustrative50Wand₹10/kWh, a20second run costs about₹0.0028electricity, excluding hardware, staff, network and idle time. These are planning assumptions, not metered cost or ROI. Detailed failure recovery and cost limits are in docs/architecture_runbook.md.')

page('10 Conclusion, limitations and team accountability')
p('BedFlow completes the technical learning objective: a reproducible raw-to-curated Spark workload feeds a usable operational application with a justified baseline/model, explicit proxy arithmetic, privacy boundaries, independent tests and real evidence. The most important findings are methodological: interval union prevents double-counting; a few extreme intervals change interpretation; high baseline accuracy can conceal weak discrimination; and a model with useful ranking can still be poorly calibrated and miss relevant cases.')
p('Limits remain material: historical synthetic population, multi-organization sample, assumed capacity, description-derived services, small and dependent test cohort, retrospective90-dayselection, weak subgroup recall and no external/clinical validation. No live hospital integration, readmission model, demand forecast or causal savings claim is made.')
table(['Member','Proposed review / presentation responsibility'],[[TEAM[0],'Business requirements, synthetic scope and governance'],[TEAM[1],'Validation, Spark windows/interval union and Parquet'],[TEAM[2],'Baseline, temporal evaluation, calibration and errors'],[TEAM[3],'Frontend, API workflow and browser acceptance'],[TEAM[4],'Integration, reproducibility, Git and operational demo']],[2.7,4.3])
p('These roles are proposed learning allocations, not verified contribution statements. AI assistance was used substantially for implementation, debugging, tests, report preparation and demonstration automation. Every member remains responsible for reviewing and explaining the code, rerunning key commands and completing the individual viva. Register numbers and approval signatures were not supplied and have not been fabricated.')
h('Roadmap and remaining human actions')
p('First obtain faculty review and record actual team contributions. Next strengthen duplicate reconciliation and long-stay governance, add larger versioned synthetic data and patient-grouped temporal backtests, and assess validation-only calibration. A future demand forecast needs rolling-origin baselines and error analysis. Real deployment additionally needs authorized data, staffed-bed denominators, role-based access, auditable review, institutional oversight and prospective evaluation.')
p('The local Git bundle and captioned genuine automated demo are supplied. Remote publication needs an authorized destination; team narration/live demonstration, individual viva and Classroom upload remain human actions. A software recording does not substitute for those obligations.')

page('Reproduction, references and submission map')
h('Run on the installed Hadoop-user setup')
code('sudo -iu hadoop\ncd /home/hadoop/group8-hospital-operations\nbash scripts/run_pipeline.sh\n.venv/bin/python -m pytest -q --junitxml=logs/tests.xml\nbash scripts/run_app.sh')
p('Openhttp://127.0.0.1:5088locally. Read.local_tokenonly in a private terminal and paste it into the login page; never upload or photograph it. If BedFlow is already running, use that instance. Ctrl+Cstops only the application. READMEcontains fresh-install, browser-test, audit and repeatability commands.')
table(['Handbook section / rubric','Submission evidence'],[['Business5, data5','Proposal, requirements, dataset card and cohort/terms evidence.'],['Engineering10, analytics10','Spark source/plan, immutable outputs, baseline/model, predictions, audits.'],['Frontend7, quality5','Working application, genuine captures,47tests,10browserchecks, runbook.'],['Report/demo/viva8','This20-page report,6-minute automated video, demo/viva guide and local Git bundle; live viva pending.']],[2.6,4.4])
h('Primary references')
link('Synthea official CSV archive (April2020 public sample)','https://synthetichealth.github.io/synthea-sample-data/downloads/synthea_sample_data_csv_apr2020.zip')
link('Walonoski etal.(2018), JAMIA, DOI10.1093/jamia/ocx079','https://doi.org/10.1093/jamia/ocx079')
link('Apache Spark3.5.5 SQL/DataFrame programming guide','https://spark.apache.org/docs/3.5.5/sql-programming-guide.html')
link('scikit-learn1.5 model-evaluation documentation','https://scikit-learn.org/1.5/modules/model_evaluation.html')
p('Assignment source: ESE1—Big Data Analytics Industry Projects50Marks, Project8, user-provided handbook. Format reference: user-provided Ex7Fault Tolerance and Failure Management report. Neither attachment is treated as permission to fabricate execution, approval or team contributions. Source/data/model licences remain with their respective owners.')

# Put sections 8 and 9 in the handbook's requested reading order.
children=list(body)
def text_of(element):return ''.join(element.itertext())
scenario_start=next(i for i,e in enumerate(children) if '9 Business evaluation — capacity scenario' in text_of(e))
tests_start=next(i for i,e in enumerate(children) if '8 Testing, reliability and acceptance evidence' in text_of(e))
conclusion=next(e for e in children if '10 Conclusion, limitations and team accountability' in text_of(e))
scenario_nodes=children[scenario_start:tests_start]
for element in scenario_nodes:body.remove(element)
for element in scenario_nodes:body.insert(list(body).index(conclusion),element)

# Normalize prose spacing without touching code, URLs, package parts or figures.
fixes={'Allservice':'All service','rawarchive':'raw archive','fullarchive':'full archive','run ID':'run ID','runslocal[4]under':'runs local[4] under','public1KCSV':'public 1K CSV','Apache2.0':'Apache 2.0','etal.':'et al.','patient-cluster bootstrap':'patient-cluster bootstrap','Openhttp://127.0.0.1:5088locally.':'Open http://127.0.0.1:5088 locally.','Read.local_tokenonly':'Read .local_token only','Ctrl+Cstops':'Ctrl+C stops','READMEcontains':'README contains','outof':'out of','below20':'below 20','4on':'4 on','0and':'0 and'}
protected={'macro-F1':'MACROFONE','p95':'PNINETYFIVE','p90':'PNINETY','p50':'PFIFTY','0600':'ZEROSIXZEROZERO','200-tree':'TWOHUNDREDTREE'}
caption_index=0
for paragraph in doc.paragraphs:
    if paragraph.text.startswith('Figure '):
        caption_index+=1
        for run in paragraph.runs:run.text=re.sub(r'^Figure \d+\.',f'Figure {caption_index}.',run.text)
for paragraph in body.findall('.//'+qn('w:p')):
    if any(e.get(qn('w:ascii'))=='Liberation Mono' for e in paragraph.findall('.//'+qn('w:rFonts'))):continue
    for text_node in paragraph.findall('.//'+qn('w:t')):
        value=text_node.text or ''
        for old,new in fixes.items():value=value.replace(old,new)
        if value.startswith('http'):continue
        for old,new in protected.items():
            value=re.sub(re.escape(old)+r'(?=[a-z0-9])',new+' ',value)
            value=value.replace(old,new)
        value=re.sub(r'(ROC-AUC|ROC|Brier|TN|FP|FN|TP|AUC)(?=\d)',r'\1 ',value)
        value=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',value)
        value=re.sub(r'([,%])(?=[A-Za-z])',r'\1 ',value)
        value=re.sub(r'(?<=\d)(?=\()', ' ', value)
        value=re.sub(r'(?<=\))(?=[A-Za-z])',' ',value)
        for old,new in protected.items():value=value.replace(new,old)
        value=value.replace('macro-F1'+ '0.','macro-F1 0.').replace('macro-F195%','macro-F1 95%')
        for old,new in {'hcomparison':'h comparison','htarget':'h target','hscenario':'h scenario','thpercentile':'th percentile','hvsmedian':'h versus median','hasmean':'has mean','selected200-tree':'selected 200-tree','areTN':'are TN','are0600':'are 0600','mslocal':'ms local','browserchecks':'browser checks','Data&governance':'Data & governance','Wand₹':'W and ₹','about₹':'about ₹','DOI10':'DOI 10','ocx 079':'ocx079','et al.(':'et al. (','forest(maxdepth':'forest (maximum depth','minleaf':'minimum leaf','Linear 90 th':'Linear 90th'}.items():value=value.replace(old,new)
        value=re.sub(r'(\d{8}) T(\d{6})',r'\1T\2',value)
        value=re.sub(r'(?<=[^\d]),(?=\d)',', ',value)
        value=re.sub(r';(?=\S)','; ',value)
        value=re.sub(r'(?<=[A-Za-z]):(?!//|\s)',': ',value)
        value=re.sub(r'(?<=[A-Za-z%])\(', ' (',value)
        value=re.sub(r'(?<=[A-Za-z])(?=≤|≥|>)|(?<=≤|≥|>)(?=\d)',' ',value)
        text_node.text=value
        text_node.set(qn('xml:space'),'preserve')

# Retain the authoritative styles, numbering, original media and opaque package parts.
for footer in doc.sections:
    for paragraph in footer.footer.paragraphs:
        for run in paragraph.runs:
            if 'Fault' in run.text or 'Failure' in run.text:run.text='Group 8 BedFlow project '
settings=doc.settings.element
update=OxmlElement('w:updateFields');update.set(qn('w:val'),'true');settings.append(update)
temporary=DEST/'report_working.docx';doc.save(temporary)
editable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','word/settings.xml','docProps/core.xml'}
with zipfile.ZipFile(REF) as reference,zipfile.ZipFile(temporary) as new,zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as final:
    original=set(reference.namelist());editable|={n for n in original if n.startswith('word/footer') and n.endswith('.xml')}
    for name in reference.namelist():final.writestr(name,new.read(name) if name in editable and name in new.namelist() else reference.read(name))
    for name in new.namelist():
        if name not in original:final.writestr(name,new.read(name))
with zipfile.ZipFile(REF) as reference,zipfile.ZipFile(OUT) as final:
    preserved=[n for n in reference.namelist() if n not in editable]
    assert all(reference.read(n)==final.read(n) for n in preserved)
(DEST/'template_fidelity.json').write_text(json.dumps({'status':'PASS','preserved_parts':len(preserved),'reference_sha256':hashlib.sha256(REF.read_bytes()).hexdigest(),'geometry_preserved':True},indent=2)+'\n')
print(OUT)
