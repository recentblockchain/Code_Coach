"""Confirm non-neutral behavioral mutations using input values disjoint from scored tests.
This stage supersedes preliminary labels in benchmark.py; syntax-invalid labels remain compiler-based.
Only regenerates source from the local catalog; never executes externally supplied text.
"""
import json,itertools,tempfile,subprocess,sys,os,hashlib,collections,time
from pathlib import Path
from catalog import TASKS
from benchmark import HEADER,source,variants,cases,run

def validate_labels(root='results'):
    root=Path(root); read=lambda n:json.loads((root/(n+'.json')).read_text()); manifest=read('manifest'); programs=read('programs');start=time.monotonic(); witnesses=[]
    taskmap={t[0]:t for t in TASKS}; checked=[]
    for m in manifest:
        if m['kind'] not in ('internal_mutation','boundary_mutation'):continue
        t=taskmap[m['task']]; regenerated=source(variants(t[0],t[3],t[4],m['language'])[m['kind']],m['language'])
        if regenerated!=m['source'] or hashlib.sha256(regenerated.encode()).hexdigest()!=m['sha256']:raise ValueError('fixture mismatch')
        checked.append(m)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp); cp=[m for m in checked if m['language']=='C++'];code=HEADER+'\n'.join(m['source'].replace('ll solve(',f'll f{m["id"]}(',1) for m in cp)
        code+='\nint main(int argc,char**argv){int id=std::atoi(argv[1]);int n;while(std::cin>>n){V a(n);for(auto &x:a)std::cin>>x;try{ll v=0;switch(id){'+''.join(f'case {m["id"]}:v=f{m["id"]}(a);break;' for m in cp)+'default:return 2;}std::cout<<v<<std::endl;}catch(const std::exception&){std::cout<<"ERROR"<<std::endl;}}}\n'
        (p/'w.cpp').write_text(code);cc=subprocess.run(['g++','-std=c++17','-O0','-static',str(p/'w.cpp'),'-o',str(p/'w')],capture_output=True,text=True,timeout=60)
        if cc.returncode:raise RuntimeError(cc.stderr)
        runner='\nimport json,sys\nfor line in sys.stdin:\n try: print(json.dumps(solve(json.loads(line))),flush=True)\n except Exception: print("ERROR",flush=True)\n'
        for m in checked:
            t=taskmap[m['task']];scored={tuple(a) for a in cases(m['task'])[0]}
            inputs=[a for n in range(5) for a in itertools.product(range(-2,3),repeat=n) if a not in scored][:156]
            assert len(inputs)==156 and not scored.intersection(inputs)
            if m['language']=='Python':
                (p/'w.py').write_text(m['source']+runner); cmd=[sys.executable,'-I',str(p/'w.py')];data=''.join(json.dumps(a)+'\n' for a in inputs)
            else:cmd=[str(p/'w'),str(m['id'])];data=''.join(str(len(a))+' '+' '.join(map(str,a))+'\n' for a in inputs)
            rr=run(cmd,input=data,cwd=p,env={'PATH':os.defpath,'LANG':'C'});outputs=rr.stdout.splitlines()
            if rr.returncode or len(outputs)!=len(inputs):raise RuntimeError('witness execution failure')
            found=None
            for a,val in zip(inputs,outputs):
                exp=t[2](list(a)); status='runtime_exception' if val=='ERROR' else 'pass' if int(val)==exp else 'wrong_output'
                record={'id':m['id'],'input':a,'expected':exp,'actual':None if val=='ERROR' else int(val),'status':status};witnesses.append(record)
                if found is None and status!='pass':found=record
            programs[m['id']]['label']='confirmed_defective' if found else 'unresolved';programs[m['id']]['witness']=found
    methods={'legacy':lambda p:bool(p['legacy']),'static':lambda p:bool(p['static']),'syntax_compile':lambda p:not p['compile_ok'],'functional':lambda p:p['functional_flag'],'compile_functional':lambda p:not p['compile_ok'] or p['functional_flag'],'hybrid':lambda p:bool(p['static']) or not p['compile_ok'] or p['functional_flag']}
    metrics=[]
    for partition in ('development','validation','test','all'):
        subset=[p for p in programs if (partition=='all' or p['split']==partition) and p['label']!='unresolved']
        for method,fn in methods.items():
            tp=tn=fp=fnc=0
            for p in subset:
                y=p['label'] in ('syntax_invalid','confirmed_defective');pred=fn(p)
                if y and pred:tp+=1
                elif y:fnc+=1
                elif pred:fp+=1
                else:tn+=1
            div=lambda a,b:a/b if b else None
            metrics.append(dict(split=partition,method=method,tp=tp,tn=tn,fp=fp,fn=fnc,precision=div(tp,tp+fp),recall=div(tp,tp+fnc),f1=div(2*tp,2*tp+fp+fnc),accuracy=div(tp+tn,len(subset))))
    summary=read('summary');summary['labels']=dict(collections.Counter(p['label'] for p in programs));summary['disjoint_witness_cases']=len(witnesses);summary['label_validation_seconds']=time.monotonic()-start;summary['labels_validated']=True
    for n,o in [('summary',summary),('programs',programs),('metrics',metrics),('disjoint_witnesses',witnesses)]: (root/(n+'.json')).write_text(json.dumps(o,indent=2))
    print(json.dumps(summary,indent=2));return summary
if __name__=='__main__':validate_labels()
