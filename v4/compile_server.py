"""Local Clinic compile service: compiles and runs C++ snippets ONLY on the owner's machine.

Lab/demo use on a trusted local machine. Compiles with g++ -Wall -Wextra -static,
executes with a wall-clock timeout and stdin piping, and returns structured
diagnostics as JSON with CORS headers for the Code Clinic page on :8173.
"""
import json, re, subprocess, tempfile, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8174
MAX_SOURCE = 20000
COMPILE_TIMEOUT = 30
RUN_TIMEOUT = 5
DIAG = re.compile(r'main\.cpp:(\d+):(\d+):\s+(error|warning|note):\s+(.*)')

def compile_and_run(source, stdin_text):
    out = {'compile_ok': False, 'diagnostics': [], 'compiler_raw': '', 'run': None}
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / 'main.cpp').write_text(source, encoding='utf-8')
        try:
            cc = subprocess.run(['g++', '-std=c++17', '-O0', '-Wall', '-Wextra', '-static',
                                 'main.cpp', '-o', 'prog'],
                                cwd=p, capture_output=True, text=True, timeout=COMPILE_TIMEOUT)
        except subprocess.TimeoutExpired:
            out['compiler_raw'] = 'compiler timed out'
            return out
        out['compiler_raw'] = (cc.stderr or '')[:8000]
        for m in DIAG.finditer(cc.stderr or ''):
            out['diagnostics'].append({'line': int(m.group(1)), 'col': int(m.group(2)),
                                       'kind': m.group(3), 'msg': m.group(4)[:400]})
        out['compile_ok'] = cc.returncode == 0
        if not out['compile_ok']:
            return out
        run = {'stdout': '', 'stderr': '', 'returncode': None, 'timed_out': False}
        try:
            r = subprocess.run([str(p / 'prog')], cwd=p, input=stdin_text,
                               capture_output=True, text=True, timeout=RUN_TIMEOUT)
            run.update(stdout=r.stdout[-4000:], stderr=r.stderr[-2000:], returncode=r.returncode)
        except subprocess.TimeoutExpired as e:
            run['timed_out'] = True
            run['stdout'] = ((e.stdout or b'').decode(errors='replace') if isinstance(e.stdout, bytes) else (e.stdout or ''))[-4000:]
        out['run'] = run
    return out

class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        body = json.dumps({'service': 'codecoach-clinic-compile', 'compiler': 'g++ -std=c++17 -Wall -Wextra'}).encode()
        self.send_response(200); self._cors()
        self.send_header('Content-Type', 'application/json'); self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            n = int(self.headers.get('Content-Length', 0))
            data = json.loads(self.rfile.read(n) or b'{}')
            src = data.get('source', '')
            if not isinstance(src, str) or not src.strip():
                raise ValueError('empty source')
            if len(src) > MAX_SOURCE:
                raise ValueError('source exceeds 20000 characters')
            result = compile_and_run(src, str(data.get('stdin', ''))[:10000])
            body = json.dumps(result).encode()
            self.send_response(200)
        except Exception as e:
            body = json.dumps({'error': type(e).__name__ + ': ' + str(e)[:300]}).encode()
            self.send_response(400)
        self._cors()
        self.send_header('Content-Type', 'application/json'); self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        sys.stderr.write('[clinic-compile] ' + (fmt % args) + '\n')

if __name__ == '__main__':
    print(f'Clinic compile service on http://localhost:{PORT} (g++ -Wall -Wextra, run timeout {RUN_TIMEOUT}s)')
    ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
