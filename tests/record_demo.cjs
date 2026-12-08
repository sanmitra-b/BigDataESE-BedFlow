// Genuine six-minute automated walkthrough of the running application.
// The caption overlay describes actions; it never substitutes or alters data.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const root=process.env.BEDFLOW_ROOT||process.cwd();
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.BEDFLOW_BROWSER,args:['--no-sandbox']});
 const context=await browser.newContext({viewport:{width:1440,height:1000},recordVideo:{dir:path.join(root,'evidence/video'),size:{width:1440,height:1000}}});
 const page=await context.newPage();await page.goto('http://127.0.0.1:5088/');
 await page.locator('#token').fill(fs.readFileSync(path.join(root,'.local_token'),'utf8').trim());await page.getByRole('button',{name:'Open workspace'}).click();await page.locator('#kpis .kpi').first().waitFor();
 const started=Date.now();
 async function chapter(title,text,action){
  console.log('CHAPTER',title);if(action)await action();
  await page.evaluate(({title,text})=>{let el=document.getElementById('demo-caption');if(!el){el=document.createElement('div');el.id='demo-caption';document.body.appendChild(el);}Object.assign(el.style,{position:'fixed',bottom:'12px',left:'258px',right:'20px',zIndex:99999,background:'#102d3ef0',color:'white',padding:'13px 20px',borderRadius:'8px',fontFamily:'Arial',fontSize:'16px',lineHeight:'1.5',boxShadow:'0 2px 15px #0003'});el.replaceChildren();const b=document.createElement('b');b.textContent=title+' — ';el.appendChild(b);el.appendChild(document.createTextNode(text));},{title,text});
  await page.waitForTimeout(39000);
 }
 await chapter('1. Business user and scope','Group 8 presents BedFlow for a hospital operations coordinator. Public synthetic history, not a live hospital or clinical tool. Eight KPI cards use the actual successful Spark snapshot.');
 await chapter('2. Demand and filters','Compare date ranges and service proxies. Capacity is explicitly assumed. All charts use the same curated SQLite snapshot.',async()=>{await page.locator('#service').selectOption({label:'General inpatient proxy'});await page.locator('#apply').click();await page.waitForFunction(()=>!document.querySelector('#apply').disabled);});
 await chapter('3. LOS and demand patterns','Completed-stay LOS is selected by discharge date; bed-hours are clipped to the period. Weekday rates include zero-activity calendar days. These patterns are associations, not causes.',async()=>{await page.locator('#service').selectOption('All');await page.locator('#apply').click();await page.waitForFunction(()=>!document.querySelector('#apply').disabled);await page.locator('[data-page="patterns"]').click();});
 await chapter('4. Historical planning replay','Masked active cases have elapsed stay and admission-time estimates. Eventual discharge and actual LOS are withheld. The replay date is separate from the trend range.',async()=>{await page.locator('[data-page="worklist"]').click();await page.waitForTimeout(500);});
 await chapter('5. Human review','The review flag is an operational prompt, not permission to discharge. Mark reviewed is session-only, not an audited clinical workflow.',async()=>{if(await page.locator('[data-review]').count())await page.locator('[data-review]').first().click();});
 await chapter('6. Capacity scenario','This example delays every selected discharge by 24 hours and re-merges patient overlaps. Added bed pressure is hypothetical, not a forecast, causal effect or financial saving.',async()=>{await page.locator('[data-page="scenario"]').click();await page.locator('#delay').fill('24');await page.locator('#delay').dispatchEvent('input');await page.locator('#run-scenario').click();});
 await chapter('7. Honest model evaluation','Chronological test starts in 2018. Random forest improves macro-F1 and Brier versus the prior baseline but has lower accuracy. Calibration, returning-patient overlap and patient-disjoint sensitivity are disclosed.',async()=>{await page.locator('[data-page="model"]').click();});
 await chapter('8. Error and subgroup review','The model misses 72 of 186 over-one-day stays at threshold 0.5. Young-adult recall is zero. Small subgroup metrics are suppressed. No clinical validity is claimed.',async()=>{await page.locator('#subgroup-table').scrollIntoViewIfNeeded();});
 await chapter('9. Data quality and handover','53,346 source encounters become 1,696 merged stays; three intervals over the 90-day review rule are preserved but held out of serving. Runbook, tests, source and real outputs accompany the report.',async()=>{await page.locator('[data-page="quality"]').click();await page.evaluate(()=>window.scrollTo(0,0));});
 const remaining=361000-(Date.now()-started);if(remaining>0)await page.waitForTimeout(remaining);
 const video=page.video();await context.close();const saved=await video.path();fs.renameSync(saved,path.join(root,'evidence/video/BedFlow_Group8_Demo.webm'));await browser.close();console.log('DEMO_SAVED',Date.now()-started);
})().catch(e=>{console.error(e);process.exit(1);});
