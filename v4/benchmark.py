"""Controlled fixtures only. Public student review never calls this module."""
import itertools,random,textwrap,subprocess,sys,tempfile,json,hashlib,os,collections,time
from pathlib import Path
from catalog import TASKS,CONTRACTS,split
from analyzer import review,legacy
HEADER='''#include <iostream>\n#include <vector>\n#include <algorithm>\n#include <functional>\n#include <string>\n#include <cstdlib>\nusing ll=long long;using V=std::vector<ll>;\n'''
# Task-specific internal alterations, independent of analyzer rules. Each replacement is checked.
PAIRS={
'robot_sum':('n-1]+rec(n-1)','n-1]-rec(n-1)','a.at(n-1)+rec(n-1)','a.at(n-1)-rec(n-1)'),
'product':('return 1','return 0','return 1','return 0'),
'positive_count':('x>0','x>=0','x>0','x>=0'), 'even_count':('x%2==0','x%2!=0','x%2==0','x%2!=0'),
'absolute_sum':('abs(x)','x','std::abs(x)','x'), 'square_sum':('x**2','x**3','x*x','x*x*x'),
'first_zero':('x==0','x!=0','a[i]==0','a[i]!=0'), 'first_positive':('a[i]>0','a[i]>=0','a[i]>0','a[i]>=0'),
'minimum':('x<m','x>m','x<m','x>m'), 'maximum':('x>m','x<m','x>m','x<m'),
'adjacent_changes':('a[i]!=a[i-1]','a[i]==a[i-1]','a[i]!=a[i-1]','a[i]==a[i-1]'),
'distinct_count':('x not in seen','x in seen','==seen.end()','!=seen.end()'),
'median_lower':('b[j]<b[i]','b[j]>b[i]','b[j]<b[i]','b[j]>b[i]'), 'second_smallest':('b[j]<b[j-1]','b[j]>b[j-1]','b[j]<b[j-1]','b[j]>b[j-1]'),
'letter_a_count':('c=="a"','c=="b"',"c=='a'","c=='b'"), 'palindrome':('s[i]!=s[-1-i]','s[i]==s[-1-i]','s[i]!=s[s.size()-1-i]','s[i]==s[s.size()-1-i]'),
'fleet_object':('self.total+=x','self.total-=x','total+=x','total-=x'), 'counter_object':('x<0','x<=0','x<0','x<=0'),
'prefix_peak':('max(m,s)','min(m,s)','std::max(m,s)','std::min(m,s)'), 'xor_parity':('s^=x&1','s|=x&1','s^=(x&1)','s|=(x&1)'),
'negative_count':('x<0','x<=0','x<0','x<=0'), 'odd_count':('x%2!=0','x%2==0','x%2!=0','x%2==0'),
'last_zero':('x==0','x!=0','a[i]==0','a[i]!=0'), 'range_width':('hi-lo','lo-hi','hi-lo','lo-hi'),
'positive_sum':('x>0','x<0','x>0','x<0'), 'negative_sum':('x<0','x>0','x<0','x>0'), 'zero_count':('x==0','x!=0','x==0','x!=0'), 'descending_pairs':('a[i-1]>a[i]','a[i-1]>=a[i]','a[i-1]>a[i]','a[i-1]>=a[i]'), 'nonzero_count':('x!=0','x==0','x!=0','x==0'), 'sum_cubes':('x*x*x','x*x','x*x*x','x*x')}

def cases(task):
    rng=random.Random('v4:'+task)
    fixed=[[],[0],[1],[-1],[2],[-2],[4,7,2,9,3],[1,2,0],[0,1],[2,2],[3,2,1],[-3,-2,-1],[1,-1,1],[0,0,0],[2,1,2],[1,2,3]]
    # Include exhaustive small-domain witness search separate from scored cases.
    targeted = {
        'recursion': [[1]*24,[-1]*20,[5]*10,[0,2,3]],
        'iteration': [[-2,0,2],[-1,-3],[0]*8,[2,4,6]],
        'search': [[3,2,0],[0,0,1],[-2,0,-1,1],[-2,-1]],
        'arrays': [[-5,-5,5],[5,-5,5],[-5]*5,[1,1,2,2]],
        'sorting': [[5,-1,5,-1],[2,1],[4,3,2,1,0],[-4,-3,-3]],
        'collections': [[1,2,1,2],[0]*7,[1,2,3,4,5],[-1,1,-1]],
        'strings': [[0,1,0],[0,1,2,1,0],[-1,2,0],[0,3,6]],
        'OOP': [[-1,0,1]*4,[4]*8,[-2]*8,[0,0,-2,2]],
        'prefix aggregation': [[-5,4,4],[5,-8,7],[-1]*8,[1,-1]*4],
        'bitwise': [[1,1],[1,0,1,0],[-1,-1,1],[2,4,6]]
    }[next(t[1] for t in TASKS if t[0]==task)]
    scored=fixed+targeted+[[rng.randint(-5,5) for _ in range(rng.randrange(2,9))] for _ in range(10)]
    witnesses=[list(t) for n in range(4) for t in itertools.product(range(-2,3),repeat=n)]
    return scored,witnesses

