"""Compiler AST and path-sensitive diagnostics for curated local fixtures only."""
import json, re, tempfile, shutil
from pathlib import Path
from isolation import run

def analyze_trusted(source):
    clang=shutil.which('clang++')
    if not clang: raise RuntimeError('clang++ unavailable')
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);(p/'fixture.cpp').write_text(source)
        a=run([clang,'-std=c++17','-fsyntax-only','-Xclang','-ast-dump=json','fixture.cpp'],p,memory=2*1024**3)
        if a['returncode'] or a['timed_out']:return {'status':'parse_failed','ast_nodes':None,'diagnostics':[], 'detail':a['stderr'][:2000]}
        try: tree=json.loads(a['stdout'])
        except ValueError: return {'status':'ast_output_invalid','ast_nodes':None,'diagnostics':[]}
        counts={}; stack=[tree]
        while stack:
            n=stack.pop();kind=n.get('kind','unknown');counts[kind]=counts.get(kind,0)+1;stack.extend(n.get('inner',[]))
        b=run([clang,'--analyze','-std=c++17','-Xanalyzer','-analyzer-output=text','fixture.cpp'],p,memory=2*1024**3)
        findings=[{'line':int(m.group(1)),'message':m.group(2),'checker':m.group(3)} for m in re.finditer(r'fixture\.cpp:(\d+):\d+: warning: (.*?) \[([^\]]+)\]',b['stderr'])]
        return {'status':'analyzed' if b['returncode']==0 and not b['timed_out'] else 'analyzer_failed','ast_nodes':sum(counts.values()),'node_kinds':counts,'diagnostics':findings,'detail':b['stderr'][:4000]}
