from datetime import datetime,timezone,timedelta
import pytest
from src.domain import utc,merge_intervals,overlap_hours,validate_encounter,service_proxy,scenario_hours,token

def valid():return {'Id':'test','PATIENT':'p','START':'2019-01-01T00:00:00Z','STOP':'2019-01-02T00:00:00Z','ENCOUNTERCLASS':'inpatient'}

def test_valid_encounter():assert validate_encounter(valid())==[]
@pytest.mark.parametrize('field,value,reason',[
    ('START','not-a-date','invalid_timestamp'),('STOP','','invalid_timestamp'),
    ('STOP','2018-01-01T00:00:00Z','nonpositive_interval'),('Id','','missing_identifier'),
    ('PATIENT','','missing_identifier'),('ENCOUNTERCLASS','unknown','unknown_encounter_class')])
def test_invalid_records(field,value,reason):
    row=valid();row[field]=value;assert reason in validate_encounter(row)
def test_timezone_required():
    with pytest.raises(ValueError):utc('2019-01-01T00:00:00')
def test_timezone_conversion():assert utc('2019-01-01T05:30:00+05:30')==utc('2019-01-01T00:00:00Z')
def test_overlapping_nested_and_touching_intervals():
    assert merge_intervals([(1,5),(2,3),(4,8),(8,9),(12,14)])==[(1,9),(12,14)]
def test_disjoint_intervals_remain_separate():assert merge_intervals([(4,7),(1,2)])==[(1,2),(4,7)]
def test_empty_intervals():assert merge_intervals([])==[]
def test_half_open_discharge_boundary():
    a=utc('2019-01-01T00:00:00Z');assert overlap_hours(a,a+timedelta(days=1),a+timedelta(days=1),a+timedelta(days=2))==0
def test_clipped_bed_hours():
    a=utc('2019-01-01T00:00:00Z');assert overlap_hours(a,a+timedelta(days=2),a,a+timedelta(days=1))==24
def test_delayed_overlaps_do_not_double_count():
    data=[{'patient_key':'p','admission':'2019-01-01T00:00:00Z','discharge':'2019-01-02T00:00:00Z'},
          {'patient_key':'p','admission':'2019-01-02T02:00:00Z','discharge':'2019-01-03T00:00:00Z'}]
    a=utc('2019-01-01T00:00:00Z');b=utc('2019-01-04T00:00:00Z')
    assert scenario_hours(data,a,b,0)==46
    assert scenario_hours(data,a,b,6)==54
@pytest.mark.parametrize('description,expected',[
 ('Admission to surgical department','Surgical admission proxy'),('Drug rehabilitation and detoxification','Rehabilitation proxy'),
 ('Gynecology service','Womens service proxy'),('Encounter Inpatient','General inpatient proxy')])
def test_service_mapping(description,expected):assert service_proxy(description)==expected
def test_pseudonyms_are_stable_and_not_uuid():assert token('source-id')==token('source-id') and len(token('source-id'))==20 and '-' not in token('source-id')
