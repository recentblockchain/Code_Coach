import unittest,json,sys,hashlib,tempfile
from pathlib import Path
from unittest.mock import patch
from v5_review import review_submission,review_fixture
from external import evaluate
ROOT=Path(__file__).parent
class V5(unittest.TestCase):
 def test_untrusted_cpp(self):
  with patch('subprocess.Popen',side_effect=AssertionError('must not launch compiler')):
   r=review_submission('int main(){return 0;}','C++')
  self.assertEqual(r['compiler_static']['status'],'not_run_untrusted')
 def test_unknown_fixture(self):
  with self.assertRaises(ValueError):review_fixture('arbitrary code')
 def test_external_no_execution(self):
  with patch('subprocess.Popen',side_effect=AssertionError('must not launch')):
   rows=evaluate(ROOT/'external_pilot.jsonl')
  self.assertEqual(len(rows),18); self.assertEqual(sum(r['flag'] for r in rows),0)
 def test_clang_results(self):
  a=json.loads((ROOT/'results/clang_results.json').read_text());self.assertEqual(len(a),12)
  for r in a:self.assertEqual(r['status'],'analyzed');self.assertGreater(r['ast_nodes'],0);self.assertEqual(bool(r['diagnostics']),r['truth'])
 def test_unicode(self):
  a=json.loads((ROOT/'results/unicode.json').read_text());self.assertEqual(len(a),20);self.assertTrue(all(r['pass'] for r in a))
 def test_oop(self):
  a=json.loads((ROOT/'results/oop.json').read_text());self.assertTrue(a['python_pass'] and a['cpp_pass'])
 def test_isolation_report(self):
  a=json.loads((ROOT/'results/isolation.json').read_text());self.assertTrue(a['checks']['namespace_changed']);self.assertTrue(a['checks']['cpu_limit']);self.assertTrue(a['checks']['memory_limit']);self.assertTrue(a['checks']['wall_timeout'])
 def test_external_duplicate_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'duplicate.jsonl';line=(ROOT/'external_pilot.jsonl').read_text().splitlines()[0];p.write_text(line+'\n'+line+'\n')
   with self.assertRaises(ValueError):evaluate(p)
if __name__=='__main__':unittest.main()
