"""Externally authored hello.py submissions: original test contract, never execute submissions."""
import ast,csv,hashlib,json,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]; repo=root.parent
data=Path(sys.argv[1]);raw=data.read_bytes()
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()=='daee97263707d449b9f9df63691372efba048b60'
def hash_shape(source):
 try:return hashlib.sha256(ast.dump(ast.parse(source),include_attributes=False).encode()).hexdigest()
 except (SyntaxError,ValueError,RecursionError):return hashlib.sha256(source.strip().encode()).hexdigest()
pilot={hash_shape(json.loads(l)['source']) for l in (repo/'v6/external_pilot.jsonl').read_text().splitlines()}
groups={}
for r in csv.DictReader(data.open()):
 if r['test_name']!='hello.py test' or r['consented']!='True' or r['status'] not in ('passed','failed') or not r['code_snippet'].strip():continue
 s=r['code_snippet'];h=hash_shape(s)
 if h not in pilot:groups.setdefault(h,[]).append((s,r['status']))
sample=[];conflicts=0
for h,rows in sorted(groups.items()):
 if len({r[1] for r in rows})!=1:conflicts+=1;continue
 sample.append({'source':rows[0][0],'label':rows[0][1]})
script="""import {assess} from './src/engine.mjs';import fs from 'node:fs';const rows=JSON.parse(fs.readFileSync(0,'utf8'));let summary={TP:0,FP:0,TN:0,FN:0,abstained_passed:0,abstained_failed:0};for(const x of rows){const r=assess(x.source,'Python','Hello, World!\\n');if(r.status==='abstained'){summary['abstained_'+x.label]++;continue}const f=r.status==='defect'||r.contract==='mismatched',p=x.label==='failed';summary[f&&p?'TP':f?'FP':p?'FN':'TN']++}console.log(JSON.stringify(summary));"""
r=subprocess.run(['node','--input-type=module','-e',script],cwd=root,input=json.dumps(sample),text=True,capture_output=True,check=True)
out={'dataset':'ProgFeed','commit':'e020c7c013187dba7b4130991eadc539d115526a','original_contract':'autograders/lab00_autograder/test.py test_hello strips one trailing newline and expects Hello, World!','selection':'unique ASTs excluding V6 pilot shapes; conflicting labels excluded; same pilot task, not task-disjoint','rows':len(sample),'conflicting_groups_excluded':conflicts,'metrics':json.loads(r.stdout),'student_code_executed':0,'human_defect_annotations':False}
(root/'external-validation.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
