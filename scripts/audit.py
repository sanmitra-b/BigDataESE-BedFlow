"""Record actual serving results, independent SQL comparisons and local HTTP timing."""
import hashlib,json,os,time,urllib.request,urllib.parse,http.cookiejar
from pathlib import Path
import numpy as np
from src.serving import Store

ROOT=Path(os.environ.get('BEDFLOW_ROOT',Path(__file__).resolve().parents[1]))
def checksums(st):
    return {name:hashlib.sha256((st.work/name).read_bytes()).hexdigest() for name in ['stays.csv','daily.csv','test_predictions.csv','model_metrics.json']}
def main():
    st=Store(ROOT);overview=st.overview('2018-01-01','2020-04-28','All',10)
    k=overview['kpis'];completed=st.query("SELECT los_hours FROM stays WHERE discharge>='2018-01-01T00:00:00Z' AND discharge<'2020-04-29T00:00:00Z'")
    los=[r['los_hours'] for r in completed];daily=st.query("SELECT * FROM daily WHERE date BETWEEN '2018-01-01' AND '2020-04-28'")
    assert k['admissions']==sum(r['admissions'] for r in daily)
    assert k['discharges']==sum(r['discharges'] for r in daily)
    assert abs(k['bed_hours']-sum(r['bed_hours'] for r in daily))<1e-7
    assert abs(k['mean_los_hours']-np.mean(los))<1e-9
    assert abs(k['median_los_hours']-np.median(los))<1e-9
    assert abs(k['p90_los_hours']-np.percentile(los,90))<1e-9
    assert abs(k['mean_bed_equivalents']-k['bed_hours']/(24*k['days']))<1e-9
    assert abs(k['occupancy_proxy_percent']-k['bed_hours']/(24*k['days']*10)*100)<1e-9
    peak=max(overview['daily'],key=lambda r:(r['midnight_census'],r['date']))
    busiest=max(overview['daily'],key=lambda r:(r['admissions'],r['date']))
    weekday=max(overview['weekdays'],key=lambda r:r['admissions_per_day'])
    by_age=st.query("SELECT age_band,COUNT(*) n,AVG(los_hours) mean_los_hours FROM stays WHERE discharge>='2018-01-01T00:00:00Z' AND discharge<'2020-04-29T00:00:00Z' GROUP BY age_band ORDER BY mean_los_hours DESC")
    latest=st.query("SELECT date,SUM(midnight_census) n FROM daily WHERE date>='2018-01-01' GROUP BY date ORDER BY n DESC,date DESC LIMIT 1")[0]
    result={'status':'PASS','independent_kpi_checks':8,'scope':overview['filters'],'assumed_beds':10,'kpis':k,'peak_midnight':peak,'busiest_admissions_day':busiest,'services':overview['services'],'los_by_service':overview['los_by_service'],'los_by_age':by_age,'highest_weekday_rate':weekday,'weekdays':overview['weekdays'],'scenario_24h':st.scenario('2018-01-01','2020-04-28','All',10,24),'replay':st.worklist(latest['date'],'All'),'checksums':checksums(st)}
    jar=http.cookiejar.CookieJar();client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    body=urllib.parse.urlencode({'token':(ROOT/'.local_token').read_text().strip()}).encode()
    client.open('http://127.0.0.1:5088/login',data=body).read()
    timings=[]
    for _ in range(30):
        start=time.perf_counter();r=client.open('http://127.0.0.1:5088/api/overview');assert r.status==200;r.read();timings.append((time.perf_counter()-start)*1000)
    result['api_timing']={'samples':30,'scope':'Warm sequential loopback HTTP overview API on shared local machine; not a load test.','p50_ms':float(np.percentile(timings,50)),'p95_ms':float(np.percentile(timings,95)),'maximum_ms':max(timings),'target_p95_ms':2000}
    assert result['api_timing']['p95_ms']<2000
    (ROOT/'evidence/analysis_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({key:result[key] for key in ['status','independent_kpi_checks','kpis','api_timing']},indent=2))
if __name__=='__main__':main()
