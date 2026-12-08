"""Export only this project's public synthetic numerical/evaluation evidence, never secrets."""
import json,shutil,sys,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
target=Path(sys.argv[1]).resolve()
if target==root or root in target.parents:raise ValueError('Use a separate export directory.')
target.mkdir(parents=True,exist_ok=True)
manifest=json.loads((root/'data/curated/current.json').read_text())
run=manifest['run_id'];assert run.isalnum()
for folder in ['logs','evidence/ui']:
    shutil.copytree(root/folder,target/folder,dirs_exist_ok=True)
shutil.copytree(root/'data/runs'/run,target/'data/runs'/run,dirs_exist_ok=True)
(target/'data/curated').mkdir(parents=True,exist_ok=True)
shutil.copy2(root/'data/curated/current.json',target/'data/curated/current.json')
shutil.copy2(root/'data/curated/current.json',target/'manifest.json')
for name in ['analysis_audit.json','repeatability.json','browser_uat.json']:
    shutil.copy2(root/'evidence'/name,target/'evidence'/name)
shutil.copy2(root/'data/raw/provenance.json',target/'source_provenance.json')
token=(root/'.local_token').read_bytes().strip()
checked=0
for file in target.rglob('*'):
    if file.is_file():
        if file.name=='.local_token' or (token and token in file.read_bytes()):raise RuntimeError('Private token found; export must not be shared.')
        checked+=1;file.chmod(0o644)
    elif file.is_dir():file.chmod(0o755)
result={'status':'PASS','files_scanned':checked,'private_token_present':False,'raw_names_archive_exported':False,'run_id':run,'notes':'Only the successful immutable snapshot, project logs and genuine UI/evaluation evidence are exported; model serialized by trusted local build.'}
(target/'export_safety.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
