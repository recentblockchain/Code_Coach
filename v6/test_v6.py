import unittest
from analyzer_v6 import analyze
from evaluate import run
class Regression(unittest.TestCase):
    def codes(self,s,c=None):return {x['code'] for x in analyze(s,c)['findings']}
    def test_syntax(self):self.assertIn('syntax_error',self.codes('def f(:'))
    def test_unreachable(self):self.assertIn('unreachable_statement',self.codes('def f():\n return 1\n x=2'))
    def test_conditional_return(self):self.assertNotIn('unreachable_statement',self.codes('def f(x):\n if x: return 1\n return 2'))
    def test_zero(self):self.assertIn('literal_zero_divisor',self.codes('x=1/0'))
    def test_nonzero(self):self.assertEqual(self.codes('x=1/2'),set())
    def test_unknown_divisor(self):self.assertIn('possible_zero_divisor',self.codes('x=1/n'))
    def test_collection(self):self.assertIn('possible_collection_exception',self.codes('a.remove(x)'))
    def test_contract(self):self.assertIn('literal_stdout_mismatch',self.codes('print("hi")',{'stdout':'Hi\n','provenance':'fixture'}))
    def test_contract_match(self):self.assertEqual(self.codes('print("Hi")',{'stdout':'Hi\n','provenance':'fixture'}),set())
    def test_no_contract(self):self.assertEqual(self.codes('print("hi")'),set())
    def test_contract_abstain(self):self.assertEqual(analyze('print("Hi",end="")',{'stdout':'Hi\n','provenance':'fixture'})['contract_status'],'abstained')
    def test_budget(self):self.assertEqual(analyze('x'*20001)['status'],'unsupported')
    def test_inert_source(self):self.assertEqual(analyze('raise SystemExit(99)')['status'],'analyzed')
    def test_external(self):
        s,r=run(); self.assertEqual(s['rows'],18);self.assertEqual(s['conflict_groups'],1)
        by={x['submission_id']:x for x in r}
        self.assertEqual(by['pilot-08']['findings'],by['pilot-12']['findings']); self.assertEqual(by['pilot-08']['source_sha256'],by['pilot-12']['source_sha256'])
        self.assertTrue(by['pilot-09']['source_flag']); self.assertTrue(by['pilot-01']['contract_flag']);self.assertTrue(by['pilot-03']['contract_flag'])
        self.assertFalse(by['pilot-06']['v6_flag']);self.assertTrue(by['pilot-06']['risk_flag'])
if __name__=='__main__':unittest.main()
