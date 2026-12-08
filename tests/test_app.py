import os,secrets,time,csv,io
from pathlib import Path
import pytest
from app import create_app

ROOT=Path(os.environ.get('BEDFLOW_ROOT',Path(__file__).resolve().parents[1]))
@pytest.fixture
def client():
    key=secrets.token_urlsafe(24);app=create_app(ROOT,token_override=key);app.config['TESTING']=True
    client=app.test_client();client.post('/login',data={'token':key});return client
def test_unauthenticated_api_denied():
    c=create_app(ROOT,token_override=secrets.token_urlsafe(24)).test_client()
    assert c.get('/api/meta').status_code==401
def test_bad_token_not_accepted():
    c=create_app(ROOT,token_override=secrets.token_urlsafe(24)).test_client();c.post('/login',data={'token':'invalid'})
    assert c.get('/api/overview').status_code==401
def test_host_header_blocked(client):assert client.get('/api/meta',headers={'Host':'outside.example'}).status_code==403
def test_pipeline_to_ui_integration(client):
    m=client.get('/api/meta').get_json();r=client.get('/api/overview').get_json()
    assert m['quality']['merged_stays']>100
    assert r['kpis']['admissions']>0 and len(r['daily'])>0
    assert client.get('/').status_code==200
def test_asof_cases_mask_future_information(client):
    meta=client.get('/api/meta').get_json();r=client.get('/api/worklist?asof='+meta['default_asof']).get_json()
    assert r['n']>0
    for case in r['cases']:
        assert not set(case)&{'discharge','los_hours','over_24h','patient_key'}
        assert case['elapsed_hours']>=0
def test_filter_matches_selected_service(client):
    service=client.get('/api/meta').get_json()['services'][0]
    r=client.get('/api/overview',query_string={'service':service}).get_json()
    assert all(row['service_line']==service for row in r['services'])
@pytest.mark.parametrize('args',[{'start':'not-a-date'},{'service':"' OR 1=1 --"},{'beds':'0'},{'start':'2021-01-01'},{'end':'2017-01-01'},{'beds':'many'}])
def test_invalid_filter_inputs_rejected(client,args):assert client.get('/api/overview',query_string=args).status_code==400
def test_invalid_scenario_rejected(client):assert client.get('/api/scenario?delay=100').status_code==400
def test_export_has_no_identifiers(client):
    r=client.get('/api/export.csv');assert r.status_code==200
    rows=list(csv.DictReader(io.StringIO(r.data.decode())));assert rows
    assert set(rows[0])=={'date','admissions','discharges','bed_hours','midnight_census'}
def test_model_endpoint_context(client):
    m=client.get('/api/model').get_json();assert 'test_baseline' in m and 'calibration' in m and 'subgroups' in m
def test_logout_revokes_session(client):
    client.post('/logout');assert client.get('/api/meta').status_code==401
def test_api_response_time_small_data(client):
    times=[]
    for _ in range(20):
        t=time.perf_counter();r=client.get('/api/overview');times.append(time.perf_counter()-t);assert r.status_code==200
    assert sorted(times)[18]<2
def test_missing_snapshot_is_safe(tmp_path):
    key=secrets.token_urlsafe(24);c=create_app(tmp_path,token_override=key).test_client();c.post('/login',data={'token':key})
    assert c.get('/api/meta').status_code==503
