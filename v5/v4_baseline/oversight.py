"""Local reviewer role check and persistent decision log. Not production identity management."""
import sqlite3,hashlib,hmac,secrets,json,datetime
class AuditStore:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript('CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY,role TEXT,salt BLOB,secret BLOB); CREATE TABLE IF NOT EXISTS decisions(id INTEGER PRIMARY KEY,name TEXT,source_sha256 TEXT,report_sha256 TEXT,decision TEXT,rationale TEXT,utc TEXT);')
    def provision(self,name,password,role):
        # Administrator-controlled bootstrap, not exposed to review/provider APIs.
        if role not in ('reviewer','observer') or not name.strip() or len(password)<12:raise ValueError('invalid account')
        salt=secrets.token_bytes(16); secret=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,300000)
        with self.db:self.db.execute('INSERT INTO users VALUES(?,?,?,?)',(name,role,salt,secret))
    def decide(self,name,password,report,decision,rationale):
        row=self.db.execute('SELECT role,salt,secret FROM users WHERE name=?',(name,)).fetchone()
        if row is None or row[0]!='reviewer' or not hmac.compare_digest(row[2],hashlib.pbkdf2_hmac('sha256',password.encode(),row[1],300000)):raise PermissionError('reviewer authorization required')
        if decision not in ('approved','rejected','changes_requested') or not isinstance(rationale,str) or not rationale.strip():raise ValueError('invalid decision')
        source_hash=report['sha256']; report_hash=hashlib.sha256(json.dumps(report,sort_keys=True).encode()).hexdigest()
        if not isinstance(source_hash,str) or len(source_hash)!=64:raise ValueError('invalid source digest')
        with self.db:
            cur=self.db.execute('INSERT INTO decisions(name,source_sha256,report_sha256,decision,rationale,utc) VALUES(?,?,?,?,?,?)',(name,source_hash,report_hash,decision,rationale,datetime.datetime.now(datetime.timezone.utc).isoformat()))
        return {'id':cur.lastrowid,'reviewer':name,'source_sha256':source_hash,'report_sha256':report_hash,'decision':decision}
    def close(self):self.db.close()
