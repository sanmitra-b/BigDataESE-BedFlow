"""Package only scoped source and successful public-synthetic evidence; validate all archives."""
import hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
from xml.etree import ElementTree
root=Path(__file__).resolve().parents[1];out=root/'deliverables';evidence=Path('/tmp/group8-submission-export')
subprocess.run(['git','archive','--format=zip','--prefix=group8-hospital-operations/','HEAD','-o',str(out/'Group8_BedFlow_Source.zip')],cwd=root,check=True)
subprocess.run(['git','bundle','create',str(out/'Group8_BedFlow.git.bundle'),'--all'],cwd=root,check=True)
subprocess.run(['git','bundle','verify',str(out/'Group8_BedFlow.git.bundle')],cwd=root,check=True)
result_zip=out/'Group8_BedFlow_Results_Evidence.zip'
with zipfile.ZipFile(result_zip,'w',zipfile.ZIP_DEFLATED) as z:
    for file in sorted(evidence.rglob('*')):
        if file.is_file() and file.suffix not in {'.mp4','.webm'} and file.name!='video_check.png':z.write(file,'bedflow-evidence/'+str(file.relative_to(evidence)))
shutil.copy2(evidence/'BedFlow_Group8_Demo.mp4',out/'BedFlow_Group8_Demo.mp4')
shutil.copy2(root/'report_render_verified/Group8_BedFlow_Comprehensive_Report.pdf',out/'Group8_BedFlow_Comprehensive_Report.pdf')
for name in ['plan.md','checklist.md']:shutil.copy2(root/name,out/name)
assert len(list((root/'report_render_verified').glob('page-*.png')))==20
tree=ElementTree.parse(evidence/'logs/tests.xml');suites=list(tree.getroot().iter('testsuite'))
assert sum(int(s.attrib['tests']) for s in suites)==47
assert sum(int(s.attrib.get('failures',0))+int(s.attrib.get('errors',0)) for s in suites)==0
assert json.loads((evidence/'evidence/repeatability.json').read_text())['status']=='PASS'
assert len(json.loads((evidence/'evidence/browser_uat.json').read_text())['checks'])==10
audits=[]
for archive in [out/'Group8_BedFlow_Source.zip',result_zip]:
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert not any('.local_token' in name or '/.venv/' in name or '/.git/' in name for name in z.namelist())
        assert not any(name.startswith('/') or '..' in Path(name).parts for name in z.namelist())
        audits.append({'archive':archive.name,'members':len(z.namelist()),'status':'PASS'})
items=['Group8_BedFlow_Comprehensive_Report.docx','Group8_BedFlow_Comprehensive_Report.pdf','Group8_BedFlow_Source.zip','Group8_BedFlow_Results_Evidence.zip','BedFlow_Group8_Demo.mp4','Group8_BedFlow.git.bundle','START_HERE.md','plan.md','checklist.md']
hashes={name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in items}
audit={'status':'PASS','report_pages':20,'pytest_passed':47,'browser_checks_passed':10,'repeatability_artifacts_equal':4,'video_duration_seconds':400.52,'source_and_evidence_archive_checks':audits,'no_private_token_or_environment_in_archives':True,'sha256':hashes,'external_pending':['faculty approval','authorized remote Git publication','actual team contribution review','student narration if required','live demonstration and individual viva','Classroom upload']}
(out/'submission_verification.json').write_text(json.dumps(audit,indent=2)+'\n')
with zipfile.ZipFile(out/'Group8_BedFlow_Complete_Submission.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in items+['submission_verification.json']:z.write(out/name,'Group8_BedFlow_Submission/'+name)
with zipfile.ZipFile(out/'Group8_BedFlow_Complete_Submission.zip') as z:assert z.testzip() is None
print(json.dumps({'status':'PASS','files':[{ 'name':p.name,'bytes':p.stat().st_size}for p in sorted(out.iterdir()) if p.name in items+['Group8_BedFlow_Complete_Submission.zip']]},indent=2))