def variants(task,py,cpp,lang):
    b=py if lang=='Python' else cpp
    a,z=PAIRS[task][:2] if lang=='Python' else PAIRS[task][2:]
    assert a in b,(task,lang,a)
    # Held-out tasks use a different boundary mutation expression from development.
    if lang=='Python':
        bounds='if a:\n    return a[len(a)]\n'+b if split(task)!='test' else 'if a:\n    k=len(a)\n    return a[k]\n'+b
        equiv='if not a:\n    pass\n'+b
        invalid=b+'\nreturn ('
    else:
        bounds=('if(!a.empty())return a.at(a.size());' if split(task)!='test' else 'if(!a.empty()){auto k=a.size();return a.at(k);}')+b
        equiv='if(a.empty()){}'+b
        invalid=b+'return (;'
    return {'reference':b,'internal_mutation':b.replace(a,z,1),'boundary_mutation':bounds,'neutral_mutation':equiv,'syntax_mutation':invalid}

def source(body,lang):return 'def solve(a):\n'+textwrap.indent(body,'    ')+'\n' if lang=='Python' else 'll solve(V a){'+body+'}'
def run(cmd,**kw):return subprocess.run(cmd,capture_output=True,text=True,timeout=5,**kw)

def benchmark(out='results'):
    out=Path(out);out.mkdir(exist_ok=True); start=time.monotonic(); programs=[]; rows=[]; props=[]; manifest=[]
    for task,paradigm,oracle,py,cpp in TASKS:
        for lang in ('Python','C++'):
            for kind,b in variants(task,py,cpp,lang).items():
                s=source(b,lang);manifest.append(dict(id=len(manifest),task=task,language=lang,kind=kind,split=split(task),source=s,sha256=hashlib.sha256(s.encode()).hexdigest(),contract=CONTRACTS[task]))
    oracles={t[0]:t[2] for t in TASKS}
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp); cpp_valid=[m for m in manifest if m['language']=='C++' and m['kind']!='syntax_mutation']
        code=HEADER+'\n'.join(m['source'].replace('ll solve(',f'll f{m["id"]}(',1) for m in cpp_valid)
        code+='\nint main(int argc,char**argv){int id=std::atoi(argv[1]);int n;while(std::cin>>n){V a(n);for(auto &x:a)std::cin>>x;try{ll v=0;switch(id){'+''.join(f'case {m["id"]}:v=f{m["id"]}(a);break;' for m in cpp_valid)+'default:return 2;}std::cout<<v<<std::endl;}catch(const std::exception&){std::cout<<"ERROR"<<std::endl;}}}\n'
        (p/'batch.cpp').write_text(code)
        c=subprocess.run(['g++','-std=c++17','-O0','-static',str(p/'batch.cpp'),'-o',str(p/'batch')],capture_output=True,text=True,timeout=60)
        if c.returncode:raise RuntimeError(c.stderr)
        runner='\nimport json,sys\nfor line in sys.stdin:\n try: print(json.dumps(solve(json.loads(line))),flush=True)\n except Exception: print("ERROR",flush=True)\n'
        for m in manifest:
            if m['id']%50==0: print('Fixture',m['id'],'of',len(manifest),flush=True)
            task=m['task'];lang=m['language'];kind=m['kind'];s=m['source'];oracle=oracles[task];scored,witnesses=cases(task); allcases=scored+witnesses
            findings=review(s,lang,m['contract'])['static']; old=legacy(s,lang); compile_ok=True; compiler_diag=''
            if lang=='Python':
                try:compile(s,'<fixture>','exec')
                except SyntaxError as e:compile_ok=False;compiler_diag=str(e)
            elif kind=='syntax_mutation':
                (p/'invalid.cpp').write_text(HEADER+s)
                cc=subprocess.run(['g++','-std=c++17','-fsyntax-only',str(p/'invalid.cpp')],capture_output=True,text=True,timeout=20);compile_ok=cc.returncode==0;compiler_diag=cc.stderr[:1000]
            outputs=[]; infra=None
            if compile_ok:
                try:
                    if lang=='Python':
                        (p/'fixture.py').write_text(s+runner);cmd=[sys.executable,'-I',str(p/'fixture.py')];data=''.join(json.dumps(a)+'\n' for a in allcases)
                    else:cmd=[str(p/'batch'),str(m['id'])];data=''.join(str(len(a))+' '+' '.join(map(str,a))+'\n' for a in allcases)
                    rr=run(cmd,input=data,cwd=p,env={'PATH':os.defpath,'LANG':'C'});outputs=rr.stdout.splitlines()
                    if rr.returncode or len(outputs)!=len(allcases):infra=f'exit={rr.returncode}; outputs={len(outputs)}'
                except subprocess.TimeoutExpired:infra='timeout'
            bad=[];actuals={}
            for j,a in enumerate(allcases):
                expected=oracle(a);actual=None
                if not compile_ok:status='syntax_invalid'
                elif j>=len(outputs):status='infrastructure_failure'
                elif outputs[j]=='ERROR':status='runtime_exception'
                else:
                    try:actual=int(outputs[j]);status='pass' if actual==expected else 'wrong_output'
                    except ValueError:status='infrastructure_failure'
                if status in ('wrong_output','runtime_exception'):bad.append(j)
                if j<len(scored):rows.append(dict(id=m['id'],case=j,input=a,expected=expected,actual=actual,status=status))
                if status in ('pass','wrong_output'):actuals[tuple(a)]=actual
            if not compile_ok:label='syntax_invalid'
            elif bad:label='confirmed_defective'
            elif infra:label='unresolved'
            elif kind=='reference':label='reference'
            elif kind=='neutral_mutation':label='equivalent_by_construction'
            else:label='unresolved'
            if kind in ('reference','neutral_mutation') and label not in ('reference','equivalent_by_construction'):raise AssertionError((m,label,infra,outputs[:3]))
            witness=None if not bad else {'input':allcases[bad[0]],'expected':oracle(allcases[bad[0]]),'actual':outputs[bad[0]]}
            programs.append({**{k:v for k,v in m.items() if k!='source'},'label':label,'witness':witness,'static':findings,'legacy':old,'compile_ok':compile_ok,'compiler_diagnostic':compiler_diag,'infra':infra,'functional_flag':any(j<len(scored) for j in bad)})
            if task in {'robot_sum','product','positive_count','even_count','absolute_sum','square_sum','minimum','maximum','distinct_count','median_lower','second_smallest','letter_a_count','palindrome','fleet_object','counter_object','xor_parity','negative_count','odd_count','range_width','positive_sum','negative_sum','zero_count','nonzero_count','sum_cubes'}:
                for a,v in actuals.items():
                    b=a[::-1]
                    if a<b and b in actuals:props.append({'id':m['id'],'relation':'reversal_invariance','input':a,'reverse':b,'passed':v==actuals[b]})
    for name,obj in [('manifest',manifest),('programs',programs),('cases',rows),('properties',props)]: (out/f'{name}.json').write_text(json.dumps(obj,indent=2))
    metrics=[]
    methods={'legacy':lambda p:bool(p['legacy']),'static':lambda p:bool(p['static']),'syntax_compile':lambda p:not p['compile_ok'],'functional':lambda p:p['functional_flag'],'compile_functional':lambda p:not p['compile_ok'] or p['functional_flag'],'hybrid':lambda p:bool(p['static']) or not p['compile_ok'] or p['functional_flag']}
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
    (out/'metrics.json').write_text(json.dumps(metrics,indent=2))
    summary=dict(programs=len(programs),scheduled=len(rows),outcomes=dict(collections.Counter(r['status'] for r in rows)),labels=dict(collections.Counter(p['label'] for p in programs)),property_checks=len(props),property_failures=sum(not p['passed'] for p in props),elapsed_seconds=time.monotonic()-start,analyzer_sha256=hashlib.sha256(Path(__file__).with_name('analyzer.py').read_bytes()).hexdigest())
    (out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2));return summary
if __name__=='__main__':benchmark()
