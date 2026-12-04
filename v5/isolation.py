"""Trusted fixtures only. Namespace + rlimits are defense in depth, not a complete sandbox."""
import os, subprocess, shutil, tempfile, signal
from pathlib import Path

def run(argv, cwd, *, timeout=10, cpu=5, memory=1024**3, input_text=''):
    if not shutil.which('unshare') or not shutil.which('prlimit'):
        raise RuntimeError('Required isolation tools unavailable; no fallback')
    env={'PATH':os.environ['PATH'],'HOME':str(cwd),'TMPDIR':str(cwd),'LANG':'C.UTF-8'}
    cmd=['unshare','-Urn','--','prlimit',f'--cpu={cpu}:{cpu}',f'--as={memory}:{memory}','--fsize=16777216:16777216','--nofile=64:64','--core=0:0','--',*map(str,argv)]
    with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
        p=subprocess.Popen(cmd,cwd=cwd,env=env,stdin=subprocess.PIPE,stdout=out,stderr=err,start_new_session=True)
        try: p.communicate(input_text.encode(),timeout=timeout); timed=False
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGKILL);p.communicate();timed=True
        out.seek(0);err.seek(0)
        return {'returncode':p.returncode,'timed_out':timed,'stdout':out.read(2000000).decode(errors='replace'),'stderr':err.read(2000000).decode(errors='replace')}
