import sys,json,tempfile,shutil,subprocess,hashlib,resource,os
from pathlib import Path
from isolation import run
from clang_agent import analyze_trusted
ROOT=Path(__file__).parent; OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
FIXTURES=[('null',True,'int f(){int *p=nullptr;return *p;}'),('null_guard',False,'int f(int *p){if(!p)return 0;return *p;}'),('divide',True,'int f(){int x=0;return 9/x;}'),('divide_guard',False,'int f(int x){if(x==0)return 0;return 9/x;}'),('uninitialized',True,'int f(){int x;return x;}'),('initialized',False,'int f(){int x=7;return x;}'),('use_after_free',True,'int f(){int *p=new int(7);delete p;return *p;}'),('valid_delete',False,'int f(){int *p=new int(7);int x=*p;delete p;return x;}'),('alias_null',True,'int f(){int *p=nullptr;int *q=p;return *q;}'),('alias_guard',False,'int f(int *p){int *q=p;return q?*q:0;}'),('double_delete',True,'void f(){int *p=new int(7);delete p;delete p;}'),('stack_value',False,'int f(){int x=5;int *p=&x;return *p;}')]

def main():
    diagnostics=[]
    for name,truth,s in FIXTURES:
        r=analyze_trusted(s);diagnostics.append(dict(id=name,truth=truth,source=s,**r))
    (OUT/'clang_results.json').write_text(json.dumps(diagnostics,indent=2))
    with tempfile.TemporaryDirectory() as d:
        p=Path(d); py=sys.executable
        parent=os.readlink('/proc/self/ns/net')
        probe=run([py,'-c','import os,resource,socket,json; s=socket.socket(); s.settimeout(.2); print(json.dumps({"net":os.readlink("/proc/self/ns/net"),"cpu":resource.getrlimit(resource.RLIMIT_CPU),"as":resource.getrlimit(resource.RLIMIT_AS),"connect":s.connect_ex(("192.0.2.1",80))}))'],p,cpu=2,memory=512*1024**2)
        data=json.loads(probe['stdout']); checks={'namespace_changed':data['net']!=parent,'network_connect_failed':data['connect']!=0,'cpu_limit':data['cpu']==[2,2],'memory_limit':data['as']==[512*1024**2]*2}
        cpu=run([py,'-c','while True: pass'],p,cpu=1,timeout=4); checks['cpu_kill']=cpu['returncode']<0 and not cpu['timed_out']
        mem=run([py,'-c','try: x=bytearray(1024**3)\nexcept MemoryError: print("blocked")'],p,memory=128*1024**2);checks['memory_allocation_blocked']='blocked' in mem['stdout']
        wall=run([py,'-c','import time; time.sleep(5)'],p,timeout=.2);checks['wall_timeout']=wall['timed_out']
        (OUT/'isolation.json').write_text(json.dumps({'checks':checks,'probe':data,'cpu':cpu,'memory':mem,'wall':wall},indent=2))
        # Actual UTF-8 strings decoded into Unicode scalar values by C++ (codecvt C++17); code-point contract, not grapheme segmentation.
        strings=['','a','é','e\u0301','你好','🙂','a🙂a','A a','\t\n','a\x00b','नमस्ते','مرحبا','👩\u200d💻','𐍈','abba','áa','ß','a a','日本語','🙂🙂']
        cpp=r'''#include <iostream>
#include <string>
#include <codecvt>
#include <locale>
#include <algorithm>
int main(){std::string hex;while(std::getline(std::cin,hex)){std::string s;for(size_t i=0;i<hex.size();i+=2)s+=char(std::stoi(hex.substr(i,2),nullptr,16));std::wstring_convert<std::codecvt_utf8<char32_t>,char32_t> cv;auto u=cv.from_bytes(s);std::cout<<u.size()<<" "<<std::equal(u.begin(),u.end(),u.rbegin())<<" "<<std::count(u.begin(),u.end(),U'a')<<"\n";}}'''
        (p/'unicode.cpp').write_text(cpp); cc=run([shutil.which('clang++'),'-std=c++17','unicode.cpp','-o','unicode'],p,memory=2*1024**3);assert cc['returncode']==0,cc
        result=run([str(p/'unicode')],p,input_text='\n'.join(s.encode().hex() for s in strings)+'\n');assert result['returncode']==0,result
        actual=result['stdout'].splitlines();assert len(actual)==len(strings),(actual,result)
        rows=[]
        for s,a in zip(strings,actual):
            expected=[len(s),int(s==s[::-1]),s.count('a')];observed=list(map(int,a.split()));rows.append({'input':s,'expected':expected,'cpp':observed,'pass':expected==observed})
        (OUT/'unicode.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
        # Python and C++ lifecycle sequences, independent oracle expected snapshot.
        pycode='''import copy,json\nclass Fleet:\n def __init__(self):self.items=[]\n def add(self,x):self.items.append(x)\n def reset(self):self.items.clear()\na=Fleet();a.add(4);a.add(7);b=copy.deepcopy(a);a.add(2);b.add(9);c=Fleet();c.add(3);print(json.dumps([sum(a.items),sum(b.items),sum(c.items)]));a.reset();print(json.dumps([sum(a.items),sum(b.items),sum(c.items)]))'''
        (p/'fleet.py').write_text(pycode)
        ccode='''#include <vector>\n#include <numeric>\n#include <iostream>\n#include <utility>\nstruct Fleet{std::vector<int> v;void add(int x){v.push_back(x);}void reset(){v.clear();}int total(){return std::accumulate(v.begin(),v.end(),0);}};int main(){Fleet a;a.add(4);a.add(7);Fleet b=a;a.add(2);b.add(9);Fleet c;c.add(3);std::cout<<a.total()<<" "<<b.total()<<" "<<c.total()<<"\\n";a.reset();std::cout<<a.total()<<" "<<b.total()<<" "<<c.total()<<"\\n";Fleet d=std::move(b);std::cout<<d.total()<<"\\n";}'''
        (p/'fleet.cpp').write_text(ccode);cc=run([shutil.which('clang++'),'-std=c++17','fleet.cpp','-o','fleet'],p,memory=2*1024**3);assert cc['returncode']==0,cc
        pr=run([py,'fleet.py'],p);cr=run([str(p/'fleet')],p);assert pr['returncode']==cr['returncode']==0
        expected=[[13,20,3],[0,20,3]]; pp=[json.loads(x) for x in pr['stdout'].splitlines()];cp=[list(map(int,x.split())) for x in cr['stdout'].splitlines()];oop={'expected':expected,'python':pp,'cpp':cp,'python_pass':pp==expected,'cpp_pass':cp==expected+[[20]]};(OUT/'oop.json').write_text(json.dumps(oop,indent=2))
    scored=[x for x in diagnostics if x['status']=='analyzed']; summary={'clang_fixtures':len(diagnostics),'clang_analyzed':len(scored),'tp':sum(x['truth'] and bool(x['diagnostics']) for x in scored),'tn':sum(not x['truth'] and not x['diagnostics'] for x in scored),'fp':sum(not x['truth'] and bool(x['diagnostics']) for x in scored),'fn':sum(x['truth'] and not x['diagnostics'] for x in scored),'isolation_pass':sum(checks.values()),'isolation_total':len(checks),'unicode_pass':sum(x['pass'] for x in rows),'unicode_total':len(rows),'oop':oop,'external_records':0,'live_calls':0,'human_participants':0,'doi':None}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
