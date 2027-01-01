import tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app import create_app,provision
class Pilot(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();db=Path(self.tmp.name)/'test.db';self.c=TestClient(create_app(db))
        for name,role in [('teacher','instructor'),('other','instructor'),('student','learner'),('stranger','learner')]:provision(db,name,'fixture-password',role)
    def tearDown(self):self.tmp.cleanup()
    def auth(self,u):return (u,'fixture-password')
    def post(self,path,body,user):return self.c.post(path,json=body,auth=self.auth(user))
    def test_workflow(self):
        self.assertEqual(self.post('/classes',{'name':'Python'},'student').status_code,403)
        cl=self.post('/classes',{'name':'Python'},'teacher').json()['id']
        self.assertEqual(self.post(f'/classes/{cl}/enroll',{'learner':'student'},'other').status_code,404)
        self.assertEqual(self.post(f'/classes/{cl}/enroll',{'learner':'student'},'teacher').status_code,201)
        aid=self.post(f'/classes/{cl}/assignments',{'title':'Indexing','prompt':'Inspect your index.'},'teacher').json()['id']
        self.assertEqual(self.post(f'/assignments/{aid}/submissions',{'source':'[][0]'},'stranger').status_code,404)
        r=self.post(f'/assignments/{aid}/submissions',{'source':'[][0]'},'student');self.assertEqual(r.status_code,201);self.assertIsNone(r.json()['grade'])
        sid=r.json()['id'];self.assertIn('literal_index_out_of_bounds',{f['code'] for f in r.json()['diagnostics']['findings']})
        self.assertEqual(self.post(f'/submissions/{sid}/review',{'score':90,'feedback':'Check empty list.'},'other').status_code,404)
        self.assertEqual(self.post(f'/submissions/{sid}/review',{'score':90,'feedback':'Check empty list.'},'student').status_code,403)
        self.assertEqual(self.post(f'/submissions/{sid}/review',{'score':90,'feedback':'Check empty list.'},'teacher').status_code,200)
        self.assertEqual(self.c.get('/submissions',auth=self.auth('student')).json()[0]['score'],90)
        self.assertEqual(self.c.get('/submissions',auth=self.auth('stranger')).json(),[])
        self.assertEqual(self.c.get('/submissions',auth=self.auth('other')).json(),[])
    def test_auth(self):self.assertEqual(self.c.get('/assignments',auth=('teacher','incorrect')).status_code,401)
if __name__=='__main__':unittest.main()
