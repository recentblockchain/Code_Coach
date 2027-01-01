"""Bounded source-only diagnostic pipeline. Never runs submitted code."""
import ast, hashlib, json, math
from dataclasses import dataclass, asdict
UNKNOWN=object()
@dataclass(frozen=True)
class Finding:
    code:str
    line:int
    kind:str
    detail:str
    agent:str

def finding(agent,code,n,kind,detail):
    return Finding(code,getattr(n,'lineno',0) or 0,kind,detail,agent)

def constant(n,env):
    if isinstance(n,ast.Constant) and type(n.value) in (int,float,str,bool,type(None)):
        return n.value if not isinstance(n.value,int) or abs(n.value)<10**12 else UNKNOWN
    if isinstance(n,ast.Name): return env.get(n.id,UNKNOWN)
    if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):
        x=constant(n.operand,env)
        if type(x) in (int,float): return x if isinstance(n.op,ast.UAdd) else -x
    if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Sub,ast.Mult)):
        a,b=constant(n.left,env),constant(n.right,env)
        if type(a) in (int,float) and type(b) in (int,float):
            x=a+b if isinstance(n.op,ast.Add) else a-b if isinstance(n.op,ast.Sub) else a*b
            if abs(x)<10**12:return x
    return UNKNOWN

def validate_contract(c):
    if c is None:return
    if not isinstance(c,dict) or set(c)!={'stdout','provenance','verification'}:raise ValueError('contract schema')
    if not isinstance(c['stdout'],str) or len(c['stdout'])>10000 or not isinstance(c['provenance'],str) or not c['provenance'].strip() or c['verification'] not in ('inferred','verified','synthetic'):raise ValueError('contract values')

class SyntaxAgent:
    name='syntax'
    def run(self,source):
        tree=ast.parse(source)
        # Compilation checks contextual syntax but does not execute the resulting code.
        compile(tree,'<submission>','exec',dont_inherit=True)
        if sum(1 for _ in ast.walk(tree))>5000:raise ValueError('AST budget')
        return tree

class FlowAgent:
    name='flow'
    def run(self,tree):
        out=[]
        def block(stmts):
            stop=False
            for s in stmts:
                if stop:
                    out.append(finding(self.name,'unreachable_statement',s,'source_defect','Follows a terminating statement or two terminating branches'));continue
                if isinstance(s,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):block(s.body)
                elif isinstance(s,ast.If):
                    a=block(s.body); b=block(s.orelse); stop=a and b and bool(s.orelse)
                elif isinstance(s,(ast.For,ast.AsyncFor,ast.While)):
                    block(s.body);block(s.orelse)
                elif isinstance(s,(ast.With,ast.AsyncWith)):block(s.body)
                elif isinstance(s,ast.Try):
                    block(s.body);block(s.orelse);block(s.finalbody)
                    for h in s.handlers:block(h.body)
                elif isinstance(s,(ast.Return,ast.Raise,ast.Break,ast.Continue)):stop=True
            return stop
        block(tree.body);return out

