"""Resource-bounded static analysis worker, not an OS sandbox."""
import sys,json,resource
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(2,2))
resource.setrlimit(resource.RLIMIT_AS,(1024**3,)*2)
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v7_2'))
from analyzer_v72 import analyze
try:print(json.dumps(analyze(**json.loads(sys.stdin.read(100000)))))
except Exception:print(json.dumps({'status':'unsupported','findings':[],'approval':'pending'}))
