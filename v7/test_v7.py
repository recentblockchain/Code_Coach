import unittest
from analyzer_v7 import analyze
from evaluate import isolated,run
class Regression(unittest.TestCase):
    def codes(self,s,c=None):return {f['code'] for f in analyze(s,c)['findings']}
    def test_examples(self):
        cases=[('return 1','syntax_error',True),('break','syntax_error',True),('continue','syntax_error',True),('x = 1 / -0','literal_zero_divisor',True),('x = 1 / (2-2)','literal_zero_divisor',True),('x=1/2','literal_zero_divisor',False),('n=0\nx=1/n','literal_zero_divisor',True),('if n != 0:\n x=1/n','possible_zero_divisor',False),('if n != 0:\n n=0\n x=1/n','literal_zero_divisor',True),('x=fmt % values','possible_zero_divisor',False),('x="%s" % values','possible_zero_divisor',False),('d={}\nd.pop(k,None)','possible_collection_exception',False),('a=[]\na.pop(0)','possible_collection_exception',True),('def f(x):\n if x:\n  return 1\n  x=2','unreachable_statement',True),('def f(x):\n if x:\n  return 1\n else:\n  return 2\n x=3','unreachable_statement',True),('def f(x):\n if x:\n  return 1\n x=3','unreachable_statement',False),('while True: pass','unconditional_loop',True),('while True: break','unconditional_loop',False),('def f(n): return f(n)','unchanged_recursive_arguments',True),('def f(n): return f(n-1)','unchanged_recursive_arguments',False),('a[len(a)]','length_as_index',True),('a[len(a)-1]','length_as_index',False),('def f():\n return 1\n print(2)','unreachable_statement',True),('def f():\n raise ValueError\n print(2)','unreachable_statement',True),('x=1/n','possible_zero_divisor',True),('x=1/(-2)','possible_zero_divisor',False)]
        for source,code,expected in cases:
            with self.subTest(source=source,code=code):self.assertEqual(code in self.codes(source),expected)
    def test_contract(self):
        c=dict(stdout='Hi\n',provenance='authored test',verification='synthetic');self.assertEqual(analyze('print("Hi")',c)['contract_status'],'matched');self.assertIn('literal_stdout_mismatch',self.codes('print("hi")',c));self.assertEqual(analyze('print(x)',c)['contract_status'],'abstained')
        c['verification']='inferred';self.assertEqual(analyze('print("hi")',c)['findings'][0]['kind'],'inferred_contract')
    def test_invalid_contract(self):
        for c in ({},[],{'stdout':1}):self.assertEqual(analyze('pass',c)['contract_status'],'invalid')
    def test_inert(self):self.assertEqual(isolated('raise RuntimeError("must not run")')['status'],'analyzed')
    def test_budget(self):self.assertEqual(analyze('x'*20001)['status'],'unsupported')
    def test_unsupported(self):self.assertEqual(analyze('int main(){}',language='C++')['status'],'unsupported')
    def test_coordination(self):
        a=analyze('x=1/0');self.assertEqual(a['approval'],'pending');self.assertEqual(a['feedback'][0]['evidence_code'],a['findings'][0]['code']);self.assertIn('evidence',a['trace'])
    def test_ablation(self):self.assertEqual(analyze('x=1/0',disabled=('risk',))['findings'],[])
    def test_pilot(self):
        s=run();self.assertEqual(s['analyzed'],18);self.assertEqual(s['conflict_groups'],1);self.assertEqual(s['untrusted_executed'],0)
if __name__=='__main__':unittest.main()
