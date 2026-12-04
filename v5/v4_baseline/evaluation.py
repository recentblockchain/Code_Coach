"""Descriptive evaluation and task-cluster bootstrap, conditional on this generated suite."""
import json,random,csv,platform,subprocess,sys,hashlib,collections
from pathlib import Path
from feedback import compare_fixtures

def summarize(root='results'):
    root=Path(root);load=lambda name:json.loads((root/(name+'.json')).read_text());programs=load('programs');manifest=load('manifest');cases=load('cases');metrics=load('metrics');props=load('properties')
    methods={'legacy':lambda p:bool(p['legacy']),'static':lambda p:bool(p['static']),'hybrid':lambda p:bool(p['static']) or not p['compile_ok'] or p['functional_flag']}
    rng=random.Random(20261204); comparisons=[]
    for part in ('development','validation','test','all'):
        bytask=collections.defaultdict(list)
        for p in programs:
            if (part=='all' or p['split']==part) and p['label'] in ('confirmed_defective','syntax_invalid'):bytask[p['task']].append(p)
        tasks=sorted(bytask)
        for base,challenger in [('legacy','static'),('static','hybrid')]:
            pairs={t:[int(methods[challenger](p))-int(methods[base](p)) for p in bytask[t]] for t in tasks}
            means=[sum(v)/len(v) for v in pairs.values()]
            # Macro-average of task-level recall differences; entire task clusters resampled.
            draws=sorted(sum(rng.choice(means) for _ in means)/len(means) for _ in range(5000))
            comparisons.append({'split':part,'baseline':base,'challenger':challenger,'tasks':len(tasks),'macro_recall_difference':sum(means)/len(means),'bootstrap_percentile_95':[draws[125],draws[4874]],'note':'Descriptive task-resampling interval; not population inference.'})
    (root/'cluster_bootstrap.json').write_text(json.dumps(comparisons,indent=2))
    mock=compare_fixtures(manifest,programs,cases,max_fixtures=10)
    (root/'mock_provider_results.json').write_text(json.dumps(mock,indent=2))
    # Additional metamorphic check on observed scored inputs: concatenation for additive tasks.
    additive={'robot_sum','positive_count','even_count','absolute_sum','square_sum','letter_a_count','fleet_object','counter_object','negative_count','odd_count','positive_sum','negative_sum','zero_count','nonzero_count','sum_cubes'}
    observed=collections.defaultdict(dict)
    for r in cases:
        if r['status'] in ('pass','wrong_output'):observed[r['id']][tuple(r['input'])]=r['actual']
    concatenation=[]
    for p in programs:
        if p['task'] not in additive:continue
        values=observed[p['id']]
        for a,v in values.items():
            for j in range(1,len(a)):
                x,y=a[:j],a[j:]
                if x in values and y in values:concatenation.append({'id':p['id'],'input':a,'split_at':j,'passed':v==values[x]+values[y]})
    (root/'concatenation_properties.json').write_text(json.dumps(concatenation,indent=2))
    for name,records in [('programs',programs),('cases',cases),('metrics',metrics),('properties',props),('mock_provider_results',mock)]:
        if not records:continue
        fields=list(dict.fromkeys(k for r in records for k in r))
        with (root/f'{name}.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows({k:json.dumps(v) if isinstance(v,(list,dict,tuple)) else v for k,v in r.items()} for r in records)
    # Explicit infrastructure and label integrity checks.
    assert all(p['infra'] is None for p in programs), 'Infrastructure failures must be investigated before reporting metrics.'
    assert all(r['status']=='pass' for r in cases if programs[r['id']]['label'] in ('reference','equivalent_by_construction'))
    assert all(p['witness'] is not None for p in programs if p['label']=='confirmed_defective')
    info={'python':sys.version,'platform':platform.platform(),'compiler':subprocess.check_output(['g++','--version'],text=True).splitlines()[0],'mock_calls':len(mock),'mock_validated':sum(x['status']=='validated_advisory' for x in mock),'live_calls':0,'concatenation_checks':len(concatenation),'concatenation_failures':sum(not r['passed'] for r in concatenation),'source_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob('*.py'))},'scheduled_witness_cases':len(programs)*156,'executed_witness_cases':sum(p['compile_ok'] for p in programs)*156}
    (root/'environment.json').write_text(json.dumps(info,indent=2));print(json.dumps(info,indent=2));return info
if __name__=='__main__':summarize()
