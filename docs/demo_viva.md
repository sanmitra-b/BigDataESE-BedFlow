# Six-minute demonstration and viva guide

The included MP4 is a genuine automated walkthrough of the running local app with explanatory captions and no narration. It does not purport to show the students speaking. Use this script for your own recorded or live team presentation; the faculty may require your voices, which the team must supply. Do not display the private login token.

## Timing and suggested speakers

| Time | Screen / action | Explain |
|---|---|---|
|0:00–0:40|Overview; name allmembers|Hospital coordinator decision, synthetic/nonclinical scope,8KPIs|
|0:40–1:20|FilterGeneral inpatient, resetAll|Same curated snapshot; date/service filters; assumed capacity, not hospital beds|
|1:20–2:00|Staypatterns|CompletedLOSvsclippedbedhours, mean/median/tail, normalizedweekdayrates|
|2:00–2:40|Replay2018-04-24|Activecases atmidnight, hiddenfutureoutcomes, elapsedvsadmissionestimate|
|2:40–3:20|Markreviewed|Rulevsmodelreviewreason; sessiononly, noautomaticdischarge|
|3:20–4:00|Capacitylab, delay0then24h|Zeroidentity, intervalre-union,5,232.5addedhours, scenario notforecast|
|4:00–4:40|Modelevaluation|Chronologicalsplits, validationselection, baseline, loweraccuracydespitehighermacroF1|
|4:40–5:20|Subgroups/calibration|72missedpositives,47sharedpatients, disjointsensitivity, zero18–39recall|
|5:20–6:00|Data/governance and files|1696preserved/1693serving,3flags,47tests+10browserchecks,source/runbook,limits|

Suggested member allocation follows proposed roles, but allmembers should prepare every section. During live demo, also show terminal `bash scripts/run_pipeline.sh` and `.venv/bin/python -m pytest -q` if asked. ExplainSpark local[4]isnotYARN. Use safeemptyfilters and0delay as quick correctness checks.

## Viva questions and concise answers

1. Why this source? Public Synthea avoids real patient access/privacy restrictions; synthetic findings do not generalize clinically.
2. What substantive Spark operation? Patient-partitioned runningmaxSTOP detects intervalislands; groupBymerges them; explodegeneratedates then sums clipped overlap hours.
3. Why not just count inpatient records? Samepatient encounters overlap, so raw1838woulddoublecount concurrentbeduse; union1696corrects that.
4. Why hold out3stays? Extreme source intervals distort pressure. Preserveall,flag>90daysunderdisclosedanalyticalpolicy,serve1693; not aclinicalstandardandintroducesselectionbias.
5. Why occupancyproxy? No observedstaffedbeds;10isadjustableassumptionandpopulationissampleacrossorganizations.
6. What is the target? Completedmergedstay>24h; exactly24negative; notreadmissionandnotclinicalrisk.
7. How prevent leakage? Only admissionage/calendar/priorstrictlyearlieradmissions; excludefinalLOS,STOP,costs,diagnosis,servicecodeandIDs; labelcutoffbeforeevaluation.
8. Whychronological ratherthanrandom? Futuredataandoutcomesmustnottrainanearlierprediction; oneboundaryrecordexcluded.
9. Canpatientsrecuracrosssplits? Yes47inprimary; reportseparaterefitwithalltestpatientsremovedfromdevelopment,970rows,0overlap.
10. Whybaselinehigheraccuracy? Positiveprevalence71%; alwayspositivegets71%accuracybutcannotdiscriminateclasses; macroF1exposesit.
11. Howmanymodelerrors? TN67FP9FN72TP114at0.5; cannotruleoutlongerstay.
12. Areprobabilitiescalibrated? Notwell; ECE.167andmidbinsunderpredict. No testfittedcalibrationorclinicalvalidityclaimed.
13. Whysmallgroupmetrics suppressed? n<20unstable; single-classgroupscannotestimatetwoclassdiscriminationevenifaccuracy1.
14. Iswhatifcausal? No, mechanicallyadddelayandreunion; noestimatedeffectofanactualpolicy.
15. What happens on failure? LastfailureJSONsaved,oldsuccesspointerunchanged,appcontinuesolddata; missingdata503.
16. Whatchangedfordeterminism? StableSpark→pandasroworderandn_jobs1forestavoidlastbitparallelaccumulationdifferences; hashesverifyoutputs.
17. What tests are missing? Nohospital/clinicalUAT,load/penetrationtest; somebadrowtestsonvalidatoronly;conflictingduplicatesneedreview.
18. Businessvalue? Demonstratestraceableanalysisandhumanplanningworkflow; no measuredcostsavingorpatientoutcomegain.
19. What is localtoken? Restrictedlocaldemoaccess,notproductionRBAC/TLS/audit.
20. Whatremains? Facultyapproval,teaminternalreview/contributions,remotehostingdestination,livevivaandClassroomupload.

## Small changes to practise

Change assumedbeds10→5and explainpercentageonly; run0delayandverifyaddedhours0; selectsingle sparse service/dateand explainnullLOS; findthemodelallowlist; explain[START,STOP)exactmidnight; traceonecasewithoutrevealingfutureoutcome. Never silentlychangequalitythresholdortrain/testcutoffstomakemetricslookbetter.
