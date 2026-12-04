"""Offline, source-only external benchmark. No compilation or execution of imported code."""
import csv, hashlib, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'v4_baseline'))
from analyzer import analyze

def evaluate(path):
    # normalized JSONL: dataset, task_id, submission_id, language, source, verdict
    rows=[]; seen=set()
    for line in Path(path).read_text().splitlines():
        r=json.loads(line); key=(r['dataset'],r['task_id'],r['submission_id']); s=r['source'];h=hashlib.sha256(s.encode()).hexdigest()
        if key in seen:raise ValueError('duplicate submission identifier')
        seen.add(key)
        if r['verdict'] not in ('accepted','wrong_answer','compile_error'):continue
        try: findings=analyze(s,r['language']);status='analyzed'
        except (ValueError,RecursionError):findings=[];status='unsupported'
        rows.append(dict(dataset=key[0],task_id=key[1],submission_id=key[2],language=r['language'],source_sha256=h,verdict=r['verdict'],status=status,flag=bool(findings),findings=findings))
    return rows
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');a=p.parse_args();Path(a.output).write_text(json.dumps(evaluate(a.input),indent=2))
