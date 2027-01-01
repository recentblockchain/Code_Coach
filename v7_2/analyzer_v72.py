"""Additive V7.2 source-only analyzer. Never execute or import submitted source."""
import ast,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'v7'))
from analyzer_v7 import analyze as baseline, FeedbackAgent
def integer(node):
    if isinstance(node,ast.Constant) and type(node.value) is int:return node.value
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub) and isinstance(node.operand,ast.Constant) and type(node.operand.value) is int:return -node.operand.value
    return None
def literal_length(node):
    if isinstance(node,(ast.List,ast.Tuple)) and not any(isinstance(x,ast.Starred) for x in node.elts):return len(node.elts)
    if isinstance(node,ast.Constant) and type(node.value) in (str,bytes):return len(node.value)
    return None
def analyze(source,contract=None,language='Python'):
    r=baseline(source,contract,language)
    if r['status']!='analyzed' or any(f['code']=='syntax_error' for f in r['findings']):return r
    tree=ast.parse(source)
    new=[]
    def add(n,code,detail):
        new.append(dict(code=code,line=n.lineno,kind='source_defect',detail=detail,agent='literal_preconditions'))
    for n in ast.walk(tree):
        if isinstance(n,ast.Subscript) and isinstance(n.ctx,ast.Load):
            size=literal_length(n.value); index=integer(n.slice)
            if size is not None and index is not None and not -size<=index<size:
                add(n,'literal_index_out_of_bounds','Literal sequence and index imply IndexError if reached.')
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.List) and not n.func.value.elts and not n.keywords:
            if n.func.attr=='pop' and (not n.args or (len(n.args)==1 and integer(n.args[0]) is not None)):
                add(n,'empty_literal_pop','Popping from an empty list raises IndexError if reached.')
            if n.func.attr=='remove' and len(n.args)==1 and isinstance(n.args[0],ast.Constant):
                add(n,'empty_literal_remove','Removing from an empty list raises ValueError if reached.')
    r['findings']=sorted(r['findings']+new,key=lambda f:(f['line'],f['code'],f['agent']))
    r['trace'].append('literal_preconditions')
    r['feedback']=FeedbackAgent().run(r['findings'])
    return r
