"""Read-only serving layer with explicit KPI denominators and as-of masking."""
import json,sqlite3
from pathlib import Path
from datetime import datetime,timedelta,timezone
import numpy as np
from .domain import utc,scenario_hours

class Store:
    def __init__(self,root):
        self.root=Path(root)
        current=self.root/'data/curated/current.json'
        if not current.exists():raise FileNotFoundError('No successful pipeline snapshot. Run the pipeline first.')
        self.manifest=json.loads(current.read_text());self.work=self.root/'data/runs'/self.manifest['run_id']
        self.database=self.work/'bedflow.sqlite'
        if not self.database.exists():raise FileNotFoundError('Serving database missing; restore or rebuild the successful snapshot.')
    def query(self,sql,args=()):
        with sqlite3.connect(self.database.as_uri()+'?mode=ro',uri=True) as db:
            db.row_factory=sqlite3.Row
            return [dict(r) for r in db.execute(sql,args).fetchall()]
    @property
    def services(self):return [r['service_line'] for r in self.query('SELECT DISTINCT service_line FROM stays ORDER BY service_line')]
    def filters(self,start,end,service='All'):
        try:a=datetime.strptime(start,'%Y-%m-%d').replace(tzinfo=timezone.utc);b=datetime.strptime(end,'%Y-%m-%d').replace(tzinfo=timezone.utc)+timedelta(days=1)
        except ValueError:raise ValueError('Dates must use YYYY-MM-DD.')
        if a>=b or (b-a).days>4000:raise ValueError('Choose an ordered date range of at most 4,000 days.')
        if start<'2010-01-01' or end>'2020-04-28':raise ValueError('Select dates within the observed operational window 2010-01-01 to 2020-04-28.')
        if service!='All' and service not in self.services:raise ValueError('Unknown service proxy.')
        return a,b
    def overview(self,start,end,service,beds):
        a,b=self.filters(start,end,service)
        if not 1<=beds<=500:raise ValueError('Assumed beds must be between 1 and 500.')
        extra='' if service=='All' else ' AND service_line=?';params=[] if service=='All' else [service]
        daily=self.query('SELECT date,SUM(admissions) admissions,SUM(discharges) discharges,SUM(bed_hours) bed_hours,SUM(midnight_census) midnight_census FROM daily WHERE date>=? AND date<=?'+extra+' GROUP BY date ORDER BY date',[start,end]+params)
        completed=self.query('SELECT los_hours,service_line,age_band,sex FROM stays WHERE discharge>=? AND discharge<?'+extra,[a.strftime('%Y-%m-%dT%H:%M:%SZ'),b.strftime('%Y-%m-%dT%H:%M:%SZ')]+params)
        n=(b-a).days;hours=sum(r['bed_hours'] for r in daily);los=[r['los_hours'] for r in completed]
        kpi={'admissions':int(sum(r['admissions'] for r in daily)),'discharges':int(sum(r['discharges'] for r in daily)),
             'mean_los_hours':float(np.mean(los)) if los else None,'median_los_hours':float(np.median(los)) if los else None,
             'p90_los_hours':float(np.percentile(los,90)) if los else None,'bed_hours':hours,'mean_bed_equivalents':hours/(24*n),
             'occupancy_proxy_percent':100*hours/(24*n*beds),'peak_midnight_census':int(max((r['midnight_census'] for r in daily),default=0)),
             'over_24h_percent':100*sum(v>24 for v in los)/len(los) if los else None,'completed_stays':len(los),'days':n,'assumed_beds':beds}
        services=self.query('SELECT service_line,SUM(admissions) admissions,SUM(bed_hours) bed_hours FROM daily WHERE date>=? AND date<=?'+extra+' GROUP BY service_line ORDER BY admissions DESC',[start,end]+params)
        patterns=[]
        for name in sorted({r['service_line'] for r in completed}):
            values=[r['los_hours'] for r in completed if r['service_line']==name]
            patterns.append({'service_line':name,'n':len(values),'mean_los_hours':float(np.mean(values)),'median_los_hours':float(np.median(values)),'over_24h_percent':100*sum(v>24 for v in values)/len(values)})
        histogram=np.histogram(los,bins=[0,24,25,26,48,72,168,float('inf')])[0].tolist() if los else [0]*7
        weekday=[{'weekday':label,'admissions':sum(r['admissions'] for r in daily if datetime.strptime(r['date'],'%Y-%m-%d').weekday()==i),'calendar_days':sum(datetime.strptime(r['date'],'%Y-%m-%d').weekday()==i for r in daily)} for i,label in enumerate(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'])]
        for r in weekday:r['admissions_per_day']=r['admissions']/r['calendar_days'] if r['calendar_days'] else 0
        return {'filters':{'start':start,'end':end,'service':service},'kpis':kpi,'daily':daily,'services':services,'los_by_service':patterns,'los_histogram':histogram,'weekdays':weekday,'empty':not kpi['admissions'] and not hours,
                'definitions':{'los':'Retrospective completed merged stays discharged within the selected dates.','bed_hours':'Sum of half-open merged patient-stay overlap hours within the selected period.','occupancy':'Bed-hours / (24 × calendar days × assumed beds); cohort proxy, not actual hospital occupancy.'}}
    def worklist(self,asof,service):
        snapshot=datetime.strptime(asof,'%Y-%m-%d').replace(tzinfo=timezone.utc)
        self.filters(asof,asof,service)
        instant=snapshot.strftime('%Y-%m-%dT%H:%M:%SZ');extra='' if service=='All' else ' AND service_line=?'
        args=[instant,instant]+([] if service=='All' else [service])
        cases=self.query('SELECT case_id,admission,service_line,age_band,planning_probability FROM stays WHERE admission<=? AND discharge>?'+extra,args)
        for r in cases:
            elapsed=(snapshot-utc(r['admission'])).total_seconds()/3600;r['elapsed_hours']=round(elapsed,2)
            r['review_flag']=elapsed>24 or (r['planning_probability'] is not None and r['planning_probability']>=.5)
            r['explanation']='Stay already exceeds the one-day planning band.' if elapsed>24 else ('Admission-time model probability exceeds the fixed 0.5 review threshold.' if r['planning_probability'] is not None and r['planning_probability']>=.5 else 'No configured planning flag; routine operational review only.')
            if r['planning_probability'] is None:r['explanation']+=' No admission-time model is available for admissions before 2018.'
        cases.sort(key=lambda r:(-r['review_flag'],-r['elapsed_hours'],r['case_id']))
        return {'asof':instant,'cases':cases,'n':len(cases),'limitations':'Historical synthetic replay. Final discharge and actual LOS are intentionally withheld from active cases. Flags never authorize clinical action.'}
    def scenario(self,start,end,service,beds,delay):
        a,b=self.filters(start,end,service)
        if not 1<=beds<=500 or not 0<=delay<=48:raise ValueError('Scenario bounds: 1–500 assumed beds, 0–48 added delay hours.')
        extra='' if service=='All' else ' AND service_line=?'
        records=self.query('SELECT patient_key,admission,discharge FROM stays WHERE admission<? AND discharge>?'+extra,[b.strftime('%Y-%m-%dT%H:%M:%SZ'),(a-timedelta(hours=delay)).strftime('%Y-%m-%dT%H:%M:%SZ')]+([] if service=='All' else [service]))
        base=scenario_hours(records,a,b,0);changed=scenario_hours(records,a,b,delay);denominator=24*(b-a).days*beds
        assert changed>=base-1e-8
        return {'baseline_bed_hours':base,'scenario_bed_hours':changed,'added_bed_hours':changed-base,'baseline_proxy_percent':100*base/denominator,'scenario_proxy_percent':100*changed/denominator,'added_delay_hours':delay,'assumed_beds':beds,'assumptions':'Every selected discharge is delayed by the chosen hours, then patient overlaps are merged again. Capacity is hypothetical. This is not a causal effect, forecast or savings claim.'}
