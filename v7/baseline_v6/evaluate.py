import json, hashlib, csv, platform
from pathlib import Path
from collections import Counter, defaultdict
from analyzer_v6 import analyze
from make_pilot import BLOB, git_hash
ROOT=Path(__file__).resolve().parent
CONTRACTS={'hello.py test':{'stdout':'Hello, World!\n','provenance':'inferred from accepted pilot-02; not original specification'}}
def run():
    b=(ROOT/'external_pilot.jsonl').read_bytes()
    if git_hash(b)!=BLOB: raise ValueError('pilot blob mismatch')
    data=[json.loads(l) for l in b.splitlines()]
    baseline_bytes=(ROOT/'v5_recorded_results.json').read_bytes()
    if git_hash(baseline_bytes)!='8bb6396d0c66d2163e3859781657237680d4e942': raise ValueError('baseline blob mismatch')
    baseline={r['submission_id']:r for r in json.loads(baseline_bytes)}
    ids=set(); groups=defaultdict(list); results=[]
    for r in data:
        key=(r['dataset'],r['task_id'],r['submission_id'])
        if key in ids: raise ValueError('duplicate row ID')
        ids.add(key)
        h=hashlib.sha256(r['source'].encode()).hexdigest()
        old=baseline[r['submission_id']]
        if (old['source_sha256'],old['task_id'],old['verdict'])!=(h,r['task_id'],r['verdict']): raise ValueError('baseline join mismatch')
        a=analyze(r['source'],CONTRACTS.get(r['task_id']))
        findings=a['findings']; kinds={f['kind'] for f in findings}
        row=dict(submission_id=r['submission_id'],task_id=r['task_id'],verdict=r['verdict'],source_sha256=h,v5_recorded_flag=old['flag'],**a,source_flag='source_defect' in kinds,contract_flag='contract_violation' in kinds,risk_flag='conditional_risk' in kinds)
        row['v6_flag']=row['source_flag'] or row['contract_flag']
        results.append(row); groups[(r['task_id'],h)].append(row)
    for g in groups.values():
        conflict=len({r['verdict'] for r in g})>1
        for r in g:r['conflicting_verdict']=conflict
    def matrix(field):
        c=Counter(('TP' if r[field] else 'FN') if r['verdict']=='wrong_answer' else ('FP' if r[field] else 'TN') for r in results)
        return {k:c[k] for k in ('TP','FP','TN','FN')}
    summary=dict(rows=len(results),tasks=len({r['task_id'] for r in results}),verdicts=dict(Counter(r['verdict'] for r in results)),v5_recorded_proxy=matrix('v5_recorded_flag'),v6_source_only_proxy=matrix('source_flag'),v6_with_inferred_contract_proxy=matrix('v6_flag'),risk_records=sum(r['risk_flag'] for r in results),source_defect_records=sum(r['source_flag'] for r in results),contract_violation_records=sum(r['contract_flag'] for r in results),conflict_groups=sum(len({r['verdict'] for r in g})>1 for g in groups.values()),unique_task_source_pairs=len(groups),contract_status=dict(Counter(r['contract_status'] for r in results)),status=dict(Counter(r['status'] for r in results)),python=platform.python_version(),pilot_git_blob=BLOB,independent_validation=False,untrusted_submissions_executed=0)
    out=ROOT/'results';out.mkdir(exist_ok=True)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (out/'records.json').write_text(json.dumps(results,indent=2)+'\n')
    with (out/'records.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows({**r,'findings':json.dumps(r['findings'])} for r in results)
    return summary,results
if __name__=='__main__':print(json.dumps(run()[0],indent=2))
