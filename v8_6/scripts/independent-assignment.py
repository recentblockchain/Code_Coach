"""Historical independent autograder proxy, no student program execution.
Frozen selection: preLab01 ab.py, exclude earlier pilot and V7.2 holdout rows,
deduplicate AST, exclude conflicting labels; compare original cull-input contract.
"""
import ast,csv,hashlib,json,subprocess,sys,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1]
data=Path(sys.argv[1]); history=Path(sys.argv[2])
raw=data.read_bytes();assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()=='daee97263707d449b9f9df63691372efba048b60'
def shape(s):
 try:return hashlib.sha256(ast.dump(ast.parse(s),include_attributes=False).encode()).hexdigest()
 except (SyntaxError,ValueError,RecursionError):return hashlib.sha256(s.strip().encode()).hexdigest()
pilot=[json.loads(x) for x in (history/'v6/external_pilot.jsonl').read_text().splitlines()]
pilot_tasks={r['task_id'] for r in pilot};pilot_shapes={shape(r['source']) for r in pilot}
groups=collections.defaultdict(list);target=collections.defaultdict(list)
for r in csv.DictReader(data.open()):
 s=r['code_snippet']; task=r['test_name']; status=r['status']
 if r['consented']!='True' or status not in ('passed','failed') or not s.strip() or len(s.encode())>20000: continue
 h=shape(s)
 if h in pilot_shapes:continue
 if task=='ab.py test' and r['lab'].lower()=='pre-lab01':target[h].append((s,status))
 if task in pilot_tasks or any(k in task.lower() for k in ('author','exists','email','spire','style','comment','docstring')) or not r['source_file'].endswith('.py'):continue
 groups[(task,h)].append((s,status))
samples=collections.defaultdict(list)
for (task,h),rows in sorted(groups.items()):
 if len({r[1] for r in rows})==1:samples[(task,rows[0][1])].append((h,rows[0][0]))
seen=set()
for (_,status),rows in sorted(samples.items()):
 used=0
 for h,s in sorted(rows):
  if h in seen:continue
  seen.add(h);used+=1
  if used==8:break
class Cull(ast.NodeTransformer):
 def visit_Call(self,node):
  if isinstance(node.func,ast.Name) and node.func.id=='input':return ast.Call(node.func,[],[])
  return self.generic_visit(node)
rows=[];conflicts=0
for h,records in sorted(target.items()):
 if h in seen:continue
 if len({r[1] for r in records})!=1:conflicts+=1;continue
 s,label=records[0]
 try:s=ast.unparse(ast.fix_missing_locations(Cull().visit(ast.parse(s))))
 except (SyntaxError,ValueError,RecursionError):s=None
 rows.append({'source':s,'label':label,'shape':h})
fixtures=[['AbCdEfGhIj','kLmNoPqRsT'],['zyxwvutsrq','ABCDEFGHIJ'],['abcdefghij','abcdefghik']]
script="""import fs from 'node:fs';import {assess} from './src/engine.mjs';const {rows,fixtures}=JSON.parse(fs.readFileSync(0,'utf8'));let m={TP:0,FP:0,TN:0,FN:0,abstained_passed:0,abstained_failed:0};for(const x of rows){let rs=x.source===null?[]:fixtures.map(f=>assess(x.source,'Python',f.join('')+'\\n',f));const bad=rs.some(r=>r.status==='defect'||r.contract==='mismatched');const abstain=!bad&&(!rs.length||rs.some(r=>r.status==='abstained'));if(abstain){m['abstained_'+x.label]++;continue}const p=x.label==='failed';m[bad&&p?'TP':bad?'FP':p?'FN':'TN']++}console.log(JSON.stringify(m));"""
r=subprocess.run(['node','--input-type=module','-e',script],cwd=root,input=json.dumps({'rows':rows,'fixtures':fixtures}),text=True,capture_output=True,check=True)
out={'dataset':'ProgFeed e020c7c013187dba7b4130991eadc539d115526a','task':'preLab01 ab.py test: concatenate two 10-letter strings, remove input prompts via original AST transformation','selection':'Exclude prior pilot shapes and exact V7.2 selected shapes; unique ASTs, consistent historical labels; 3 fixed reference inputs, not 50 randomized autograder trials; historical metadata checks not reproduced','previous_selected_shapes':len(seen),'sample_count':len(rows),'conflicts_excluded':conflicts,'labels':dict(collections.Counter(x['label'] for x in rows)),'metrics':json.loads(r.stdout),'selection_digest':hashlib.sha256('\n'.join(x['shape'] for x in rows).encode()).hexdigest(),'student_code_executed':0,'independent_human_defect_labels':False}
(root/'independent-assignment.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
