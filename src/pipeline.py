"""Raw → validated → Spark interval union → curated snapshot with atomic publication."""
import csv,io,json,os,time,sqlite3,traceback,fcntl,hashlib,importlib.metadata
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from .fetch_data import fetch,ROOT
from .domain import validate_encounter,token,service_proxy
from .modeling import train_models

def build():
    from pyspark.sql import SparkSession,functions as F,Window
    import zipfile,pandas as pd
    started=time.perf_counter();run=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')
    work=ROOT/'data/runs'/run;work.mkdir(parents=True)
    path,provenance=fetch()
    with zipfile.ZipFile(path) as z:
        er=csv.DictReader(io.TextIOWrapper(z.open('csv/encounters.csv')))
        pr=csv.DictReader(io.TextIOWrapper(z.open('csv/patients.csv')))
        if not {'Id','PATIENT','START','STOP','ENCOUNTERCLASS'}.issubset(er.fieldnames or []):raise ValueError('required encounter schema missing')
        if not {'Id','BIRTHDATE','GENDER'}.issubset(pr.fieldnames or []):raise ValueError('required patient schema missing')
        encounters=list(er);patients=list(pr)
    patient_ids={r['Id'] for r in patients}
    if len(patient_ids)!=len(patients):raise ValueError('patient primary keys are not unique')
    good=[];quarantine=[];seen=set();duplicates=0;classes=Counter();optional_missing=Counter()
    for row in sorted(encounters,key=lambda r:(r.get('Id',''),r.get('START',''),r.get('STOP',''))):
        reasons=validate_encounter(row)
        if row.get('PATIENT') not in patient_ids:reasons.append('orphan_patient_reference')
        if reasons:quarantine.append({'encounter_key':token(row.get('Id','unknown')),'reasons':reasons});continue
        if row['Id'] in seen:duplicates+=1;continue
        seen.add(row['Id']);classes[row['ENCOUNTERCLASS']]+=1
        good.append((token(row['Id']),token(row['PATIENT']),row['START'],row['STOP'],row['ENCOUNTERCLASS'],service_proxy(row.get('DESCRIPTION'))))
    demo=[(token(r['Id']),r.get('BIRTHDATE',''),r.get('GENDER','Unknown')) for r in patients]
    quality={'raw_encounters':len(encounters),'raw_synthetic_patients':len(patients),'valid_encounters':len(good),'quarantined':len(quarantine),'duplicate_encounter_ids':duplicates,'classes':dict(classes),'source_is_synthetic':True}
    (work/'quarantine.json').write_text(json.dumps(quarantine,indent=2)+'\n')
    s=(SparkSession.builder.appName('Group8BedFlowPipeline').master('local[4]')
       .config('spark.sql.shuffle.partitions','4').config('spark.sql.session.timeZone','UTC')
       .config('spark.ui.showConsoleProgress','false').getOrCreate())
    s.sparkContext.setLogLevel('ERROR')
    try:
        raw=s.createDataFrame(good,'encounter_key string,patient_key string,start_raw string,stop_raw string,encounter_class string,service_line string')
        valid=(raw.withColumn('admission',F.to_timestamp('start_raw')).withColumn('discharge',F.to_timestamp('stop_raw')).drop('start_raw','stop_raw'))
        valid.write.mode('overwrite').parquet((work/'validated_parquet').as_uri())
        inpatient=valid.filter(F.col('encounter_class')=='inpatient')
        w=Window.partitionBy('patient_key').orderBy('admission','discharge','encounter_key')
        marked=(inpatient.withColumn('previous_max_stop',F.max('discharge').over(w.rowsBetween(Window.unboundedPreceding,-1)))
                .withColumn('new_stay',F.when(F.col('previous_max_stop').isNull()|(F.col('admission')>F.col('previous_max_stop')),1).otherwise(0))
                .withColumn('stay_group',F.sum('new_stay').over(w.rowsBetween(Window.unboundedPreceding,Window.currentRow))))
        episodes=(marked.groupBy('patient_key','stay_group').agg(F.min('admission').alias('admission'),F.max('discharge').alias('discharge'),F.count('*').alias('source_encounters'),F.min(F.struct('admission','encounter_key','service_line')).alias('first'))
                  .withColumn('service_line',F.col('first.service_line')).drop('first')
                  .withColumn('case_id',F.substring(F.sha2(F.concat_ws(':','patient_key',F.col('stay_group').cast('string')),256),1,16)))
        demographics=s.createDataFrame(demo,'patient_key string,birth_raw string,sex string').withColumn('birth',F.to_date('birth_raw')).drop('birth_raw')
        episodes=(episodes.join(demographics,'patient_key','left').withColumn('age',F.floor(F.months_between('admission','birth')/12))
                  .withColumn('age',F.when(F.col('age').between(0,115),F.col('age')).otherwise(F.lit(None).cast('double'))).drop('birth')
                  .withColumn('age_band',F.when(F.col('age')<18,'0-17').when(F.col('age')<40,'18-39').when(F.col('age')<65,'40-64').when(F.col('age')>=65,'65+').otherwise('Unknown'))
                  .withColumn('los_hours',(F.col('discharge').cast('long')-F.col('admission').cast('long'))/3600)
                  .withColumn('over_24h',(F.col('los_hours')>24).cast('int')))
        past=Window.partitionBy('patient_key').orderBy(F.col('admission').cast('long')).rangeBetween(-365*86400,-1)
        episodes=(episodes.withColumn('prior_admissions_365d',F.count('*').over(past))
                  .withColumn('admission_hour',F.hour('admission')).withColumn('admission_weekday',F.dayofweek('admission'))
                  .withColumn('admission_month',F.month('admission')).cache())
        episodes.createOrReplaceTempView('stays')
        print('SPARK APPLICATION',s.sparkContext.applicationId,'MASTER',s.sparkContext.master)
        print('QUALITY',quality);print('INPATIENT RECORDS',inpatient.count(),'MERGED STAYS',episodes.count())
        episodes.groupBy('service_line').agg(F.count('*').alias('stays'),F.avg('los_hours').alias('mean_los_hours')).show(truncate=False)
        episodes.write.mode('overwrite').parquet((work/'transformed_stays_parquet').as_uri())
        all_stays=episodes
        flagged_count=episodes.filter(F.col('los_hours')>90*24).count()
        source_max_los=episodes.agg(F.max('los_hours')).first()[0]
        # Analytical review rule only, not a statement about clinical plausibility.
        episodes=episodes.filter(F.col('los_hours')<=90*24)
        # Operational calendar excludes pre-2010 synthetic lifetime history.
        left='2010-01-01';right='2020-04-29'
        occupied=(episodes.filter((F.col('discharge')>F.lit(left).cast('timestamp'))&(F.col('admission')<F.lit(right).cast('timestamp')))
                  .withColumn('first_day',F.to_date(F.greatest(F.col('admission'),F.lit(left).cast('timestamp'))))
                  .withColumn('last_day',F.to_date(F.least(F.expr('discharge - INTERVAL 1 MICROSECOND'),F.expr("timestamp '2020-04-29 00:00:00' - INTERVAL 1 MICROSECOND"))))
                  .withColumn('date',F.explode(F.sequence('first_day','last_day')))
                  .withColumn('day_start',F.col('date').cast('timestamp'))
                  .withColumn('day_end',F.expr('day_start + INTERVAL 1 DAY'))
                  .withColumn('bed_hours',(F.least('discharge','day_end').cast('long')-F.greatest('admission','day_start').cast('long'))/3600)
                  .withColumn('midnight_census',((F.col('admission')<=F.col('day_start'))&(F.col('discharge')>F.col('day_start'))).cast('int')))
        beds=occupied.groupBy('date','service_line').agg(F.sum('bed_hours').alias('bed_hours'),F.sum('midnight_census').alias('midnight_census'))
        admissions=episodes.groupBy(F.to_date('admission').alias('date'),'service_line').agg(F.count('*').alias('admissions'))
        discharges=episodes.groupBy(F.to_date('discharge').alias('date'),'service_line').agg(F.count('*').alias('discharges'))
        calendar=s.sql("SELECT explode(sequence(date '2010-01-01',date '2020-04-28')) AS date").crossJoin(episodes.select('service_line').distinct())
        daily=calendar.join(beds,['date','service_line'],'left').join(admissions,['date','service_line'],'left').join(discharges,['date','service_line'],'left').fillna(0)
        daily.write.mode('overwrite').parquet((work/'curated_daily_parquet').as_uri())
        (work/'spark_plan.txt').write_text(daily._jdf.queryExecution().executedPlan().toString())
        stay_pd=episodes.orderBy('admission','patient_key','case_id').withColumn('admission',F.date_format('admission',"yyyy-MM-dd'T'HH:mm:ss'Z'")).withColumn('discharge',F.date_format('discharge',"yyyy-MM-dd'T'HH:mm:ss'Z'")).drop('stay_group').toPandas()
        daily_pd=daily.orderBy('date','service_line').withColumn('date',F.col('date').cast('string')).toPandas()
        quality.update({'inpatient_records':inpatient.count(),'merged_stays':all_stays.count(),'serving_stays':len(stay_pd),'overlaps_merged':inpatient.count()-all_stays.count(),'missing_age':int(stay_pd.age.isna().sum()),'daily_rows':len(daily_pd),'analysis_start':left,'analysis_end':'2020-04-28',
                        'stays_over_90_days':flagged_count,'maximum_los_hours':float(source_max_los),'outlier_policy':'All source stays remain in transformed data. Three intervals over the disclosed 90-day analytical review threshold are held out of operational/model serving data; this is not a clinical limit.'})
        (work/'flagged_intervals.json').write_text(json.dumps([r.asDict() for r in all_stays.filter(F.col('los_hours')>90*24).select('case_id','los_hours','service_line').collect()],indent=2)+'\n')
        assert quality['merged_stays']>100 and (daily_pd.bed_hours>=0).all()
        stay_pd.to_csv(work/'stays.csv',index=False);daily_pd.to_csv(work/'daily.csv',index=False)
        metrics,predictions=train_models(stay_pd,work)
        stay_pd=stay_pd.merge(predictions,on='case_id',how='left')
        # Dedicated read-only serving database; no names, DOB, costs or source UUIDs.
        with sqlite3.connect(work/'bedflow.sqlite') as db:
            stay_pd.to_sql('stays',db,index=False)
            daily_pd.to_sql('daily',db,index=False)
            db.execute('CREATE INDEX stays_dates ON stays(admission,discharge,service_line)')
            db.execute('CREATE INDEX daily_dates ON daily(date,service_line)')
        quality['pipeline_seconds']=time.perf_counter()-started
        versions={p:importlib.metadata.version(p) for p in ['pyspark','pandas','scikit-learn','numpy','scipy','Flask']}
        manifest={'run_id':run,'status':'success','completed_at':datetime.now(timezone.utc).isoformat(),'quality':quality,'provenance':provenance,'versions':versions,'spark_application_id':s.sparkContext.applicationId,'master':'local[4]','database':str(work/'bedflow.sqlite'),'work_dir':str(work),'model_metrics':metrics,'synthetic':True,'clinical_use':False}
        (work/'manifest.json').write_text(json.dumps(manifest,indent=2,default=str)+'\n')
        current=ROOT/'data/curated';current.mkdir(parents=True,exist_ok=True)
        temp=current/'current.tmp';temp.write_text(json.dumps(manifest,indent=2,default=str)+'\n');os.replace(temp,current/'current.json')
        print('PIPELINE SUCCESS',json.dumps(quality,default=str),flush=True)
        return manifest
    finally:s.stop()

def main():
    (ROOT/'logs').mkdir(parents=True,exist_ok=True)
    with (ROOT/'logs/pipeline.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:build()
        except Exception as error:
            failure={'status':'failed','at':datetime.now(timezone.utc).isoformat(),'error_type':type(error).__name__,'message':str(error)}
            (ROOT/'logs/last_failure.json').write_text(json.dumps(failure,indent=2)+'\n')
            traceback.print_exc();raise

if __name__=='__main__':main()
