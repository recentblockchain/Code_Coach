import csv, json, hashlib, subprocess, sys, platform
from pathlib import Path
from collections import Counter,defaultdict
from analyzer_v7 import analyze
ROOT=Path(__file__).resolve().parent
B=ROOT/'baseline_v6'
def gitblob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def isolated(source,contract=None,language='Python',disabled=()):
    try:
        p=subprocess.run([sys.executable,'-I',str(ROOT/'worker.py')],input=json.dumps(dict(source=source,contract=contract,language=language,disabled=disabled)),text=True,capture_output=True,timeout=5)
        return json.loads(p.stdout) if p.returncode==0 else {'status':'unsupported','findings':[],'contract_status':'not_checked'}
    except (subprocess.TimeoutExpired,ValueError):return {'status':'unsupported','findings':[],'contract_status':'not_checked'}
def run():
    data=(B/'external_pilot.jsonl').read_bytes();base=(B/'v5_recorded_results.json').read_bytes()
    assert gitblob(data)=='21e328166b3b9d3414d4924f6e729a99bb294bc7';assert gitblob(base)=='8bb6396d0c66d2163e3859781657237680d4e942'
    old={r['submission_id']:r for r in json.loads(base)};rows=[];groups=defaultdict(list);seen=set()
    for r in map(json.loads,data.splitlines()):
        i=r['submission_id'];h=hashlib.sha256(r['source'].encode()).hexdigest();assert i not in seen;seen.add(i);assert (h,r['task_id'],r['verdict'])==(old[i]['source_sha256'],old[i]['task_id'],old[i]['verdict'])
        c={'stdout':'Hello, World!\n','provenance':'accepted pilot-02, not original assignment','verification':'inferred'} if r['task_id']=='hello.py test' else None
        a=isolated(r['source'],c);k={f['kind'] for f in a['findings']};row=dict(id=i,task=r['task_id'],verdict=r['verdict'],sha256=h,source_flag='source_defect' in k,inferred_flag='inferred_contract' in k,risk_flag='conditional_risk' in k,**a);rows.append(row);groups[(r['task_id'],h)].append(row)
    for g in groups.values():
        for r in g:r['conflict']=len({x['verdict'] for x in g})>1
    def proxy(include):
        c=Counter();
        for r in rows:
            if r['status']!='analyzed':c['abstained']+=1;continue
            f=r['source_flag'] or (include and r['inferred_flag']);positive=r['verdict']=='wrong_answer';c['TP' if f and positive else 'FP' if f else 'FN' if positive else 'TN']+=1
        return dict(c)
    summary=dict(records=len(rows),analyzed=sum(r['status']=='analyzed' for r in rows),source_flags=sum(r['source_flag'] for r in rows),inferred_flags=sum(r['inferred_flag'] for r in rows),risk_records=sum(r['risk_flag'] for r in rows),conflict_groups=sum(len({x['verdict'] for x in g})>1 for g in groups.values()),proxy_source=proxy(False),proxy_inferred=proxy(True),independent_holdout=0,untrusted_executed=0,python=platform.python_version())
    (ROOT/'results'/'records.json').write_text(json.dumps(rows,indent=2)+'\n');(ROOT/'results'/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');return summary
if __name__=='__main__':print(json.dumps(run(),indent=2))
