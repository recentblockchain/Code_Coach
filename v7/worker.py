"""POSIX resource-limited static worker; not a network sandbox."""
import json,sys,resource
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from analyzer_v7 import analyze
resource.setrlimit(resource.RLIMIT_CPU,(2,2))
resource.setrlimit(resource.RLIMIT_AS,(1024*1024*1024,)*2)
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
try:
    request=json.loads(sys.stdin.read(100000));print(json.dumps(analyze(**request)))
except Exception as e:print(json.dumps({'status':'unsupported','findings':[],'contract_status':'not_checked','error':type(e).__name__}))
