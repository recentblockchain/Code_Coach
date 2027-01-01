"""Bounded AST inspection only. No execution, imports or evaluation of source.
Additive external Python diagnostic module, not a replacement for V5.
"""
import ast

def analyze(source, contract=None):
    if not isinstance(source,str) or not source.strip() or len(source)>20000:
        return {'status':'unsupported','findings':[],'contract_status':'not_checked'}
    findings=[]
    def add(code,node,kind,detail):
        f=dict(code=code,line=getattr(node,'lineno',0),kind=kind,detail=detail)
        if f not in findings: findings.append(f)
    try:
        tree=ast.parse(source)
        nodes=list(ast.walk(tree))
        if len(nodes)>5000: raise ValueError('node budget')
    except SyntaxError as e:
        add('syntax_error',e,'source_defect','Source cannot be parsed')
        return dict(status='analyzed',findings=findings,contract_status='not_checked')
    except (ValueError,RecursionError,MemoryError):
        return dict(status='unsupported',findings=[],contract_status='not_checked')
    for n in nodes:
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            terminated=False
            for stmt in n.body:
                if terminated: add('unreachable_statement',stmt,'source_defect','Statement follows unconditional return or raise in same function body')
                if isinstance(stmt,(ast.Return,ast.Raise)): terminated=True
        if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Div,ast.FloorDiv,ast.Mod)):
            if isinstance(n.right,ast.Constant) and type(n.right.value) in (int,float,complex):
                if n.right.value==0: add('literal_zero_divisor',n,'source_defect','Literal numeric zero divisor if expression reached')
            elif isinstance(n.op,(ast.Div,ast.FloorDiv)) or not isinstance(n.left,ast.Constant):
                add('possible_zero_divisor',n,'conditional_risk','Numeric division/remainder may fail on zero; path and input domain not proven')
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('remove','pop'):
            add('possible_collection_exception',n,'conditional_risk','If receiver is a list, absent value or invalid index can raise; type and preconditions not proven')
        if isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Call) and isinstance(n.slice.func,ast.Name) and n.slice.func.id=='len' and len(n.slice.args)==1 and not n.slice.keywords and ast.dump(n.value)==ast.dump(n.slice.args[0]):
            add('length_as_index',n,'conditional_risk','For ordinary sequences, length is outside valid positive indices')
    cs='not_supplied'
    if contract is not None:
        cs='abstained'
        # Deliberately narrow: exactly one top-level print of a string, no other executable statements.
        body=tree.body
        if len(body)==1 and isinstance(body[0],ast.Expr):
            c=body[0].value
            if isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id=='print' and len(c.args)==1 and not c.keywords and isinstance(c.args[0],ast.Constant) and isinstance(c.args[0].value,str):
                cs='matched' if c.args[0].value+'\n'==contract['stdout'] else 'mismatched'
                if cs=='mismatched': add('literal_stdout_mismatch',c,'contract_violation','Literal output differs from supplied contract ('+contract['provenance']+')')
    return dict(status='analyzed',findings=findings,contract_status=cs)
