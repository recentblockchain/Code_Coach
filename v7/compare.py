"""Paired V6/V7 development-set comparison and component ablation."""
import json,sys
from pathlib import Path
from collections import Counter
from analyzer_v7 import analyze
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'baseline_v6'))
from analyzer_v6 import analyze as v6

def run():
    rows=[]
    for r in map(json.loads,(ROOT/'baseline_v6/external_pilot.jsonl').read_text().splitlines()):
        c={'stdout':'Hello, World!\n','provenance':'inferred from pilot-02','verification':'inferred'} if r['task_id']=='hello.py test' else None
        old=v6(r['source'],{k:v for k,v in c.items() if k!='verification'} if c else None)
        row={'id':r['submission_id'],'v6':old}
        for name,disabled in [('v7',()),('no_flow',('flow',)),('no_risk',('risk',)),('no_contract',('contract',)),('no_legacy',('legacy_patterns',))]:row[name]=analyze(r["source"],c,disabled=disabled)
        rows.append(row)
    summary={}
    for name in ('v6','v7','no_flow','no_risk','no_contract','no_legacy'):
        summary[name]={'analyzed':sum(r[name]['status']=='analyzed' for r in rows),'records_by_kind':dict(Counter(k for r in rows for k in {f['kind'] for f in r[name]['findings']}))}
    (ROOT/'results/ablation.json').write_text(json.dumps({'summary':summary,'records':rows},indent=2)+'\n');return summary
if __name__=='__main__':print(json.dumps(run(),indent=2))
