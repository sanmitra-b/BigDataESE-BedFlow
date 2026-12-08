"""Rebuild unchanged data and compare deterministic artifacts; real execution, not fixtures."""
import json,os,subprocess,sys
from pathlib import Path
from src.serving import Store
from scripts.audit import checksums
root=Path(os.environ.get('BEDFLOW_ROOT',Path(__file__).resolve().parents[1]))
first=Store(root);before=checksums(first)
with (root/'logs/repeat_pipeline.log').open('w') as log:
    subprocess.run([sys.executable,'-m','src.pipeline'],cwd=root,stdout=log,stderr=subprocess.STDOUT,check=True)
second=Store(root);after=checksums(second)
record={'status':'PASS' if before==after else 'FAIL','first_run':first.manifest['run_id'],'second_run':second.manifest['run_id'],'artifacts':[{'file':name,'first_sha256':before[name],'second_sha256':after[name],'equal':before[name]==after[name]} for name in before],'note':'Run timestamps, paths, pipeline duration and Spark application IDs are intentionally not byte-identical. These four ordered numerical/model artifacts must be.'}
(root/'evidence/repeatability.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2));assert before==after,'repeatability mismatch'
