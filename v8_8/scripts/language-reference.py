"""Execute only bundled trusted lab starters (corrected debug examples), never user submissions."""
import json, subprocess, tempfile, shutil, pathlib, os, re
root=pathlib.Path(__file__).resolve().parents[1]
labs=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {labs} from './src/engine.mjs';console.log(JSON.stringify(labs))"],cwd=root,text=True))
result={}
for language,tool in [('C','gcc'),('Java','javac'),('R','Rscript'),('Go','go')]:
 if not shutil.which(tool) or language=='Java' and not shutil.which('java') or language=='Go' and subprocess.run([tool,'version'],capture_output=True).returncode!=0:
  result[language]={'status':'runtime_unavailable','cases':0};continue
 result[language]={'status':'tested','passed':0,'failed':0}
 for lab in (x for x in labs if x['lang']==language):
  source=lab['starter']
  if lab['id'].endswith('3'):
   source=source.replace('a + b','a * b') if language=='R' else re.sub(r'b( int)? = 0',lambda m:'b'+(m.group(1) or '')+' = 3',source)
  with tempfile.TemporaryDirectory() as temp:
   p=pathlib.Path(temp)
   try:
    if language=='C':
     (p/'main.c').write_text(source);subprocess.run(['gcc','-std=c17','-Wall','-Wextra','-Werror','main.c','-o','main'],cwd=p,capture_output=True,check=True,timeout=30);cmd=[str(p/'main')]
    elif language=='Java':
     (p/'Main.java').write_text(source);subprocess.run(['javac','Main.java'],cwd=p,capture_output=True,check=True,timeout=30);cmd=['java','Main']
    elif language=='Go':
     (p/'main.go').write_text(source);cmd=['go','run','main.go']
    else:
     (p/'main.R').write_text(source);cmd=['Rscript','main.R']
    out=subprocess.check_output(cmd,cwd=p,text=True,stderr=subprocess.PIPE,timeout=60,env={**os.environ,'GO111MODULE':'off','GOTOOLCHAIN':'local'})
    assert out==lab['expected']
    result[language]['passed']+=1
   except (subprocess.SubprocessError,AssertionError) as e:
    result[language]['failed']+=1
    result[language].setdefault('failures',[]).append({'lab':lab['id'],'error':type(e).__name__})
print(json.dumps(result,indent=2));(root/'language-reference.json').write_text(json.dumps(result,indent=2)+'\n')
