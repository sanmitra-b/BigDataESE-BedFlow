"""Retrieve official public synthetic sample without credentials or unsafe extraction."""
import hashlib,json,os,urllib.request,zipfile,shutil
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(os.environ.get('BEDFLOW_ROOT',Path(__file__).resolve().parents[1]))
URL='https://synthetichealth.github.io/synthea-sample-data/downloads/synthea_sample_data_csv_apr2020.zip'
EXPECTED_SHA256='4194b18c11eaedcf0d5d5dd448d8ac9661f14381e2ef9f109215dc42266cd38a'

def fetch():
    raw=ROOT/'data/raw';raw.mkdir(parents=True,exist_ok=True)
    target=raw/'synthea_sample_data_csv_apr2020.zip'
    if not target.exists():
        temporary=target.with_suffix('.download')
        try:
            with urllib.request.urlopen(URL,timeout=60) as source,temporary.open('wb') as dest:shutil.copyfileobj(source,dest)
            with zipfile.ZipFile(temporary) as z:
                if not {'csv/encounters.csv','csv/patients.csv'}.issubset(z.namelist()):raise ValueError('unexpected archive layout')
            os.replace(temporary,target)
        finally:
            if temporary.exists():temporary.unlink()
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    if digest!=EXPECTED_SHA256:raise ValueError('source does not match the reviewed April 2020 archive; investigate the data version before proceeding')
    previous=raw/'provenance.json'
    if previous.exists() and json.loads(previous.read_text())['sha256']!=digest:raise ValueError('raw source checksum changed; investigate before rebuilding')
    metadata={'source_url':URL,'source_page':'https://synthetichealth.github.io/downloads.html',
              'sha256':digest,'bytes':target.stat().st_size,'retrieved_at':datetime.now(timezone.utc).isoformat(),
              'synthetic':True,'data_terms':'Public Synthea sample: unrestricted secondary use statement on official download page; citation requested.',
              'software_license':'Synthea software: Apache-2.0; sample usage statement is recorded separately.'}
    if previous.exists():metadata['retrieved_at']=json.loads(previous.read_text())['retrieved_at']
    previous.write_text(json.dumps(metadata,indent=2)+'\n')
    print('SOURCE VERIFIED',digest,'bytes',metadata['bytes'])
    return target,metadata

if __name__=='__main__':fetch()
