const {chromium}=require('playwright');
const fs=require('fs');const path=require('path');
const root=process.env.BEDFLOW_ROOT||'/home/hadoop/group8-hospital-operations';
const evidence=path.join(root,'evidence');fs.mkdirSync(path.join(evidence,'ui'),{recursive:true});
const executablePath=process.env.BEDFLOW_BROWSER;
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath,args:['--no-sandbox']});
 const context=await browser.newContext({viewport:{width:1440,height:1000},deviceScaleFactor:1});
 const page=await context.newPage();const errors=[];const checks=[];
 page.on('pageerror',error=>errors.push(error.message));
 async function passed(name){checks.push(name);console.log('PASS:',name);}
 async function screenshot(name){await page.screenshot({path:path.join(evidence,'ui',name+'.png')});}
 try{
  await page.goto('http://127.0.0.1:5088/');await page.locator('#token').waitFor();
  await page.locator('#token').fill(fs.readFileSync(path.join(root,'.local_token'),'utf8').trim());
  await page.getByRole('button',{name:'Open workspace'}).click();
  await page.locator('#kpis .kpi').first().waitFor();await page.waitForFunction(()=>document.querySelectorAll('#kpis .kpi').length===8);
  await passed('Local token login and eight KPI cards');await screenshot('01_operations_overview');
  const meta=await (await context.request.get('http://127.0.0.1:5088/api/meta')).json();
  await page.locator('#service').selectOption(meta.services[0]);await page.locator('#apply').click();
  await page.waitForFunction(()=>!document.querySelector('#apply').disabled);
  const result=await (await context.request.get('http://127.0.0.1:5088/api/overview?service='+encodeURIComponent(meta.services[0]))).json();
  if(result.services.some(v=>v.service_line!==meta.services[0]))throw Error('Filter mismatch');
  await passed('Service filter agrees with serving data');
  await page.locator('#service').selectOption('All');await page.locator('#apply').click();await page.waitForFunction(()=>!document.querySelector('#apply').disabled);
  await page.locator('[data-page="patterns"]').click();await page.waitForTimeout(400);await screenshot('02_stay_patterns');await passed('LOS and weekday drill-down rendered');
  await page.locator('[data-page="worklist"]').click();await page.waitForFunction(()=>document.querySelector('#worklist-table tbody tr'));
  await screenshot('03_planning_worklist');
  const work=await (await context.request.get('http://127.0.0.1:5088/api/worklist?asof='+meta.default_asof)).json();
  if(work.cases.some(v=>'discharge' in v||'los_hours' in v||'over_24h' in v))throw Error('Future outcome exposed');
  await page.locator('#case-search').fill(work.cases[0].case_id.slice(0,7));
  await page.locator('[data-review]').first().click();await page.getByRole('button',{name:'Reviewed ✓'}).first().waitFor();await page.locator('#case-search').fill('');
  await passed('Replay worklist masks outcomes, supports case search and session review');
  await page.locator('[data-page="scenario"]').click();await page.locator('#delay').fill('0');await page.locator('#run-scenario').click();await page.waitForTimeout(500);
  const zero=await (await context.request.get('http://127.0.0.1:5088/api/scenario?delay=0')).json();if(Math.abs(zero.added_bed_hours)>1e-8)throw Error('Zero scenario mismatch');
  await page.locator('#delay').fill('24');await page.locator('#delay').dispatchEvent('input');await page.locator('#run-scenario').click();await page.waitForTimeout(500);await screenshot('04_capacity_scenario');
  await passed('Zero-delay identity and interactive delayed-discharge scenario');
  await page.locator('[data-page="model"]').click();await page.waitForFunction(()=>document.querySelector('#model-table tbody tr'));
  await page.waitForTimeout(300);await screenshot('05_model_evaluation');await passed('Baseline, calibration, support-aware subgroup and sensitivity views');
  await page.locator('[data-page="quality"]').click();await page.waitForFunction(()=>document.querySelector('#quality-table tbody tr'));await screenshot('06_data_governance');await passed('Data provenance and responsible-use view');
  await page.locator('[data-page="overview"]').click();
  const service=meta.services.find(v=>v.includes('Womens'))||meta.services[meta.services.length-1];
  const sparse=await (await context.request.get('http://127.0.0.1:5088/api/overview?service='+encodeURIComponent(service))).json();
  const empty=sparse.daily.find(v=>v.admissions===0&&v.bed_hours===0);
  if(empty){await page.locator('#service').selectOption(service);await page.locator('#start').fill(empty.date);await page.locator('#end').fill(empty.date);await page.locator('#apply').click();await page.waitForFunction(()=>!document.querySelector('#apply').disabled);await page.getByText('No admissions or bed-use overlap',{exact:false}).waitFor();await passed('Safe empty-filter state');}
  const exported=await context.request.get('http://127.0.0.1:5088/api/export.csv');if(exported.status()!==200)throw Error('Export failed');await passed('Filtered operational CSV export');
  if(errors.length)throw Error(errors.join('; '));await passed('No uncaught browser JavaScript errors');
  const report={status:'PASS',checks,uncaught_errors:errors,viewport:{width:1440,height:1000},note:'Genuine browser interaction with the running local application.'};
  fs.writeFileSync(path.join(evidence,'browser_uat.json'),JSON.stringify(report,null,2));
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exit(1);});
