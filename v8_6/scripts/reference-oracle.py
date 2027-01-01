"""Trusted generated cases; compare restricted interpreter with independent CPython and g++ runtimes."""
import json,random,subprocess,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
rng=random.Random(8501); cases=[];cpp=[]
for i in range(40):
 a,b=rng.randint(-50,50),rng.randint(1,10)
 op=['+','-','*','/','%'][i%5]
 expr=f'({a}) {op} ({b})'
 py=f'print({expr})'
 expected=subprocess.check_output(['python','-c',py],text=True)
 cases.append({'source':py,'lang':'Python','expected':expected})
 cpp.append((expr,f'#include <iostream>\nint main() {{\n std::cout << {expr} << std::endl;\n return 0;\n}}'))
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'trusted.cpp';bin=Path(d)/'trusted'
 p.write_text('#include <iostream>\nint main(){\n'+'\n'.join('std::cout << '+expr+' << std::endl;' for expr,s in cpp)+'\n}')
 subprocess.run(['g++','-std=c++17',str(p),'-o',str(bin)],check=True)
 lines=subprocess.check_output([str(bin)],text=True).splitlines()
 for (_,s),line in zip(cpp,lines,strict=True):cases.append({'source':s,'lang':'C++','expected':line+'\n'})
script="""import {assess} from './src/engine.mjs';import fs from 'node:fs';let m={Python:{pass:0,fail:0},'C++':{pass:0,fail:0}}, failures=[];for(const c of JSON.parse(fs.readFileSync(0,'utf8'))){const r=assess(c.source,c.lang,c.expected);if(r.contract==='matched')m[c.lang].pass++;else{m[c.lang].fail++;failures.push({lang:c.lang,source:c.source,expected:c.expected,output:r.output,status:r.status})}}console.log(JSON.stringify({metrics:m,failures}));"""
r=subprocess.run(['node','--input-type=module','-e',script],cwd=root,input=json.dumps(cases),text=True,capture_output=True,check=True);out=json.loads(r.stdout);out['student_code_executed']=0;out['fixture_count']=len(cases);out['method']='Developer-generated expressions with reference CPython and g++17 output; no independent student defect labels.';(root/'reference-oracle.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
