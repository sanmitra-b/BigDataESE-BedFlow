import csv,io,json,os,sqlite3,zipfile
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone,timedelta
import numpy as np
from src.domain import utc,merge_intervals,overlap_hours
from src.serving import Store

ROOT=Path(os.environ.get('BEDFLOW_ROOT',Path(__file__).resolve().parents[1]))

def test_actual_source_to_merged_stays_independently():
    st=Store(ROOT);raw=ROOT/'data/raw/synthea_sample_data_csv_apr2020.zip'
    with zipfile.ZipFile(raw) as z:rows=list(csv.DictReader(io.TextIOWrapper(z.open('csv/encounters.csv'))))
    grouped=defaultdict(list)
    for row in rows:
        if row['ENCOUNTERCLASS']=='inpatient':grouped[row['PATIENT']].append((utc(row['START']),utc(row['STOP'])))
    merged=[v for values in grouped.values() for v in merge_intervals(values)]
    assert len(rows)==st.manifest['quality']['raw_encounters']
    assert len(merged)==st.manifest['quality']['merged_stays']
    left,right=utc('2010-01-01T00:00:00Z'),utc('2020-04-29T00:00:00Z')
    expected=sum(overlap_hours(a,b,left,right) for a,b in merged if (b-a).total_seconds()/3600<=90*24)
    actual=st.query('SELECT SUM(bed_hours) n FROM daily')[0]['n']
    assert abs(actual-expected)<1e-6
    assert len([1 for a,b in merged if (b-a).total_seconds()/3600>90*24])==st.manifest['quality']['stays_over_90_days']

def test_actual_episodes_have_no_patient_overlap():
    st=Store(ROOT);rows=st.query('SELECT patient_key,admission,discharge FROM stays ORDER BY patient_key,admission')
    last={}
    for row in rows:
        assert utc(row['discharge'])>utc(row['admission'])
        if row['patient_key'] in last:assert utc(row['admission'])>last[row['patient_key']]
        last[row['patient_key']]=utc(row['discharge'])

def test_model_features_and_label_availability():
    m=Store(ROOT).manifest['model_metrics']
    assert set(m['feature_allowlist'])=={'age','admission_hour','admission_weekday','admission_month','prior_admissions_365d'}
    assert m['training_label_cutoff']<'2018-01-01T00:00:00Z'
    assert m['patient_disjoint_sensitivity']['status']=='executed'
    assert m['patient_disjoint_sensitivity']['patient_overlap']==0

def test_model_metrics_match_exported_predictions():
    st=Store(ROOT);rows=list(csv.DictReader((st.work/'test_predictions.csv').open()))
    y=np.array([int(r['actual_over_24h']) for r in rows]);p=np.array([float(r['probability']) for r in rows])
    m=st.manifest['model_metrics']['test_model']
    assert len(rows)==m['n']
    assert abs(float(np.mean((p-y)**2))-m['brier'])<1e-10
    assert abs(float(np.mean((p>=.5)==y))-m['accuracy'])<1e-10
    assert sum(sum(r) for r in m['confusion_matrix'])==len(rows)

def test_serving_schema_minimum_necessary():
    st=Store(ROOT);cols={r['name'].lower() for r in st.query('PRAGMA table_info(stays)')}
    assert not cols&{'name','first','last','birthdate','birth','ssn','address','email','phone','patient','provider','organization','total_claim_cost'}
    assert {'case_id','service_line','admission','discharge','planning_probability'}<=cols

def test_calendar_complete_and_nonnegative():
    st=Store(ROOT);rows=st.query('SELECT COUNT(*) n,MIN(bed_hours) minimum FROM daily')
    assert rows[0]['n']==3771*len(st.services)
    assert rows[0]['minimum']>=0

def test_scenario_zero_matches_curated_baseline_and_is_monotonic():
    st=Store(ROOT)
    for service in ['All']+st.services:
        base=st.overview('2018-01-01','2020-04-28',service,10)
        a=st.scenario('2018-01-01','2020-04-28',service,10,0)
        b=st.scenario('2018-01-01','2020-04-28',service,10,24)
        assert abs(a['baseline_bed_hours']-base['kpis']['bed_hours'])<1e-6
        assert abs(a['added_bed_hours'])<1e-6
        assert b['scenario_bed_hours']>=a['scenario_bed_hours']

def test_kpi_numerators_against_serving_records():
    st=Store(ROOT);r=st.overview('2018-01-01','2019-12-31','All',10)
    admissions=st.query("SELECT COUNT(*) n FROM stays WHERE admission>='2018-01-01' AND admission<'2020-01-01'")[0]['n']
    discharges=st.query("SELECT los_hours FROM stays WHERE discharge>='2018-01-01' AND discharge<'2020-01-01'")
    assert r['kpis']['admissions']==admissions
    assert r['kpis']['discharges']==len(discharges)
    assert abs(r['kpis']['mean_los_hours']-np.mean([x['los_hours'] for x in discharges]))<1e-9

def test_failure_preserves_published_snapshot(tmp_path,monkeypatch):
    import src.pipeline as module
    folder=tmp_path/'data/curated';folder.mkdir(parents=True);file=folder/'current.json';file.write_text('{"status":"previous-success"}')
    monkeypatch.setattr(module,'ROOT',tmp_path)
    def fail():raise RuntimeError('injected test failure')
    monkeypatch.setattr(module,'build',fail)
    import pytest
    with pytest.raises(RuntimeError):module.main()
    assert file.read_text()=='{"status":"previous-success"}'
    assert json.loads((tmp_path/'logs/last_failure.json').read_text())['status']=='failed'
