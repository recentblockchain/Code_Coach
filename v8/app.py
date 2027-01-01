"""Local classroom workflow prototype; never deploy publicly with real student data."""
import hashlib,hmac,json,os,secrets,sqlite3,sys,subprocess
from pathlib import Path
from contextlib import contextmanager
from fastapi import FastAPI,Depends,HTTPException
from fastapi.security import HTTPBasic,HTTPBasicCredentials
from pydantic import BaseModel,Field
ROOT=Path(__file__).resolve().parent
def connect(path):
    con=sqlite3.connect(path);con.row_factory=sqlite3.Row;con.execute('PRAGMA foreign_keys=ON');return con
@contextmanager
def db(path):
    con=connect(path)
    try:
        with con:yield con
    finally:con.close()
def provision(path,user,password,role):
    if role not in ('learner','instructor') or not user or len(password)<12:raise ValueError('invalid account')
    salt=secrets.token_hex(16);digest=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
    with db(path) as c:c.execute('INSERT INTO users VALUES (?,?,?,?)',(user,salt,digest,role))
def init(path):
    with db(path) as c:c.executescript("""
    CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY,salt TEXT,hash TEXT,role TEXT CHECK(role IN ('learner','instructor')));
    CREATE TABLE IF NOT EXISTS classes (id INTEGER PRIMARY KEY,owner TEXT REFERENCES users(id),name TEXT);
    CREATE TABLE IF NOT EXISTS enroll (class_id INTEGER REFERENCES classes(id),learner TEXT REFERENCES users(id),PRIMARY KEY(class_id,learner));
    CREATE TABLE IF NOT EXISTS assignments (id INTEGER PRIMARY KEY,class_id INTEGER REFERENCES classes(id),title TEXT,prompt TEXT);
    CREATE TABLE IF NOT EXISTS submissions (id INTEGER PRIMARY KEY,assignment INTEGER REFERENCES assignments(id),learner TEXT REFERENCES users(id),source TEXT,diagnostics TEXT,feedback TEXT,score REAL);
    """)
def static_review(source):
    try:
        p=subprocess.run([sys.executable,'-I',str(ROOT/'worker.py')],input=json.dumps({'source':source}),text=True,capture_output=True,timeout=5)
        if p.returncode==0:return json.loads(p.stdout)
    except (subprocess.TimeoutExpired,ValueError):pass
    return {'status':'unsupported','findings':[],'approval':'pending'}
class Classroom(BaseModel):name:str=Field(min_length=1,max_length=100)
class Enrollment(BaseModel):learner:str=Field(min_length=1,max_length=100)
class Assignment(BaseModel):title:str=Field(min_length=1,max_length=100);prompt:str=Field(min_length=1,max_length=4000)
class Submission(BaseModel):source:str=Field(min_length=1,max_length=20000)
class Review(BaseModel):feedback:str=Field(min_length=1,max_length=4000);score:float=Field(ge=0,le=100)
def create_app(path):
    init(path);app=FastAPI(title='CodeCoach V8 pilot API');security=HTTPBasic()
    def auth(credentials:HTTPBasicCredentials=Depends(security)):
        with db(path) as c:u=c.execute('SELECT * FROM users WHERE id=?',(credentials.username,)).fetchone()
        salt=bytes.fromhex(u['salt']) if u else bytes(16)
        digest=hashlib.scrypt(credentials.password.encode(),salt=salt,n=16384,r=8,p=1).hex()
        if not u or not hmac.compare_digest(u['hash'],digest):raise HTTPException(401,'Invalid credentials',headers={'WWW-Authenticate':'Basic'})
        return dict(u)
    def instructor(u):
        if u['role']!='instructor':raise HTTPException(403,'Instructor required')
    def owns(c,class_id,u):
        if not c.execute('SELECT 1 FROM classes WHERE id=? AND owner=?',(class_id,u['id'])).fetchone():raise HTTPException(404,'Class not found')
    @app.post('/classes',status_code=201)
    def new_class(item:Classroom,u=Depends(auth)):
        instructor(u)
        with db(path) as c:return {'id':c.execute('INSERT INTO classes(owner,name) VALUES (?,?)',(u['id'],item.name)).lastrowid}
    @app.post('/classes/{class_id}/enroll',status_code=201)
    def enroll(class_id:int,item:Enrollment,u=Depends(auth)):
        instructor(u)
        with db(path) as c:
            owns(c,class_id,u)
            if not c.execute("SELECT 1 FROM users WHERE id=? AND role='learner'",(item.learner,)).fetchone():raise HTTPException(404,'Learner not found')
            c.execute('INSERT OR IGNORE INTO enroll VALUES (?,?)',(class_id,item.learner))
        return {'enrolled':True}
    @app.post('/classes/{class_id}/assignments',status_code=201)
    def assignment(class_id:int,item:Assignment,u=Depends(auth)):
        instructor(u)
        with db(path) as c:
            owns(c,class_id,u);return {'id':c.execute('INSERT INTO assignments(class_id,title,prompt) VALUES (?,?,?)',(class_id,item.title,item.prompt)).lastrowid}
    @app.get('/assignments')
    def assignments(u=Depends(auth)):
        with db(path) as c:
            query='SELECT a.* FROM assignments a JOIN classes cl ON a.class_id=cl.id WHERE cl.owner=?' if u['role']=='instructor' else 'SELECT a.* FROM assignments a JOIN enroll e ON a.class_id=e.class_id WHERE e.learner=?'
            return [dict(r) for r in c.execute(query,(u['id'],))]
    @app.post('/assignments/{assignment_id}/submissions',status_code=201)
    def submit(assignment_id:int,item:Submission,u=Depends(auth)):
        if u['role']!='learner':raise HTTPException(403,'Learner required')
        if len(item.source.encode())>20000:raise HTTPException(422,'Source too large')
        with db(path) as c:
            if not c.execute('SELECT 1 FROM assignments a JOIN enroll e ON a.class_id=e.class_id WHERE a.id=? AND e.learner=?',(assignment_id,u['id'])).fetchone():raise HTTPException(404,'Assignment not found')
            result=static_review(item.source)
            sid=c.execute('INSERT INTO submissions(assignment,learner,source,diagnostics) VALUES (?,?,?,?)',(assignment_id,u['id'],item.source,json.dumps(result))).lastrowid
        return {'id':sid,'diagnostics':result,'grade':None}
    @app.get('/submissions')
    def submissions(u=Depends(auth)):
        with db(path) as c:
            query='SELECT s.* FROM submissions s JOIN assignments a ON s.assignment=a.id JOIN classes cl ON a.class_id=cl.id WHERE cl.owner=?' if u['role']=='instructor' else 'SELECT * FROM submissions WHERE learner=?'
            return [{**dict(r),'diagnostics':json.loads(r['diagnostics'])} for r in c.execute(query,(u['id'],))]
    @app.post('/submissions/{sid}/review')
    def review(sid:int,item:Review,u=Depends(auth)):
        instructor(u)
        with db(path) as c:
            if not c.execute('SELECT 1 FROM submissions s JOIN assignments a ON s.assignment=a.id JOIN classes cl ON a.class_id=cl.id WHERE s.id=? AND cl.owner=?',(sid,u['id'])).fetchone():raise HTTPException(404,'Submission not found')
            c.execute('UPDATE submissions SET feedback=?,score=? WHERE id=?',(item.feedback,item.score,sid))
        return {'reviewed':True}
    return app
