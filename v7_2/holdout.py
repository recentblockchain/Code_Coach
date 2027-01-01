"""Task-disjoint external proxy test. Only aggregate results leave this process."""
import argparse,ast,csv,hashlib,json,random,sys
from collections import Counter,defaultdict
from pathlib import Path
from analyzer_v72 import analyze,baseline
ROOT=Path(__file__).resolve().parents[1]
BLOB='daee97263707d449b9f9df63691372efba048b60'
def shape(s):
    try:return hashlib.sha256(ast.dump(ast.parse(s),include_attributes=False).encode()).hexdigest()
    except (SyntaxError,ValueError,RecursionError):return hashlib.sha256(s.strip().encode()).hexdigest()
def flag(result):
    if result['status']!='analyzed':return None
    return any(f['kind']=='source_defect' for f in result['findings'])
def evaluate(path):
    data=path.read_bytes();assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==BLOB
    pilot=[json.loads(x) for x in (ROOT/'v6/external_pilot.jsonl').read_text().splitlines()]
    pilot_tasks={r['task_id'] for r in pilot}; pilot_shapes={shape(r['source']) for r in pilot}
    # Predeclared selection: exclude pilot tasks, non-program checks, exact normalized AST duplicates;
    # exclude conflicting labels for same normalized source within a task.
    groups=defaultdict(list)
    for r in csv.DictReader(data.decode('utf-8-sig').splitlines(keepends=True)):
        s=r['code_snippet'];task=r['test_name'];status=r['status']
        if task in pilot_tasks or any(k in task.lower() for k in ('author','exists','email','spire','style','comment','docstring')) or status not in ('passed','failed') or r['consented']!='True' or not r['source_file'].endswith('.py') or not s.strip() or len(s.encode())>20000:continue
        h=shape(s)
        if h not in pilot_shapes:groups[(task,h)].append((s,status))
    samples=defaultdict(list);conflicts=0
    for (task,h),rows in sorted(groups.items()):
        if len({r[1] for r in rows})>1:conflicts+=1;continue
        samples[(task,rows[0][1])].append((h,rows[0][0]))
    selected=[];seen_shapes=set()
    for (task,status),rows in sorted(samples.items()):
        # Deterministic hash ordering, max 8 per task/status; no AST duplicates across tasks.
        used=0
        for h,s in sorted(rows):
            if h in seen_shapes:continue
            seen_shapes.add(h);selected.append((task,status,s,h));used+=1
            if used==8:break
    output={'data_blob':BLOB,'selection':'task-disjoint from V5-V7 pilot, exact AST dedup and conflicting task/AST labels excluded, max 8/task/verdict','independent_human_defect_labels':False,'untrusted_submissions_executed':0,'conflicting_groups_excluded':conflicts,'rows':len(selected),'tasks':len({r[0] for r in selected}),'labels':dict(Counter(r[1] for r in selected)),'models':{},'new_rule_records':0,'paired':{},'selection_digest':hashlib.sha256('\n'.join(f'{t}:{v}:{h}' for t,v,s,h in selected).encode()).hexdigest()}
    for name,fn in [('v7',baseline),('v7.2',analyze)]:
        counts=Counter()
        for task,status,s,h in selected:
            try:r=fn(s);f=flag(r)
            except (ValueError,RecursionError,MemoryError,OverflowError):f=None
            if f is None:counts['abstained']+=1;continue
            pos=status=='failed';counts['TP' if f and pos else 'FP' if f else 'FN' if pos else 'TN']+=1
            if name=='v7.2' and any(x['agent']=='literal_preconditions' for x in r['findings']):output['new_rule_records']+=1
        tp,fp,fn,tn=(counts[x] for x in ('TP','FP','FN','TN'));p=tp/(tp+fp) if tp+fp else None;rec=tp/(tp+fn) if tp+fn else None
        output['models'][name]={**{k:counts[k] for k in ('TP','FP','FN','TN','abstained')},'proxy_precision':p,'proxy_recall':rec,'proxy_f1':2*p*rec/(p+rec) if p is not None and rec is not None and p+rec else 0 if p is not None and rec is not None else None}
    return output
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('csv',type=Path);p.add_argument('--output',type=Path,default=Path(__file__).with_name('holdout_results.json'));a=p.parse_args();r=evaluate(a.csv);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
