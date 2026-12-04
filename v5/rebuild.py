"""Rebuild V5 only; preserve the frozen baseline and do not call live APIs."""
import subprocess,sys,json
from pathlib import Path
from external import evaluate
ROOT=Path(__file__).resolve().parent

def main():
    subprocess.run([sys.executable,'run_v5.py'],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'make_external.py'],cwd=ROOT,check=True)
    a=evaluate(ROOT/'external_pilot.jsonl');p=ROOT/'results';(p/'external_pilot.json').write_text(json.dumps(a,indent=2))
    s=json.loads((p/'summary.json').read_text());s['external_records']=len(a);s['external_pilot']={'accepted':sum(x['verdict']=='accepted' for x in a),'failed':sum(x['verdict']!='accepted' for x in a),'flagged':sum(x['flag'] for x in a),'unique_tasks':len({x['task_id'] for x in a}),'unit':'graded snippet/test, convenience sample'}
    subprocess.run([sys.executable,'live_experiment.py','--max-fixtures','4'],cwd=ROOT,check=True)
    mocks=json.loads((p/'live_or_mock.json').read_text());s['mock_responses']=len(mocks);s['mock_valid']=sum(x['status']=='validated_advisory' for x in mocks)
    for name,where,suite in [('regression_tests.txt',ROOT,'test_v5'),('v4_regression_rerun.txt',ROOT/'v4_baseline','test_v4')]:
        result=subprocess.run([sys.executable,'-m','unittest','-v',suite],cwd=where,capture_output=True,text=True);(p/name).write_text(result.stdout+result.stderr);result.check_returncode()
    (p/'summary.json').write_text(json.dumps(s,indent=2));print(json.dumps(s,indent=2))
if __name__=='__main__':main()
