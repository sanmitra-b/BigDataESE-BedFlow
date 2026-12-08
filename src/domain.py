"""Small pure functions shared by validation, serving and tests."""
from datetime import datetime,timezone,timedelta
import hashlib

def utc(value):
    d=datetime.fromisoformat(value.replace('Z','+00:00'))
    if d.tzinfo is None:raise ValueError('timestamp must include timezone')
    return d.astimezone(timezone.utc)

def token(value):
    return hashlib.sha256(('group8-synthea:'+value).encode()).hexdigest()[:20]

def service_proxy(description):
    s=(description or '').lower()
    if any(w in s for w in ['surg','orthopedic','thoracic']):return 'Surgical admission proxy'
    if 'rehabilitation' in s or 'detox' in s:return 'Rehabilitation proxy'
    if 'gynecology' in s:return 'Womens service proxy'
    return 'General inpatient proxy'

def validate_encounter(row):
    reasons=[]
    if not row.get('Id') or not row.get('PATIENT'):reasons.append('missing_identifier')
    try:
        start,stop=utc(row.get('START','')),utc(row.get('STOP',''))
        if stop<=start:reasons.append('nonpositive_interval')
    except (ValueError,TypeError):reasons.append('invalid_timestamp')
    allowed={'inpatient','ambulatory','outpatient','urgentcare','emergency','wellness'}
    if row.get('ENCOUNTERCLASS') not in allowed:reasons.append('unknown_encounter_class')
    return reasons

def merge_intervals(intervals):
    out=[]
    for start,stop in sorted(intervals):
        if out and start<=out[-1][1]:out[-1]=(out[-1][0],max(stop,out[-1][1]))
        else:out.append((start,stop))
    return out

def overlap_hours(start,stop,left,right):
    return max(0,(min(stop,right)-max(start,left)).total_seconds()/3600)

def scenario_hours(records,left,right,delay_hours=0):
    """Union patient intervals after extending each stop; no double-counted beds."""
    grouped={}
    for r in records:
        grouped.setdefault(r['patient_key'],[]).append((utc(r['admission']),utc(r['discharge'])+timedelta(hours=delay_hours)))
    return sum(overlap_hours(a,b,left,right) for v in grouped.values() for a,b in merge_intervals(v))
