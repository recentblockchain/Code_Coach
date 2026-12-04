"""Frozen source-only rules. No mutation identifiers or oracle outcomes enter this module."""
import ast,re,hashlib,json
from legacy_assistant import python_agents,cpp_agents

def analyze(source,language,contract=None):
    if not isinstance(source,str) or not source.strip() or len(source)>20000:raise ValueError('invalid source')
    if language not in ('Python','C++'):raise ValueError('invalid language')
    findings=[]
    def flag(code,line=0):
        if (code,line) not in findings:findings.append((code,line))
    if language=='Python':
        try: tree=ast.parse(source)
        except (SyntaxError,ValueError,RecursionError) as e:return [('syntax_error',getattr(e,'lineno',0) or 0)]
        for n in ast.walk(tree):
            if isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Call) and isinstance(n.slice.func,ast.Name) and n.slice.func.id=='len' and len(n.slice.args)==1 and ast.dump(n.value)==ast.dump(n.slice.args[0]):flag('length_as_index',n.lineno)
            if isinstance(n,ast.FunctionDef):
                args=[a.arg for a in n.args.args]
                for c in ast.walk(n):
                    if isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id==n.name and args and len(c.args)==len(args) and all(isinstance(v,ast.Name) and v.id==a for v,a in zip(c.args,args)):flag('unchanged_recursive_arguments',c.lineno)
            if isinstance(n,ast.While) and isinstance(n.test,ast.Constant) and n.test.value is True and not any(isinstance(c,(ast.Break,ast.Return,ast.Raise)) for c in ast.walk(n)):flag('unconditional_loop',n.lineno)
    else:
        # Lexical approximation, not a C++ parser; remove ordinary literals/comments.
        clean=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',lambda m:'\n'*m.group().count('\n')+' ',source)
        for m in re.finditer(r'\b(\w+)\s*(?:\[\s*\1\s*\.\s*size\s*\(\s*\)\s*\]|\.\s*at\s*\(\s*\1\s*\.\s*size\s*\(\s*\)\s*\))',clean):flag('length_as_index',clean.count('\n',0,m.start())+1)
        stack=[]
        for i,c in enumerate(clean):
            if c in '([{':stack.append(c)
            elif c in ')]}':
                if not stack or stack.pop()!='([{'[')]}'.index(c)]:flag('delimiter_mismatch',clean.count('\n',0,i)+1);break
        if stack:flag('delimiter_mismatch')
    # Preserve the established robot-recursion checks, without task-specific mutation rules.
    for code in legacy(source,language):
        if code in ('possible_off_by_one','unchanged_n'):flag(code)
    return sorted(findings)

def legacy(source,language):
    r=python_agents(source) if language=='Python' else cpp_agents(source,False)
    return sorted({f['code'] for f in r['findings'] if f['code'] in {'syntax_error','brace_mismatch','possible_off_by_one','unchanged_n'}})

def review(source,language,contract=None):
    findings=analyze(source,language,contract)
    return {'sha256':hashlib.sha256(source.encode()).hexdigest(),'contract':contract,'static':findings,'compilation':'not_run_untrusted','functional':'not_run_untrusted','approval':'pending'}
