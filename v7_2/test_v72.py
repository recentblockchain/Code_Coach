import unittest
from analyzer_v72 import analyze
class Regression(unittest.TestCase):
    def codes(self,source):return {f['code'] for f in analyze(source)['findings']}
    def test_literal_bounds(self):
        for source,expected in [('[][0]',True),('[1][-2]',True),('[1][-1]',False),("'abc'[3]",True),("'abc'[-3]",False),('(1,2)[2]',True),('[*x][0]',False),('a[0]',False),('[1][0:9]',False)]:
            with self.subTest(source=source):self.assertEqual('literal_index_out_of_bounds' in self.codes(source),expected)
    def test_empty_pop(self):
        self.assertIn('empty_literal_pop',self.codes('[].pop()'))
        self.assertIn('empty_literal_pop',self.codes('[].pop(-1)'))
        self.assertNotIn('empty_literal_pop',self.codes('[1].pop()'))
        self.assertNotIn('empty_literal_pop',self.codes('[].pop(x)'))
    def test_empty_remove(self):
        self.assertIn('empty_literal_remove',self.codes('[].remove(4)'))
        self.assertNotIn('empty_literal_remove',self.codes('[1].remove(4)'))
    def test_inert(self):
        self.assertEqual(analyze('raise RuntimeError("never run")')['status'],'analyzed')
    def test_preserved(self):
        self.assertIn('syntax_error',self.codes('return 1'))
        self.assertIn('literal_zero_divisor',self.codes('x=1/0'))
    def test_pending(self):
        r=analyze('[][0]');self.assertEqual(r['approval'],'pending')
        self.assertTrue(all(x['approval']=='pending' for x in r['feedback']))
    def test_limits(self):
        self.assertEqual(analyze('x'*20001)['status'],'unsupported')
        self.assertEqual(analyze('int main(){}',language='C++')['status'],'unsupported')
if __name__=='__main__':unittest.main()