class RiskAgent:
    name='risk'
    def run(self,tree):
        out=[]
        def add(code,n,detail,kind='conditional_risk'):out.append(finding(self.name,code,n,kind,detail))
        def expr(n,env,guards,types):
            if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Div,ast.FloorDiv,ast.Mod)):
                a,b=constant(n.left,env),constant(n.right,env)
                # Unknown modulo receiver could be string formatting; abstain.
                numeric=not isinstance(n.op,ast.Mod) or type(a) in (int,float) or (isinstance(n.left,ast.Name) and types.get(n.left.id)=='numeric') or isinstance(n.left,ast.Call) and isinstance(n.left.func,ast.Name) and n.left.func.id in ('int','float')
                safe=isinstance(n.right,ast.Name) and n.right.id in guards
                if numeric and not safe:
                    if type(b) in (int,float) and b==0:add('literal_zero_divisor',n,'Numeric zero divisor if reached; ordinary built-in arithmetic','source_defect')
                    elif b is UNKNOWN:add('possible_zero_divisor',n,'Divisor may be zero; input domain not established')
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('remove','pop'):
                recv=n.func.value; t=types.get(recv.id) if isinstance(recv,ast.Name) else 'dict' if isinstance(recv,ast.Dict) else 'list' if isinstance(recv,ast.List) else None
                if not (t=='dict' and n.func.attr=='pop' and len(n.args)==2) and not (t is None and n.func.attr=='pop' and len(n.args)==2):add('possible_collection_exception',n,'Ordinary list or mapping operation may raise if preconditions fail')
            if isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Call) and isinstance(n.slice.func,ast.Name) and n.slice.func.id=='len' and len(n.slice.args)==1 and not n.slice.keywords and ast.dump(n.value)==ast.dump(n.slice.args[0]):add('length_as_index',n,'Length is outside valid positive indices for ordinary sequences')
            for child in ast.iter_child_nodes(n):expr(child,env,guards,types)
        def block(stmts,env,guards,types):
            for s in stmts:
                if isinstance(s,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                    block(s.body,{},set(),{});env.clear();guards.clear();types.clear();continue
                if isinstance(s,ast.If):
                    expr(s.test,env,guards,types);g=set(guards);t=s.test
                    if isinstance(t,ast.Compare) and len(t.ops)==1 and isinstance(t.ops[0],ast.NotEq) and isinstance(t.left,ast.Name) and constant(t.comparators[0],env)==0:g.add(t.left.id)
                    block(s.body,dict(env),g,dict(types));block(s.orelse,dict(env),set(guards),dict(types));env.clear();guards.clear();types.clear();continue
                if isinstance(s,(ast.For,ast.AsyncFor,ast.While,ast.Try,ast.With,ast.AsyncWith)):
                    # Conservative traversal: do not propagate facts through complex control flow.
                    for ch in ast.iter_child_nodes(s):
                        if isinstance(ch,ast.stmt):block([ch],{},set(),{})
                        elif isinstance(ch,ast.ExceptHandler):block(ch.body,{},set(),{})
                        else:expr(ch,{},set(),{})
                    env.clear();guards.clear();types.clear();continue
                expr(s,env,guards,types)
                if isinstance(s,ast.Assign) and all(isinstance(t,ast.Name) for t in s.targets):
                    v=constant(s.value,env);typ='dict' if isinstance(s.value,ast.Dict) else 'list' if isinstance(s.value,ast.List) else 'numeric' if type(v) in (int,float) else None
                    for t in s.targets:env[t.id]=v;guards.discard(t.id);types[t.id]=typ
                elif not isinstance(s,(ast.Return,ast.Raise,ast.Pass)):
                    env.clear();guards.clear();types.clear()
                if isinstance(s,(ast.Return,ast.Raise,ast.Break,ast.Continue)):break
        block(tree.body,{},set(),{});return out

class LegacyPatternAgent:
    name='legacy_patterns'
    def run(self,tree):
        out=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.While) and isinstance(n.test,ast.Constant) and n.test.value is True and not any(isinstance(x,(ast.Break,ast.Return,ast.Raise,ast.Await,ast.Yield,ast.YieldFrom)) for x in ast.walk(n)):
                out.append(finding(self.name,'unconditional_loop',n,'conditional_risk','No explicit exit observed; exceptions or external interruption possible'))
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
                args=[a.arg for a in n.args.args]; pending=list(n.body)
                while pending:
                    x=pending.pop()
                    if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Lambda)):continue
                    if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id==n.name and args and not x.keywords and len(x.args)==len(args) and all(isinstance(v,ast.Name) and v.id==a for v,a in zip(x.args,args)):
                        out.append(finding(self.name,'unchanged_recursive_arguments',x,'conditional_risk','Recursive call passes same parameter names; mutation or prior reassignment not excluded'))
                    pending.extend(ast.iter_child_nodes(x))
        return out

class ContractAgent:
    name='contract'
    def run(self,tree,c):
        if c is None:return 'not_supplied',[]
        body=tree.body
        if len(body)==1 and isinstance(body[0],ast.Expr):
            x=body[0].value
            if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='print' and len(x.args)==1 and not x.keywords and isinstance(x.args[0],ast.Constant) and isinstance(x.args[0].value,str):
                if x.args[0].value+'\n'==c['stdout']:return 'matched',[]
                return 'mismatched',[finding(self.name,'literal_stdout_mismatch',x,'inferred_contract' if c['verification']=='inferred' else 'contract_violation','Literal stdout differs from '+c['verification']+' contract')]
        return 'abstained',[]

class EvidenceAgent:
    name='evidence'
    def run(self,findings):
        return [asdict(x) for x in sorted(set(findings),key=lambda x:(x.line,x.code,x.agent))]

class FeedbackAgent:
    name='feedback'
    def run(self,findings):
        return [dict(evidence_code=x['code'],line=x['line'],message=x['detail'],approval='pending') for x in findings]

def analyze(source,contract=None,language='Python',disabled=()):
    result=dict(status='unsupported',findings=[],contract_status='not_checked',trace=[],feedback=[],approval='pending')
    if language!='Python' or not isinstance(source,str) or not source.strip() or len(source.encode('utf-8',errors='replace'))>20000:return result
    try:validate_contract(contract)
    except ValueError:result['contract_status']='invalid';return result
    try:tree=SyntaxAgent().run(source)
    except SyntaxError as e:
        f=finding('syntax','syntax_error',e,'source_defect','Parser or contextual compilation rejected source');result.update(status='analyzed',findings=[asdict(f)],trace=['syntax']);result['feedback']=FeedbackAgent().run(result['findings']);return result
    except (ValueError,RecursionError,MemoryError,OverflowError):return result
    result['trace'].append('syntax');fs=[]
    for agent in (FlowAgent(),RiskAgent(),LegacyPatternAgent()):
        if agent.name not in disabled:fs.extend(agent.run(tree));result['trace'].append(agent.name)
    if 'contract' not in disabled:result['contract_status'],f=ContractAgent().run(tree,contract);fs.extend(f);result['trace'].append('contract')
    result.update(status='analyzed',findings=EvidenceAgent().run(fs));result['trace'].append('evidence');result['feedback']=FeedbackAgent().run(result['findings']);result['trace'].append('feedback');return result
